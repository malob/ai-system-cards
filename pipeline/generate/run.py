"""v2 conversion driver: pages → sections/*.md → verifier gates.

    uv run --with pymupdf python pipeline/generate/run.py --pages 3 26
    uv run --with pymupdf python pipeline/generate/run.py --seed
    uv run --with pymupdf python pipeline/generate/run.py --all

Section file boundaries mirror v1's (same names + page ranges), so the
verifier and site consume the output unchanged.
"""

import argparse
import hashlib
import json
import re
import shlex
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[0] / "verifier"))
sys.path.insert(0, str(HERE.parents[0]))
sys.path.insert(0, str(HERE))

import assemble  # noqa: E402
import cardcfg  # noqa: E402
import cellstruct  # noqa: E402
import columns  # noqa: E402
import tagtree  # noqa: E402
import norm  # noqa: E402
import oracle  # noqa: E402
import serialize  # noqa: E402
import tables  # noqa: E402

REPO = cardcfg.REPO
CARD = cardcfg.CARD
OUT = CARD / "sections"
# first card's calibration seed pages (only meaningful with --seed there)
SEED = [3, 19, 20, 26, 39, 40, 41, 42, 43, 44, 74, 95, 100, 107, 118, 139,
        235, 236, 252, 253, 309, 310, 311, 318, 319]
TOC = cardcfg.TOC_PAGES

DEST_MARKDOWN_RE = re.compile(r"\[([^\]]*)\]\(DEST:(\d+):(-?\d+)\)")
DEST_HTML_RE = re.compile(
    r'<a href="DEST:(\d+):(-?\d+)">(.*?)</a>', re.S)


class DestinationResolutionError(ValueError):
    """A PDF destination could not be represented by a truthful web link."""


def _without_refs(line) -> str:
    """The line's text less its footnote refs."""
    out, at = "", 0
    for a, b, sp in sorted(line.get("segs") or [], key=lambda seg: seg[0]):
        if sp.get("zone") == "fnref":
            out += line["text"][at:a]
            at = b
    return out + line["text"][at:]


def resolve_destination_placeholders(
        md: str, *, anchor_for, text_resolution, pooled: dict) -> str:
    """Resolve internal PDF destinations without manufacturing ``href="#"``.

    Page zero is the sentinel for a broken named destination. Its visible text
    is retained as prose unless that text independently identifies one unique
    heading (R2; `text_resolution` is told so by ``broken=True``, because on a
    `link_text_resolution: geometry` card text never overrides a WORKING
    destination: gemini-helium p.72 'Section 6.1.2'). For real page destinations, absence of any heading is an
    invariant failure: writing an empty fragment would create a misleading
    jump to the top of the document. Any placeholder missed by the deliberately
    narrow Markdown/HTML parsers also fails closed before the section is
    written.
    """
    def resolve_link(match):
        text, pg_text, y_text = match.group(1), match.group(2), match.group(3)
        pg, y = int(pg_text), int(y_text)
        # The pool only serves SHORT fragments of a wrapped link; a full
        # anchor phrase keeps its own geometry (p.121).
        pooled_hit = (pooled.get((pg_text, y_text))
                      if len(text.split()) <= 2 else None)
        explicit = text_resolution(text, broken=pg == 0) or pooled_hit
        if pg == 0 and not explicit:
            return text
        slug = explicit or anchor_for(pg, y)
        if not slug:
            raise DestinationResolutionError(
                f"destination page {pg} has no heading anchor for {text!r}")
        return f"[{text}](#{slug})"

    def resolve_html(match):
        # Goto links injected into table HTML carry the same placeholder as
        # body links, so they follow exactly the same resolution policy.
        pg_text, y_text, text = match.group(1), match.group(2), match.group(3)
        pg, y = int(pg_text), int(y_text)
        plain = re.sub(r"<[^>]+>", "", text)
        pooled_hit = (pooled.get((pg_text, y_text))
                      if len(plain.split()) <= 2 else None)
        explicit = text_resolution(plain, broken=pg == 0) or pooled_hit
        if pg == 0 and not explicit:
            return text
        slug = explicit or anchor_for(pg, y)
        if not slug:
            raise DestinationResolutionError(
                f"destination page {pg} has no heading anchor for {plain!r}")
        return f'<a href="#{slug}">{text}</a>'

    resolved = DEST_MARKDOWN_RE.sub(resolve_link, md)
    resolved = DEST_HTML_RE.sub(resolve_html, resolved)
    if "DEST:" in resolved:
        at = resolved.index("DEST:")
        context = resolved[max(0, at - 40):at + 80].replace("\n", "\\n")
        raise DestinationResolutionError(
            f"unresolved destination placeholder remains near {context!r}")
    # A link the PDF wraps across a line arrives as two annotations sharing
    # one destination ('Section' + '7.2.1'); each resolves to the same
    # heading and rendered as two adjacent anchors with an unlinked space
    # between (fable-5.1 Table 9.1.A p.207; the risk report's split-link
    # halves). Two internal anchors separated only by whitespace and
    # pointing at ONE target are one link. L2 already groups adjacent
    # same-target occurrences into one logical link, so the pairing is
    # unchanged; the reader just gets one underline.
    join_md = re.compile(r"\[([^\]]+)\]\((#[^)]+)\)(\s+)\[([^\]]+)\]\(\2\)")
    join_html = re.compile(r'<a href="(#[^"]+)">([^<]*)</a>(\s+)<a href="\1">([^<]*)</a>')
    while True:
        joined = join_md.sub(r"[\1\3\4](\2)", resolved)
        joined = join_html.sub(r'<a href="\1">\2\3\4</a>', joined)
        if joined == resolved:
            return joined
        resolved = joined


def verifier_command(*, full: bool, section_prefixes: list[str]) -> str:
    """Shell-safe verifier handoff for this process's generated scope.

    A full generation must run the complete release graph, including every
    card's source artifacts and the final rendered-DOM/asset audit. Partial
    generation is diagnostic and keeps the selected-card absolute-directory +
    prefix form, which intentionally disables document-wide release checks.
    """
    if full:
        command = [
            "uv", "run", "--python", "3.12", "--with", "pymupdf==1.28.2",
            "python", "pipeline/verify_release.py",
        ]
        return shlex.join(command)

    command = [
        "env", f"CARD={cardcfg.CARD_ID}", "uv", "run", "--python", "3.12",
        "--with", "pymupdf==1.28.2", "python",
        "pipeline/verifier/calibrate.py", str(OUT), "--sections",
        *section_prefixes,
    ]
    return shlex.join(command)


def section_ranges() -> list[tuple[str, int, int]]:
    out = []
    for p in sorted((CARD / "sections").glob("*.md")):
        m = re.search(r"pages (\d+)-(\d+)", p.read_text()[:200])
        if m:
            out.append((p.name, int(m.group(1)), int(m.group(2))))
    return out


def first_headings() -> dict:
    """section name -> squashed first-heading text from v1's files. Used to
    split SHARED boundary pages (v1 ranges overlap: 02a ends and 02b begins on
    p.36): content before the incoming section's heading belongs to the
    previous section."""
    import norm
    out = {}
    for p in sorted((CARD / "sections").glob("*.md")):
        for line in p.read_text().splitlines():
            if line.startswith("#"):
                out[p.name] = norm.squash(
                    line.lstrip("# "), calibration=True)[:40]
                break
    return out


def _fn_refs(blocks: list) -> set:
    """Footnote numbers referenced by the spans of these blocks."""
    out = set()
    for bl in blocks:
        for ln in bl.get("lines", []) or []:
            for seg in ln.get("segs", []) if isinstance(ln, dict) else []:
                sp = seg[2]
                if sp.get("zone") == "fnref" and sp["text"].strip().isdigit():
                    out.add(int(sp["text"].strip()))
    return out


def heading_index(blocks: list, head_key: str):
    import norm
    for i, blk in enumerate(blocks):
        if blk["type"] == "heading":
            t = norm.squash(
                " ".join(l["text"] for l in blk["lines"]), calibration=True)
            if t.startswith(head_key[:24]) or head_key.startswith(t[:24]):
                return i
    return None


