// Links from one archived document to another (D80, experiment 24).
//
// The canonical sections keep the PDF's own link targets: a system card that
// cites the August 2026 Risk Report links to anthropic.com or the publisher's
// CDN, exactly as printed. On the site, a link whose target is a document this
// archive hosts opens the archive's own page instead (and its page marker when
// the link names a page), and a small companion link keeps the publisher's
// original one click away. This module is pure: the caller supplies the
// archive's documents, so tests can use fixtures and the build uses the card
// inventory (cards.js `archiveDocuments`).
import { parse, parseFragment } from 'parse5';
import { visit, SKIP } from 'unist-util-visit';

// Publisher CDNs that address a file by the SHA-1 of its bytes, with the same
// keys on all three (Anthropic's website CMS is Sanity, whose file IDs are
// content hashes; experiment 24 checked one archived print on each). Only each
// host's established PDF form counts: www-cdn.anthropic.com/<sha1>.pdf,
// /<sha1>/<name>.pdf and /files/<project>/<dataset>/<sha1>.pdf (Sanity's path,
// proxied), assets.claude.com/<sha1>.pdf (the 2026 CDN), and
// cdn.sanity.io/files/<project>/<dataset>/<sha1>.pdf, on the default port. A
// hash identifies one exact print: the strongest identity a link can carry.
export const CONTENT_ADDRESSED_PATHS = new Map([
  ['www-cdn.anthropic.com', /^\/(?:files\/[^/]+\/[^/]+\/)?([0-9a-f]{40})(?:\.pdf|\/[^/]+\.pdf)$/],
  ['assets.claude.com', /^\/([0-9a-f]{40})\.pdf$/],
  ['cdn.sanity.io', /^\/files\/[^/]+\/[^/]+\/([0-9a-f]{40})\.pdf$/],
]);
const SHA1 = /^[0-9a-f]{40}$/;

// How a link identified its archived document, strongest first. Only a link
// that names the archived bytes, or a pointer / storage URL that serves
// whatever revision is current (which the archive tracks, D66), may deep-link
// a page: an earlier print's page numbers belong to that print.
export const MATCH_KINDS = Object.freeze({
  EXACT: 'exact-bytes',
  POINTER: 'canonical-url',
  SOURCE: 'source-url',
  PRIOR: 'prior-revision',
});

export const ARCHIVE_LINK_CLASS = 'xdoc';
export const ORIGINAL_LINK_CLASS = 'xdoc-src';

