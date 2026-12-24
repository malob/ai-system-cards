"""v1 markdown sections → comparable projection (text stream, links, bold runs,
markers, images, footnotes), with per-page attribution via the `<!-- p.N -->`
markers v1 embeds.

v1-calibration shims (documented, removed for v2's typed model):
- turn-directive labels re-emit as `Label:` text (the PDF renders the colon);
- straight-quote folding happens in norm.py's calibration mode.
"""

import html
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cardcfg  # noqa: E402
import norm

SECTIONS_DIR = f"cards/{cardcfg.CARD_ID}/sections"

RE_HEADER = re.compile(r"<!--\s*source: source\.pdf pages (\d+)-(\d+)\s*-->")
RE_MARKER = re.compile(r"<!--\s*p\.(\d+)\s*-->")
RE_FIGSKIP = re.compile(r"<!--\s*figure (p(\d+)-\d+\.png) skipped: ([^>]*?)\s*-->")
# where a further cell of a row cut by a page break turns the page (the page's
# one marker sits in the row's first cut cell; generate/cellstruct.py)
RE_CELL_MARK = re.compile(r"<!--\s*cell p\.(\d+)\s*-->")
RE_COMMENT = re.compile(r"<!--.*?-->", re.S)
RE_FNDEF = re.compile(
    r"^\[\^(\d+)\]:[ \t]*(.*(?:\n(?:[ ]{4}.*|[ \t]*(?=\n[ ]{4}\S)))*)", re.M
)  # a BLANK line continues the definition only when the next line is a
# 4-space continuation: notes with paragraphs and lists (D79; definitions sit
# at section end, after all body content, so nothing else follows them).
# History: an earlier blank-line tolerance with no such lookahead chained
# across nested 4-space list items and silently swallowed whole regions of
# the projection (vanishing bolds; drop-bold recall collapse).
RE_AUTOLINK = re.compile(r"<(https?://[^>\s]+)>")
RE_FNREF = re.compile(r"\[\^(\d+)\]")
RE_IMAGE = re.compile(r"!\[[^\]]*\]\([^)]+\)")
# a directive may sit inside a blockquote ('> :::caption', a quoted report's
# figure caption, opus-5-6 pp.41–42)
RE_DIRECTIVE = re.compile(r"^(?:>[ \t]?)*:{3,}(\w*)(\{[^}]*\})?\s*$", re.M)
RE_TURN_LABEL = re.compile(r'label="([^"]*)"')
RE_CHIP = re.compile(r":chip\[([^\]]+)\]")
RE_LINK = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
RE_BOLD = re.compile(r"\*\*((?:[^*\n]|\*[^*\n]+\*)+)\*\*"
                     r"|(?<![A-Za-z0-9])__([^_\n]+(?:_[^_\n]+)*?)__(?![A-Za-z0-9])")
RE_ANY_BOLD = re.compile(RE_BOLD.pattern + r"|<b>((?s:.*?))</b>")
# an underscore run INSIDE a word is literal in CommonMark (intraword '_'
# never opens or closes emphasis), and the production renderer keeps it:
# 'mcp__claude_ai_Google_Calendar__*' (fable-5.1 p.95) projected as
# 'mcpclaude…Calendar*' and flagged a false T1 minor.
# never cross lines: [^*]+ once crossed newlines, so one stray '****'
# re-paired every later bold. The inner \*…\* alternative admits nested
# italics ('**is slightly *less aligned* on…**', opus-5 p.79 — the PDF sets
# BoldItalic inside a bold sentence); collectors strip the inner markers.
RE_SUP = re.compile(r"<sup>(.*?)</sup>", re.S)
RE_TABLE = re.compile(r"<table.*?</table>", re.S)
RE_TAG = re.compile(r"</?[a-zA-Z][^>]*>")
# INLINE tags wrap part of a token's run — a link anchor inside parentheses
# ('(<a>Section 7.2.1</a> only)', fable-5.1 appendix 9.1) or before
# punctuation ('<a>Glasswing</a>,', risk-report p.10): they strip to
# NOTHING, exactly as the browser lays them out. Only block/cell tags are a
# whitespace boundary. <sup> keeps its own earlier space rule.
RE_INLINE_TAG = re.compile(r"</?(?:a|b|i|u|em|strong|small|span|sub|code|s)\b[^>]*>", re.I)


