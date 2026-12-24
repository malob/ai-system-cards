"""Table cells take their inner structure from the PDF's tags.

The geometric passes in tables.py get nearly every cell right and a few wrong
in the same handful of ways: two paragraphs run together, a wrap read as a
line break, a blank line lost or invented, bullets left as glyphs or flattened,
italics dropped, the page label of a cut row set beside the next row. The tag
tree records all of it. This pass runs once per COMPLETE logical table (after
the cross-page stitch), finds each cell by its exact visible text, and compares
structure; a cell that already agrees is left byte-for-byte alone, and one the
tags do not spell exactly is never touched.

A line that merely WRAPS in the PDF's narrow column is not a break, and neither
is a return typed only to make text fit one ('Claude' / 'Mythos 5'; owner,
2026-12-21): a line boundary without a blank line is structure when it stands
between separate statements (`_separate`). Where it does not, the cell keeps
whatever the earlier passes chose.
"""

import html as _h
import re

import cardcfg
import tagtree

# per-card knob: a row cut by a page break is cut in EVERY column, but the one
# page label can sit in only one cell. With this on, each other cut cell
# carries an invisible '<!-- cell p.N -->' where its own text turns the page,
# so T1 can compare both pages' halves with the PDF exactly (mdproj) instead
# of leaving a reading-order residual for a person to accept (D89). A wrong
# mark is a T1 finding: the gate checks the text against the page it names.
CELL_PAGE_MARKS = bool(re.search(
    r"^\s*cell_page_marks:\s*true", (cardcfg.CARD / "style-manifest.yaml").read_text(), re.M))

_FOLD = str.maketrans({c: '"' for c in "'\"“”‘’"}) | {ord("‚"): ","}
_TOKEN = re.compile(r"<!--.*?-->|<[^>]+>|&[a-zA-Z0-9#]{1,8};|\[\^\d+\]|.", re.S)
_BLOCK = re.compile(r"</?(?:p|ul|ol|li)\b[^>]*>|<br\s*/?>")
_MARKER = re.compile(r"<!--\s*p\.(\d+)\s*-->")
_ORDINAL = re.compile(r"\d{1,2}\.")
GAP = 0.45   # of a line height: a drawn paragraph gap
_SCORED = re.compile(r"(?:^|[^\W\d]\s*)[+\-−]\d+\.\d+$")   # 'resigned −0.49', '−0.49'
_LABELLED = re.compile(r"[A-Z][\w .&-]{0,28}: \S")   # 'Carbon: 0.0%, 2.1%.'


def _vis(ch: str) -> bool:
    return not (ch.isspace() or tagtree.INVISIBLE.fullmatch(ch) or ch in tagtree.BULLETS)


def _name(tag: str) -> str:
    return re.match(r"<(\w+)", tag).group(1)


def _fold(chars) -> str:
    return "".join(c.translate(_FOLD) for c in chars)


def _separate(before: str, after: str, fits: bool) -> bool:
    """Two lines the author split are separate statements, not one phrase
    broken to fit its column: 'Lower CI' / '(global)', '94.4%' / '±1.3%',
    'Inserts:' / '“As part of this…', 'Score: 0.603' / 'Significantly above…',
    or a short label line whose next word would have fitted ('Security team
    subgoal' / 'We will improve…')."""
    if after[:1] in "(±“\"":
        return True
    if _SCORED.search(before):
        return True      # an entry and its score: 'docile −0.52' / 'skeptical −0.37'
    if after[:1].islower():
        return False
    return bool(re.search(r"[.:;!?)”%\d]$", before)) or fits


