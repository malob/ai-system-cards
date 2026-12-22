// Inventory of links between archived documents, and the maintenance tool for
// their tracked expectation (experiment 24, D80).
//
//   node scripts/archive-link-inventory.mjs [--check-live [--fetch-sources]]
//     [--update [--init] [--accept-removals]] [--out DIR]
//
// Renders every card with the production renderer (no re-pointing), reads
// every link in the article, and classifies it against the archive index the
// site uses: a hosted document (how it was identified, which page), or an
// unresolved document link (any PDF, any publisher-CDN file, any
// document-like anthropic.com pointer).
//
// --check-live  verifies every identity over the network, exactly as declared.
//               Each card's source_url must answer 200 with the archived bytes
//               (a CDN redirect must land on the archived SHA-1; a storage
//               object's MD5 must match; any other host needs --fetch-sources,
//               which downloads it and compares SHA-1). Each canonical pointer
//               (and its anthropic.com /document twin) must serve the archived
//               SHA-1; each earlier print must still be served as itself, and
//               each of its pointers must serve it. Every cited anthropic.com
//               pointer the index does not resolve is probed in the form it is
//               cited: one that serves an archived print is an undeclared
//               identity, and a document-like one that cannot be checked
//               (error, timeout, non-2xx) is inconclusive. Both fail. A card's
//               meta.yaml `known_upstream_drift: { generation, reason }`
//               excuses exactly one thing: its storage object answering 200
//               with that recorded generation. Failures exit 1 and block
//               --update.
// --update      rewrites site/archive-links.json, which the site tests and the
//               built-page audit enforce. It prints every change, sorted into
//               additions, count changes, representation changes (same
//               citation, same card, new kind or anchor — e.g. a re-onboarded
//               print's citations becoming earlier-print links), citations
//               removed from the canon, and losses: an identity or citation
//               that no longer opens the same card. It refuses while an old
//               CDN print is not kept in prior_revisions, and refuses losses
//               unless --accept-removals is given. --init creates a missing
//               expectation.
// --out DIR     writes inventory.json and inventory.md (written even when
//               --update refuses, so the review material exists).
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

import {
  ARCHIVE_LINKS_PATH,
  archiveLinkExpectation,
  loadArchiveLinkExpectation,
  renderPlainCards,
  writeArchiveLinkExpectation,
} from '../src/lib/archive-link-expectations.js';
import {
  collectArticleLinks,
  contentHash,
  resolveArchiveLink,
  urlKey,
  CONTENT_ADDRESSED_PATHS,
} from '../src/lib/archive-links.js';
import { CARDS_ROOT } from '../src/lib/card-inventory.js';
import { archiveDocuments, archiveIndex, listCards } from '../src/lib/cards.js';

const args = process.argv.slice(2);
const flag = (name) => args.includes(name);
const outDir = flag('--out') ? args[args.indexOf('--out') + 1] : null;
const checkLive = flag('--check-live');
const update = flag('--update');

const DOCUMENT_LIKE = /(system-card(?!s)|risk-report|risk-update|safety[-_]report|fsf[-_]report)/i;
const POINTER_SHAPED = /^anthropic\.com\/[^/?]+(\?.*)?$/;
const index = archiveIndex();
const documents = archiveDocuments();
const metaById = new Map(listCards().map(({ vendor, slug, meta }) => [`${vendor}/${slug}`, meta]));
const archivedPrints = new Map();
for (const doc of documents) {
  archivedPrints.set(doc.sha1, `${doc.id} (archived bytes)`);
  for (const prior of doc.priorRevisions) archivedPrints.set(prior.sha1, `${doc.id} (${prior.label})`);
}

// --- classify every link ------------------------------------------------------

