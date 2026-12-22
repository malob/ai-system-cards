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
// content hashes; experiment 24 checked one archived print on each):
// www-cdn.anthropic.com/<sha1>/<name>.pdf and /<sha1>.pdf, assets.claude.com/
// <sha1>.pdf (the 2026 CDN), cdn.sanity.io/files/<project>/<dataset>/<sha1>.pdf.
// A hash identifies one exact print: the strongest identity a link can carry.
const CDN_HASH_PATH = /^\/([0-9a-f]{40})(?:\.pdf)?(?:\/|$)/;
export const CONTENT_ADDRESSED_PATHS = new Map([
  ['www-cdn.anthropic.com', CDN_HASH_PATH],
  ['assets.claude.com', CDN_HASH_PATH],
  ['cdn.sanity.io', /^\/files\/[^/]+\/[^/]+\/([0-9a-f]{40})\.[a-z0-9]+$/],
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

function safeDecode(value) {
  try {
    return decodeURI(value);
  } catch {
    return value;
  }
}

/**
 * Scheme-, `www.`- and trailing-slash-insensitive key for a document URL; the
 * fragment is dropped and the query kept. anthropic.com serves every document
 * pointer both as /<doc-slug> and as /document/<doc-slug> (verified by
 * redirect for every archived Anthropic document, experiment 24), so the
 * /document segment is folded on that host only.
 */
export function urlKey(href) {
  const url = httpUrl(href);
  if (!url) return null;
  const host = url.hostname.toLowerCase().replace(/^www\./, '');
  let path = safeDecode(url.pathname).replace(/\/+$/, '');
  if (host === 'anthropic.com') path = path.replace(/^\/document(?=\/)/, '');
  return `${host}${path}${url.search}`;
}

/** The exact print a content-addressed CDN URL names, or null. */
export function contentHash(href) {
  const url = httpUrl(href);
  const path = url && CONTENT_ADDRESSED_PATHS.get(url.hostname.toLowerCase());
  return path?.exec(url.pathname)?.[1] ?? null;
}

/**
 * The page a PDF open-parameter fragment names (`#page=83`, `#page=3&zoom=…`).
 * Google Docs prints write fractional destinations (`#page=83.26`); viewers
 * open the integer page, so this does too.
 */
export function pdfPage(href) {
  const hash = httpUrl(href)?.hash ?? '';
  for (const param of hash.replace(/^#/, '').split('&')) {
    const match = /^page=(\d+(?:\.\d+)?)$/i.exec(param);
    if (match) {
      const page = Math.trunc(Number(match[1]));
      return page >= 1 ? page : null;
    }
  }
  return null;
}

/**
 * documents: [{ id: 'vendor/slug', title, sha1, sourceUrl, canonicalUrls?: [],
 *   priorRevisions?: [{ sha1, label }], pages: number[] }]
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
    const document = Object.freeze({
      id: raw.id,
      title: String(raw.title ?? raw.id),
      pages: new Set(raw.pages ?? []),
    });
    byId.set(raw.id, document);
    claim(byHash, raw.sha1, { document, kind: MATCH_KINDS.EXACT }, 'print');
    for (const prior of raw.priorRevisions ?? []) {
      if (typeof prior?.sha1 !== 'string' || !SHA1.test(prior.sha1)) {
        throw new TypeError(`${raw.id}: prior revision sha1 must be 40 lowercase hex digits`);
      }
      if (typeof prior.label !== 'string' || !prior.label.trim()) {
        throw new TypeError(`${raw.id}: prior revision ${prior.sha1} needs a label`);
      }
      claim(byHash, prior.sha1, { document, kind: MATCH_KINDS.PRIOR, label: prior.label.trim() }, 'print');
    }
    if (raw.canonicalUrls !== undefined && !Array.isArray(raw.canonicalUrls)) {
      throw new TypeError(`${raw.id}: canonicalUrls must be a list`);
    }
    const urls = [
      ...(raw.canonicalUrls ?? []).map((href) => [href, MATCH_KINDS.POINTER]),
      ...(raw.sourceUrl === undefined || raw.sourceUrl === null ? [] : [[raw.sourceUrl, MATCH_KINDS.SOURCE]]),
    ];
    for (const [href, kind] of urls) {
      if (contentHash(href)) continue; // a CDN URL is identified by its hash above
      const key = urlKey(href);
      if (!key) throw new TypeError(`${raw.id}: ${kind} must be an http(s) URL: ${href}`);
      claim(byUrl, key, { document, kind }, 'URL');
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

function archiveTitle(target, original) {
  const where = target.page ? `, page ${target.page}` : '';
  const revision = target.kind === MATCH_KINDS.PRIOR
    ? ` The link names an earlier print (${target.priorLabel}); this archive holds the current revision.`
    : '';
  return `Opens this archive’s copy of ${target.title}${where}.${revision} Original link: ${original}`;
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
          title: `Original link: ${original}`,
          ariaLabel: `Original: ${target.title} (publisher’s link)`,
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
  const walk = (node, parent) => {
    if (node.tagName === 'a') {
      const attrs = attrsOf(node);
      const classes = tokens(node);
      if (classes.includes('pagemark')) page = Number(/^p-(\d+)$/.exec(attrs.id ?? '')?.[1]) || page;
      links.push({
        node,
        parent,
        href: attrs.href ?? null,
        classes,
        text: textOf(node).replace(/\s+/g, ' ').trim(),
        page,
        attrs,
      });
    }
    for (const child of node.childNodes ?? []) walk(child, node);
  };
  walk(root, null);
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

/**
 * Audit re-pointed links in rendered HTML. `targetIds(id)` returns the element
 * IDs of the archived document's own page (a Map of id → occurrence count, or
 * null when that page does not exist), so a link is accepted only when its
 * route exists and its page marker exists exactly once there. Also fails a
 * link to a hosted document that was left external, a companion without its
 * archive link, and any other link into a card route.
 */
export function auditArchiveLinks(html, { index, base, targetIds }) {
  const findings = [];
  const stats = { archiveLinks: 0, pageAnchored: 0, priorRevision: 0 };
  const routePattern = new RegExp(`^${base.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}([^/#?]+/[^/#?]+)/(?:#(.*))?$`);
  for (const link of collectArticleLinks(html)) {
    const { href, classes } = link;
    const at = { page: link.page, text: link.text, href };
    if (classes.includes(ARCHIVE_LINK_CLASS)) {
      stats.archiveLinks += 1;
      const route = routePattern.exec(href ?? '');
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
      if (expected.page) stats.pageAnchored += 1;
      if (expected.kind === MATCH_KINDS.PRIOR) stats.priorRevision += 1;
      const ids = targetIds(route[1]);
      if (!ids) {
        findings.push({ kind: 'archive-link-missing-route', route: route[1], ...at });
      } else if (route[2] !== undefined && ids.get(route[2]) !== 1) {
        findings.push({
          kind: 'archive-link-missing-target',
          route: route[1],
          targetId: route[2],
          count: ids.get(route[2]) ?? 0,
          ...at,
        });
      }
      continue;
    }
    if (classes.includes(ORIGINAL_LINK_CLASS)) {
      const previous = link.parent?.childNodes?.[link.parent.childNodes.indexOf(link.node) - 1];
      if (!(previous?.tagName === 'a' && tokens(previous).includes(ARCHIVE_LINK_CLASS))) {
        findings.push({ kind: 'orphan-original-link', ...at });
      }
      continue;
    }
    if (routePattern.test(href ?? '')) {
      findings.push({ kind: 'unclassified-card-route-link', ...at });
    } else if (resolveArchiveLink(href, index)) {
      findings.push({ kind: 'hosted-document-left-external', target: resolveArchiveLink(href, index).id, ...at });
    }
  }
  return { findings, stats };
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