@dataclass
class Section:
    name: str
    page_start: int
    page_end: int
    tokens: list = field(default_factory=list)        # [(token, page)]
    links: list = field(default_factory=list)         # [(text, target, page)]
    bolds: list = field(default_factory=list)         # [(text, page)]
    images: dict = field(default_factory=dict)        # page -> count
    markers: list = field(default_factory=list)       # pages in order of appearance
    fn_defs: dict = field(default_factory=dict)       # n -> text
    fn_def_pages: dict = field(default_factory=dict)  # n -> source page
    fn_refs: list = field(default_factory=list)       # [(n, page)]
    table_pages: set = field(default_factory=set)     # pages containing tables
    fig_skips: dict = field(default_factory=dict)     # page -> [(file, reason)]
    chips: list = field(default_factory=list)         # [(label, page)]
    headings: list = field(default_factory=list)      # [(text, page)]
    turn_labels: list = field(default_factory=list)   # [(label, page)]
    items: list = field(default_factory=list)         # [(first-80-chars, page)]
    block_starts: list = field(default_factory=list)  # [(first-80-chars, page)] per md block
    # source page -> header-row text of the table that runs ON to that page
    table_headers: dict = field(default_factory=dict)


def sections_at_ref(repo: Path, ref: str) -> list[tuple[str, str]]:
    """[(filename, content)] for all section files at a git ref, 'WORKTREE',
    or an absolute directory path (used by the mutation tester)."""
    if ref == "WORKTREE":
        return [(p.name, p.read_text()) for p in sorted((repo / SECTIONS_DIR).glob("*.md"))]
    if Path(ref).is_absolute() and Path(ref).is_dir():
        return [(p.name, p.read_text()) for p in sorted(Path(ref).glob("*.md"))]
    names = subprocess.run(
        ["git", "ls-tree", "-r", "--name-only", ref, SECTIONS_DIR],
        cwd=repo, capture_output=True, text=True, check=True,
    ).stdout.split()
    out = []
    for n in sorted(names):
        if not n.endswith(".md"):
            continue
        content = subprocess.run(
            ["git", "show", f"{ref}:{n}"], cwd=repo, capture_output=True, text=True, check=True
        ).stdout
        out.append((Path(n).name, content))
    return out


def _number_cell_lists(t: str) -> str:
    """'<ol><li>a</li><li>b</li></ol>' → '<ol><li>1. a</li><li>2. b</li></ol>'
    (nesting-aware: a <ul> inside an item keeps its own unnumbered items)."""
    out, stack, pos = [], [], 0
    for m in re.finditer(r"<(/?)(ol|ul|li)\b[^>]*>", t, re.I):
        out.append(t[pos:m.end()])
        pos = m.end()
        closing, tag = m.group(1), m.group(2).lower()
        if tag in ("ol", "ul"):
            if closing:
                if stack:
                    stack.pop()
            else:
                stack.append([tag, 0])
        elif not closing and stack and stack[-1][0] == "ol":
            stack[-1][1] += 1
            out.append(f"{stack[-1][1]}. ")
    out.append(t[pos:])
    return "".join(out)


RE_CODE_BOX = re.compile(r"<pre>.*?</pre>|^```.*?^```", re.S | re.M)
RE_TABLE_ROW = re.compile(r"<tr>(?:(?!</tr>).)*<!--\s*cell p\.\d+\s*-->.*?</tr>", re.S)
_ROW_CUT = re.compile(r"XQPAGEQX(\d+)XQX|<!--\s*cell p\.(\d+)\s*-->")


