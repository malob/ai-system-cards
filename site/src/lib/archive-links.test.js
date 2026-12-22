import assert from 'node:assert/strict';
import test from 'node:test';

import { inspectArticleHtml } from './article-dom.js';
import {
  ARCHIVE_LINKS_UPDATE,
  archiveLookupMarkdown,
  archiveLinkExpectation,
  canonicalExternalLinks,
  diffExternalLinks,
  loadArchiveLinkExpectation,
  renderedExternalLinks,
  staleDocumentFindings,
} from './archive-link-expectations.js';
import {
  MATCH_KINDS,
  auditArchiveLinks,
  buildArchiveIndex,
  cardRoute,
  collectArticleLinks,
  contentHash,
  diffArchiveLinkRows,
  diffLinkProjections,
  originalLinkProjection,
  elementIds,
  expectedArchiveLinkRows,
  observedArchiveLinkRows,
  pdfPage,
  resolveArchiveLink,
  urlKey,
} from './archive-links.js';
import {
  archiveDocuments,
  archiveIndex,
  listCards,
  portableMarkdown,
  portableSectionMarkdown,
  sectionGroups,
  siteMarkdown,
  siteMarkdownFromText,
  stitchedMarkdown,
} from './cards.js';
import { auditL2Projection, loadL2Artifact } from './l2-artifact.js';
import { renderCard } from './markdown.js';

const BASE = '/ai-system-cards/';
const SHA_A = 'a'.repeat(40);
const SHA_A_OLD = 'b'.repeat(40);
const SHA_B = 'c'.repeat(40);

function fixtureIndex() {
  return buildArchiveIndex([
    {
      id: 'anthropic/card-a',
      title: 'Card A',
      sha1: SHA_A,
      sourceUrl: `https://www-cdn.anthropic.com/${SHA_A}/Card%20A.pdf`,
      canonicalUrls: ['https://anthropic.com/card-a-system-card', 'https://anthropic.com/card-a-alias'],
      priorRevisions: [{ sha1: SHA_A_OLD, label: 'June 9 first print', pointers: ['https://anthropic.com/card-a-old-alias'] }],
      pages: [2, 3, 5],
    },
    {
      id: 'google-deepmind/report-b',
      title: 'Report B',
      sha1: SHA_B,
      sourceUrl: 'https://storage.googleapis.com/deepmind-media/gemini/report_b.pdf',
      pages: [1, 2],
    },
  ]);
}

test('URL keys fold scheme, www, trailing slash and anthropic.com /document only', () => {
  const key = 'anthropic.com/card-a-system-card';
  for (const href of [
    'https://anthropic.com/card-a-system-card',
    'http://www.anthropic.com/card-a-system-card/',
    'https://WWW.Anthropic.com/document/card-a-system-card#page=3',
  ]) assert.equal(urlKey(href), key, href);
  assert.equal(urlKey('https://example.com/document/x'), 'example.com/document/x');
  // only anthropic.com's verified equivalences fold; ports and other hosts stay literal
  assert.equal(urlKey('https://anthropic.com:8443/card-a-system-card'), 'anthropic.com:8443/card-a-system-card');
  assert.equal(urlKey('https://www.storage.example/b/x.pdf'), 'www.storage.example/b/x.pdf');
  assert.equal(urlKey('https://storage.example/b/x/'), 'storage.example/b/x/');
  assert.equal(urlKey('https://anthropic.com/card%2Da'), 'anthropic.com/card-a');
  assert.equal(urlKey('https://trust.anthropic.com/resources?s=1&name=x'), 'trust.anthropic.com/resources?s=1&name=x');
  assert.equal(urlKey('#p-3'), null);
  assert.equal(urlKey('/ai-system-cards/anthropic/card-a/'), null);
  assert.equal(urlKey('mailto:x@example.com'), null);
});

test('content hashes come only from the content-addressed CDN path', () => {
  assert.equal(contentHash(`https://www-cdn.anthropic.com/${SHA_A}/Card%20A.pdf`), SHA_A);
  assert.equal(contentHash(`https://www-cdn.anthropic.com/${SHA_A}.pdf`), SHA_A);
  assert.equal(contentHash(`https://assets.claude.com/${SHA_A}.pdf#page=4`), SHA_A);
  assert.equal(contentHash(`https://cdn.sanity.io/files/4zrzovbb/website/${SHA_A}.pdf`), SHA_A);
  assert.equal(contentHash(`https://cdn.sanity.io/images/4zrzovbb/website/${SHA_A}.pdf`), null);
  assert.equal(contentHash(`https://cdn.sanity.io/files/4zrzovbb/website/x/${SHA_A}.pdf`), null);
  // only each host's established PDF form, on the default port
  assert.equal(contentHash(`https://cdn.sanity.io/files/4zrzovbb/website/${SHA_A}.jpg`), null);
  assert.equal(contentHash(`https://assets.claude.com/${SHA_A}.pdf/unrelated.html`), null);
  assert.equal(contentHash(`https://assets.claude.com/${SHA_A}/Card.pdf`), null);
  assert.equal(contentHash(`https://www-cdn.anthropic.com/${SHA_A}`), null);
  assert.equal(contentHash(`https://assets.claude.com:8443/${SHA_A}.pdf`), null);
  assert.equal(contentHash(`https://assets.claude.com/%61${SHA_A.slice(1)}.pdf`), SHA_A);
  assert.equal(contentHash(`https://www-cdn.anthropic.com/files/4zrzovbb/website/${SHA_A}.pdf`), SHA_A);
  assert.equal(contentHash(`https://www-cdn.anthropic.com/files/4zrzovbb/${SHA_A}.pdf`), null);
  assert.equal(contentHash(`https://example.com/${SHA_A}.pdf`), null);
  assert.equal(contentHash(`https://www-cdn.anthropic.com/x/${SHA_A}.pdf`), null);
  assert.equal(contentHash(`https://www-cdn.anthropic.com/${SHA_A.slice(1)}.pdf`), null);
});

