// Unified pipeline turning a stitched system card into HTML plus a table of
// contents. GFM for tables/footnotes, directives for :::transcript/:::example
// boxes, raw HTML passthrough for the complex tables.
import { unified } from 'unified';
import remarkParse from 'remark-parse';
import remarkGfm from 'remark-gfm';
import remarkDirective from 'remark-directive';
import remarkRehype from 'remark-rehype';
import rehypeRaw from 'rehype-raw';
import rehypeSlug from 'rehype-slug';
import rehypeStringify from 'rehype-stringify';
import { visit, SKIP } from 'unist-util-visit';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { join, basename } from 'node:path';
import { parseFragment } from 'parse5';
import { rehypeArchiveLinks } from './archive-links.js';

export const GENERATED_FNREF_ATTRIBUTE = 'data-site-generated';
export const GENERATED_FNREF_VALUE = 'fnref-shim-v1';

const SOURCE_FIGURE_SKIP_PATTERN = /^<!--\s*figure\s+(p\d{3,}-[1-9]\d*\.png)\s+skipped\s*:\s*(\S[\s\S]*?)\s*-->$/i;
const FORBIDDEN_RAW_TAGS = new Set([
  'audio', 'base', 'canvas', 'embed', 'iframe', 'link', 'listing', 'meta', 'noembed',
  'noframes', 'noscript', 'object', 'picture', 'plaintext', 'script', 'source', 'style',
  'template', 'textarea', 'title', 'track', 'video', 'xmp',
]);
// Elements whose authored child text is suppressed or reduced to control UI by
// the HTML user-agent stylesheet. Active/fallback containers (canvas, media,
// noscript, template, etc.) are separately forbidden above.
const BROWSER_HIDDEN_RAW_TAGS = new Set(['datalist', 'option', 'optgroup', 'rp', 'select']);
const BROWSER_HIDDEN_RAW_CLASSES = new Set(['fnref-shim', 'sidenote']);
const SOURCE_RAW_CLASSES = new Set(['chip', 'hl', 'hl-orange', 'hl-green', 'hl-amber', 'ph']);
const MECHANICAL_RAW_CLASSES = new Set(['fn-html', 'fnref-shim', 'pagemark']);
// Raw-HTML vocabulary observed in canonical source sections, plus explicitly
// supported semantic containers whose visibility is checked below. Markdown
// handles ordinary structure; raw HTML exists mainly for complex source tables
// and documented inline transcription spans. New tags/attributes require a
// semantic review instead of inheriting legacy browser presentation behavior
// such as font[color] or table[bgcolor].
const AUTHORED_RAW_ATTRIBUTES = new Map([
  ['a', new Set(['href'])],
  ['b', new Set()],
  ['br', new Set()],
  ['details', new Set(['open'])],
  ['dialog', new Set(['open'])],
  ['i', new Set()],
  ['li', new Set()],
  ['ol', new Set()],
  ['p', new Set()],
  ['pre', new Set()],
  ['rb', new Set()],
  ['rt', new Set()],
  ['rtc', new Set()],
  ['ruby', new Set()],
  ['small', new Set()],
  ['span', new Set(['aria-hidden', 'class'])],
  ['sub', new Set()],
  ['sup', new Set()],
  ['table', new Set()],
  ['tbody', new Set()],
  ['td', new Set(['colspan', 'rowspan'])],
  ['th', new Set(['colspan', 'rowspan'])],
  ['tr', new Set()],
  ['u', new Set()],
  ['ul', new Set()],
]);

export class AuthoredHtmlPolicyError extends Error {
  constructor(finding) {
    super('Authored HTML cannot hide semantic content');
    this.name = 'AuthoredHtmlPolicyError';
    this.code = 'BROWSER_HIDDEN_AUTHORED_CONTENT';
    this.finding = finding;
  }
}

function activeJavascriptUrl(value) {
  return /^[\u0000-\u0020]*javascript:/i.test(
    value.replace(/[\u0009\u000a\u000d]/g, ''),
  );
}