def _row_by_page(m: re.Match) -> str:
    """A table row cut by page breaks, in the order the PDF prints it: every
    cell's text on the first page, then every cell's text on the next. Cut
    marks inside a link, footnote reference or chip leave the row as it is."""
    row, parts, pages = m.group(0), {}, []
    for cell in re.finditer(r"(<t[hd][^>]*>)(.*?)(</t[hd]>)", row, re.S):
        inner, pos, page = cell.group(2), 0, 0
        for cut in list(_ROW_CUT.finditer(inner)) + [None]:
            piece = inner[pos:cut.start() if cut else len(inner)]
            if any(len(re.findall(rf"<{t}\b", piece)) != piece.count(f"</{t}>")
                   for t in ("a", "sup", "span")):
                return RE_CELL_MARK.sub("", row)
            parts.setdefault(page, []).append(cell.group(1) + piece + cell.group(3))
            if cut:
                pos, page = cut.end(), int(cut.group(1) or cut.group(2))
                if page not in pages:
                    pages.append(page)
    if pages != sorted(pages):
        return RE_CELL_MARK.sub("", row)
    return "<tr>" + "".join(parts.get(0, [])) + "".join(
        f"<td> {SENTINEL.format(n=p)} </td>" + "".join(parts.get(p, [])) for p in pages) + "</tr>"


def _record_running_header(t: str, sec: "Section") -> None:
    """The leading all-<th> rows of a table that crosses pages, keyed by each
    page it continues on: Google Docs prints a repeating header row again at
    the top of every such page, the web table has it once
    (invariants.settle_running_headers)."""
    pages = [int(p) for p in RE_SENTINEL.findall(t)]
    if not pages:
        return
    head = []
    for row in re.findall(r"<tr>.*?</tr>", t, re.S):
        if re.search(r"<td[ >]", row) or RE_SENTINEL.search(row):
            break
        head.append(re.sub(r"<[^>]+>", " ", RE_SUP.sub(" ", row)))
    text = " ".join(norm.tokens(html.unescape(" ".join(head)), calibration=False))
    if text:
        for p in pages:
            sec.table_headers.setdefault(p, []).append(text)


def _table_to_text(m: re.Match, sec: "Section", page: int) -> str:
    t = m.group(0)

    # links injected into cells (tables._inject_links) — collect before the
    # tag strip erases them; L1 counts these like body links.  A raw table can
    # span several source pages and carries page sentinels inside its HTML, so
    # attribute each anchor to the most recent sentinel rather than assigning
    # every link to the page on which the table began.
    link_page = page
    table_event = re.compile(
        r"XQPAGEQX(?P<page>\d+)XQX|"
        r'<a href="(?P<href>[^"]+)"[^>]*>(?P<body>.*?)</a>', re.S
    )
    for am in table_event.finditer(t):
        if am.group("page"):
            link_page = int(am.group("page"))
            continue
        atext = re.sub(r"<[^>]+>", " ", am.group("body"))
        sec.links.append((_strip_sentinels(atext), am.group("href"), link_page))

    # Footnote refs need the same running sentinel page as links.  Assigning
    # every ref to the table's first page loses occurrence identity in tables
    # spanning a source-page boundary.
    sup_page = page
    sup_event = re.compile(
        r"XQPAGEQX(?P<page>\d+)XQX|<sup>(?P<body>.*?)</sup>", re.S | re.I
    )
    for sm in sup_event.finditer(t):
        if sm.group("page"):
            sup_page = int(sm.group("page"))
            continue
        # A bracket-less <sup>N</sup> is an ORPHAN source artifact, not a
        # footnote reference; [11](#fn) is the calibration-era form.
        for digit in re.findall(r"\[\^?(\d+)\]", sm.group("body")):
            sec.fn_refs.append((int(digit), sup_page))
    # chips in cells (tables._restyle_cells wraps a chip pill's label in
    # <span class="chip">): S2 counts them per page like prose :chip[…]
    chip_page = page
    chip_event = re.compile(
        r"XQPAGEQX(?P<page>\d+)XQX|<span class=\"chip\">(?P<body>[^<]*)</span>", re.S)
    for cm in chip_event.finditer(t):
        if cm.group("page"):
            chip_page = int(cm.group("page"))
            continue
        sec.chips.append((_strip_sentinels(cm.group("body")), chip_page))
    _record_running_header(t, sec)
    t = RE_SUP.sub(" ", t)
    # an in-cell NUMBERED list (<ol>, tables._cell_lists): the browser draws
    # each item's 'N.' — the PDF's printed marker — so project it as text
    t = _number_cell_lists(t)
    t = t.replace("<br>", " ").replace("<br/>", " ").replace("<br />", " ")
    t = RE_INLINE_TAG.sub("", t)
    t = RE_TAG.sub(" ", t)
    # a table is a raw HTML block: the renderer parses no markdown inside it,
    # so '*' and '`' are literal ('87.4*' | '78.0*' in adjacent cells,
    # opus-5-6 p.218, read as one italic run) — sentinel them past the
    # seg-level emphasis/code strippers, restored with the escaped literals
    return t.replace("*", "\x03").replace("`", "\x04")


