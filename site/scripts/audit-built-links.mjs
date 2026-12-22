import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

import { auditPageHtml } from '../src/lib/article-dom.js';
import {
  auditArchiveLinks,
  diffArchiveLinkRows,
  diffLinkProjections,
  elementIds,
  observedArchiveLinkRows,
  originalLinkProjection,
} from '../src/lib/archive-links.js';
import {
  canonicalExternalLinks,
  diffExternalLinks,
  loadArchiveLinkExpectation,
  renderPlainCards,
  renderedExternalLinks,
  staleDocumentFindings,
} from '../src/lib/archive-link-expectations.js';
import { listCardIds } from '../src/lib/card-inventory.js';
import { archiveIndex, stitchedMarkdown } from '../src/lib/cards.js';
import {
  auditBuiltSourceProjectionAssets,
  auditSourceProjectionPageHtml,
  loadSourceProjectionAuthority,
} from '../src/lib/source-projection.js';

const SITE_ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
// This is intentionally an independent deployment expectation. If Astro's
// configured base moves, the final-DOM authority audit must be updated with it
// instead of silently accepting whatever URL the renderer happened to emit.
const SITE_BASE = '/ai-system-cards';
const SITE_ORIGIN = 'https://malob.github.io';
const cardIds = listCardIds();
const failures = [];
let ids = 0;
let internalLinks = 0;
let pageMarkers = 0;
let renderedFigures = 0;
let builtFigureAssets = 0;
let archiveLinks = 0;
let archivePageAnchors = 0;
const index = archiveIndex();
// The committed expectation (site/archive-links.json): the final DOM must
// carry exactly its rows, and it must describe the archived bytes it was made
// from — a re-onboarded card fails here until the reviewed file is updated.
const expectation = loadArchiveLinkExpectation();
const staleDocuments = staleDocumentFindings(expectation);
if (staleDocuments.length) failures.push({ archiveLinkExpectation: staleDocuments });
// Each card rendered without re-pointing: every built link must project back
// onto its own citation (same text, position and original URL), so a
// destination attached to the wrong citation fails even when every target
// exists and every URL count matches.
const plainArticles = await renderPlainCards({ assetBaseFor: (id) => `${SITE_BASE}/cards/${id}` });
const builtIds = new Map();
// IDs of a built card page, or null when the route was not built: links
// between archived documents must land on a real route and, when they name a
// page, on that page's own marker (D80).
function builtTargetIds(cardId) {
  if (!builtIds.has(cardId)) {
    const path = join(SITE_ROOT, 'dist', ...cardId.split('/'), 'index.html');
    builtIds.set(cardId, existsSync(path) ? elementIds(readFileSync(path, 'utf8')) : null);
  }
  return builtIds.get(cardId);
}

function twoLevelIds(root, requiredChild) {
  if (!existsSync(root)) return [];
  const ids = [];
  for (const vendor of readdirSync(root, { withFileTypes: true })) {
    if (!vendor.isDirectory()) continue;
    for (const slug of readdirSync(join(root, vendor.name), { withFileTypes: true })) {
      if (!slug.isDirectory()) continue;
      if (requiredChild && !existsSync(join(root, vendor.name, slug.name, requiredChild))) continue;
      ids.push(`${vendor.name}/${slug.name}`);
    }
  }
  return ids.sort();
}

const builtRouteIds = twoLevelIds(join(SITE_ROOT, 'dist'), 'index.html');
const builtAssetIds = twoLevelIds(join(SITE_ROOT, 'dist', 'cards'));
for (const [kind, actual] of [['built-route-set', builtRouteIds], ['built-asset-set', builtAssetIds]]) {
  if (JSON.stringify(actual) !== JSON.stringify(cardIds)) {
    failures.push({ kind, expected: cardIds, actual });
  }
}

if (!cardIds.length) throw new Error('No site-discoverable cards found for built-page link audit');

for (const cardId of cardIds) {
  const htmlPath = join(SITE_ROOT, 'dist', ...cardId.split('/'), 'index.html');
  const html = readFileSync(htmlPath, 'utf8');
  const { model, findings: linkFindings } = auditPageHtml(html);
  const [vendor, slug] = cardId.split('/');
  const authority = loadSourceProjectionAuthority(vendor, slug);
  const projection = auditSourceProjectionPageHtml(html, authority, {
    assetBase: `${SITE_BASE}/cards/${cardId}`,
  });
  const builtAssets = auditBuiltSourceProjectionAssets(authority, {
    sourcePdfPath: join(SITE_ROOT, 'dist', 'cards', vendor, slug, 'source.pdf'),
    figuresDir: join(SITE_ROOT, 'dist', 'cards', vendor, slug, 'figures'),
  });
  ids += model.ids.length;
  internalLinks += model.internalLinks.length;
  pageMarkers += projection.stats.renderedPagemarks ?? 0;
  renderedFigures += projection.stats.renderedFigures ?? 0;
  builtFigureAssets += builtAssets.stats.builtFigureAssets ?? 0;
  const archive = auditArchiveLinks(html, {
    index,
    base: `${SITE_BASE}/`,
    targetIds: builtTargetIds,
    origin: SITE_ORIGIN,
    citingId: cardId,
  });
  // independent of the site's Markdown preparation: the built page carries
  // exactly the canonical sections' (text, URL) links
  const canonicalDiff = diffExternalLinks(
    canonicalExternalLinks(stitchedMarkdown(vendor, slug)),
    renderedExternalLinks(html),
  );
  if (canonicalDiff) archive.findings.push({ kind: 'external-links-differ-from-canonical', ...canonicalDiff });
  const projectionDiff = diffLinkProjections(
    originalLinkProjection(plainArticles.get(cardId)),
    originalLinkProjection(html),
  );
  if (projectionDiff) archive.findings.push({ kind: 'archive-link-moved-citation', ...projectionDiff });
  archiveLinks += archive.stats.archiveLinks;
  archivePageAnchors += archive.stats.pageAnchored;
  const rowDiff = diffArchiveLinkRows(
    expectation.links.filter(({ source }) => source === cardId),
    observedArchiveLinkRows(cardId, html, `${SITE_BASE}/`),
  );
  if (rowDiff.missing.length || rowDiff.unexpected.length) {
    archive.findings.push({ kind: 'archive-links-differ-from-expectation', ...rowDiff });
  }
  if (
    linkFindings.length
    || projection.findings.length
    || builtAssets.findings.length
    || archive.findings.length
  ) {
    failures.push({
      cardId,
      htmlPath,
      linkFindings,
      sourceProjectionFindings: projection.findings,
      builtAssetFindings: builtAssets.findings,
      archiveLinkFindings: archive.findings,
    });
  }
}

if (failures.length) {
  console.error(`Built-page link audit failed:\n${JSON.stringify(failures, null, 2)}`);
  process.exitCode = 1;
} else {
  console.log(
    `built-page DOM audit: ${cardIds.length} cards, ${ids} ids, `
      + `${internalLinks} fragment links, ${pageMarkers} source page markers, `
      + `${renderedFigures} rendered source figures, ${builtFigureAssets} exact figure assets, `
      + `${archiveLinks} links to archived documents (${archivePageAnchors} at a page), `
      + '0 findings',
  );
}
