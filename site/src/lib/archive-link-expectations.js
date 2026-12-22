// The tracked expectation for links between archived documents (D80):
// site/archive-links.json. It records every archived document's SHA-1 and,
// for every citing card, each original URL that opens an archived page, the
// page it opens, how it was identified, and how often it is cited. The site
// tests and the built-page audit require the renderer's output to equal it,
// so any change — a new card, a re-onboarded revision, a moved page anchor, a
// citation that stopped resolving — fails until the regenerated file is
// committed with the change that caused it.
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

import { expectedArchiveLinkRows, sortArchiveLinkRows } from './archive-links.js';
import { archiveDocuments, archiveIndex, listCards, siteMarkdown } from './cards.js';
import { renderCard } from './markdown.js';

export const ARCHIVE_LINKS_PATH = join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'archive-links.json');
export const ARCHIVE_LINKS_SCHEMA = 1;
export const ARCHIVE_LINKS_UPDATE = 'cd site && node scripts/archive-link-inventory.mjs --update';

/** Every card's article rendered without re-pointing: the canonical links. */
export async function renderPlainCards() {
  const plain = new Map();
  for (const { vendor, slug, meta } of listCards()) {
    const id = `${vendor}/${slug}`;
    const { html } = await renderCard(siteMarkdown(vendor, slug, `/cards/${id}`), { chips: meta.chips ?? {} });
    plain.set(id, html);
  }
  return plain;
}

/** The expectation the current cards imply. `plain` maps card id → plain article HTML. */
export function archiveLinkExpectation(plain) {
  const index = archiveIndex();
  return {
    schema: ARCHIVE_LINKS_SCHEMA,
    documents: archiveDocuments()
      .map(({ id, sha1 }) => ({ id, sha1 }))
      .sort((a, b) => (a.id < b.id ? -1 : 1)),
    links: sortArchiveLinkRows(
      [...plain].flatMap(([id, html]) => expectedArchiveLinkRows(id, html, index)),
    ),
  };
}

export function loadArchiveLinkExpectation(path = ARCHIVE_LINKS_PATH) {
  let parsed;
  try {
    parsed = JSON.parse(readFileSync(path, 'utf8'));
  } catch (error) {
    throw new Error(`${path} is missing or malformed (${error.message}); run: ${ARCHIVE_LINKS_UPDATE}`);
  }
  if (parsed?.schema !== ARCHIVE_LINKS_SCHEMA || !Array.isArray(parsed.documents) || !Array.isArray(parsed.links)) {
    throw new Error(`${path} has an unexpected shape; run: ${ARCHIVE_LINKS_UPDATE}`);
  }
  return parsed;
}

export function writeArchiveLinkExpectation(expectation, path = ARCHIVE_LINKS_PATH) {
  writeFileSync(path, `${JSON.stringify(expectation, null, 2)}\n`);
}

/** Findings when the archived documents' bytes differ from the expectation's. */
export function staleDocumentFindings(expectation) {
  const want = JSON.stringify(expectation.documents);
  const have = JSON.stringify(
    archiveDocuments().map(({ id, sha1 }) => ({ id, sha1 })).sort((a, b) => (a.id < b.id ? -1 : 1)),
  );
  return want === have
    ? []
    : [{ kind: 'archive-link-expectation-stale-documents', expected: expectation.documents, update: ARCHIVE_LINKS_UPDATE }];
}
