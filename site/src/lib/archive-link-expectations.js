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

import {
  expectedArchiveLinkRows,
  originalLinkProjection,
  resolveArchiveLink,
  sortArchiveLinkRows,
} from './archive-links.js';
import { archiveDocuments, archiveIndex, listCards, sectionGroups, siteMarkdown } from './cards.js';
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
      priorRevisions: priorRevisions
        .map((prior) => ({ sha1: prior.sha1, pointers: [...(prior.pointers ?? [])].sort() }))
        .sort((a, b) => (a.sha1 < b.sha1 ? -1 : 1)),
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
// from the canonical sections — Markdown links, reference links and raw-HTML
// anchors, with their text — and requires the rendered page to carry them in
// the same order: body links in document order, and each footnote's links in
// order under its own label (the renderer relocates definitions to the end and
// drops unreferenced ones). Comments are removed first because they are never
// content (a page marker opening a list item would otherwise make CommonMark
// read the rest of that line as raw HTML). URLs are compared exactly: a
// Markdown destination gets CommonMark's own href normalization (below), a raw
// HTML href none — what a renderer must emit — so a changed encoding (%2C →
// %252C) is a different URL, as it is to the server.

const normalize = (value) => value.replace(/\s+/g, ' ').trim();

// CommonMark/micromark's normalizeUri, which every compliant renderer applies
// to Markdown link destinations: keep existing %XX escapes, percent-encode
// everything outside the URL-safe ASCII set, replace lone surrogates.
// Re-implemented (not imported) so this lane does not share code with the
// renderer it checks.
const SAFE_ASCII = /[!#$&-;=?-Z_a-z~]/;
const alphanumeric = (code) => (code >= 48 && code <= 57) || (code >= 65 && code <= 90) || (code >= 97 && code <= 122);
export function commonmarkHref(value) {
  const out = [];
  let start = 0;
  for (let i = 0; i < value.length; i += 1) {
    const code = value.charCodeAt(i);
    let replace = '';
    let skip = 0;
    if (code === 37 && alphanumeric(value.charCodeAt(i + 1)) && alphanumeric(value.charCodeAt(i + 2))) {
      skip = 2;
    } else if (code < 128) {
      if (!SAFE_ASCII.test(String.fromCharCode(code))) replace = String.fromCharCode(code);
    } else if (code > 55295 && code < 57344) {
      const next = value.charCodeAt(i + 1);
      if (code < 56320 && next > 56319 && next < 57344) {
        replace = String.fromCharCode(code, next);
        skip = 1;
      } else {
        replace = '\uFFFD';
      }
    } else {
      replace = String.fromCharCode(code);
    }
    if (replace) {
      out.push(value.slice(start, i), encodeURIComponent(replace));
      start = i + skip + 1;
    }
    i += skip;
  }
  return out.join('') + value.slice(start);
}
const mdText = (node) => (node.type === 'text' || node.type === 'inlineCode'
  ? node.value
  : node.type === 'html' ? '' : (node.children ?? []).map(mdText).join(''));
const htmlText = (node) => (node.nodeName === '#text' ? node.value : (node.childNodes ?? []).map(htmlText).join(''));
const hrefOf = (element) => element.attrs?.find(({ name }) => name === 'href')?.value ?? null;

function htmlAnchors(value) {
  const anchors = [];
  const walk = (element) => {
    if (element.tagName === 'a' && hrefOf(element)) anchors.push({ text: htmlText(element), href: hrefOf(element) });
    for (const child of element.childNodes ?? []) walk(child);
  };
  walk(parseFragment(value));
  return anchors;
}

/** The canonical Markdown's http(s) links: `{ body: [{text, href}], footnotes: { label: [...] } }`. */
export function canonicalExternalLinks(markdown) {
  const tree = unified().use(remarkParse).use(remarkGfm).use(remarkDirective)
    .parse(markdown.replace(/<!--[\s\S]*?-->/g, ''));
  const definitions = new Map();
  const referenced = new Set();
  visit(tree, 'definition', (node) => { definitions.set(node.identifier, node.url); });
  visit(tree, 'footnoteReference', (node) => { referenced.add(node.identifier); });
  // a reference inside a raw-HTML table cell is a reference too (CommonMark
  // does not parse it; the site bridges it with a shim, cards.js)
  visit(tree, 'html', (node) => {
    for (const [, label] of node.value.matchAll(/\[\^([^\]\s]+)\]/g)) referenced.add(label.toLowerCase());
  });
  const links = { body: [], footnotes: {} };
  const push = (label, text, href) => {
    if (!/^https?:/i.test(href ?? '')) return;
    const list = label === null ? links.body : (links.footnotes[label] ??= []);
    list.push({ text: normalize(text), href });
  };
  const walk = (node, label) => {
    if (node.type === 'footnoteDefinition') {
      if (!referenced.has(node.identifier)) return;
      label = encodeURI(node.identifier.toLowerCase());
    }
    if (node.type === 'link') return push(label, mdText(node), commonmarkHref(node.url));
    if (node.type === 'linkReference') {
      const url = definitions.get(node.identifier);
      return push(label, mdText(node), url === undefined ? undefined : commonmarkHref(url));
    }
    if (node.type === 'html') {
      for (const { text, href } of htmlAnchors(node.value)) push(label, text, href);
      return undefined;
    }
    const children = node.children ?? [];
    for (let i = 0; i < children.length; i += 1) {
      // an inline <a href> arrives as sibling nodes: '<a …>', its phrasing, '</a>'
      const open = children[i];
      if (open.type === 'html' && /^<a\s[^>]*>$/i.test(open.value.trim())) {
        let close = i + 1;
        while (close < children.length && !(children[close].type === 'html' && /^<\/a\s*>$/i.test(children[close].value.trim()))) {
          close += 1;
        }
        if (close < children.length) {
          const [anchor] = htmlAnchors(`${open.value}</a>`).concat([{ href: null }]);
          push(label, children.slice(i + 1, close).map(mdText).join(''), anchor.href);
          i = close;
          continue;
        }
      }
      walk(open, label);
    }
    return undefined;
  };
  walk(tree, null);
  return links;
}