def _strip_sentinels(s: str) -> str:
    # also restore escaped-literal sentinels (\x03/\x04/\x05, set in
    # _clean_segment): collectors run BEFORE the seg-level restoration, so a
    # bold like '**\<answer>B\</answer>**' (opus-5 p.85) was recorded with
    # raw \x05 bytes and could never match its oracle run
    s = s.replace("\x03", "*").replace("\x04", "`").replace("\x05", "<").replace("\x0e", "")
    return RE_SENTINEL.sub(" ", s).strip()


def _clean_segment(seg: str, sec: Section, start: int) -> str:
    """Strip markup from the whole section, recording facts (page-attributed
    via the sentinels already embedded in `seg`) as we go."""

    def pg(m):
        return _page_at(m.string, m.start(), start)

    def table(m):
        sec.table_pages.add(pg(m))
        for sm in RE_SENTINEL.finditer(m.group(0)):   # multi-page tables
            sec.table_pages.add(int(sm.group(1)))
        return _table_to_text(m, sec, pg(m))
    seg = RE_TABLE.sub(table, seg)

    # a raw <pre> block is an HTML block: the renderer parses no markdown in
    # it, so its '##', '- ', '1.', '**…**' and backticks are literal text
    # (alignment-risk-update-claude-mythos-preview pp.58-59, an audit prompt
    # written in markdown). Each line start is guarded (\x08, removed at the
    # end) and the emphasis characters ride as the escaped-literal sentinels.
    def pre_literal(m):
        # a list set in monospace keeps its markers there, and is a list still
        # (claude-opus-4-6 p.130)
        for line in RE_TAG.sub("", m.group(0)).split("\n"):
            if norm.LIST_MARKER.match(line):
                sec.items.append((line[:80], pg(m)))
        body = m.group(0).replace("*", "\x03").replace("`", "\x04")
        return re.sub(r"(?m)^", "\x08", body)
    seg = re.sub(r"<pre>.*?</pre>", pre_literal, seg, flags=re.S)
    # nor is a fence's '2 * (recall * precision)' emphasis (claude-opus-4-6 p.33)
    seg = re.sub(r"^```.*?^```", lambda m: m.group(0).replace("*", "\x03"), seg, flags=re.S | re.M)

    def figskip(m):
        # v1's declared-exclusion convention for deliberately omitted figures
        sec.fig_skips.setdefault(int(m.group(2)), []).append((m.group(1), m.group(3)))
        return " "
    seg = RE_FIGSKIP.sub(figskip, seg)
    seg = re.sub(r"</?u>", "", seg)   # prose underline (caption legend words)
    # subscripts strip TAG-ONLY (no space) so 'R<sub>total</sub>' tokenizes
    # 'Rtotal', matching the oracle's glued span join
    seg = re.sub(r"</?sub>", "", seg)
    seg = seg.replace("\\\n", " ")          # hard line breaks (mono example lines)
    # escaped literal markup -> sentinels BEFORE the markup strippers (the
    # italics regex was eating escaped pairs through their backslashes)
    seg = seg.replace("\\*", "\x03").replace("\\`", "\x04").replace("\\<", "\x05")
    seg = RE_COMMENT.sub(" ", seg)

    def piperule(m):
        sec.table_pages.add(pg(m))
        return " "
    seg = re.sub(r"^\|[-| :]+\|$", piperule, seg, flags=re.M)  # pipe-table rules
    # pipe-table cells — only on pipe-table ROWS: a '|' in prose or an HTML
    # cell is literal text ('2>/dev/null || true', gemini-4-argon p.155)
    seg = re.sub(r"(?m)^[ \t]*\|.*$", lambda m: m.group(0).replace("|", " "), seg)

    def fndef(m):
        body = m.group(2)
        for lm in RE_LINK.finditer(body):          # citations live in footnotes
            sec.links.append((_strip_sentinels(lm.group(1)), lm.group(2), pg(m)))
        for lm in RE_AUTOLINK.finditer(body):
            sec.links.append((lm.group(1), lm.group(1), pg(m)))
        body_text = RE_LINK.sub(lambda l: l.group(1), body)
        body_text = re.sub(r"<br\s*/?>", " ", body_text, flags=re.I)  # line breaks in a note
        body_text = RE_AUTOLINK.sub(r"\1", body_text)
        body_text = re.sub(r"</?[bi]>", "", body_text)   # emphasis Markdown cannot set
        body_text = re.sub(r"(?<![\\`])`(?!`)", "", body_text)   # inline code (sonnet-4-6 fn 32)
        body_text = re.sub(r"(?m)^\s*[-*+][ \t]+", " ", body_text)  # list markers in defs
        n = int(m.group(1))
        sec.fn_defs[n] = _strip_sentinels(body_text)
        sec.fn_def_pages[n] = pg(m)
        return " "
    seg = RE_FNDEF.sub(fndef, seg)

    def image(m):
        p = pg(m)
        sec.images[p] = sec.images.get(p, 0) + 1
        return " "
    seg = RE_IMAGE.sub(image, seg)

    def directive(m):
        label = RE_TURN_LABEL.search(m.group(2) or "")
        if label and not label.group(1):
            return " "   # label-less bubble (opus-5 p.80): nothing to re-emit
        if label:
            sec.turn_labels.append((_strip_sentinels(label.group(1)), pg(m)))
            # re-emit BOLD (the PDF sets labels bold): the later bold collector
            # then records the label at its document position, ADJACENT to a
            # bold body lead — S1's substring matcher needs that adjacency for
            # runs that span the label/body boundary ('[Assistant]: Looking…',
            # opus-5 p.85). Tokens are unchanged (RE_BOLD strips the markers).
            return f"**{label.group(1)}:**"
        return " "
    seg = RE_DIRECTIVE.sub(directive, seg)

    def chip(m):
        sec.chips.append((_strip_sentinels(m.group(1)), pg(m)))
        return m.group(1)
    seg = RE_CHIP.sub(chip, seg)
    seg = re.sub(r"</?span[^>]*>", "", seg)   # green placeholder pills (.ph)

    def link(m):
        sec.links.append((_strip_sentinels(m.group(1)), m.group(2), pg(m)))
        # fenced by an invisible separator (removed at the end): emphasis
        # inside the link and emphasis just after it must not fuse into a
        # bold delimiter once the brackets go ('…in* [*Section 4*](#…)*.*'
        # read '*Section 4**.*', sabotage-risk-report-claude-opus-4-6 p.23)
        return "\x0e" + m.group(1) + "\x0e"
    seg = RE_LINK.sub(link, seg)

    def autolink(m):
        sec.links.append((m.group(1), m.group(1), pg(m)))
        return m.group(1)
    seg = RE_AUTOLINK.sub(autolink, seg)

    def fnref(m):
        sec.fn_refs.append((int(m.group(1)), pg(m)))
        return " "
    seg = RE_FNREF.sub(fnref, seg)

    def bold(m):
        text = m.group(1) or m.group(2)
        # strip italic markers BEFORE sentinel restoration: bare '*' here are
        # markdown italics; the document's LITERAL asterisks (Claude's own
        # markdown quoted in a transcript, opus-5 p.86) are \x03 sentinels at
        # this point and survive the strip
        if m.group(3) is not None:   # styled <pre> boxes carry <b> emphasis (p.182)
            text = m.group(3)
            sec.bolds.append((_strip_sentinels(text), pg(m)))
            return text
        sec.bolds.append((_strip_sentinels(text.replace("*", "")), pg(m)))
        return text
    # one pass, so the two spellings stay in reading order: a run set over
    # '**Assistant:**' and '<b>[...]</b>' is one bold run in the PDF
    # (claude-opus-4-7 p.40)
    seg = RE_ANY_BOLD.sub(bold, seg)
    seg = re.sub(r"</?pre>", " ", seg)

    seg = RE_SUP.sub(" ", seg)
    seg = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"\1", seg)   # italics
    # a '<' inside an inline code span is literal text ('`<thought>`',
    # gemini-4-argon pp.99/141/157): sentinel it like an escaped '\<' so the
    # final tag strip cannot read '<thought>' as markup
    # a code span fenced by 2+ backticks — code that CONTAINS backticks
    # ('Bun.$`ln …`.nothrow()', opus-5-6 p.116; the serializer's longer
    # fence): the fence and one padding space each side vanish, inner
    # backticks are content (sentineled like an escaped one)
    def _multi_code(m):
        inner = m.group(2)
        if inner.startswith(" ") and inner.endswith(" ") and inner.strip():
            inner = inner[1:-1]
        return inner.replace("`", "\x04").replace("<", "\x05")
    seg = re.sub(r"(?<!`)(`{2,})(?!`)(.+?)(?<!`)\1(?!`)", _multi_code, seg)
    seg = re.sub(r"(?<!`)`([^`\n]+)`(?!`)",
                 lambda m: "`" + m.group(1).replace("<", "\x05") + "`", seg)
    seg = re.sub(r"(?<!`)`(?!`)", "", seg)   # inline code backticks (mono spans)
    # restore literals — the escaped BACKTICK only after the code-fence pass
    # below strips markup backticks (it was stripping the restored glyph too:
    # a PDF's literal '`gsutil …`' projected without its backticks); the
    # literal '<' only after the tag strip (it read '\<thought>' as a tag)
    seg = seg.replace("\x03", "*")

    def heading(m):
        sec.headings.append((_strip_sentinels(m.group(1)), pg(m)))
        # consumed like an item (ZWNJ prefix, stripped by norm): a numbered
        # heading '## 1. Introduction' (the gemini template) must not read
        # as an ordered list item below — one phantom item per section page
        # masked a dropped one (ST1 mutation recall 2/8 on gemini-4-carbon)
        return "‌" + m.group(1)
    seg = re.sub(r"^#{1,6}\s+(.*)$", heading, seg, flags=re.M)
    seg = re.sub(r"^[ \t]*(?:>[ \t]?)+", "", seg, flags=re.M)   # blockquotes, nested too, in items too
    # unordered bullets: require same-line whitespace so a LONE "-" line (the
    # CA-01 artifact class!) is NOT consumed — it must surface as an extra token.
    # Records list items (ST1) and ordered items by line shape.
    def item_page(m, body):
        # an item that begins with an inline page marker belongs to that page
        sm = RE_SENTINEL.match(body.strip())
        return int(sm.group(1)) if sm else pg(m)

    # consumed item lines get a ZWNJ prefix (stripped by norm) so the
    # block-starts scan below cannot double-count them as paragraph starts
    def bullet(m):
        sec.items.append((m.group(1)[:80], item_page(m, m.group(1))))
        return "‌" + m.group(1)
    seg = re.sub(r"^[ \t]*[-*+][ \t]+(.*)$", bullet, seg, flags=re.M)

    def ordered(m):
        sec.items.append((m.group(0)[:80], item_page(m, m.group(1))))
        return "‌" + m.group(0)
    # \s+ not single space: an inline page marker becomes a PADDED sentinel
    # ('3.  XQPAGEQX149XQX …'), and the item must still count (ST1 p.149)
    seg = re.sub(r"^\d{1,2}\.\s+(\S.*)$", ordered, seg, flags=re.M)

    # block starts (ST2): first chars of every markdown block (blank-line
    # separated), for detecting paragraph-starts that are continuations;
    # ZWNJ-prefixed lines are consumed items, not paragraph starts
    for m in re.finditer(r"(?:^|\n\n)[ \t]*([^\s#:>|!\[<\x05\x08‌-][^\n]{0,79})", seg):
        sec.block_starts.append((m.group(1)[:80], pg(m)))
    # code fences: the delimiter vanishes, but an INFO STRING is projected —
    # it carries the PDF's code-box language chrome ('None', pp.191-193 D42)
    seg = re.sub(r"^```(\w*)[ \t]*$", r" \1", seg, flags=re.M)
    seg = seg.replace("`", "").replace("\x04", "`")
    seg = RE_INLINE_TAG.sub("", seg)
    seg = RE_TAG.sub(" ", seg)
    seg = seg.replace("\x05", "<")
    seg = html.unescape(seg)
    # md escapes — including an escaped BACKSLASH: the serializer doubles a
    # source backslash that precedes ASCII punctuation ('\\"' -> '\\\\"'),
    # and the projection must read it back as the one source character
    seg = re.sub(r"\\([\\*_\[\]()#`~.!|+-])", r"\1", seg)
    return seg.replace("\x08", "").replace("\x0e", "")