function hiddenMechanism(tagName, attrs, classNames, mechanicalFnref) {
  if (mechanicalFnref) return null;
  if (Object.hasOwn(attrs, 'hidden')) return 'hidden-attribute';
  if (Object.hasOwn(attrs, 'inert')) return 'inert-attribute';
  if (attrs['aria-hidden']?.trim().toLowerCase() === 'true') return 'aria-hidden';
  if (Object.hasOwn(attrs, 'popover')) return 'closed-popover';
  if (tagName === 'details' && !Object.hasOwn(attrs, 'open')) return 'closed-details';
  if (tagName === 'dialog' && !Object.hasOwn(attrs, 'open')) return 'closed-dialog';
  if (BROWSER_HIDDEN_RAW_TAGS.has(tagName)) return `browser-hidden-${tagName}`;
  if (tagName === 'input' && attrs.type?.trim().toLowerCase() === 'hidden') {
    return 'hidden-input';
  }
  const hiddenClass = classNames.find((className) => BROWSER_HIDDEN_RAW_CLASSES.has(className));
  if (hiddenClass && !(hiddenClass === 'fnref-shim' && mechanicalFnref)) {
    return `site-hidden-class:${hiddenClass}`;
  }
  return null;
}

function inspectRawHtml(value, {
  allowMechanical = false,
  allowHiddenForAudit = false,
} = {}) {
  const exactComment = /^\s*<!--[\s\S]*-->\s*$/.test(value);
  if (!exactComment && /<\/?article\b/i.test(value)) {
    throw new Error('Authored HTML cannot cross the article boundary');
  }
  let foundMechanicalFnref = false;
  const walk = (rawNode) => {
    if (rawNode.tagName) {
      const attrs = Object.fromEntries(
        (rawNode.attrs ?? []).map(({ name, value: attributeValue }) => [name, attributeValue]),
      );
      const classNames = (attrs.class ?? '').split(/\s+/).filter(Boolean);
      const generatedFnref = allowMechanical
        && rawNode.tagName === 'span'
        && attrs.class === 'fnref-shim'
        && attrs[GENERATED_FNREF_ATTRIBUTE] === GENERATED_FNREF_VALUE
        && Object.keys(attrs).length === 2;
      // Portable Markdown is a public string artifact created by portableBody,
      // so it retains its historical exact hidden shim shape. Production site
      // input is provenance-gated before transformation; this compatibility
      // shape is therefore never a way for authored card Markdown to enter.
      const portableFnref = allowMechanical
        && rawNode.tagName === 'span'
        && attrs.class === 'fnref-shim'
        && Object.hasOwn(attrs, 'hidden')
        && Object.keys(attrs).length === 2;
      const mechanicalFnref = generatedFnref || portableFnref;
      foundMechanicalFnref ||= generatedFnref;
      if (
        classNames.includes('source-figure-skip')
        || Object.hasOwn(attrs, 'data-figure')
        || Object.hasOwn(attrs, 'data-reason-sha256')
      ) {
        throw new Error('Authored HTML contains active or reserved projection markup');
      }
      if (
        rawNode.namespaceURI !== 'http://www.w3.org/1999/xhtml'
        || FORBIDDEN_RAW_TAGS.has(rawNode.tagName)
        || Object.keys(attrs).some((name) => /^on/i.test(name))
        || Object.hasOwn(attrs, 'background')
        || Object.hasOwn(attrs, 'poster')
        || (rawNode.tagName === 'input' && attrs.type?.trim().toLowerCase() === 'image')
        || Object.entries(attrs).some(([name, attributeValue]) => (
          ['action', 'formaction', 'href', 'src', 'xlink:href'].includes(name)
          && activeJavascriptUrl(attributeValue)
        ))
      ) {
        throw new Error('Authored HTML contains active or reserved projection markup');
      }
      const mechanism = hiddenMechanism(rawNode.tagName, attrs, classNames, mechanicalFnref);
      if (mechanism && !allowHiddenForAudit) {
        throw new AuthoredHtmlPolicyError({
          kind: 'browser-hidden-authored-content',
          mechanism,
          tagName: rawNode.tagName,
        });
      }
      if (!allowMechanical) {
        const allowedAttributes = AUTHORED_RAW_ATTRIBUTES.get(rawNode.tagName);
        const unsupportedAttribute = allowedAttributes
          ? Object.keys(attrs).find((name) => !allowedAttributes.has(name))
          : null;
        const unsupportedClass = classNames.find((className) => !SOURCE_RAW_CLASSES.has(className));
        if (!allowedAttributes || unsupportedAttribute || unsupportedClass) {
          throw new AuthoredHtmlPolicyError({
            kind: 'browser-hidden-authored-content',
            mechanism: !allowedAttributes
              ? `untrusted-presentation-tag:${rawNode.tagName}`
              : unsupportedAttribute
                ? `untrusted-presentation-attribute:${rawNode.tagName}.${unsupportedAttribute}`
                : `untrusted-presentation-class:${unsupportedClass}`,
            tagName: rawNode.tagName,
          });
        }
      }
      const allowedClasses = allowMechanical
        ? new Set([...SOURCE_RAW_CLASSES, ...MECHANICAL_RAW_CLASSES])
        : SOURCE_RAW_CLASSES;
      if (
        (!allowHiddenForAudit && classNames.some((className) => !allowedClasses.has(className)))
        || (Object.hasOwn(attrs, GENERATED_FNREF_ATTRIBUTE) && !mechanicalFnref)
        || (Object.hasOwn(attrs, 'style') && !allowHiddenForAudit)
      ) {
        throw new Error('Authored HTML contains active or reserved projection markup');
      }
    }
    for (const child of rawNode.childNodes ?? []) walk(child);
    if (rawNode.content) walk(rawNode.content);
  };
  walk(parseFragment(value));
  return { foundMechanicalFnref };
}

