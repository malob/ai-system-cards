// Inventory of links between archived documents (experiment 24, D80).
//
//   node scripts/archive-link-inventory.mjs [--update] [--out DIR] [--check-live]
//
// --update rewrites site/archive-links.json, the tracked expectation the site
// tests and the built-page audit enforce: run it whenever a card is added or
// re-onboarded, and review its diff with the change that caused it.
// Renders every card with the production renderer (no re-pointing), reads
// every http(s) link in the article, and classifies it against the archive
// index the site uses: a hosted document (how it was identified, which page),
// or a document-like link the archive does not host yet. --check-live
// re-verifies, over the network, that every alias still names the archived
// bytes: each canonical pointer (both /slug and /document/slug) redirects to
// the archived SHA-1, each earlier print is still served, and each storage
// object's MD5 matches. Writes inventory.json and inventory.md to --out.
import { createHash } from 'node:crypto';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

import { contentHash, resolveArchiveLink, urlKey, collectArticleLinks } from '../src/lib/archive-links.js';
import { existsSync } from 'node:fs';

import {
  ARCHIVE_LINKS_PATH,
  archiveLinkExpectation,
  loadArchiveLinkExpectation,
  renderPlainCards,
  writeArchiveLinkExpectation,
} from '../src/lib/archive-link-expectations.js';
import { CARDS_ROOT } from '../src/lib/card-inventory.js';
import { archiveDocuments, archiveIndex, listCards } from '../src/lib/cards.js';

const args = process.argv.slice(2);
const outDir = args.includes('--out') ? args[args.indexOf('--out') + 1] : null;
const checkLive = args.includes('--check-live');
const update = args.includes('--update');

const DOCUMENT_LIKE = /(system-card(?!s)|risk-report|risk-update|safety[-_]report|fsf[-_]report)/i;
const index = archiveIndex();
const documents = archiveDocuments();
const hosted = [];
const unhosted = new Map();

const plain = await renderPlainCards();
if (update) {
  // A re-onboarded card (D66) changes its SHA-1; other cards' citations of
  // the print it replaced must keep opening the archive, so the old SHA-1 has
  // to be one of its prior_revisions before the expectation may move on.
  const previous = existsSync(ARCHIVE_LINKS_PATH) ? loadArchiveLinkExpectation() : { documents: [] };
  const now = new Map(documents.map((doc) => [doc.id, doc]));
  const forgotten = previous.documents.filter(({ id, sha1 }) => (
    now.has(id) && now.get(id).sha1 !== sha1
    && !now.get(id).priorRevisions.some((prior) => prior.sha1 === sha1)
  ));
  if (forgotten.length) {
    for (const { id, sha1 } of forgotten) {
      console.error(
        `${id} now has different bytes (${sha1.slice(0, 12)}… → ${now.get(id).sha1.slice(0, 12)}…): `
        + `add the old print to its meta.yaml prior_revisions ({ sha1: ${sha1}, label: … }) `
        + 'so citations of it keep opening the archive, then re-run --update.',
      );
    }
    process.exit(1);
  }
  writeArchiveLinkExpectation(archiveLinkExpectation(plain));
  console.log(`wrote ${ARCHIVE_LINKS_PATH}`);
}
for (const [id, html] of plain) {
  for (const link of collectArticleLinks(html)) {
    if (!/^https?:/i.test(link.href ?? '')) continue;
    const target = resolveArchiveLink(link.href, index);
    if (target) {
      hosted.push({
        source: id,
        sourcePage: link.page,
        text: link.text,
        href: link.href,
        target: target.id,
        match: target.kind,
        priorPrint: target.priorLabel,
        requestedPage: target.requestedPage,
        anchoredPage: target.page,
      });
      continue;
    }
    const hash = contentHash(link.href);
    const url = new URL(link.href);
    const pdf = /\.pdf$/i.test(url.pathname);
    const pointer = /(^|\.)anthropic\.com$/i.test(url.hostname) && DOCUMENT_LIKE.test(url.pathname);
    if (!hash && !(pdf && DOCUMENT_LIKE.test(url.pathname)) && !pointer) continue;
    const key = hash ? `print ${hash}` : urlKey(link.href);
    const entry = unhosted.get(key) ?? { key, hrefs: new Set(), texts: new Set(), sources: new Set(), count: 0 };
    entry.hrefs.add(link.href);
    entry.texts.add(link.text);
    entry.sources.add(id);
    entry.count += 1;
    unhosted.set(key, entry);
  }
}