function httpUrl(href) {
  if (typeof href !== 'string' || !/^https?:\/\//i.test(href.trim())) return null;
  try {
    return new URL(href.trim());
  } catch {
    return null;
  }
}

// decodeURI leaves reserved characters (%2F, %23, %3F…) encoded, so decoding
// can normalize an escaped hex digit or slug letter but never invent a path
// segment, query or fragment.
function safeDecode(value) {
  try {
    return decodeURI(value);
  } catch {
    return value;
  }
}

function safeDecodeComponent(value) {
  try {
    return decodeURIComponent(value);
  } catch {
    return value;
  }
}

/**
 * Key for a document URL: scheme-insensitive, host lowercased with any
 * non-default port kept, path percent-normalized, query kept, fragment dropped.
 * Only anthropic.com's own equivalences are folded — it serves each document
 * pointer as /<doc-slug> and /document/<doc-slug>, with or without `www.` and
 * a trailing slash (verified by redirect for every archived Anthropic
 * document, experiment 24). Other hosts are taken literally.
 */
export function urlKey(href) {
  const url = httpUrl(href);
  if (!url) return null;
  let host = url.host.toLowerCase();
  let path = safeDecode(url.pathname);
  if (host === 'anthropic.com' || host === 'www.anthropic.com') {
    host = 'anthropic.com';
    path = path.replace(/\/+$/, '').replace(/^\/document(?=\/)/, '');
  }
  return `${host}${path}${url.search}`;
}

/** The exact print a content-addressed CDN URL names, or null. */
export function contentHash(href) {
  const url = httpUrl(href);
  if (!url || url.port) return null;
  const path = CONTENT_ADDRESSED_PATHS.get(url.hostname.toLowerCase());
  return path?.exec(safeDecode(url.pathname))?.[1] ?? null;
}

function contentAddressedHost(href) {
  const url = httpUrl(href);
  return Boolean(url && CONTENT_ADDRESSED_PATHS.has(url.hostname.toLowerCase()));
}

/**
 * The page a PDF open-parameter fragment names (`#page=83`, `#page=3&zoom=…`).
 * Google Docs prints write fractional destinations (`#page=83.26`); viewers
 * open the integer page, so this does too.
 */
export function pdfPage(href) {
  const hash = httpUrl(href)?.hash ?? '';
  for (const param of hash.replace(/^#/, '').split('&')) {
    const match = /^page=(\d+(?:\.\d+)?)$/i.exec(safeDecodeComponent(param));
    if (match) {
      const page = Math.trunc(Number(match[1]));
      return page >= 1 ? page : null;
    }
  }
  return null;
}

/**
 * documents: [{ id: 'vendor/slug', title, sha1, sourceUrl, canonicalUrls?: [],
 *   priorRevisions?: [{ sha1, label, pointers?: [] }], pages: number[] }]
 * Fails closed when two documents (or two roles of one) claim the same URL or
 * print, so a mapping can never silently pick one.
 */
export function buildArchiveIndex(documents) {
  if (!Array.isArray(documents)) throw new TypeError('documents must be an array');
  const byHash = new Map();
  const byUrl = new Map();
  const byId = new Map();
  const claim = (map, key, value, what) => {
    const existing = map.get(key);
    if (existing) {
      throw new Error(`archive link ${what} ${key} is claimed by ${existing.document.id} and ${value.document.id}`);
    }
    map.set(key, value);
  };
  for (const raw of documents) {
    if (typeof raw?.id !== 'string' || !/^[^/]+\/[^/]+$/.test(raw.id)) {
      throw new TypeError(`archive document id must be vendor/slug: ${raw?.id}`);
    }
    if (byId.has(raw.id)) throw new Error(`duplicate archive document ${raw.id}`);
    if (typeof raw.sha1 !== 'string' || !SHA1.test(raw.sha1)) {
      throw new TypeError(`${raw.id}: sha1 must be 40 lowercase hex digits`);
    }
    if (!httpUrl(raw.sourceUrl)) {
      throw new TypeError(`${raw.id}: source_url must be an http(s) URL: ${raw.sourceUrl}`);
    }
    // A CDN source_url names one print; it must be the archived one.
    const sourceHash = contentHash(raw.sourceUrl);
    if (sourceHash && sourceHash !== raw.sha1) {
      throw new Error(`${raw.id}: source_url names print ${sourceHash} but the archived bytes are ${raw.sha1}`);
    }
    const document = Object.freeze({
      id: raw.id,
      title: String(raw.title ?? raw.id),
      pages: new Set(raw.pages ?? []),
    });
    byId.set(raw.id, document);
    claim(byHash, raw.sha1, { document, kind: MATCH_KINDS.EXACT, print: raw.sha1 }, 'print');
    for (const prior of raw.priorRevisions ?? []) {
      if (typeof prior?.sha1 !== 'string' || !SHA1.test(prior.sha1)) {
        throw new TypeError(`${raw.id}: prior revision sha1 must be 40 lowercase hex digits`);
      }
      if (typeof prior.label !== 'string' || !prior.label.trim()) {
        throw new TypeError(`${raw.id}: prior revision ${prior.sha1} needs a label`);
      }
      claim(byHash, prior.sha1, { document, kind: MATCH_KINDS.PRIOR, label: prior.label.trim(), print: prior.sha1 }, 'print');
      // a publisher pointer that still serves this earlier print (an old
      // alias the publisher never moved): citing it means that print
      if (prior.pointers !== undefined && !Array.isArray(prior.pointers)) {
        throw new TypeError(`${raw.id}: prior revision ${prior.sha1} pointers must be a list`);
      }
      for (const href of prior.pointers ?? []) {
        if (contentAddressedHost(href) || !urlKey(href)) {
          throw new TypeError(`${raw.id}: prior revision pointer must be a publisher URL, not a CDN file: ${href}`);
        }
        claim(byUrl, urlKey(href), { document, kind: MATCH_KINDS.PRIOR, label: prior.label.trim(), print: prior.sha1 }, 'URL');
      }
    }
    if (raw.canonicalUrls !== undefined && !Array.isArray(raw.canonicalUrls)) {
      throw new TypeError(`${raw.id}: canonicalUrls must be a list`);
    }
    // A document on a content-addressed CDN is almost always cited through the
    // publisher's pointer too (93 of 218 links at adoption). Forgetting them
    // would leave those citations external without any failure, so the field
    // is required; an explicit empty list records that there is none.
    if (contentHash(raw.sourceUrl) && raw.canonicalUrls === undefined) {
      throw new Error(
        `${raw.id}: declare canonical_urls in meta.yaml — the publisher's pointers to this `
        + 'document (anthropic.com/<doc-slug>), or [] if it has none',
      );
    }
    for (const href of raw.canonicalUrls ?? []) {
      if (contentAddressedHost(href)) {
        throw new Error(
          `${raw.id}: canonical_urls lists a CDN file (${href}); a pointer is the publisher's `
          + 'redirect, and an earlier print belongs under prior_revisions',
        );
      }
    }
    const urls = [
      ...(raw.canonicalUrls ?? []).map((href) => [href, MATCH_KINDS.POINTER]),
      [raw.sourceUrl, MATCH_KINDS.SOURCE],
    ];
    for (const [href, kind] of urls) {
      if (sourceHash && href === raw.sourceUrl) continue; // identified by its hash above
      const key = urlKey(href);
      if (!key) throw new TypeError(`${raw.id}: ${kind} must be an http(s) URL: ${href}`);
      claim(byUrl, key, { document, kind, print: raw.sha1 }, 'URL');
    }
  }
  return Object.freeze({ byHash, byUrl, byId });
}

/**
 * Which archived document an href names, or null. A content-addressed URL is
 * matched by its hash alone: a print the archive does not hold (a newer
 * revision, another document) stays external.
 */
export function resolveArchiveLink(href, index) {
  const hash = contentHash(href);
  const hit = hash ? index.byHash.get(hash) : index.byUrl.get(urlKey(href) ?? '');
  if (!hit) return null;
  const requested = pdfPage(href);
  const pageable = hit.kind !== MATCH_KINDS.PRIOR;
  const page = pageable && requested !== null && hit.document.pages.has(requested) ? requested : null;
  return {
    id: hit.document.id,
    title: hit.document.title,
    kind: hit.kind,
    // the print this URL names: what a live check must find it serving
    print: hit.print,
    priorLabel: hit.label ?? null,
    requestedPage: requested,
    page,
  };
}

/** The archive URL for a resolved link: the card page, at its page marker. */
export function archiveHref(target, base) {
  if (typeof base !== 'string' || !base.startsWith('/') || !base.endsWith('/')) {
    throw new TypeError('base must be a site-absolute path ending in /');
  }
  return `${base}${target.id}/${target.page ? `#p-${target.page}` : ''}`;
}

/** The tooltip an archive link carries (exported so audits compare it exactly). */
export function archiveTitle(target, original) {
  const where = target.page ? `, page ${target.page}` : '';
  const revision = target.kind === MATCH_KINDS.PRIOR
    ? ` The link names an earlier print (${target.priorLabel}); this archive holds the current revision.`
    : '';
  return `Opens this archive’s copy of ${target.title}${where}.${revision} Original link: ${original}`;
}

/** The companion's accessible name and tooltip. */
export function companionLabel(target) {
  return `Original: ${target.title} (publisher’s link)`;
}

export function originalTitle(original) {
  return `Original link: ${original}`;
}

function classList(node) {
  const value = node.properties?.className;
  return Array.isArray(value) ? value : value ? [value] : [];
}

/**
 * Rehype plugin: re-point every article link to a hosted document at the
 * archive's page, followed by an empty companion link (glyph drawn by CSS, so
 * no text enters the article) to the publisher's original. Hrefs stay
 * path-absolute, never bare fragments, so the L2 lane's authored-fragment
 * order is untouched even if a document ever cites itself.
 */
export function rehypeArchiveLinks(options) {
  if (!options) return () => {};
  const { index, base } = options;
  if (!index?.byHash || !index?.byUrl) throw new TypeError('rehypeArchiveLinks needs an archive index');
  archiveHref({ id: 'v/s', page: null }, base); // validates base up front
  return (tree) => {
    visit(tree, 'element', (node, position, parent) => {
      if (node.tagName !== 'a' || !parent || position === undefined) return;
      const classes = classList(node);
      if (classes.includes(ARCHIVE_LINK_CLASS) || classes.includes(ORIGINAL_LINK_CLASS)) return SKIP;
      const original = node.properties?.href;
      const target = resolveArchiveLink(original, index);
      if (!target) return;
      node.properties = {
        ...node.properties,
        href: archiveHref(target, base),
        className: [...classes, ARCHIVE_LINK_CLASS],
        title: archiveTitle(target, original),
        dataArchiveMatch: target.kind,
      };
      const companion = {
        type: 'element',
        tagName: 'a',
        properties: {
          href: original,
          className: [ORIGINAL_LINK_CLASS],
          title: originalTitle(original),
          ariaLabel: companionLabel(target),
          dataPagefindIgnore: true,
        },
        children: [],
      };
      parent.children.splice(position + 1, 0, companion);
      return [SKIP, position + 2];
    });
  };
}

// --- independent checks over serialized HTML (built pages and tests) ---------

function attrsOf(node) {
  return Object.fromEntries((node.attrs ?? []).map(({ name, value }) => [name, value]));
}

function tokens(node) {
  return (attrsOf(node).class ?? '').split(/\s+/).filter(Boolean);
}

function textOf(node) {
  if (node.nodeName === '#text') return node.value;
  return (node.childNodes ?? []).map(textOf).join('');
}

function findArticle(root) {
  let found = null;
  const walk = (node) => {
    if (found) return;
    if (node.tagName === 'article' && tokens(node).includes('article')) {
      found = node;
      return;
    }
    for (const child of node.childNodes ?? []) walk(child);
  };
  walk(root);
  return found;
}

/**
 * Every http(s) link in rendered article HTML, in document order, with the
 * source page it sits on (the last page marker before it). `html` is either a
 * complete page (only its <article class="article"> is read) or an article
 * fragment.
 */
export function collectArticleLinks(html) {
  const root = /^\s*<!doctype/i.test(html) ? findArticle(parse(html)) : parseFragment(html);
  if (!root) throw new Error('no <article class="article"> in page');
  const links = [];
  let page = null;
  const walk = (node, parent, inFootnotes, footnoteLabel) => {
    const attrs = node.tagName ? attrsOf(node) : {};
    // the renderer relocates footnote definitions to the end, after the last
    // page marker: their links have no source page of their own here
    const footnotes = inFootnotes || (node.tagName === 'section'
      && (Object.hasOwn(attrs, 'data-footnotes') || tokens(node).includes('footnotes')));
    const label = footnotes && node.tagName === 'li' && /^user-content-fn-/.test(attrs.id ?? '')
      ? attrs.id.slice('user-content-fn-'.length)
      : footnoteLabel;
    if (node.tagName === 'a') {
      const classes = tokens(node);
      if (classes.includes('pagemark')) page = Number(/^p-(\d+)$/.exec(attrs.id ?? '')?.[1]) || page;
      links.push({
        node,
        parent,
        href: attrs.href ?? null,
        classes,
        text: textOf(node).replace(/\s+/g, ' ').trim(),
        page: footnotes ? null : page,
        footnote: footnotes,
        footnoteLabel: footnotes ? label ?? null : null,
        attrs,
      });
    }
    for (const child of node.childNodes ?? []) walk(child, node, footnotes, label);
  };
  walk(root, null, false, null);
  return links;
}

function nextElementSibling(node, parent) {
  const siblings = parent?.childNodes ?? [];
  for (let i = siblings.indexOf(node) + 1; i < siblings.length; i += 1) {
    if (siblings[i].tagName) return siblings[i];
    if (siblings[i].nodeName === '#text' && siblings[i].value.length) return null;
  }
  return null;
}

const SITE_PLACEHOLDER_ORIGIN = 'https://archive-site.invalid';

/**
 * The card a site link opens, or null: `{ id, fragment, exact }`. Relative
 * (resolved against the citing card's page when `citingId` is given),
 * path-absolute and (given `origin`) absolute same-site forms all count, with
 * or without the trailing slash or a query, so no route into a card can hide
 * from the audit; `exact` is true only for the renderer's own canonical form.
 */
export function cardRoute(href, base, origin = null, citingId = null) {
  // a bare fragment stays on the page it is on: L2's lane, not a card route
  if (typeof href !== 'string' || !href.trim() || href.trim().startsWith('#')) return null;
  // a relative href resolves against the citing card's own page
  const page = `${SITE_PLACEHOLDER_ORIGIN}${base}${citingId ? `${citingId}/` : ''}`;
  let url;
  try {
    url = new URL(href, page);
  } catch {
    return null;
  }
  if (url.origin !== SITE_PLACEHOLDER_ORIGIN && url.origin !== origin) return null;
  const path = safeDecode(url.pathname);
  if (!path.startsWith(base)) return null;
  const match = /^([^/]+\/[^/]+)\/?$/.exec(path.slice(base.length));
  if (!match) return null;
  const fragment = url.hash ? safeDecodeComponent(url.hash.slice(1)) : null;
  return {
    id: match[1],
    fragment,
    exact: href === `${base}${match[1]}/${fragment === null ? '' : `#${fragment}`}`,
  };
}

const ARCHIVE_LINK_ATTRIBUTES = ['class', 'data-archive-match', 'href', 'title'].join(',');
const COMPANION_ATTRIBUTES = ['aria-label', 'class', 'data-pagefind-ignore', 'href', 'title'].join(',');

// The exact shapes the renderer emits. Anything else — a hidden, styled,
// relabelled or text-bearing variant — is a finding, because static checks
// cannot otherwise tell a visible companion from one a browser never shows.
function shapeProblem(node, kind) {
  const attrs = attrsOf(node);
  const names = Object.keys(attrs).sort().join(',');
  if (kind === 'archive') {
    if (names !== ARCHIVE_LINK_ATTRIBUTES) return `attributes ${names}`;
    if (attrs.class !== ARCHIVE_LINK_CLASS) return `class ${attrs.class}`;
    if (!attrs.title.trim()) return 'empty title';
    return null;
  }
  if (names !== COMPANION_ATTRIBUTES) return `attributes ${names}`;
  if (attrs.class !== ORIGINAL_LINK_CLASS) return `class ${attrs.class}`;
  if ((node.childNodes ?? []).length) return 'content';
  if (!attrs['aria-label'].trim()) return 'empty accessible name';
  if (!httpUrl(attrs.href)) return 'non-http original';
  return null;
}

/**
 * Audit re-pointed links in rendered HTML. `targetIds(id)` returns the element
 * IDs of the archived document's own page (a Map of id → occurrence count, or
 * null when that page does not exist), so a link is accepted only when its
 * route exists and its page marker exists exactly once there. Also fails a
 * link to a hosted document that was left external, a companion without its
 * archive link, a link or companion of any other shape, and any other link
 * into a card route. Binding each archive link to its own citation (text and
 * position) is `originalLinkProjection`'s job.
 */
export function auditArchiveLinks(html, { index, base, targetIds, origin = null, citingId = null }) {
  const findings = [];
  const stats = { archiveLinks: 0, pageAnchored: 0, priorRevision: 0 };
  for (const link of collectArticleLinks(html)) {
    const { href, classes } = link;
    const at = { page: link.page, text: link.text, href };
    if (classes.includes(ARCHIVE_LINK_CLASS)) {
      stats.archiveLinks += 1;
      const shape = shapeProblem(link.node, 'archive');
      if (shape) findings.push({ kind: 'archive-link-shape', problem: shape, ...at });
      const route = cardRoute(href, base, origin, citingId);
      const companion = nextElementSibling(link.node, link.parent);
      const original = companion?.tagName === 'a' && tokens(companion).includes(ORIGINAL_LINK_CLASS)
        ? attrsOf(companion).href
        : null;
      const expected = original ? resolveArchiveLink(original, index) : null;
      if (!route) {
        findings.push({ kind: 'archive-link-not-a-card-route', ...at });
        continue;
      }
      if (!expected) {
        findings.push({ kind: 'archive-link-without-resolvable-original', original, ...at });
        continue;
      }
      if (archiveHref(expected, base) !== href || link.attrs['data-archive-match'] !== expected.kind) {
        findings.push({
          kind: 'archive-link-disagrees-with-original',
          original,
          expectedHref: archiveHref(expected, base),
          expectedMatch: expected.kind,
          ...at,
        });
        continue;
      }
      // the words a reader and a screen reader get must describe this target
      const companionAttrs = attrsOf(companion);
      if (
        link.attrs.title !== archiveTitle(expected, original)
        || companionAttrs['aria-label'] !== companionLabel(expected)
        || companionAttrs.title !== originalTitle(original)
      ) {
        findings.push({ kind: 'archive-link-label-disagrees', original, ...at });
      }
      if (expected.page) stats.pageAnchored += 1;
      if (expected.kind === MATCH_KINDS.PRIOR) stats.priorRevision += 1;
      const ids = targetIds(route.id);
      if (!ids) {
        findings.push({ kind: 'archive-link-missing-route', route: route.id, ...at });
      } else if (route.fragment !== null && ids.get(route.fragment) !== 1) {
        findings.push({
          kind: 'archive-link-missing-target',
          route: route.id,
          targetId: route.fragment,
          count: ids.get(route.fragment) ?? 0,
          ...at,
        });
      }
      continue;
    }
    if (classes.includes(ORIGINAL_LINK_CLASS)) {
      const shape = shapeProblem(link.node, 'companion');
      if (shape) findings.push({ kind: 'original-link-shape', problem: shape, ...at });
      const siblings = link.parent?.childNodes ?? [];
      const previous = siblings[siblings.indexOf(link.node) - 1];
      if (!(previous?.tagName === 'a' && tokens(previous).includes(ARCHIVE_LINK_CLASS))) {
        findings.push({ kind: 'orphan-original-link', ...at });
      }
      continue;
    }
    if (cardRoute(href, base, origin, citingId)) {
      findings.push({ kind: 'unclassified-card-route-link', ...at });
    } else if (resolveArchiveLink(href, index)) {
      findings.push({ kind: 'hosted-document-left-external', target: resolveArchiveLink(href, index).id, ...at });
    }
  }
  return { findings, stats };
}

/**
 * The article's links as the canonical Markdown authored them, in document
 * order: each <a> with its text, classes and href, where an archive link
 * reports its companion's original href and the companion is folded away.
 * Equal projections of a page rendered with and without re-pointing bind every
 * archive link to its own citation — its text, its position among all links,
 * and its original URL — so a destination moved to another citation fails.
 */
export function originalLinkProjection(html) {
  const projection = [];
  for (const link of collectArticleLinks(html)) {
    if (link.classes.includes(ORIGINAL_LINK_CLASS)) continue;
    let { href } = link;
    if (link.classes.includes(ARCHIVE_LINK_CLASS)) {
      const companion = nextElementSibling(link.node, link.parent);
      href = companion && tokens(companion).includes(ORIGINAL_LINK_CLASS) ? attrsOf(companion).href ?? null : null;
    }
    projection.push({
      text: link.text,
      href,
      classes: link.classes.filter((name) => name !== ARCHIVE_LINK_CLASS).join(' '),
      footnote: link.footnoteLabel,
    });
  }
  return projection;
}

/** The first position where two link projections differ, or null. */
export function diffLinkProjections(expected, actual) {
  const length = Math.max(expected.length, actual.length);
  for (let i = 0; i < length; i += 1) {
    if (JSON.stringify(expected[i]) !== JSON.stringify(actual[i])) {
      return { index: i, expected: expected[i] ?? null, actual: actual[i] ?? null, lengths: [expected.length, actual.length] };
    }
  }
  return null;
}

/** Element-ID occurrence counts of a complete page or fragment. */
export function elementIds(html) {
  const root = /^\s*<!doctype/i.test(html) ? parse(html) : parseFragment(html);
  const ids = new Map();
  const walk = (node) => {
    const id = node.tagName ? attrsOf(node).id : undefined;
    if (id !== undefined) ids.set(id, (ids.get(id) ?? 0) + 1);
    for (const child of node.childNodes ?? []) walk(child);
  };
  walk(root);
  return ids;
}

// --- the tracked expectation (site/archive-links.json) -----------------------
//
// One row per (citing card, original URL): the archived document and page it
// opens, how it was identified, and how many times the card cites it. Rows are
// base-independent and carry no link text or source page, so a canon change
// that keeps every link target leaves them alone, while a new card, a
// re-onboarded revision (its SHA-1 changes) or a moved page anchor changes them
// — and the commit that caused it must carry the reviewed diff.

function aggregateRows(source, entries) {
  const rows = new Map();
  for (const entry of entries) {
    const key = JSON.stringify([entry.original, entry.target, entry.anchor, entry.match]);
    const row = rows.get(key) ?? { source, ...entry, count: 0 };
    row.count += 1;
    rows.set(key, row);
  }
  return sortArchiveLinkRows([...rows.values()]);
}

export function sortArchiveLinkRows(rows) {
  const key = (row) => [row.source, row.original ?? '', row.target ?? '', row.anchor ?? '', row.match ?? ''];
  return [...rows].sort((a, b) => {
    const [ka, kb] = [key(a), key(b)];
    for (let i = 0; i < ka.length; i += 1) {
      if (ka[i] !== kb[i]) return ka[i] < kb[i] ? -1 : 1;
    }
    return 0;
  });
}

/** Rows a card should produce, from its links rendered without re-pointing. */
export function expectedArchiveLinkRows(source, plainHtml, index) {
  const entries = [];
  for (const { href } of collectArticleLinks(plainHtml)) {
    const target = resolveArchiveLink(href, index);
    if (!target) continue;
    entries.push({
      original: href,
      target: target.id,
      anchor: target.page ? `p-${target.page}` : null,
      match: target.kind,
    });
  }
  return aggregateRows(source, entries);
}

/** Rows a rendered or built page actually carries: each archive link and its companion. */
export function observedArchiveLinkRows(source, html, base) {
  const entries = [];
  for (const link of collectArticleLinks(html)) {
    if (!link.classes.includes(ARCHIVE_LINK_CLASS)) continue;
    const companion = nextElementSibling(link.node, link.parent);
    const route = cardRoute(link.href, base);
    entries.push({
      original: companion && tokens(companion).includes(ORIGINAL_LINK_CLASS) ? attrsOf(companion).href ?? null : null,
      target: route?.id ?? null,
      anchor: route?.fragment ?? null,
      match: link.attrs['data-archive-match'] ?? null,
    });
  }
  return aggregateRows(source, entries);
}

/** Rows present on one side only (JSON-comparable), for a readable failure. */
export function diffArchiveLinkRows(expected, actual) {
  const FIELDS = ['source', 'original', 'target', 'anchor', 'match', 'count'];
  const counts = (rows) => {
    const map = new Map();
    for (const row of rows) {
      const key = JSON.stringify(FIELDS.map((field) => row[field] ?? null));
      map.set(key, (map.get(key) ?? 0) + 1);
    }
    return map;
  };
  const [want, have] = [counts(expected), counts(actual)];
  const only = (a, b) => [...a]
    .filter(([key, n]) => (b.get(key) ?? 0) < n)
    .map(([key]) => Object.fromEntries(JSON.parse(key).map((value, i) => [FIELDS[i], value])));
  return { missing: only(want, have), unexpected: only(have, want) };
}