def manifest_chips() -> dict:
    mtext = (CARD / "style-manifest.yaml").read_text()
    block = re.search(r"^chips:\n((?:  .+\n)+)", mtext, re.M)
    if not block:   # a card with no smart-chip vocabulary (e.g. claude-opus-5)
        return {}
    # a label holding ': ' must be a quoted YAML key ('"Confidence: High"',
    # alignment-risk-update-2026-12): the quotes are not part of the label
    return {m.group(2): m.group(1).strip().strip('"')
            for m in re.finditer(r"^  (.+?):\s+\"(#[0-9a-f]{6})\"", block.group(1), re.M)}


UNTERMINATED = tuple(".!?:”\"’")


def _quoted_word(tail: str, head: str) -> bool:
    """`tail` ends in a quoted word, not a quoted sentence, and `head` runs on
    in lower case ('… “anxious” and “alarmed”' | 'rose rapidly', claude-opus-
    4-7 pp.177-178)."""
    return bool(re.search(r"\w[”\"’]$", tail)) and head[:1].islower()


# per-card grammar knob (D16): merge a bubble that continues across a page
# cut into ONE bubble. Both conventions exist in this family and both draw
# box borders at the cut, so geometry can't discriminate: the risk report
# sets one box around many paragraphs (§2.24 spans pp.84-86 — owner-flagged
# when split), while fable's pilot quotes are box-PER-PARAGRAPH (its p.102
# continuation paragraph sits in its own closed box mid-page) and must stay
# separate bubbles.
BUBBLE_CONT = bool(re.search(
    r"^\s*bubble_page_continuation:\s*true",
    (cardcfg.CARD / "style-manifest.yaml").read_text(), re.M))
TR = re.compile(r"<tr>.*?</tr>", re.S)


def _tbl_rows(html):
    return TR.findall(html)


def _row_squash(row):
    return re.sub(r"\s+", "", re.sub(r"<[^>]+>", "|", row))


def _sparse_continuation(prev_html: str, next_html: str) -> bool:
    """The next fragment's first row has text ONLY under columns the host's
    last row fills, and leaves empty at least one interior column the host
    fills (a cut row's tail, not a label group's new member)."""
    r1, r2 = _tbl_rows(prev_html), _tbl_rows(next_html)
    if not r1 or not r2:
        return False
    cells = lambda r: [tables._visible(c) for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, re.S)]
    prev, cur = cells(r1[-1]), cells(r2[0])
    if len(prev) != len(cur) or len(cur) < 3 or not any(cur):
        return False
    if any(c and not p for p, c in zip(prev, cur)):
        return False
    return any(p and not c for p, c in zip(prev[1:-1], cur[1:-1])) and not cur[0]


def _merge_tables(prev_html: str, next_html: str, next_page: int = 0,
                  cut_first: bool = False) -> str | None:
    """Merge two adjacent-page docling fragments of one logical table: same
    column count, repeated header rows dropped (p.20-21, p.252-253, the
    nine-page appendix table)."""
    r1, r2 = _tbl_rows(prev_html), _tbl_rows(next_html)
    if not r1 or not r2:
        return None
    ncols = lambda r: len(re.findall(r"<t[hd]", r))
    # a grouped header's cells and a label spanning rows make the counts differ
    # where the widths agree (claude-opus-4-6 Table 2.18.A pp.30-31); both rows
    # open their fragment, so no earlier rowspan covers part of either
    width = lambda r: sum(int((re.search(r'colspan="(\d+)"', t) or [0, 1])[1])
                          for t in re.findall(r"<t[hd][^>]*>", r))
    if (ncols(r2[0]) != ncols(r1[0]) and ncols(r2[0]) != ncols(r1[-1])
            and not (width(r2[0]) == width(r1[0]) > 2 and ncols(r1[0]) < width(r1[0]))):
        return None
    # drop fragment-2 header rows that repeat fragment-1's
    i = 0
    while i < len(r2) and i < len(r1) and _row_squash(r2[i]) == _row_squash(r1[i]):
        i += 1
    # normalize fragment rows to the host's dominant shape: docling gives
    # the continuation fragment PLAIN first cells where the host's body rows
    # carry a label colspan ('8.1.A ARC-AGI-2/3', p.149 — every data cell
    # shifted one column left in the render)
    def _eff_w(row):
        return sum(int(m.group(1)) if m else 1
                   for m in (re.search(r'colspan="(\d+)"', tag)
                             for tag in re.findall(r"<t[hd][^>]*>", row)))
    from collections import Counter as _Counter
    host_shapes = _Counter()
    for hr in r1[1:]:
        mfc = re.search(r"<t[hd][^>]*?colspan=\"(\d+)\"", hr.split("</t", 1)[0])
        host_shapes[(_eff_w(hr), int(mfc.group(1)) if mfc else 1)] += 1
    if host_shapes:
        (host_w, host_c), _n = host_shapes.most_common(1)[0]
        if host_c > 1:
            fixed = []
            pending_rowspan = 0   # rows still covered by an earlier rowspan
            for r in r2[i:]:
                if (pending_rowspan == 0 and _eff_w(r) == host_w - (host_c - 1)
                        and "colspan" not in r and "rowspan" not in r):
                    r = re.sub(r"(<t[hd])(?=[ >])", rf'\1 colspan="{host_c}"', r, count=1)
                elif pending_rowspan:
                    # a rowspan-continuation row is SUPPOSED to be one cell
                    # short (fable 'Harvey's Held-Out Set') — leave it alone
                    pending_rowspan -= 1
                mrs = re.search(r'rowspan="(\d+)"', r)
                if mrs:
                    pending_rowspan = max(pending_rowspan, int(mrs.group(1)) - 1)
                fixed.append(r)
            r2[i:] = fixed
    # continuation rows whose FIRST cell is empty belong to the host's last
    # label group: Google Docs does not repeat a spanned label after a page
    # break (fable-5.1 Table 9.1.A: 'Autonomy & Anthropic's power' resumes
    # with five unlabeled questions on p.208, 'Creation ethics' with one on
    # p.209 — the latter lost its lead and landed in the Group column).
    # Extend that label's rowspan and drop the empty leads. Only plain
    # attribute-free rows qualify; sub-header rows (colspan) and docling's
    # own rowspan rows are structure and stay.
    lead_empty = re.compile(r"<tr><t[hd]>\s*</t[hd]>(?=<t[hd])")

    def _new_member(prev_row, row, page_top=True):
        # a NEW row of the group, not the previous row's own cells cut by
        # the page break (those flow: lowercase start or an unterminated
        # previous side — fable's welfare table, risk-report p.115→116 —
        # and belong to merge_continuation_rows). Only a fragment's FIRST
        # row can be a cut row: a later row sits below a drawn rule on its
        # own page, so only a lowercase start keeps it a continuation
        # (gemini-4-argon p.93 'Honeypots' after a cut-row tail ending
        # 'where considered', no period)
        prev_cells = [tables._visible(c)
                      for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", prev_row, re.S)]
        cur_cells = [tables._visible(c)
                     for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row, re.S)]
        prev_last = next((c for c in reversed(prev_cells) if c), "")
        cur_first = next((c for c in cur_cells if c), "")
        # a VALUE ('0.931') needs no full stop to be complete: the next row
        # is the group's next member (opus-4-8 Table 2.2.3.B p.18→19)
        flows = bool(re.match(r"[a-z(\u2018\u2019]", cur_first)
                     or (page_top and re.search(r"[^\W\d_]", prev_last) and not re.search(
                         r"[.!?:;\u2026\"\u201d')\]]$", prev_last)))
        return bool(cur_first) and not flows

    def _plain_lead_empty(row):
        return (lead_empty.match(row) and "colspan" not in row
                and "rowspan" not in row)

    # a first row that FLOWS is the host's last row cut mid-cell (opus-5.5
    # Table 9.1.A p.225→226); merge_continuation_rows joins it right after
    # this merge, and the new members that follow it still join the group
    first = i
    if cut_first and first < len(r2):
        # the tags say this row is the host's last row cut by the page
        # break: never a new member of a label group (Table 5.2 p.183→184);
        # merge_continuation_rows joins it
        first += 1
    elif (r1 and first < len(r2) and _plain_lead_empty(r2[first])
            and not _new_member(r1[-1], r2[first])
            and first + 1 < len(r2) and _plain_lead_empty(r2[first + 1])
            and _new_member(r2[first], r2[first + 1], page_top=False)):
        first += 1
    n_cont = 0
    while (first + n_cont < len(r2) and _plain_lead_empty(r2[first + n_cont])
           and r1 and _new_member(r1[-1] if first + n_cont == i
                                  else r2[first + n_cont - 1],
                                  r2[first + n_cont],
                                  page_top=first + n_cont == i)):
        n_cont += 1
    if n_cont:
        # the host's last GROUP START: a row whose first cell is not covered
        # by an earlier rowspan (a covered member row also begins with a
        # non-empty cell — its question — and must never be the target)
        label, covered = None, 0
        for k, hr in enumerate(r1):
            if covered > 0:
                covered -= 1
                continue
            lm = re.match(r"<tr><(t[hd])([^>]*)>(.*?)</t[hd]>", hr, re.S)
            if not lm:
                continue
            mrs = re.search(r'rowspan="(\d+)"', lm.group(2))
            covered = (int(mrs.group(1)) if mrs else 1) - 1
            label = (k, lm) if re.sub(r"<[^>]+>", "", lm.group(3)).strip() else None
        if label is not None:
            k, lm = label
            mrs = re.search(r'rowspan="(\d+)"', lm.group(2))
            span = int(mrs.group(1)) if mrs else 1
            # the label's group must run exactly to the end of the host
            if span - 1 == len(r1) - 1 - k:
                attrs = re.sub(r'\s*rowspan="\d+"', "", lm.group(2)) + f' rowspan="{span + n_cont}"'
                new_row = (f"<tr><{lm.group(1)}{attrs}>{lm.group(3)}</{lm.group(1)}>"
                           + r1[k][len(lm.group(0)):])
                prev_html = prev_html.replace(r1[k], new_row, 1)
                r1[k] = new_row
                for q in range(first, first + n_cont):
                    r2[q] = lead_empty.sub("<tr>", r2[q], count=1)
    body = "".join(r2[i:])
    if body and next_page:
        # the page marker rides INSIDE the merged table between fragments
        # (v1's convention; renderer turns it into an anchor)
        body = f"<!-- p.{next_page} -->" + body
    if not body:
        return prev_html
    if "</tbody>" in prev_html:
        return prev_html.replace("</tbody>", body + "</tbody>", 1)
    return prev_html.replace("</table>", body + "</table>", 1)