test('PDF page fragments open the integer page a viewer would open', () => {
  assert.equal(pdfPage('https://x.test/a.pdf#page=83.26'), 83);
  assert.equal(pdfPage('https://x.test/a.pdf#page=3&zoom=100'), 3);
  assert.equal(pdfPage('https://x.test/a.pdf#zoom=100&page=7'), 7);
  assert.equal(pdfPage('https://x.test/a.pdf#nameddest=intro'), null);
  assert.equal(pdfPage('https://x.test/a.pdf#page=0'), null);
  assert.equal(pdfPage('https://x.test/a.pdf#page=%38%33'), 83);
  assert.equal(pdfPage('https://x.test/a.pdf'), null);
});

test('links resolve by exact print, prior print, pointer or source URL; unknown prints stay external', () => {
  const index = fixtureIndex();
  const resolve = (href) => {
    const target = resolveArchiveLink(href, index);
    return target && { id: target.id, kind: target.kind, page: target.page };
  };
  assert.deepEqual(resolve(`https://www-cdn.anthropic.com/${SHA_A}/Card%20A.pdf#page=3.5`), {
    id: 'anthropic/card-a', kind: MATCH_KINDS.EXACT, page: 3,
  });
  assert.deepEqual(resolve(`https://assets.claude.com/${SHA_A}.pdf#page=4`), {
    id: 'anthropic/card-a', kind: MATCH_KINDS.EXACT, page: null,
  }, 'a page without a marker opens the card top');
  assert.deepEqual(resolve(`https://www-cdn.anthropic.com/${SHA_A_OLD}.pdf#page=3`), {
    id: 'anthropic/card-a', kind: MATCH_KINDS.PRIOR, page: null,
  }, 'an earlier print never deep-links: its pages are not ours');
  assert.deepEqual(resolve('http://www.anthropic.com/document/card-a-system-card'), {
    id: 'anthropic/card-a', kind: MATCH_KINDS.POINTER, page: null,
  });
  assert.deepEqual(resolve('https://anthropic.com/card-a-alias#page=2'), {
    id: 'anthropic/card-a', kind: MATCH_KINDS.POINTER, page: 2,
  });
  assert.deepEqual(resolve('https://storage.googleapis.com/deepmind-media/gemini/report_b.pdf#page=2'), {
    id: 'google-deepmind/report-b', kind: MATCH_KINDS.SOURCE, page: 2,
  });
  assert.deepEqual(resolve('https://anthropic.com/card-a-old-alias#page=3'), {
    id: 'anthropic/card-a', kind: MATCH_KINDS.PRIOR, page: null,
  }, 'a pointer still serving an earlier print opens the card top, like that print');
  assert.equal(resolve(`https://www-cdn.anthropic.com/${'d'.repeat(40)}/Card%20A.pdf`), null);
  assert.equal(resolve('https://anthropic.com/another-system-card'), null);
  assert.equal(resolve('https://storage.googleapis.com/deepmind-media/gemini/report_b_v2.pdf'), null);
});

