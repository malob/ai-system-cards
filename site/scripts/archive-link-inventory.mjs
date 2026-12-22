// Inventory of links between archived documents, and the maintenance tool for
// their tracked expectation (experiment 24, D80).
//
//   node scripts/archive-link-inventory.mjs [--check-live] [--update [--init] [--accept-removals]] [--out DIR]
//
// Renders every card with the production renderer (no re-pointing), reads
// every link in the article, and classifies it against the archive index the
// site uses: a hosted document (how it was identified, which page), or a
// document-like link the archive does not host yet.
//
// --check-live  verifies every identity over the network, exactly as declared:
//               each canonical pointer (and its anthropic.com /document twin)
//               must answer 200 and serve the archived SHA-1; each earlier
//               print must still be served; each storage object's MD5 must
//               match the archived bytes; and no undeclared anthropic.com
//               pointer may serve an archived print. A card's meta.yaml
//               `known_upstream_drift` (a reason) excuses its own drift. Any
//               other failure exits 1 and blocks --update.
// --update      rewrites site/archive-links.json, which the site tests and the
//               built-page audit enforce. It refuses while a re-onboarded
//               card's replaced print is missing from its prior_revisions, and
//               refuses any removed identity or citation row unless
//               --accept-removals is given (review them first; they are
//               printed). --init is required when no expectation exists yet.
// --out DIR     writes inventory.json and inventory.md (a review aid: every
//               hosted link with its source page, and every unresolved
//               document link).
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
  diffArchiveLinkRows,
  resolveArchiveLink,
  urlKey,
} from '../src/lib/archive-links.js';
import { CARDS_ROOT } from '../src/lib/card-inventory.js';
import { archiveDocuments, archiveIndex, listCards } from '../src/lib/cards.js';

const args = process.argv.slice(2);
const flag = (name) => args.includes(name);
const outDir = flag('--out') ? args[args.indexOf('--out') + 1] : null;
const checkLive = flag('--check-live');
const update = flag('--update');

const DOCUMENT_LIKE = /(system-card(?!s)|risk-report|risk-update|safety[-_]report|fsf[-_]report)/i;
const POINTER_SHAPED = /^anthropic\.com\/[^/?]+$/;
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
const pointerShaped = new Map();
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
    if (POINTER_SHAPED.test(key ?? '')) pointerShaped.set(key, (pointerShaped.get(key) ?? 0) + 1);
    const hash = contentHash(link.href);
    const url = new URL(link.href);
    const pdf = /\.pdf$/i.test(url.pathname);
    const pointer = /(^|\.)anthropic\.com$/i.test(url.hostname) && DOCUMENT_LIKE.test(url.pathname);
    if (!hash && !(pdf && DOCUMENT_LIKE.test(url.pathname)) && !pointer) continue;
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

async function head(url) {
  try {
    const response = await fetch(url, { method: 'HEAD', redirect: 'follow' });
    return { status: response.status, url: response.url, headers: response.headers };
  } catch (error) {
    return { status: null, url: null, headers: null, error: String(error) };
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
    const excuse = typeof meta.known_upstream_drift === 'string' ? meta.known_upstream_drift : null;
    const row = (fields) => live.push({ id: doc.id, excuse, ...fields });
    for (const pointer of doc.canonicalUrls ?? []) {
      for (const form of pointerForms(pointer)) {
        const result = await head(form);
        const served = result.url ? contentHash(result.url) : null;
        row({ check: 'canonical pointer', url: form, status: result.status, served, ok: result.status === 200 && served === doc.sha1 });
      }
    }
    if (contentHash(doc.sourceUrl)) {
      for (const prior of doc.priorRevisions) {
        const url = `https://assets.claude.com/${prior.sha1}.pdf`;
        const result = await head(url);
        row({
          check: `earlier print (${prior.label})`, url, status: result.status,
          bytes: Number(result.headers?.get('content-length')) || null, ok: result.status === 200,
        });
      }
    } else {
      const result = await head(doc.sourceUrl);
      const remote = /md5=([^,\s]+)/.exec(result.headers?.get('x-goog-hash') ?? '')?.[1] ?? null;
      const local = createHash('md5')
        .update(readFileSync(join(CARDS_ROOT, ...doc.id.split('/'), 'source.pdf')))
        .digest('base64');
      row({
        check: 'source object', url: doc.sourceUrl, status: result.status,
        generation: result.headers?.get('x-goog-generation') ?? null,
        ok: result.status === 200 && remote !== null && remote === local,
      });
    }
  }
  // An anthropic.com pointer that serves an archived print but is not
  // declared would leave its citations external: that is drift too.
  for (const [key, count] of pointerShaped) {
    const result = await head(`https://${key}`);
    const served = result.url ? contentHash(result.url) : null;
    const entry = unhosted.get(key);
    if (entry) entry.serves = served;
    if (served && archivedPrints.has(served)) {
      live.push({
        id: archivedPrints.get(served), excuse: null, check: `undeclared pointer (${count} citations)`,
        url: `https://${key}`, status: result.status, served, ok: false,
      });
    }
  }
}
const liveFailures = live.filter(({ ok, excuse }) => !ok && !excuse);