class Cell:
    """A printed cell as tokens, with its visible characters numbered and each
    boundary's rendered kind: 'B' a new line, 'BB' a blank line, 'BBB' more
    than one, ('li', level, ordered, gap) a list item. 'L…' is the same break
    inside a list item."""

    def __init__(self, inner: str):
        self.toks = _TOKEN.findall(inner)
        self.chars, self.flags, self.breaks = [], [], {}
        bold = ital = sup = 0
        level, ordered, brs, para, after, item, first = -1, [], 0, False, False, False, False
        for t in self.toks:
            if t.startswith("<!--") or t.startswith("[^"):
                continue
            if t.startswith("<"):
                name = re.match(r"</?\w+", t).group(0)
                if name in ("<b", "</b"):
                    bold += 1 if name == "<b" else -1
                elif name in ("<i", "</i"):
                    ital += 1 if name == "<i" else -1
                elif name in ("<sup", "</sup"):
                    sup += 1 if name == "<sup" else -1
                elif name == "<br":
                    brs += 1
                elif name in ("<p", "</p"):
                    para = para or name == "</p"
                elif name in ("<ul", "<ol"):
                    level += 1
                    ordered.append(name == "<ol")
                    first = level == 0
                elif name in ("</ul", "</ol"):
                    level -= 1
                    ordered.pop()
                    after, brs, para = True, 0, False
                elif name == "<li":
                    item = True
                continue
            ch = _h.unescape(t)
            if not all(_vis(c) for c in ch) or (sup and ch.isdigit()):
                continue
            k = len(self.chars)
            if item:
                self.breaks[k] = ("li", level, ordered[-1], first and (brs > 1 or para))
                first = False
            elif k and after:
                self.breaks[k] = "BB" if brs else "B"
            elif k and (brs or para):
                # a paragraph's own margin AND typed breaks: a double gap
                self.breaks[k] = ("L" if level >= 0 else "") + (
                    "BBB" if brs and para else "BB" if brs > 1 or para else "B")
            brs, para, after, item = 0, False, False, False
            self.chars.append(ch)
            self.flags.append((bold > 0, ital > 0))