/** A rendered page's http(s) links in the same shape, re-pointed ones by their original URL. */
export function renderedExternalLinks(html) {
  const links = { body: [], footnotes: {} };
  for (const { text, href, footnote } of originalLinkProjection(html)) {
    if (!/^https?:/i.test(href ?? '')) continue;
    const list = footnote ? (links.footnotes[footnote] ??= []) : links.body;
    list.push({ text: normalize(text), href });
  }
  return links;
}

/** The first difference between canonical and rendered links, or null. */
export function diffExternalLinks(canonical, rendered) {
  const first = (want, have, where) => {
    for (let i = 0; i < Math.max(want.length, have.length); i += 1) {
      if (JSON.stringify(want[i]) !== JSON.stringify(have[i])) {
        return { where, index: i, canonical: want[i] ?? null, rendered: have[i] ?? null, lengths: [want.length, have.length] };
      }
    }
    return null;
  };
  const body = first(canonical.body, rendered.body, 'body');
  if (body) return body;
  const labels = [...new Set([...Object.keys(canonical.footnotes), ...Object.keys(rendered.footnotes)])].sort();
  for (const label of labels) {
    const note = first(canonical.footnotes[label] ?? [], rendered.footnotes[label] ?? [], `footnote ${label}`);
    if (note) return note;
  }
  return null;
}

// --- the Markdown exports' lookup ---------------------------------------------
//
// The exports (card.md, one .md per section) are the document as published, so
// their links keep the publisher's URLs. For a reader or agent working from
// the export, a short block lists the documents THIS text links to that the
// archive also hosts, with the archive's Markdown version of each (and, for a
// page-specific link, the section file holding that page) — never the whole
// archive.

/**
 * The lookup block for one document or section's canonical Markdown, or ''
 * when it links to nothing the archive hosts. `siteRoot` is the absolute site
 * URL ending in '/'; `scope` is 'document' or 'section'.
 */
export function archiveLookupMarkdown(markdown, { siteRoot, scope = 'document' }) {
  const index = archiveIndex();
  const { body, footnotes } = canonicalExternalLinks(markdown);
  const cited = new Map();
  for (const { href } of [...body, ...Object.values(footnotes).flat()]) {
    const target = resolveArchiveLink(href, index);
    if (!target) continue;
    const entry = cited.get(target.id) ?? { title: target.title, forms: new Map(), pages: new Set(), prior: new Map() };
    entry.forms.set(href, (entry.forms.get(href) ?? 0) + 1);
    if (target.page) entry.pages.add(target.page);
    if (target.priorLabel) entry.prior.set(target.priorLabel, (entry.prior.get(target.priorLabel) ?? 0) + 1);
    cited.set(target.id, entry);
  }
  if (!cited.size) return '';
  const subject = scope === 'section' ? 'This section' : 'This document';
  const lines = [
    '## Linked documents also in this archive',
    '',
    `${subject} links to the publisher’s originals of these documents, which this archive also hosts.`
      + ' The links in the text are left as published; the archive’s Markdown versions are listed here.',
    '',
  ];
  for (const [id, entry] of cited) {
    const forms = [...entry.forms].map(([href, n]) => `\`${href}\`${n > 1 ? ` (${n}×)` : ''}`).join(', ');
    const notes = [];
    if (entry.pages.size) {
      const [vendor, slug] = id.split('/');
      const groups = sectionGroups(vendor, slug);
      for (const page of [...entry.pages].sort((a, b) => a - b)) {
        const group = groups.find((g) => g.pages && page >= g.pages[0] && page <= g.pages[1]);
        notes.push(group
          ? `page ${page} is in [${group.title}](${siteRoot}${id}/${group.slug}.md)`
          : `page ${page}`);
      }
    }
    const total = [...entry.forms.values()].reduce((sum, n) => sum + n, 0);
    for (const [label, n] of entry.prior) {
      notes.push(`${n === total ? 'an' : `${n} of these name an`} earlier print (${label}); `
        + 'the archive holds the current revision');
    }
    lines.push(`- **${entry.title}**: [Markdown](${siteRoot}${id}/card.md). Linked here as ${forms}`
      + `${notes.length ? `; ${notes.join('; ')}` : ''}.`);
  }
  return lines.join('\n');
}