// --- the tracked expectation ----------------------------------------------------

if (update) {
  if (liveFailures.length) {
    console.error('not updating: the live check failed (see liveFailures below)');
  } else if (!existsSync(ARCHIVE_LINKS_PATH) && !flag('--init')) {
    console.error(`${ARCHIVE_LINKS_PATH} is missing; pass --init to create it`);
    process.exit(1);
  } else {
    const previous = existsSync(ARCHIVE_LINKS_PATH) ? loadArchiveLinkExpectation() : { documents: [], links: [] };
    const next = archiveLinkExpectation(plain);
    const nowById = new Map(next.documents.map((doc) => [doc.id, doc]));
    const problems = [];
    const removals = [];
    for (const was of previous.documents) {
      const now = nowById.get(was.id);
      if (!now) {
        removals.push(`${was.id}: the card is gone`);
        continue;
      }
      // A re-onboarded CDN card (D66): citations of the print it replaced must
      // keep opening the archive, so that print must become an earlier print.
      if (contentHash(now.sourceUrl) && was.sha1 !== now.sha1 && !now.priorRevisions.includes(was.sha1)) {
        problems.push(
          `${was.id} now has different bytes (${was.sha1.slice(0, 12)}… → ${now.sha1.slice(0, 12)}…): add `
          + `{ sha1: ${was.sha1}, label: … } to its meta.yaml prior_revisions so citations of that print `
          + 'keep opening the archive',
        );
      }
      for (const pointer of was.canonicalUrls ?? []) {
        if (!now.canonicalUrls.includes(pointer)) removals.push(`${was.id}: canonical_urls lost ${pointer}`);
      }
      for (const sha of was.priorRevisions ?? []) {
        if (!now.priorRevisions.includes(sha) && now.sha1 !== sha) removals.push(`${was.id}: prior_revisions lost ${sha}`);
      }
      if (was.sourceUrl !== undefined && was.sourceUrl !== now.sourceUrl) {
        removals.push(`${was.id}: source_url changed from ${was.sourceUrl}`);
      }
    }
    const { missing, unexpected } = diffArchiveLinkRows(previous.links, next.links);
    const describe = (row) => `${row.source} → ${row.target}${row.anchor ? `#${row.anchor}` : ''} `
      + `(${row.match} ×${row.count}) ${row.original}`;
    for (const row of missing) removals.push(`citation row gone: ${describe(row)}`);
    for (const row of unexpected) console.log(`+ ${describe(row)}`);
    for (const line of removals) console.log(`- ${line}`);
    if (problems.length) {
      for (const line of problems) console.error(line);
      process.exit(1);
    }
    if (removals.length && !flag('--accept-removals')) {
      console.error('not updating: identities or citations were removed (listed with "-"); '
        + 're-run with --accept-removals once each is intended');
      process.exit(1);
    }
    writeArchiveLinkExpectation(next);
    console.log(`wrote ${ARCHIVE_LINKS_PATH}`);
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
      + `${row.ok ? 'ok' : row.excuse ? `drift, excused: ${md(row.excuse)}` : '**FAIL**'} `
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
  ...hosted.map((l) => `| ${l.source} | ${where(l)} | ${md(l.text)} | ${l.match}`
    + `${l.priorPrint ? ` (${l.priorPrint})` : ''} | ${l.target}${l.anchoredPage ? ` #p-${l.anchoredPage}` : ''} |`),
  '',
];

if (outDir) {
  mkdirSync(outDir, { recursive: true });
  writeFileSync(join(outDir, 'inventory.json'), `${JSON.stringify(report, null, 2)}\n`);
  writeFileSync(join(outDir, 'inventory.md'), lines.join('\n'));
}
console.log(JSON.stringify({
  totals: report.totals,
  liveFailures: liveFailures.map(({ id, check, url }) => `${id}: ${check} ${url}`),
  liveExcused: live.filter(({ ok, excuse }) => !ok && excuse).map(({ id, check }) => `${id}: ${check}`),
}, null, 2));
if (liveFailures.length || (update && liveFailures.length)) process.exitCode = 1;
