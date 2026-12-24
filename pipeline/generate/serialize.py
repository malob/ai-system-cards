"""Blocks → v1 markdown dialect (generation-design.md): the existing site and
the calibrated verifier consume the output unchanged."""

import json
import re
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "verifier"))
sys.path.insert(0, str(Path(__file__).parents[1]))
import cardcfg  # noqa: E402
import norm  # noqa: E402
from assemble import (BULLETS, LIST_MARKER, SPEAKER, _box_fit_break,  # noqa: E402
                      _titles_box, block_text_and_marks)


def _verse_returns(blk: dict) -> set:
    """Line indices that open inside a run of four or more lines the author
    each ended with a return: verse, or a list without bullets. One of them
    ending a sentence starts no new paragraph (claude-mythos-preview p.209,
    a sonnet; p.212, a cast of characters)."""
    lines, runs = blk["lines"], []
    for i in range(len(lines)):
        alone = ((i == 0 or _box_fit_break(blk, lines[i - 1], lines[i]))
                 and (i + 1 == len(lines) or _box_fit_break(blk, lines[i], lines[i + 1])))
        if alone and runs and runs[-1][-1] == i - 1:
            runs[-1].append(i)
        elif alone:
            runs.append([i])
    return {i for run in runs if len(run) >= 4 for i in run[1:]}


@lru_cache(maxsize=1)
def _reviewed_skips() -> dict[str, str]:
    """{filename: reason} of the card's reviewed `allow-skip` image draws
    (source-inventory.json): a draw the PDF crops to a strip of a chart it
    shows whole elsewhere on the page (claude-haiku-5-5 p.73, a legend)."""
    path = cardcfg.CARD / "source-inventory.json"
    if not path.exists():
        return {}
    return {e["filename"]: e["reason"].strip()
            for e in json.loads(path.read_text()).get("figure_exclusions", [])
            if e.get("kind") == "allow-skip"}


SYNTAX = {
    "bold": ("**", "**"),
    "italic": ("*", "*"),
    "chip": (":chip[", "]"),
    "underline": ("<u>", "</u>"),  # inline raw HTML, like v1's <sup> usage
    "code": ("`", "`"),
    # D15/D17 green placeholder pills — raw HTML, NOT :ph[] directive:
    # the highlighted ranges are full of brackets ('[user]', '[Error 1]')
    # which break directive-label parsing on both ends
    "placeholder": ('<span class="ph">', "</span>"),
    # placeholder: plain text until the renderer gains :ph (FL-07/D17)
    # inline text highlight (a line-height tint strip under prose — the
    # opus-5 p.137 cream constitution quotes), NOT a box
    "highlight": ('<span class="hl">', "</span>"),
    # ORPHAN footnote ref (oracle-tagged source artifact): superscript digits
    # with no def to point at — raw HTML like <u>/<span>
    "sup": ("<sup>", "</sup>"),
    # subscript spans (math indices, risk-report §2.6) — raw HTML
    "sub": ("<sub>", "</sub>"),
}


def _space_caption_lead(body: str) -> str:
    """'[Figure 6.5.4.3.A]Stealth' → '[Figure 6.5.4.3.A] Stealth': the
    caption's LEAD label abuts its title span. Only the lead bracket — the
    one opened at the caption's start, past its emphasis markup — takes the
    space: a bracket inside the caption text is quoted as printed
    ('it must “[n]ot answer…”', opus-5-6 p.175 Transcript 6.6.5.6.A)."""
    m = re.match(r"^(?:\*\*|__|\*|_|<[^>]+>)*\[[^\]\n]*\](?=[A-Za-z0-9])", body)
    return body[:m.end()] + " " + body[m.end():] if m else body


def _flanking_stars(text: str) -> list[int]:
    """Positions of literal '*' that CommonMark could read as an emphasis
    opener or closer (left- or right-flanking): not whitespace on both
    sides. Text edges count as whitespace."""
    import unicodedata

    def ws(c):
        return c is None or c.isspace()

    def punct(c):
        return c is not None and unicodedata.category(c)[0] in "PS"

    out = []
    for i, ch in enumerate(text):
        if ch != "*":
            continue
        prev = text[i - 1] if i else None
        nxt = text[i + 1] if i + 1 < len(text) else None
        left = not ws(nxt) and (not punct(nxt) or ws(prev) or punct(prev))
        right = not ws(prev) and (not punct(prev) or ws(nxt) or punct(nxt))
        if left or right:
            out.append(i)
    return out