test('the index fails closed on ambiguous or malformed claims', () => {
  const doc = (id, extra = {}) => ({
    id, title: id, sha1: SHA_A, sourceUrl: `https://files.example/${id}.pdf`, pages: [], ...extra,
  });
  assert.throws(() => buildArchiveIndex([doc('a/x'), doc('a/y')]), /claimed by a\/x and a\/y/);
  assert.throws(() => buildArchiveIndex([
    doc('a/x', { canonicalUrls: ['https://anthropic.com/p'] }),
    doc('a/y', { sha1: SHA_B, canonicalUrls: ['https://www.anthropic.com/document/p'] }),
  ]), /claimed by/);
  assert.throws(() => buildArchiveIndex([
    doc('a/x', { priorRevisions: [{ sha1: SHA_B, label: 'old' }] }),
    doc('a/y', { sha1: SHA_B }),
  ]), /claimed by/);
  assert.throws(() => buildArchiveIndex([doc('a/x', { sha1: SHA_A.toUpperCase() })]), /sha1/);
  assert.throws(() => buildArchiveIndex([doc('a/x', { priorRevisions: [{ sha1: SHA_B }] })]), /label/);
  assert.throws(() => buildArchiveIndex([doc('a/x', { canonicalUrls: ['anthropic.com/p'] })]), /http/);
  assert.throws(() => buildArchiveIndex([doc('a/x', { canonicalUrls: 'https://anthropic.com/p' })]), /list/);
  assert.throws(() => buildArchiveIndex([
    doc('a/x', { canonicalUrls: ['https://anthropic.com/p', 'http://anthropic.com/p/'] }),
  ]), /claimed by a\/x and a\/x/);
  assert.throws(() => buildArchiveIndex([doc('x')]), /vendor\/slug/);
  // a CDN-hosted document must state its pointers, even if there are none
  const cdn = `https://assets.claude.com/${SHA_A}.pdf`;
  assert.throws(() => buildArchiveIndex([doc('a/x', { sourceUrl: cdn })]), /declare canonical_urls/);
  assert.throws(() => buildArchiveIndex([doc('a/x', { sourceUrl: cdn, canonicalUrls: null })]), /list/);
  assert.doesNotThrow(() => buildArchiveIndex([doc('a/x', { sourceUrl: cdn, canonicalUrls: [] })]));
  assert.doesNotThrow(() => buildArchiveIndex([
    doc('a/x', { sourceUrl: 'https://storage.googleapis.com/b/x.pdf' }),
  ]), 'a storage URL is its own identity');
  // identity claims must agree with the archived bytes
  assert.throws(() => buildArchiveIndex([doc('a/x', { sourceUrl: undefined })]), /source_url/);
  assert.throws(() => buildArchiveIndex([
    doc('a/x', { sourceUrl: `https://assets.claude.com/${SHA_B}.pdf`, canonicalUrls: [] }),
  ]), /names print c{40} but the archived bytes are a{40}/);
  assert.throws(() => buildArchiveIndex([
    doc('a/x', { canonicalUrls: [`https://assets.claude.com/${SHA_B}.pdf`] }),
  ]), /CDN file/);
  assert.throws(() => buildArchiveIndex([
    doc('a/x', { priorRevisions: [{ sha1: SHA_B, label: 'old', pointers: [`https://assets.claude.com/${SHA_B}.pdf`] }] }),
  ]), /not a CDN file/);
  assert.throws(() => buildArchiveIndex([
    doc('a/x', { canonicalUrls: ['https://anthropic.com/p'], priorRevisions: [{ sha1: SHA_B, label: 'old', pointers: ['https://anthropic.com/p'] }] }),
  ]), /claimed by a\/x and a\/x/, 'one pointer cannot serve two prints');
});

const FIXTURE_MARKDOWN = [
  '## Heading',
  '',
  `See the [Card A System Card](https://www-cdn.anthropic.com/${SHA_A}/Card%20A.pdf#page=3) and [Section 1](#heading).`,
  '',
  '<table><tbody><tr><td><a href="https://anthropic.com/card-a-system-card">Raw cell link</a></td></tr></tbody></table>',
  '',
  'Unrelated [blog post](https://www.anthropic.com/news/unrelated) and a footnote[^1].',
  '',
  `[^1]: The [earlier print](https://www-cdn.anthropic.com/${SHA_A_OLD}.pdf#page=3).`,
].join('\n');

