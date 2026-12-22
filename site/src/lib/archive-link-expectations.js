// The tracked expectation for links between archived documents (D80):
// site/archive-links.json. It records every archived document's identities —
// its bytes' SHA-1, source URL, publisher pointers and earlier prints — and,
// for every citing card, each original URL that opens an archived page, the
// page it opens, how it was identified, and how often it is cited. The site
// tests and the built-page audit require the renderer's output to equal it,
// so any change — a new card, a re-onboarded revision, a moved page anchor, a
// citation that stopped resolving — fails until the regenerated file is
// committed with the change that caused it.
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

import { parseFragment } from 'parse5';
import remarkDirective from 'remark-directive';
import remarkGfm from 'remark-gfm';
import remarkParse from 'remark-parse';
import { unified } from 'unified';
import { visit } from 'unist-util-visit';

import { expectedArchiveLinkRows, originalLinkProjection, sortArchiveLinkRows } from './archive-links.js';
import { archiveDocuments, archiveIndex, listCards, siteMarkdown } from './cards.js';
import { renderCard } from './markdown.js';

export const ARCHIVE_LINKS_PATH = join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'archive-links.json');
export const ARCHIVE_LINKS_SCHEMA = 1;
export const ARCHIVE_LINKS_UPDATE = 'cd site && node scripts/archive-link-inventory.mjs '
  + '--check-live --update --out <scratch dir>';

/**
 * Every card's article rendered without re-pointing: the canonical links.
 * `assetBaseFor(id)` must match the page being compared when page-marker and
 * figure hrefs matter (the built audit passes the deployed asset base).
 */
export async function renderPlainCards({ assetBaseFor = (id) => `/cards/${id}` } = {}) {
  const plain = new Map();
  for (const { vendor, slug, meta } of listCards()) {
    const id = `${vendor}/${slug}`;
    const { html } = await renderCard(siteMarkdown(vendor, slug, assetBaseFor(id)), { chips: meta.chips ?? {} });
    plain.set(id, html);
  }
  return plain;
}

/**
 * Every archived document's identities, as the expectation records them.
 * Removing any of them (a pointer, an earlier print, the bytes a re-onboarding
 * replaced) changes this, so it is reviewed even when no current citation
 * uses it — a future card's citation would otherwise stay external silently.
 */
export function documentIdentities() {
  return archiveDocuments()
    .map(({ id, sha1, sourceUrl, canonicalUrls, priorRevisions }) => ({
      id,
      sha1,
      sourceUrl,
      canonicalUrls: [...(canonicalUrls ?? [])].sort(),
      priorRevisions: priorRevisions.map((prior) => prior.sha1).sort(),
      priorPointers: priorRevisions.flatMap((prior) => prior.pointers ?? []).sort(),
    }))
    .sort((a, b) => (a.id < b.id ? -1 : 1));
}

/** The expectation the current cards imply. `plain` maps card id → plain article HTML. */
export function archiveLinkExpectation(plain) {
  const index = archiveIndex();
  return {
    schema: ARCHIVE_LINKS_SCHEMA,
    documents: documentIdentities(),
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

/** Findings when the archived documents' identities differ from the expectation's. */
export function staleDocumentFindings(expectation) {
  const current = documentIdentities();
  const key = (doc) => JSON.stringify(doc);
  const have = new Set(current.map(key));
  const want = new Set(expectation.documents.map(key));
  const changed = [
    ...expectation.documents.filter((doc) => !have.has(key(doc))).map((doc) => ({ recorded: doc })),
    ...current.filter((doc) => !want.has(key(doc))).map((doc) => ({ current: doc })),
  ];
  return changed.length
    ? [{ kind: 'archive-link-expectation-stale-documents', changed, update: ARCHIVE_LINKS_UPDATE }]
    : [];
}

// --- an independent lane: canonical Markdown → rendered links ------------------
//
// Every other check compares the site against another run of the site's own
// Markdown preparation, so a defect there (two citations' URLs exchanged before
// rendering) would pass them all. This lane reads the http(s) links straight
// from the canonical sections — Markdown links and raw-HTML anchors, with their
// text — and requires the rendered page to carry the same (text, original URL)
// multiset. Comments are removed first because they are never content (a page
// marker opening a list item would otherwise make CommonMark read the rest of
// that line as raw HTML).

const normalize = (value) => value.replace(/\s+/g, ' ').trim();
const mdText = (node) => (node.type === 'text' || node.type === 'inlineCode'
  ? node.value
  : node.type === 'html' ? '' : (node.children ?? []).map(mdText).join(''));
const htmlText = (node) => (node.nodeName === '#text' ? node.value : (node.childNodes ?? []).map(htmlText).join(''));

/** The canonical Markdown's http(s) links as "text\u0000url" keys. */
export function canonicalExternalLinks(markdown) {
  const links = [];
  const tree = unified().use(remarkParse).use(remarkGfm).use(remarkDirective)
    .parse(markdown.replace(/<!--[\s\S]*?-->/g, ''));
  visit(tree, (node) => {
    if (node.type === 'link' && /^https?:/i.test(node.url)) links.push(`${normalize(mdText(node))}\u0000${node.url}`);
    if (node.type !== 'html') return;
    const walk = (element) => {
      const href = element.tagName === 'a' ? element.attrs.find(({ name }) => name === 'href')?.value : null;
      if (href && /^https?:/i.test(href)) links.push(`${normalize(htmlText(element))}\u0000${href}`);
      for (const child of element.childNodes ?? []) walk(child);
    };
    walk(parseFragment(node.value));
  });
  return links;
}

/** A rendered page's http(s) links, re-pointed ones reported by their original URL. */
export function renderedExternalLinks(html) {
  return originalLinkProjection(html)
    .filter(({ href }) => /^https?:/i.test(href ?? ''))
    .map(({ text, href }) => `${text}\u0000${href}`);
}

/** (text, URL) pairs present more often on one side, or null when equal. */
export function diffExternalLinks(canonical, rendered) {
  const counts = (keys) => keys.reduce((map, key) => map.set(key, (map.get(key) ?? 0) + 1), new Map());
  const [want, have] = [counts(canonical), counts(rendered)];
  const only = (a, b) => [...a].filter(([key, n]) => (b.get(key) ?? 0) < n)
    .map(([key]) => { const [text, href] = key.split('\u0000'); return { text, href }; });
  const missing = only(want, have);
  const unexpected = only(have, want);
  return missing.length || unexpected.length ? { missing, unexpected } : null;
}