def _tag_views(cell: dict) -> list:
    """The tag cell as [(chars, flags, breaks, seams, markers)]: once with
    numbered-list markers as text, once without. `seams` = {page: ordinal of
    its first character}, for every page after the cell's first."""
    out = []
    right = max((l["bbox"][2] for b in cell["blocks"] if b["k"] != "blank"
                 for l in b["lines"]), default=0)

    def parted(a, b):
        # a line all in italics under a name that is not: its qualifier
        # (claude-mythos-preview Table 8.3.1.3.A 'Claude Opus 4.6' /
        # 'helpful-only'), as the smaller type of its neighbour's already says
        if {it for c, _, it in a["chars"] if _vis(c)} == {False} and \
                {it for c, _, it in b["chars"] if _vis(c)} == {True}:
            return True
        text = tagtree._visible(b)
        word = text.split(" ")[0]
        width = (b["bbox"][2] - b["bbox"][0]) * (len(word) + 1) / max(1, len(text))
        return _separate(tagtree._visible(a), text, a["bbox"][2] + width <= right)

    # a cell that LISTS labelled results, the author typing a return between
    # some of them: one that happens to wrap where the return would go is still
    # its own entry (gemini-4-neon Table 3.2 p.22 'Hydrogen: … / Carbon: … /
    # Argon: …', a return typed only before the last)
    typed = [l for b in cell["blocks"] if b["k"] == "p" for i, l in enumerate(b["lines"])
             if (i == 0 or b["lines"][i - 1]["soft"]) and _LABELLED.match(tagtree._visible(l))]

    def listed(a, b):
        return (len(typed) >= 2 and bool(_LABELLED.match(tagtree._visible(b)))
                and tagtree._visible(a)[-1:] in ".;")

    for drop in (False, True):
        chars, flags, breaks, seams, unsure = [], [], {}, {}, []
        prev, blank, prev_li, dropped = None, False, False, False
        for b in cell["blocks"]:
            if b["k"] == "blank":
                blank = True
                continue
            for li, line in enumerate(b["lines"]):
                cs = [(c, bo, it) for c, bo, it in line["chars"] if _vis(c)]
                if li == 0 and b["k"] == "li" and drop and _ORDINAL.fullmatch(b["marker"]):
                    cs = cs[len(b["marker"]):]
                    dropped = True
                k = len(chars)
                if prev and line["page"] != prev["page"]:
                    seams[line["page"]] = k
                if li == 0 and (k or b["k"] == "li"):
                    gap = blank
                    if prev and prev["page"] == line["page"]:
                        height = prev["bbox"][3] - prev["bbox"][1]
                        gap = gap or line["bbox"][1] - prev["bbox"][3] > GAP * height
                    elif prev and not gap:
                        unsure.append(k)   # a page cut hides the gap
                    if b["k"] == "li":
                        breaks[k] = ("li", b["lv"], bool(_ORDINAL.fullmatch(b["marker"])),
                                     gap and not prev_li)
                    else:
                        breaks[k] = ("BB" if gap else
                                     "B" if prev_li or parted(prev, line) else "either")
                elif li and b["k"] == "li" and prev["page"] == line["page"] and (
                        line["bbox"][1] - prev["bbox"][3]
                        > GAP * (prev["bbox"][3] - prev["bbox"][1])):
                    # the tags file an item's own paragraphs under one LI: the
                    # drawn gap parts them (risk-report-2026-08 Table 3.10.A)
                    breaks[k] = "LBB"
                elif (li and b["lines"][li - 1]["soft"] and b["k"] == "p"
                        and prev["page"] == line["page"]
                        and line["bbox"][1] - prev["bbox"][3]
                        > GAP * (prev["bbox"][3] - prev["bbox"][1])):
                    # two soft returns: a blank line typed inside one paragraph
                    # (opus-4-8 Table 7.4.3.A, '§ Being helpful' above its quote)
                    breaks[k] = "BB"
                elif li and b["lines"][li - 1]["soft"]:
                    breaks[k] = (("LB" if b["k"] == "li" else "B")
                                 if parted(prev, line) else "either")
                elif li and b["k"] == "p" and listed(prev, line):
                    breaks[k] = "B"
                elif li and tagtree._visible(line)[:1] == "(":
                    # a wrap: a value above its bracketed note may keep the
                    # break its siblings have ('88.0' / '(single-agent)')
                    breaks[k] = "either"
                chars += [c for c, _, _ in cs]
                flags += [(bo, it) for _, bo, it in cs]
                prev = line
            blank, prev_li = False, b["k"] == "li"
        first = next((l["page"] for b in cell["blocks"] if b["k"] != "blank"
                      for l in b["lines"]), None)
        out.append((chars, flags, breaks, seams, unsure, first))
        if not dropped:
            break
    return out


def _settle_unsure(views: list) -> None:
    """A paragraph boundary at a page cut takes the gap its cell's other
    boundaries have, else the table's."""
    def share(vs):
        kinds = [k for _, _, br, _, un, _ in vs for at, k in br.items()
                 if at not in un and k in ("B", "BB")]
        return (kinds.count("BB") > len(kinds) / 2) if kinds else None
    table = share(views)
    for v in views:
        own = share([v])
        gap = own if own is not None else table
        for at in v[4]:
            if v[2].get(at) == "B" and gap:
                v[2][at] = "BB"


def _same(cur: dict, tag: dict) -> bool:
    for k in set(cur) | set(tag):
        a, b = cur.get(k), tag.get(k)
        if b == "either" and a in (None, "B", "LB"):
            continue
        if a != b and not (isinstance(a, tuple) and isinstance(b, tuple) and a[:3] == b[:3]
                           and k == 0):
            return False
    return True


def _style_runs(toks: list, want: list, tag: str, ix: int) -> list:
    """Re-emit one inline style (<b> or <i>) from per-character flags, never
    straddling another tag."""
    out, k, on, space = [], 0, False, ""
    for t in toks:
        if re.fullmatch(rf"</?{tag}>", t):
            continue
        ch = "" if t.startswith("<") or t.startswith("[^") else _h.unescape(t)
        if ch and not all(_vis(c) for c in ch):
            space += t
            continue
        flag = bool(ch) and k < len(want) and want[k][ix]
        if on and not flag:
            out.append(f"</{tag}>")
            on = False
        out.append(space)
        space = ""
        if flag and not on:
            out.append(f"<{tag}>")
            on = True
        out.append(t)
        k += bool(ch)
    if on:
        out.append(f"</{tag}>")
    out.append(space)
    return [t for t in out if t]