def join_quote_blocks(md: str) -> str:
    """Adjacent quote blocks separated by a blank line render as SEPARATE
    blockquotes in markdown (owner-flagged on the METR quote, §2.3.8); a bare
    '>' on the separator keeps them one quote. A standalone page marker
    between quote blocks (quote spans a page break, §2.3.8/§3.3.1) moves
    INSIDE the quote as '> <!-- p.N -->'."""
    lines = md.split("\n")
    # pass 1: markers sandwiched between quote lines become quoted markers
    def neighbor(idx, step):
        j = idx + step
        while 0 <= j < len(lines) and lines[j] == "":
            j += step
        return lines[j] if 0 <= j < len(lines) else ""
    for i, l in enumerate(lines):
        if (re.fullmatch(r"<!-- p\.\d+ -->", l.strip())
                and neighbor(i, -1).startswith(">") and neighbor(i, 1).startswith(">")):
            lines[i] = "> " + l.strip()
    # pass 2: blank separators between quote lines become '>'
    out = []
    for i, l in enumerate(lines):
        if (l == "" and out and out[-1].startswith(">")
                and i + 1 < len(lines) and lines[i + 1].startswith(">")):
            out.append(">")
        else:
            out.append(l)
    return "\n".join(out)


def _dedupe_figures(page: dict, figs: list[str]) -> tuple[dict, list[str]]:
    """The PDF sometimes draws ONE image twice into overlapping space (p.139
    xref 828): the reader sees one figure, extraction yields two identical
    files + two overlapping rects. Drop a figure whose rect overlaps an
    earlier one (>0.8 of the smaller area) AND whose file bytes match."""
    rects = page.get("image_rects", [])
    if len(figs) < 2 or len(rects) < 2:
        return page, figs
    def md5(f):
        p = CARD / "assets/figures" / f
        return hashlib.md5(p.read_bytes()).hexdigest() if p.exists() else f
    keep_r, keep_f = [], []
    for r, f in zip(rects, figs):
        dup = False
        for r2, f2 in zip(keep_r, keep_f):
            ix = max(0, min(r[2], r2[2]) - max(r[0], r2[0])) * \
                 max(0, min(r[3], r2[3]) - max(r[1], r2[1]))
            amin = min((r[2] - r[0]) * (r[3] - r[1]),
                       (r2[2] - r2[0]) * (r2[3] - r2[1]))
            if amin > 0 and ix / amin > 0.8 and md5(f) == md5(f2):
                dup = True
                break
        if not dup:
            keep_r.append(r)
            keep_f.append(f)
    keep_r += rects[len(figs):]   # index-aligned prefixes; keep any tail
    keep_f += figs[len(rects):]
    if len(keep_f) == len(figs):
        return page, figs
    return {**page, "image_rects": keep_r}, keep_f


def _wrap_fit(prev: dict, nxt_text: str, right: float = 0.0) -> bool:
    """Ragged-right wrap test: the continuation's first word would NOT have
    fit in the outgoing line's right slack, so that line break is a wrap,
    not a paragraph end (slack varies with word length — a fixed threshold
    misses long-word wraps). Char width comes from the outgoing line itself.
    Multi-line blocks only: a lone short line (a bold lead label) never
    qualifies. `right`: the text edge, where known better than from the
    lines (a turn's bubble: 'User:' and '[…]' are both short, opus-4-8
    p.129)."""
    ls = prev["lines"]
    if len(ls) < 2 or not ls[-1]["text"].strip():
        return False
    last = ls[-1]
    cw = (last["bbox"][2] - last["bbox"][0]) / max(len(last["text"]), 1)
    slack = max([right] + [l["bbox"][2] for l in ls]) - last["bbox"][2]
    word = (nxt_text.split() or [""])[0]
    return slack < (len(word) + 1) * cw