/** Fail before site transforms can make authored raw HTML indistinguishable. */
export function assertSafeAuthoredMarkdown(markdown) {
  if (typeof markdown !== 'string') throw new TypeError('markdown must be a string');
  const tree = unified().use(remarkParse).use(remarkGfm).parse(markdown);
  visit(tree, 'html', (node) => {
    try {
      inspectRawHtml(node.value ?? '');
    } catch (error) {
      if (error instanceof AuthoredHtmlPolicyError && node.position?.start?.offset !== undefined) {
        error.finding.offset = node.position.start.offset;
      }
      throw error;
    }
  });
}

// PNG IHDR: width/height as big-endian u32 at offsets 16/20
function pngSize(path) {
  try {
    const buf = readFileSync(path);
    return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
  } catch {
    return null;
  }
}

function remarkBoxes() {
  return (tree) => {
    visit(tree, (node) => {
      if (node.type !== 'containerDirective') return;
      // A speaker turn inside a transcript: role-colored block with a label.
      if (node.name === 'turn') {
        const role = node.attributes?.role === 'user' ? 'user' : 'assistant';
        const label = node.attributes?.label ?? (role === 'user' ? 'User' : 'Assistant');
        node.data = { hName: 'div', hProperties: { className: ['turn', `turn-${role}`] } };
        // label="" = the PDF shows a bare bubble with no speaker label
        // (claude-opus-5 pilot quotes) — emit no label element at all
        if (label) {
          node.children.unshift({
            type: 'paragraph',
            data: { hName: 'div', hProperties: { className: ['turn-label'] } },
            children: [{ type: 'text', value: label }],
          });
        }
        return;
      }
      // A caption block: uniform small/muted styling attached to the
      // preceding figure/table/transcript (D23 — captions are a first-class
      // construct, not styling accidents).
      if (node.name === 'caption') {
        node.data = { hName: 'div', hProperties: { className: ['caption'] } };
        return;
      }
      if (node.name !== 'transcript' && node.name !== 'example') return;
      const title = node.attributes?.title;
      node.data = {
        hName: 'aside',
        hProperties: { className: ['box', `box-${node.name}`] },
      };
      const label = title ?? (node.name === 'transcript' ? 'Transcript' : 'Example');
      node.children.unshift({
        type: 'paragraph',
        data: { hName: 'div', hProperties: { className: ['box-label'] } },
        children: [{ type: 'text', value: label }],
      });
    });
  };
}

// Turn a real Markdown HTML-comment node documenting an authorized raster
// omission into immutable final-DOM evidence. Code/fence contents are not HTML
// nodes, so comment-looking examples cannot forge a sentinel. The independent
// built-page audit binds both filename and normalized reason digest to the
// source-inventory allow-skip entry.
function remarkSourceFigureSkips({ allowHiddenAuthoredHtmlForAudit = false } = {}) {
  return (tree) => {
    visit(tree, 'html', (node) => {
      const match = SOURCE_FIGURE_SKIP_PATTERN.exec(node.value ?? '');
      if (match) {
        const filename = match[1];
        const reason = match[2].trim();
        const page = Number(/^p(\d+)-/.exec(filename)[1]);
        const digest = createHash('sha256').update(reason).digest('hex');
        node.value = (
          `<span hidden class="source-figure-skip" data-figure="${filename}" data-page="p.${page}" `
          + `data-reason-sha256="${digest}"></span>`
        );
        return;
      }
      const { foundMechanicalFnref } = inspectRawHtml(node.value ?? '', {
        allowMechanical: true,
        allowHiddenForAudit: allowHiddenAuthoredHtmlForAudit,
      });
      if (foundMechanicalFnref) {
        node.value = node.value.replace(
          ` ${GENERATED_FNREF_ATTRIBUTE}="${GENERATED_FNREF_VALUE}"`,
          '',
        );
      }
    });
  };
}