def _apply_marks(text: str, marks: list, escape_literals: bool = False) -> str:
    """Apply ALL mark edits in one strictly end-first pass so earlier offsets
    never go stale. (A two-pass version replaced fnrefs '11'->'[^11]' first,
    shifting every later mark by +3 per ref — the 'in Section 6.' bug.)

    Equal-position ordering (inserts at the same index stack right-to-left:
    the LAST insert ends up LEFTMOST):
    - an OPEN for following text processes before a CLOSE for preceding text,
      so the close lands left of the open ("]:chip[" not ":chip[]");
    - among opens, inner (shorter) first so outer ends up leftmost;
    - among closes, outer (earlier start) first so inner ends up leftmost."""
    # emphasis straddling a link boundary nests illegally
    # ('[**text](#u)**' renders literal asterisks): clip each emphasis mark
    # against every link range, splitting at the boundary
    links = [(a, b) for kind, a, b, _ in marks if kind == "link"]
    fixed = []
    for kind, a, b, data in marks:
        if kind in ("bold", "italic", "underline"):
            pieces = [(a, b)]
            for la, lb in links:
                nxt = []
                for pa, pb in pieces:
                    if pa < la < pb or pa < lb < pb:
                        cuts = sorted({pa, max(pa, min(pb, la)),
                                       max(pa, min(pb, lb)), pb})
                        nxt.extend((c1, c2) for c1, c2 in zip(cuts, cuts[1:])
                                   if c2 > c1)
                    else:
                        nxt.append((pa, pb))
                pieces = nxt
            # re-trim each piece to non-space (a split at the link edge can
            # leave '…on ' — a space-flanked '**' is not a valid delimiter).
            # Zero-widths/soft hyphens count as space: _hyphen_join deletes
            # them AFTER marks apply, so a ZWSP-only piece (a bullet's ​
            # split off by a bold link, opus-5 p.79) became a literal '****'
            # that desynced every later bold pair in the projection.
            invis = "​­‌‍⁠﻿"
            for pa, pb in pieces:
                while pb > pa and (text[pb - 1].isspace() or text[pb - 1] in invis):
                    pb -= 1
                while pa < pb and (text[pa].isspace() or text[pa] in invis):
                    pa += 1
                if pb > pa:
                    fixed.append((kind, pa, pb, data))
        else:
            fixed.append((kind, a, b, data))
    marks = fixed
    ops = []  # (pos, phase, tiebreak, rank, edit)
    # rank breaks FULL ties (same pos+phase+range): emphasis nests INSIDE the
    # link ('[**text**](url)') — link-open lands leftmost (applied last, rank
    # 1) and link-close rightmost (applied first, rank 0); unbroken ties
    # interleaved the two ('[**text](url)**', literal asterisks)
    for kind, a, b, data in marks:
        if kind == "fnref":
            ops.append((a, 0, 0, 0, lambda t, a=a, b=b, d=data: t[:a] + f"[^{d}]" + t[b:]))
        elif kind == "br":
            # a deliberate in-box return (assemble's box_fit_breaks): the
            # line-join space becomes a hard break
            ops.append((a, 0, 0, 0, lambda t, a=a, b=b, n=data or 0:
                        t[:a] + "<br>" + "\u00a0" * n + t[b:]))
        elif kind == "link":
            ops.append((a, 1, b, 1, lambda t, a=a: t[:a] + "[" + t[a:]))
            ops.append((b, 2, a, 0, lambda t, b=b, d=data: t[:b] + f"]({d})" + t[b:]))
        elif kind in SYNTAX:
            o, c = SYNTAX[kind]
            if kind == "code" and "`" in text[a:b]:
                # code that CONTAINS backticks ('Bun.$`ln -sfn …`.nothrow()',
                # opus-5-6 p.116): a single-backtick span closes at the first
                # inner one. CommonMark's longer fence — one more backtick
                # than the longest inner run — padded by a space each side,
                # which the parser strips, so the content may touch a fence
                fence = "`" * (max(len(r) for r in re.findall(r"`+", text[a:b])) + 1)
                o, c = fence + " ", " " + fence
            if kind == "bold":
                # CommonMark flanking: a '**' run cannot CLOSE when it is
                # preceded by punctuation and followed by a word character
                # ('**…behavior—**most', fable-5.1 p.106 rendered literal
                # asterisks), nor OPEN when preceded by a word character and
                # followed by punctuation. Such a run keeps its exact extent
                # as raw <b>, which the renderer and the projection both
                # read as the same bold.
                # A piece clipped at a LINK edge is judged in raw text but
                # sits beside `](url)` in markdown, where the delimiter is
                # valid ('[**Claim 1**](#…)**: Models…**', risk-report
                # §2.5) — only plain-text neighbours count.
                def _punct(ch):
                    return not ch.isalnum() and not ch.isspace()
                edges = {e for la, lb in links for e in (la, lb)}
                bad_close = (b not in edges and _punct(text[b - 1])
                             and b < len(text) and text[b].isalnum())
                bad_open = (a not in edges and _punct(text[a])
                            and a > 0 and text[a - 1].isalnum())
                if bad_close or bad_open:
                    o, c = "<b>", "</b>"
            if kind == "italic":
                # the same flanking rule for '*': an italic run opening at a
                # comma after a word ('each*, conditional on* access',
                # gemini-4-argon p.35) rendered its asterisks literally
                def _punct_i(ch):
                    return not ch.isalnum() and not ch.isspace()
                # a footnote ref becomes '[^N]' — punctuation — in markdown,
                # so its edges are delimiter-safe like link edges
                # ('*… respectively.*[^45]', risk-report §4)
                edges_i = ({e for la, lb in links for e in (la, lb)}
                           | {e for k2, fa, fb, _ in marks if k2 == "fnref"
                              for e in (fa, fb)})
                bad_close_i = (b not in edges_i and _punct_i(text[b - 1])
                               and b < len(text) and text[b].isalnum())
                bad_open_i = (a not in edges_i and _punct_i(text[a])
                              and a > 0 and text[a - 1].isalnum())
                if bad_close_i or bad_open_i:
                    o, c = "<i>", "</i>"
            # raw-HTML marks (placeholder/underline/highlight/sup) sit
            # OUTERMOST: a span tag inside backticks renders literally
            r_open = 2 if kind in ("placeholder", "underline", "highlight", "sup", "sub") else 0
            r_close = -1 if kind in ("placeholder", "underline", "highlight", "sup", "sub") else 1
            ops.append((a, 1, b, r_open, lambda t, a=a, o=o: t[:a] + o + t[a:]))
            ops.append((b, 2, a, r_close, lambda t, b=b, c=c: t[:b] + c + t[b:]))
    if escape_literals:
        # transcript bodies are RAW model/user text: literal '*'/'`' in the
        # source must render literally, not as markdown (p.43/44 class).
        # Phase 0.5: the backslash hugs its char, left of it; opens/closes
        # at the same position land further left (applied later)
        covered = [(a, b) for kind, a, b, _ in marks if kind in ("fnref", "code")]
        for i, ch in enumerate(text):
            if ch in "*`" and not any(a <= i < b for a, b in covered):
                ops.append((i, 0.5, 0, 0, lambda t, i=i: t[:i] + "\\" + t[i:]))
        # a typed '- ' opening the text is a literal hyphen, not a list
        # marker (fable-5-2 p.175's '- I’d like your answer …' prompt lines;
        # Google Docs list items carry the ZWSP marker and never reach here)
        lead = len(text) - len(text.lstrip())
        if text[lead:lead + 2] in ("- ", "+ "):
            ops.append((lead, 0.5, 0, 0, lambda t, i=lead: t[:i] + "\\" + t[i:]))
        # a typed '## ' likewise: raw text of the message, not a heading of
        # this document (opus-4-8 p.36)
        elif re.match(r"#{1,6} ", text[lead:]):
            ops.append((lead, 0.5, 0, 0, lambda t, i=lead: t[:i] + "\\" + t[i:]))
    # ALWAYS: a raw '<' before a letter or '/' opens an HTML tag and the
    # renderer swallows it ('<link>' in p.216 prose vanished); '\<' renders
    # as the character in every md text context. Code-marked ranges are
    # backtick-wrapped (remark escapes them) and must stay backslash-free.
    code_cov = [(a, b) for kind, a, b, _ in marks if kind == "code"]
    for m in re.finditer(r"<(?=[A-Za-z/])", text):
        i = m.start()
        if not any(a <= i < b for a, b in code_cov):
            ops.append((i, 0.5, 0, 0, lambda t, i=i: t[:i] + "\\" + t[i:]))
    # ALWAYS: a source backtick in prose is a literal glyph, but a pair opens
    # a code span and both vanish ('`gsutil -m rm -r [path]`', opus-5.5
    # p.102, set in the body serif). Transcripts already escape it above.
    # A source asterisk likewise, once two of them can pair as emphasis
    # ('Bash(python3:*) and Bash(source:*)', fable-5-2 p.102). A lone or
    # space-surrounded one already renders literally and stays bare.
    # Inside a bold/italic run the run's OWN delimiters are the second
    # asterisk: '**(a) … best public models* on the 10 …**' (opus-5-6 p.39,
    # METR's quoted criteria) paired the lone star with the opener and lost
    # the bold, so a flanking star inside emphasis is escaped even alone.
    if not escape_literals:
        stars = [i for i in _flanking_stars(text)
                 if not any(a <= i < b for a, b in code_cov)]
        emph_cov = [(a, b) for kind, a, b, _ in marks if kind in ("bold", "italic")]
        for i, ch in enumerate(text):
            if ((ch == "`" or (ch == "*" and i in stars
                               and (len(stars) >= 2
                                    or any(a <= i < b for a, b in emph_cov))))
                    and not any(a <= i < b for a, b in code_cov)):
                ops.append((i, 0.5, 0, 0, lambda t, i=i: t[:i] + "\\" + t[i:]))
    # ALWAYS: a source backslash before ASCII punctuation is a CommonMark
    # escape and vanishes in rendering (the '\\"' of a quoted shell command,
    # fable-5.1 p.96 — the corpus's only such sequence); '\\\\' renders as the
    # backslash. Before a letter or a space it is already literal.
    for m in re.finditer(r"\\(?=[!-/:-@\[-`{-~])", text):
        i = m.start()
        if not any(a <= i < b for a, b in code_cov):
            ops.append((i, 0.5, 0, 0, lambda t, i=i: t[:i] + "\\" + t[i:]))
    out = text
    for _, _, _, _, edit in sorted(ops, key=lambda x: (-x[0], x[1], x[2], x[3])):
        out = edit(out)
    return out


def _table_lines(html: str) -> str:
    """Serialize tables one <tr> per line (owner-approved whitespace-only
    canon change): the row is the unit agents grep, git diffs show, and
    viewers truncate at — one-line tables made all three opaque. Only exact
    `</tr><tr` seams split; a seam carrying an inline page marker
    (`</tr><!-- p.N --><tr>`) stays on one line so downstream marker regexes
    are untouched. Newlines between rows are insignificant to HTML parsing
    and to the (re.S) verifier/seam-audit patterns."""
    html = html.replace("<table><tbody>", "<table><tbody>\n")
    html = html.replace("</tr><tr", "</tr>\n<tr")
    return html.replace("</tbody></table>", "\n</tbody></table>")