def _rebuild(cell: Cell, breaks: dict) -> str:
    """The cell's inline content (text, styles, links, refs, page markers)
    laid out on the tag structure. Flat form, as most cells already are:
    '<br>' a new line, '<br><br>' a blank one, real lists."""
    breaks = {k: v for k, v in breaks.items()
              if v != "either"} | {k: v for k, v in cell.breaks.items()
                                   if breaks.get(k) == "either" and v in ("B", "LB")}
    out, k, held, stack, lists, space = [], 0, [], [], [], ""

    def boundary(kind):
        nonlocal space
        space = ""
        if not isinstance(kind, tuple) and (kind.startswith("L") or not lists):
            out.append("<br><br>" if kind.endswith("BB") else "<br>")
            return
        # a block boundary: no inline tag may straddle it
        for t in reversed(stack):
            out.append(f"</{_name(t)}>")
        if isinstance(kind, tuple):
            _, level, ordered, gap = kind
            tag = "ol" if ordered else "ul"
            while len(lists) > level + 1:
                out.append(f"</li></{lists.pop()}>")
            if len(lists) == level + 1:
                out.append("</li>")
                if lists[-1] != tag:
                    out.append(f"</{lists.pop()}>")
                    lists.append(tag)
                    out.append(f"<{tag}>")
            else:
                if gap and not lists and out:
                    out.append("<br><br>")
                while len(lists) < level + 1:
                    lists.append(tag)
                    out.append(f"<{tag}>")
            out.append("<li>")
        else:
            while lists:
                out.append(f"</li></{lists.pop()}>")
            if kind == "BB":
                out.append("<br>")
        out.extend(stack)

    for t in cell.toks:
        if _BLOCK.fullmatch(t):
            space = space or (" " if out else "")
            continue
        if t.startswith("<!--"):
            out.append(t)
            continue
        if t.startswith("[^"):
            out.append("".join(held) + t)
            stack += held
            held = []
            continue
        if t.startswith("</"):
            if held:          # an element with nothing visible in it
                out.append("".join(held))
                stack += held
                held = []
            out.append(t)
            if stack:
                stack.pop()
            continue
        if t.startswith("<"):
            held.append(t)
            continue
        ch = _h.unescape(t)
        if not all(_vis(c) for c in ch):
            if ch in tagtree.BULLETS and isinstance(breaks.get(k), tuple):
                continue      # the glyph becomes the list's own marker
            if ch.isspace() or tagtree.INVISIBLE.fullmatch(ch):
                space = space or (t if ch.isspace() else "")
            else:
                out.append(space + "".join(held) + t)
                stack += held
                held, space = [], ""
            continue
        in_sup = any(x.startswith("<sup") for x in stack + held)
        if not (in_sup and ch.isdigit()):
            if k in breaks:
                boundary(breaks[k])
            k += 1
        out.append(space + "".join(held) + t)
        stack += held
        held, space = [], ""
    out.append("".join(held))
    while lists:
        for t in reversed(stack):
            out.append(f"</{_name(t)}>")
        stack = []
        out.append(f"</li></{lists.pop()}>")
    return re.sub(r"<(\w+)(?: [^>]*)?></\1>", "", "".join(out)).strip()


def _place_marker(inner: str, page: int, ordinal: int, kind: str = "") -> str:
    """Put the page marker at the cell's `ordinal`-th visible character: right
    after the word it follows, or after the break that ends the previous
    page's text."""
    cell, out, k, done, sup = Cell(inner), [], 0, False, 0
    for t in cell.toks:
        if t.startswith("<"):
            sup += t.startswith("<sup") - t.startswith("</sup")
        elif not t.startswith("[^") and all(_vis(c) for c in _h.unescape(t)) \
                and not (sup and t.isdigit()):
            if k == ordinal and not done:
                at = len(out)
                # before the inline tags that open on this very character
                while at and re.match(r"<(?!/|!--|p\b|br|ul|ol|li)", out[at - 1]):
                    at -= 1
                while at and out[at - 1].isspace():
                    at -= 1
                out.insert(at, f"<!-- {kind}p.{page} -->")
                done = True
            k += 1
        out.append(t)
    return "".join(out)