const plain = await renderPlainCards();
const hosted = [];
const unhosted = new Map();
const pointerCitations = new Map(); // urlKey → Set of cited hrefs (fragment stripped)
for (const [id, html] of plain) {
  for (const link of collectArticleLinks(html)) {
    if (!/^https?:/i.test(link.href ?? '')) continue;
    const target = resolveArchiveLink(link.href, index);
    if (target) {
      hosted.push({
        source: id,
        sourcePage: link.page,
        footnote: link.footnote,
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
    const key = urlKey(link.href);
    if (POINTER_SHAPED.test(key ?? '')) {
      const forms = pointerCitations.get(key) ?? new Set();
      forms.add(link.href.replace(/#.*$/, ''));
      pointerCitations.set(key, forms);
    }
    const hash = contentHash(link.href);
    const url = new URL(link.href);
    const pdf = /\.pdf$/i.test(url.pathname);
    const cdn = CONTENT_ADDRESSED_PATHS.has(url.hostname.toLowerCase());
    const pointer = /(^|\.)anthropic\.com$/i.test(url.hostname) && DOCUMENT_LIKE.test(url.pathname);
    if (!hash && !pdf && !cdn && !pointer) continue;
    const group = hash ? `print ${hash}` : key;
    const entry = unhosted.get(group) ?? { key: group, hrefs: new Set(), texts: new Set(), sources: new Set(), count: 0 };
    entry.hrefs.add(link.href);
    entry.texts.add(link.text);
    entry.sources.add(id);
    entry.count += 1;
    unhosted.set(group, entry);
  }
}

// --- live verification ----------------------------------------------------------

async function request(url, method = 'HEAD') {
  try {
    const response = await fetch(url, { method, redirect: 'follow', signal: AbortSignal.timeout(30_000) });
    const body = method === 'GET' ? Buffer.from(await response.arrayBuffer()) : null;
    return { status: response.status, url: response.url, headers: response.headers, body };
  } catch (error) {
    return { status: null, url: null, headers: null, body: null, error: String(error) };
  }
}

function pointerForms(pointer) {
  const url = new URL(pointer);
  const forms = [pointer];
  if (/^(www\.)?anthropic\.com$/i.test(url.host)) {
    const twin = url.pathname.startsWith('/document/')
      ? url.pathname.slice('/document'.length)
      : `/document${url.pathname}`;
    forms.push(`${url.protocol}//${url.host}${twin}${url.search}`);
  }
  return forms;
}

const live = [];
if (checkLive) {
  for (const doc of documents) {
    const meta = metaById.get(doc.id);
    const drift = meta.known_upstream_drift ?? null;
    const row = (fields) => live.push({ id: doc.id, excused: false, ...fields });
    const servesPrint = async (check, url, sha1) => {
      const result = await request(url);
      const served = result.url ? contentHash(result.url) : null;
      row({ check, url, status: result.status, served, ok: result.status === 200 && served === sha1 });
    };
    for (const pointer of doc.canonicalUrls ?? []) {
      for (const form of pointerForms(pointer)) await servesPrint('canonical pointer', form, doc.sha1);
    }
    // earlier prints have per-print URLs only on the content-addressed CDNs
    for (const prior of contentHash(doc.sourceUrl) ? doc.priorRevisions : []) {
      await servesPrint(`earlier print (${prior.label})`, `https://assets.claude.com/${prior.sha1}.pdf`, prior.sha1);
      for (const pointer of prior.pointers ?? []) {
        for (const form of pointerForms(pointer)) await servesPrint(`earlier-print pointer (${prior.label})`, form, prior.sha1);
      }
    }
    if (contentHash(doc.sourceUrl)) {
      await servesPrint('source URL', doc.sourceUrl, doc.sha1);
      continue;
    }
    const local = readFileSync(join(CARDS_ROOT, ...doc.id.split('/'), 'source.pdf'));
    const result = await request(doc.sourceUrl);
    const md5 = /md5=([^,\s]+)/.exec(result.headers?.get('x-goog-hash') ?? '')?.[1] ?? null;
    const generation = result.headers?.get('x-goog-generation') ?? null;
    let ok = false;
    let how = 'no content hash';
    if (result.status === 200 && md5) {
      ok = md5 === createHash('md5').update(local).digest('base64');
      how = 'storage MD5';
    } else if (result.status === 200 && flag('--fetch-sources')) {
      const fetched = await request(doc.sourceUrl, 'GET');
      ok = fetched.status === 200 && createHash('sha1').update(fetched.body ?? '').digest('hex') === doc.sha1;
      how = 'downloaded SHA-1';
    }
    // the documented drift excuses only itself: this storage object, answering
    // 200, at the generation recorded when the drift was noted
    const excused = !ok && result.status === 200 && drift !== null
      && String(drift.generation) === String(generation);
    live.push({
      id: doc.id, check: `source URL (${how}${how === 'no content hash' ? '; pass --fetch-sources' : ''})`,
      url: doc.sourceUrl, status: result.status, generation, ok, excused, excuse: excused ? drift.reason : null,
    });
  }
  // Every cited anthropic.com pointer the index does not resolve, probed in the
  // form it is cited: serving an archived print means an undeclared identity.
  for (const [key, forms] of pointerCitations) {
    for (const form of forms) {
      const result = await request(form);
      const served = result.url ? contentHash(result.url) : null;
      const entry = unhosted.get(key);
      if (entry && served) entry.serves = served;
      if (served && archivedPrints.has(served)) {
        live.push({
          id: archivedPrints.get(served), check: 'undeclared pointer', url: form, status: result.status,
          served, ok: false, excused: false,
        });
      } else if ((result.status === null || result.status >= 400) && DOCUMENT_LIKE.test(key)) {
        live.push({
          id: '(unresolved citation)', check: 'inconclusive document pointer', url: form, status: result.status,
          served: null, ok: false, excused: false,
        });
      }
    }
  }
}
const liveFailures = live.filter(({ ok, excused }) => !ok && !excused);

// --- the tracked expectation ----------------------------------------------------

let refused = null;
const changes = { added: [], count: [], changed: [], removedFromCanon: [], lost: [], problems: [] };
if (update) {
  if (liveFailures.length) {
    refused = 'the live check failed (see liveFailures)';
  } else if (!existsSync(ARCHIVE_LINKS_PATH) && !flag('--init')) {
    refused = `${ARCHIVE_LINKS_PATH} is missing; pass --init to create it`;
  } else {
    const previous = existsSync(ARCHIVE_LINKS_PATH) ? loadArchiveLinkExpectation() : { documents: [], links: [] };
    const next = archiveLinkExpectation(plain);
    const opens = (href) => resolveArchiveLink(href, index)?.id ?? null;
    const describe = (row) => `${row.source} → ${row.target}${row.anchor ? `#${row.anchor}` : ''} `
      + `(${row.match} ×${row.count}) ${row.original}`;

    // identities: everything that opened a card must still open that card
    for (const was of previous.documents) {
      const now = next.documents.find((doc) => doc.id === was.id);
      if (!now) {
        changes.lost.push(`${was.id}: the card is gone`);
        continue;
      }
      if (contentHash(was.sourceUrl) && index.byHash.get(was.sha1)?.document.id !== was.id) {
        changes.problems.push(
          `${was.id}: its print ${was.sha1.slice(0, 12)}… was replaced; add { sha1: ${was.sha1}, label: … } `
          + 'to its meta.yaml prior_revisions so citations of that print keep opening the archive',
        );
      }
      const urls = [
        ['source_url', was.sourceUrl],
        ...(was.canonicalUrls ?? []).map((href) => ['canonical_urls', href]),
        ...(was.priorPointers ?? []).map((href) => ['prior_revisions pointer', href]),
      ];
      for (const [field, href] of urls) {
        if (href && opens(href) !== was.id) changes.lost.push(`${was.id}: ${field} ${href} no longer opens it`);
      }
      for (const sha of was.priorRevisions ?? []) {
        if (index.byHash.get(sha)?.document.id !== was.id) changes.lost.push(`${was.id}: earlier print ${sha} no longer opens it`);
      }
    }

    // citations, keyed by (citing card, original URL)
    const key = (row) => `${row.source} ${row.original}`;
    const before = new Map(previous.links.map((row) => [key(row), row]));
    const after = new Map(next.links.map((row) => [key(row), row]));
    for (const [k, was] of before) {
      const now = after.get(k);
      if (!now) {
        if (opens(was.original) === was.target) changes.removedFromCanon.push(describe(was));
        else changes.lost.push(`citation no longer opens ${was.target}: ${describe(was)}`);
      } else if (now.target !== was.target) {
        changes.lost.push(`citation now opens ${now.target} instead of ${was.target}: ${describe(was)}`);
      } else if (now.match !== was.match || now.anchor !== was.anchor) {
        changes.changed.push(`${describe(was)} → ${now.match}${now.anchor ? ` #${now.anchor}` : ''}`);
      } else if (now.count !== was.count) {
        changes.count.push(`${describe(was)} → ×${now.count}`);
      }
    }
    for (const [k, now] of after) if (!before.has(k)) changes.added.push(describe(now));

    if (changes.problems.length) {
      refused = 'a replaced CDN print is not kept in prior_revisions';
    } else if (changes.lost.length && !flag('--accept-removals')) {
      refused = 'identities or citations would stop opening their card; re-run with --accept-removals once each loss is intended';
    } else {
      writeArchiveLinkExpectation(next);
    }
  }
}

// --- the human-readable inventory -----------------------------------------------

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
  update: update ? { refused, changes } : null,
};

const md = (value) => String(value ?? '').replace(/\|/g, '\\|');
const where = (link) => (link.footnote ? 'fn' : link.sourcePage ?? '');
const lines = [
  '# Links between archived documents — inventory',
  '',
  `Generated ${report.generated} by \`node site/scripts/archive-link-inventory.mjs`
    + `${checkLive ? ' --check-live' : ''}\` over the canonical sections (no re-pointing).`,
  '',
  `**${report.totals.hostedLinks}** links name a document the archive hosts `
    + `(${Object.entries(report.totals.byMatch).map(([k, v]) => `${v} ${k}`).join(', ')}); `
    + `${report.totals.pageAnchored} open a page marker. `
    + `${report.totals.unhostedDocumentLinks} further links name documents the archive does not host. `
    + 'Page "fn" = a link inside a footnote definition.',
  '',
  '## Archive identities',
  '',
  '| card | SHA-1 (CDN path key) | canonical pointers | earlier prints |',
  '| --- | --- | --- | --- |',
  ...report.archive.map((doc) => `| ${doc.id} | \`${doc.sha1.slice(0, 12)}…\` | ${doc.canonicalUrls.join('<br>') || `source: ${doc.sourceUrl}`} | `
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
  ...hosted.filter(({ requestedPage }) => requestedPage).map((l) => `| ${l.source} | ${where(l)} | ${md(l.text)} | `
    + `\`${md(l.href)}\` | ${l.anchoredPage ? `${l.target} #p-${l.anchoredPage}` : `${l.target} (top)`} |`),
  '',
  ...(checkLive ? [
    '## Live check',
    '',
    '| card | check | URL | result |',
    '| --- | --- | --- | --- |',
    ...live.map((row) => `| ${row.id} | ${md(row.check)} | \`${md(row.url)}\` | `
      + `${row.ok ? 'ok' : row.excused ? `drift, excused: ${md(row.excuse)}` : '**FAIL**'} `
      + `(HTTP ${row.status}${row.served ? `, serves \`${row.served.slice(0, 8)}…\`` : ''}`
      + `${row.generation ? `, generation ${row.generation}` : ''}) |`),
    '',
  ] : []),
  '## Document links the archive does not host',
  '',
  'Every unresolved link to a PDF, a publisher-CDN file or a document-like anthropic.com '
    + 'pointer, grouped by print (CDN hash) or URL. A print is matched by its hash alone, so '
    + 'these start opening the archive automatically when a card with those bytes is added; '
    + 'a pointer or another URL form needs the new card to declare it.',
  '',
  `| links | print or URL | link text (sample) | citing cards${checkLive ? ' | serves' : ''} |`,
  `| ---: | --- | --- | ---${checkLive ? ' | ---' : ''} |`,
  ...unhostedRows.map((row) => `| ${row.count} | \`${md(row.key)}\` | ${md(row.texts.slice(0, 2).join(' / '))} | `
    + `${row.sources.join(', ')}${checkLive ? ` | ${row.serves ? `\`${row.serves.slice(0, 8)}…\`` : ''}` : ''} |`),
  '',
  '## Every hosted-document link',
  '',
  '| citing card | page | link text | identified by | target |',
  '| --- | ---: | --- | --- | --- |',
  ...hosted.map((l) => `| ${l.source} | ${where(l)} | ${md(l.text)} | ${l.match}`
    + `${l.priorPrint ? ` (${l.priorPrint})` : ''} | ${l.target}${l.anchoredPage ? ` #p-${l.anchoredPage}` : ''} |`),
  '',
];

if (outDir) {
  mkdirSync(outDir, { recursive: true });
  writeFileSync(join(outDir, 'inventory.json'), `${JSON.stringify(report, null, 2)}\n`);
  writeFileSync(join(outDir, 'inventory.md'), lines.join('\n'));
}

if (update) {
  const sections = [
    ['+ added', changes.added], ['~ count', changes.count], ['~ changed', changes.changed],
    ['- removed from canon', changes.removedFromCanon], ['! LOST', changes.lost], ['! PROBLEM', changes.problems],
  ];
  for (const [label, items] of sections) for (const item of items) console.log(`${label}: ${item}`);
  console.log(refused ? `not updating: ${refused}` : `wrote ${ARCHIVE_LINKS_PATH}`);
}
console.log(JSON.stringify({
  totals: report.totals,
  liveFailures: liveFailures.map(({ id, check, url }) => `${id}: ${check} ${url}`),
  liveExcused: live.filter(({ ok, excused }) => !ok && excused).map(({ id, check }) => `${id}: ${check}`),
}, null, 2));
if (liveFailures.length || refused) process.exitCode = 1;