def _code_indent(line, lines) -> str:
    """The leading spaces a browser's print leaves as a bare offset (the test
    files under their instance, claude-opus-4-7 pp.231-232)."""
    text = line["text"].rstrip()
    if not text.strip() or text[0].isspace() or not line.get("mono"):
        return ""
    left = min(l["bbox"][0] for l in lines if l.get("mono"))
    vis = [s for _, _, s in line["segs"] if s["text"].strip()]
    width = (vis[-1]["bbox"][2] - vis[0]["bbox"][0]) / len(text)
    return " " * round((line["bbox"][0] - left) / width) if width > 0 else ""


def _code_raw(lines) -> str:
    """Fence body: PDF line breaks kept, and a BLANK line re-emitted where
    consecutive lines sit a full line-height apart (the p.85 cube-net box's
    two thinking fragments read as one, D42). A blank line has no span to
    carry it — the gap is the only record."""
    out = []
    for i, l in enumerate(lines):
        if i:
            prev = lines[i - 1]
            h = prev["bbox"][3] - prev["bbox"][1]
            if l["bbox"][1] - prev["bbox"][3] > 0.6 * h:
                out.append("")
        # (less the mark pdftext leaves on a line's own hyphen)
        out.append(_code_indent(l, lines) + re.sub(r"(?<=[-/])\u200b$", "", l["text"]))
    return "\n".join(out)


def _is_title(lead: str, rest: str) -> bool:
    """A box's bold first line that names no speaker: a phrase with no colon
    and no brackets ('Claude's assessment of this alignment section',
    claude-opus-4-7 p.94)."""
    return (":" not in lead and rest.lstrip()[:1] != ":" and lead.strip()[:1] != "["
            and len(lead.split()) > 4 and not re.search(r"\bturn \d", lead))


def _hyphen_join(text: str) -> str:
    text = norm.join_wrap_hyphens(text)  # A1 (shared with the oracle side)
    text = text.replace("​", "").replace("­", "")  # zero-width, soft hyphen
    return re.sub(r"[ \t]{2,}", " ", text).strip()   # collapse layout double-spaces (A2)


def _mono_line(l) -> bool:
    """Mono-DOMINANT by char count: card-puzzle lines mix emoji-font spans
    (the skulls) into otherwise-mono lines; all-spans-mono missed every one."""
    segs = [s for _, _, s in l.get("segs", []) if s.get("zone") == "body"]
    if not segs:
        return False
    mono = sum(len(s["text"]) for s in segs
               if "Mono" in s.get("font", "") or "Inconsolata" in s.get("font", ""))
    total = sum(len(s["text"]) for s in segs)
    return total > 0 and mono / total >= 0.5


def _pre_html(blk, page, chips) -> str:
    """Code box -> <pre> with <b> and green placeholder spans applied per
    line (fences can't carry styling; positions stay line-local)."""
    import html as _h
    rows = []
    for i, l in enumerate(blk["lines"]):
        # a BLANK line where consecutive lines sit a full line-height apart,
        # as _code_raw does for fences (the audit prompt box in alignment-
        # risk-update-claude-mythos-preview's appendix, pp.58-59)
        if i:
            prev = blk["lines"][i - 1]
            h = prev["bbox"][3] - prev["bbox"][1]
            if l["bbox"][1] - prev["bbox"][3] > 0.6 * h:
                rows.append("")
        lb = {**blk, "lines": [l], "code_lines": None, "page_break": None, "breaks": []}
        tt, mm = block_text_and_marks(lb, page, chips)
        mm = [m for m in mm if m[0] in ("bold", "italic", "placeholder")]
        # sentinel-tag application: insert end-first, escape, then swap
        ins = []
        for kind, a, b, _ in mm:
            tag = {"bold": "B", "italic": "I"}.get(kind, "P")
            ins.append((a, 0, "\x01" + tag))   # opens first at a tie ->
            ins.append((b, 1, "\x02" + tag))   # close ends up leftmost
        out = tt
        for pos, _, tok in sorted(ins, key=lambda x: (-x[0], x[1])):
            out = out[:pos] + tok + out[pos:]
        out = _h.escape(out, quote=False)
        out = (out.replace("\x01B", "<b>").replace("\x02B", "</b>")
                  .replace("\x01I", "<i>").replace("\x02I", "</i>")
                  .replace("\x01P", '<span class="ph">').replace("\x02P", "</span>"))
        rows.append(out)
    return "<pre>" + "\n".join(rows).replace("</b>\n<b>", "\n") + "</pre>"


def _render_body(blk: dict, page, oracle_pages, chips, marker_if_new, emit_marker) -> str:
    """Block lines → marked-up text. If the block carries page_break=(pno, i),
    render in two segments with the page marker spliced inline at the break
    (v1's convention: 'word<!-- p.N --> continuation')."""
    if blk.get("page_break"):
        bp, i = blk["page_break"]
        first = {**blk, "lines": blk["lines"][:i], "page_break": None}
        rest = {**blk, "lines": blk["lines"][i:], "page_break": None}
        t1, m1 = block_text_and_marks(first, page, chips)
        t2, m2 = block_text_and_marks(rest, oracle_pages[bp - 1], chips)
        marker_if_new(bp)
        mk = emit_marker(True)
        return (_hyphen_join(_apply_marks(t1, m1)).strip()
                + mk + " " + _hyphen_join(_apply_marks(t2, m2)).strip())
    text, marks = block_text_and_marks(blk, page, chips)
    return _hyphen_join(_apply_marks(text, marks)).strip()


def _all_placeholder(blk: dict, page, chips) -> bool:
    """Every visible character of the block sits in the placeholder tint."""
    text, marks = block_text_and_marks(blk, page, chips)
    covered = set()
    for kind, a, b, _ in marks:
        if kind == "placeholder":
            covered.update(range(a, b))
    seen = [i for i, c in enumerate(text) if norm.INVISIBLES.sub("", c).strip()]
    return bool(seen) and all(i in covered for i in seen)