test('the renderer re-points hosted documents and keeps the original one click away', async () => {
  const index = fixtureIndex();
  const plain = await renderCard(FIXTURE_MARKDOWN);
  const rewritten = await renderCard(FIXTURE_MARKDOWN, { archiveLinks: { index, base: BASE } });

  const links = collectArticleLinks(rewritten.html).map(({ href, classes, text, attrs }) => ({
    href, classes, text, match: attrs['data-archive-match'] ?? null,
  }));
  const archive = links.filter(({ classes }) => classes.includes('xdoc'));
  assert.deepEqual(archive.map(({ href, text, match }) => ({ href, text, match })), [
    { href: `${BASE}anthropic/card-a/#p-3`, text: 'Card A System Card', match: MATCH_KINDS.EXACT },
    { href: `${BASE}anthropic/card-a/`, text: 'Raw cell link', match: MATCH_KINDS.POINTER },
    { href: `${BASE}anthropic/card-a/`, text: 'earlier print', match: MATCH_KINDS.PRIOR },
  ]);
  const originals = links.filter(({ classes }) => classes.includes('xdoc-src'));
  assert.deepEqual(originals.map(({ href, text }) => ({ href, text })), [
    { href: `https://www-cdn.anthropic.com/${SHA_A}/Card%20A.pdf#page=3`, text: '' },
    { href: 'https://anthropic.com/card-a-system-card', text: '' },
    { href: `https://www-cdn.anthropic.com/${SHA_A_OLD}.pdf#page=3`, text: '' },
  ]);
  assert.ok(links.some(({ href }) => href === 'https://www.anthropic.com/news/unrelated'));
  assert.match(rewritten.html, /title="Opens this archive’s copy of Card A, page 3\. Original link: https:/);
  assert.match(rewritten.html, /earlier print \(June 9 first print\); this archive holds the current revision/);

  // No text enters the article and the fragment-link lane (L2's authored
  // order) is unchanged.
  const visible = (html) => inspectArticleHtml(html).elements.map(({ text }) => text).join('|');
  const fragmentLinks = (html) => inspectArticleHtml(html).internalLinks
    .map(({ href, text, rendererGenerated }) => ({ href, text, rendererGenerated }));
  assert.equal(
    inspectArticleHtml(rewritten.html).elements.find(({ tagName }) => tagName === 'p').text,
    inspectArticleHtml(plain.html).elements.find(({ tagName }) => tagName === 'p').text,
  );
  assert.equal(visible(rewritten.html).replace(/\|/g, ''), visible(plain.html).replace(/\|/g, ''));
  assert.deepEqual(fragmentLinks(rewritten.html), fragmentLinks(plain.html));
  assert.deepEqual(rewritten.toc, plain.toc);
});

test('the archive-link audit accepts real targets and rejects every broken shape', async () => {
  const index = fixtureIndex();
  const { html } = await renderCard(FIXTURE_MARKDOWN, { archiveLinks: { index, base: BASE } });
  const targets = new Map([['anthropic/card-a', new Map([['p-2', 1], ['p-3', 1], ['p-5', 1]])]]);
  const audit = (candidate, targetIds = (id) => targets.get(id) ?? null) => auditArchiveLinks(
    candidate,
    { index, base: BASE, targetIds },
  );
  assert.deepEqual(audit(html), {
    findings: [],
    stats: { archiveLinks: 3, pageAnchored: 1, priorRevision: 1 },
  });

  const kinds = (candidate, targetIds) => audit(candidate, targetIds).findings.map(({ kind }) => kind);
  assert.deepEqual(kinds(html, () => null), [
    'archive-link-missing-route', 'archive-link-missing-route', 'archive-link-missing-route',
  ]);
  assert.deepEqual(
    kinds(html, () => new Map([['p-3', 2]])),
    ['archive-link-missing-target'],
    'a duplicated page marker is not a unique target',
  );
  assert.deepEqual(kinds(html.replace(`${BASE}anthropic/card-a/#p-3`, `${BASE}anthropic/card-a/#p-5`)), [
    'archive-link-disagrees-with-original',
  ]);
  assert.deepEqual(kinds(html.replace('data-archive-match="canonical-url"', 'data-archive-match="exact-bytes"')), [
    'archive-link-disagrees-with-original',
  ]);
  assert.deepEqual(kinds(html.replace(/<a href="[^"]+" class="xdoc-src"[^>]*><\/a>/, '')), [
    'archive-link-without-resolvable-original',
  ]);
  assert.deepEqual(kinds(html.replace(/<a href="[^"]+" class="xdoc"[^>]*>Card A System Card<\/a>/, '')), [
    'orphan-original-link',
  ]);
  assert.deepEqual(kinds(html.replace(`${BASE}anthropic/card-a/#p-3`, `${BASE}cards/anthropic/card-a/source.pdf`)), [
    'archive-link-not-a-card-route',
  ]);
  const { html: plain } = await renderCard(FIXTURE_MARKDOWN);
  assert.deepEqual(kinds(plain), [
    'hosted-document-left-external', 'hosted-document-left-external', 'hosted-document-left-external',
  ]);
  assert.deepEqual(kinds('<p><a href="/ai-system-cards/anthropic/card-a/#p-3">stray</a></p>'), [
    'unclassified-card-route-link',
  ]);
  for (const stray of [
    '/ai-system-cards/anthropic/card-a',
    '/ai-system-cards/anthropic/card-a/?x=1',
    'https://malob.github.io/ai-system-cards/anthropic/card-a/',
  ]) {
    assert.deepEqual(
      auditArchiveLinks(`<p><a href="${stray}">stray</a></p>`, {
        index, base: BASE, targetIds: () => null, origin: 'https://malob.github.io',
      }).findings.map(({ kind }) => kind),
      ['unclassified-card-route-link'],
      stray,
    );
  }
  // a companion or archive link of any other shape is a finding: static checks
  // cannot otherwise tell a visible companion from a hidden one
  const companion = /<a href="https:\/\/anthropic\.com\/card-a-system-card" class="xdoc-src"/;
  assert.deepEqual(kinds(html.replace(companion, (m) => `${m} hidden`)), ['original-link-shape']);
  assert.deepEqual(kinds(html.replace(companion, (m) => m.replace('class="xdoc-src"', 'class="xdoc-src" style="display:none"'))), [
    'original-link-shape',
  ]);
  assert.deepEqual(kinds(html.replace(/(class="xdoc-src"[^>]*>)(<\/a>)/, '$1text$2')), ['original-link-shape']);
  assert.deepEqual(kinds(html.replace(/aria-label="Original:[^"]*"/, 'aria-label=" "')), [
    'archive-link-label-disagrees', 'original-link-shape',
  ]);
  // non-empty but wrong words fail too: they must describe this target
  assert.deepEqual(kinds(html.replace(/aria-label="Original: Card A/, 'aria-label="Original: Totally unrelated card')), [
    'archive-link-label-disagrees',
  ]);
  assert.deepEqual(kinds(html.replace('copy of Card A, page 3.', 'copy of Card A, page 9.')), ['archive-link-label-disagrees']);
  assert.deepEqual(kinds(html.replace('class="xdoc" title=', 'class="xdoc" aria-hidden="true" title=')), [
    'archive-link-shape',
  ]);
});

test('card routes are recognised in every same-site form', () => {
  assert.deepEqual(cardRoute(`${BASE}anthropic/card-a/#p-3`, BASE), { id: 'anthropic/card-a', fragment: 'p-3', exact: true });
  assert.deepEqual(cardRoute(`${BASE}anthropic/card-a/`, BASE), { id: 'anthropic/card-a', fragment: null, exact: true });
  assert.equal(cardRoute(`${BASE}anthropic/card-a`, BASE).exact, false);
  assert.equal(cardRoute(`${BASE}anthropic/card-a/?q=1`, BASE).exact, false);
  assert.equal(cardRoute(`https://malob.github.io${BASE}anthropic/card-a/`, BASE), null, 'no origin given');
  assert.equal(cardRoute(`https://malob.github.io${BASE}anthropic/card-a/`, BASE, 'https://malob.github.io').exact, false);
  assert.equal(cardRoute(`${BASE}cards/anthropic/card-a/source.pdf#page=3`, BASE), null);
  assert.equal(cardRoute('https://example.com/ai-system-cards/anthropic/card-a/', BASE), null);
  assert.equal(cardRoute('#p-3', BASE), null);
  assert.equal(cardRoute('#p-3', BASE, null, 'anthropic/citing'), null, 'a bare fragment stays in-page');
  // relative to the citing card's own page
  assert.deepEqual(cardRoute('../card-a/', BASE, null, 'anthropic/citing'), { id: 'anthropic/card-a', fragment: null, exact: false });
  assert.equal(cardRoute('../../google-deepmind/report-b/#p-2', BASE, null, 'anthropic/citing').id, 'google-deepmind/report-b');
  assert.deepEqual(
    auditArchiveLinks('<p><a href="../card-a/">relative</a></p>', {
      index: fixtureIndex(), base: BASE, targetIds: () => null, citingId: 'anthropic/citing',
    }).findings.map(({ kind }) => kind),
    ['unclassified-card-route-link'],
  );
});

test('expected and observed rows agree on the fixture and diff what moved', async () => {
  const index = fixtureIndex();
  const { html: plain } = await renderCard(FIXTURE_MARKDOWN);
  const { html } = await renderCard(FIXTURE_MARKDOWN, { archiveLinks: { index, base: BASE } });
  const expected = expectedArchiveLinkRows('anthropic/citing', plain, index);
  assert.deepEqual(expected.map(({ target, anchor, match, count }) => ({ target, anchor, match, count })), [
    { target: 'anthropic/card-a', anchor: null, match: MATCH_KINDS.POINTER, count: 1 },
    { target: 'anthropic/card-a', anchor: 'p-3', match: MATCH_KINDS.EXACT, count: 1 },
    { target: 'anthropic/card-a', anchor: null, match: MATCH_KINDS.PRIOR, count: 1 },
  ]);
  assert.deepEqual(observedArchiveLinkRows('anthropic/citing', html, BASE), expected);
  assert.deepEqual(diffArchiveLinkRows(expected, observedArchiveLinkRows('anthropic/citing', html, BASE)), {
    missing: [],
    unexpected: [],
  });
  const moved = observedArchiveLinkRows('anthropic/citing', html.replace('#p-3', '#p-5'), BASE);
  const { missing, unexpected } = diffArchiveLinkRows(expected, moved);
  assert.deepEqual([missing.map(({ anchor }) => anchor), unexpected.map(({ anchor }) => anchor)], [['p-3'], ['p-5']]);
  // a citation that stopped resolving (e.g. its card was re-onboarded) is a missing row
  const { missing: dropped } = diffArchiveLinkRows(expected, observedArchiveLinkRows('anthropic/citing', plain, BASE));
  assert.equal(dropped.length, 3);
});

test('a destination moved to another citation fails the occurrence lanes (Codex review)', async () => {
  // Codex's reproduction on Opus 5.6 p.2 ("August 2026 Risk Report" and
  // "December 2026 AI R&D Risk Update"), frozen as a fixture so it survives
  // the December update being archived: exchange the destinations of a
  // re-pointed citation and an external one, moving the archive link and its
  // companion together and keeping all visible text.
  const index = fixtureIndex();
  const markdown = 'Since our [Card A System Card](https://anthropic.com/card-a-system-card) and the '
    + '[December update](https://www.anthropic.com/dec-update), we reviewed coverage.';
  const { html: plain } = await renderCard(markdown);
  const { html } = await renderCard(markdown, { archiveLinks: { index, base: BASE } });
  const pair = /<a href="[^"]+" class="xdoc"[^>]*>Card A System Card<\/a><a [^>]*class="xdoc-src"[^>]*><\/a>/.exec(html)[0];
  const external = '<a href="https://www.anthropic.com/dec-update">December update</a>';
  assert.ok(html.includes(external));
  const swapped = html
    .replace(external, '\u0000')
    .replace(pair, '<a href="https://www.anthropic.com/dec-update">Card A System Card</a>')
    .replace('\u0000', pair.replace('>Card A System Card<', '>December update<'));

  // every per-link and aggregate check still passes…
  assert.deepEqual(auditArchiveLinks(swapped, { index, base: BASE, targetIds: () => new Map() }).findings, []);
  assert.deepEqual(
    diffArchiveLinkRows(observedArchiveLinkRows('x', html, BASE), observedArchiveLinkRows('x', swapped, BASE)),
    { missing: [], unexpected: [] },
  );
  // …but both citation-bound lanes do not: the ordered projection against a
  // render without re-pointing, and the canonical Markdown's (text, URL) pairs
  assert.equal(diffLinkProjections(originalLinkProjection(plain), originalLinkProjection(html)), null);
  const moved = diffLinkProjections(originalLinkProjection(plain), originalLinkProjection(swapped));
  assert.deepEqual(
    [moved.expected.text, moved.expected.href, moved.actual.href],
    ['Card A System Card', 'https://anthropic.com/card-a-system-card', 'https://www.anthropic.com/dec-update'],
  );
  assert.equal(diffExternalLinks(canonicalExternalLinks(markdown), renderedExternalLinks(html)), null);
  assert.deepEqual(diffExternalLinks(canonicalExternalLinks(markdown), renderedExternalLinks(swapped)), {
    where: 'body',
    index: 0,
    canonical: { text: 'Card A System Card', href: 'https://anthropic.com/card-a-system-card' },
    rendered: { text: 'Card A System Card', href: 'https://www.anthropic.com/dec-update' },
    lengths: [2, 2],
  });
});

test('the canonical-Markdown lane catches URLs exchanged before rendering', async () => {
  // a defect in the site's own Markdown preparation would feed both renders
  // the same wrong input; only the canonical sections can catch it
  const canonical = 'See [Alpha](https://a.example/one) and [Beta](https://b.example/two).\n\n'
    + 'Details [here](https://c.example/three).\n\n'
    + '- <!-- p.3 -->[Gamma](https://d.example/four) opens a list item\n\n'
    + '<table><tbody><tr><td><a href="https://e.example/five"><b>Delta</b></a>[^1]</td></tr></tbody></table>\n\n'
    + 'More [here](https://f.example/six).\n\n'
    + '[^1]: A table-only footnote citing [Epsilon](https://g.example/seven).';
  const render = async (markdown) => (await renderCard(siteMarkdownFromText(markdown, '/cards/v/s'))).html;
  const exchange = (markdown, a, b) => markdown.replace(a, '\u0000').replace(b, a).replace('\u0000', b);
  assert.equal(diffExternalLinks(canonicalExternalLinks(canonical), renderedExternalLinks(await render(canonical))), null);

  // different texts
  const differentText = await render(exchange(canonical, 'https://a.example/one', 'https://b.example/two'));
  assert.equal(diffExternalLinks(canonicalExternalLinks(canonical), renderedExternalLinks(differentText)).index, 0);
  // identical texts ("here" twice: an unordered comparison cannot see this,
  // Codex review round 3 on the December AI R&D update)
  const sameText = await render(exchange(canonical, 'https://c.example/three', 'https://f.example/six'));
  assert.deepEqual(
    diffExternalLinks(canonicalExternalLinks(canonical), renderedExternalLinks(sameText)),
    {
      where: 'body', index: 2, lengths: [6, 6],
      canonical: { text: 'here', href: 'https://c.example/three' },
      rendered: { text: 'here', href: 'https://f.example/six' },
    },
  );
  // a footnote's own links are compared under its label
  const noteMoved = await render(canonical.replace('https://g.example/seven', 'https://h.example/eight'));
  assert.equal(diffExternalLinks(canonicalExternalLinks(canonical), renderedExternalLinks(noteMoved)).where, 'footnote 1');
});

test('the canonical-Markdown lane reads every link serialization the renderer accepts', async () => {
  // equivalent forms must not raise false failures (Codex review round 3)
  const canonical = 'An inline <a href="https://a.example/x">anchor <i>here</i></a>, '
    + 'a [reference][ref], and a [Unicode path](https://b.example/é/[1]).\n\n'
    + '[ref]: https://c.example/ref';
  const { html } = await renderCard(siteMarkdownFromText(canonical, '/cards/v/s'));
  assert.deepEqual(canonicalExternalLinks(canonical).body.map(({ text }) => text), ['anchor here', 'reference', 'Unicode path']);
  assert.equal(diffExternalLinks(canonicalExternalLinks(canonical), renderedExternalLinks(html)), null);
  // …and an encoding change is a different URL, not an equivalent one
  // (Codex review round 4: %2C double-encoded as %252C)
  const encoded = 'The [Nissenbaum citation](https://n.example/a%2Cb).';
  const doubled = (await renderCard(siteMarkdownFromText(encoded.replace('%2C', '%252C'), '/cards/v/s'))).html;
  assert.deepEqual(diffExternalLinks(canonicalExternalLinks(encoded), renderedExternalLinks(doubled)).rendered, {
    text: 'Nissenbaum citation', href: 'https://n.example/a%252Cb',
  });
});

// Page anchors from a URL that names "whatever is current" (a pointer, a
// storage object) trust the archive to be current (D66). Each one is reviewed
// against the archived page of the print named by its SHA-1 prefix: a new
// anchor, or the re-onboarding of its target, fails here until someone checks
// the page again and updates the entry.
const REVIEWED_MUTABLE_PAGE_ANCHORS = [
  // Carbon §6 cites "Section 6.1 of the Gemini 4 Argon Safety & Security
  // Report"; archived p.203 opens §6 / §6.1 (re-checked 2026-12-21 on the
  // 2026-10-20 re-upload).
  'google-deepmind/gemini-4-carbon -> google-deepmind/gemini-4-argon@66e201355a8d#p-203 (source-url)',
  // Neon §6 cites the same section of the same report (2026-12-22)
  'google-deepmind/gemini-4-neon -> google-deepmind/gemini-4-argon@66e201355a8d#p-203 (source-url)',
  // Hydrogen §6 likewise (2026-12-22)
  'google-deepmind/gemini-4-hydrogen -> google-deepmind/gemini-4-argon@66e201355a8d#p-203 (source-url)',
];

test('every card re-points its links to hosted documents onto real archived pages', async (t) => {
  const index = archiveIndex();
  const rendered = new Map();
  for (const { vendor, slug, meta } of listCards()) {
    const id = `${vendor}/${slug}`;
    const options = { chips: meta.chips ?? {} };
    const assetBase = `${BASE}cards/${id}`;
    const plain = await renderCard(siteMarkdown(vendor, slug, assetBase), options);
    const html = (await renderCard(siteMarkdown(vendor, slug, assetBase), {
      ...options,
      archiveLinks: { index, base: BASE },
    })).html;
    rendered.set(id, { plain: plain.html, html });
  }
  assert.deepEqual(
    archiveDocuments().map(({ id }) => id).sort(),
    [...rendered.keys()].sort(),
    'every published card is an archive target',
  );

  // the committed expectation is current: a new card, a re-onboarded print,
  // a moved anchor or a citation that stopped resolving all change it
  const expectation = loadArchiveLinkExpectation();
  const current = archiveLinkExpectation(new Map([...rendered].map(([id, { plain }]) => [id, plain])));
  assert.deepEqual(staleDocumentFindings(expectation), [], `archived documents or their identities changed; review, then run: ${ARCHIVE_LINKS_UPDATE}`);
  assert.deepEqual(
    diffArchiveLinkRows(expectation.links, current.links),
    { missing: [], unexpected: [] },
    `site/archive-links.json is stale; review the change, then run: ${ARCHIVE_LINKS_UPDATE}`,
  );

  const sha = new Map(archiveDocuments().map(({ id, sha1 }) => [id, sha1.slice(0, 12)]));
  const targetIdCache = new Map();
  const targetIds = (target) => {
    if (!targetIdCache.has(target)) {
      targetIdCache.set(target, rendered.has(target) ? elementIds(rendered.get(target).html) : null);
    }
    return targetIdCache.get(target);
  };
  const totals = { archiveLinks: 0, pageAnchored: 0, priorRevision: 0 };
  const mutableAnchors = [];
  for (const [id, { plain, html }] of rendered) {
    const { findings, stats } = auditArchiveLinks(html, { index, base: BASE, targetIds, citingId: id });
    assert.deepEqual(findings, [], `${id}: ${JSON.stringify(findings, null, 2)}`);
    for (const key of Object.keys(totals)) totals[key] += stats[key];

    // independent of the site's own Markdown preparation: the page carries
    // exactly the canonical sections' (text, URL) links
    {
      const [vendor, slug] = id.split('/');
      const drift = diffExternalLinks(canonicalExternalLinks(stitchedMarkdown(vendor, slug)), renderedExternalLinks(html));
      assert.equal(drift, null, `${id}: rendered links differ from the canonical sections: ${JSON.stringify(drift)}`);
    }

    // every link projects back onto its own citation: same text, position and
    // original URL, so no destination is attached to the wrong citation
    assert.equal(
      diffLinkProjections(originalLinkProjection(plain), originalLinkProjection(html)),
      null,
      `${id}: a re-pointed link no longer matches its own citation`,
    );

    // the rewrite is exactly the set of hosted-document links, in order
    const hosted = collectArticleLinks(plain)
      .filter(({ href }) => resolveArchiveLink(href, index))
      .map(({ href }) => href);
    const originals = collectArticleLinks(html)
      .filter(({ classes }) => classes.includes('xdoc-src'))
      .map(({ href }) => href);
    assert.deepEqual(originals, hosted, `${id}: every hosted-document link is re-pointed once`);

    // the final DOM carries exactly the committed rows
    assert.deepEqual(
      diffArchiveLinkRows(
        expectation.links.filter(({ source }) => source === id),
        observedArchiveLinkRows(id, html, BASE),
      ),
      { missing: [], unexpected: [] },
      `${id}: rendered archive links differ from site/archive-links.json`,
    );

    // the L2 fragment lane is untouched by the rewrite
    const [vendor, slug] = id.split('/');
    const { artifact } = loadL2Artifact(vendor, slug);
    assert.deepEqual(auditL2Projection(html, artifact).findings, [], `${id}: L2 lane`);

    for (const link of collectArticleLinks(html)) {
      const match = link.attrs['data-archive-match'];
      if (!link.classes.includes('xdoc') || !link.href.includes('#')) continue;
      if (match === MATCH_KINDS.EXACT) continue; // the exact print: its pages are ours
      const [target, anchor] = link.href.slice(BASE.length).split('/#');
      mutableAnchors.push(`${id} -> ${target}@${sha.get(target)}#${anchor} (${match})`);
    }
  }
  assert.deepEqual(
    mutableAnchors.sort(),
    [...REVIEWED_MUTABLE_PAGE_ANCHORS].sort(),
    'a page anchor through a pointer or storage URL is new or its target was re-onboarded: '
      + 'check the cited content is on that archived page, then update REVIEWED_MUTABLE_PAGE_ANCHORS',
  );
  assert.ok(totals.archiveLinks > 0, 'the corpus must exercise links between archived documents');
  assert.ok(totals.pageAnchored > 0, 'the corpus must exercise page anchors');
  assert.ok(totals.priorRevision > 0, 'the corpus must exercise earlier prints');
  t.diagnostic(`audited ${JSON.stringify(totals)}`);
});

test('the stylesheet keeps page markers scrollable and the companion visible', async () => {
  const { readFileSync } = await import('node:fs');
  const css = readFileSync(new URL('../styles/global.css', import.meta.url), 'utf8')
    .replace(/\/\*[\s\S]*?\*\//g, '');
  // every rule that can select a page-marker anchor (not its ::before label),
  // at any width: a display:none target cannot be scrolled to, so links to
  // #p-N would open the page top (Codex review: the narrow tier hid them so)
  const rules = [...css.matchAll(/([^{}]+)\{([^{}]*)\}/g)].map(([, selector, body]) => ({
    selectors: selector.split(',').map((part) => part.trim()),
    body,
  }));
  const markerRules = rules.filter(({ selectors }) => selectors.some(
    (s) => /(\.pagemark|\[data-page|#p-|\[id\^?=["']?p-)/.test(s) && !/::?(before|after)\b/.test(s),
  ));
  assert.ok(markerRules.length > 0);
  for (const { selectors, body } of markerRules) {
    assert.doesNotMatch(body, /display\s*:\s*none/, `${selectors.join(', ')} hides page markers from fragment navigation`);
  }
  assert.ok(markerRules.some(({ body }) => /scroll-margin-top/.test(body)), 'page markers clear the sticky masthead');
  // the companion's arrow is CSS-only, so its rules are the only thing that
  // makes it visible: none may hide it, and it keeps --ink-soft contrast
  // (--ink-faint is 2.8:1). The rendered visual pass (dom_audit.py) checks the
  // computed result in a browser, sidenote clones included.
  // the icon: an SVG mask in the link's colour, text-sized (owner: the "↗"
  // character fell back to a thin system-font arrow)
  const icon = /a\.xdoc-src::after\s*\{([^}]*)\}/.exec(css)?.[1] ?? '';
  assert.match(icon, /content:\s*""/);
  assert.match(icon, /(^|[^-])mask:\s*url\("data:image\/svg\+xml,/);
  assert.match(icon, /background-color:\s*currentColor/);
  assert.match(icon, /width:\s*0\.[6-9]\d*em/);
  for (const { selectors, body } of rules.filter(({ selectors }) => selectors.some((s) => /xdoc-src/.test(s)))) {
    assert.doesNotMatch(
      body,
      /display\s*:\s*none|visibility\s*:\s*hidden|content\s*:\s*none|opacity\s*:\s*0(?![.\d])|font-size\s*:\s*0(?![.\d])|(^|[^-])(width|height)\s*:\s*0(?![.\d])/,
      `${selectors.join(', ')} hides the original-link companion`,
    );
  }
  const companion = /:is\(\.article, \.sidenote\) a\.xdoc-src\s*\{([^}]*)\}/.exec(css)?.[1] ?? '';
  assert.match(companion, /color:\s*var\(--ink-soft\)/);
  // text-sized and tappable (owner: the 0.72em superscript was too small)
  assert.doesNotMatch(companion, /font(-size)?\s*:[^;]*\b0?\.\d+em|vertical-align/);
  assert.match(companion, /padding:/);
});

test('each Markdown export lists exactly the archived documents its own text links to', () => {
  // the exports keep the publisher's URLs (they are the document as
  // published); a lookup names the archive's Markdown version of each linked
  // document this archive hosts — never the whole archive
  const siteRoot = 'https://example.test/ai-system-cards/';
  const expectation = loadArchiveLinkExpectation();
  const routes = new Set(listCards().map(({ vendor, slug }) => `${vendor}/${slug}`));
  const sectionRoutes = new Set(listCards().flatMap(({ vendor, slug }) => sectionGroups(vendor, slug)
    .map((g) => `${vendor}/${slug}/${g.slug}.md`)));
  const listed = (block) => [...block.matchAll(/\]\(https:\/\/example\.test\/ai-system-cards\/([^)]+)\)/g)].map((m) => m[1]);
  let withLookup = 0;
  for (const { vendor, slug } of listCards()) {
    const id = `${vendor}/${slug}`;
    const block = archiveLookupMarkdown(stitchedMarkdown(vendor, slug), { siteRoot });
    const cited = [...new Set(expectation.links.filter(({ source }) => source === id).map(({ target }) => target))].sort();
    const named = listed(block).filter((path) => path.endsWith('/card.md')).map((path) => path.slice(0, -'/card.md'.length)).sort();
    assert.deepEqual(named, cited, `${id}: the lookup names exactly the archived documents it links to`);
    for (const path of listed(block)) {
      assert.ok(path.endsWith('/card.md') ? routes.has(path.slice(0, -'/card.md'.length)) : sectionRoutes.has(path), `${id}: ${path} is a real export`);
    }
    if (block) withLookup += 1;
    else assert.equal(cited.length, 0);

    // the export's own text is untouched: the lookup is an inserted block
    const urls = { cardUrl: `${siteRoot}${id}/`, htmlUrl: `${siteRoot}${id}/` };
    const assetBase = `${siteRoot}cards/${id}`;
    assert.equal(
      portableMarkdown(vendor, slug, assetBase, { ...urls, archiveLookup: block }).replace(block ? `${block}\n\n` : '', ''),
      portableMarkdown(vendor, slug, assetBase, urls),
    );

    // a section's lookup covers only that section's links
    for (const group of sectionGroups(vendor, slug)) {
      const sectionBlock = archiveLookupMarkdown(group.md, { siteRoot, scope: 'section' });
      for (const path of listed(sectionBlock).filter((p) => p.endsWith('/card.md'))) {
        assert.ok(named.includes(path.slice(0, -'/card.md'.length)), `${id}/${group.slug}: ${path}`);
      }
      if (sectionBlock) assert.match(sectionBlock, /^## Linked documents also in this archive\n\nThis section links/);
      assert.equal(
        portableSectionMarkdown(vendor, slug, group, assetBase, { ...urls, archiveLookup: sectionBlock })
          .replace(sectionBlock ? `${sectionBlock}\n\n` : '', ''),
        portableSectionMarkdown(vendor, slug, group, assetBase, urls),
      );
    }
  }
  assert.ok(withLookup > 0);
});