// Lettered sub-lists: the source marks them 'a.' 'b.' 'c.' as literal text
// inside bullet items (markdown has no lettered markers). A list whose items
// ALL lead with consecutive letters becomes <ol type="a"> with the literal
// prefixes stripped — ordered semantics, letter markers, content untouched.
function romanValue(token = '') {
  const v = { i: 1, v: 5, x: 10, l: 50 };
  if (!token || !/^[ivxl]+$/.test(token)) return 0;
  let total = 0;
  for (let i = 0; i < token.length; i += 1) {
    const cur = v[token[i]];
    const nxt = v[token[i + 1]] ?? 0;
    total += cur < nxt ? -cur : cur;
  }
  return total;
}

function remarkLetterLists() {
  return (tree) => {
    visit(tree, 'list', (node) => {
      if (node.ordered) return;
      const leads = node.children.map((li) => {
        const para = li.children?.[0];
        const kids = para?.children ?? [];
        // an inline page marker (`- <!-- p.44 -->a. On …`) parses as a
        // leading html node — skip comments so it can't defeat the letter
        // detection (opus-5 p.44 rendered `• a.` where the PDF has a plain
        // lettered list)
        let k = 0;
        while (k < kids.length && kids[k].type === 'html' && /^<!--[\s\S]*?-->\s*$/.test(kids[k].value ?? '')) k++;
        const text = kids[k];
        if (text?.type === 'text') {
          const r = /^([ivxl]+)([.)])\s+/.exec(text.value);
          const m = /^([a-z])([.)])\s+/.exec(text.value);
          if (!m && !r) return null;
          return { text, letter: m ? m[1] : '', roman: r ? r[1] : '', len: (m ?? r)[0].length,
                   rlen: r ? r[0].length : 0 };
        }
        // a BOLD letter marker ('**c.** …', source-faithful in the
        // risk-report taxonomy) parses as a leading strong node whose text
        // is just the letter — accept it and drop the whole strong
        if (text?.type === 'strong' && text.children?.length === 1
            && text.children[0].type === 'text') {
          const m = /^([a-z])([.)])\s*$/.exec(text.children[0].value.trim());
          if (m) return { para, strongIdx: k, letter: m[1], len: 0 };
        }
        return null;
      });
      if (leads.some((l) => !l)) return;
      // lower-roman sub-lists ('i. Since then…', 'ii. …', 'iii. …',
      // alignment-risk-update-2026-12 p.9): the marker is the numeral
      const romans = leads.map((l) => romanValue(l.roman));
      const roman = leads.length >= 2 && romans.every((v, i) => v === i + 1);
      // a ONE-item lettered list ('a. The most capable models…', p.8) is
      // lettered when its letter is 'a'
      const seq = leads.every((l, i) => l.letter.charCodeAt(0) === 97 + i)
        && (leads.length >= 2 || leads[0].letter === 'a');
      if (!roman && !seq) return;
      for (const l of leads) {
        if (l.text) {
          l.text.value = l.text.value.slice(roman ? l.rlen : l.len);
        } else {
          // bold letter marker: remove the strong node and any following
          // whitespace-only text node
          l.para.children.splice(l.strongIdx, 1);
          const nxt = l.para.children[l.strongIdx];
          if (nxt?.type === 'text') nxt.value = nxt.value.replace(/^\s+/, '');
        }
      }
      node.ordered = true;
      node.data = { ...(node.data ?? {}), hProperties: { type: roman ? 'i' : 'a' } };
    });
  };
}

// `:chip[Label]` → a colored pill. Color resolved from the per-card registry
// (label → color name); unknown labels fall back to gray.
function remarkChips(chips = {}) {
  return (tree) => {
      visit(tree, 'textDirective', (node) => {
    if (node.name !== 'ph') return;
    node.data = {
      hName: 'span',
      hProperties: { className: ['ph'] },
    };
  });

visit(tree, 'textDirective', (node) => {
      if (node.name !== 'chip') return;
      const label = (node.children ?? []).map((c) => c.value ?? '').join('');
      const color = chips[label] ?? 'gray';
      node.data = {
        hName: 'span',
        hProperties: { className: ['chip', `chip-${color}`] },
      };
    });
  };
}