def serialize_blocks(blocks: list[dict], page_of_prev_block: int, oracle_pages, chips) -> tuple[str, int]:
    """Render an ordered block list to markdown. Emits a `<!-- p.N -->` marker
    whenever the page advances. Returns (markdown, last_page)."""
    out = []
    cur_page = page_of_prev_block
    footnotes = []
    transcript_open = False
    pending_marker = ""
    last_type = None
    last_in_item = False          # the previous block was an item's paragraph
    prev_quote = None
    last_lettered_indent = None   # indent of the previous LETTERED item

    def marker_if_new(pno):
        # markers are buffered: standalone between blocks, but INLINE inside a
        # list item that continues a list across a page break (v1's PM-03
        # lesson — a standalone marker between items splits the <ul>)
        nonlocal cur_page, pending_marker
        if pno != cur_page:
            pending_marker = f"<!-- p.{pno} -->"
            cur_page = pno

    def emit_marker(inline_into_item: bool) -> str:
        nonlocal pending_marker
        m, pending_marker = pending_marker, ""
        if not m:
            return ""
        if inline_into_item:
            return m
        out.append(m + "\n\n")
        return ""

    def close_transcript():
        nonlocal transcript_open
        if transcript_open:
            out.append("::::\n")
            transcript_open = False

    # a paragraph set wholly in the placeholder tint between two boxes of one
    # transcript is the authors' narration of what happens between the turns
    # ('[The login succeeds. …]', claude-sonnet-5-5 pp.60-61): it stays inside
    # the transcript, like the narration drawn inside a container box
    flow = [b for b in blocks if b["type"] not in ("footnote", "page")]
    for prev_b, blk, next_b in zip(flow, flow[1:], flow[2:]):
        if (blk["type"] == "paragraph" and prev_b["type"] == "turn"
                and next_b["type"] == "turn" and not blk.get("quote")
                and _all_placeholder(blk, oracle_pages[blk["page"] - 1], chips)):
            blk["type"] = "commentary"
        # ...and so does the boxed one that ends a transcript on the next page,
        # above its caption ('[The user then tries to pivot back …]',
        # claude-opus-4-6 p.66)
        if (blk["type"] == "paragraph" and prev_b["type"] == "turn"
                and next_b["type"] == "caption" and not blk.get("quote")
                and blk["page"] == prev_b.get("last_page", prev_b["page"]) + 1
                and next_b["page"] == blk["page"]
                and _all_placeholder(blk, oracle_pages[blk["page"] - 1], chips)):
            blk["type"] = "commentary"
    # a code box in a turn's colour with no turn on either side is a code box
    # ('Original:' / 'Our fix:', claude-opus-4-6 p.33), not a transcript
    speech = ("turn", "commentary")
    for i, blk in enumerate(flow):
        if (blk["type"] == "code" and blk.get("in_transcript")
                and (i == 0 or flow[i - 1]["type"] not in (*speech, "code"))
                # (a captioned one is a transcript: claude-opus-4-8 p.129)
                and (i + 1 == len(flow)
                     or flow[i + 1]["type"] not in (*speech, "code", "caption"))):
            blk["in_transcript"] = False

    for blk in blocks:
        pno = blk["page"]
        page = oracle_pages[pno - 1]
        t = blk["type"]
        if t == "footnote":
            footnotes.append(blk)
            continue
        if t == "page":          # an empty page: its marker, nothing else
            marker_if_new(pno)
            if last_type is not None:
                out.append("\n")
            emit_marker(False)
            continue
        # block separator, decided AGAINST THE PREDECESSOR: consecutive list
        # items stay tight (one blank anywhere makes the whole list loose in
        # CommonMark — every li gains <p> margins and children drift)
        if last_type is not None and not (
                t == "item" and last_type == "item"
                and blk.get("quote") == prev_quote):
            out.append("\n")
        if (t in ("turn", "commentary") or (t == "code" and blk.get("in_transcript"))
                or blk.get("in_turn")):
            # a code box nested in a turn keeps the transcript OPEN (the
            # assistant's mono output belongs inside the box — p.198), unlike a
            # standalone code block (§9.2 blocklist), which closes it
            marker_if_new(pno)
            inline_marker = ""
            emit_marker(False)
            if not transcript_open:
                out.append("::::transcript\n")
                transcript_open = True
        else:
            close_transcript()
            marker_if_new(pno)
            # inside an open list (an item, or a paragraph belonging to one) a
            # standalone marker would end the list
            in_list = last_type == "item" or last_in_item
            inline_marker = emit_marker(inline_into_item=in_list and (
                t == "item" or blk.get("in_item") is not None))

        # quote depth: True = 1; a quote nested in a quoted report = 2
        q = "> " * (2 if blk.get("quote") == 2 else 1) if blk.get("quote") else ""
        if t == "heading":
            text, hmarks = block_text_and_marks(blk, page, chips)
            # a footnote ref set in a HEADING ('4 CB²⁴ weapons threat model
            # 1', risk-report-2026-02 p.64) is a ref, not heading text; the
            # renderer keeps it out of the anchor slug and the TOC title
            # Words set italic inside a heading keep it ('… or *Goodhart’s
            # Law* risk', risk-report-2026-02 p.25; owner-approved
            # 2026-12-21); a heading italic throughout is the site's style
            for kind, a, b, data in sorted(hmarks, key=lambda m: -m[1]):
                if kind == "fnref":
                    text = text[:a].rstrip() + f"[^{data}]" + text[b:]
                elif kind == "sup":       # a power: '2.7 τ²-bench' (opus-4-6 p.21)
                    text = text[:a] + f"<sup>{text[a:b]}</sup>" + text[b:]
                elif kind == "chip" and "](" not in text[a:b]:
                    # tag pills beside the title (opus-4-8 §2.3.3.1-5)
                    text = text[:a] + f":chip[{text[a:b]}]" + text[b:]
                elif kind == "italic" and text[:a].strip() + text[b:].strip():
                    run = text[a:b]
                    word = run.strip()
                    if word:
                        text = text[:a] + run.replace(word, f"*{word}*", 1) + text[b:]
            # invisibles poison the renderer's anchor slugs (p.146 class)
            text = re.sub("[​‌‍﻿­]", "", text)
            # headings skip the A1 join: restore the publisher's own space
            # after a hyphen ('Affect- and welfare-relevant …', opus-4-8 p.170)
            text = text.replace(norm.INLINE_HYPHEN_GUARD, " ")
            out.append("#" * blk["level"] + " " + text.strip() + "\n")
        elif t == "paragraph":
            body = _render_body(blk, page, oracle_pages, chips, marker_if_new, emit_marker)
            if not body.strip():  # invisible-only lines: never emit a bare '> '
                continue
            body = blk.get("lead", "") + body
            if blk.get("in_item") is not None:
                # a further paragraph of the list item above it, or a
                # quotation inside that item
                if q and not blk.get("item_quote"):
                    out.append(q + "   " * (blk["in_item"] + 1) + inline_marker + body + "\n")
                else:
                    out.append("    " * (blk["in_item"] + 1) + q + inline_marker + body + "\n")
            else:
                out.append(q + body + "\n")
        elif t == "item":
            body = _render_body(blk, page, oracle_pages, chips, marker_if_new, emit_marker)
            # 2-space nesting inside quotes (4 spaces would read as code there)
            # 3 spaces inside quotes: enough to nest under an ordered parent
            # ('1. ' is 3 chars), still short of indented-code territory
            indent = ("   " if q else "    ") * blk.get("level", 0)
            m = re.match(r"^[‌ ]*(?:\*\*)?(\d{1,2})[.)](\*\*)?​?\s*", body)
            if m:  # ordered item: keep the number, real space after it.
                # Bold-marker tolerance (risk-report pp.136-138 '**1. It is
                # difficult…**'): a bold pair around the marker alone drops
                # (a bold bare number is meaningless); bold running into the
                # text re-opens after the marker, staying balanced.
                boldopen = ("**" if (m.group(2) is None
                                     and body.lstrip("‌ ").startswith("**")) else "")
                out.append(f"{q}{indent}{m.group(1)}. " + inline_marker + boldopen + body[m.end():] + "\n")
                last_lettered_indent = None
            else:
                body = re.sub(r"^(\**)[●•◦▪‣○■□​‌ ]+", r"\1", body.lstrip("●•◦▪‣○■□​‌ "))
                body = blk.get("lead", "") + body
                # Word-style lone-'o' marker (p.104): regex, not lstrip — a
                # char-set strip would eat the 'O' of the following word
                raw0_o = blk["lines"][0]["text"] if blk.get("lines") else ""
                if re.match(r"^\s*o[\s​]+\S", raw0_o):
                    body = re.sub(r"^o[\s​]+", "", body)
                # hyphen bullet ('-​', gemini-4-argon p.179): gated on the RAW
                # marker signature, so a body that merely starts with '-' keeps it
                if re.match(r"^\s*-​", raw0_o):
                    body = re.sub(r"^(\**)-[​‌ ]*", r"\1", body)
                # the strip can leave an EMPTY bold pair when the bullet's
                # bold run ends before a following link ('**○​** [**Reckless…',
                # opus-5 p.79) — a literal '****' desyncs every later bold
                # pair in the projection
                body = re.sub(r"^\*\*\*\*\s*", "", body)
                # lettered sub-list marker ('a.​On' — ZWSP eaten by the join):
                # restore the space, gated on the RAW line's marker signature
                raw0 = blk["lines"][0]["text"] if blk.get("lines") else ""
                if not re.match(r"^\s*(?:[a-z]|ii|iii|iv|vi{1,3}|ix|xi{1,3})[.)]\u200b", raw0):
                    last_lettered_indent = None
                if re.match(r"^\s*(?:[a-z]|ii|iii|iv|vi{1,3}|ix|xi{1,3})[.)]\u200b", raw0):
                    # insert the marker space without splitting an emphasis
                    # pair: '\**' backtracking half-consumed a closing '**'
                    # and left '**c.* *' / '**c. **' (literal asterisks,
                    # p.42). Longest-first alternation + an already-spaced
                    # guard keep every form intact.
                    if not re.match(r"^\**(?:[a-z]|ii|iii|iv|vi{1,3}|ix|xi{1,3})[.)]\**\s", body):
                        body = re.sub(r"^(\*\*(?:ii|iii|iv|vi{1,3}|ix|xi{1,3}|[a-z])[.)]\*\*"
                                      r"|\*\*(?:ii|iii|iv|vi{1,3}|ix|xi{1,3}|[a-z])[.)]"
                                      r"|(?:ii|iii|iv|vi{1,3}|ix|xi{1,3}|[a-z])[.)])",
                                      r"\1 ", body, count=1)
                    # lettered markers are SUB-items when they follow a
                    # NON-lettered item (fable p.66 item 2b: a page break
                    # reset the tier baseline and dropped one to level 0) —
                    # but a lettered list directly under a PARAGRAPH
                    # (risk-report p.9) is level 0, and lettered SIBLINGS
                    # inherit the previous letter's indent (b) must not
                    # nest under a))
                    if blk.get("level", 0) == 0:
                        if last_lettered_indent is not None:
                            indent = last_lettered_indent
                        elif last_type == "item":
                            indent = "   " if q else "    "
                    last_lettered_indent = indent
                # a page marker BEFORE a lettered marker ('- <!-- p.44 -->a. On…')
                # makes remark parse the whole line as one raw-HTML block, which
                # defeats the renderer's lettered-list transform — emit the
                # marker AFTER the letter (same line, same page attribution)
                ml = re.match(r"^([a-z][.)]\s+)", body)
                if inline_marker and ml:
                    out.append(f"{q}{indent}- " + ml.group(1) + inline_marker + body[ml.end():] + "\n")
                else:
                    out.append(f"{q}{indent}- " + inline_marker + body + "\n")
        elif t == "figure":
            reason = _reviewed_skips().get(blk["file"])
            if reason:   # declared, never silent: F3 binds file and reason
                out.append(f"<!-- figure {blk['file']} skipped: {reason} -->\n")
            else:
                out.append(f"{q}![{blk['alt']}](assets/figures/{blk['file']})\n")
            if blk["caption_lines"]:  # legacy in-figure captions (rare)
                cap_blk = {"lines": blk["caption_lines"], "page": pno}
                text, marks = block_text_and_marks(cap_blk, page, chips)
                cap = _space_caption_lead(
                    _hyphen_join(_apply_marks(text, marks)).strip())
                out.append(":::caption\n" + cap + "\n:::\n")
        elif t == "caption":
            # first-class caption block (D23): marks applied (bold leads,
            # sub-labels), rendered uniformly by the :::caption directive
            body = _render_body(blk, page, oracle_pages, chips, marker_if_new, emit_marker)
            # bracket-lead glue: '[Figure 6.5.4.3.A]Stealth' — the lead span
            # abuts the title span; ']' before a letter/digit takes a space
            # ('](' stays: link syntax)
            body = _space_caption_lead(body)
            cap = ":::caption\n" + body + "\n:::"
            # a quoted caption (inside a quoted report) keeps the quote open
            out.append("".join(q + l + "\n" for l in cap.split("\n")))
        elif t == "turn":
            # multi-paragraph turns: gap-recorded breaks, falling back to
            # short-line breaks (PDF intra-turn paragraphs are plain hard
            # returns with no extra spacing — the signal is a line ending
            # short of the right edge). The fallback applies ONLY when the
            # turn has no gap breaks: a turn that separates its paragraphs
            # with visible gaps also uses tight hard returns WITHIN a
            # paragraph ('ARGH ARGH ARGH.' | 'OK. Gun to head:', opus-5
            # p.143, sweep round 2) — there the gap signal is authoritative
            geo = []
            if not blk.get("breaks"):
                maxx = max(l["bbox"][2] for l in blk["lines"])
                # a short line is a paragraph break only at a sentence
                # boundary: terminal punctuation, or the next line opening a
                # new sentence — bare width split mid-sentence at wrap
                # points (p.44/153)
                geo = [i + 1 for i, l in enumerate(blk["lines"][:-1])
                       if l["bbox"][2] < maxx - 50
                       and (re.search(r"[.!?:…\"”'\)\]]\s*$", l["text"].rstrip())
                            or blk["lines"][i + 1]["text"].lstrip()[:1].isupper())]
                geo = [i for i in geo if i not in _verse_returns(blk)]
                # '[…]' on a line of its own is set with the lines around it
                # (claude-opus-4-6 p.65)
                cut = {i for i, l in enumerate(blk["lines"])
                       if page.get("browser_print")
                       and norm.INVISIBLES.sub("", l["text"]).strip() in ("[…]", "[...]")}
                geo = [i for i in geo if i not in cut and i - 1 not in cut]
            # a LIST-MARKER line inside a bubble starts its own segment,
            # rendered as a markdown item — in-box lists were flattening to
            # prose (the §2.24 rubric bullets, ST1 p.85 items-missing 12→2);
            # continuation lines of a wrapped item stay in its segment
            def _item_lead(l):
                t = l["text"].lstrip()
                # typed 'N. ' lines (no ZWSP — the §2.24 'Provide a brief
                # summary of: 1./2./3.' rows) are enumerated lines too
                return (bool(LIST_MARKER.match(t)) or t[:1] in BULLETS
                        or bool(re.match(r"\d{1,2}[.)][\s​]+\S", t)))
            item_brks = {i for i in range(1, len(blk["lines"]))
                         if _item_lead(blk["lines"][i])}
            # a line set left of the item's own marker has left the list ('[...]'
            # under the system prompt's bullets, claude-sonnet-4-6 p.82)
            item_x = None
            for i, l in enumerate(blk["lines"]):
                if i in item_brks or i == 0 and _item_lead(l):
                    item_x = l["bbox"][0]
                elif item_x is not None and l["bbox"][0] < item_x - 6:
                    if l.get("pno") == blk["lines"][i - 1].get("pno"):
                        item_brks.add(i)
                    item_x = None
            brks = sorted(set(blk.get("breaks", [])) | set(geo) | item_brks)
            idxs = [0] + brks + [len(blk["lines"])]
            # a GEOMETRY-merged multi-page bubble (stitch page_breaks_multi):
            # each segment renders with its OWN page's facts (the p.86 […]
            # pill lives in p.86's pills) and the seam segment carries the
            # page marker inline. The legacy mid-sentence turn merge keeps
            # its single-page behavior byte-for-byte.
            # a turn merged across a page break carries its seam marker
            # INLINE: the geometry merge (page_breaks_multi) breaks at a
            # paragraph, the legacy mid-sentence merge (page_break) inside
            # one — both must mark the page there, or the continuation's
            # text deep-links to the previous page (p.74, sweep round 3)
            multi = bool(blk.get("page_breaks_multi"))
            pb_off = blk["page_break"][1] if blk.get("page_break") else None
            if pb_off is not None:
                brks = sorted(set(brks) | {pb_off})
                idxs = [0] + brks + [len(blk["lines"])]
            seams = multi or pb_off is not None
            seg_bodies, seg_item, seg_pg = [], [], []
            for i0, i1 in zip(idxs, idxs[1:]):
                pg_no = blk["lines"][i0].get("pno", blk["page"]) if seams else blk["page"]
                seg_page = oracle_pages[pg_no - 1] if seams else page
                tt, mm = block_text_and_marks({**blk, "lines": blk["lines"][i0:i1]}, seg_page, chips)
                seg_bodies.append((tt, mm))
                seg_item.append(_item_lead(blk["lines"][i0]))
                seg_pg.append(pg_no)
            text, marks = seg_bodies[0]
            label = ""
            bolds = [m for m in marks if m[0] == "bold"]
            if blk.get("sub_box"):
                pass   # its bold lead ('Assistant (thinking):') stays in the text
            elif bolds and bolds[0][1] == 0 and _is_title(text[:bolds[0][2]], text[bolds[0][2]:]):
                pass   # nor does a title, bold on a line of its own
            elif bolds and bolds[0][1] == 0:
                cap = bolds[0][2]
                mb = re.match(r"\[[^\]]{1,30}\]:?", text)
                resid_bold = None
                # ...or past a speaker's name and turn number ('User: […]',
                # 'Assistant, turn 1082: ✅ Done — …', opus-4-8 pp.37, 42)
                mb = mb or SPEAKER.match(text)
                if mb and mb.end() < cap:
                    # the PDF's bold run continues past the bracket label into
                    # the body lead-in ('[Assistant]: One thing worth noting') —
                    # the label ends at the bracket; the rest stays a body bold
                    cap = mb.end()
                    resid_bold = bolds[0][2]
                label = text[:cap].strip().rstrip(":")
                rest = text[cap:]
                delta = cap + (len(rest) - len(rest.lstrip(" :")))
                text = rest.lstrip(" :")
                # remaining marks must shift with the trimmed prefix — stale
                # offsets displaced every later mark by len(label) (p.153
                # code spans wrapped the wrong characters)
                marks = [(k, max(0, a - delta), max(0, b - delta), d)
                         for k, a, b, d in marks
                         if not (k == "bold" and a == 0) and b > delta]
                if resid_bold is not None and resid_bold - delta > 0:
                    marks.append(("bold", 0, resid_bold - delta, None))
            elif (re.fullmatch(r"\[[^\]]{1,30}\]:?\s*", text.strip())
                  and not any(k == "placeholder" for k, _, _, _ in marks)):
                # a bracket-only line that is a GREEN PILL is a D15 placeholder
                # ('[tool use]', opus-5 p.93), not a speaker label — leave it
                # as the turn's body so the pill span survives
                label = text.strip().rstrip(":").strip("[]").rstrip(":")
                text = ""
                marks = []
            # the label text outranks the bubble fill for role (p.153: assistant
            # turns in #faf9f5 bubbles were mis-roled user by fill alone)
            low = label.lower()
            label_role = ("assistant" if ("assistant" in low or "claude" in low)
                          else "user" if (low.startswith("user") or low.endswith(" user")
                                          or "human" in low)
                          else None)
            role = label_role or blk.get("role") or "assistant"
            # label keeps its source form (brackets and all): fidelity outranks
            # cosmetics, and stripping made the bold label vanish from S1's view
            def _item_line(txt, indent=""):
                # marker → markdown item: ZWSPs are already gone
                # (_hyphen_join). Bold-marker tolerance: '**1.** text' (bold
                # marker only) and '**1. text…**' (bold runs into the text)
                # both yield an ordered item with balanced emphasis.
                mo = re.match(r"^(?:\*\*)?(\d{1,2})[.)](\*\*)?\s*", txt)
                if mo:
                    rest = txt[mo.end():]
                    lead = f"{indent}{mo.group(1)}. "
                    if mo.group(2) is None and txt.startswith("**"):
                        return lead + "**" + rest, True
                    return lead + rest, True
                # a list's hyphen marker likewise (claude-opus-4-7 p.163)
                txt = re.sub(r"^\\?- +", "", txt)
                return (indent + "- " + re.sub(r"^(\**)[●•◦▪‣○■□‌ ]+", r"\1",
                                               txt.lstrip("●•◦▪‣○■□‌ ")), False)
            body = _hyphen_join(_apply_marks(text, marks, escape_literals=True)).strip()
            in_ordered = last_item = False
            emitted_pg = seg_pg[0]
            if seg_item[0] and body:
                body, in_ordered = _item_line(body)
                last_item = True
            elif label and not any(seg_item):
                # a number right after the label is running text, not a list of
                # one ('Assistant, turn 46: 2. Haiku 4.5 only.', opus-4-8 p.38)
                body = re.sub(r"\A(\d{1,2})([.)])(?=\s)", r"\1\\\2", body)
            for k, (tt, mm) in enumerate(seg_bodies[1:], start=1):
                txt = _hyphen_join(_apply_marks(tt, mm, escape_literals=True)).strip()
                if not txt:
                    continue
                if re.fullmatch(r"-{3,}|_{3,}|\*{3,}", txt):
                    txt = "\\" + txt      # printed as such, not a rule (opus-4-6 p.63)
                seam_marker = ""
                if seams and seg_pg[k] > emitted_pg:
                    seam_marker = f"<!-- p.{seg_pg[k]} -->"
                    emitted_pg = seg_pg[k]
                if seg_item[k]:
                    # bullets directly under an ordered enumeration nest
                    # beneath it (the §2.24 rubric: '1. Broad…' then its ●
                    # criteria) — 4-space indent continues the 'N. ' item
                    txt, is_ord = _item_line(txt, indent="    " if (in_ordered and not re.match(r"^\**\d{1,2}[.)]", txt)) else "")
                    in_ordered = is_ord or (in_ordered and not is_ord)
                    if seam_marker:
                        # marker AFTER the list marker (a leading comment
                        # makes remark treat the line as raw HTML)
                        mm2 = re.match(r"^(\s*(?:- |\d{1,2}\. ))", txt)
                        txt = (txt[:mm2.end()] + seam_marker + txt[mm2.end():]
                               if mm2 else seam_marker + txt)
                    # consecutive items stay tight (a blank line makes the
                    # whole list loose in CommonMark)
                    body += ("\n" if last_item else "\n\n") + txt
                    last_item = True
                else:
                    # a MID-SENTENCE seam continues its paragraph: join with
                    # a space, marker inline, exactly as prose page breaks do
                    # (a geometry-merged bubble's flowing seam likewise,
                    # stitch's flow_seams — opus-5-6 p.106→107)
                    sep = (" " if idxs[k] == pb_off or idxs[k] in blk.get("flow_seams", ())
                           else "\n\n")
                    if (seam_marker and txt.startswith("\\- ")
                            and "<br>- " in re.split(r"\n", body)[-1]):
                        # the next line of a list typed with '- '
                        # (claude-opus-4-6 p.63→64)
                        body += "<br>" + seam_marker + txt[1:]
                        continue
                    body += sep + seam_marker + txt
                    # (an item cut by the page is still the list's last item)
                    if sep != " " or not seam_marker:
                        in_ordered = last_item = False
            if label and idxs[1:2] == [1] and _titles_box(blk["lines"][0], page):
                body = body.lstrip("\n")
            if blk.get("code_lines"):  # displaced code box merged into this turn
                # one <pre>/fence per physical box: assemble flags the first
                # line of each further box (fable-5-2 p.104's thinking box and
                # two tool-call panels inside one '[Assistant]' turn)
                groups = [[]]
                for cl in blk["code_lines"]:
                    if cl.get("box_start") and groups[-1]:
                        groups.append([])
                    groups[-1].append(cl)
                for gi, group in enumerate(groups):
                    # the box may continue on the next page (code_cont,
                    # stitched — always the LAST box): each segment's marks
                    # come from ITS OWN page's pills/links
                    segs_cl = [(page, group)]
                    if blk.get("code_cont") and gi == len(groups) - 1:
                        cont = blk["code_cont"]
                        segs_cl.append((oracle_pages[cont["page"] - 1], cont["lines"]))
                    styled = False
                    for pg_, cl_ in segs_cl:
                        _, probe_marks = block_text_and_marks({**blk, "lines": cl_}, pg_, chips)
                        if any(s.get("bold") for l in cl_ for _, _, s in l.get("segs", [])) \
                                or any(m[0] == "placeholder" for m in probe_marks):
                            # bold or green placeholders — fences can't hold either
                            styled = True
                    if styled:
                        raws = [_pre_html({**blk, "lines": cl_}, pg_, chips) for pg_, cl_ in segs_cl]
                        raw = raws[0]
                        for r in raws[1:]:
                            raw = raw[: -len("</pre>")] + "\n" + r[len("<pre>"):]
                        body = (body + "\n\n" if body else "") + raw
                    else:
                        raw = "\n".join(_code_raw(cl_) for _, cl_ in segs_cl)
                        body = (body + "\n\n" if body else "") + "```\n" + raw + "\n```"
            if blk.get("sub_box"):
                body = re.sub(r"(?m)^", "> ", body)   # set off inside its turn
            # same-bubble continuation (assemble's turn_cont, D42): splice
            # this body into the previous :::turn instead of opening a
            # second bubble for one physical box. Look back past block
            # separators; anything else between (a page marker) vetoes the
            # splice and the turn falls back to its own directive.
            j = len(out) - 1
            while j >= 0 and out[j] == "\n":
                j -= 1
            if (blk.get("turn_cont") and j >= 0
                    and out[j].startswith(":::turn{")
                    and out[j].endswith("\n:::\n")):
                # (a turn whose box opens with its sub-box has no text of its own)
                host = re.sub(r"(\A:::turn\{[^\n]*\})\n\n\Z", r"\1", out[j][: -len(":::\n")])
                out[j] = host + "\n" + body + "\n:::\n"
                del out[j + 1:]
            else:
                out.append(f':::turn{{role={role} label="{label}"}}\n{body}\n:::\n')
            if seams:
                # inline seam markers already cover the merged pages — the
                # tracker must not re-emit them after the bubble
                cur_page = max(cur_page, emitted_pg)
            if blk.get("code_lines") and blk.get("code_cont"):
                # marker after the box, never inside it (fence convention)
                marker_if_new(blk["code_cont"]["page"])
                emit_marker(False)
        elif t == "commentary":
            cuts = [0, *blk.get("breaks", []), len(blk["lines"])]
            paras = []
            for i0, i1 in zip(cuts, cuts[1:]):
                text, marks = block_text_and_marks({**blk, "lines": blk["lines"][i0:i1]}, page, chips)
                paras.append(_hyphen_join(_apply_marks(text, marks, escape_literals=True)).strip())
            out.append("\n\n".join(p for p in paras if p) + "\n")
        elif t in ("example", "code"):
            text, marks = block_text_and_marks(blk, page, chips)
            if t == "example":
                parts = []
                for l in blk["lines"]:
                    lb = {**blk, "lines": [l], "breaks": [], "page_break": None}
                    tt, mm = block_text_and_marks(lb, page, chips)
                    mm = [m for m in mm if m[0] != "code"]
                    parts.append((_hyphen_join(_apply_marks(tt, mm, escape_literals=True)).strip(),
                                  _mono_line(l)))
                body2, prev_mono = "", None
                for txt, mono in parts:
                    if not txt:
                        continue
                    if body2:
                        # consecutive MONO lines keep the PDF's line breaks
                        # (code-ish examples); prose lines flow normally
                        body2 += "\\\n" if (mono and prev_mono) else " "
                    body2 += txt
                    prev_mono = mono
                out.append(":::example\n" + body2 + "\n:::\n")
            else:
                _, probe = block_text_and_marks(blk, page, chips)
                if any(m[0] in ("bold", "placeholder") for m in probe):
                    out.append(_pre_html(blk, page, chips) + "\n")
                else:
                    # Google-Docs code boxes print their language chooser as
                    # a non-mono chrome line at the box top ('None',
                    # pp.191-193 D42) — that's the fence INFO STRING, not
                    # content (a reader copying the blocklist must not get a
                    # phantom 'None' pattern)
                    body_lines = blk["lines"]
                    lang = ""
                    # invisible marks don't count ('None' + U+200E, fable-5-2 p.259)
                    label = norm.INVISIBLES.sub("", body_lines[0]["text"]).strip() if body_lines else ""
                    if (body_lines and not _mono_line(body_lines[0])
                            and re.fullmatch(r"\w+", label)):
                        lang = label
                        body_lines = body_lines[1:]
                    raw = _code_raw(body_lines)
                    out.append(f"```{lang}\n" + (raw + "\n" if raw else "")
                               + "```\n")
        elif t == "table_html" and blk.get("in_turn"):
            j = max(i for i, o in enumerate(out) if o != "\n")
            out[j] = out[j][: -len(":::\n")] + "\n" + _table_lines(blk["html"]) + "\n:::\n"
            del out[j + 1:]
        elif t == "table_html":
            out.append(_table_lines(blk["html"]) + "\n")
            # a merged multi-page table carries embedded page markers: advance
            # the tracker so those pages don't re-emit duplicate markers later
            embedded = [int(n) for n in re.findall(r"<!-- p\.(\d+) -->", blk["html"])]
            if embedded:
                cur_page = max(cur_page, max(embedded))
        else:
            # never silently drop a block: emit its text so T1 catches issues
            text, marks = block_text_and_marks(blk, page, chips)
            if text.strip():
                out.append(f"<!-- UNHANDLED-BLOCK:{t} -->\n" + _hyphen_join(text).strip() + "\n")
        last_type = t
        last_in_item = blk.get("in_item") is not None
        prev_quote = blk.get("quote")
        if t != "item":
            last_lettered_indent = None

    close_transcript()

    def _fn_groups(lines):
        """A note that sets a NUMBERED/lettered list inside itself (gemini-4-
        argon fn 11 p.35: lead-in, '1.​TAC-1 …' … '4.​TAC-4 …', then a closing
        sentence back at the margin) breaks into its printed lines: each
        marker line opens a group, and the first line back at the note's
        left margin after the items opens the closing group. '●' lists keep
        their own _fn_def path."""
        is_item = [bool(LIST_MARKER.match(l["text"].lstrip()))
                   and l["text"].lstrip()[:1] not in BULLETS for l in lines]
        if sum(is_item) < 2:
            return None
        margin = min(l["bbox"][0] for l, it in zip(lines, is_item) if not it)
        groups, in_list = [], False
        for l, it in zip(lines, is_item):
            back = in_list and not it and l["bbox"][0] <= margin + 2
            if it or back or not groups:
                groups.append([l])
            else:
                groups[-1].append(l)
            in_list = (in_list or it) and not back
        return groups

    def _fn_body(fb):
        page = oracle_pages[fb["page"] - 1]
        groups = _fn_groups(fb["lines"]) if fb.get("lines") else None
        if groups:
            parts = []
            for g in groups:
                text, marks = block_text_and_marks({**fb, "lines": g}, page, chips)
                parts.append(_hyphen_join(_apply_marks(text, marks)).strip())
            body = "<br>".join(p for p in parts if p)
        elif fb.get("lines"):
            text, marks = block_text_and_marks(fb, page, chips)
            body = _hyphen_join(_apply_marks(text, marks)).strip()
        else:
            body = _hyphen_join(fb.get("text", "")).strip()
        # BARE-URL citation: the visible text IS the URL, so a mid-URL line
        # wrap leaves a space inside it ('…Compliance-Re port_Final…', fn53
        # p.119; owner-flagged). When the anchor squashes to its own href,
        # the href is the authority — reprint it. Footnote-scoped: all four
        # bare-URL links in this document are citations, and footnote text
        # is outside T1 (FN1 squashes whitespace), so no stream drifts.
        return _bare_urls(body)

    # document order: (page, cont-first, n); a "cont" block is the tail of the
    # PREVIOUS page's last footnote — merge it into that body (rendered with
    # its own page's facts so links/chips resolve)
    def _fn_struct(fb):
        """A note's PARAGRAPH and LIST blocks — [(kind, level, text)] — when
        it has paragraph structure: a paragraph gap, or text back at a lower
        indent after a list item (sabotage-risk-report-claude-opus-4-6 fn 1,
        risk-report-2026-02 fns 4/26/39: a rubric prompt, quoted passages,
        two lists under their own lead-ins). None for a flat note, which
        keeps its single-paragraph form."""
        lines = fb.get("lines") or []
        if not lines or _fn_groups(lines):
            return None
        page = oracle_pages[fb["page"] - 1]
        raw, prev, item_x0s, text_x0 = [], None, [], None
        right = max(l["bbox"][2] for l in lines)
        for l in lines:
            head = l["text"].lstrip()
            is_item = head[:1] in "●•◦○■▪"
            gap = l["bbox"][1] - prev["bbox"][3] if prev else 0
            h = prev["bbox"][3] - prev["bbox"][1] if prev else 10
            if is_item:
                if not item_x0s or l["bbox"][0] <= min(item_x0s) + 6:
                    level = 0
                else:
                    level = 1
                item_x0s.append(l["bbox"][0])
                body = [sg for _, _, sg in l["segs"][1:]
                        if norm.INVISIBLES.sub("", sg["text"]).strip()]
                text_x0 = body[0]["bbox"][0] if body else l["bbox"][0] + 18
                raw.append(["item", level, [l]])
            elif prev is None or gap > 0.5 * h:
                raw.append(["para", 0, [l]])
            # a typed NUMBERED line after a short one is a deliberate return
            # ('Provide a brief summary of:' | '1. What the environment's…',
            # sabotage-risk-report-claude-opus-4-6 fn 1 p.11)
            elif (re.match(r"\d{1,2}\.\s", head)
                  and prev["bbox"][2] < right - 40):
                raw.append(["para", 0, [l]])
            # so is a line ending in ':' that stops well short of the margin
            # ('Relevant language from our RSP:' above the quoted passage,
            # claude-fable-5-2 fn 1 p.14; owner-approved 2026-12-21)
            elif (norm.INVISIBLES.sub("", prev["text"]).rstrip().endswith(":")
                  and prev["bbox"][2] + (l["bbox"][2] - l["bbox"][0])
                  * len(head.split(" ")[0]) / max(1, len(head)) < right - 40):
                raw.append(["para", 0, [l]])
            elif raw[-1][0] == "item" and text_x0 is not None and l["bbox"][0] < text_x0 - 6:
                raw.append(["para", 0, [l]])
            else:
                raw[-1][2].append(l)
            prev = l
        structured = any(k == "para" for k, _, _ in raw[1:])
        if not structured:
            return None
        out_blocks = []
        for kind, level, g in raw:
            text, marks = block_text_and_marks({**fb, "lines": g}, page, chips)
            text = _bare_urls(_hyphen_join(_apply_marks(text, marks)).strip())
            if kind == "item":
                text = re.sub(r"^(\**)[●•◦○■▪​\s]+", r"\1", text)
            if text:
                out_blocks.append((kind, level, text))
        return out_blocks

    ordered = sorted(footnotes, key=lambda b: (
        b["page"], 0 if b["n"] == "cont" else 1,
        b["n"] if isinstance(b["n"], int) else 0))
    merged = []
    for fb in ordered:
        if fb["n"] == "cont" and merged:
            cs = _fn_struct(fb)
            n0, body0, st0 = merged[-1]
            if st0 is None and cs is None:
                merged[-1] = (n0, body0 + " " + _fn_body(fb), None)
            else:
                # the continuation's first paragraph carries on the note's
                # last block across the page break
                st = list(st0 or [("para", 0, body0)])
                cs = cs or [("para", 0, _fn_body(fb))]
                if cs[0][0] == "para":
                    k, lv, t = st[-1]
                    st[-1] = (k, lv, t + " " + cs[0][2])
                    cs = cs[1:]
                merged[-1] = (n0, body0 + " " + _fn_body(fb), st + cs)
        elif fb["n"] == "cont":
            sys.stderr.write(f"WARN: orphan footnote continuation on p.{fb['page']}\n")
            out.append("<!-- UNHANDLED-FOOTNOTE-CONT -->\n" + _fn_body(fb) + "\n\n")
        else:
            merged.append((fb["n"], _fn_body(fb), _fn_struct(fb)))
    # a definition directly under a raw-HTML block is swallowed by it (HTML
    # blocks end only at a blank line): aird-risk-update-2026-12 §6.3's
    # roadmap table closed the section and its fn 15 vanished
    tail = "".join(out[-3:])
    if (merged and re.search(r"</(?:table|pre|div)>\s*$", tail)
            and not tail.endswith("\n\n")):
        out.append("\n" if tail.endswith("\n") else "\n\n")
    for n, body, st in merged:
        out.append(_fn_struct_def(n, st) if st else _fn_def(n, body))
    return "".join(out), cur_page