SENTINEL = "XQPAGEQX{n}XQX"
RE_SENTINEL = re.compile(r"XQPAGEQX(\d+)XQX")


def _page_at(seg: str, pos: int, start: int) -> int:
    """Page of a char position = last sentinel before it (else section start)."""
    last = None
    for m in RE_SENTINEL.finditer(seg, 0, pos):
        last = m
    return int(last.group(1)) if last else start


def project(name: str, text: str) -> Section:
    """Clean the WHOLE section in one pass (inline page markers must not split
    emphasis/captions); page attribution via sentinel tokens."""
    h = RE_HEADER.search(text)
    start, end = (int(h.group(1)), int(h.group(2))) if h else (0, 0)
    sec = Section(name=name, page_start=start, page_end=end)

    def marker(m):
        sec.markers.append(int(m.group(1)))
        return f" {SENTINEL.format(n=m.group(1))} "
    text = RE_MARKER.sub(marker, text)
    text = RE_TABLE_ROW.sub(_row_by_page, text)

    # a list inside a code box keeps its printed glyphs, line by line: those
    # lines are the source's list items too (ST1; claude-opus-4-8 p.129's
    # thinking box)
    for box in RE_CODE_BOX.finditer(text):
        for ln in re.finditer(r"^(?:<[^>]+>)*\s*([●•○◦■▪□].*)$", box.group(0), re.M):
            sec.items.append((_strip_sentinels(ln.group(1)),
                              _page_at(text, box.start() + ln.start(), start)))

    cleaned = _clean_segment(text, sec, start)

    page = start
    # Current canonical Markdown is checked under the production allowlist.
    # Calibration-only folds are reserved for explicit historical studies.
    for tok in norm.tokens(cleaned, calibration=False):
        sm = RE_SENTINEL.fullmatch(tok)
        if sm:
            page = int(sm.group(1))
            continue
        sec.tokens.append((tok, page))
    return sec