def _printed_wrap(prev: dict, blk: dict) -> bool:
    """_wrap_fit with the PDF's own word boxes, for a browser's print, which has
    no tags to say whether a page cut a paragraph. An average character is
    narrower than 'Claude' (claude-sonnet-4-6 p.104→105). And the page must be
    full: a paragraph that goes on leaves no line empty above the footer or the
    notes, or, mid-sentence, one where only two lines are left, which a browser
    keeps together (claude-opus-4-6 pp.19→20, 66→67, 82→83 leave two: new paragraphs, as the
    earlier edition's tags say). A blank line opening the next page is a
    paragraph break too (claude-opus-4-6 pp.29→30)."""
    import pymupdf as fitz
    lead = blk["lines"][0]["segs"]
    if len(prev["lines"]) < 2 or not lead or lead[0][2]["bold"]:   # '**Results**'
        return False
    if blk["lines"][0]["bbox"][1] > 74:
        return False
    with fitz.open(CARD / "source.pdf") as doc:
        def words(page, line):
            y = (line["bbox"][1] + line["bbox"][3]) / 2
            return sorted((w[0], w[2]) for w in doc[page - 1].get_text("words")
                          if w[1] < y < w[3] and norm.INVISIBLES.sub("", w[4]).strip()
                          and line["bbox"][0] - 2 <= w[0] <= line["bbox"][2])
        last, head = words(prev["page"], prev["lines"][-1]), words(blk["page"], blk["lines"][0])
        above, end = (l["bbox"] for l in prev["lines"][-2:])
        pitch, below = end[1] - above[1], doc[prev["page"] - 1].rect.height - 72
        notes = [w[1] for w in doc[prev["page"] - 1].get_text("words")
                 if end[3] - 2 < w[1] < below and norm.INVISIBLES.sub("", w[4]).strip()]
        rows = int((min([below] + [y - 12 for y in notes]) - end[3]) // pitch) if pitch > 0 else 9
    if len(last) < 2 or not head:
        return False
    cut = norm.INVISIBLES.sub("", prev["lines"][-1]["text"]).rstrip()[-1:] not in UNTERMINATED
    if rows > (cut and len(blk["lines"]) == 2):
        return False
    space = min(b[0] - a[1] for a, b in zip(last, last[1:]))
    right = max(l["bbox"][2] for l in prev["lines"])
    return last[-1][1] + max(space, 0) + head[0][1] - head[0][0] > right


_TAG_LINES: dict[int, list] = {}
_TAG_BLANKS: dict[int, list] = {}   # tops of the lines holding only a soft return
_TAG_SEQ: dict[int, list] = {}   # paragraph-level tag paths in structure order, empty ones too


def _tag_lines(pno: int) -> list:
    """[(bbox, owner)] for every text line on the source page: owner is the
    structure path of the line's nearest paragraph-level tag (P, H1–H6,
    LBody, Caption…), or 'UNTAGGED' for text the export left outside the
    structure tree. Google Docs PDFs are tagged; untagged ones yield []."""
    if pno in _TAG_LINES:
        return _TAG_LINES[pno]
    import pymupdf as fitz
    global _TAG_DOC
    try:
        _TAG_DOC
    except NameError:
        _TAG_DOC = fitz.open(CARD / "source.pdf")
    out: list = []
    try:
        raw = _TAG_DOC[pno - 1].get_text(
            "rawdict", flags=fitz.TEXTFLAGS_RAWDICT | fitz.TEXT_COLLECT_STRUCTURE)
    except Exception:
        _TAG_LINES[pno], _TAG_SEQ[pno] = out, []
        return out
    blanks = _TAG_BLANKS.setdefault(pno, [])
    para_roles = {"P", "LBody", "Lbl", "Caption", "H1", "H2", "H3", "H4", "H5", "H6"}
    seq: list = []

    def walk(b, path, owner):
        if b.get("type") == 0:
            for ln in b.get("lines", []):
                text = "".join(ch["c"] for sp in ln["spans"] for ch in sp["chars"]).strip()
                if text:
                    out.append((ln["bbox"], owner))
                    if text == "\u200b":
                        blanks.append(ln["bbox"][1])
            return
        if b.get("type") != 2:
            return
        role = b.get("std") or b.get("raw") or ""
        here = path + ((role, b.get("index")),)
        if role in para_roles and owner == "UNTAGGED":
            seq.append(here)
        for c in b.get("blocks", []) or []:
            walk(c, here, here if role in para_roles else owner)
    for b in raw.get("blocks", []):
        walk(b, (), "UNTAGGED")
    if not any(o != "UNTAGGED" for _, o in out):
        out, seq = [], []          # an untagged PDF: no structure facts
    _TAG_LINES[pno], _TAG_SEQ[pno] = out, seq
    return out


def _line_owner(pno: int, bbox) -> object:
    best, best_a = None, 0.0
    for lb, owner in _tag_lines(pno):
        ix = max(0.0, min(lb[2], bbox[2]) - max(lb[0], bbox[0]))
        iy = max(0.0, min(lb[3], bbox[3]) - max(lb[1], bbox[1]))
        if ix * iy > best_a:
            best, best_a = owner, ix * iy
    return best


def split_tagged_paragraphs(blocks: list[dict]) -> list[dict]:
    """Two paragraphs the author set with no space between them come out of
    the gap test as one block. The PDF's tags name them: consecutive lines in
    different, adjacent P tags. A tag change alone is not enough (Google Docs
    also starts a new P at a soft return or an export split), so the outgoing
    line must also END a sentence and stop short, with room for the next
    word (claude-haiku-5-5 p.93, P 766→767; p.134, P 1004→1005)."""
    out: list[dict] = []
    for blk in blocks:
        lines = blk.get("lines", [])
        if blk["type"] != "paragraph" or len(lines) < 2 or blk.get("breaks"):
            out.append(blk)
            continue
        right = max(ln["bbox"][2] for ln in lines)
        cuts = []
        for i in range(1, len(lines)):
            prev, line = lines[i - 1], lines[i]
            tail = norm.INVISIBLES.sub("", prev["text"]).rstrip()
            if not tail or tail[-1] not in UNTERMINATED or not line["text"].strip():
                continue
            a, b = (_line_owner(blk["page"], ln["bbox"]) for ln in (prev, line))
            if not (isinstance(a, tuple) and isinstance(b, tuple)
                    and a[:-1] == b[:-1] and a[-1][0] == b[-1][0] == "P"
                    and b[-1][1] == a[-1][1] + 1):
                continue
            cw = (prev["bbox"][2] - prev["bbox"][0]) / max(len(prev["text"]), 1)
            word = line["text"].split()[0]
            if prev["bbox"][2] + (len(word) + 1) * cw < right:
                cuts.append(i)
        for s, e in zip([0] + cuts, cuts + [len(lines)]):
            out.append({**blk, "lines": lines[s:e]} if cuts else blk)
    return out


def _other_box(prev: dict, blk: dict) -> bool:
    """Two boxes, one ending a page and one opening the next: the PDF's tags
    file the outgoing line as the last of one table and the incoming line as
    the FIRST of another (claude-mythos-preview p.211→212). First, because a
    box's continuation is sometimes misfiled under the table after it
    (p.39→40)."""
    def edge(page, line, last):
        for c in tagtree.cells(page, line["bbox"][3] + 1 if last else 792):
            lines = [ln for b in c["blocks"] for ln in b["lines"] if tagtree._visible(ln)]
            if lines and abs(lines[-1 if last else 0]["bbox"][1] - line["bbox"][1]) < 3:
                return c["key"][0]
        return None
    a = edge(prev.get("last_page", prev["page"]), prev["lines"][-1], True)
    b = edge(blk["page"], blk["lines"][0], False)
    return a is not None and b is not None and a != b


def _tag_continues(prev: dict, blk: dict) -> bool:
    """The PDF's tags say the page-top block continues the previous page's
    last paragraph: both lines belong to the SAME paragraph tag (opus-5-6
    p.100→101, P 925 on both pages), or that paragraph is the first tag of the
    next page while its first lines there are untagged or misfiled (alignment-
    risk-update-2026-12 p.11→12, P 111; alignment-risk-update-claude-mythos-
    preview p.32→33, filed under the next heading), or the page-top text is left untagged and the next page's first paragraph-level tag — an empty spacing
    paragraph counts — is the very next index, so nothing tagged was skipped
    (p.102→103: P 949 | untagged | P 950; p.176→177: P 1486 | untagged |
    empty P 1487). The sentence-end test cannot see these: the outgoing line
    ends a sentence."""
    a = _line_owner(prev["page"], prev["lines"][-1]["bbox"])
    b = _line_owner(blk["page"], blk["lines"][0]["bbox"])
    if not isinstance(a, tuple) or b is None:
        return False
    nxt = (_TAG_SEQ.get(blk["page"]) or [None])[0]
    # a soft return ending the page and a blank line opening the next: two
    # returns typed inside one tag, a paragraph break to the reader ('…trends
    # worth watching.' | '**Model welfare.**', opus-4-8 pp.3→4)
    top = blk["lines"][0]["bbox"][1]
    if (prev["lines"][-1].get("text", "").endswith("\u200b")
            and any(y < top - 4 for y in _TAG_BLANKS.get(blk["page"], []))):
        return False
    if b == a:
        return True
    if (blk.get("type") == "paragraph" and len(a) == 2 and len(b) > 2 and b[1][0] == "Table"
            and nxt is not None and nxt[:2] == b[:2]
            and b[1][1] == a[1][1] + 1 and a[1][0] == "P"):
        # text outside every box, filed under the table that follows it: the
        # paragraph before that table is `a` (opus-4-8 pp.39→40)
        return True
    if nxt == a:
        # above the lines the page does tag with it, not below them
        own = [lb[1] for lb, o in _tag_lines(blk["page"]) if o == a]
        return bool(own) and blk["lines"][0]["bbox"][1] < min(own)
    if b != "UNTAGGED":
        return False
    return (nxt is not None and len(nxt) == len(a) and nxt[:-1] == a[:-1]
            and nxt[-1][0] == a[-1][0] and isinstance(a[-1][1], int)
            and nxt[-1][1] == a[-1][1] + 1)


def _join_highlight_lines(md: str) -> str:
    """'<span class="hl-x">a</span> <span class="hl-x">b</span>' -> one span."""
    pair = re.compile(r'(<span class="(hl[\w-]*)">(?:(?!</?span)[^\n])*)</span> <span class="\2">')
    while (joined := pair.sub(r"\1 ", md)) != md:
        md = joined
    return md


def stitch(blocks: list[dict], printed: bool = False) -> list[dict]:
    """Merge blocks split across a page break (v1's PM-02/03 lessons):
    - paragraph + paragraph: previous unterminated, next starts lowercase —
      or, when the outgoing line is a full-width wrap (or ends ','/';'), ANY
      continuation: proper nouns, acronyms, digits and open quotes defeated
      the lowercase test on nine real seams (round G);
    - item + paragraph: next page's first block is the hanging-indent
      continuation of a wrapped list item.
    Records page_break = (page, line_index) so the serializer can splice the
    page marker inline at the exact break point."""
    out = []
    for blk in blocks:
        # the narrator's line at the end of a transcript the page break cut:
        # its speech bubbles all stand on the page before, so the container
        # alone looked like a turn of its own (claude-opus-4-7 p.42)
        if (out and blk["type"] == "turn" and blk["page"] == out[-1]["page"] + 1
                and out[-1]["type"] in ("turn", "commentary")
                and blk.get("fill") in assemble.TRANSCRIPT_BOXES
                and (blk.get("container") or (0, 999))[1] <= 120
                and (out[-1].get("container") or (0, 0, 0, 0))[3] >= 670
                and (out[-1]["type"] == "commentary" or out[-1].get("fill") in assemble.TURN_FILLS)
                and not blk.get("code_lines") and not assemble._label_lead(blk["lines"][0])):
            blk["type"] = "commentary"
        # adjacent-page table fragments merge into one logical table
        if (out and blk["type"] == "table_html" and out[-1]["type"] == "table_html"
                and blk["page"] == out[-1].get("last_page", out[-1]["page"]) + 1):
            # tagged PDFs name a row cut by the page break: the next
            # fragment's first TR is the host's last TR (tables.TAGGED_TABLES)
            forced = None
            prev_ends, next_ends = out[-1].get("tag_rows"), blk.get("tag_rows")
            if (prev_ends and next_ends and prev_ends["table"] == next_ends["table"]
                    and prev_ends["last"][0] == next_ends["first"][0]):
                p_ix, n_ix = prev_ends["last"][1], next_ends["first"][1]
                k = min(len(p_ix), len(n_ix))
                # None = the tags cannot say (untagged continuation text):
                # that cell keeps the legacy seam test
                flows = [None if a is None or b is None else a == b
                         for a, b in zip(p_ix[-k:], n_ix[-k:])]
                forced = (len(tables.re.findall(r"<tr>", out[-1]["html"])), flows)
            elif (tables.TAGGED_TABLES and prev_ends and next_ends
                    and prev_ends["table"] == next_ends["table"]
                    and _sparse_continuation(out[-1]["html"], blk["html"])):
                # the tags cannot name an UNTAGGED continuation (its first
                # tagged row is the next one), but its shape can: text only
                # under columns the host's last row fills, with an interior
                # column empty — a new group member fills those (gemini-4-
                # carbon Table 3.2 p.32→33, the 'Specification gaming /
                # eval' finding continued as '6/10 safety-evaluation…')
                n_cells = len(tables.re.findall(r"<t[hd][ >]", _tbl_rows(blk["html"])[0]))
                forced = (len(tables.re.findall(r"<tr>", out[-1]["html"])), [None] * n_cells)
            elif (blk.get("browser_print")
                    and _sparse_continuation(out[-1]["html"], blk["html"])):
                # no tags at all: the shape is the only record of a cut row
                # (gemini-helium Table 3.1 pp.13→14)
                n_cells = len(tables.re.findall(r"<t[hd][ >]", _tbl_rows(blk["html"])[0]))
                forced = (len(tables.re.findall(r"<tr>", out[-1]["html"])), [None] * n_cells)
            if forced is not None and not (tables.TAGGED_TABLES or blk.get("browser_print")):
                # outside the tagged-table template the seam heuristics stay
                # authoritative; the tags only rescue a cut row they leave
                # unmerged (aird-risk-update-2026-12 pp.43→44, whose
                # continuation opens a new paragraph — fable-5's welfare
                # table joins differently under the tags' P flows)
                legacy = _merge_tables(out[-1]["html"], blk["html"], blk["page"])
                if legacy is not None:
                    joined = tables.merge_continuation_rows(legacy, None)
                    if joined.count("<tr>") < legacy.count("<tr>"):
                        forced = None
            merged = _merge_tables(out[-1]["html"], blk["html"], blk["page"],
                                   cut_first=forced is not None)
            if merged is not None:
                # bullet breaks re-run AFTER the seam join: a cross-page
                # bullet arrives with the continuation chunk and the merged
                # cell's third '●' had no <br> (p.113→114)
                out[-1]["html"] = tables._bullet_breaks(
                    tables.merge_continuation_rows(merged, forced))
                if next_ends:
                    out[-1]["tag_rows"] = {**next_ends, "first": (prev_ends or next_ends)["first"]}
                out[-1]["last_page"] = blk["page"]  # chain across many pages
                out[-1].setdefault("parts", []).extend(blk.get("parts", []))
                continue
        # a code box split by a page break is NOT merged here: a page marker
        # cannot live inside a fence (a comment there renders literally), so
        # the canon keeps one fence per PDF page with the marker between them,
        # and the renderer joins adjacent fences separated only by page
        # markers into one box with each label at the true page turn (the §9.2
        # blocklists). An earlier merge re-emitted the markers AFTER the fence,
        # stacking their gutter labels on one line (owner-flagged, D65).
        if (out and blk["page"] == out[-1]["page"] + 1
                and blk["type"] in ("example", "code")
                and out[-1]["type"] == "turn" and out[-1].get("code_lines")
                and not out[-1].get("code_cont")
                and (out[-1]["code_lines"][-1]["bbox"][3] >= 680
                     # the code box's lower edge lies inside its turn's
                     # (claude-opus-4-6 pp.128→129)
                     or (blk["type"] == "code"
                         and (out[-1].get("container") or (0, 0, 0, 0))[3] >= 670))
                and blk["lines"][0]["bbox"][1] <= 120):
            # a labeled turn's code box continues on the next page as a bare
            # box (no label -> classified example/code): the p.107 puzzle box
            # ran to the page bottom and resumed at the next page's top
            out[-1]["code_cont"] = {"page": blk["page"], "lines": blk["lines"]}
            continue
        if (out and blk["page"] == out[-1]["page"] + 1 and blk["type"] == "turn"
                and "page_break" not in out[-1]
                and out[-1]["type"] == "turn"
                and out[-1].get("role") == blk.get("role")
                and not blk.get("code_lines") and not out[-1].get("code_lines")):
            prev = out[-1]
            # a trailing zero-width mark is not a terminator (fable-5-2 p.165)
            prev_text = norm.INVISIBLES.sub("", prev["lines"][-1]["text"]).rstrip()
            nxt = blk["lines"][0]["text"].lstrip()
            # a bubble's text edge: its right side less a double inset
            box, right = prev.get("box"), 0.0
            if box:
                right = box[2] - 2 * max(0.0, min(l["bbox"][0] for l in prev["lines"]) - box[0])
            if prev_text and prev_text[-1] not in UNTERMINATED and (
                    nxt[:1].islower() or prev_text[-1] in ",;"
                    or _wrap_fit(prev, nxt, right)):
                off = len(prev["lines"])
                if BUBBLE_CONT and blk.get("container"):
                    # as a flowing seam, so a third page can still join
                    # (claude-mythos-preview pp.215→216→217)
                    prev.setdefault("page_breaks_multi", []).append((blk["page"], off))
                    prev.setdefault("flow_seams", []).append(off)
                    prev.setdefault("breaks", []).append(off)
                    prev["last_page"] = blk["page"]
                    prev["last_container"] = blk["container"]
                else:
                    prev["page_break"] = (blk["page"], off)
                prev["lines"].extend(blk["lines"])
                if blk.get("breaks"):
                    prev.setdefault("breaks", []).extend(i + off for i in blk["breaks"])
                continue
        if (BUBBLE_CONT and out and blk["type"] == "turn" and out[-1]["type"] == "turn"
                and blk["page"] == out[-1].get("last_page", out[-1]["page"]) + 1
                and out[-1].get("role") == blk.get("role")
                and out[-1].get("fill") and out[-1].get("fill") == blk.get("fill")
                and not blk.get("code_lines") and not out[-1].get("code_lines")
                and out[-1].get("last_container", out[-1].get("container"))
                and blk.get("container")
                and out[-1].get("last_container", out[-1]["container"])[3] >= 670
                and blk["container"][1] <= 120
                and blk.get("lines") and not assemble._label_lead(blk["lines"][0])
                and not _other_box(out[-1], blk)):
            # the SAME physical box continuing across the page break — the
            # §2.24 prompt box spans pp.84-86, one bubble in the PDF but
            # split into per-page bubbles here (the p.86 fragment even got
            # its bold lead promoted to a label). The text tests above
            # rightly refuse a SENTENCE splice; the geometry (same fill, box
            # to the bottom margin, resuming at the top) proves the bubble.
            # Merge with a paragraph break at the seam; the serializer
            # emits the page marker inline and uses each segment's own
            # page facts (the p.86 placeholder pill).
            prev = out[-1]
            off = len(prev["lines"])
            prev.setdefault("page_breaks_multi", []).append((blk["page"], off))
            # ...unless the seam cuts a SENTENCE: the prose seam tests (an
            # unterminated line flowing into a lowercase start, or the PDF's
            # tags) keep it one paragraph (opus-5-6 p.106→107, '…include
            # one measure' | 'on which [Opus 5.6] did worse…')
            tail = norm.INVISIBLES.sub("", prev["lines"][-1]["text"]).rstrip()
            head = blk["lines"][0]["text"].lstrip()
            flows = bool(tail) and tail[-1] not in UNTERMINATED and (
                head[:1].islower() or tail[-1] in ",;")
            if not flows:
                flows = _tag_continues({"page": prev.get("last_page", prev["page"]),
                                        "lines": prev["lines"]}, blk)
            prev.setdefault("breaks", []).append(off)   # segment = page facts
            if flows:
                prev.setdefault("flow_seams", []).append(off)
            prev["lines"].extend(blk["lines"])
            if blk.get("breaks"):
                prev["breaks"] = sorted(set(prev["breaks"])
                                        | {i + off for i in blk["breaks"]})
            prev["last_page"] = blk["page"]          # chain 3+-page bubbles
            prev["last_container"] = blk["container"]
            continue
        if (out and blk["page"] == out[-1]["page"] + 1 and blk["type"] == "paragraph"
                and "page_break" not in out[-1]
                and out[-1]["type"] == "caption"
                and (blk["lines"][0].get("size", 11) <= 9.5
                     # a BODY-size caption continues at its own size
                     # (gemini-4-argon Figures 3.20/3.22, pp.107→108, 114→115)
                     # — never into a paragraph opening on a BOLD lead (the
                     # p.129 '**Analysis**:' after Figure 3.30's period-less
                     # caption)
                     or (abs(assemble._dominant_size(blk["lines"][0])
                             - assemble._dominant_size(out[-1]["lines"][0])) < 0.6
                         and not (blk["lines"][0]["segs"]
                                  and blk["lines"][0]["segs"][0][2]["bold"])))):
            # caption wrapped across the page break: the continuation has no
            # bracket lead and no figure region, so it classified as a body
            # paragraph — but caption-size lines betray it (6.5.2.B class)
            prev = out[-1]
            # a trailing zero-width mark is not a terminator (fable-5-2 p.165)
            prev_text = norm.INVISIBLES.sub("", prev["lines"][-1]["text"]).rstrip()
            nxt = blk["lines"][0]["text"].lstrip()
            if prev_text and prev_text[-1] not in UNTERMINATED and (
                    nxt[:1].islower() or prev_text[-1] in ",;" or _wrap_fit(prev, nxt)):
                prev["page_break"] = (blk["page"], len(prev["lines"]))
                prev["lines"].extend(blk["lines"])
                continue
        # a block that already absorbed its page-top continuation keeps its
        # FIRST page: without the page_break guard every later block of the
        # next page re-qualified as a continuation (fable-5-2 p.165 'However…'
        # merged into the paragraph that ended 'flagged every one.')
        if (out and blk["page"] == out[-1]["page"] + 1 and blk["type"] == "paragraph"
                and "page_break" not in out[-1]
                and out[-1]["type"] in ("paragraph", "item")):
            prev = out[-1]
            # a trailing zero-width mark is not a terminator (fable-5-2 p.165)
            prev_text = norm.INVISIBLES.sub("", prev["lines"][-1]["text"]).rstrip()
            nxt_line = blk["lines"][0]
            nxt = nxt_line["text"].lstrip()
            joinable = prev_text and (prev_text[-1] not in UNTERMINATED
                                      or _quoted_word(prev_text, nxt))
            if prev["type"] == "paragraph" and ((joinable and (
                    nxt[:1].islower()
                    or (prev.get("quote") == blk.get("quote")
                        and (prev_text[-1] in ",;" or _wrap_fit(prev, nxt)))))
                    or (prev_text and prev.get("quote") == blk.get("quote")
                        and (_tag_continues(prev, blk)
                             or printed and _printed_wrap(prev, blk)))):
                prev["page_break"] = (blk["page"], len(prev["lines"]))
                prev["lines"].extend(blk["lines"])
                continue
            if (prev["type"] == "item"
                    # a browser's print has no tags to say so: the next word
                    # would not have fitted (claude-opus-4-6 p.121→122)
                    and (joinable or (printed and prev_text
                                      and _wrap_fit(prev, nxt)))
                    and nxt_line["bbox"][0] > prev.get("marker_x0", 0) + 6):
                prev["page_break"] = (blk["page"], len(prev["lines"]))
                prev["lines"].extend(blk["lines"])
                continue
        out.append(blk)
    return out


def missing_table_cache(cache: Path, sections: Path) -> bool:
    """The gitignored docling cache is absent though the committed sections
    hold tables — a fresh checkout. Regenerating then would quietly turn every
    table into prose (D87: a cloud container's claude-fable-5)."""
    return not cache.exists() and any("<table" in f.read_text() for f in sections.glob("*.md"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", nargs="*", type=int)
    ap.add_argument("--seed", action="store_true")
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()
    want = set(args.pages or (SEED if args.seed else [])) or (
        set(cardcfg.EXPECTED_PAGES) if args.all else set()
    )
    if not want:
        ap.error("give --pages, --seed, or --all")
    if missing_table_cache(cardcfg.TABLES_CACHE, OUT):
        ap.error(f"{cardcfg.TABLES_CACHE} is missing, and {cardcfg.CARD_ID}'s sections hold "
                 "tables: they would be rewritten without them. Rebuild it with "
                 "pipeline/generate/tables.py (the pages and docling version are in meta.yaml)")

    pages = oracle.extract(CARD / "source.pdf", cache=cardcfg.ORACLE_CACHE)
    figures_map = json.loads((CARD / "extracted/figures-map.json").read_text())
    chips = manifest_chips()
    OUT.mkdir(exist_ok=True)

    columned = columns.column_tables(pages, chips)

    def tables_on(pno):
        return tables.get_tables(pno, pages[pno - 1]) + columned.get(pno, [])

    # exclusive page→section assignment: v1 section ranges overlap by one page
    # at each boundary (…-036 / 036-…), so a page goes to the LAST section whose
    # start ≤ it (that's where its content belongs). Prevents duplicate markers.
    ranges = section_ranges()
    starts = sorted((a, name) for name, a, b in ranges)
    owner = {}
    for name, a, b in ranges:
        for p in range(a, b + 1):
            best = max((s for s, _ in starts if s <= p), default=a)
            owner[p] = next(n for s, n in starts if s == best)

    firsts = first_headings()
    shared = {a for _, a, _ in ranges} & {b for _, _, b in ranges}

    heading_anchors = []  # (page, y, slug) in document order
    heading_bottoms: dict = {}  # (page, y) -> the heading's last-line bottom
    num2slug: dict[str, str] = {}  # '8.17.6' -> its heading slug
    claim2slug: dict[str, str] = {}  # '7' -> slug of the 'Claim 7: …' heading
    title2slug: dict[str, str | None] = {}  # squashed title -> slug (None = collision)

    def slugify(text):
        # github-slugger over the VISIBLE heading (the site's heading ids):
        # whitespace as rendered (one space; wrapped lines join with doubled
        # spaces here), punctuation removed, then EACH remaining space a
        # hyphen — '… Safety & Agentic …' → 'safety--agentic'. Collapsing
        # after the removal gave gemini-4-argon dead '&' targets.
        s = re.sub(r"\s+", " ", text).strip()
        return re.sub(r"[^\w -]", "", s.lower()).replace(" ", "-")

    def _trailing_quoted_list_x0(pblocks, prior):
        """Shallowest marker x0 of the quoted list run that ENDS the page
        (merged with the carried run when the page holds nothing else), or
        None when the page ends outside one."""
        flow = [b for b in pblocks if b["type"] in ("paragraph", "item")]
        if not flow:
            return prior
        run = []
        for b in reversed(flow):
            if b["type"] != "item" or not b.get("quote"):
                break
            run.append(b["marker_x0"])
        if not run:
            return None
        if len(run) == len(flow) and prior is not None:
            run.append(prior)
        return min(run)

    written = []
    for si, (name, a, b) in enumerate(ranges):
        sel = [p for p in range(a, b + 1) if p in want and p not in TOC and owner.get(p) == name]
        if not sel:
            continue
        blocks = []
        qcarry = False
        qlist = None
        ctiers = frozenset()
        start_midpage = False
        for pno in sel:
            pg, figs = _dedupe_figures(pages[pno - 1], figures_map.get(str(pno), []))
            pblocks = assemble.assemble_page(pno, pg, figs,
                                             chips, tables_on(pno),
                                             quote_carry=qcarry, quoted_list_x0=qlist,
                                             carry_tiers=ctiers)
            if pno == a and pno in shared:
                # shared start page: this section's content begins at its heading
                i = heading_index(pblocks, firsts.get(name, ""))
                if i:
                    # ...except the notes the PREVIOUS section's slice cites
                    # (they go with their refs, below)
                    cited = _fn_refs(pblocks[:i])
                    pblocks = [bl for bl in pblocks[i:]
                               if not (bl["type"] == "footnote" and bl["n"] in cited)]
                    start_midpage = True
            pblocks = split_tagged_paragraphs(pblocks)
            blocks += pblocks
            if not pblocks and pno not in columned:
                # a page the publisher left empty but for its number (gemini-4-
                # hydrogen p.47) is still a page: it keeps its marker
                blocks.append({"type": "page", "page": pno, "lines": []})
            qcarry = next((b.get("quote", False) for b in reversed(pblocks)
                           if b["type"] in ("paragraph", "item")), qcarry)
            qlist = _trailing_quoted_list_x0(pblocks, qlist)
            last = next((b for b in reversed(pblocks) if b["type"] in ("paragraph", "item")), None)
            ctiers = (frozenset({round(last["marker_x0"]), round(last["marker_x0"]) + 18})
                      if last is not None and last["type"] == "item" else frozenset())
        # shared END page (owned by the next section): the pre-heading slice
        # belongs HERE, so the boundary paragraph can stitch across pages
        if si + 1 < len(ranges) and ranges[si + 1][1] == b and b in want and b not in TOC \
                and owner.get(b) != name:
            pg, figs = _dedupe_figures(pages[b - 1], figures_map.get(str(b), []))
            pblocks = assemble.assemble_page(b, pg, figs,
                                             chips, tables_on(b),
                                             quote_carry=qcarry)
            pblocks = split_tagged_paragraphs(pblocks)
            i = heading_index(pblocks, firsts.get(ranges[si + 1][0], ""))
            if i:
                # a note cited in this slice belongs HERE with its ref, though
                # the page's notes print after the next section's heading
                # (risk-report-2026-02 p.93 fn 40, cited by §6.3 above §7)
                cited = _fn_refs(pblocks[:i])
                blocks += pblocks[:i] + [bl for bl in pblocks[i:]
                                         if bl["type"] == "footnote" and bl["n"] in cited]
        # footnote blocks live at page ends and would break cross-page
        # stitching adjacency (the p.19-20 split); they serialize at section
        # end regardless, so lift them out before stitching
        for bl in blocks:
            if bl["type"] == "heading":
                # a footnote ref in a heading is not part of its anchor
                # ('4 CB²⁴ weapons…' → '#4-cb-weapons…', risk-report-2026-02
                # p.64; the renderer holds refs out of heading ids)
                # — but a space between two of its runs is ('Unverbalized' |
                # 'grader', claude-mythos-preview p.141)
                htext = " ".join(_without_refs(l) for l in bl["lines"]).strip()
                heading_anchors.append((bl["page"],
                                        bl["lines"][0]["bbox"][1],
                                        slugify(htext)))
                heading_bottoms[(bl["page"], bl["lines"][0]["bbox"][1])] = \
                    bl["lines"][-1]["bbox"][3]
                mnum = re.match(r"(\d+(?:\.\d+)*)[.\s]", htext + " ")
                if mnum:
                    num2slug.setdefault(mnum.group(1), slugify(htext))
                # text-addressable headings: 'Claim N…:' leads (risk-report §2
                # links say '[Claim 7]' with dest coords that land on the
                # neighboring claim) and unique bare titles ('specific
                # pathways' → 2.2.1). Colliding titles poison their key.
                mc = re.search(r"\bClaim\s+(\d+(?:\.\d+)*):", htext)
                if mc:
                    claim2slug.setdefault(mc.group(1), slugify(htext))
                title = htext[min(mnum.end(), len(htext)):] if mnum else htext
                tkey = re.sub(r"[^a-z0-9]", "", title.lower())
                if tkey:
                    title2slug[tkey] = (None if tkey in title2slug
                                        else slugify(htext))
        fn_blocks = [bl for bl in blocks if bl["type"] == "footnote"]
        blocks = stitch([bl for bl in blocks if bl["type"] != "footnote"],
                        printed=any(p.get("browser_print") for p in pages)) + fn_blocks
        # re-tier nested lists over the whole section, AFTER stitching: a page
        # that holds only sub-bullets (a list continued across a page break,
        # UK AISI p.215→216) tiered them to level 0 in isolation; the full
        # block list has the level-0 siblings from the previous page. And a
        # wrapped item's hanging continuation paragraph is a separate block
        # until stitch rejoins it — tiering before the join split the item
        # run there, and the orphan-indent shift flattened the ■ sub-item
        # that followed to level 0 (fable-5.1 p.41→42)
        assemble.assign_list_levels(blocks)
        # in-cell bulleted lists are built on the COMPLETE logical table, so a
        # bullet split by a page break stays one <li> (owner-approved
        # 2026-08-15). Per-fragment construction produced two <ul>s with the
        # seam paragraph stranded between them.
        for bl in blocks:
            if bl["type"] == "table_html" and bl.get("parts"):
                ctx = tables._cell_align_ctx(
                    [(bx, pages[pg - 1]) for bx, pg in bl["parts"]])
                bl["html"] = tables._cell_lists(bl["html"], ctx)
                # ...and the PDF's tags settle what geometry guessed at
                bl["html"] = cellstruct.apply(bl["html"], bl["parts"], pages)
        # a mid-page start suppresses the leading page marker (the previous
        # section already carries it — v1's shared-page convention, P1-checked)
        md, _ = serialize.serialize_blocks(blocks, page_of_prev_block=(a if start_midpage else -1),
                                           oracle_pages=pages, chips=chips)
        md = join_quote_blocks(md)
        # an inline highlight split ONLY by a page marker is one continuous
        # range — the PDF breaks it because the page physically ends, but the
        # web paragraph reflows, so the seam is an artifact (owner-flagged,
        # p.137→138). The marker anchor legally lives inside the span. The
        # nearest opener must itself be an hl span (a bare </span> could
        # close a ph pill — fusing those would restyle the pill's text).
        def _hl_seam(m):
            before = md_cur[: m.start()]
            opener = before.rfind("<span")
            if opener != -1 and before[opener:].startswith('<span class="hl">'):
                return m.group(1)
            return m.group(0)
        md_cur = md
        md = re.sub(r'</span>(\s*<!-- p\.\d+ -->\s*)<span class="hl">',
                    _hl_seam, md)
        # a filled cell is highlighted line by line: one passage, one span
        # (claude-mythos-preview Table 8.4.A)
        md = _join_highlight_lines(md)
        # the inline-hyphen guard is restored by every A1 join; one surviving
        # in a section means an output path skipped that join
        assert norm.INLINE_HYPHEN_GUARD not in md, f"{name}: unrestored hyphen guard"
        (OUT / name).write_text(f"<!-- source: source.pdf pages {a:03d}-{b:03d} -->\n\n{md}")
        written.append((name, sel))
        print(f"{name}: pages {sel[0]}..{sel[-1]} ({len(sel)} pages, {len(blocks)} blocks)")
    # L2: resolve DEST:N placeholders to the first heading anchor on page N,
    # else the nearest heading before it (v1's apply_internal_links logic)
    def anchor_for(n, y=-1):
        on_page = sorted((hy, s) for pg, hy, s in heading_anchors if pg == n)
        if on_page:
            if y >= 0:
                # A PDF destination sits slightly ABOVE the heading it names
                # — measured across all three cards, 0-40pt above, modes at
                # 15/17pt (99% of dests have a heading within 40pt below).
                # So the target is the FIRST heading at-or-below the dest;
                # only a dest past the last heading falls back to it.
                # (The old rule took the last heading ABOVE the dest, which
                # combined with the bottom-up dest_y bug meant multi-heading
                # destination pages resolved to their first heading.)
                # A dest INSIDE a wrapped heading names that heading
                # (gemini-4-argon p.7 'Section 4' lands on the second line of
                # '4. Preventing content safety & agentic / misuse').
                inside = [s for hy, s in on_page
                          if hy < y - 2 and y <= heading_bottoms.get((n, hy), hy)]
                if inside:
                    return inside[-1]
                below = [s for hy, s in on_page if hy >= y - 2]
                if below:
                    return below[0]
                return on_page[-1][1]
            return on_page[0][1]
        before = [s for pg, hy, s in heading_anchors if pg <= n]
        return before[-1] if before else ""
    # EXTENDED text-based link resolution (Appendix/Claim/unique-title/pooled)
    # is a per-card grammar knob in the style manifest (D16: scoped idioms):
    # the certified cards keep the original geometry + Section-number
    # resolution byte-for-byte; the risk report opts in (its Claim 6/7 links
    # land swapped by dest coords, 'Appendix 6.4' resolves to 6.3, and split
    # link halves diverge).
    extended_res = bool(re.search(
        r"^\s*link_text_resolution:\s*extended",
        (cardcfg.CARD / "style-manifest.yaml").read_text(), re.M))
    # `geometry`: the anchor text never overrides the destination. Google
    # DeepMind's links are named destinations bound to the exact heading, and
    # three of its 'Section N' anchors point at a DIFFERENT section than they
    # name (gemini-4-argon p.6 'Section 2' → 2.2, 'Section 3.4' → 3.4.1.4;
    # p.181 'Section 3.2' → 4.2): the archive reproduces where the PDF jumps.
    geometry_only = bool(re.search(
        r"^\s*link_text_resolution:\s*geometry",
        (cardcfg.CARD / "style-manifest.yaml").read_text(), re.M))

    def text_resolution(plain, broken=False):
        if geometry_only and not broken:
            return None
        # anchors that NAME their target ('Section 8.17.6') resolve exactly —
        # the PDF's dest coordinates are sloppy in both directions (13/28
        # landed on a neighboring section by geometry on the first card)
        numpat = (r"(?:Section|§|Appendix)\s*(\d+(?:\.\d+)*)" if extended_res
                  else r"(?:Section|§)\s*(\d+(?:\.\d+)*)")
        mnum = (re.search(numpat, plain)
                or re.fullmatch(r"(\d+(?:\.\d+)+)\.?", plain.strip()))
        if mnum and mnum.group(1).rstrip(".") in num2slug:
            return num2slug[mnum.group(1).rstrip(".")]
        if not extended_res:
            return None
        mc = re.search(r"\bClaim\s+(\d+(?:\.\d+)*)", plain)
        if mc and mc.group(1) in claim2slug:
            return claim2slug[mc.group(1)]
        tkey = re.sub(r"[^a-z0-9]", "", plain.lower())
        return title2slug.get(tkey) or None

    # pooled per-destination resolution: a line-wrapped link arrives as TWO
    # annots ('Section' + '3.6') sharing one dest — when any anchor bearing a
    # dest resolves by text, every anchor with that dest inherits it (the
    # p.114 split link pointed its halves at different sections). Never for
    # page 0: every unresolvable dest shares the (0,-1) sentinel and pooling
    # them would stamp one target on all of them.
    pooled = {}
    if extended_res:
        for name, _ in written:
            md0 = (OUT / name).read_text()
            for mm in DEST_MARKDOWN_RE.finditer(md0):
                # pooling exists for a WRAPPED link arriving as two annots
                # ('Section' + '3.6'), so only short fragments seed the pool:
                # a full anchor phrase sharing a dest with a section-numbered
                # link elsewhere was inheriting the coarser target
                # ('previous threat model' → §4.2 where the dest names
                # §4.2.1, p.121, sweep round 3)
                if len(mm.group(1).split()) > 2:
                    continue
                r = text_resolution(mm.group(1))
                if r and mm.group(2) != "0":
                    pooled.setdefault((mm.group(2), mm.group(3)), r)
            for mm in DEST_HTML_RE.finditer(md0):
                r = text_resolution(re.sub(r"<[^>]+>", "", mm.group(3)))
                if r and mm.group(1) != "0":
                    pooled.setdefault((mm.group(1), mm.group(2)), r)

    for name, _ in written:
        f = OUT / name
        md = resolve_destination_placeholders(
            f.read_text(), anchor_for=anchor_for,
            text_resolution=text_resolution, pooled=pooled)
        f.write_text(md)

    all_pages = sorted({p for _, sel in written for p in sel})
    cardcfg.CACHE.mkdir(parents=True, exist_ok=True)
    (cardcfg.CACHE / "genpages.json").write_text(json.dumps(all_pages))
    print(f"\nwrote {len(written)} files to {OUT}")
    print("gate with:")
    prefixes = sorted({n.split('-')[0] for n, _ in written})
    print("  " + verifier_command(full=args.all, section_prefixes=prefixes))


if __name__ == "__main__":
    main()