async function head(url) {
  try {
    const response = await fetch(url, { method: 'HEAD', redirect: 'follow' });
    return { status: response.status, url: response.url, headers: response.headers };
  } catch (error) {
    return { status: null, url: null, error: String(error) };
  }
}

const live = [];
if (checkLive) {
  for (const doc of documents) {
    const meta = listCards().find(({ vendor, slug }) => `${vendor}/${slug}` === doc.id).meta;
    for (const pointer of meta.canonical_urls ?? []) {
      const { pathname } = new URL(pointer);
      for (const form of [`https://anthropic.com${pathname}`, `https://www.anthropic.com/document${pathname}`]) {
        const result = await head(form);
        const served = result.url ? contentHash(result.url) : null;
        live.push({ id: doc.id, check: 'canonical pointer', url: form, status: result.status, served, ok: served === doc.sha1 });
      }
    }
    for (const prior of meta.prior_revisions ?? []) {
      const url = `https://assets.claude.com/${prior.sha1}.pdf`;
      const result = await head(url);
      live.push({
        id: doc.id, check: `earlier print (${prior.label})`, url, status: result.status,
        bytes: Number(result.headers?.get('content-length')) || null, ok: result.status === 200,
      });
    }
    if (meta.source_url && /storage\.googleapis\.com/.test(meta.source_url)) {
      const result = await head(meta.source_url);
      const remote = /md5=([^,\s]+)/.exec(result.headers?.get('x-goog-hash') ?? '')?.[1] ?? null;
      const local = createHash('md5')
        .update(readFileSync(join(CARDS_ROOT, ...doc.id.split('/'), 'source.pdf')))
        .digest('base64');
      live.push({
        id: doc.id, check: 'storage object', url: meta.source_url, status: result.status,
        generation: result.headers?.get('x-goog-generation') ?? null, ok: remote === local,
      });
    }
  }
  for (const entry of unhosted.values()) {
    if (entry.key.startsWith('print ') || !/^anthropic\.com\//.test(entry.key)) continue;
    const result = await head(`https://${entry.key}`);
    entry.serves = result.url ? contentHash(result.url) : null;
  }
}

const bySourceTarget = new Map();
for (const link of hosted) {
  const key = `${link.source} → ${link.target}`;
  const row = bySourceTarget.get(key) ?? { source: link.source, target: link.target, total: 0, kinds: {} };
  row.total += 1;
  row.kinds[link.match] = (row.kinds[link.match] ?? 0) + 1;
  bySourceTarget.set(key, row);
}
const unhostedRows = [...unhosted.values()]
  .map((entry) => ({ ...entry, hrefs: [...entry.hrefs], texts: [...entry.texts], sources: [...entry.sources] }))
  .sort((a, b) => b.count - a.count || a.key.localeCompare(b.key));

const report = {
  generated: new Date().toISOString().slice(0, 10),
  archive: documents.map(({ id, title, sha1, sourceUrl, canonicalUrls, priorRevisions, pages }) => ({
    id, title, sha1, sourceUrl, canonicalUrls: canonicalUrls ?? [],
    priorRevisions, markedPages: pages.length,
  })),
  totals: {
    hostedLinks: hosted.length,
    pageAnchored: hosted.filter(({ anchoredPage }) => anchoredPage).length,
    byMatch: Object.fromEntries(Object.entries(Object.groupBy(hosted, ({ match }) => match))
      .map(([match, links]) => [match, links.length])),
    unhostedDocumentLinks: unhostedRows.reduce((sum, { count }) => sum + count, 0),
  },
  bySourceTarget: [...bySourceTarget.values()].sort((a, b) => a.source.localeCompare(b.source) || a.target.localeCompare(b.target)),
  hosted,
  unhosted: unhostedRows,
  live: checkLive ? live : null,
};

const md = (value) => String(value ?? '').replace(/\|/g, '\\|');
const lines = [
  '# Links between archived documents — inventory',
  '',
  `Generated ${report.generated} by \`node site/scripts/archive-link-inventory.mjs`
    + `${checkLive ? ' --check-live' : ''}\` over the canonical sections (no re-pointing).`,
  '',
  `**${report.totals.hostedLinks}** links name a document the archive hosts `
    + `(${Object.entries(report.totals.byMatch).map(([k, v]) => `${v} ${k}`).join(', ')}); `
    + `${report.totals.pageAnchored} open a page marker. `
    + `${report.totals.unhostedDocumentLinks} further links name documents the archive does not host.`,
  '',
  '## Archive identities',
  '',
  '| card | SHA-1 (CDN path key) | canonical pointers | earlier prints |',
  '| --- | --- | --- | --- |',
  ...report.archive.map((doc) => `| ${doc.id} | \`${doc.sha1.slice(0, 12)}…\` | ${doc.canonicalUrls.join('<br>') || `storage object: ${doc.sourceUrl}`} | `
    + `${doc.priorRevisions.map((p) => `\`${p.sha1.slice(0, 8)}…\` ${p.label}`).join('; ') || '—'} |`),
  '',
  '## Citing card → cited card',
  '',
  '| citing card | cited card | links | identified by |',
  '| --- | --- | ---: | --- |',
  ...report.bySourceTarget.map((row) => `| ${row.source} | ${row.target} | ${row.total} | `
    + `${Object.entries(row.kinds).map(([k, v]) => `${k} ${v}`).join(', ')} |`),
  '',
  '## Page-anchored links',
  '',
  '| citing card | source page | link text | original | archive page |',
  '| --- | ---: | --- | --- | --- |',
  ...hosted.filter(({ requestedPage }) => requestedPage).map((l) => `| ${l.source} | ${l.sourcePage ?? ''} | ${md(l.text)} | `
    + `\`${md(l.href)}\` | ${l.anchoredPage ? `${l.target} #p-${l.anchoredPage}` : `${l.target} (top)`} |`),
  '',
  ...(checkLive ? [
    '## Live check',
    '',
    '| card | check | URL | result |',
    '| --- | --- | --- | --- |',
    ...live.map((row) => `| ${row.id} | ${md(row.check)} | \`${md(row.url)}\` | ${row.ok ? 'ok' : '**drift**'} `
      + `(HTTP ${row.status}${row.served ? `, serves \`${row.served.slice(0, 8)}…\`` : ''}`
      + `${row.bytes ? `, ${row.bytes} bytes` : ''}${row.generation ? `, generation ${row.generation}` : ''}) |`),
    '',
  ] : []),
  '## Document links the archive does not host',
  '',
  'Grouped by print (CDN hash) or URL. A print is matched by its hash alone, so these '
    + 'links start opening the archive automatically when a card with those bytes (or that '
    + 'canonical pointer) is added.',
  '',
  `| links | print or URL | link text (sample) | citing cards${checkLive ? ' | pointer serves' : ''} |`,
  `| ---: | --- | --- | ---${checkLive ? ' | ---' : ''} |`,
  ...unhostedRows.map((row) => `| ${row.count} | \`${md(row.key)}\` | ${md(row.texts.slice(0, 2).join(' / '))} | `
    + `${row.sources.join(', ')}${checkLive ? ` | ${row.serves ? `\`${row.serves.slice(0, 8)}…\`` : ''}` : ''} |`),
  '',
  '## Every hosted-document link',
  '',
  '| citing card | page | link text | identified by | target |',
  '| --- | ---: | --- | --- | --- |',
  ...hosted.map((l) => `| ${l.source} | ${l.sourcePage ?? ''} | ${md(l.text)} | ${l.match}`
    + `${l.priorPrint ? ` (${l.priorPrint})` : ''} | ${l.target}${l.anchoredPage ? ` #p-${l.anchoredPage}` : ''} |`),
  '',
];

if (outDir) {
  mkdirSync(outDir, { recursive: true });
  writeFileSync(join(outDir, 'inventory.json'), `${JSON.stringify(report, null, 2)}\n`);
  writeFileSync(join(outDir, 'inventory.md'), lines.join('\n'));
}
console.log(JSON.stringify({ totals: report.totals, liveDrift: live.filter(({ ok }) => !ok).map(({ id, check }) => `${id}: ${check}`) }, null, 2));