def apply(html: str, parts: list, oracle_pages: list) -> str:
    """`parts` = [(table bbox, page number)] of the logical table."""
    pages = []
    for bbox, pno in parts:
        if pages and pages[-1][0] == pno:
            continue
        spans = oracle_pages[pno - 1]["spans"]
        notes = min((s["bbox"][1] for s in spans if s.get("zone") == "fnbody"), default=None)
        pages.append((pno, notes - 1 if notes is not None else 792 - 64, bbox))
    views, by_text = [], {}
    for c in tagtree.joined_cells(pages):
        for v in _tag_views(c):
            views.append(v)
            by_text.setdefault(_fold(v[0]), []).append(v)
    if not views:
        return html
    _settle_unsure(views)

    seam_at = {}      # page -> (cell match index, ordinal): its first cut cell
    cuts = {}         # cell match index -> {page: ordinal}, every cut cell
    starts = {}       # cell match index -> the page its text begins on
    cells = list(re.finditer(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", html, re.S))
    new = [m.group(3) for m in cells]
    for i, m in enumerate(cells):
        cell = Cell(m.group(3))
        hits = by_text.get(_fold(cell.chars), []) if cell.chars else []
        if not hits:
            continue
        if not any(_same(cell.breaks, v[2]) for v in hits):
            if any(v[2] != hits[0][2] for v in hits):
                continue      # two cells with this text, laid out differently
            new[i] = _rebuild(cell, hits[0][2])
        for ix, tag in ((0, "b"), (1, "i")):
            if tag == "b" and m.group(1) == "th":
                continue      # the header row's weight is the site's
            now = Cell(new[i])
            if all(any(a[ix] != b[ix] for a, b in zip(now.flags, v[1])) for v in hits):
                new[i] = "".join(_style_runs(now.toks, hits[0][1], tag, ix))
        if len({tuple(sorted(v[3].items())) for v in hits}) == 1:
            cuts[i] = hits[0][3]
            if len({v[5] for v in hits}) == 1:
                starts[i] = hits[0][5]
            for page, at in hits[0][3].items():
                seam_at.setdefault(page, (i, at))

    # a row cut by a page break carries the label at the cut
    row_of = [html.count("<tr", 0, m.start()) for m in cells]
    out, pos = [], 0
    markers = {int(p) for p in _MARKER.findall(html)}
    move = {p: w for p, w in seam_at.items() if p in markers}
    strip = re.compile("|".join(rf"<!--\s*p\.{p}\s*-->" for p in move) or r"(?!)")
    # between rows the marker has its own line: no blank line may be left
    # inside the table, it would end the HTML block
    between = re.compile(rf"(?:{strip.pattern})\n?")
    for i, m in enumerate(cells):
        out.append(between.sub("", html[pos:m.start()]))
        inner = strip.sub("", new[i])
        for p, (ci, at) in move.items():
            if ci == i:
                inner = _place_marker(inner, p, at)
        if CELL_PAGE_MARKS:
            row = [j for j in range(len(cells)) if j in starts and row_of[j] == row_of[i]]
            for p, at in cuts.get(i, {}).items():
                if p in move and move[p][0] != i:
                    inner = _place_marker(inner, p, at, "cell ")
            # a cell the cut left empty on the row's first page
            if i in starts and starts[i] > min(starts[j] for j in row) and starts[i] in move:
                inner = f"<!-- cell p.{starts[i]} -->" + inner
        out.append(f"<{m.group(1)}{m.group(2)}>{inner}</{m.group(1)}>")
        pos = m.end()
    out.append(between.sub("", html[pos:]))
    return "".join(out)