def _bare_urls(body: str) -> str:
    """A bare-URL citation whose wrap left a space inside the visible URL
    reprints the href (the anchor squashes to its own href)."""
    def _bare(m):
        txt, url = m.group(1), m.group(2)
        sq = lambda s: re.sub(r"\s+", "", s)
        return f"[{url}]({url})" if sq(txt) == sq(url) else m.group(0)
    return re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", _bare, body)


def _fn_struct_def(n, blocks: list) -> str:
    """A note with paragraphs and lists: GFM continuation blocks, each
    indented four spaces under the definition and set off by a blank line
    (list items run together; a nested item steps four more)."""
    lines = [f"[^{n}]: {blocks[0][2]}"]
    prev = blocks[0][0]
    for kind, level, text in blocks[1:]:
        if kind == "para" or prev != "item":
            lines.append("")
        if kind == "item":
            lines.append("    " + "    " * level + "- " + text)
        else:
            lines.append("    " + text)
        prev = kind
    return "\n".join(lines) + "\n\n"


def _fn_def(n, body: str) -> str:
    """A footnote whose body carries '●' bullets is a list the PDF set inside
    the note (fn1 p.36): lead-in, then items. Emit a GFM footnote with a
    4-space-indented list (continuation lines belong to the note) instead of
    leaving the glyphs inline. Only fires with ≥2 bullets."""
    if "●" in body:
        parts = [p.strip() for p in body.split("●")]
        lead, items = parts[0].rstrip(), [p for p in parts[1:] if p]
        if len(items) >= 2:
            # 4-space continuation, NO blank line: the verifier's footnote-def
            # projection captures contiguous `\n    .*` continuations but stops
            # at a blank line (blank-tolerance was removed — it over-swallowed)
            lines = [f"[^{n}]: {lead}".rstrip()]
            lines += [f"    - {it}" for it in items]
            return "\n".join(lines) + "\n\n"
    return f"[^{n}]: {body}\n\n"