function hasClass(node, cls) {
  const c = node.properties?.className;
  return Array.isArray(c) ? c.includes(cls) : c === cls;
}

// A chip inside a raw table cell (<span class="chip">Label</span>, from the
// table builder) takes its color from the same per-card registry as a prose
// :chip[Label].
function rehypeTableChips(chips = {}) {
  return (tree) => {
    visit(tree, 'element', (node) => {
      const cls = node.properties?.className;
      if (node.tagName !== 'span' || !Array.isArray(cls) || cls.length !== 1 || cls[0] !== 'chip') return;
      node.properties.className = ['chip', `chip-${chips[textOf(node).trim()] ?? 'gray'}`];
    });
  };
}

// A footnote reference set in a heading ('4 CB²⁴ weapons threat model 1',
// risk-report-2026-02 p.64) is not part of the heading's name: it is held out
// while anchor ids and TOC titles are computed, then put back.
function isFootnoteRefSup(node) {
  return node?.type === 'element' && node.tagName === 'sup'
    && (node.children ?? []).some((c) => c.type === 'element'
      && Object.hasOwn(c.properties ?? {}, 'dataFootnoteRef'));
}

function rehypeHoldHeadingFootnoteRefs(held) {
  return (tree) => {
    visit(tree, 'element', (node) => {
      if (!/^h[1-6]$/.test(node.tagName)) return;
      node.children = node.children.map((child) => {
        if (!isFootnoteRefSup(child)) return child;
        const placeholder = { type: 'element', tagName: 'span', properties: {}, children: [] };
        held.set(placeholder, child);
        return placeholder;
      });
    });
  };
}

function rehypeRestoreHeadingFootnoteRefs(held) {
  return (tree) => {
    visit(tree, 'element', (node, index, parent) => {
      if (!parent || !held.has(node)) return;
      parent.children[index] = held.get(node);
    });
  };
}

function rehypeArticle(opts = {}) {
  return (tree) => {
    // A pagemark in its own paragraph directly before a heading floats far
    // above it (headings carry large top margins). Move it inside the
    // heading so it aligns with the first text of that page.
    visit(tree, 'element', (node, index, parent) => {
      if (!parent || node.tagName !== 'p') return;
      const kids = node.children.filter((c) => !(c.type === 'text' && !c.value.trim()));
      if (kids.length !== 1 || kids[0].tagName !== 'a' || !hasClass(kids[0], 'pagemark')) return;
      let ni = index + 1;
      while (parent.children[ni]?.type === 'text' && !parent.children[ni].value.trim()) ni += 1;
      const next = parent.children[ni];
      if (next?.type === 'element' && /^h[2-6]$/.test(next.tagName)) {
        next.children.unshift(kids[0]);
        parent.children.splice(index, 1);
        return index;
      }
    });
    // A paragraph that contains ONLY a page marker (no text) is an empty
    // between-blocks marker; tag it so CSS can collapse its height. (Cannot use
    // `.pagemark:only-child` in CSS — that ignores text-node siblings and would
    // wrongly match prose paragraphs that contain one inline marker.)
    visit(tree, 'element', (node) => {
      if (node.tagName !== 'p') return;
      const kids = node.children.filter((c) => !(c.type === 'text' && !c.value.trim()));
      if (kids.length === 1 && kids[0].tagName === 'a' && hasClass(kids[0], 'pagemark')) {
        const c = node.properties.className;
        node.properties.className = Array.isArray(c) ? [...c, 'pagemark-row'] : ['pagemark-row'];
      }
    });
    // A code box that continues across a PDF page break arrives as one fence
    // per page with the page marker between them (a marker inside a fence
    // would render literally, so the canon never merges them). Join
    // consecutive <pre> siblings separated only by page markers into ONE box
    // and place each marker inside the code at the join, so its gutter label
    // sits beside the line where the page turns instead of stacking below the
    // box (the §9.2 blocklists: fable-5 pp.316–317, opus-5 pp.191–193,
    // fable-5.1 pp.210–212). A continuation fence's info string is the PDF's
    // repeated code-box chrome, not content, and is dropped with the fence.
    const pagemarksOnly = (n) => {
      if (n?.type !== 'element') return null;
      if (n.tagName === 'a' && hasClass(n, 'pagemark')) return [n];
      if (n.tagName !== 'p') return null;
      const kids = n.children.filter((c) => !(c.type === 'text' && !c.value.trim()));
      return kids.length && kids.every((c) => c.tagName === 'a' && hasClass(c, 'pagemark'))
        ? kids
        : null;
    };
    visit(tree, 'element', (node, index, parent) => {
      if (!parent || node.tagName !== 'pre') return;
      const code = node.children.find((c) => c.tagName === 'code');
      if (!code) return;
      let end = index;
      for (;;) {
        let i = end + 1;
        const marks = [];
        while (parent.children[i]) {
          const c = parent.children[i];
          if (c.type === 'text' && !c.value.trim()) {
            i += 1;
            continue;
          }
          const pm = pagemarksOnly(c);
          if (!pm) break;
          marks.push(...pm);
          i += 1;
        }
        const next = parent.children[i];
        if (!marks.length || next?.type !== 'element' || next.tagName !== 'pre') break;
        const nextCode = next.children.find((c) => c.tagName === 'code');
        if (!nextCode) break;
        const last = code.children[code.children.length - 1];
        if (!(last?.type === 'text' && last.value.endsWith('\n'))) {
          code.children.push({ type: 'text', value: '\n' });
        }
        code.children.push(...marks, ...nextCode.children);
        end = i;
      }
      if (end !== index) parent.children.splice(index + 1, end - index);
    });
    // Paragraphs made of figure images → a <figure> card. CONSECUTIVE image
    // paragraphs are merged into ONE card, so a multi-panel figure (stacked
    // charts, plus the running-title strip the PDF repeats atop each page the
    // figure spans) reads as a single unit instead of N separate boxes. The
    // merge STOPS at a page marker — so per-page deep-links stay correctly
    // placed between cards — and at a caption or any non-image block.
    const parseImgPara = (p) => {
      if (!p || p.type !== 'element' || p.tagName !== 'p') return null;
      const kids = p.children.filter((c) => !(c.type === 'text' && !c.value.trim()));
      const pagemarks = [];
      let k = 0;
      while (kids[k]?.tagName === 'a' && hasClass(kids[k], 'pagemark')) pagemarks.push(kids[k++]);
      const rest = kids.slice(k);
      if (!rest.length) return null; // pagemark-only / empty
      const last = rest[rest.length - 1];
      const caption = last.tagName === 'em' ? last : null;
      const imgs = caption ? rest.slice(0, -1) : rest;
      if (!imgs.length || !imgs.every((c) => c.tagName === 'img')) return null;
      return { pagemarks, imgs, caption };
    };
    visit(tree, 'element', (node, index, parent) => {
      if (!parent) return;
      const head = parseImgPara(node);
      if (!head) return;
      const imgs = [...head.imgs];
      let caption = head.caption;
      let endIdx = index; // last sibling folded into this figure
      const panels = [...imgs]; // images, and the hidden notes between them
      // walk forward over consecutive image paragraphs (blank text skipped),
      // stopping at a page boundary (pagemark) or any non-image block. The
      // hidden note of a reviewed skipped image is kept in its place: it does
      // not end the figure (claude-haiku-5-5 p.73)
      for (let i = index + 1; !caption; ) {
        const notes = [];
        for (let c = parent.children[i]; (c?.type === 'text' && !c.value.trim())
          || (c?.tagName === 'span' && hasClass(c, 'source-figure-skip')); c = parent.children[i]) {
          if (c.type !== 'text') notes.push(c);
          i += 1;
        }
        const parsed = parseImgPara(parent.children[i]);
        if (!parsed || parsed.pagemarks.length) break;
        imgs.push(...parsed.imgs);
        panels.push(...notes, ...parsed.imgs);
        caption = parsed.caption;
        endIdx = i;
        i += 1;
      }
      const zoom = (img) => ({
        type: 'element',
        tagName: 'a',
        properties: { href: img.properties.src, className: ['figure-zoom'] },
        children: [img],
      });
      // the card wraps every panel; .figure-zoom stays the per-image lightbox link
      const card = {
        type: 'element',
        tagName: 'div',
        properties: { className: ['figure-card'] },
        children: panels.map((n) => (n.tagName === 'img' ? zoom(n) : n)),
      };
      const figure = { type: 'element', tagName: 'figure', properties: {}, children: [card] };
      let captionChildren = caption?.children;
      if (!captionChildren) {
        // caption in the paragraph after the group: <p><em>…</em></p>
        let nextIdx = endIdx + 1;
        while (
          parent.children[nextIdx]?.type === 'text' &&
          !parent.children[nextIdx].value.trim()
        ) {
          nextIdx += 1;
        }
        const next = parent.children[nextIdx];
        const nk =
          next?.tagName === 'p'
            ? next.children.filter((c) => !(c.type === 'text' && !c.value.trim()))
            : [];
        if (nk.length === 1 && nk[0].tagName === 'em') {
          captionChildren = nk[0].children;
          endIdx = nextIdx; // consume the caption paragraph too
        }
      }
      if (captionChildren) {
        figure.children.push({
          type: 'element',
          tagName: 'figcaption',
          properties: {},
          children: captionChildren,
        });
      }
      const replacement = [
        ...head.pagemarks.map((a) => ({
          type: 'element',
          tagName: 'p',
          properties: {},
          children: [a],
        })),
        figure,
      ];
      parent.children.splice(index, endIdx - index + 1, ...replacement);
      return index + replacement.length; // continue after the figure
    });

    // An image left inside a line of text is a glyph the PDF printed as a
    // picture (an emoji, claude-opus-4-7 p.29): it keeps its place, at text size.
    visit(tree, 'element', (node, index, parent) => {
      if (node.tagName !== 'img' || parent?.tagName !== 'p') return;
      const page = Number(/\/p(\d+)-\d+\.png$/.exec(String(node.properties.src))?.[1]);
      node.properties.className = ['line-glyph'];
      node.properties.alt = `Symbol on page ${page} of the PDF`;
    });

    // Table captions are plain markdown paragraphs (e.g. *__[Table 2.2.1.A] …__*)
    // and otherwise render at body size — tag them so they match figcaptions.
    visit(tree, 'element', (node) => {
      if (node.tagName !== 'p') return;
      const kids = node.children.filter((c) => !(c.type === 'text' && !c.value.trim()));
      if (!kids.length) return;
      if (/^\s*\[(Table|Figure)\b/.test(textOf(node))) {
        const cls = node.properties.className;
        node.properties.className = Array.isArray(cls) ? [...cls, 'tablecap'] : ['tablecap'];
      }
    });

    visit(tree, 'element', (node, index, parent) => {
      if (node.tagName === 'img') {
        node.properties.loading = 'lazy';
        node.properties.decoding = 'async';
        if (opts.figuresDir && !node.properties.width) {
          const size = pngSize(join(opts.figuresDir, basename(String(node.properties.src))));
          if (size) Object.assign(node.properties, size);
        }
      }
      // wrap tables for horizontal overflow
      if (node.tagName === 'table' && parent && !hasClass(parent, 'table-wrap')) {
        parent.children[index] = {
          type: 'element',
          tagName: 'div',
          properties: { className: ['table-wrap'] },
          children: [node],
        };
        return SKIP;
      }
    });
  };
}

const ALT_MAX = 180;

// A caption's label and first sentence ('Figure 3.19: Evaluation results on …'),
// the short name an image needs: the caption itself is read right after it.
export function captionName(text) {
  const t = text.replace(/\s+/g, ' ').trim();
  const lead = /^\[?(?:Figure|Table)\b[^\]:]{0,40}[\]:]\s*/.exec(t)?.[0].length ?? 0;
  const stop = t.slice(lead).search(/[.?!](?=\s+["“([]?[A-Z0-9])/);
  const name = stop < 0 ? t : t.slice(0, lead + stop + 1);
  if (name.length <= ALT_MAX) return name;
  return `${name.slice(0, name.lastIndexOf(' ', ALT_MAX))}…`;
}

const captionText = (node) => (node.type === 'text' ? node.value
  : node.tagName === 'sup' ? '' : (node.children ?? []).map(captionText).join(''));

// Every figure image is a zoom link, so it needs a name (an unnamed one is
// announced as a bare link or a file path). It comes from the caption that
// follows, across a page marker or a further panel; one without a caption is
// named by its page. The publisher's words only, nothing described (D82).
function rehypeFigureAlt() {
  return (tree) => {
    const flush = (imgs, caption) => imgs.forEach((img, i) => {
      const page = Number(/\/p(\d+)-\d+\.png$/.exec(String(img.properties.src))?.[1]);
      const name = caption ? captionName(caption)
        : page ? `Figure on page ${page} of the PDF` : '';
      img.properties.alt = name && imgs.length > 1 && caption
        ? `${name} (image ${i + 1} of ${imgs.length})` : name;
    });
    const images = (node) => (node.tagName === 'img' ? [node]
      : (node.children ?? []).flatMap(images));
    visit(tree, (parent) => {
      if (!parent.children?.some((c) => c.tagName === 'figure')) return;
      let imgs = [];
      for (const child of parent.children) {
        if (child.type === 'comment' || (child.type === 'text' && !child.value.trim())) continue;
        if (child.tagName === 'figure') {
          const own = child.children.find((c) => c.tagName === 'figcaption');
          imgs.push(...images(child));
          if (own) {
            flush(imgs, captionText(own));
            imgs = [];
          }
          continue;
        }
        const kids = (child.children ?? []).filter((c) => !(c.type === 'text' && !c.value.trim()));
        if (child.tagName === 'p' && kids.length
            && kids.every((c) => c.tagName === 'a' && hasClass(c, 'pagemark'))) continue;
        flush(imgs, hasClass(child, 'caption') ? captionText(child) : '');
        imgs = [];
      }
      flush(imgs, '');
    });
  };
}

const HEADING_RE = /^(\d+(?:\.\d+)*)\s+(.*)$/;

function textOf(node) {
  if (node.type === 'text') return node.value;
  return (node.children ?? []).map(textOf).join('');
}

export async function renderCard(markdown, opts = {}) {
  const toc = [];
  const chips = opts.chips ?? {};
  const heldRefs = new Map();

  const collectToc = () => (tree) => {
    visit(tree, 'element', (node) => {
      const m = /^h([2-6])$/.exec(node.tagName);
      if (!m || !node.properties?.id) return;
      const depth = Number(m[1]);
      const raw = textOf(node).trim();
      const nm = HEADING_RE.exec(raw);
      if (depth <= 4) {
        toc.push({
          depth,
          id: node.properties.id,
          number: nm ? nm[1] : null,
          title: nm ? nm[2] : raw,
        });
      }
      // wrap the leading section number in a styled span
      const first = node.children[0];
      if (nm && first?.type === 'text') {
        const rest = first.value.replace(/^\d+(?:\.\d+)*\s+/, ' ');
        node.children.splice(
          0,
          1,
          {
            type: 'element',
            tagName: 'span',
            properties: { className: ['secnum'] },
            children: [{ type: 'text', value: nm[1] }],
          },
          { type: 'text', value: rest },
        );
      }
      node.children.push({
        type: 'element',
        tagName: 'a',
        properties: {
          href: `#${node.properties.id}`,
          className: ['hanchor'],
          ariaLabel: 'Link to this section',
          dataPagefindIgnore: true,
        },
        // the "#" glyph is rendered via CSS (.hanchor::before), not as DOM text,
        // so it stays out of heading text content — selection, copy, Reader view
        children: [],
      });
    });
  };

  const file = await unified()
    .use(remarkParse)
    .use(remarkGfm)
    .use(remarkDirective)
    .use(remarkChips, chips)
    .use(remarkLetterLists)
    .use(remarkBoxes)
    .use(remarkSourceFigureSkips, {
      allowHiddenAuthoredHtmlForAudit: opts.allowHiddenAuthoredHtmlForAudit === true,
    })
    .use(remarkRehype, { allowDangerousHtml: true, footnoteLabel: 'Footnotes' })
    .use(rehypeRaw)
    .use(rehypeTableChips, chips)
    .use(rehypeHoldHeadingFootnoteRefs, heldRefs)
    .use(rehypeSlug)
    .use(collectToc)
    .use(rehypeRestoreHeadingFootnoteRefs, heldRefs)
    .use(rehypeArticle, opts)
    .use(rehypeFigureAlt)
    // links to documents this archive hosts open the archive's page (D80);
    // off unless the caller supplies the archive index and site base
    .use(rehypeArchiveLinks, opts.archiveLinks)
    .use(rehypeStringify, { allowDangerousHtml: true })
    .process(markdown);

  // the hidden .fnref-shim duplicates the ref anchors of table-only
  // footnotes; strip their ids so the VISIBLE in-table ref (cards.js gives
  // it the id) is the unique backref target — a display:none target makes
  // the ↩ backlink dead
  const html = String(file).replace(
    /<span class="fnref-shim"(?:\s[^>]*)?>[\s\S]*?<\/span>/g,
    (seg) => seg.replace(/\s?id="user-content-fnref[^"]*"/g, ''),
  );
  return { html, toc };
}
