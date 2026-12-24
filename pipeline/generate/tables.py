"""Docling table extraction with a persistent per-page cache (D14: docling is
the table-structure authority). Converts docling bottom-left bboxes to PyMuPDF
top-left, emits clean HTML for the v1 renderer + verifier.

    uv run --with docling --with pymupdf python pipeline/generate/tables.py 20 252 253
    (no args = all pages with v1 tables)
"""

import json
import re
from collections import Counter
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "verifier"))
import cardcfg  # noqa: E402
import norm  # noqa: E402

REPO = cardcfg.REPO
CARD = cardcfg.CARD
CACHE = cardcfg.TABLES_CACHE


def _load() -> dict:
    return json.loads(CACHE.read_text()) if CACHE.exists() else {}


def _strip_docling_extras(html: str) -> str:
    """Drop what docling attaches to a table that is not the table: an
    absorbed <caption> (D23: captions are our block, and they duplicated) and
    table FOOTNOTES after </table> as <div class="footnote"> (fable-5-2 p.207
    notes 10-11) — the page's own footnotes, emitted from the oracle like
    every other note."""
    html = re.sub(r"<caption>.*?</caption>", "", html, flags=re.S)
    end = html.rfind("</table>")
    return html[: end + len("</table>")] if end >= 0 else html


def get_tables(page_no: int, oracle_page: dict | None = None) -> list[dict]:
    """[{bbox:[x0,y0,x1,y1] top-left, html}] for a page (cached). Empty if
    uncached. Post-processing on load:
    - strip docling-absorbed <caption> (D23: captions are our block, never in
      the table box — also they duplicated);
    - repair column rotation against oracle span geometry (docling TableFormer
      cyclically mis-assigns columns on wide numeric tables, e.g. 4.4.2.A)."""
    out = []
    cache = _load()
    entries = cache.get(str(page_no), [])
    if (not entries and str(page_no) in cache and oracle_page is not None
            and not TAGGED_TABLES):
        # a REVIEWED table page where docling found nothing: a complete drawn
        # grid of 2+ columns is the table (aird-risk-update-2026-12 pp.47-48,
        # whole pages of one tall cell continuing a table from p.46)
        synth = _synthesize_ruled_table(oracle_page)
        if synth:
            entries = [synth]
    if TAGGED_TABLES and oracle_page is not None:
        entries = _reconcile_tag_tables(entries, oracle_page)
    if str(page_no) in cache and (oracle_page or {}).get("browser_print"):
        entries = _add_drawn_boxes(entries, oracle_page)
    if oracle_page is not None:
        entries = _add_side_by_side_boxes(entries, oracle_page)
    if (oracle_page or {}).get("browser_print"):
        entries = [_cells_as_drawn(t, oracle_page) for t in entries]
    if oracle_page is not None and not TAGGED_TABLES:
        # on a fully ruled table the drawn grid settles each cell's READING
        # ORDER where docling scrambled it (alignment-risk-update-claude-
        # mythos-preview Table 6.A pp.45-46: chip labels read mid-line, which
        # the restyler then split into extra cells)
        fixed = []
        for t in entries:
            if not t.get("from_grid"):
                synth = _synthesize_ruled_table(oracle_page, t["bbox"])
                if synth:
                    html, confirmed = _reorder_from_grid(t["html"], synth["html"])
                    if confirmed:
                        t = {**t, "html": html or t["html"], "grid_ordered": True}
                    elif _grid_adds_empty_cells(
                            t["html"], synth["html"],
                            "".join(_squash(sp["text"]) for sp in _table_spans(oracle_page, t["bbox"])
                                    if sp.get("zone") == "fnref")):
                        # docling dropped an EMPTY drawn column (aird-risk-
                        # update-2026-12 p.45: a page-long cut row whose
                        # tinted label cell is blank); the grid's shape lets
                        # the cross-page stitch see the continuation
                        t = {**t, "html": synth["html"], "grid_ordered": True}
            fixed.append(t)
        entries = fixed
    for t in entries:
        t = {**t, "html": _demote_data_th(t["html"])}
        t = {**t, "html": _promote_split_rowspan(t["html"])}
        if not t.get("as_drawn"):   # whose empty cells the page draws
            t = {**t, "html": _normalize_rowspan_subrows(t["html"])}
        t = {**t, "html": _dedup_cascaded_cells(t["html"], t["bbox"], oracle_page)}
        html = _strip_docling_extras(t["html"])
        if oracle_page is not None:
            # docling LOST source text in a ruled table whose drawn grid is
            # its own grid: every word goes back to the cell it sits in
            html = _reproject_ruled_on_deficit(html, t["bbox"], oracle_page)
            html = _pad_dropped_empty_cells(html, t["bbox"], oracle_page)
            # a docling row cut ABOVE its drawn rule goes back first, so the
            # fragment/continuation machinery never sees a false fragment
            html = _rehome_across_row_rules(html, t["bbox"], oracle_page)
            # split BEFORE rotation repair: a glued cell defeats x-matching,
            # leaving its row rotated; once split, the row becomes repairable
            html = _merge_fragment_rows(html, t["bbox"], oracle_page)
            html = _split_glued_cells(html, t["bbox"], oracle_page)
            html = _resplit_misjoined_cells(html, t["bbox"], oracle_page)
            html = _extend_truncated_cells(html, t["bbox"], oracle_page)
            # extension can cascade next-row content into a cell in dense
            # rule-less tables — the endswith-dedup undoes exactly that
            html = _dedup_cascaded_cells(html, t["bbox"], oracle_page)
            html = _fix_wrapped_header_cells(html, t["bbox"], oracle_page)
            # a grid rebuilt from the PDF's tags is exact: docling's column
            # rotation never applies (gemini-4-carbon p.61 — the rotation
            # rebuild re-segmented '98.9', drawn as per-glyph spans, into
            # five cells)
            # likewise a table whose every cell the drawn grid confirmed
            # (alignment-risk-update-claude-mythos-preview: the rotation
            # rebuild split Table 6.A's 'Moderate ▾ Likely lack of propensity'
            # by left edge, and p.32's 'Misaligned Model Organisms from
            # Treutlein 2026 (conversation)' at its link)
            if not (t.get("from_tags") or t.get("grid_ordered")):
                html = _repair_rotation(html, t["bbox"], oracle_page)
                synth = not TAGGED_TABLES and _synthesize_ruled_table(oracle_page, t["bbox"])
                if synth:
                    html = _rows_from_grid(html, synth["html"])
            # AFTER rotation: the pp.78/80 label-cell split (an extra cell
            # per row) is produced by the earlier repairs, not raw docling
            html = _merge_overflow_cells(html, t["bbox"], oracle_page)
            html = _restyle_cells(html, t["bbox"], oracle_page)
            html = _restore_cell_glyphs(html, t["bbox"], oracle_page)
            html = _bold_label_cells(html, t["bbox"], oracle_page)
            html = _split_cell_paragraphs(html, t["bbox"], oracle_page)
            html = _inject_fnrefs(html, t["bbox"], oracle_page)
            html = _inject_links(html, t["bbox"], oracle_page)
            if not t.get("as_drawn"):
                html = _normalize_rowspan_subrows(html)
            html = _cell_blank_lines(html, t["bbox"], oracle_page)
            html = _bullet_breaks(html)
            html = _demote_data_th(html)   # rebuilds can re-tag rows all-th
            # AFTER demotion: a white-text header sub-row reads as a mixed row
            # (empty leads + labels) and _demote_data_th would revert it
            html = _promote_white_text_headers(html, t["bbox"], oracle_page)
            html = _demote_regular_row_labels(html, t["bbox"], oracle_page)
            if CELL_RUN_RESTYLE:
                html = _restyle_cells_from_runs(html, t["bbox"], oracle_page)
            html = _demote_black_text_th(html, t["bbox"], oracle_page)
            html = _debold_th(html)
            if MERGE_BY_FILL:
                html = _merge_cells_by_fill(html, t["bbox"], oracle_page)
            html = _rowspan_unruled_empties(html, t["bbox"], oracle_page)
            html = _regrid_from_tags(html, t["bbox"], oracle_page)
            # AFTER _demote_black_text_th, whose dark-band premise is the
            # Anthropic family's: a LIGHT band's black-text header row
            # (Table 3.4's gray sub-header, p.44) would be demoted again
            if HEADER_BY_FILL:
                html = _promote_filled_header_rows(html, t["bbox"], oracle_page)
        # hyphen-wrap join in cells the rebuild didn't touch (short label cells
        # like 'Self- knowledge'): keep the hyphen, drop only the wrap space.
        # Both directions, same rules as the shared A1 (norm.join_wrap_hyphens)
        # so the oracle's text stream transforms identically for T1:
        # 'Self- knowledge' and 'national-security -relevant' (p.184) join;
        # suspended compounds ('well-resourced and -staffed') keep the space.
        html = re.sub(r"(\w)- (?!(?:and|or|to)\b)(?=[a-z])", r"\1-", html)
        # mirror direction, cells only: docling has no line info, so the
        # preceding token must itself be HYPHENATED for the space to read as
        # a wrap inside one compound ('national-security -relevant', p.184).
        # That test keeps 'sed -i' and 'and -staffed' — plain preceding
        # tokens — exactly as they are.
        html = re.sub(r"(\w+-\w+) (-[a-z])", r"\1\2", html)
        # a word too long for its column is cut between two letters
        # ('reasoning-independen' | 't commitment', opus-4-8 p.191)
        if oracle_page is not None:
            for head, tail in _cut_words(oracle_page, t["bbox"]):
                html = html.replace(f"{head} {tail} ", f"{head}{tail} ")
            # a name wrapped after its own hyphen ('MMMU-' | 'Pro',
            # claude-sonnet-4-6 p.15)
            for head, tail in zip(oracle_page["spans"], oracle_page["spans"][1:]):
                if norm.OPEN_COMPOUND.search(head["text"]) and norm.open_compound(
                        head["text"], tail["text"]):
                    a, b = (_INVISIBLE.sub("", x["text"]).strip() for x in (head, tail))
                    html = html.replace(f"{a} {b}", a + b)
            # and a space the PDF prints mid-line after a hyphen is its own,
            # not a wrap ('altitude- time-dilation', opus-4-8 p.180)
            for s in _table_spans(oracle_page, t["bbox"]):
                for m in re.finditer(r"\w+- [a-z]+", s["text"]):
                    tight = m.group().replace("- ", "-")
                    if m.group() not in html and html.count(tight) == 1:
                        html = html.replace(tight, m.group())
        # docling emits punctuation as its own run, so a link anchor is
        # joined to a following ',' / '.' / ')' by a space the PDF never has
        # ('More below .', p.115; 'actors , but', p.12 — six instances,
        # owner-flagged). Only after a LINK close, where the artifact lives.
        html = re.sub(r"(</a>(?:</[a-z]+>)*)\s+([,.;:)])", r"\1\2", html)
        # or after a footnote mark inside parentheses ('63.9 (70.0¹²)',
        # claude-opus-4-6 Table 2.18.A)
        html = re.sub(r"(</sup>(?:</[a-z]+>)*)\s+\)", r"\1)", html)
        # likewise an opening parenthesis set in its own run, when no run of
        # the table prints a space after one ('( 44% of interviews)',
        # claude-opus-4-7 p.225)
        if oracle_page is not None and not any(
                "( " in s["text"] for s in _table_spans(oracle_page, t["bbox"])):
            html = re.sub(r"\( (?=(?:<[bi]>)*\w)", "(", html)
        # a footnote superscript trailing a bold label sits OUTSIDE the bold
        # run only when the PDF sets it at regular weight (round 3 read that
        # as the rule; the regression sweep found the exceptions)
        if oracle_page is not None:
            html = _lift_regular_sups(html, t["bbox"], oracle_page)
        entry = {**t, "html": html}
        if TAGGED_TABLES and oracle_page is not None:
            entry["html"] = _breaks_from_tags(entry["html"], t["bbox"], oracle_page)
        # the tags NAME a row cut by a page break (the same TR on both
        # pages) in any tagged PDF, whatever the card's table knobs (aird-
        # risk-update-2026-12 pp.43→44: 'Moonshot R&D' continues on p.44
        # opening a new paragraph, 'Current ongoing projects:')
        if oracle_page is not None:
            ends = _tag_row_ends(t["bbox"], oracle_page, entry["html"])
            if ends:
                entry["tag_rows"] = ends
        out.append(entry)
    return out


def _add_side_by_side_boxes(entries: list, oracle_page: dict) -> list:
    """Two or more filled boxes standing side by side — in the PDF's tags one
    table row, one cell per box, an unfilled spacer cell between them — as
    that one-row table (the old and new CB-2 thresholds, claude-opus-4-8
    p.14). There are no rules to find it by, and read as page lines the two
    texts interleave."""
    out = list(entries)
    boxes = [b["bbox"] for b in oracle_page.get("boxes", []) if b["color"] != "#ffffff"]
    for t in _page_tags(oracle_page):
        rows = [r for r in t["rows"] if r["cells"]]
        tb = _tag_table_bbox(t)
        if len(rows) != 1 or not tb:
            continue
        cells = [c for c in rows[0]["cells"] if _tag_cell_sq(c)]
        held = []
        for c in cells:
            ls = [l for pa in c["paras"] for l in pa["lines"]]
            held.append(next((tuple(b) for b in boxes
                              if b[3] - b[1] < 600 and all(
                                  b[0] - 1 <= l[0] and l[2] <= b[2] + 8
                                  and b[1] - 1 <= l[1] and l[3] <= b[3] + 1 for l in ls)), None))
        if (len(cells) < 2 or None in held
                or any(b[0] - a[2] < 6 for a, b in zip(held, held[1:]))
                or any(e["bbox"][1] < tb[3] and tb[1] < e["bbox"][3] for e in out)):
            continue
        html = _html_from_tag_table({"rows": [{"cells": cells}]})
        out.append({"bbox": [min(b[0] for b in held), min(b[1] for b in held),
                             max(b[2] for b in held), max(b[3] for b in held)],
                    "html": html, "from_tags": True, "grid_ordered": True})
    return sorted(out, key=lambda e: e["bbox"][1])


def _cut_words(oracle_page: dict, bbox: list) -> list[tuple[str, str]]:
    """[(first line's last word, the letter that fell to the next line)]."""
    spans = [s for s in _table_spans(oracle_page, bbox) if s["text"].strip()]
    out = []
    for a in spans:
        for b in spans:
            if (abs(a["bbox"][0] - b["bbox"][0]) < 1.5
                    and 0 <= b["bbox"][1] - a["bbox"][3] + 2 < 6
                    and norm.cuts_word(a["text"], b["text"])):
                out.append((a["text"].split()[-1], b["text"][0]))
    return out


def _add_drawn_boxes(entries: list, oracle_page: dict) -> list:
    """A bordered ONE-column box docling skipped, as the one-column table the
    ordinary exporter's tags make of it (the CCL definition boxes, gemini-
    helium pp.16, 18): two vertical rules, closed by full-width horizontal
    rules at top and bottom, inner full-width rules cutting rows. Lines a
    paragraph gap apart are separate paragraphs."""
    import html as _h
    out = list(entries)
    vr = sorted(oracle_page.get("vrules", []), key=lambda r: r[0])
    for i, left in enumerate(vr):
        side = [r for r in vr[i + 1:] if abs(r[1] - left[1]) <= 2 and abs(r[3] - left[3]) <= 2]
        if len(side) != 1:      # one partner exactly: more rules are columns
            continue
        x0, x1, y0, y1 = left[0], side[0][0], left[1], left[3]
        if any(e["bbox"][1] < y1 and y0 < e["bbox"][3] for e in out):
            continue
        # a speech bubble with a border is speech (claude-opus-4-7 p.186)
        if any(b["color"] in SPEECH_FILLS and abs(b["bbox"][1] - y0) <= 3
               and abs(b["bbox"][3] - y1) <= 3 for b in oracle_page.get("boxes", [])):
            continue
        ys = sorted({r[1] for r in oracle_page.get("hrules", [])
                     if r[0] <= x0 + 2 and r[2] >= x1 - 2 and y0 - 2 <= r[1] <= y1 + 2})
        if len(ys) < 2 or ys[0] > y0 + 2 or ys[-1] < y1 - 2:
            continue
        rows = []
        for a, b in zip(ys, ys[1:]):
            lines = _line_lists(sorted(
                (s for s in _table_spans(oracle_page, [x0, a, x1, b])
                 if s["text"].strip() and s.get("zone") == "body"),
                key=lambda s: (s["bbox"][1], s["bbox"][0])))
            if not lines:
                continue
            paras, bottom = [], None
            for ln in lines:
                top = min(s["bbox"][1] for s in ln)
                height = max(s["bbox"][3] for s in ln) - top
                if bottom is None or top - bottom > 0.45 * height:
                    paras.append([])
                paras[-1].append("".join(s["text"] for s in ln).strip())
                bottom = max(s["bbox"][3] for s in ln)
            rows.append("<tr><td>" + "<br><br>".join(
                _h.escape(_join_wrapped(p), quote=False) for p in paras) + "</td></tr>")
        if rows:
            out.append({"bbox": [x0, ys[0], x1, ys[-1]],
                        "html": "<table><tbody>" + "".join(rows) + "</tbody></table>",
                        "grid_ordered": True})
    return sorted(out, key=lambda e: e["bbox"][1])


def _grid_adds_empty_cells(doc_html: str, grid_html: str, ref_digits: str = "") -> bool:
    """The drawn grid has the same rows as docling's table and more columns,
    every extra one EMPTY: per row, the grid's non-empty cells equal
    docling's cells character for character (folded, any order inside a
    cell)."""
    import html as _h
    if "colspan" in doc_html or "rowspan" in doc_html:
        return False
    rx = r"<t[hd][^>]*>(.*?)</t[hd]>"
    fold = lambda x: sorted(_cell_sq(_INVISIBLE.sub("", _h.unescape(re.sub(r"<[^>]+>", " ", x)))))
    d_rows = [re.findall(rx, r, re.S) for r in re.findall(r"<tr>.*?</tr>", doc_html, re.S)]
    g_rows = [re.findall(rx, r, re.S) for r in re.findall(r"<tr>.*?</tr>", grid_html, re.S)]
    if not d_rows or len(d_rows) != len(g_rows):
        return False
    from collections import Counter
    spare = Counter(ref_digits)   # footnote-ref digits docling baked into text
    wider = False
    for dc, gc in zip(d_rows, g_rows):
        filled = [c for c in gc if fold(c)]
        dk = [fold(c) for c in dc if fold(c)]
        gk = [fold(c) for c in filled]
        if len(gc) < len(dc) or len(dk) != len(gk):
            return False
        for a, b in zip(dk, gk):
            extra = Counter(a) - Counter(b)
            if Counter(b) - Counter(a) or extra - spare:
                return False
            spare -= extra
        wider = wider or len(gc) > len(dc)
    return wider


def _reorder_from_grid(doc_html: str, grid_html: str) -> tuple[str | None, bool]:
    """Docling's table with the drawn grid's shape (rows x columns, no merged
    cells) whose cells hold the RIGHT characters in the WRONG order — docling
    read a chip label into the middle of its line ('Likely lack of Moderate
    propensity' for 'Moderate ▾ Likely lack of propensity', alignment-risk-
    update-claude-mythos-preview Table 6.A). Those cells take the grid's
    reading order; docling's th/td structure and every other cell stay.
    Every cell must hold its drawn cell's characters: the grid then confirms
    docling's whole column assignment, so the column-rotation repair is
    skipped after it. Returns (reordered HTML or None, confirmed)."""
    import html as _h
    if "colspan" in doc_html or "rowspan" in doc_html:
        return None, False
    rx = r"<(t[hd])([^>]*)>(.*?)</t[hd]>"
    d_rows = re.findall(r"<tr>.*?</tr>", doc_html, re.S)
    g_rows = [re.findall(rx, r, re.S) for r in re.findall(r"<tr>.*?</tr>", grid_html, re.S)]
    if len(d_rows) != len(g_rows):
        return None, False
    fold = lambda x: _cell_sq(_INVISIBLE.sub("", _h.unescape(re.sub(r"<[^>]+>", " ", x))))
    d_cells = [re.findall(rx, dr, re.S) for dr in d_rows]
    if any(len(dc) != len(gr) for dc, gr in zip(d_cells, g_rows)):
        return None, False
    # text MOVED between ROWS of one column (aird-risk-update-2026-12 p.44:
    # docling put the cut row's last line 'significantly reduced.' into the
    # next row): every column holds the grid's characters, so each differing
    # cell takes the grid's. Text moved ACROSS columns is never re-homed —
    # wrapped header labels spill over grid lines (fable-5 p.53 header)
    ncols = len(g_rows[0]) if g_rows else 0
    moved = ncols > 0 and all(len(gr) == ncols for gr in g_rows) and all(
        sorted("".join(fold(dc[j][2]) for dc in d_cells))
        == sorted("".join(fold(gr[j][2]) for gr in g_rows))
        for j in range(ncols))
    out, changed, confirmed = [], False, True
    for dc, gr in zip(d_cells, g_rows):
        cells = []
        for (tg, a, c), (_, _, gc) in zip(dc, gr):
            fd, fg = fold(c), fold(gc)
            same_chars = sorted(fd) == sorted(fg)
            confirmed = confirmed and (same_chars or moved)
            if fd != fg and (same_chars or moved) and "<" not in c:
                # docling's text form: no invisibles, single spaces (the
                # in-cell list builder reads '● We are…', not '● \u200b We…')
                c, changed = re.sub(r"  +", " ", _INVISIBLE.sub("", gc)).strip(), True
            cells.append(f"<{tg}{a}>{c}</{tg}>")
        out.append("<tr>" + "".join(cells) + "</tr>")
    if not confirmed:
        return None, False
    if not changed:
        return None, True
    return "<table><tbody>" + "".join(out) + "</tbody></table>", True


def _rows_from_grid(doc_html: str, grid_html: str) -> str:
    """Docling read a body row's words into the wrong cells ('5 89%' | '(± 5%)'
    | 'Claude Mythos N/A', claude-sonnet-5 p.42): a row of plain cells holding
    exactly the characters of one drawn row, in other cells, takes the drawn
    cells, unless that empties one (rules drawn short: risk-report-2026-02
    p.106). Header rows stay docling's: a drawn row can hold two of them."""
    import html as _h
    fold = lambda x: sorted(_cell_sq(_INVISIBLE.sub("", _h.unescape(re.sub(r"<[^>]+>", " ", x)))))
    rx = r"<td>(.*?)</td>"
    drawn = [re.findall(rx, r, re.S) for r in re.findall(r"<tr>.*?</tr>", grid_html, re.S)]
    for row in re.findall(r"<tr>.*?</tr>", doc_html, re.S):
        cells = re.findall(rx, row, re.S)
        if "<th" in row or "span=" in row or "<" in "".join(cells):
            continue
        same = [g for g in drawn if len(g) == len(cells)
                and fold(" ".join(g)) == fold(" ".join(cells))]
        if (len(same) == 1 and doc_html.count(row) == 1
                and [fold(c) for c in same[0]] != [fold(c) for c in cells]
                and sum(not fold(c) for c in same[0]) == sum(not fold(c) for c in cells)):
            doc_html = doc_html.replace(row, "<tr>" + "".join(
                f"<td>{_INVISIBLE.sub('', c).strip()}</td>" for c in same[0]) + "</tr>")
    return doc_html


def _synthesize_ruled_table(oracle_page: dict, region: list | None = None) -> dict | None:
    """A table built from the drawn grid alone — of the whole page (a
    reviewed table page docling returned nothing for) or of one table's
    `region` (docling's rows came out ragged). Only an unambiguous grid
    qualifies: 3+ vertical rules that each span the whole region, horizontal
    rules at its top and bottom spanning its full width (inner full-width
    rules split rows), and every visible span of the region inside exactly
    one cell. A single-column box (two vertical rules) never qualifies."""
    import html as _h

    def _in(r):
        return (region is None
                or (region[0] - 4 <= min(r[0], r[2]) and max(r[0], r[2]) <= region[2] + 4
                    and region[1] - 4 <= min(r[1], r[3]) and max(r[1], r[3]) <= region[3] + 4))
    hr = [r for r in oracle_page.get("hrules", []) if _in(r)]
    vr = [r for r in oracle_page.get("vrules", []) if _in(r)]
    if len(vr) < 3 or len(hr) < 2:
        return None

    def merged(segs, pos, lo, hi):
        """{line position: merged [lo, hi] intervals} — Google Docs draws a
        cell border per cell, so one grid line is many collinear segments."""
        lines: dict = {}
        for r in sorted(segs, key=lambda r: (r[pos], r[lo])):
            key = next((k for k in lines if abs(k - r[pos]) <= 1.5), r[pos])
            ivs = lines.setdefault(key, [])
            a, b = sorted((r[lo], r[hi]))
            if ivs and a <= ivs[-1][1] + 2:
                ivs[-1][1] = max(ivs[-1][1], b)
            else:
                ivs.append([a, b])
        return lines

    vlines = merged(vr, 0, 1, 3)
    y0 = min(iv[0] for ivs in vlines.values() for iv in ivs)
    y1 = max(iv[1] for ivs in vlines.values() for iv in ivs)
    if y1 - y0 < 40:
        return None
    xs = sorted(x for x, ivs in vlines.items()
                if any(iv[0] <= y0 + 2 and iv[1] >= y1 - 2 for iv in ivs))
    if len(xs) < 3:
        return None
    x0, x1 = xs[0], xs[-1]
    hlines = merged(hr, 1, 0, 2)
    ys = sorted(y for y, ivs in hlines.items()
                if y0 - 2 <= y <= y1 + 2
                and any(iv[0] <= x0 + 2 and iv[1] >= x1 - 2 for iv in ivs))
    if len(ys) < 2 or ys[0] > y0 + 2 or ys[-1] < y1 - 2:
        return None
    bbox = [x0, ys[0], x1, ys[-1]]
    spans = [sp for sp in _table_spans(oracle_page, bbox)
             if _INVISIBLE.sub("", sp["text"]).strip() and sp.get("zone") != "fnref"]
    if not spans:
        return None
    cells: dict = {}
    for sp in spans:
        cx = (sp["bbox"][0] + sp["bbox"][2]) / 2
        cy = (sp["bbox"][1] + sp["bbox"][3]) / 2
        hit = [(ri, ci) for ri in range(len(ys) - 1) for ci in range(len(xs) - 1)
               if ys[ri] <= cy <= ys[ri + 1] and xs[ci] <= cx <= xs[ci + 1]]
        if len(hit) != 1:
            return None
        cells.setdefault(hit[0], []).append(sp)
    rows = []
    for ri in range(len(ys) - 1):
        rows.append("<tr>" + "".join(
            f"<td>{_h.escape(re.sub(r'  +', ' ', _spans_text(cells.get((ri, ci), []))), quote=False)}</td>"
            for ci in range(len(xs) - 1)) + "</tr>")
    return {"bbox": bbox, "html": "<table><tbody>" + "".join(rows) + "</tbody></table>",
            "from_grid": True}


def _letters(cell: str) -> str:
    import html as _h
    return "".join(sorted(_cell_sq(_INVISIBLE.sub("", _h.unescape(re.sub(r"<[^>]+>", " ", cell))))))


def _spanned_grid(oracle_page: dict, region: list, labels: set = frozenset()) -> str | None:
    """The table a browser print draws in `region`, merged cells included: a
    rule stops where a cell spans it. None unless every cell comes out a
    rectangle and every visible span sits in one. A first-column cell whose
    letters are in `labels` is a <th>."""
    import html as _h
    x0, y0, x1, y1 = region
    near = lambda r: (x0 - 4 <= r[0] and r[2] <= x1 + 4 and y0 - 4 <= r[1] and r[3] <= y1 + 4)

    def lines(rules, pos, lo, hi):
        out: dict = {}
        for r in sorted(filter(near, rules), key=lambda r: r[pos]):
            key = next((k for k in out if abs(k - r[pos]) <= 1.5), r[pos])
            out.setdefault(key, []).append((r[lo], r[hi]))
        return out

    vert = lines(oracle_page.get("vrules", []), 0, 1, 3)
    xs = sorted(vert)
    # an underlined value's rule ends inside its cell, a border on a column line
    hori = lines([r for r in oracle_page.get("hrules", [])
                  if all(min((abs(x - e) for x in xs), default=9) <= 2 for e in (r[0], r[2]))],
                 1, 0, 2)
    ys = sorted(hori)
    if len(xs) < 3 or len(ys) < 3:
        return None
    ncol, nrow = len(xs) - 1, len(ys) - 1
    drawn = lambda ivs, at: any(a - 1 <= at <= b + 1 for a, b in ivs)
    mid = lambda ps, i: (ps[i] + ps[i + 1]) / 2
    # outer edges on all four sides, or the region is not one ruled table
    if not (all(drawn(vert[x], mid(ys, r)) for x in (xs[0], xs[-1]) for r in range(nrow))
            and all(drawn(hori[y], mid(xs, c)) for y in (ys[0], ys[-1]) for c in range(ncol))):
        return None
    owner = {(r, c): (r, c) for r in range(nrow) for c in range(ncol)}
    for r in range(nrow):
        for c in range(ncol):
            for other, open_ in (
                    ((r, c + 1), c + 1 < ncol and not drawn(vert[xs[c + 1]], mid(ys, r))),
                    ((r + 1, c), r + 1 < nrow and not drawn(hori[ys[r + 1]], mid(xs, c)))):
                if open_:
                    a, b = sorted((owner[r, c], owner[other]))
                    owner = {k: a if v == b else v for k, v in owner.items()}
    cells: dict = {}
    for at, own in owner.items():
        cells.setdefault(own, []).append(at)
    for own, at in cells.items():
        rows, cols = {r for r, _ in at}, {c for _, c in at}
        if len(at) != len(rows) * len(cols) or own != (min(rows), min(cols)):
            return None
    words: dict = {}
    for sp in _table_spans(oracle_page, [xs[0], ys[0], xs[-1], ys[-1]]):
        if not _INVISIBLE.sub("", sp["text"]).strip():
            continue
        if sp.get("zone") == "fnref":   # set apart, as docling writes a mark
            sp = {**sp, "text": f" {sp['text'].strip()} "}
        cx, cy = (sp["bbox"][0] + sp["bbox"][2]) / 2, (sp["bbox"][1] + sp["bbox"][3]) / 2
        at = next(((r, c) for r in range(nrow) for c in range(ncol)
                   if ys[r] <= cy <= ys[r + 1] and xs[c] <= cx <= xs[c + 1]), None)
        if at is None:
            return None
        words.setdefault(owner[at], []).append(sp)
    out = []
    for r in range(nrow):
        row = ""
        for c in range(ncol):
            if owner[r, c] != (r, c):
                continue
            rows = len({a for a, _ in cells[r, c]})
            cols = len({b for _, b in cells[r, c]})
            attrs = "".join(f' {n}="{k}"' for n, k in (("colspan", cols), ("rowspan", rows)) if k > 1)
            text = re.sub(r"  +", " ", _spans_text(words.get((r, c), [])))
            tag = "th" if c == 0 and _letters(text) in labels else "td"
            row += f"<{tag}{attrs}>{_h.escape(text, quote=False)}</{tag}>"
        out.append(f"<tr>{row}</tr>")
    return "<table><tbody>" + "".join(out) + "</tbody></table>"


def _cells_as_drawn(t: dict, oracle_page: dict) -> dict:
    """Docling's cells do not hold the words of the drawn ones ('90.6 (64k)'
    and '90.3 (max)', ruled apart, in one cell; 'Average gap' in the last
    column and 'to English –' in the first: claude-sonnet-4-6 pp.29, 43), or
    its header has other empty cells (p.41, where they moved a model's name
    over the wrong column): take the drawn cells."""
    cells = lambda markup: re.findall(r"<(t[dh])[^>]*>(.*?)</t[dh]>", markup, re.S)
    ths = {_letters(c) for tag, c in cells(t["html"]) if tag == "th"}
    tds = {_letters(c) for tag, c in cells(t["html"]) if tag == "td"}
    drawn = _spanned_grid(oracle_page, t["bbox"], ths - tds - {""})
    if not drawn:
        return t
    words = lambda markup: sorted(filter(None, (_letters(c) for _, c in cells(markup))))
    # the header is as deep as its first cell
    deep = int((re.match(r'<table><tbody><tr><t[dh][^>]*rowspan="(\d+)"', drawn) or [0, 1])[1])
    blank = lambda markup, rows=None: sum(not _letters(c) for row in re.findall(
        r"<tr>.*?</tr>", markup, re.S)[:rows] for _, c in cells(row))
    ours, theirs = words(t["html"]), words(drawn)
    if sorted("".join(ours)) != sorted("".join(theirs)):
        return t
    if (ours == theirs and blank(t["html"], deep) == blank(drawn, deep)
            and blank(t["html"]) >= blank(drawn)):   # else a span crosses a rule (p.30)
        return t
    return {**t, "html": drawn, "grid_ordered": True, "as_drawn": True}


def _lift_regular_sups(html: str, bbox: list, oracle_page: dict) -> str:
    """A footnote marker trailing a bold label belongs outside the <b> only
    when the PDF sets the marker itself at regular weight. That is the common
    case but not the rule — the source carries the label's bold into the
    marker for 9 of this corpus's 205 in-table refs (fable pp.48/50, opus
    p.148, risk-report p.22 among them), so each marker is matched to its own
    oracle fnref span by digits and only lifted on that span's evidence. No
    span, or conflicting spans for one number: leave the markup alone."""
    weight: dict[str, list] = {}
    for s in _table_spans(oracle_page, bbox):
        if s.get("zone") == "fnref":
            weight.setdefault(s["text"].strip(), []).append(bool(s["bold"]))

    def repl(m):
        flags = weight.get(m.group(2))
        if not flags or any(flags):
            return m.group(0)
        return "</b>" + m.group(1)

    return re.sub(r"(<sup>(?:\[\^)?(\d+)\]?</sup>)</b>", repl, html)


def _header_text_hexes() -> set:
    """Hexes the card's manifest marks `table-header-text` (D16). Was
    hardcoded to #ffffff, so this card's CREAM header text (#faf9f5) never
    promoted a demoted header row back to <th> — Tables 1.2.A/B/C read as
    body rows while their twins on pp.13-14 read as headers (sweep round 3,
    3 majors)."""
    try:
        mtext = (cardcfg.CARD / "style-manifest.yaml").read_text()
    except OSError:
        return {"#ffffff"}
    m = re.search(r"^text_colors:\n((?:[ \t]+.*\n)+)", mtext, re.M)
    if not m:
        return {"#ffffff"}
    hexes = {mm.group(1) for mm in re.finditer(
        r'^  "(#[0-9a-f]{6})":\s*\{\s*role:\s*table-header-text', m.group(1), re.M)}
    return hexes or {"#ffffff"}


HEADER_TEXT = _header_text_hexes()


def _document_knob(name: str) -> bool:
    """A per-card `document:` grammar knob in the style manifest (D16)."""
    try:
        mtext = (cardcfg.CARD / "style-manifest.yaml").read_text()
    except OSError:
        return False
    return bool(re.search(rf"^\s*{re.escape(name)}:\s*true", mtext, re.M))


MERGE_BY_FILL = _document_knob("merge_cells_by_fill")
# per-card knob: EVERY in-cell line whose successor's first word would have
# fit is a deliberate return, not only bold→regular label boundaries
# (gemini-4-argon Figure 3.43's code lines and 'Environment: … / Model: …'
# stack, pp.154-155 — joined they read as one run-on paragraph)
CELL_FIT_BREAKS = _document_knob("cell_fit_breaks")


def _highlight_fills() -> dict:
    """{fill hex: span class} for the manifest's `highlight` fills — a tint
    the document gives MEANING (gemini-4-argon Figure 3.43 p.155: its caption
    points at the commands 'highlighted in orange'). Default class `hl`."""
    try:
        mtext = (cardcfg.CARD / "style-manifest.yaml").read_text()
    except OSError:
        return {}
    m = re.search(r"^fills:\n((?:[ \t]+.*\n)+)", mtext, re.M)
    if not m:
        return {}
    out = {}
    for mm in re.finditer(r'^  "(#[0-9a-f]{6})":\s*\{([^}]*)\}', m.group(1), re.M):
        if re.search(r"\brole:\s*highlight\b", mm.group(2)):
            cls = re.search(r"\bclass:\s*([\w-]+)", mm.group(2))
            out[mm.group(1)] = cls.group(1) if cls else "hl"
    return out


HIGHLIGHT_FILLS = _highlight_fills()


def _speech_fills() -> set:
    """Fill hexes of the manifest's speech and transcript boxes."""
    try:
        mtext = (cardcfg.CARD / "style-manifest.yaml").read_text()
    except OSError:
        return set()
    return set(re.findall(r'^  "(#[0-9a-f]{6})":\s*\{\s*role:\s*(?:turn-|transcript-)', mtext, re.M))


SPEECH_FILLS = _speech_fills()


def _chip_fills() -> set:
    """Pill fill hexes of the manifest's smart-chip vocabulary (`chips:`
    label → hex): a pill of one of these colours inside a table cell is a
    chip ('Moderate' / 'Weak' rating chips in alignment-risk-update-claude-
    mythos-preview Table 6.A; 'ASL-3' in risk-report-2026-02 pp.67-68)."""
    try:
        mtext = (cardcfg.CARD / "style-manifest.yaml").read_text()
    except OSError:
        return set()
    m = re.search(r"^chips:\n((?:  .+\n)+)", mtext, re.M)
    if not m:
        return set()
    return {mm.group(1) for mm in re.finditer(r':\s+"(#[0-9a-f]{6})"', m.group(1))}


CHIP_FILLS = _chip_fills()


def _header_fill_hexes() -> set:
    """Fills the manifest marks `table-header-fill` / `table-subheader-fill`."""
    try:
        mtext = (cardcfg.CARD / "style-manifest.yaml").read_text()
    except OSError:
        return set()
    m = re.search(r"^fills:\n((?:[ \t]+.*\n)+)", mtext, re.M)
    return {mm.group(1) for mm in re.finditer(
        r'^  "(#[0-9a-f]{6})":\s*\{\s*role:\s*table-(?:sub)?header-fill', m.group(1), re.M)} if m else set()


HEADER_FILLS = _header_fill_hexes()
# per-card knob: header rows from the drawn header BAND, not text colour
HEADER_BY_FILL = _document_knob("header_rows_by_fill")


# per-card knob: the PDF's TAGGED structure (oracle `tags`: Table → TR →
# TH/TD → P lines) is authority for (a) tables and rows docling missed —
# the bordered CCL definition boxes (pp.22, 34, 41, 64), Figure 3.38's
# spanning prompt row (p.147); (b) in-cell line structure — a P boundary is
# a paragraph break, a line ending in U+200B inside one P a soft return
# (Figure 3.43's code lines, p.155); (c) a row cut by a page break (the same
# TR index on both pages — Figure 3.43's 'STEPS 1–6', pp.154-155). Where the
# tags are silent (untagged marked content, p.93) the legacy path stands.
TAGGED_TABLES = _document_knob("tagged_tables")


def _page_tags(oracle_page: dict) -> list:
    """The page's tagged tables without lines in the FOOTNOTE zone: a note
    referenced from a table cell is nested in that cell's tag tree
    (gemini-4-carbon p.31 fn 2 printed as the header row's text). The zone
    starts at the page's first footnote-body span; a table never sits below
    its page's notes."""
    fn_top = min((s["bbox"][1] for s in oracle_page.get("spans", [])
                  if s.get("zone") == "fnbody"), default=None)
    tags = oracle_page.get("tags", [])
    if fn_top is None:
        return tags
    out = []
    for t in tags:
        rows = []
        for r in t["rows"]:
            cells = []
            for c in r["cells"]:
                paras = [{**pa, "lines": [l for l in pa["lines"] if l[1] < fn_top - 1]}
                         for pa in c["paras"]]
                cells.append({**c, "paras": [pa for pa in paras if pa["lines"]]})
            rows.append({**r, "cells": cells})
        out.append({**t, "rows": rows})
    return out


def _tag_table_lines(t: dict) -> list:
    return [l for r in t["rows"] for c in r["cells"] for pa in c["paras"] for l in pa["lines"]]


def _tag_table_bbox(t: dict) -> list | None:
    ls = _tag_table_lines(t)
    if not ls:
        return None
    return [min(l[0] for l in ls), min(l[1] for l in ls), max(l[2] for l in ls), max(l[3] for l in ls)]


def _tag_cell_sq(cell: dict) -> str:
    return _squash(_INVISIBLE.sub("", "".join(l[4] for pa in cell["paras"] for l in pa["lines"])))


def _fitting_return(a: list, b: list, right: float) -> bool:
    """A return typed only to make a phrase fit its column ('Gemini' / 'Neon',
    gemini-helium Table 5.1): not a break (owner, D81; `cellstruct._separate`)."""
    from cellstruct import _separate
    before, after = (_INVISIBLE.sub("", l[4]).strip() for l in (a, b))
    word = after.split(" ")[0]
    width = (b[2] - b[0]) * (len(word) + 1) / max(1, len(after))
    return not _separate(before, after, a[2] + width <= right)


def _tag_cell_breaks(cell: dict) -> dict:
    """{visible-char ordinal: break} for a tag cell: '<br>' before each later
    P (or '<br><br>' across a paragraph GAP) and after a line ending in
    U+200B inside one P (a soft return). Ordinals count non-space,
    non-invisible characters, as the cell walkers do."""
    breaks, k = {}, 0
    heights = sorted(l[3] - l[1] for pa in cell["paras"] for l in pa["lines"])
    # the cell's MEDIAN line height is the yardstick: a superscript inflates
    # its own line's box (fn 14 in the p.41 definition box)
    lh = heights[len(heights) // 2] if heights else 12.0
    right = max((l[2] for pa in cell["paras"] for l in pa["lines"]), default=0)
    prev_bottom = None
    for pi, pa in enumerate(cell["paras"]):
        for li, (x0, y0, x1, y1, text) in enumerate(pa["lines"]):
            if k and li == 0 and pi:
                gap = y0 - prev_bottom
                breaks[k] = "<br><br>" if gap > 0.45 * lh else "<br>"
            elif (k and li and pa["lines"][li - 1][4].rstrip(" ").endswith("\u200b")
                  and not _fitting_return(pa["lines"][li - 1], pa["lines"][li], right)):
                breaks[k] = "<br>"
            k += sum(1 for ch in _INVISIBLE.sub("", text) if not ch.isspace())
            prev_bottom = y1
    return breaks


def _tag_cell_html(cell: dict) -> str:
    """Plain cell HTML from a tag cell: its lines joined (wraps by the wrap
    rule), with the tag breaks."""
    import html as _h
    parts, prev_soft = [], False
    for pi, pa in enumerate(cell["paras"]):
        for li, l in enumerate(pa["lines"]):
            text = _INVISIBLE.sub("", l[4]).strip()
            if not text:
                continue
            if parts and (li == 0 or prev_soft):
                parts.append(None)   # break marker
            parts.append(text)
            prev_soft = l[4].rstrip(" ").endswith("\u200b")
    out, chunk = [], []
    for part in parts + [None]:
        if part is None:
            if chunk:
                out.append(_h.escape(_join_wrapped(chunk), quote=False))
            chunk = []
        else:
            chunk.append(part)
    return "<br>".join(out)


def _html_from_tag_table(t: dict) -> str | None:
    """A simple grid from a tag table: every row has the table's full cell
    count, or one cell spanning all columns. Anything else (row spans) is
    left to docling."""
    rows = [r for r in t["rows"] if r["cells"]]
    if not rows:
        return None
    n = max(len(r["cells"]) for r in rows)
    out = []
    for r in rows:
        cells = r["cells"]
        if len(cells) not in (1, n):
            return None
        span = f' colspan="{n}"' if len(cells) == 1 and n > 1 else ""
        out.append("<tr>" + "".join(f"<td{span}>{_tag_cell_html(c)}</td>" for c in cells) + "</tr>")
    return "<table><tbody>" + "".join(out) + "</tbody></table>"


def _docling_split_rows(html: str, t: dict) -> bool:
    """Docling's grid has MORE rows than a full-width tag grid with the same
    column count (every tag row holds every column)."""
    rows = [r for r in t["rows"] if r["cells"]]
    if not rows:
        return False
    n = max(len(r["cells"]) for r in rows)
    if any(len(r["cells"]) != n for r in rows):
        return False
    html = _strip_docling_extras(html)   # an absorbed caption is not cell text
    doc_rows = re.findall(r"<tr>.*?</tr>", html, re.S)
    doc_cols = max((len(re.findall(r"<t[hd][ >]", r)) for r in doc_rows), default=0)
    if doc_cols != n or len(doc_rows) <= len(rows):
        return False
    # ...and the tags spell ALL of docling's text: a cut row's continuation
    # can be untagged (gemini-4-argon p.185 'requested document was missing'),
    # and then docling's extra row is that content, not a split
    from collections import Counter as _C
    doc_chars = _C(_cell_sq(re.sub(r"<[^>]+>", "", html)))
    tag_chars = _C("".join(_tag_cell_sq(c) for r in rows for c in r["cells"]))
    return not (doc_chars - tag_chars)


def _reconcile_tag_tables(entries: list, oracle_page: dict) -> list:
    """Add a table docling never saw, or replace one that covers under 60%
    of its tagged table's height (it lost rows), with the tag-built grid."""
    out = list(entries)
    for t in _page_tags(oracle_page):
        tb = _tag_table_bbox(t)
        if not tb or tb[3] - tb[1] < 8:
            continue
        cover = [max(0.0, min(tb[3], e["bbox"][3]) - max(tb[1], e["bbox"][1])) / (tb[3] - tb[1])
                 for e in out]
        best = max(range(len(out)), key=lambda i: cover[i]) if out else None
        html = _html_from_tag_table(t)
        if best is not None and cover[best] >= 0.6:
            # docling covers the table but SPLIT its rows: more rows than the
            # tags over the same columns (gemini-4-carbon p.61 — each cell's
            # second line '(59.5)' became a row of its own, and the repairs
            # then shredded '98.9' into characters). A full tag grid wins.
            if html is None or not _docling_split_rows(out[best]["html"], t):
                continue
            out[best] = {"bbox": out[best]["bbox"], "html": html, "from_tags": True}
            continue
        if html is None:
            continue
        bbox = [tb[0] - 4, tb[1] - 4, tb[2] + 4, tb[3] + 4]
        if best is not None and cover[best] > 0:
            eb = out[best]["bbox"]
            bbox = [min(bbox[0], eb[0]), min(bbox[1], eb[1]), max(bbox[2], eb[2]), max(bbox[3], eb[3])]
            out[best] = {"bbox": bbox, "html": html, "from_tags": True}
        else:
            out.append({"bbox": bbox, "html": html, "from_tags": True})
    return sorted(out, key=lambda e: e["bbox"][1])


def _regrid_from_tags(html: str, bbox: list, oracle_page: dict) -> str:
    """The row and column spans the PDF's tags record (`taggrid`), for the
    one tagged table this table covers."""
    import taggrid
    here = []
    for t in _page_tags(oracle_page):
        tb = _tag_table_bbox(t)
        if tb and min(tb[3], bbox[3]) - max(tb[1], bbox[1]) > \
                0.6 * min(tb[3] - tb[1], bbox[3] - bbox[1]):
            here.append(t)
    return taggrid.regrid(html, here[0], bbox) if len(here) == 1 else html


def _breaks_from_tags(html: str, bbox: list, oracle_page: dict) -> str:
    """Rebuild each tag-located cell's line breaks from the tags: existing
    <br> and <p> boundaries are dropped and the tag breaks inserted (before
    any opening inline tag, so a highlight or bold run never starts with a
    break). Cells holding list markup or bullets, and cells no single tag
    cell spells, are left alone."""
    import html as _h
    tag_cells = [c for t in _page_tags(oracle_page) for r in t["rows"] for c in r["cells"]]
    by_sq: dict = {}
    for c in tag_cells:
        by_sq.setdefault(_tag_cell_sq(c), []).append(c)

    def rebuild(m):
        tg, attrs, c = m.groups()
        if "<li" in c or "<ul" in c or "●" in c:
            return m.group(0)
        plain = _h.unescape(re.sub(r"\[\^\d+\]", "", re.sub(r"<[^>]+>", "", c)))
        sq = _squash(_INVISIBLE.sub("", plain))
        hits = by_sq.get(sq, [])
        maps = {tuple(sorted(_tag_cell_breaks(h).items())) for h in hits}
        # repeated cells ('9.1% (5/55)' twice, Table 3.4) are fine when every
        # copy has the same structure
        if not sq or not hits or len(maps) != 1:
            return m.group(0)
        breaks = dict(next(iter(maps)))
        toks = re.findall(r"<[^>]+>|&[a-zA-Z0-9#]{1,8};|\[\^\d+\]|.", c, re.S)
        out, k, held, pending_ws = [], 0, [], ""
        for t in toks:
            if re.fullmatch(r"</?p>|<br\s*/?>", t):
                pending_ws = pending_ws or " "
                continue
            if t.startswith("<") and not t.startswith("</"):
                held.append(t)      # opening tag: emitted with the next char
                continue
            if t.startswith("</") or t.startswith("[^"):
                out.append("".join(held) + t)
                held = []
                continue
            vis = _h.unescape(t)
            if vis.isspace() or vis in _INVIS:
                pending_ws = pending_ws or t
                continue
            if k in breaks and k:
                out.append(breaks[k])
                pending_ws = ""
            elif pending_ws and out:
                out.append(" ")
            pending_ws = ""
            out.append("".join(held) + t)
            held = []
            k += 1
        out.append("".join(held))
        return f"<{tg}{attrs}>{''.join(out).strip()}</{tg}>"

    return re.sub(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", rebuild, html, flags=re.S)


def _tag_row_ends(bbox: list, oracle_page: dict, html: str = "") -> dict | None:
    """Tag identity of a table fragment's first and last rows: the tag
    table it overlaps, and each end row's TR index with every cell's first /
    last P index (a continuation cell opening on the SAME P flows on). A
    first-row cell whose HTML text does not START with its first tagged P
    opens on untagged text (pp.89/93 carry continuation lines outside the
    structure tree): its index is unknown (None), so the seam heuristic
    decides that cell."""
    first_html = re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>",
                            (re.findall(r"<tr>.*?</tr>", html, re.S) or [""])[0], re.S)
    for t in _page_tags(oracle_page):
        tb = _tag_table_bbox(t)
        if not tb or min(tb[3], bbox[3]) - max(tb[1], bbox[1]) <= 0:
            continue
        rows = [r for r in t["rows"] if r["cells"] and any(c["paras"] for c in r["cells"])]
        if not rows:
            continue
        first, last = rows[0], rows[-1]

        def opens_on(ci, c):
            if not c["paras"] or ci >= len(first_html):
                return None
            head = _squash(_INVISIBLE.sub("", c["paras"][0]["lines"][0][4]))
            return c["paras"][0]["i"] if head and _cell_sq(first_html[ci]).startswith(head) else None

        lead = len(first_html) - len(first["cells"])
        first_ix = [opens_on(ci + max(lead, 0), c) for ci, c in enumerate(first["cells"])]
        return {"table": t["table"],
                "first": [first["tr"], first_ix],
                "last": [last["tr"], [c["paras"][-1]["i"] if c["paras"] else None for c in last["cells"]]]}
    return None


# per-card knob: rebuild each locatable cell's BOLD extents and paragraph
# breaks from its own span run (the row-band restyle cannot segment tall or
# page-cut cells: Table 3.5's 'Uncertainties & verification:' labels lost
# their bold, Table 3.6 grew a bold 'capability' from a neighbour cell)
CELL_RUN_RESTYLE = _document_knob("cell_run_restyle")


def _restyle_cells_from_runs(html: str, bbox: list, oracle_page: dict) -> str:
    """For every cell whose visible text is ONE consecutive span run, the
    run is the authority for (a) which characters are bold and (b) where a
    paragraph gap (> 0.45 line height) separates two of its lines. Existing
    <b> tags are rebuilt from the spans (never straddling another tag);
    a missing break at a paragraph gap becomes <br>. Cells that cannot be
    located exactly, or whose character count disagrees, are untouched."""
    import html as _h
    cols = _x_columns(oracle_page, bbox)
    spans_all = [s for s in _table_spans(oracle_page, bbox)
                 if s["text"].strip() and s.get("color") not in HEADER_TEXT]
    bold_share = sum(1 for s in spans_all if s.get("bold")) / max(1, len(spans_all))
    if bold_share >= 0.9:
        return html

    def restyle(m):
        tg, attrs, c = m.groups()
        # bulleted cells are the list builder's: it splits them at their
        # breaks (aird-risk-update-2026-12 Table 5.A p.30 lost its blank
        # lines here once the ruled column edges let the run match)
        if "<p>" in c or "<li>" in c or any(g in c for g in "●•◦▪‣○■□"):
            return m.group(0)
        plain = _h.unescape(re.sub(r"\[\^\d+\]", "", re.sub(r"<[^>]+>", "", c)))
        sq = _squash(_INVISIBLE.sub("", plain))
        run = _unique_col_run(sq, cols) if len(sq) >= 2 else None
        if not run:
            return m.group(0)
        flags, starts = [], set()
        lines = _line_lists(run)
        for li, ln in enumerate(lines):
            if li:
                prev = lines[li - 1]
                gap = min(sp["bbox"][1] for sp in ln) - max(sp["bbox"][3] for sp in prev)
                lh = max(sp["bbox"][3] for sp in prev) - min(sp["bbox"][1] for sp in prev)
                if gap > 0.45 * lh:
                    starts.add(len(flags))
            for sp in ln:
                for ch in _INVISIBLE.sub("", sp["text"]):
                    if not ch.isspace():
                        flags.append(bool(sp.get("bold")))
        toks = re.findall(r"<[^>]+>|&[a-zA-Z0-9#]{1,8};|\[\^\d+\]|.", c, re.S)
        n_vis = sum(1 for t in toks if not t.startswith(("<", "[^"))
                    and not _h.unescape(t).isspace() and _h.unescape(t) not in _INVIS)
        if n_vis != len(flags):
            return m.group(0)
        # a BLANK line ('<br><br>') where the run shows no paragraph gap is
        # a misaligned break (Table 3.6 p.92 'on capability<br><br>benchmarks',
        # a neighbour cell's geometry): it reads as one wrapped run
        drop = set()
        vis_ix, k2 = {}, 0
        for i, t in enumerate(toks):
            if not t.startswith(("<", "[^")) and not _h.unescape(t).isspace() \
                    and _h.unescape(t) not in _INVIS:
                vis_ix[i] = k2
                k2 += 1
        for i, t in enumerate(toks):
            if re.fullmatch(r"<br\s*/?>", t):
                j = i + 1
                while j < len(toks) and _h.unescape(toks[j]).isspace():
                    j += 1
                if j < len(toks) and re.fullmatch(r"<br\s*/?>", toks[j]):
                    nxt = next((vis_ix[q] for q in range(j + 1, len(toks)) if q in vis_ix), None)
                    if nxt is not None and nxt not in starts:
                        drop.update({i, j})
        out, k, bold_open, pending_space = [], 0, False, ""
        for i, t in enumerate(toks):
            if i in drop:
                if not pending_space:
                    pending_space = " "
                continue
            if re.fullmatch(r"</?b>", t):
                continue
            if t.startswith("<") or t.startswith("[^"):
                if bold_open:
                    out.append("</b>")
                    bold_open = False
                out.append(pending_space + t)
                pending_space = ""
                continue
            vis = _h.unescape(t)
            if vis.isspace() or vis in _INVIS:
                pending_space += t
                continue
            if (k in starts and TAGGED_TABLES
                    and re.search(r"(?<!<br>)<br>\s*$", "".join(out) + pending_space)):
                out.append("<br>")   # an earlier single break at a GAP → blank line
            # a break already there may sit behind an opening inline tag
            # ('<br><br><i>On catalog…', aird-risk-update-2026-12 p.27)
            if k in starts and not re.search(
                    r"<br\s*/?>\s*(?:<(?:i|u|small|span|a)\b[^>]*>\s*)*$",
                    "".join(out) + pending_space):
                if bold_open:
                    out.append("</b>")
                    bold_open = False
                # a paragraph GAP: a blank line where the tag breaks would
                # draw one (same > 0.45 line-height rule), else a line break
                out.append("<br><br>" if TAGGED_TABLES else "<br>")
                pending_space = ""
            if flags[k] != bold_open:
                out.append("</b>" if bold_open else "")
                out.append(pending_space)
                pending_space = ""
                if flags[k]:
                    out.append("<b>")
                bold_open = flags[k]
            out.append(pending_space + t)
            pending_space = ""
            k += 1
        if bold_open:
            out.append("</b>")
        out.append(pending_space)
        return f"<{tg}{attrs}>{''.join(out)}</{tg}>"

    return re.sub(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", restyle, html, flags=re.S)


def _demote_regular_row_labels(html: str, bbox: list, oracle_page: dict) -> str:
    """A ROW-LABEL <th> in a data row (docling's row header) renders bold by
    browser default; where the PDF sets the label in REGULAR weight
    (gemini-4-argon Table 5.1 p.178, Table 5.4 p.194 — five bold labels, two
    regular, all regular in the PDF) it is a <td>. Only cells whose every
    span is located, non-bold, off any header band and not header-coloured."""
    cols = _x_columns(oracle_page, bbox)
    fills = [f["bbox"] for f in oracle_page.get("fills", []) if f.get("color") in HEADER_FILLS]

    def regular_label(c):
        run = _unique_col_run(_cell_sq(c), cols) if _cell_sq(c) else None
        if not run:
            return False
        for s in run:
            cx, cy = (s["bbox"][0] + s["bbox"][2]) / 2, (s["bbox"][1] + s["bbox"][3]) / 2
            if (s.get("bold") or s.get("color") in HEADER_TEXT
                    or any(f[0] - 1 <= cx <= f[2] + 1 and f[1] - 1 <= cy <= f[3] + 1
                           for f in fills)):
                return False
        return True

    out = html
    for r in re.findall(r"<tr>.*?</tr>", html, re.S):
        if "<td" not in r or "<th" not in r:
            continue
        cells = re.findall(r"<(t[dh])([^>]*)>(.*?)</t[hd]>", r, re.S)
        if not any(tg == "th" and regular_label(c) for tg, _, c in cells):
            continue
        fixed = "<tr>" + "".join(
            f"<td{a}>{c}</td>" if tg == "th" and regular_label(c) else f"<{tg}{a}>{c}</{tg}>"
            for tg, a, c in cells) + "</tr>"
        out = out.replace(r, fixed, 1)
    return out


def _promote_filled_header_rows(html: str, bbox: list, oracle_page: dict) -> str:
    """The table's LEADING rows whose every text span sits on a header-band
    fill are header rows (gemini-4-argon Table 3.4 p.44: a light-blue band
    with mostly BLACK text, then a gray sub-header band — the text-colour
    promotion cannot see them). Stops at the first row off the band."""
    fills = [f["bbox"] for f in oracle_page.get("fills", []) if f.get("color") in HEADER_FILLS]
    if not fills:
        return html
    # a bordered one-column box has no header: the tint is the box's own
    # (gemini-4-hydrogen's CCL definitions, pp.14 and 16, whole paragraphs
    # that rendered in the header's small capitals)
    if all(len(re.findall(r"<t[hd][ >]", r)) == 1 for r in re.findall(r"<tr>.*?</tr>", html, re.S)):
        return html
    cols = _x_columns(oracle_page, bbox)

    def on_band(s):
        cx, cy = (s["bbox"][0] + s["bbox"][2]) / 2, (s["bbox"][1] + s["bbox"][3]) / 2
        return any(f[0] - 1 <= cx <= f[2] + 1 and f[1] - 1 <= cy <= f[3] + 1 for f in fills)

    def _runs(cell):
        # the columns hold no footnote marks ('Other models¹⁰',
        # claude-opus-4-6 Table 2.18.A)
        return (_col_runs(_cell_sq(cell), cols)
                or _col_runs(_cell_sq(re.sub(r"<sup>\[\^\d+\]</sup>", "", cell)), cols))

    out = html
    for r in re.findall(r"<tr>.*?</tr>", html, re.S):
        cells = re.findall(r"<(t[dh])([^>]*)>(.*?)</t[hd]>", r, re.S)
        # a repeated label ('Direct request' under both model groups) has
        # several runs: the row is on the band when EVERY run of every cell is
        cand = [_runs(c) for _, _, c in cells if _cell_sq(c)]
        if not cand or any(not runs or not all(on_band(s) for run in runs for s in run)
                           for runs in cand):
            break
        fixed = "<tr>" + "".join(
            f"<th{a}>{c}</th>" if tg == "td" and _cell_sq(c) else f"<{tg}{a}>{c}</{tg}>"
            for tg, a, c in cells) + "</tr>"
        out = out.replace(r, _debold_th(fixed), 1)   # the site sets a header's weight
    return out


def _header_blobs(hdr_spans: list) -> list:
    """Header-colored text concatenated per COLUMN (x0 clusters, top-down).
    A header cell's text often arrives as several spans, and reading order
    interleaves the columns of a multi-column header row — so containment is
    tested per column, never against one global stream. A CENTRED header
    cell's lines share a centre, not a left edge ('Other' / 'models' start
    3.2pt apart, opus-5.5 p.174)."""
    cols: dict = {}
    for s in hdr_spans:
        x0, cx = s["bbox"][0], (s["bbox"][0] + s["bbox"][2]) / 2
        k = next((k for k in cols if len(k) == 2
                  and (abs(k[0] - x0) <= 3 or abs(k[1] - cx) <= 3)),
                 (x0, cx))
        cols.setdefault(k, []).append(s)
        # and by the left edge alone: a group label centred over the column's
        # first line would take that line from its cell ('Other models' over
        # 'GPT-5.4' | 'Pro', claude-opus-4-7 p.191)
        k = next((k for k in cols if len(k) == 1 and abs(k[0] - x0) <= 3), (x0,))
        cols.setdefault(k, []).append(s)
    blobs = []
    for mem in cols.values():
        mem.sort(key=lambda s: s["bbox"][1])
        blob = "".join(_squash(s["text"]) for s in mem)
        if blob:
            blobs.append(blob)
    return blobs


def _joins_next(s, nxt) -> bool:
    """A letter set in a fallback font at the head of a word ('τ' before
    '²-bench', claude-opus-4-6 Table 2.3.A) is part of that word."""
    a, b = s["bbox"], nxt["bbox"]
    return (len(s["text"]) == 1 and s["text"].isalpha() and s.get("font") != nxt.get("font")
            and s.get("zone") == nxt.get("zone") and s.get("bold") == nxt.get("bold")
            and s.get("color") == nxt.get("color") and not nxt["text"][:1].isspace()
            and abs(b[0] - a[2]) <= 0.3 and b[1] < a[1] and a[3] < b[3])


def _table_spans(oracle_page, bbox):
    spans, head = oracle_page["spans"], None
    for s, nxt in zip(spans, [*spans[1:], None]):
        if head is not None:
            s = {**s, "text": head["text"] + s["text"],
                 "bbox": [head["bbox"][0], *s["bbox"][1:]]}
            head = None
        elif nxt is not None and _joins_next(s, nxt):
            head = s
            continue
        sb = s["bbox"]
        if (bbox[0] - 3 <= sb[0] and sb[2] <= bbox[2] + 3
                and bbox[1] - 3 <= sb[1] and sb[3] <= bbox[3] + 3):
            # a cell's line end needs no mark of whose its hyphen is (pdftext)
            yield ({**s, "text": s["text"][:-1]}
                   if s["text"].endswith(("-\u200b", "/\u200b")) and len(s["text"]) > 2 else s)


def _split_cells(row: str) -> list[str]:
    return re.findall(r"<t[hd][^>]*>.*?</t[hd]>", row, re.S)


def _reading_seq(spans: list) -> list:
    """Table spans in READING order (visual rows top-to-bottom, then x).
    x0-column chains can't reconstruct cells whose lines hold several spans
    ('**Non-novel …production.** AI systems …' continues on the same line at
    a new x0, risk-report p.155; 'See the' + linked 'Claude Opus 5 System
    Card', p.183) — a consecutive run of the reading sequence can."""
    return sorted((s for s in spans),
                  key=lambda s: (round((s["bbox"][1] + s["bbox"][3]) / 8), s["bbox"][0]))


def _column_regions(spans: list, vrules: list | None = None) -> list:
    """Per-COLUMN reading sequences: spans bucketed by the column-edge
    intervals (x0 clusters with ≥3 members), reading order inside each
    bucket. A TALL cell whose lines mix x0s (a bold lead ending mid-line,
    a link mid-sentence) is consecutive here but in neither an x0 chain
    (mid-line x0s split it) nor the global reading order (other columns'
    spans interleave row-wise)."""
    cl: dict[float, list] = {}
    for s in spans:
        k = next((k for k in cl if abs(k - s["bbox"][0]) <= 2), s["bbox"][0])
        cl.setdefault(k, []).append(s)

    def _mid_line(mem):
        # an "edge" whose every span directly continues another span on its
        # own line (p.183: three aligned 'Claude ' spans after 'See the ')
        # is an intra-cell wrap position, not a column start — keeping it
        # would sever the cell's span run
        for s in mem:
            sb = s["bbox"]
            # a true wrap position abuts its predecessor within a space
            # width (~6pt); column gutters are wider (p.113's two-column
            # table was swallowed whole by a 40pt window)
            if not any(o is not s
                       and sb[0] - 6 <= o["bbox"][2] <= sb[0] + 2
                       and min(o["bbox"][3], sb[3]) - max(o["bbox"][1], sb[1]) > 2
                       for o in spans):
                return False
        return True

    edges = sorted(k for k, mem in cl.items() if len(mem) >= 3 and not _mid_line(mem))
    # in a RULED table a column starts just right of a drawn vertical rule;
    # an x0 cluster elsewhere is an indent inside a cell (bullet text in the
    # aird-risk-update-2026-12 roadmap cells, x 216 inside the column at 196)
    if vrules:
        ruled = [k for k in edges if any(0 <= k - v <= 15 for v in vrules)]
        if ruled:
            edges = ruled
    if not edges:
        return []
    regions: list[list] = [[] for _ in edges]
    for s in spans:
        i = max((j for j, e in enumerate(edges) if s["bbox"][0] >= e - 2), default=0)
        regions[i].append(s)
    for r in regions:
        r.sort(key=lambda s: (round((s["bbox"][1] + s["bbox"][3]) / 8), s["bbox"][0]))
    return [r for r in regions if r]


def _merge_overflow_cells(html: str, bbox: list, oracle_page: dict) -> str:
    """Docling splits a cell at an inline style boundary (the pp.78/80 label
    cells with embedded links), yielding a row with MORE cells than the
    table's modal width — and sometimes REORDERS the fragments. Merge an
    adjacent overflow pair when the pair's combined char-MULTISET equals a
    consecutive column-chain run's; the cell is rebuilt from the RUN in span
    order, which also undoes the scramble."""
    from collections import Counter
    import html as _h
    rows = re.findall(r"<tr>.*?</tr>", html, re.S)
    if len(rows) < 2:
        return html
    # the table's width authority is the HEADER row's colspan-aware logical
    # width (rowspan-continuation rows are legitimately short and a
    # plain-row modal undercounts — the opus sub-header regression);
    # rowspan/colspan rows have their own arithmetic and are never
    # candidates
    modal = sum(int(m.group(1)) if m else 1
                for m in (re.search(r'colspan="(\d+)"', tag)
                          for tag in re.findall(r"<t[hd][^>]*>", rows[0])))
    plain_rows = [r for r in rows if "rowspan" not in r and "colspan" not in r]
    counts = {id(r): len(re.findall(r"<t[hd]", r)) for r in plain_rows}
    if not any(n > modal for n in counts.values()):
        return html
    spans = [s for s in _table_spans(oracle_page, bbox) if s["text"].strip()]
    by_x: dict[float, list] = {}
    for s in spans:
        key = next((k for k in by_x if abs(k - s["bbox"][0]) <= 3), None)
        by_x.setdefault(s["bbox"][0] if key is None else key, []).append(s)
    chains = [sorted(c, key=lambda s: s["bbox"][1]) for c in by_x.values()]
    # split cells with an embedded link mix x0s (p.78) — only the column
    # region / reading order holds their true run
    cols = chains + _column_regions(spans) + [_reading_seq(spans)]

    def _complete(sq):
        # a cell equal to a consecutive x0-CHAIN run is a whole cell of its
        # own; adjacent whole cells are consecutive in reading order too, so
        # without this gate the multiset test is tautological and merges
        # ordinary neighbors (the opus 'Evaluation|Relevance' regression)
        for col in chains:
            for st in range(len(col)):
                acc = ""
                for j in range(st, len(col)):
                    acc += _squash(col[j]["text"])
                    if acc == sq:
                        return True
                    if len(acc) >= len(sq):
                        break
        return False

    spans_xy = _row_spans_xy(oracle_page, bbox)
    out = html
    for r in plain_rows:
        if counts[id(r)] <= modal:
            continue
        tags = re.findall(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", r, re.S)
        cells = [c for _, _, c in tags]
        # the row's y-band (anchored by its value cells) pins the true run:
        # multiset coincidences exist ACROSS rows ('MonitorBench Hard
        # (n=60' repeats three times on p.80) and matched a run crossing a
        # row boundary in scrambled order
        band = _row_band([_cell_sq(c) for c in cells], spans_xy)
        changed = False
        while len(cells) > modal:
            merged = False
            for i in range(len(cells) - 1):
                a_sq, b_sq = _cell_sq(cells[i]), _cell_sq(cells[i + 1])
                # BOTH fragments non-empty: docling's empty grid cells are
                # structure (the fable p.251 sub-header's blank leads), never
                # split-cell halves — and at least one must be a FRAGMENT
                # (no complete chain run of its own)
                if not a_sq or not b_sq:
                    continue
                both_complete = _complete(a_sq) and _complete(b_sq)
                pair = Counter(a_sq + b_sq)
                target = sum(pair.values())
                hit = None
                for col in cols:
                    for st in range(len(col)):
                        y0 = (col[st]["bbox"][1] + col[st]["bbox"][3]) / 2
                        if band is not None and not (band[0] - 4 <= y0 <= band[1] + 4):
                            continue   # run must START in this row's band
                        acc: Counter = Counter()
                        run = []
                        for j in range(st, len(col)):
                            acc += Counter(_squash(col[j]["text"]))
                            run.append(col[j])
                            if sum(acc.values()) >= target:
                                break
                        if acc == pair:
                            hit = run
                            break
                    if hit:
                        break
                if hit and both_complete and "".join(
                        _squash(s["text"]) for s in hit) == a_sq + b_sq:
                    # two ADJACENT WHOLE cells are trivially a consecutive
                    # reading-order run in cell order (the opus 'Evaluation|
                    # Relevance' regression) — a real split proves itself by
                    # a run whose ORDER differs (p.78: '…from | Treutlein
                    # 2026 | (conversation)') or by a fragment half
                    hit = None
                if hit:
                    cells[i:i + 2] = [_h.escape(
                        _join_wrapped(s["text"] for s in hit), quote=False)]
                    changed = merged = True
                    break
            if not merged:
                break
        if changed and len(cells) == modal:
            rebuilt = "<tr>" + "".join(
                f"<{tg}{a}>{c}</{tg}>"
                for (tg, a, _), c in zip(tags[:len(cells)], cells)) + "</tr>"
            out = out.replace(r, rebuilt, 1)
    return out


def _demote_black_text_th(html: str, bbox: list, oracle_page: dict) -> str:
    """Docling tags a continuation chunk's leading DATA row all-<th> (the
    §4.5/§6.6 model rows opening the p.131/p.183 chunks), which renders as a
    header band mid-table. A header in this document family sits on a DARK
    fill (white/cream text) — a continuation chunk carries no header at all,
    so the gate is geometric: an all-th row whose band overlaps no dark box
    and whose text matches no white span is data → td. Runs before
    _debold_th so restyled <b> survives the demotion."""
    def _lum(hexcol: str) -> float:
        r, g, b = (int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
        return (0.299 * r + 0.587 * g + 0.114 * b) / 255
    dark = [b["bbox"] for b in oracle_page.get("boxes", [])
            if re.fullmatch(r"#[0-9a-f]{6}", b.get("color", ""))
            and _lum(b["color"]) < 0.35]
    whites = _header_blobs([s for s in _table_spans(oracle_page, bbox)
                            if s["text"].strip() and s.get("color") in HEADER_TEXT])
    spans_xy = _row_spans_xy(oracle_page, bbox)
    out = html
    for r in re.findall(r"<tr>.*?</tr>", html, re.S):
        if "<td" in r or "<th" not in r:
            continue
        plain = [_cell_sq(c)
                 for c in re.findall(r"<th[^>]*>(.*?)</th>", r, re.S)]
        # a row whose ANY cell text is header-colored is a header row, never
        # demote it. (Per-cell containment: the row's full text spans several
        # columns and can never be inside one column's blob — testing that way
        # demoted every real header row on both certified cards.)
        if not any(plain) or any(p2 and any(p2 in b for b in whites) for p2 in plain):
            continue
        band = _row_band(plain, spans_xy)
        if band is None:
            # every cell repeats elsewhere in the table, so the row cannot be
            # located ('Claude Sonnet 4 | Legacy model | ASL-2', risk-report-
            # 2026-02 p.68) — it is still data when the fragment holds no
            # dark header band at all
            if any(min(bb[3], bbox[3]) - max(bb[1], bbox[1]) > 0
                   and min(bb[2], bbox[2]) - max(bb[0], bbox[0]) > 0 for bb in dark):
                continue
        else:
            yc = (band[0] + band[1]) / 2
            if any(bb[1] - 2 <= yc <= bb[3] + 2 for bb in dark):
                continue   # sits on a dark header band
        out = out.replace(r, r.replace("<th", "<td").replace("</th>", "</td>"), 1)
    return out


def _promote_split_rowspan(html: str) -> str:
    """docling inconsistently merges 2-row label groups: in one table it gives
    'Claude Opus 4.8' a th rowspan=2 over its With/Without-thinking sub-rows
    but emits a sibling as a plain th + a SEPARATE empty-lead row (p.96
    5.2.2.2.A — Opus split while Sonnet merged). A col-0 th without rowspan
    immediately followed by a same-width row whose col-0 is empty and whose
    rest is real data is exactly that miss: give the th rowspan=2; the empty
    lead is then dropped by _normalize_rowspan_subrows."""
    rows = re.findall(r"<tr>.*?</tr>", html, re.S)
    # consistency-only: act solely when the table ALREADY merges at least one
    # label group with rowspan=2 (docling proved the pattern) — so this never
    # speculatively merges rows in tables that legitimately have empty leads
    # (the welfare mega-table's multi-paragraph continuation fragments)
    if not any('rowspan="2"' in r for r in rows):
        return html
    out = html
    for i, r in enumerate(rows[:-1]):
        cells = _split_cells(r)
        m = re.match(r"<tr><th([^>]*)>(.*?)</th>", r, re.S)
        if not cells or not m or "rowspan" in m.group(1) or not m.group(2).strip():
            continue
        # an all-<th> HEADER row never spans down into data: a cross-page
        # fragment opening with the repeated header and an unlabeled
        # continuation row ('Group | Question' over an empty-lead question,
        # fable-5.1 p.209) made 'Group' a rowspan-2 label and stripped the
        # continuation's lead
        if not re.search(r"<td[ >]", r):
            continue
        ncells = _split_cells(rows[i + 1])
        if len(ncells) != len(cells):
            continue
        lead = re.match(r"<t[hd][^>]*>(\s*)</t[hd]>", ncells[0])
        rest_nonempty = any(re.sub(r"<[^>]+>", "", c).strip() for c in ncells[1:])
        if lead and rest_nonempty:
            promoted = "<tr><th rowspan=\"2\"" + m.group(1) + ">" + m.group(2) + "</th>" + r[len(m.group(0)):]
            out = out.replace(r, promoted, 1)
    return out


def _normalize_rowspan_subrows(html: str) -> str:
    """A row covered by an earlier row's first-column rowspan must not also
    have a leading EMPTY cell — that renders a phantom column shifting every
    value one right (docling emits some, and the lead-restore pass added
    others under rowspan headers)."""
    rows = re.findall(r"<tr>.*?</tr>", html, re.S)
    covered = 0
    out = html
    for r in rows:
        m = re.match(r'<tr><t[hd][^>]*rowspan="(\d+)"', r)
        if covered <= 0 and m:
            covered = int(m.group(1)) - 1
            continue
        if covered > 0:
            covered -= 1
            lead = re.match(r"<tr><(t[hd])([^>]*)>(\s*)</t[hd]>", r)
            if lead and "rowspan" not in lead.group(2):
                out = out.replace(r, "<tr>" + r[len(lead.group(0)):], 1)
                continue
            # a covered row's leading th is a SUB-label, not a row label —
            # demote to td so both 'Without thinking' rows match (p.95)
            th = re.match(r"<tr><th([^>]*)>(.*?)</th>", r, re.S)
            if th and "rowspan" not in th.group(1):
                fixed = "<tr><td" + th.group(1) + ">" + th.group(2) + "</td>" + r[len(th.group(0)):]
                out = out.replace(r, fixed, 1)
    return out


def _demote_data_th(html: str) -> str:
    """Docling sometimes emits a DATA row as all-<th> (p.253 RiemannBench),
    rendering every value bold. A non-first row whose cells are majority
    numeric is data: th -> td."""
    rows = re.findall(r"<tr>.*?</tr>", html, re.S)
    out = html
    for r in rows:
        if "<td" in r and "<th" in r:
            # mixed row = data row: demote every th EXCEPT a first-column
            # row label (model names are legitimately bold)
            first = re.match(r"<tr><th([^>]*)>(.*?)</th>", r, re.S)
            if first:
                fixed = first.group(0) + r[len(first.group(0)):] \
                    .replace("<th", "<td").replace("</th>", "</td>")
            else:
                fixed = r.replace("<th", "<td").replace("</th>", "</td>")
            if fixed != r:
                out = out.replace(r, fixed, 1)
            continue
    for r in rows:   # incl. row 0: a merged fragment can OPEN with a data row
        cells = re.findall(r"<th([^>]*)>(.*?)</th>", r, re.S)
        if not cells or "<td" in r:
            continue
        plain = [re.sub(r"<[^>]+>", "", c).strip() for _, c in cells]
        numeric = sum(1 for c in plain if re.match(r"^[\d.,%±()\s/x×*+-]+$", c or "x"))
        if numeric < max(2, len(plain) // 2 + 1):
            continue
        out = out.replace(r, r.replace("<th", "<td").replace("</th>", "</td>"), 1)
    return out


def _debold_th(html: str) -> str:
    """th renders bold via CSS; inner <b> double-bolds (p.82 group labels).
    Strip EVERY b-tag inside the cell — a single non-greedy pair mangled
    multi-run cells ('Claude</b> <b>Mythos 5')."""
    return re.sub(r"(<th[^>]*>)(.*?)(</th>)",
                  lambda m: m.group(1) + re.sub(r"</?b>", "", m.group(2)) + m.group(3),
                  html, flags=re.S)


def _bullet_breaks(html: str) -> str:
    """FINAL normalizer: in any multi-bullet cell, bullets render one per
    line (v1's convention). Idempotent: strips existing breaks around
    bullets, then re-inserts uniformly."""
    def fix(m):
        c = m.group(3)
        for g in ("•", "●"):   # ● is the risk-report family's cell glyph
            if c.count(g) >= 2:
                c = re.sub(rf"(?:<br\s*/?>)?\s*{g}\s*", f"<br>{g} ", c.strip())
                c = re.sub(r"^((?:<[^>]+>)*)<br>", r"\1", c)
                break
        return f"<{m.group(1)}{m.group(2)}>{c}</{m.group(1)}>"
    return re.sub(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", fix, html, flags=re.S)


# a Google Docs numbered-list marker span ('1.' — its ZWSP is the next span)
_NUM_MARKER = re.compile(r"\s*\d{1,2}\.\s*")


def _split_html_at_ordinals(html: str, cuts: list) -> list:
    """Split inline cell HTML before each visible-character ordinal in
    `cuts`, counting characters the way the cell alignment does (tags
    skipped, an entity one character, whitespace / zero-widths / bullet
    glyphs not counted). Tags open at a cut are not re-balanced — callers
    cut only at item markers, which sit outside inline markup."""
    import html as _h
    G = "●•◦▪‣○■□"
    if not cuts:
        return [html]
    want = sorted(cuts)
    out, last, n, i = [], 0, 0, 0
    while i < len(html) and want:
        if html[i] == "<":
            i = html.find(">", i) + 1 or len(html)
            continue
        if html[i] == "&":
            j = html.find(";", i)
            ch = _h.unescape(html[i:j + 1]) if j > 0 else "&"
            step = (j + 1 - i) if j > 0 else 1
        else:
            ch, step = html[i], 1
        if not (ch.isspace() or ch in _INVIS or ch in G):
            if n == want[0]:
                out.append(html[last:i].rstrip())
                last = i
                want.pop(0)
            n += 1
        i += step
    out.append(html[last:])
    return [x for x in out if x.strip()]


def _cell_lists(html: str, ctx) -> str:
    """In-cell bulleted lists become REAL lists (owner-approved 2026-08-15).

    The PDF sets these with a hanging indent: the glyph sits at the cell's
    own left edge and the bullet's text — including its follow-on paragraphs
    — is indented one step further. Rendered as literal '●' glyphs joined by
    <br>, that indent is lost and a bullet's sub-paragraphs read as
    cell-level text (p.113 Table 3.10.A, p.155; same shape on both certified
    cards). Each cell segment is located in the source spans through the
    shared alignment, so its x0 is exact: a glyph segment opens an <li>, a
    segment indented past the cell edge continues the current <li>, one back
    at the edge closes the list. Cells that cannot be located are untouched.
    """
    import html as _h
    G = "●•◦▪‣○■□"
    if not any(g in html for g in G) or ctx is None:
        return html

    out, pos = [], 0
    for m in re.finditer(r"(<t[hd][^>]*>)(.*?)(</t[hd]>)", html, re.S):
        out.append(html[pos:m.start()])
        pos = m.end()
        inner = m.group(2)
        if not any(g in inner for g in G):
            out.append(m.group(0))
            continue
        matched = _match_cell_chars(_h.unescape(re.sub(r"<[^>]+>", "", inner)), ctx)
        if matched is None:
            out.append(m.group(0))
            continue
        srcs, _raw = matched
        # a cell rebuilt by _split_cell_paragraphs is wrapped in <p>…</p>;
        # splitting on <br> would leave the closing tag inside the last <li>
        # (an empty trailing paragraph in the DOM). A seam-merged cell is a
        # SEQUENCE of such blocks (one per page side, opus-5-6 Table 2.3.7.A
        # p.36→37): each block boundary is a segment boundary too.
        wrapped = bool(re.fullmatch(r"(?:<p>(?:(?!</?p>).)*</p>\s*)+", inner, re.S))
        body_html = inner[3:-4] if wrapped else inner
        parts = [p for p in re.split(r"</p>\s*<p>|<br\s*/?>(?:\s*<br\s*/?>)?", body_html)
                 if p.strip()]
        info, ordinal = [], 0
        ok = True
        for p2 in parts:
            plain = _h.unescape(re.sub(r"<[^>]+>", "", p2))
            sq = (_squash(plain).translate(_INVIS_DEL).translate(_BULLET_DEL)
                  .translate(ctx["LOW9"]).translate(_QALL))
            if ordinal >= len(srcs) or not sq:
                ok = False
                break
            seg_srcs = srcs[ordinal:ordinal + len(sq)]
            glyph = plain.strip()[:1] in G
            # a Google Docs NUMBERED item: its own 'N.' marker span (the
            # ZWSP follows as a separate span) opens the segment; docling
            # glues a whole numbered run into one segment, so every later
            # marker span is an item boundary (ordinals into the segment)
            numbered = (not glyph and bool(seg_srcs)
                        and bool(_NUM_MARKER.fullmatch(seg_srcs[0]["text"])))
            cuts = ([k for k in range(1, len(seg_srcs))
                     if seg_srcs[k] is not seg_srcs[k - 1]
                     and _NUM_MARKER.fullmatch(seg_srcs[k]["text"])]
                    if numbered else [])
            info.append((p2, srcs[ordinal]["bbox"][0], glyph, numbered, cuts))
            ordinal += len(sq)
        if not ok or not any(g or n for _, _, g, n, _ in info):
            out.append(m.group(0))
            continue
        base = min(x0 for _, x0, _, _, _ in info)
        # blocks IN SOURCE ORDER: ('p', seg) | ('ul'|'ol', [[li parts]…]). An
        # indented segment continues the open list's last item only while
        # that list is the latest block — a paragraph back at the cell edge
        # closes it (the old lead/items/tail buckets moved 'We have
        # identified the following threat pathways:' below the numbered
        # list that follows it)
        blocks = []
        for p2, x0, glyph, numbered, cuts in info:
            body = re.sub(r"^((?:<[^>]+>)*)[" + G + r"\s\u200b]+", r"\1", p2.strip())
            if not re.sub(r"<[^>]+>", "", body).strip():
                continue          # a segment that strips to nothing adds no <p>
            if numbered:
                pieces = _split_html_at_ordinals(p2.strip(), cuts)
                nums = [int(re.match(r"(?:<[^>]+>)*\s*(\d+)", _h.unescape(pc)).group(1))
                        if re.match(r"(?:<[^>]+>)*\s*\d+", _h.unescape(pc)) else None
                        for pc in pieces]
                prev = blocks[-1][1] if blocks and blocks[-1][0] == "ol" else []
                expect = list(range(len(prev) + 1, len(prev) + 1 + len(pieces)))
                if nums == expect:
                    items_ = [[re.sub(r"^((?:<[^>]+>)*)\s*\d{1,2}\.[\s\u200b]*", r"\1", pc)]
                              for pc in pieces]
                    if prev:
                        prev.extend(items_)
                    else:
                        blocks.append(("ol", items_))
                    continue
                # numbering the list could not reproduce: text as printed
                blocks.append(("p", p2))
                continue
            if glyph:
                if blocks and blocks[-1][0] == "ul":
                    blocks[-1][1].append([body])
                else:
                    blocks.append(("ul", [[body]]))
            elif blocks and blocks[-1][0] in ("ul", "ol") and x0 > base + 6:
                blocks[-1][1][-1].append(body)
            else:
                blocks.append(("p", p2))

        if not any(k in ("ul", "ol") for k, _ in blocks):
            out.append(m.group(0))
            continue

        def _lis(items_):
            return "".join(
                "<li>" + (parts_[0] if len(parts_) == 1
                          else "".join(f"<p>{x}</p>" for x in parts_)) + "</li>"
                for parts_ in items_)
        rebuilt, run = "", []
        for kind_, val in blocks + [("end", None)]:
            if kind_ == "p":
                run.append(val)
                continue
            if run:
                rebuilt += ("".join(f"<p>{x}</p>" for x in run) if wrapped
                            else "<br><br>".join(run) + "<br><br>")
                run = []
            if kind_ in ("ul", "ol"):
                rebuilt += f"<{kind_}>" + _lis(val) + f"</{kind_}>"
        out.append(m.group(1) + rebuilt + m.group(3))
    out.append(html[pos:])
    return "".join(out)


def _dedup_cascaded_cells(html: str, bbox: list | None = None,
                          oracle_page: dict | None = None) -> str:
    """Docling cascade bug (7.4.1.A/B): each cell also contains every LATER
    row's same-column content (bullet counts 12/9/6/3 for a uniform-3 table).
    Invariant: a polluted cell ENDS WITH the next row's entire cell — so
    truncating to the prefix is provably content-safe. Bullets then join with
    <br> (v1's convention for these cells).
    With the page's spans, a cascade must also be DUPLICATED text: the cells
    hold at least the cut's characters more than the PDF draws in the table.
    A rotated row that glued its last value into a cell ('0.40%) 0%' over the
    next row's '0%', opus-5.5 p.71) has no such surplus and keeps its value."""
    rows = re.findall(r"<tr>.*?</tr>", html, re.S)
    if len(rows) < 3:
        return html
    grid = [re.findall(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", r, re.S) for r in rows]
    orig_sq = [[_cell_sq(c) for _, _, c in row] for row in grid]
    surplus = None
    if oracle_page is not None:
        from collections import Counter
        surplus = (Counter("".join(c for row in orig_sq for c in row))
                   - Counter("".join(_squash(s["text"])
                                     for s in _table_spans(oracle_page, bbox))))
    out = html
    changed = False
    for ri in range(len(grid) - 1):
        for ci in range(min(len(grid[ri]), len(grid[ri + 1]))):
            a, b = orig_sq[ri][ci], orig_sq[ri + 1][ci]
            if not b or len(a) <= len(b) or not a.endswith(b):
                continue
            if surplus is not None and Counter(b) - surplus:
                continue
            g, attr, c = grid[ri][ci]
            keep = len(a) - len(b)
            import html as _h
            c_dec = _h.unescape(re.sub(r"<[^>]+>", "", c))
            idx = [j for j, ch in enumerate(c_dec) if not ch.isspace()]
            if keep > len(idx):
                continue
            cut = idx[keep - 1] + 1 if keep else 0
            # the cascaded content is a whole later cell appended after a
            # line/space boundary — a suffix match INSIDE a token is a value
            # coincidence, not a cascade ('100%' ends with the next row's
            # '0%', fable-5.1 p.75 4.4.3.A: the cut left '10')
            if cut < len(c_dec) and not c_dec[cut].isspace():
                continue
            new_c = _h.escape(c_dec[:cut].rstrip(), quote=False)
            old_cell = f"<{g}{attr}>{c}</{g}>"
            new_cell = f"<{g}{attr}>{new_c}</{g}>"
            if old_cell in out:
                out = out.replace(old_cell, new_cell, 1)
                changed = True
    return out


def _join_wrapped(parts):
    """Join wrapped-cell lines: no space when a version number wraps after
    '.'/'-' ('GPT-5.' + '5' -> 'GPT-5.5')."""
    out = ""
    for part in parts:
        part = part.strip()
        if not part:
            continue
        if out and not (out[-1] in ".-" and part[:1].isdigit()):
            out += " "
        out += part
    return out


def _bold_label_cells(html: str, bbox: list, oracle_page: dict) -> str:
    """First-column label cells whose PDF spans are ALL bold get a whole-cell
    <b> when restyle's segmentation missed or fumbled them (the §6.6 dense
    chunks: '<b>Claude</b> <u>Mythos Preview</u>'; unbolded 'Claude Opus
    4.8' / 'Claude Sonnet 5' / 'Legacy models…' labels). Existing b/u tags
    are stripped first (the false <u> came from a cell border rule). A bold
    that restyle LEAKED onto the next cell's duplicate first word ('Legacy'
    opening the description, p.184) is removed when that cell's own span is
    regular-weight."""
    spans = [s for s in _table_spans(oracle_page, bbox)
             if s["text"].strip() and s.get("zone") != "fnref"]
    by_x: dict[float, list] = {}
    for s in spans:
        key = next((k for k in by_x if abs(k - s["bbox"][0]) <= 3), None)
        by_x.setdefault(s["bbox"][0] if key is None else key, []).append(s)
    seqs = [sorted(c, key=lambda s: s["bbox"][1]) for c in by_x.values()]
    seqs += _column_regions(spans) + [_reading_seq(spans)]

    def _match_run(sq):
        for col in seqs:
            for st in range(len(col)):
                acc, run = "", []
                for j in range(st, len(col)):
                    acc += _squash(col[j]["text"])
                    run.append(col[j])
                    if len(acc) >= len(sq):
                        break
                if acc == sq:
                    return run
        return None

    out = html
    for r in re.findall(r"<tr>.*?</tr>", html, re.S):
        cells = re.findall(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", r, re.S)
        if len(cells) < 2 or cells[0][0] == "th":
            continue
        tg, attr, c = cells[0]
        # only cells whose ONLY markup is b/u: structured labels
        # (<br>, <i>, links, sups) are restyle's territory and already
        # correct in the certified cards
        if re.search(r"<(?!/?[bu]>)", c):
            continue
        inner = re.sub(r"</?[bu]>", "", c)
        plain = _cell_sq(inner)
        if len(plain) < 6 or not re.search(r"[A-Za-z]{3}", plain):
            continue
        run = _match_run(plain)
        if not run or not all(s.get("bold") for s in run):
            continue
        # no sup handling here: the guard above admits only b/u markup, and
        # refs become <sup> later in _inject_fnrefs
        new_c = f"<b>{inner.strip()}</b>"
        old_cell = f"<{tg}{attr}>{c}</{tg}>"
        if f"<b>{inner.strip()}</b>" == c:
            new_cell = old_cell   # already exactly bold
        else:
            new_cell = f"<{tg}{attr}>{new_c}</{tg}>"
            if old_cell in out:
                out = out.replace(old_cell, new_cell, 1)
        # leaked duplicate-word bold on the neighbor cell: '<b>Legacy</b>
        # commercial…' where the description's own span is regular
        ntg, nattr, nc = cells[1]
        mword = re.match(r"<b>(\w[\w.-]*)</b>(\s)", nc)
        first_word = inner.strip().split()[0] if inner.strip().split() else ""
        if mword and mword.group(1) == first_word and "<b>" not in nc[mword.end():]:
            fixed_nc = mword.group(1) + mword.group(2) + nc[mword.end():]
            old_n = f"<{ntg}{nattr}>{nc}</{ntg}>"
            if old_n in out:
                out = out.replace(old_n, f"<{ntg}{nattr}>{fixed_nc}</{ntg}>", 1)
    return out


def _split_cell_paragraphs(html: str, bbox: list, oracle_page: dict) -> str:
    """Tall interview-style cells hold MULTIPLE PARAGRAPHS (Q1/Q2/Q3 with
    ~18pt gaps vs 2pt line pitch — exactly where column chains break).
    Docling flattens them; rebuild any long unstyled cell whose text equals a
    consecutive chain run as <p>-separated, span-true paragraphs."""
    import html as _h
    spans = [s for s in _table_spans(oracle_page, bbox)
             if s["text"].strip() and s.get("zone") != "fnref"]
    by_x: dict[float, list] = {}
    for s in spans:
        key = next((k for k in by_x if abs(k - s["bbox"][0]) <= 3), None)
        by_x.setdefault(s["bbox"][0] if key is None else key, []).append(s)
    cols = []
    for col in by_x.values():
        col.sort(key=lambda s: s["bbox"][1])
        cols.append(col)
    out = html
    for m in re.finditer(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", html, re.S):
        c = m.group(3)
        p2 = _cell_sq(c)
        if len(p2) < 120 or "<" in c:
            continue
        def scan(columns, topk, botk, textk):
            for col in columns:
                for st in range(len(col)):
                    acc, paras = "", [[col[st]]]
                    for j in range(st, len(col)):
                        if j > st:
                            if col[j][topk] - col[j - 1][botk] >= 9:
                                paras.append([])
                            paras[-1].append(col[j])
                        acc += _squash(col[j][textk] if textk else col[j]["text"])
                        if len(acc) >= len(p2):
                            break
                    if acc == p2 and len(paras) > 1:
                        return paras
            return None

        cols_b = [[{"text": s["text"], "top": s["bbox"][1], "bottom": s["bbox"][3]}
                   for s in col] for col in cols]
        best = scan(cols_b, "top", "bottom", "text")
        if not best:
            # FALLBACK: visual line segments — a line can hold several spans
            # ('(interview' + 'only)') whose later spans fall outside the
            # x-cluster; rebuilt lines see the full text. Fallback-only so
            # already-matching cells can't regress.
            segs = []
            for s in sorted(spans, key=lambda s: (round((s["bbox"][1] + s["bbox"][3]) / 8), s["bbox"][0])):
                sb = s["bbox"]
                if (segs and abs((sb[1] + sb[3]) / 2 - segs[-1]["yc"]) < 4
                        and 0 <= sb[0] - segs[-1]["x1"] <= 15):
                    segs[-1]["text"] += s["text"]
                    segs[-1]["x1"] = max(segs[-1]["x1"], sb[2])
                    segs[-1]["bottom"] = max(segs[-1]["bottom"], sb[3])
                else:
                    segs.append({"text": s["text"], "x0": sb[0], "x1": sb[2],
                                 "top": sb[1], "bottom": sb[3],
                                 "yc": (sb[1] + sb[3]) / 2})
            fb: dict[float, list] = {}
            for ln in segs:
                # looser cluster than the primary (an indented wrap line like
                # '(interview' sits a few pt right of its column)
                key = next((k for k in fb if abs(k - ln["x0"]) <= 8), None)
                fb.setdefault(ln["x0"] if key is None else key, []).append(ln)
            fcols = [sorted(v, key=lambda l: l["top"]) for v in fb.values()]
            best = scan(fcols, "top", "bottom", "text")
        if not best:
            continue
        body = "".join(
            "<p>" + _h.escape(_join_wrapped(e["text"] for e in para), quote=False) + "</p>"
            for para in best if para)
        out = out.replace(m.group(0), f"<{m.group(1)}{m.group(2)}>{body}</{m.group(1)}>", 1)
    return out


def _split_inline_questions(html: str) -> str:
    """Last-mile normalizer: a cell that already has Q-numbered paragraphs
    but still carries an inline '…? Q6.' run (one fragment cell resisted
    geometric matching) gets the remaining splits. Scoped: fires only inside
    cells with >=2 existing <p>QN. paragraphs; prose never matches '? QN.'."""
    out = html
    for m in re.finditer(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", html, re.S):
        c = m.group(3)
        if len(re.findall(r"<p>\s*Q\d+\.", c)) < 2:
            continue
        fixed = re.sub(r"([?.!\u201d\u2019)\]])\s+(Q\d+\.\s)", r"\1</p><p>\2", c)
        if fixed != c:
            out = out.replace(m.group(0), f"<{m.group(1)}{m.group(2)}>{fixed}</{m.group(1)}>", 1)
    return out


def _extend_rowspans_over_short_rows(html: str) -> str:
    """A cross-page continuation row one cell SHORT of the table width that
    no first-column rowspan covers belongs to the category above it (the
    p.20-21 CB table: 'Viral sequence-to-function' under 'Novel biological
    weapons' rowspan=2 -> 3). Extend that rowspan instead of letting the row
    shift into the first column."""
    rows = re.findall(r"<tr>.*?</tr>", html, re.S)

    def logical(row):
        n = 0
        for a in re.findall(r"<t[hd]([^>]*)>", row):
            m = re.search(r'colspan="(\d+)"', a)
            n += int(m.group(1)) if m else 1
        return n

    if not rows:
        return html
    full = max(logical(r) for r in rows)
    covered = 0
    last_span_row = None   # (row_html, span_value)
    out = html
    for r in rows:
        m = re.match(r'<tr><t[hd][^>]*rowspan="(\d+)"', r)
        if m and covered <= 0:
            covered = int(m.group(1)) - 1
            last_span_row = [r, int(m.group(1))]
            continue
        if covered > 0:
            covered -= 1
            continue
        if logical(r) == full - 1 and last_span_row is not None:
            old_r, span = last_span_row
            new_span = span + 1
            new_r = old_r.replace(f'rowspan="{span}"', f'rowspan="{new_span}"', 1)
            cur = out.replace(old_r, new_r, 1)
            if cur != out:
                out = cur
                last_span_row = [new_r, new_span]
            continue
        last_span_row = None
    return out


def _visible(cell: str) -> str:
    """A cell's visible text: tags stripped, entities decoded."""
    import html as _h
    return _h.unescape(re.sub(r"<[^>]+>", "", cell)).strip()


def merge_continuation_rows(html: str, forced: tuple | None = None) -> str:
    """After cross-page table stitching: a row whose FIRST cell is empty and
    whose content continues the previous row mid-sentence is the same logical
    row split by the page break — merge cell-wise. The seam paragraph joins
    when the continuation starts lowercase/'('; otherwise it stays its own
    <p>. (v1's hand-built 9-page welfare table is the shape target.)"""
    # `forced` = (row ordinal, per-cell flow flags): the PDF's tags say that
    # row is the previous row cut by the page break (same TR index on both
    # pages), and whether each cell continues its paragraph (same P index)
    parts = re.split(r"(<tr>.*?</tr>)", html, flags=re.S)
    out_parts = []
    last_row_idx = None
    rows_merged = 0
    row_ord = -1
    # a page break hides the paragraph gap at a cut: a tagged seam takes the
    # table's own paragraph style (blank lines in Tables 3.5/5.2, single
    # breaks in Figure 3.43)
    seam_para = "<br><br>" if "<br><br>" in html else "<br>"
    for pi, part in enumerate(parts):
        if not part.startswith("<tr>"):
            out_parts.append(part)   # inter-row content (page markers) kept
            continue
        row_ord += 1
        r = part
        force = forced is not None and row_ord == forced[0]
        last_row_of_table = not any(p2.startswith("<tr>") for p2 in parts[pi + 1:])
        tags = re.findall(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", r, re.S)
        plain = [_cell_sq(c) for _, _, c in tags]
        prev_tags = (re.findall(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", out_parts[last_row_idx], re.S)
                     if last_row_idx is not None else None)
        starts_lower = any(re.match(r"[a-z(\u2018\u2019]", re.sub(r"<[^>]+>", "", c).strip())
                           for _, _, c in tags[1:] if _cell_sq(c))
        # the FIRST cell may itself continue across the page (opus-5 p.140\u2192141
        # welfare table: the row-label quote wraps): treat it as a continuation
        # when prev's first cell ends mid-sentence and cur's starts lowercase
        first_continues = False
        if plain[0] and prev_tags and prev_tags[0][2].strip():
            # entities DECODED before the punctuation test: a label ending
            # 'recall &' reads '&amp;' and its ';' looked like a sentence end
            # (gemini-4-argon p.88→89, Assumption 4)
            pt = _visible(prev_tags[0][2])
            ct = _visible(tags[0][2])
            # a VERSION-number start continues too when the cut fell inside
            # a model name ('…at or below Claude Opus' | '4.6’s capability
            # level.', sabotage-risk-report-claude-opus-4-6 pp.43→44) — never
            # a list number ('1. Task-driven…') or a header row's label
            first_continues = bool(pt and ct
                                   and not re.search(r"[.!?:;\u2026\"\u201d')\]]$", pt)
                                   and (re.match(r"[a-z(\u2018\u2019]", ct)
                                        or (re.match(r"\d+\.\d", ct)
                                            and any(g == "td" for g, _, _ in prev_tags))))
        # a continuation under a ROWSPAN group repeats the covered column as
        # an empty lead the host row does not have (gemini-4-argon Table 3.6
        # p.92→93: the Gram row has four cells, its continuation five) —
        # align past the extra empty leads
        lead = len(tags) - len(prev_tags) if prev_tags else 0
        if (prev_tags and 0 < lead < len(tags) and not any(plain[:lead])
                and not first_continues):
            tags, plain = tags[lead:], plain[lead:]
            starts_lower = any(re.match(r"[a-z(\u2018\u2019]", _visible(c))
                               for _, _, c in tags if _cell_sq(c))
            first_lead_empty = True
        else:
            first_lead_empty = False
        if (prev_tags and len(tags) == len(prev_tags) and tags
                and (force and any(plain)
                     or ((not plain[0] or first_continues or first_lead_empty)
                         # a first cell flowing mid-sentence needs no other
                         # content: the cut can leave every other cell empty
                         # (alignment-risk-update-claude-mythos-preview Table
                         # 5.5.2.2.B pp.33→34 '…where Mythos Preview' |
                         # 'succeeded at the side objective (n=69)' | | )
                         and (first_continues
                              or any(plain if first_lead_empty else plain[1:]))
                         # a FIRST cell flowing mid-sentence across the seam
                         # is itself the proof of a cut row, whatever the
                         # other cells open with (opus-5-6 Table 2.3.7.A
                         # p.36→37: '…for early' | 'detection and response…'
                         # beside a cell resuming with its second '●' bullet)
                         and (starts_lower or first_continues)
                         and not any("colspan" in a for _, a, _ in tags)))):
            # the page marker that rode BETWEEN the fragments must move
            # INSIDE the merged cell at its seam: left between </tr> and
            # </tbody> it gets foster-parented out of the table by the HTML
            # parser and its gutter label renders at the table TOP
            # (Table 3.10.A p.114, owner-spotted)
            seam_marker = ""
            if last_row_of_table or force:
                # when leaving it WOULD foster-parent (no row follows); a
                # marker before a surviving <tr> is already tucked into that
                # row's first cell by the renderer (canon placement) — except
                # at a TAGGED cut row, where the marker belongs at the exact
                # seam: the continuation's text and links are the next page's
                # (gemini-4-carbon Table 3.1 pp.15→16, three links on p.16)
                for j in range(last_row_idx + 1, len(out_parts)):
                    mks = re.findall(r"<!--\s*p\.\d+\s*-->", out_parts[j])
                    if mks:
                        seam_marker += "".join(mks)
                        out_parts[j] = re.sub(r"<!--\s*p\.\d+\s*-->", "", out_parts[j])
            cells = []
            flows = list(forced[1]) if force else []
            if force and len(flows) != len(tags):
                flows = flows[-len(tags):] if len(flows) > len(tags) else [None] * len(tags)
            for ci_, ((pg, pa, pc), (cg, _, cc)) in enumerate(zip(prev_tags, tags)):
                if not _cell_sq(cc):
                    cells.append((pg, pa, pc))
                    continue
                cur = cc.strip()
                # a header-tagged continuation renders bold through <th>; it
                # keeps that weight when it joins an all-bold label cell
                # (Table 6.A pp.45-46 '<b>Targeted undermining of</b>' |
                # th 'safety-relevant R&D')
                if (cg == "th" and pg == "td" and "<b>" not in cur
                        and re.fullmatch(r"(?:<p>)?<b>[^<]*</b>(?:</p>)?", pc.strip())):
                    cur = f"<b>{cur}</b>"
                # a continuation OPENING WITH A CHIP starts the next rated
                # item, as a chip opening a line does inside a cell
                chip_led = cur.startswith('<span class="chip">')
                prev_c = pc.rstrip()
                cur_plain = _visible(cur)
                prev_plain = _visible(prev_c)
                # flows on a lowercase continuation OR when the previous side
                # ends mid-sentence \u2014 'do not yet meet our | CB-2 threshold'
                # (p.115\u2192116) starts uppercase and still flows
                seam_flows = bool(re.match(r"[a-z(\u2018\u2019]", cur_plain)
                                  or (prev_plain and not re.search(
                                      r"[.!?:;\u2026\"\u201d')\]]$", prev_plain)))
                if force and flows[ci_] is not None:
                    seam_flows = flows[ci_]   # the tags' own P identity
                if chip_led and not force:
                    a2 = prev_c if prev_c.endswith("</p>") else f"<p>{prev_c}</p>"
                    b2 = cur if cur.startswith("<p>") else f"<p>{cur}</p>"
                    cells.append((pg, pa, a2[:-4] + seam_marker + "<br>" + b2[3:]))
                    seam_marker = ""
                    continue
                if force:
                    # a tagged cut row: one cell, its lines as printed — a
                    # paragraph boundary is a line break, as elsewhere in the
                    # table, not a <p> gap (Figure 3.43 'STEPS 1–6')
                    joined = (prev_c + seam_marker + (" " if seam_flows else seam_para) + cur)
                    seam_marker = ""
                    cells.append((pg, pa, joined))
                    continue
                # normalize BOTH sides to <p>-wrapped form first (a flat side
                # mixed with a block side renders spurious line breaks), then
                # a flowing seam merges prev's last <p> with cur's first
                a2 = prev_c if prev_c.endswith("</p>") else f"<p>{prev_c}</p>"
                b2 = cur if cur.startswith("<p>") else f"<p>{cur}</p>"
                if seam_flows:
                    joined = a2[:-4] + seam_marker + " " + b2[3:]
                else:
                    joined = a2 + seam_marker + b2
                seam_marker = ""   # first joined cell carries the marker
                cells.append((pg, pa, joined))
            out_parts[last_row_idx] = "<tr>" + "".join(
                f"<{g}{a}>{c}</{g}>" for g, a, c in cells) + "</tr>"
            rows_merged += 1
            continue
        out_parts.append(r)
        last_row_idx = len(out_parts) - 1
    merged_html = "".join(out_parts) if rows_merged else html
    return _split_inline_questions(_extend_rowspans_over_short_rows(merged_html))


def _grid_cells(rows: list[str]) -> list[list[tuple]]:
    """[(tag, attrs, content, col, rowspan, colspan)] per row, with each
    cell's grid column resolved past rowspans from earlier rows."""
    occupied: set = set()
    grid = []
    for ri, r in enumerate(rows):
        out, col = [], 0
        for tg, a, c in re.findall(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", r, re.S):
            while (ri, col) in occupied:
                col += 1
            rs = int((re.search(r'rowspan="(\d+)"', a) or [0, 1])[1])
            cs = int((re.search(r'colspan="(\d+)"', a) or [0, 1])[1])
            for dr in range(rs):
                for dc in range(cs):
                    occupied.add((ri + dr, col + dc))
            out.append((tg, a, c, col, rs, cs))
            col += cs
        grid.append(out)
    return grid


def _x_columns(oracle_page: dict, bbox: list) -> list[list]:
    """Candidate column sequences: the table's spans clustered by left edge
    (2pt), each top-down, PLUS the per-column reading regions — a cell whose
    line mixes x0s ('Uncertainties & verification:' bold lead + the rest of
    its line, gemini-4-argon p.89) is consecutive only in the latter."""
    spans = [s for s in _table_spans(oracle_page, bbox)
             if s["text"].strip() and s.get("zone") != "fnref"]
    by_x: dict[float, list] = {}
    for s in spans:
        key = next((k for k in by_x if abs(k - s["bbox"][0]) <= 2), None)
        by_x.setdefault(s["bbox"][0] if key is None else key, []).append(s)
    # CENTRED cells stack lines on a shared centre, not a left edge
    # ('Gemini 4 Argon' / '(Model C)', Table 3.4's header band p.44)
    by_cx: dict[float, list] = {}
    for s in spans:
        cx = (s["bbox"][0] + s["bbox"][2]) / 2
        key = next((k for k in by_cx if abs(k - cx) <= 3), None)
        by_cx.setdefault(cx if key is None else key, []).append(s)
    # ...and RIGHT-ALIGNED cells on a right edge ('Rated' / 'thoughts' /
    # '(N)', gemini-helium Table 3.2 p.35)
    by_x1: dict[float, list] = {}
    for s in spans:
        key = next((k for k in by_x1 if abs(k - s["bbox"][2]) <= 1), None)
        by_x1.setdefault(s["bbox"][2] if key is None else key, []).append(s)
    # the drawn vertical rules of a fully ruled table (the grid synthesis's
    # own test) mark its true column starts
    vr = None
    if _synthesize_ruled_table(oracle_page, bbox) is not None:
        vr = sorted({round(r[0], 1) for r in oracle_page.get("vrules", [])
                     if bbox[0] - 4 <= r[0] <= bbox[2] + 4})
    return ([sorted(c, key=lambda s: s["bbox"][1]) for c in by_x.values()]
            + _column_regions(spans, vr)
            + [sorted(c, key=lambda s: s["bbox"][1])
               for group in (by_cx, by_x1) for c in group.values() if len(c) > 1])


def _unique_col_run(sq: str, cols: list[list]) -> list | None:
    """The ONE consecutive span run (in any candidate sequence) spelling
    ``sq``, else None. The same spans found twice are one run."""
    hits = _col_runs(sq, cols)
    return hits[0] if len(hits) == 1 else None


def _col_runs(sq: str, cols: list[list]) -> list[list]:
    """Every distinct consecutive span run spelling ``sq``."""
    hits: dict = {}
    # zero-width marks are layout ('Gemini 4 Argon​' + '(Model C)', p.44);
    # docling's cell text never carries them
    sq = _INVISIBLE.sub("", sq)
    for col in cols:
        for st in range(len(col)):
            acc = ""
            for j in range(st, len(col)):
                acc += _squash(_INVISIBLE.sub("", col[j]["text"]))
                if len(acc) >= len(sq):
                    break
            if acc == sq:
                run = sorted(col[st:j + 1], key=lambda s: (s["bbox"][1], s["bbox"][0]))
                hits.setdefault(tuple(id(s) for s in run), run)
    return list(hits.values())


def _spans_text(spans: list) -> str:
    """Visible text of a cell's spans: lines in reading order, spans on a
    line joined by their gaps, lines by the wrap rule."""
    parts = []
    for ln in _line_lists(spans):
        t = ""
        for j, sp in enumerate(ln):
            if j and sp["bbox"][0] - ln[j - 1]["bbox"][2] > 0.5 and not t.endswith(" "):
                t += " "
            t += sp["text"]
        parts.append(t)
    return _join_wrapped(parts)


def _rules_crossing(rules: list, x0: float, x1: float, y_top: float, y_bot: float) -> list:
    """y of drawn horizontal rules spanning [x0, x1] between y_top..y_bot."""
    return [ry for rx0, ry, rx1, _ in rules
            if rx0 <= x0 + 2 and rx1 >= x1 - 2 and y_top <= ry <= y_bot]


def _rowspan_unruled_empties(html: str, bbox: list, oracle_page: dict) -> str:
    """A RULED table draws a line under every cell it closes; an empty cell
    with no rule between it and the cell above is that cell continuing
    (gemini-4-argon Table 3.1 p.18: 'Loss of Control' spans three rows,
    docling emits it over two empty cells). Ruled means the table draws an
    internal row rule somewhere (top/bottom borders alone don't count), so
    unruled and booktabs-style tables never qualify."""
    rules = [r for r in oracle_page.get("hrules", [])
             if bbox[0] - 3 <= r[0] and r[2] <= bbox[2] + 3
             and bbox[1] + 3 <= r[1] <= bbox[3] - 3]   # internal rules only
    if not rules:
        return html
    cols = _x_columns(oracle_page, bbox)
    rows = re.findall(r"<tr>.*?</tr>", html, re.S)
    grid = _grid_cells(rows)
    runs = [[_unique_col_run(_cell_sq(c), cols) if _cell_sq(c) else None
             for _, _, c, *_ in row] for row in grid]
    tops = [min((rn[0]["bbox"][1] for rn in rr if rn), default=None) for rr in runs]
    # owner[(row, col)] = (row, index) of the cell covering that grid slot
    owner = {}
    for ri, row in enumerate(grid):
        for ci, (_, _, _, col, rs, cs) in enumerate(row):
            for dr in range(rs):
                for dc in range(cs):
                    owner[(ri + dr, col + dc)] = (ri, ci)
    drop: set = set()
    span_add: dict = {}
    for ri in range(1, len(grid)):
        if tops[ri] is None:
            continue
        for ci, (_, a, c, col, rs, cs) in enumerate(grid[ri]):
            if _cell_sq(c) or rs != 1 or cs != 1 or "<" in c:
                continue
            up = owner.get((ri - 1, col))
            if up is None:
                continue
            ur, uc = up
            if (ur, uc) in drop:
                continue
            u_run = runs[ur][uc]
            if not u_run or grid[ur][uc][5] != 1:
                continue
            x0 = min(s["bbox"][0] for s in u_run)
            x1 = max(s["bbox"][2] for s in u_run)
            if _rules_crossing(rules, x0, x1, u_run[-1]["bbox"][3], tops[ri]):
                continue
            span_add[(ur, uc)] = span_add.get((ur, uc), 0) + 1
            drop.add((ri, ci))
            for k in range(rs):
                owner[(ri + k, col)] = (ur, uc)
    if not drop:
        return html
    out = html
    for ri, (r, row) in enumerate(zip(rows, grid)):
        cells = []
        for ci, (tg, a, c, col, rs, cs) in enumerate(row):
            if (ri, ci) in drop:
                continue
            if (ri, ci) in span_add:
                a = re.sub(r'\s*rowspan="\d+"', "", a) + f' rowspan="{rs + span_add[(ri, ci)]}"'
            cells.append(f"<{tg}{a}>{c}</{tg}>")
        out = out.replace(r, "<tr>" + "".join(cells) + "</tr>", 1)
    return out


_INVISIBLE = re.compile("[\u200b\u200c\u200d\u2060\ufeff\u00ad]")


def _visible_chars(text: str) -> Counter:
    """Letters and digits only: docling's glyph folding (curly quotes,
    dashes, risk-report p.113's '‚') is restored later by D41 and is not
    lost text — a deficit here means words actually went missing."""
    return Counter(ch for ch in _INVISIBLE.sub("", text) if ch.isalnum())


def _line_lists(spans: list) -> list[list]:
    """Spans grouped into visual lines (y-overlap), each left to right."""
    lines: list[list] = []
    for s in sorted(spans, key=lambda s: (s["bbox"][1], s["bbox"][0])):
        for ln in lines:
            a = ln[0]["bbox"]
            ov = min(a[3], s["bbox"][3]) - max(a[1], s["bbox"][1])
            if ov > 0.5 * min(a[3] - a[1], s["bbox"][3] - s["bbox"][1]):
                ln.append(s)
                break
        else:
            lines.append([s])
    for ln in lines:
        ln.sort(key=lambda s: s["bbox"][0])
    return lines


def _reproject_ruled_on_deficit(html: str, bbox: list, oracle_page: dict) -> str:
    """Docling can DROP source text while getting the table's shape right
    (gemini-4-argon p.154: '4 of 29 pdf cells matched neither a row nor a
    column band' — 'Write health.sh' and 'user bash' vanished, the rest
    landed in the wrong cells). When the table's visible characters fall
    short of the source AND the drawn rules form exactly docling's grid
    (every cell boundary drawn, no rule inside a merged cell), each span is
    re-assigned to the cell rectangle containing its centre. Anything less
    certain — no deficit, a grid that disagrees, a span outside every cell,
    a result that does not reproduce the source characters — leaves the
    HTML untouched."""
    import html as _h
    spans = [s for s in _table_spans(oracle_page, bbox)
             if _INVISIBLE.sub("", s["text"]).strip() and s.get("zone") != "fnref"]
    rows = re.findall(r"<tr>.*?</tr>", html, re.S)
    if not rows or not spans:
        return html
    grid = _grid_cells(rows)
    src = _visible_chars("".join(s["text"] for s in spans))
    have = _visible_chars("".join(_h.unescape(re.sub(r"<[^>]+>", "", c))
                                  for row in grid for _, _, c, *_ in row))
    if not (src - have):
        return html

    def inside(r):
        return (bbox[0] - 3 <= min(r[0], r[2]) and max(r[0], r[2]) <= bbox[2] + 3
                and bbox[1] - 3 <= min(r[1], r[3]) and max(r[1], r[3]) <= bbox[3] + 3)

    hr = [r for r in oracle_page.get("hrules", []) if inside(r)]
    vr = [r for r in oracle_page.get("vrules", []) if inside(r)]

    def lines_at(vals):
        out: list[float] = []
        for v in sorted(vals):
            if not out or v - out[-1] > 1.5:
                out.append(v)
        return out

    ys, xs = lines_at(r[1] for r in hr), lines_at(r[0] for r in vr)
    n_cols = max(col + cs for row in grid for _, _, _, col, _, cs in row)
    if len(ys) != len(rows) + 1 or len(xs) != n_cols + 1:
        return html

    def h_drawn(y, x0, x1):
        cov = sum(max(0.0, min(r[2], x1) - max(r[0], x0)) for r in hr if abs(r[1] - y) <= 1.5)
        return cov >= 0.8 * (x1 - x0)

    def v_drawn(x, y0, y1):
        cov = sum(max(0.0, min(r[3], y1) - max(r[1], y0)) for r in vr if abs(r[0] - x) <= 1.5)
        return cov >= 0.8 * (y1 - y0)

    def v_any(x, y0, y1):
        return any(abs(r[0] - x) <= 1.5 and min(r[3], y1) - max(r[1], y0) > 2 for r in vr)

    def h_any(y, x0, x1):
        return any(abs(r[1] - y) <= 1.5 and min(r[2], x1) - max(r[0], x0) > 2 for r in hr)

    rects = []
    for ri, row in enumerate(grid):
        for ci, (_, _, _, col, rs, cs) in enumerate(row):
            x0, x1, y0, y1 = xs[col], xs[col + cs], ys[ri], ys[ri + rs]
            if not (h_drawn(y0, x0, x1) and h_drawn(y1, x0, x1)
                    and v_drawn(x0, y0, y1) and v_drawn(x1, y0, y1)):
                return html
            if any(v_any(xs[k], y0, y1) for k in range(col + 1, col + cs)):
                return html
            if any(h_any(ys[k], x0, x1) for k in range(ri + 1, ri + rs)):
                return html
            rects.append(((ri, ci), (x0, y0, x1, y1)))
    owned: dict = {}
    for s in spans:
        cx, cy = (s["bbox"][0] + s["bbox"][2]) / 2, (s["bbox"][1] + s["bbox"][3]) / 2
        hit = [k for k, (x0, y0, x1, y1) in rects if x0 <= cx <= x1 and y0 <= cy <= y1]
        if len(hit) != 1:
            return html
        owned.setdefault(hit[0], []).append(s)
    texts = {key: _spans_text(ss) for key, ss in owned.items()}
    if _visible_chars("".join(texts.values())) != src:
        return html
    out = html
    for ri, (r, row) in enumerate(zip(rows, grid)):
        rebuilt = "<tr>" + "".join(
            f"<{tg}{a}>{_h.escape(texts.get((ri, ci), ''), quote=False)}</{tg}>"
            for ci, (tg, a, *_) in enumerate(row)) + "</tr>"
        out = out.replace(r, rebuilt, 1)
    return out


def _pad_dropped_empty_cells(html: str, bbox: list, oracle_page: dict) -> str:
    """Docling can drop an EMPTY cell, shifting a row's cells left
    (gemini-4-argon p.184: Table 5.2's page-top continuation came back as two
    cells under three drawn columns, so the seam merge refused it). Where
    the table draws full-height column rules, a plain row with fewer cells
    than drawn columns gets an empty cell in each column its text never
    touches — only when every cell's span run sits inside one distinct
    column."""
    vr = [r for r in oracle_page.get("vrules", [])
          if bbox[0] - 3 <= r[0] <= bbox[2] + 3
          and r[1] <= bbox[1] + 3 and r[3] >= bbox[3] - 3]
    xs: list[float] = []
    for x in sorted(r[0] for r in vr):
        if not xs or x - xs[-1] > 1.5:
            xs.append(x)
    # a row under an earlier rowspan legitimately has fewer cells (opus-5
    # Table 2.2.A): only span-free tables are read this way
    if len(xs) < 3 or re.search(r"(?:row|col)span=", html):
        return html
    bands = list(zip(xs, xs[1:]))
    cols = _x_columns(oracle_page, bbox)
    out = html
    for r in re.findall(r"<tr>.*?</tr>", html, re.S):
        tags = re.findall(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", r, re.S)
        if len(tags) >= len(bands) or any(a.strip() for _, a, _ in tags):
            continue
        slots = []
        for _, _, c in tags:
            sq = _cell_sq(c)
            run = _unique_col_run(sq, cols) if sq else None
            if run is None:
                break
            x0 = min(sp["bbox"][0] for sp in run)
            x1 = max(sp["bbox"][2] for sp in run)
            hit = [k for k, (a, b) in enumerate(bands) if a - 1 <= x0 and x1 <= b + 1]
            if len(hit) != 1:
                break
            slots.append(hit[0])
        else:
            if slots != sorted(set(slots)):
                continue
            tg = tags[0][0]
            cells = {k: f"<{t}{a}>{c}</{t}>" for k, (t, a, c) in zip(slots, tags)}
            rebuilt = "<tr>" + "".join(cells.get(k, f"<{tg}></{tg}>")
                                       for k in range(len(bands))) + "</tr>"
            out = out.replace(r, rebuilt, 1)
    return out


def _rehome_across_row_rules(html: str, bbox: list, oracle_page: dict) -> str:
    """Docling can cut a wrapped cell short and open the next row with its
    tail (gemini-4-argon p.18: '… absent additional' | 'mitigations, …
    human control. ML R&D acceleration …'). Where the table DRAWS its row
    rules, the rule is the boundary: when the head of a cell's span run lies
    above a horizontal rule crossing its column, the rest below it, and the
    cell directly above (same column, one row) ends just above that head
    with no rule between, the head belongs to the cell above."""
    import html as _h
    rules = [r for r in oracle_page.get("hrules", [])
             if bbox[0] - 3 <= r[0] and r[2] <= bbox[2] + 3
             and bbox[1] - 3 <= r[1] <= bbox[3] + 3]
    if not rules:
        return html
    cols = _x_columns(oracle_page, bbox)

    def run_of(sq):
        return _unique_col_run(sq, cols)

    def crossing(x0, x1, y_top, y_bot):
        return _rules_crossing(rules, x0, x1, y_top, y_bot)

    rows = re.findall(r"<tr>.*?</tr>", html, re.S)
    grid = _grid_cells(rows)
    contents = [[c for _, _, c, *_ in row] for row in grid]
    changed = False
    for ri in range(1, len(grid)):
        for bi, (_, _, bc, col, rs, cs) in enumerate(grid[ri]):
            above = [(ai, cell) for ai, cell in enumerate(grid[ri - 1])
                     if cell[3] == col and cell[4] == 1 and cell[5] == cs]
            if len(above) != 1:
                continue
            ai, _ = above[0]
            a_sq, b_sq = _cell_sq(contents[ri - 1][ai]), _cell_sq(contents[ri][bi])
            if not a_sq or not b_sq:
                continue
            a_run, b_run = run_of(a_sq), run_of(b_sq)
            if not a_run or not b_run or a_run[-1]["bbox"][3] > b_run[0]["bbox"][1]:
                continue
            x0 = min(s["bbox"][0] for s in a_run + b_run)
            x1 = max(s["bbox"][2] for s in a_run + b_run)
            if crossing(x0, x1, a_run[-1]["bbox"][3] - 1, b_run[0]["bbox"][1] + 1):
                continue   # a rule already separates the cells: docling was right
            cut = next((k for k in range(1, len(b_run))
                        if crossing(x0, x1, b_run[k - 1]["bbox"][3] - 1,
                                    b_run[k]["bbox"][1] + 1)), None)
            if cut is None:
                continue
            contents[ri - 1][ai] = _h.escape(_spans_text(a_run + b_run[:cut]), quote=False)
            contents[ri][bi] = _h.escape(_spans_text(b_run[cut:]), quote=False)
            changed = True
    if not changed:
        return html
    out = html
    for r, row, cells in zip(rows, grid, contents):
        rebuilt = "<tr>" + "".join(f"<{tg}{a}>{c}</{tg}>"
                                   for (tg, a, *_), c in zip(row, cells)) + "</tr>"
        out = out.replace(r, rebuilt, 1)
    return out


def _cut_at_rules(chain: list, hrules: list) -> list[list]:
    """The chain in pieces, cut where a drawn rule runs between two lines:
    those are two rows, however close (claude-opus-4-6 p.26)."""
    parts = [chain[:1]]
    for a, b in zip(chain, chain[1:]):
        mid = (a["bbox"][1] + b["bbox"][1] + b["bbox"][3] + a["bbox"][3]) / 4
        x = (b["bbox"][0] + b["bbox"][2]) / 2
        ruled = any(abs(r[1] - mid) < (b["bbox"][1] - a["bbox"][3]) / 2 + 2
                    and r[0] <= x <= r[2] for r in hrules)
        if ruled:
            parts.append([])
        parts[-1].append(b)
    return parts


def _merge_fragment_rows(html: str, bbox: list, oracle_page: dict) -> str:
    """Docling splits one tall logical row into several <tr>s (welfare
    interview tables: a 4-line question becomes a row + fragment rows, often
    with fragments landing in the WRONG columns). A fragment cell's text is a
    mid-chain run of some column chain whose PREFIX is an existing cell of
    the previous row: merge it into that cell and drop the fragment row."""
    spans = [s for s in _table_spans(oracle_page, bbox)
             if s["text"].strip() and s.get("zone") != "fnref"]
    chains = [part for ch in _column_chains(spans, oracle_page.get("fills", []))
              for part in _cut_at_rules(ch, oracle_page.get("hrules", []))]
    if not chains:
        return html
    rows = re.findall(r"<tr>.*?</tr>", html, re.S)
    out_rows = []
    for r in rows:
        tags = re.findall(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", r, re.S)
        frags = [_cell_sq(c) for _, _, c in tags if _cell_sq(c)]
        merged_all = bool(frags) and out_rows and not any(
            "rowspan" in a or "colspan" in a for _, a, _ in tags)
        if merged_all:
            prev = re.findall(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", out_rows[-1], re.S)
            prev_cells = [c for _, _, c in prev]
            plan = []  # (prev_cell_idx, full_text)
            for f in frags:
                hit = None
                for ch in chains:
                    accs = [""]
                    for s in ch:
                        accs.append(accs[-1] + _squash(s["text"]))
                    for k in range(1, len(ch)):
                        for m in range(k + 1, len(ch) + 1):
                            if accs[m][len(accs[k]):] != f:
                                continue
                            for ci, pc in enumerate(prev_cells):
                                if _cell_sq(pc) == accs[k]:
                                    cand = (ci, _join_wrapped(
                                        x["text"] for x in ch[:m]))
                                    hit = cand if hit is None else hit
                    if hit:
                        break
                if not hit:
                    merged_all = False
                    break
                plan.append(hit)
            if merged_all and len({ci for ci, _ in plan}) == len(plan):
                import html as _h
                for ci, full in plan:
                    prev_cells[ci] = _h.escape(full, quote=False)
                out_rows[-1] = "<tr>" + "".join(
                    f"<{tg}{a}>{c}</{tg}>"
                    for (tg, a, _), c in zip(prev, prev_cells)) + "</tr>"
                continue
        out_rows.append(r)
    if len(out_rows) == len(rows):
        return html
    # reassemble in order, preserving everything outside the rows
    out = html
    for r in rows:
        pass
    body = "".join(out_rows)
    return re.sub(r"(<tbody>).*(</tbody>)", lambda m: m.group(1) + body + m.group(2), html, flags=re.S) \
        if "<tbody>" in html else re.sub(r"(<table[^>]*>).*(</table>)", lambda m: m.group(1) + body + m.group(2), html, flags=re.S)


def _split_glued_cells(html: str, bbox: list, oracle_page: dict) -> str:
    """Docling sometimes glues two cells' values into one cell, leaving an
    empty cell in the row ('88.1 97.5' | '' — p.85 Sonnet row). When a glued
    cell's text equals the concatenation of exactly two oracle spans and the
    row has exactly one empty cell, split by span x-order."""
    spans = [s for s in _table_spans(oracle_page, bbox) if s.get("zone") != "fnref"]
    sq = {_squash(s["text"]): s for s in spans}
    out = html
    for r in re.findall(r"<tr>.*?</tr>", html, re.S):
        tags = re.findall(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", r, re.S)
        empties = [i for i, (_, _, c) in enumerate(tags) if not _cell_sq(c)]
        if len(empties) != 1:
            continue
        for i, (tg, attr, c) in enumerate(tags):
            plain = _cell_sq(c)
            if not plain or i == empties[0]:
                continue
            parts = plain.split()  # squash removed spaces; split won't work —
            # find a 2-span partition instead
            hit = None
            for k1, s1 in sq.items():
                if plain.startswith(k1) and plain[len(k1):] in sq:
                    hit = (s1, sq[plain[len(k1):]])
                    break
            if not hit:
                continue
            a, b2 = sorted(hit, key=lambda s: s["bbox"][0])
            # the two pieces must be SIDE BY SIDE (different columns): two
            # stacked lines are one wrapped cell, not a glue (p.253 Gemini)
            if b2["bbox"][0] < a["bbox"][2] - 2:
                continue
            # and in READING order: the cell's prefix piece is the LEFT one.
            # The squash index keeps one span per text, so the prefix of a
            # wrapped header ('Attack success rate' / 'without PI probes')
            # resolved to the NEIGHBOURING column's identical first line,
            # which sits to the right and passed the side-by-side test —
            # the header corner's empty cell then swallowed the second line
            # (fable-5.1 p.88 Table 5.2.2.3.A)
            if hit[0] is not a:
                continue
            cells = [c2 for _, _, c2 in tags]
            # place by x-order: glued cell gets the piece nearer its column,
            # empty cell gets the other — empty left of glued => takes the
            # left span
            left_first = empties[0] < i
            cells[i] = b2["text"].strip() if left_first else a["text"].strip()
            cells[empties[0]] = a["text"].strip() if left_first else b2["text"].strip()
            rebuilt = "<tr>" + "".join(
                f"<{tg2}{at2}>{c2}</{tg2}>" for (tg2, at2, _), c2 in zip(tags, cells)) + "</tr>"
            out = out.replace(r, rebuilt, 1)
            break
    return out


def _inject_fnrefs(html: str, bbox: list, oracle_page: dict) -> str:
    """Footnote refs inside tables: docling drops superscripts, so re-attach
    `<sup>[^N]</sup>` after the nearest-left text of each in-table ref span
    (the FN1 major: refs 11/12/28/29 in the safeguards/capabilities tables)."""
    spans = list(_table_spans(oracle_page, bbox))
    out = html
    for ref in spans:
        if ref.get("zone") != "fnref":
            continue
        n = ref["text"].strip()
        rb = ref["bbox"]
        left = [s for s in spans
                if s.get("zone") == "body" and s["bbox"][2] <= rb[0] + 2
                and min(s["bbox"][3], rb[3]) - max(s["bbox"][1], rb[1]) > 0]
        if not left:
            continue
        # the line the superscript SITS ON wins over a line above that only
        # grazes its top (sabotage-risk-report-claude-opus-4-6 p.43: ref 13
        # after '…will still be covered.' went to '…qualitatively similar
        # to', whose right edge reached 1pt further)
        def sits_on(s):
            ov = min(s["bbox"][3], rb[3]) - max(s["bbox"][1], rb[1])
            return ov >= 0.5 * (rb[3] - rb[1])
        anchor = max(left, key=lambda s: (sits_on(s), s["bbox"][2]))["text"].strip()
        if not anchor:
            continue
        # an ORPHAN ref (oracle-tagged: no def anywhere in the document) is a
        # source artifact — render the superscript digits, not a dangling [^N]
        sup = f"<sup>{n}</sup>" if ref.get("orphan") else f"<sup>[^{n}]</sup>"
        # absorb a stray literal digit docling captured from the superscript
        # ('GDPval-AA 29' -> 'GDPval-AA<sup>[^29]</sup>')
        # the same words may stand in several cells, each with a ref of its own
        # ('… subset of 1M 16' twice, claude-opus-4-6 p.31): the first that has
        # none yet
        words, digits, end = re.escape(anchor), re.escape(n), r"(?![^<]*</sup>)"
        for pat in (rf"({words})\s*{digits}\b(?!\s*<sup>){end}", rf"({words})(?!\s*<sup>){end}",
                    rf"({words})(?:\s*{digits}\b)?{end}"):
            out, k = re.subn(pat, lambda m: m.group(1) + sup, out, count=1)
            if k:
                break
    # a stray literal digit can survive BEHIND a closing tag the absorb
    # above can't see ('<b>X<sup>[^3]</sup></b> 3'): drop it
    out = re.sub(r"(<sup>\[?\^?(\d+)\]?</sup>)((?:</\w+>)*)\s*\2\b", r"\1\3", out)
    return out


def _inject_links(html: str, bbox: list, oracle_page: dict) -> str:
    """Hyperlinks inside tables: docling emits cell text only, so links whose
    rects fall inside the table bbox are re-attached by wrapping their anchor
    text in <a> (risk-report L1 class: exec-summary and model-list tables).
    URI links keep their target; goto links carry the DEST placeholder that
    run.py resolves to a heading anchor, same as body links. Anchor matching
    is whitespace/tag-tolerant — clip-text anchors arrive space-mashed
    ('ProjectGlasswing') while docling cells keep the spaces — and stays
    inside ONE cell so a wrap can never straddle a td boundary."""
    import html as _h

    def _sq(s):
        return re.sub(r"[^A-Za-z0-9]", "", s)

    def _row_ctx(rect):
        # squashed text left/right of the rect on its visual row — the
        # disambiguator when the same anchor words appear in several cells
        # (p.12 'relevant threat actors' lives in two rows of Table 1.2.C)
        y0, y1 = rect[1], rect[3]
        row = sorted((s for s in oracle_page["spans"]
                      if min(s["bbox"][3], y1) - max(s["bbox"][1], y0) > 2),
                     key=lambda s: s["bbox"][0])
        pre = "".join(s["text"] for s in row if s["bbox"][2] <= rect[0] + 1)
        post = "".join(s["text"] for s in row if s["bbox"][0] >= rect[2] - 1)
        return _sq(pre), _sq(post)

    def _rect_text(rect):
        # the text a link rect covers, from the spans it holds
        return "".join(s["text"] for s in sorted(
            (s for s in oracle_page["spans"]
             if s["bbox"][0] >= rect[0] - 1.5 and s["bbox"][2] <= rect[2] + 1.5
             and min(s["bbox"][3], rect[3]) - max(s["bbox"][1], rect[1])
             > 0.5 * (s["bbox"][3] - s["bbox"][1])),
            key=lambda s: s["bbox"][0]))

    links = []
    for l in oracle_page["links"]["uri"] + oracle_page["links"]["goto"]:
        every = l.get("rects") or []
        rects = [r for r in every
                 if min(r[2], bbox[2]) - max(r[0], bbox[0]) > 1
                 and min(r[3], bbox[3]) - max(r[1], bbox[1]) > 1]
        if not rects:
            continue
        anchor = l.get("anchor") or ""
        if len(rects) < len(every):
            # the oracle merges a page's same-URI annotations: only the rects
            # INSIDE the table name this table's anchor (aird-risk-update-
            # 2026-12 p.25: 'here' and 'archive of previous goals' in the
            # prose above, 'Updated' in the cell, one concatenated string
            # that no cell can hold)
            inside = "".join(_rect_text(r) for r in rects)
            if _sq(inside) and _sq(inside) in _sq(anchor):
                anchor = inside
        chars = [c for c in anchor if not c.isspace()]
        if not chars:
            continue
        target = l.get("uri") or "DEST:{}:{}".format(
            l.get("dest_page", 0), int(l.get("dest_y", -1)))
        sep = r"(?:\s|<[^>]+>)*"

        def esc(c):
            # docling cells hold HTML — entity-escape tolerant matching
            # ('Fable 5 &amp; Mythos 5' vs the anchor's literal '&')
            return {"&": "(?:&amp;|&)", "<": "(?:&lt;|<)", ">": "(?:&gt;|>)"}.get(c) or re.escape(c)
        # the oracle merges same-URI annots per page, CONCATENATING their
        # anchors — two identical links in one table (the p.183 'Fable 5 &
        # Mythos 5 System Card' rows) arrive as one doubled string that can
        # never match. A k-fold periodic anchor is k instances of its unit.
        text_all = "".join(chars)
        n_inst = next((k for k in (2, 3, 4)
                       if len(text_all) % k == 0
                       and text_all == text_all[: len(text_all) // k] * k), 1)
        unit = text_all[: len(text_all) // n_inst]
        # each instance keeps its OWN rects, so its row context names its
        # occurrence even when two sit in one cell (aird-risk-update-2026-12
        # p.49: 'bug bounty' linked twice in a page-tall cell)
        per = len(rects) // n_inst if len(rects) % n_inst == 0 else 0
        for k in range(n_inst):
            own = rects[k * per:(k + 1) * per] if per else rects
            pre, _ = _row_ctx(own[0])
            _, post = _row_ctx(own[-1])
            links.append({"pat": re.compile(sep.join(esc(c) for c in unit)),
                          "target": target, "sq": _sq(unit),
                          "pre": pre[-10:], "post": post[:10],
                          # a one- or two-character anchor ('Sections 2 and
                          # 3.2', gemini-4-neon p.11) names no place by itself:
                          # both of its row neighbours must agree
                          "short": len(chars) < 3})
    if not links:
        return html

    cells = list(re.finditer(r"(<t[hd][^>]*>)(.*?)(</t[hd]>)", html, re.S))
    inners = [m.group(2) for m in cells]

    def _cell_sq(i):
        return _sq(_h.unescape(re.sub(r"<[^>]+>", "", inners[i])))

    for lk in links:
        # candidate cells containing the anchor; row context outranks bare
        # containment so the link lands in ITS cell, not a lookalike
        cands = [i for i in range(len(inners)) if lk["sq"] in _cell_sq(i)]
        scored = sorted(
            cands,
            key=lambda i: (0 if ((lk["pre"] and lk["pre"] + lk["sq"] in _cell_sq(i))
                                 or (lk["post"] and lk["sq"] + lk["post"] in _cell_sq(i)))
                           else 1, i))
        for i in scored:
            free = [mm for mm in lk["pat"].finditer(inners[i])
                    if inners[i][:mm.start()].count("<a ")
                    <= inners[i][:mm.start()].count("</a>")]   # not already linked
            if not free:
                continue

            def _occ(mm):
                # the occurrence whose own neighbours are the rect's row
                # neighbours (aird-risk-update-2026-12 p.47: 'Constitution'
                # is linked at '… stays in sync with what we use internally',
                # not at its first mention)
                before = _sq(_h.unescape(re.sub(r"<[^>]+>", "", inners[i][:mm.start()])))
                after = _sq(_h.unescape(re.sub(r"<[^>]+>", "", inners[i][mm.end():])))
                return -(bool(lk["pre"]) and before.endswith(lk["pre"])) \
                    - (bool(lk["post"]) and after.startswith(lk["post"]))
            mm = min(free, key=_occ)
            if lk["short"] and _occ(mm) > -2:
                continue
            inners[i] = (inners[i][:mm.start()] + f'<a href="{lk["target"]}">'
                         + mm.group(0) + "</a>" + inners[i][mm.end():])
            break
    out, pos = [], 0
    for i, m in enumerate(cells):
        out.append(html[pos:m.start()])
        out.append(m.group(1) + inners[i] + m.group(3))
        pos = m.end()
    out.append(html[pos:])
    return "".join(out)


def _restyle_cells(html: str, bbox: list, oracle_page: dict) -> str:
    """Recover bold (best-score) and underline (second-best, FL-09) styling
    from oracle facts. Cells are segmented GEOMETRICALLY: each row's y-band
    yields its candidate spans (plus wrapped/sub-line continuations), each
    cell's text is greedily split into those spans, and every segment is
    styled by its own span's flags — a bold '97.88%' inside the cell
    '97.88% (± 0.66%)' gets <b> on just the bold part."""
    spans = [s for s in _table_spans(oracle_page, bbox) if s.get("zone") != "fnref"]
    rules = oracle_page.get("rules", [])
    # bold only signifies when it DEVIATES from the table's dominant weight:
    # some tables (2.2.1.A) are set entirely in Lora-Bold, where the visual
    # weight reads regular and 'bold' carries no information (owner-flagged).
    # white header text excluded from the count (the 4.4.2 regression)
    boldish = [s for s in spans
               if s["text"].strip() and s.get("color") not in ("#ffffff", "#faf9f5")]
    bold_share = sum(1 for s in boldish if s.get("bold")) / max(1, len(boldish))
    # suppress only NEAR-UNIFORM bold (the all-Lora-Bold case): a table with
    # bold row labels + bold best scores can reach ~0.6 share and its bolds
    # are exactly the legend's promise (p.82/98 missing-bold cluster). A
    # table whose scores are ALL tied at best is bold nearly throughout too
    # (opus-5-6 Table 4.4.3.A p.81, share 0.935) — any regular-weight body
    # text ('0.33% (± 0.46%)') proves the weight is a choice there
    has_regular = any(not s.get("bold") and _INVISIBLE.sub("", s["text"]).strip()
                      for s in boldish)
    bold_signifies = bold_share < 0.9 or has_regular

    def highlight_of(s):
        """Span class of a meaningful highlight fill under the span's centre."""
        if not HIGHLIGHT_FILLS:
            return None
        cx, cy = (s["bbox"][0] + s["bbox"][2]) / 2, (s["bbox"][1] + s["bbox"][3]) / 2
        for f in oracle_page.get("fills", []) + oracle_page.get("pills", []):
            fb = f["bbox"]
            if (f.get("color") in HIGHLIGHT_FILLS
                    and fb[0] <= cx <= fb[2] and fb[1] <= cy <= fb[3]):
                return HIGHLIGHT_FILLS[f["color"]]
        return None

    def chip_of(s) -> bool:
        """The span sits in a chip pill (its centre inside a chip-colour pill)."""
        if not CHIP_FILLS:
            return False
        cx, cy = (s["bbox"][0] + s["bbox"][2]) / 2, (s["bbox"][1] + s["bbox"][3]) / 2
        return any(p.get("color") in CHIP_FILLS
                   and p["bbox"][0] <= cx <= p["bbox"][2] and p["bbox"][1] <= cy <= p["bbox"][3]
                   for p in oracle_page.get("pills", []))

    def underlined(s):
        sb = s["bbox"]
        # LINKED text is underlined by link styling, never a word underline
        # (body text already guards this; cells didn't) — the double markup
        # '<u><a …>' painted a second underline in the cell's text color
        # over the link's own (SLEIGHT-Bench, owner-flagged)
        scy = (sb[1] + sb[3]) / 2
        for lk in oracle_page["links"]["uri"] + oracle_page["links"]["goto"]:
            for lr in lk.get("rects", []):
                if (lr[1] - 1 <= scy <= lr[3] + 1
                        and min(sb[2], lr[2]) - max(sb[0], lr[0]) > 0.5 * (sb[2] - sb[0])):
                    return False
        for ru in rules:
            rb = ru["bbox"]
            if (sb[3] - 2.5 <= rb[1] <= sb[3] + 5.0
                    and min(sb[2], rb[2]) - max(sb[0], rb[0]) > 0.5 * (sb[2] - sb[0])
                    and (rb[2] - rb[0]) < (sb[2] - sb[0]) * 3 + 24
                    # a rule overhanging the span >12pt on BOTH sides is a
                    # CELL border under a dense row (the p.182 'Mythos
                    # Preview' false underline), never a word underline
                    and not (rb[0] < sb[0] - 12 and rb[2] > sb[2] + 12)
                    # likewise a rule well BELOW the baseline that starts at
                    # the cell's edge, an inset left of its text (opus-4-8
                    # p.18 'synthesizing a virus?' over the row border)
                    and not (rb[0] < sb[0] - 4 and rb[1] > sb[3] + 2)):
                # width guard: word underlines hug their word; a table-width
                # row border under a TALL row false-fired ('2/14' on p.96)
                return True
        return False

    chip_pills = [p["bbox"] for p in oracle_page.get("pills", [])
                  if CHIP_FILLS and p.get("color") in CHIP_FILLS]
    spans_xy = _row_spans_xy(oracle_page, bbox)
    # column left edges (x0 clusters with >=3 members), for the stacked-line
    # reflow test: a cell's usable width runs to the NEXT column's edge
    _cl: dict[float, int] = {}
    for s in spans:
        k2 = next((k for k in _cl if abs(k - s["bbox"][0]) <= 2), s["bbox"][0])
        _cl[k2] = _cl.get(k2, 0) + 1
    col_edges = sorted(k for k, n in _cl.items() if n >= 3)
    out = html
    seen_rows: dict[str, int] = {}   # key -> prior HTML rows containing it
    for r in re.findall(r"<tr>.*?</tr>", html, re.S):
        tags = re.findall(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", r, re.S)
        plain = [_cell_sq(c) for _, _, c in tags]
        band = _row_band(plain, spans_xy, ordinal=seen_rows, majority=True)
        for p in set(p for p in plain if p):
            seen_rows[p] = seen_rows.get(p, 0) + 1
        if band is None:
            continue
        # row's spans: in band, plus wrapped/sub-line continuations hanging
        # below a member (the small '± 1.4%' second line). Absorb to a
        # FIXPOINT: a 3-pass cap only reached ~4 stacked lines, leaving the
        # tall passage cells of the constitution-edits table (pp.140-141)
        # unsegmentable — their docling glyph folds then survived (D41)
        chosen = [s for s in spans if s["text"].strip()
                  and band[0] <= (s["bbox"][1] + s["bbox"][3]) / 2 <= band[1]]
        grew = True
        while grew:
            grew = False
            for s in spans:
                if s in chosen or not s["text"].strip():
                    continue
                sb = s["bbox"]
                if any(min(sb[2], m["bbox"][2]) - max(sb[0], m["bbox"][0]) > 0
                       and -1 <= sb[1] - m["bbox"][3] < 9 for m in chosen):
                    chosen.append(s)
                    grew = True
                # a small-tier bracket drawn as its own run hard against a
                # member on the member's line: in a CENTRED column the longer
                # lower line hangs outside everything above it (claude-haiku-
                # 5-5 p.111 '(' | 'xhigh' | ')' under '45.8')
                elif (s["text"].strip() in ("(", ")")
                        and s.get("size", 0) <= max(m.get("size", 0) for m in chosen) - 1.5
                        and any(abs((sb[1] + sb[3]) - (m["bbox"][1] + m["bbox"][3])) <= 2
                                and (abs(sb[2] - m["bbox"][0]) <= 0.5
                                     or abs(sb[0] - m["bbox"][2]) <= 0.5)
                                for m in chosen)):
                    chosen.append(s)
                    grew = True
                # the text a chip pill introduces starts AT the pill's right
                # edge on its line (Table 6.A 'Moderate ▾' | 'Limited trust
                # in overall'): it belongs to the chip's cell even where no
                # line above overlaps it
                elif any(abs(sb[0] - pr[2]) <= 1.5 and pr[1] - 1 <= (sb[1] + sb[3]) / 2 <= pr[3] + 1
                         for pr in chip_pills
                         if any(pr[0] <= (m["bbox"][0] + m["bbox"][2]) / 2 <= pr[2]
                                and pr[1] <= (m["bbox"][1] + m["bbox"][3]) / 2 <= pr[3]
                                for m in chosen)):
                    chosen.append(s)
                    grew = True
        # pool: squash key -> span instances in x-order (cells consume L->R)
        pool: dict[str, list] = {}
        for s in sorted(chosen, key=lambda s: (s["bbox"][0], s["bbox"][1])):
            pool.setdefault(_squash(s["text"]), []).append(s)
        used: dict[str, int] = {}
        # one span can GLUE two cells' text across columns ('99.96% (± 0.04%)
        # 0.51% (± 0.25%)', p.77 4.2.A): split it at the cell boundary into
        # virtual instances with proportional bboxes so segmentation matches
        # and the underline rule sees the correct half-width
        for p2 in plain:
            if not p2 or p2 in pool:
                continue
            for key in list(pool):
                if key.startswith(p2) and len(key) > len(p2) and pool[key]:
                    inst = pool[key].pop(0)
                    if not pool[key]:
                        del pool[key]
                    raw = inst["text"]
                    ridx = [j for j, ch in enumerate(raw) if not ch.isspace()]
                    cut_r = ridx[len(p2) - 1] + 1
                    sb = inst["bbox"]
                    cut_x = sb[0] + (sb[2] - sb[0]) * cut_r / max(1, len(raw))
                    left = {**inst, "text": raw[:cut_r],
                            "bbox": [sb[0], sb[1], cut_x, sb[3]]}
                    right = {**inst, "text": raw[cut_r:],
                             "bbox": [cut_x, sb[1], sb[2], sb[3]]}
                    pool.setdefault(p2, []).append(left)
                    if _squash(raw[cut_r:]):
                        pool.setdefault(_squash(raw[cut_r:]), []).append(right)
                    break
        # fnref digits docling baked into cell text ('LLM training3') are
        # consumable but unstyled; _inject_fnrefs converts them to <sup> later
        fn_keys = {_squash(s["text"]) for s in _table_spans(oracle_page, bbox)
                   if s.get("zone") == "fnref" and _squash(s["text"])}

        def segment(sq):
            """Greedy longest-prefix split of a cell's squash into pool keys
            (baked-in footnote digits pass through unstyled)."""
            segs, pos = [], 0
            while pos < len(sq):
                best = None
                for k in pool:
                    if k and sq.startswith(k, pos) and (best is None or len(k) > len(best)):
                        best = k
                if best is None:
                    for k in fn_keys:
                        if sq.startswith(k, pos):
                            best = k
                            break
                if best is None:
                    return None
                segs.append(best)
                pos += len(best)
            return segs

        cells = [c for _, _, c in tags]
        changed = False
        import html as _h
        for i, (c, p2) in enumerate(zip(cells, plain)):
            if not p2 or "<" in c:
                continue
            segs = segment(p2)
            if not segs:
                continue
            # positions live in DECODED text: mapping over the escaped cell
            # shifted every boundary 4 chars per '&amp;' ('<b>amp; contin</b>')
            c_dec = _h.unescape(c)
            raw_idx = [j for j, ch in enumerate(c_dec) if not ch.isspace()]
            pieces, cur, sq_pos = [], 0, 0
            prev_inst = None
            cell_insts, brk_bounds, tier_breaks, blank_breaks = [], [], [], []
            for k in segs:
                if k not in pool:   # baked-in fnref digit: pass through
                    st, en = raw_idx[sq_pos], raw_idx[sq_pos + len(k) - 1] + 1
                    sq_pos += len(k)
                    pieces.append(c_dec[cur:en])
                    cur = en
                    continue
                # an EXHAUSTED key reuses its last instance for geometry, but
                # that instance's style is another cell's: a duplicate value
                # drawn as split spans ('9' + '9.4', gemini-4-carbon p.61)
                # took its twin's bold
                reused = used.get(k, 0) >= len(pool[k])
                idx = min(used.get(k, 0), len(pool[k]) - 1)
                inst = pool[k][idx]
                # the instance must sit in the cell's own COLUMN: when it
                # lies wholly outside the column of the cell's previous span
                # and a later unused instance does not, take that one
                # (risk-report-2026-02 p.11: column 4's 'Opus 4.6, our most'
                # took column 2's instance, and the jump read as a blank line)
                if prev_inst is not None and not reused:
                    _cy = lambda i: (i["bbox"][1] + i["bbox"][3]) / 2

                    def _in_col(i, ref=prev_inst):
                        # overlapping the previous span's x-range, or running
                        # straight on from it along the same line
                        return (min(i["bbox"][2], ref["bbox"][2]) - max(i["bbox"][0], ref["bbox"][0]) > 0
                                or (abs(_cy(i) - _cy(ref)) < 3
                                    and -2 <= i["bbox"][0] - ref["bbox"][2] <= 3))

                    def _after(i, ref=prev_inst):
                        if abs(_cy(i) - _cy(ref)) < 3:
                            return i["bbox"][0] >= ref["bbox"][2] - 2
                        return _cy(i) > _cy(ref)
                    # ...and of a key repeated INSIDE the cell, the next one in
                    # reading order (p.53 '5⨉' twice: the pool's x-order handed
                    # the second line's '⨉' to the first)
                    cands = [j for j in range(idx, len(pool[k]))
                             if _in_col(pool[k][j]) and _after(pool[k][j])]
                    if cands:
                        best = min(cands, key=lambda j: (round(_cy(pool[k][j])), pool[k][j]["bbox"][0]))
                        if best != idx and (not _in_col(inst) or not _after(inst)
                                            or (round(_cy(pool[k][best])), pool[k][best]["bbox"][0])
                                            < (round(_cy(inst)), inst["bbox"][0])):
                            pool[k][idx], pool[k][best] = pool[k][best], pool[k][idx]
                            inst = pool[k][idx]
                used[k] = used.get(k, 0) + 1
                if reused:
                    inst = {**inst, "bold": False, "italic": False}
                wraps = []
                # single ALNUM segments can carry style (the wrapped '5' of
                # 'Mythos 5' lost its bold to a len>=2 guard); lone
                # punctuation stays unstyled — UNLESS it is the whole cell
                # (fable p.252 bolds two placeholder dashes, final sweep)
                styleable = len(k) >= 2 or k.isalnum() or k == p2
                if inst.get("bold") and bold_signifies and styleable:
                    wraps.append(("<b>", "</b>"))
                if inst.get("italic") and styleable:
                    # bold-italic sub-labels ('(Helpful-only)', pp.71/148)
                    # keep their slant (D42)
                    wraps.append(("<i>", "</i>"))
                if underlined(inst) and styleable:
                    wraps.append(("<u>", "</u>"))
                hl = highlight_of(inst)
                if hl and styleable:
                    wraps.append((f'<span class="{hl}">', "</span>"))
                # a run set >=1.5pt below the cell's lead size is a QUIETER
                # TIER — the header parenthetical '(refusal rate)' /
                # '(median campaign execution score…)' (owner-spotted,
                # pp.69/71 family). <small> is outermost.
                lead_size = (cell_insts[0] if cell_insts else inst).get("size", 0)
                # (closing punctuation the column pushed onto its own line stays
                # in its tier: claude-fable-5 p.251 '(single-agent' | ')')
                closes = (k in ")].,;:" and prev_inst is not None
                          and prev_inst.get("size") == inst.get("size"))
                # (and so does an opening bracket drawn apart from the run it
                # opens: claude-haiku-5-5 p.111 '(' | 'max' | ')')
                opens = k in "([" and cell_insts
                if (styleable or closes or opens) and inst.get("size", 0) <= lead_size - 1.5:
                    wraps.append(("<small>", "</small>"))
                # a chip pill's label is a chip, outermost (the renderer colours
                # it from the label, as it does a prose :chip[…])
                if styleable and chip_of(inst):
                    wraps.append(('<span class="chip">', "</span>"))
                st, en = raw_idx[sq_pos], raw_idx[sq_pos + len(k) - 1] + 1
                sq_pos += len(k)
                # emit the SPAN's text, not docling's: restores characters
                # docling folds (em-dashes, curly quotes) wherever the cell
                # is fully matchable
                seg_text = _h.escape(inst["text"].strip(), quote=False)
                for o, cl in wraps:
                    seg_text = o + seg_text + cl
                gap = c_dec[cur:st]
                if pieces and prev_inst is not None:
                    # at a LINE BREAK between segments: a wrapped version
                    # number rejoins without a space ('GPT-5.' / '5'); any
                    # other glued break gets one ('...1 h eq.200x...')
                    line_break = inst["bbox"][1] > prev_inst["bbox"][3] - 2
                    if line_break:
                        # version wrap = DIGIT-dot then digit ('GPT-5.'/'5');
                        # letter-dot is a sentence stack ('h eq.'/'200x...')
                        tail = re.sub(r"<[^>]+>", "", pieces[-1])
                        head = re.sub(r"<[^>]+>", "", seg_text)[:1]
                        # and an ordinary wrap keeps its line's closing space:
                        # 'Argon: 0.49. ' | '3.8 Flash: 4.07' is two results
                        # (gemini-4-hydrogen p.26)
                        wrap_join = (bool(re.search(r"(\d\.|-)$", tail)) and head.isdigit()
                                     and not prev_inst["text"][-1:].isspace())
                        # a word the column width broke MID-WORD: Google Docs
                        # ends every ordinary wrapped line with its space,
                        # these with a letter ('Self-exfiltratio' | 'n and',
                        # alignment-risk-update-claude-mythos-preview p.46;
                        # 'General-purpo' | 'se', risk-report-2026-02 p.104)
                        split_word = (prev_inst["text"][-1:].isalpha()
                                      and tail[-1:].isalpha()
                                      and inst["text"][:1].islower())
                        # or pushed closing punctuation off the end of
                        closing = (not prev_inst["text"][-1:].isspace()
                                   and inst["text"][:1] in ")].,;:")
                        if wrap_join or split_word or closing:
                            gap = ""
                        else:
                            gap = gap or " "
                            # a BLANK LINE inside the cell (full line-height
                            # gap — '80% (Claude Opus 5)' | gap | '12–65%
                            # (other models)', constitution table
                            # edit-frequency column, owner-spotted) — same
                            # signal as the fence blank-line rule
                            line_gap = inst["bbox"][1] - prev_inst["bbox"][3]
                            line_h = prev_inst["bbox"][3] - prev_inst["bbox"][1]
                            if line_gap > 0.6 * line_h:
                                blank_breaks.append(len(pieces))
                            # a CHIP opening a line starts the next rated item
                            # ('Moderate ▾ Likely lack of propensity' over
                            # 'Weak ▾ Elicitation specific…', Table 6.A)
                            elif chip_of(inst):
                                tier_breaks.append(len(pieces))
                            # a FONT-SIZE DROP at the line boundary is an
                            # unambiguous tier change — wraps never resize
                            # mid-cell ('Voter Suppression scenario' 11pt |
                            # '(median campaign…)' 9pt; '(Helpful-only)'
                            # 10pt) — hard break, no reflow test needed
                            # — and so is the return to full size ('(single
                            # agent)' | '86.6', claude-sonnet-5 p.115)
                            elif (inst.get("size", 0) <= prev_inst.get("size", 0) - 0.5
                                  or inst.get("size", 0) >= prev_inst.get("size", 0) + 1.5):
                                tier_breaks.append(len(pieces))
                            # INTENTIONAL stack vs width wrap (D42, p.31
                            # '4x = 1 h eq.' | '200x = 8 h eq.'): only a
                            # SENTENCE-TERMINAL line qualifies (an unfenced
                            # reflow test fired on 76 sites across both cards
                            # — header wraps, value/± stacks, mid-sentence
                            # prose); if the next line's first word would
                            # have FIT with clear slack, the break was a hard
                            # return — recorded, patched to <br> once the
                            # cell's full extent is known
                            elif re.search(r"[.!?]$", tail.rstrip()):
                                brk_bounds.append((len(pieces), prev_inst, inst))
                pieces.append(gap + seg_text)
                cell_insts.append(inst)
                prev_inst = inst
                cur = en
            pieces.append(c_dec[cur:])
            for pi in tier_breaks:
                pieces[pi] = "<br>" + pieces[pi].lstrip(" ")
            for pi in blank_breaks:
                pieces[pi] = "<br><br>" + pieces[pi].lstrip(" ")
            # reflow test for recorded line-break boundaries: available width
            # runs to the cell's COLUMN boundary (next column edge, or table
            # right edge); the first word's width is scaled from its span.
            # Space width ~ 0.25em.
            if brk_bounds and cell_insts:
                cell_x2 = max(i["bbox"][2] for i in cell_insts)
                right = min([e for e in col_edges if e > cell_x2 + 2],
                            default=bbox[2]) - 6
                for pi, pv, nx in brk_bounds:
                    word = nx["text"].strip().split(" ")[0]
                    if not word or not nx["text"].strip():
                        continue
                    w = (nx["bbox"][2] - nx["bbox"][0]) * len(word) / max(1, len(nx["text"].rstrip()))
                    em = (pv["bbox"][3] - pv["bbox"][1])
                    # 12pt slack margin: estimated widths are noisy; a
                    # marginal fit is not evidence of a hard return
                    if pv["bbox"][2] + 0.25 * em + w <= right - 12:
                        pieces[pi] = "<br>" + pieces[pi].lstrip(" ")
            rebuilt_cell = "".join(pieces)
            # hyphen-wrap join artifact: a compound wrapped after its hyphen
            # ('introspection- based' -> 'introspection-based'). This card has
            # no syllabic mid-word hyphenation (surveyed), so the hyphen is
            # always part of the word — drop only the space, keep the hyphen
            # (suspended compounds 'single- and' keep both)
            rebuilt_cell = re.sub(r"(\w)- (?!(?:and|or|to)\b)(?=[a-z])", r"\1-", rebuilt_cell)
            # adjacent same-style runs read as ONE run ('<b>Mythos</b> <b>5</b>')
            # small first: it is outermost, and merging it exposes the inner
            # b/i adjacencies for the merges below
            rebuilt_cell = re.sub(r"</small>(\s*)<small>", r"\1", rebuilt_cell)
            rebuilt_cell = re.sub(r"</b>(\s*)<b>", r"\1", rebuilt_cell)
            rebuilt_cell = re.sub(r"</i>(\s*)<i>", r"\1", rebuilt_cell)
            rebuilt_cell = re.sub(r"</u>(\s*)<u>", r"\1", rebuilt_cell)
            if rebuilt_cell != c:
                cells[i] = rebuilt_cell
                changed = True
        if changed:
            rebuilt = "<tr>" + "".join(
                f"<{tg}{a}>{c2}</{tg}>" for (tg, a, _), c2 in zip(tags, cells)) + "</tr>"
            out = out.replace(r, rebuilt, 1)
    return out


def _cell_align_ctx(parts, oracle_page=None):
    """Per-table alignment context: the column / interval character streams a
    cell's text is matched against, plus their span and raw-char parallels.
    Factored out of _cell_blank_lines so other cell repairs (in-cell list
    reconstruction) can locate a cell's characters in the source spans
    instead of re-deriving lines from scratch."""
    """Blank lines INSIDE cells the row-band machinery can't reach (tall
    constitution rows): '80% (Claude Opus 5)' | gap | '12–65% (other
    models)' reads as one run (owner-spotted, D42). Column-align the cell's
    visible text to its span run (same alignment as _restore_cell_glyphs,
    but tag-tolerant and char→span indexed); where consecutive chars cross
    spans separated by a full line-height gap, the joining space becomes
    <br><br>. Ambiguous or unlocatable cells are left alone."""
    if oracle_page is not None:          # single-page call site
        parts = [(parts, oracle_page)]
    spans = []
    for i, (bx, pg) in enumerate(parts):
        for s in _table_spans(pg, bx):
            if (s.get("zone") == "fnref" or not s["text"].strip()
                    or s["text"].strip() in tuple("●•◦▪‣○■□")):
                continue
            if i:   # keep later pages after earlier ones in every ordering
                s = {**s, "bbox": [s["bbox"][0], s["bbox"][1] + 10000 * i,
                                   s["bbox"][2], s["bbox"][3] + 10000 * i]}
            spans.append(s)
    if not spans:
        return None
    clusters: dict[float, int] = {}
    for s in spans:
        key = next((k for k in clusters if abs(k - s["bbox"][0]) <= 2),
                   s["bbox"][0])
        clusters[key] = clusters.get(key, 0) + 1
    edges = sorted(k for k, n in clusters.items() if n >= 3)
    if not edges:
        return None
    cols: list[list] = [[] for _ in edges]
    for s in spans:
        i = max((j for j, e in enumerate(edges) if s["bbox"][0] >= e - 2), default=0)
        cols[i].append(s)
    def _colify(mem, by_band=False):
        mem = sorted(mem, key=(lambda s: (round((s["bbox"][1] + s["bbox"][3]) / 8),
                                          s["bbox"][0])) if by_band
                     else (lambda s: ((s["bbox"][1] + s["bbox"][3]) / 2, s["bbox"][0])))
        chars, srcs = [], []
        for s in mem:
            for ch in s["text"]:
                # glyph chars can be GLUED into a text span ('●​No user…')
                # and QUOTE glyphs fold unpredictably (docling turns double
                # quotes into singles — the p.13 'dramatic acceleration'
                # cell) — both dropped from BOTH sides of the alignment
                # quote glyphs are KEPT (folded only for comparison) so the
                # arrays stay parallel with the cell's chars and docling's
                # fold can be repaired from the span's true glyph
                if (not ch.isspace() and ch not in _INVIS
                        and ch not in "●•◦▪‣○■□"):
                    chars.append(ch)
                    srcs.append(s)
        return "".join(chars), srcs

    col_chars, col_spans = [], []
    for col in cols:
        chars, srcs = _colify(col)
        col_chars.append(chars)
        col_spans.append(srcs)
    # low-9 comma ‚ folds locally (docling normalizes it to ',' in cells;
    # the p.113 'standard‚' broke alignment mid-cell) — _QUOTE_FOLD itself
    # stays untouched, other repairs depend on its exact reach
    _LOW9 = str.maketrans({"‚": ","})
    col_folds = [c.translate(_QUOTE_FOLD).translate(_LOW9).translate(_QALL)
                 for c in col_chars]
    # FALLBACK families: pairwise edge intervals in band order — a cell whose
    # sub-structure spans two x0 tiers (an intro line at the cell edge plus
    # bullet text at a hanging indent, Table 3.10.A) matches no single-edge
    # column. Tried only when the canon single-column match fails, so
    # previously-matching cells keep their exact behavior.
    int_chars, int_spans = [], []
    seen_int = set()
    for i in range(len(edges)):
        for j in range(i + 1, len(edges) + 1):
            right = edges[j] - 2 if j < len(edges) else 1e9
            mem = [s for s in spans if edges[i] - 2 <= s["bbox"][0] < right]
            if len(mem) < 2:
                continue
            chars, srcs = _colify(mem, by_band=True)
            if chars in seen_int:
                continue
            seen_int.add(chars)
            int_chars.append(chars)
            int_spans.append(srcs)
    int_folds = [c.translate(_QUOTE_FOLD).translate(_LOW9).translate(_QALL)
                 for c in int_chars]

    import html as _h
    return {"col_chars": col_chars, "col_spans": col_spans, "col_folds": col_folds,
            "int_chars": int_chars, "int_spans": int_spans, "int_folds": int_folds,
            "edges": edges, "spans": spans, "LOW9": _LOW9}


def _match_cell_chars(plain: str, ctx: dict):
    """(srcs, raw) for a cell's visible characters, or None when the cell
    cannot be located unambiguously. Same matcher _cell_blank_lines uses."""
    if ctx is None:
        return None
    sq = (_squash(plain).translate(_INVIS_DEL).translate(_BULLET_DEL)
          .translate(ctx["LOW9"]).translate(_QALL))
    if len(sq) < 8:
        return None
    col_folds, int_folds = ctx["col_folds"], ctx["int_folds"]
    hits = [(ci, cf.find(sq)) for ci, cf in enumerate(col_folds) if cf.count(sq) == 1]
    hits = [h for h in hits if h[1] >= 0]
    if len(hits) == 1 and not any(cf.count(sq) > 1 for cf in col_folds):
        ci, at = hits[0]
        return ctx["col_spans"][ci][at:at + len(sq)], ctx["col_chars"][ci][at:at + len(sq)]
    if hits or any(cf.count(sq) > 1 for cf in col_folds):
        return None
    ihits = sorted(((len(int_folds[ci]), ci, int_folds[ci].find(sq))
                    for ci in range(len(int_folds)) if int_folds[ci].count(sq) == 1))
    ihits = [h for h in ihits if h[2] >= 0]
    if not ihits:
        return None
    _, ci, at = ihits[0]
    return ctx["int_spans"][ci][at:at + len(sq)], ctx["int_chars"][ci][at:at + len(sq)]


def _cell_blank_lines(html: str, bbox: list, oracle_page: dict) -> str:
    """Blank lines INSIDE cells the row-band machinery can't reach (tall
    constitution rows): '80% (Claude Opus 5)' | gap | '12–65% (other
    models)' reads as one run (owner-spotted, D42). Column-align the cell's
    visible text to its span run (same alignment as _restore_cell_glyphs,
    but tag-tolerant and char→span indexed); where consecutive chars cross
    spans separated by a full line-height gap, the joining space becomes
    <br><br>. Ambiguous or unlocatable cells are left alone."""
    spans = [s for s in _table_spans(oracle_page, bbox)
             if s.get("zone") != "fnref" and s["text"].strip()
             # bullet glyphs sit in their OWN x0 cluster and defeated the
             # cell↔column char alignment for every bulleted cell (the
             # 3.10.A sub-paragraph gaps, owner-flagged) — drop them from
             # both sides of the alignment
             and s["text"].strip() not in tuple("●•◦▪‣○■□")]
    if not spans:
        return html
    clusters: dict[float, int] = {}
    for s in spans:
        key = next((k for k in clusters if abs(k - s["bbox"][0]) <= 2),
                   s["bbox"][0])
        clusters[key] = clusters.get(key, 0) + 1
    edges = sorted(k for k, n in clusters.items() if n >= 3)
    if not edges:
        return html
    cols: list[list] = [[] for _ in edges]
    for s in spans:
        i = max((j for j, e in enumerate(edges) if s["bbox"][0] >= e - 2), default=0)
        cols[i].append(s)
    def _colify(mem, by_band=False):
        mem = sorted(mem, key=(lambda s: (round((s["bbox"][1] + s["bbox"][3]) / 8),
                                          s["bbox"][0])) if by_band
                     else (lambda s: ((s["bbox"][1] + s["bbox"][3]) / 2, s["bbox"][0])))
        chars, srcs = [], []
        for s in mem:
            for ch in s["text"]:
                # glyph chars can be GLUED into a text span ('●​No user…')
                # and QUOTE glyphs fold unpredictably (docling turns double
                # quotes into singles — the p.13 'dramatic acceleration'
                # cell) — both dropped from BOTH sides of the alignment
                # quote glyphs are KEPT (folded only for comparison) so the
                # arrays stay parallel with the cell's chars and docling's
                # fold can be repaired from the span's true glyph
                if (not ch.isspace() and ch not in _INVIS
                        and ch not in "●•◦▪‣○■□"):
                    chars.append(ch)
                    srcs.append(s)
        return "".join(chars), srcs

    col_chars, col_spans = [], []
    for col in cols:
        chars, srcs = _colify(col)
        col_chars.append(chars)
        col_spans.append(srcs)
    # low-9 comma ‚ folds locally (docling normalizes it to ',' in cells;
    # the p.113 'standard‚' broke alignment mid-cell) — _QUOTE_FOLD itself
    # stays untouched, other repairs depend on its exact reach
    _LOW9 = str.maketrans({"‚": ","})
    col_folds = [c.translate(_QUOTE_FOLD).translate(_LOW9).translate(_QALL)
                 for c in col_chars]
    # FALLBACK families: pairwise edge intervals in band order — a cell whose
    # sub-structure spans two x0 tiers (an intro line at the cell edge plus
    # bullet text at a hanging indent, Table 3.10.A) matches no single-edge
    # column. Tried only when the canon single-column match fails, so
    # previously-matching cells keep their exact behavior.
    int_chars, int_spans = [], []
    seen_int = set()
    for i in range(len(edges)):
        for j in range(i + 1, len(edges) + 1):
            right = edges[j] - 2 if j < len(edges) else 1e9
            mem = [s for s in spans if edges[i] - 2 <= s["bbox"][0] < right]
            if len(mem) < 2:
                continue
            chars, srcs = _colify(mem, by_band=True)
            if chars in seen_int:
                continue
            seen_int.add(chars)
            int_chars.append(chars)
            int_spans.append(srcs)
    int_folds = [c.translate(_QUOTE_FOLD).translate(_LOW9).translate(_QALL)
                 for c in int_chars]

    import html as _h

    # a line ending in U+200B is a SOFT RETURN (Google Docs' Shift+Enter):
    # the line's last visible span is followed on the same line by a
    # zero-width-only span. In a cell it reflows like its naturally wrapped
    # siblings ('52.1 (Xhigh)' beside '50.2 (Xhigh)' — forcing only the typed
    # ones made rows ragged) EXCEPT after a hyphen, where the join would put
    # a space inside the compound: Table 8.1.A's 'Terminal-Bench-' over
    # 'Science 0.1' (opus-5-6 p.218) keeps its line break
    zw_spans = [z for z in _table_spans(oracle_page, bbox)
                if "\u200b" in z["text"] and not _INVISIBLE.sub("", z["text"]).strip()]

    def _soft_return_after(a) -> bool:
        if not re.search(r"\w-$", a["text"].rstrip()):
            return False
        acy = (a["bbox"][1] + a["bbox"][3]) / 2
        return any(a["bbox"][2] - 1 <= z["bbox"][0] <= a["bbox"][2] + 3
                   and abs((z["bbox"][1] + z["bbox"][3]) / 2 - acy) < 3
                   for z in zw_spans)

    def cell_breaks(c):
        """Break map for one cell's inner HTML: char ordinal -> break tag.
        '<br><br>' at a full line-height gap (a blank line). '<br>' at a
        bold→non-bold LINE boundary when either (a) the cell's leading
        all-bold run ends there — a label construct, breaking like prose's
        standalone bold labels ('§ …' headings, final-sweep p.140; sibling
        rows must render uniformly, and a wrap exactly at a lead's end is
        not observed in either card) — or (b) mid-cell, when the next
        line's first word would have FIT (a deliberate return, not a
        wrap)."""
        plain = _h.unescape(re.sub(r"\[\^\d+\]", "", re.sub(r"<[^>]+>", "", c)))
        sq = (_squash(plain).translate(_INVIS_DEL).translate(_BULLET_DEL)
              .translate(_LOW9).translate(_QALL))
        if len(sq) < 8:
            return {}, {}, {}, {}
        hits = [(ci, cf.find(sq)) for ci, cf in enumerate(col_folds)
                if cf.count(sq) == 1]
        hits = [h for h in hits if h[1] >= 0]
        if len(hits) == 1 and not any(cf.count(sq) > 1 for cf in col_folds):
            ci, at = hits[0]
            srcs = col_spans[ci][at:at + len(sq)]
            raw = col_chars[ci][at:at + len(sq)]
        else:
            if hits or any(cf.count(sq) > 1 for cf in col_folds):
                return {}, {}, {}, {}
            # interval fallback: tightest family holding the cell exactly once
            ihits = sorted(((len(int_folds[ci]), ci, int_folds[ci].find(sq))
                            for ci in range(len(int_folds))
                            if int_folds[ci].count(sq) == 1))
            ihits = [h for h in ihits if h[2] >= 0]
            if not ihits:
                return {}, {}, {}, {}
            _, ci, at = ihits[0]
            srcs = int_spans[ci][at:at + len(sq)]
            raw = int_chars[ci][at:at + len(sq)]
        # GLYPH REPAIR: docling folds the PDF's curly quotes to straight
        # ones ('dramatic acceleration', p.13). The alignment folds every
        # quote variant, so any position where the cell's char and the
        # span's raw char are both quote-ish but differ is a fold to undo.
        # The low-9 quote ‚ folds to a comma (risk-report p.113
        # 'standard‚'): the site prints quotes as the PDF does (D73), so
        # that fold is undone too.
        cellraw = [ch for ch in _squash(plain).translate(_INVIS_DEL)
                   .translate(_BULLET_DEL).translate(_LOW9)]
        subs = {}
        if len(cellraw) == len(raw):
            for k, (a2, b2) in enumerate(zip(cellraw, raw)):
                if a2 != b2 and ((a2 in "'\"“”‘’" and b2 in "'\"“”‘’")
                                 or (a2 == "," and b2 == "‚")):
                    subs[k] = b2
        cell_x2 = max(s["bbox"][2] for s in srcs)
        right = min([e for e in edges if e > cell_x2 + 2], default=bbox[2]) - 6
        # the next column's TEXT can start far right of its border (centred
        # numbers): a drawn border, less the cell's own padding, is the limit
        # a line really wraps at (gemini-helium Table 5.1 p.50, 'hidden
        # health' / 'scenario')
        limit = right - 12
        cell_x0 = min(s["bbox"][0] for s in srcs)
        mid = (srcs[0]["bbox"][1] + srcs[0]["bbox"][3]) / 2
        ruled = [r[0] for r in oracle_page.get("vrules", []) if r[1] - 2 <= mid <= r[3] + 2]
        lefts = [x for x in ruled if x <= cell_x0 + 1]
        rights = [x for x in ruled if x >= cell_x2 - 1]
        if lefts and rights:
            limit = min(limit, min(rights) - min(8, cell_x0 - max(lefts)))
        breaks, wraps = {}, []
        for k in range(1, len(srcs)):
            a, b = srcs[k - 1], srcs[k]
            if a is b:
                continue
            if b["bbox"][1] <= a["bbox"][3] - 2:
                continue  # same line
            line_h = a["bbox"][3] - a["bbox"][1]
            gap = b["bbox"][1] - a["bbox"][3]
            if gap > 0.3 * line_h and "<p>" not in c:
                # paragraph-split cells keep their <p> boundary as the blank
                breaks[k - 1] = "<br><br>"
                continue
            if _soft_return_after(a):
                breaks[k - 1] = "<br>"
                continue
            label_edge = bool(a.get("bold") and not b.get("bold"))
            # the knob's fit test never fires across a PARAGRAPH gap: a
            # <p>-split cell already breaks there ('<p><br>Red teaming …')
            if not (label_edge or (CELL_FIT_BREAKS and gap <= 0.6 * line_h)):
                continue
            is_lead = label_edge and all(s.get("bold") for s in srcs[:k])
            word = b["text"].strip().split(" ")[0]
            w = ((b["bbox"][2] - b["bbox"][0]) * len(word)
                 / max(1, len(b["text"].rstrip())))
            fits = bool(word) and a["bbox"][2] + 0.25 * line_h + w <= limit
            if is_lead or fits:
                breaks[k - 1] = "<br>"
            else:
                wraps.append((k, a["text"], b["text"]))
        if (CELL_FIT_BREAKS and oracle_page.get("browser_print")
                and not re.search(r"<li>|[●•◦▪‣○■□]", c)):
            # no tags say which line ends were typed. An entry and its score
            # ('sadness+0.16' | …) or a margin of error under its number is
            # one line each; and in a cell with one proven return, a line that
            # ends a statement ends its line ('200x = 8 h eq.' | '300x = …',
            # claude-opus-4-7 pp.28, 184, 200)
            from cellstruct import _SCORED, _separate
            typed = "<br>" in breaks.values()
            for k, before, after in wraps:
                before, after = (_INVISIBLE.sub("", x).strip() for x in (before, after))
                if (_SCORED.search(before) and not re.search(r"\w-[\d.]+$", before) or after.startswith("±")
                        or typed and _separate(before, after, False)):
                    breaks[k - 1] = "<br>"
        # ITALIC runs (D42's in-cell italics live in restyle's segmentation,
        # which these tall/bulleted cells defeat — Table 3.10.A 'double the
        # rate of progress…', owner-flagged): the same char→span map knows
        # each char's slant. Only for cells restyle left untouched (no <i>),
        # runs of ≥2 chars.
        opens, closes = {}, {}
        if "<i>" not in c:
            run_start = None
            for k in range(len(srcs) + 1):
                it = bool(srcs[k].get("italic")) if k < len(srcs) else False
                if it and run_start is None:
                    run_start = k
                elif not it and run_start is not None:
                    if k - run_start >= 2:
                        opens[run_start] = "<i>"
                        closes[k - 1] = "</i>"
                    run_start = None
        return breaks, opens, closes, subs

    def fix_cell(m):
        tg, attrs, c = m.groups()
        breaks, opens, closes, subs = cell_breaks(c)
        if not breaks and not opens and not subs:
            return m.group(0)
        # walk the TAGGED cell as (tag | entity | char) tokens, counting
        # visible non-space chars; after ordinal k in `breaks`, a pending
        # <br><br> is emitted before the NEXT visible char (tags pass
        # through; the joining whitespace is swallowed)
        toks = re.findall(r"<[^>]+>|&[a-zA-Z0-9#]{1,8};|\[\^\d+\]|.", c, re.S)
        out, k, pending = [], -1, False
        for t in toks:
            if t.startswith("[^"):
                # footnote-ref token: outside the alignment (the family
                # stream excludes fnref spans); pending breaks ride past it
                out.append(t)
                continue
            if t.startswith("<"):
                if pending and re.fullmatch(r"<br\s*/?>", t):
                    # the cell already breaks here (a _restyle_cells tier
                    # break) — don't double it
                    pending = False
                if pending and re.match(r'<span class="hl', t):
                    # a break before a HIGHLIGHT lands outside it: inside, the
                    # tint paints a sliver at the end of the previous line
                    # (Figure 3.43 p.155, visual pass)
                    out.append(pending)
                    pending = False
                out.append(t)
                continue
            vis = _h.unescape(t)
            if vis.isspace() or vis in _INVIS:
                if not pending:
                    out.append(t)
                continue
            if vis in "●•◦▪‣○■□":
                # bullet glyphs are outside the alignment — pass through,
                # and a pending break lands BEFORE the glyph
                if pending:
                    out.append(pending)
                    pending = False
                out.append(t)
                continue
            if pending:
                out.append(pending)
                pending = False
            k += 1
            if k in opens:
                out.append(opens.pop(k))
            out.append(_h.escape(subs[k], quote=False) if k in subs else t)
            if k in closes:
                out.append(closes.pop(k))
            if k in breaks:
                pending = breaks.pop(k)
        return f"<{tg}{attrs}>{''.join(out)}</{tg}>"

    return re.sub(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", fix_cell, html, flags=re.S)


def _restore_cell_glyphs(html: str, bbox: list, oracle_page: dict) -> str:
    """Glyph repair for cells _restyle_cells cannot segment (D41): tall
    multi-line passage rows (constitution-edits table, opus-5 pp.140-141 /
    fable-5 pp.243-245) defeat the row-band anchor, so their text stays
    docling's — with curly quotes folded to straight and dashes to hyphens.

    Repair by COLUMN alignment: a cell's lines are contiguous top-to-bottom
    within its column, so the cell's whitespace-free fold-squash occurs as a
    substring of the column's. When that occurrence is UNIQUE across all
    columns, map the oracle glyphs back 1:1 over non-space chars (docling's
    spacing kept). Squash-equality means only fold-class characters can
    change; ambiguous or unlocatable cells are left untouched."""
    spans = [s for s in _table_spans(oracle_page, bbox)
             if s.get("zone") != "fnref" and s["text"].strip()]
    if not spans:
        return html
    # column edges = x0 clusters with enough members to be a real column
    # start (mid-line style-boundary spans have stray x0s and must not
    # found a column of their own)
    clusters: dict[float, int] = {}
    for s in spans:
        key = next((k for k in clusters if abs(k - s["bbox"][0]) <= 2),
                   s["bbox"][0])
        clusters[key] = clusters.get(key, 0) + 1
    edges = sorted(k for k, n in clusters.items() if n >= 3)
    if not edges:
        return html
    cols: list[list] = [[] for _ in edges]
    for s in spans:
        i = max((j for j, e in enumerate(edges) if s["bbox"][0] >= e - 2), default=0)
        cols[i].append(s)
    col_chars = []
    for col in cols:
        col.sort(key=lambda s: ((s["bbox"][1] + s["bbox"][3]) / 2, s["bbox"][0]))
        # zero-widths are TRANSPARENT to alignment: a lone ZWSP span between
        # 'Inserts:' and its quote (fable p.243 row 3) broke contiguity and
        # the cell silently kept its docling folds
        col_chars.append("".join(ch for s in col for ch in s["text"]
                                 if not ch.isspace() and ch not in _INVIS))
    col_folds = [c.translate(_QUOTE_FOLD) for c in col_chars]

    import html as _h

    def fix_cell(m):
        tg, attrs, c = m.groups()
        if "<" in c:
            return m.group(0)
        c_dec = _h.unescape(c)
        sq = _squash(c_dec).translate(_INVIS_DEL)
        if len(sq) < 8:          # short cells: containment too ambiguous
            return m.group(0)
        hits = [(ci, cf.find(sq)) for ci, cf in enumerate(col_folds)
                if cf.count(sq) == 1]
        hits = [h for h in hits if h[1] >= 0]
        if len(hits) != 1 or any(cf.count(sq) > 1 for cf in col_folds):
            return m.group(0)
        ci, at = hits[0]
        true_chars = col_chars[ci][at:at + len(sq)]
        out_chars, k = [], 0
        for ch in c_dec:
            if ch.isspace() or ch in _INVIS:
                out_chars.append(ch)
            else:
                out_chars.append(true_chars[k])
                k += 1
        new_dec = "".join(out_chars)
        if new_dec == c_dec:
            return m.group(0)
        return f"<{tg}{attrs}>{_h.escape(new_dec, quote=False)}</{tg}>"

    return re.sub(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", fix_cell, html, flags=re.S)


# zero-width/invisible characters, transparent to glyph-repair alignment
_INVIS = "​‌‍⁠﻿­"
_QALL = str.maketrans({c: '"' for c in "'\"“”‘’"})
_QDEL = str.maketrans("", "", "'\"“”‘’")
_BULLET_DEL = str.maketrans("", "", "●•◦▪‣○■□")
_INVIS_DEL = {ord(c): None for c in _INVIS}

# comparison-only fold: ALL quote variants to one class (docling and PyMuPDF
# can disagree on single vs double for the same glyph), dashes to hyphen —
# the MINUS SIGN too: docling emits '-0.92%' for the PDF's '−0.92%'
# (opus-5-6 p.80 Table 4.4.2.B), which left the cells unsegmentable, their
# glyph and their bold unrestored
_QUOTE_FOLD = {0x2019: 0x27, 0x2018: 0x27, 0x201C: 0x27, 0x201D: 0x27,
               0x22: 0x27, 0x2014: 0x2D, 0x2013: 0x2D, 0x2212: 0x2D}


def _squash(s: str) -> str:
    """Comparison key: whitespace-free, quote-variant-folded (docling
    normalizes curly quotes; the oracle preserves the PDF's). Output text
    always comes from the oracle spans, so fidelity is unaffected."""
    return re.sub(r"\s+", "", s).translate(_QUOTE_FOLD)


def _cell_sq(c: str) -> str:
    """Squash of a cell's visible text: tags stripped, HTML entities decoded
    (docling emits &#x27; etc., which can never match oracle span text)."""
    import html as _h
    return _squash(_h.unescape(re.sub(r"<[^>]+>", "", c)))


def _row_spans_xy(oracle_page, bbox):
    """squash text -> [(x0, y_center)] for body spans inside the table bbox.
    Includes COMPOSITES: a wrapped cell renders as 2-3 stacked spans sharing a
    left edge ('Claude Mythos' / 'Preview') — their concatenation is offered
    as a candidate too, keyed at the stack's x0 and mean y."""
    spans = [s for s in _table_spans(oracle_page, bbox) if s["text"].strip()]
    m: dict[str, list[tuple[float, float]]] = {}
    for s in spans:
        sb = s["bbox"]
        m.setdefault(_squash(s["text"]), []).append((sb[0], (sb[1] + sb[3]) / 2))
    # stacked runs: same x0 (±2), vertically adjacent (gap < 9pt)
    by_x: dict[float, list] = {}
    for s in spans:
        key = next((k for k in by_x if abs(k - s["bbox"][0]) <= 2), None)
        by_x.setdefault(s["bbox"][0] if key is None else key, []).append(s)
    for col in by_x.values():
        col.sort(key=lambda s: s["bbox"][1])
        for i in range(len(col)):
            for j in range(i + 1, min(i + 6, len(col))):
                if col[j]["bbox"][1] - col[j - 1]["bbox"][3] >= 9:
                    break
                run = col[i:j + 1]
                key = _squash("".join(s["text"] for s in run))
                # keyed at the TOP span's y: cells are top-aligned, so a
                # wrapped cell's first line is coplanar with its single-line
                # row-mates (mean y drifted 7pt and broke band agreement)
                y0 = (run[0]["bbox"][1] + run[0]["bbox"][3]) / 2
                m.setdefault(key, []).append((run[0]["bbox"][0], y0))
    return m


def _row_band(plain, cand, tol=7.0, ordinal=None, majority=False):
    """Median y of the row's uniquely-matchable cells (usually the model
    name) — the anchor that ties HTML rows back to page geometry."""
    ys = [cand[p][0][1] for p in plain if p and len(cand.get(p, [])) == 1]
    if not ys:
        # a unique key PREFIXING a garbled cell ('Claude Fable 5' inside
        # 'Claude Fable 5 88% (±') anchors too — exactly the rows that
        # need rebuilding
        for p in plain:
            if not p:
                continue
            hits = [v for k, v in cand.items()
                    if len(k) >= 4 and p.startswith(k) and len(v) == 1]
            if len(hits) == 1:
                ys.append(hits[0][0][1])
    if not ys:
        # fully-scrambled row (docling hallucinated a wrap and rotated the
        # fragments — opus-5 p.52 'Sonnet 5 96.65% | … | Claude (± 0.07%)'):
        # no cell equals or prefixes any span, but a unique span key is still
        # CONTAINED in the row's concatenated text. The char-multiset guard
        # in _rebuild_row keeps a false anchor from doing damage.
        concat = "".join(plain)
        for k, v in cand.items():
            if len(k) >= 6 and len(v) == 1 and k in concat:
                ys.append(v[0][1])
    if not ys and ordinal is not None:
        # every anchor is AMBIGUOUS (all the row's values recur elsewhere —
        # p.75 'Without thinking' / '0.41%' / '8/40', D42): HTML rows and
        # span instances share y-order, so the row's ordinal among prior
        # rows containing the key picks the instance. The agreement check
        # below still rejects a bad pick.
        for p in plain:
            v = cand.get(p) if p else None
            if v and len(v) > 1:
                idx = ordinal.get(p, 0)
                if idx < len(v):
                    ys.append(sorted(inst[1] for inst in v)[idx])
    if not ys:
        return None
    ys.sort()
    ymed = ys[len(ys) // 2]
    # all anchors must agree (a stray unique match off-row poisons the band)
    if ys[-1] - ys[0] > tol:
        if not majority:
            return None
        # ...unless a STRICT MAJORITY of them does (styling only — the
        # rebuilding callers keep the strict test: a rebuilt row re-joins
        # its spans, fable-5-1 p.208 '( Section 7.2.1 only)'): a tall row's label is
        # top-aligned while its values sit vertically centred (opus-5-6
        # p.219 'CVE Rediscovery‡' over four centred scores and a four-line
        # '91.0 (Claude Mythos 5.2)'), so the label alone disagrees. The
        # majority's band anchors the values; the off-band label keeps its
        # docling text (unsegmented), as every rejected row does today.
        best = max((sum(1 for y in ys if abs(y - c) <= tol), c) for c in ys)
        n, c = best
        if n * 2 <= len(ys) or n < 2:
            return None
        agree = [y for y in ys if abs(y - c) <= tol]
        if agree[-1] - agree[0] > tol:
            return None
        ymed = agree[len(agree) // 2]
    return ymed - tol, ymed + tol


def _resplit_misjoined_cells(html: str, bbox: list, oracle_page: dict) -> str:
    """Docling sometimes splits two cells' text at the WRONG boundary
    ('99.70% (±' | '0.17%) 0.09% (± 0.07%)'). When two adjacent cells match
    no span individually but their concatenation equals exactly two banded
    spans, re-split at the true span boundary."""
    spans_xy = _row_spans_xy(oracle_page, bbox)
    sq2text = {_squash(s["text"]): s["text"].strip()
               for s in _table_spans(oracle_page, bbox)}
    # a footnote reference belongs to the word it follows, never to a cell of
    # its own: 'BrowseComp 27' beside the empty half of a merged label
    # (claude-opus-4-8 Table 8.1.A) is not two cells glued
    refs = {_squash(s["text"]) for s in _table_spans(oracle_page, bbox)
            if s.get("zone") == "fnref"}
    out = html
    for r in re.findall(r"<tr>.*?</tr>", html, re.S):
        tags = re.findall(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", r, re.S)
        plain = [_cell_sq(c) for _, _, c in tags]
        band = _row_band(plain, spans_xy)
        if band is None:
            continue
        banded = {k for k, v in spans_xy.items() if any(band[0] <= y <= band[1] for _, y in v)}
        cells = [c for _, _, c in tags]
        changed = False
        for i in range(len(plain) - 1):
            if plain[i] in banded or plain[i + 1] in banded or not plain[i]:
                continue
            joined = plain[i] + plain[i + 1]
            for k1 in banded:
                # only single spans re-split: a stacked composite key
                # ('Claude' / 'Haiku 5.5', fable-5-2 §4) has no one span
                # text to write back
                if (joined.startswith(k1) and joined[len(k1):] in banded
                        and k1 in sq2text and joined[len(k1):] in sq2text
                        and not (joined[len(k1):] in refs and not plain[i + 1])):
                    import html as _h
                    cells[i] = _h.escape(sq2text[k1], quote=False)
                    cells[i + 1] = _h.escape(sq2text[joined[len(k1):]], quote=False)
                    changed = True
                    break
            if changed:
                break
        if changed:
            rebuilt = "<tr>" + "".join(
                f"<{tg}{a}>{c}</{tg}>" for (tg, a, _), c in zip(tags, cells)) + "</tr>"
            out = out.replace(r, rebuilt, 1)
    return out


def _column_edges(spans) -> list:
    """Column left edges: x0 clusters (±2pt) with >= 3 member spans, sorted
    (mid-line style-boundary spans have stray x0s and never found a
    column of their own)."""
    clusters: dict[float, int] = {}
    for s in spans:
        key = next((k for k in clusters if abs(k - s["bbox"][0]) <= 2), s["bbox"][0])
        clusters[key] = clusters.get(key, 0) + 1
    return sorted(k for k, n in clusters.items() if n >= 3)


def _band_by_multiset(plain, oracle_page, bbox, tol=7.0):
    """Last-resort row anchor for _repair_rotation: the y-band whose spans
    (plus their hanging sub-lines, gathered exactly as _rebuild_row does)
    carry precisely the row's characters. Unique-key anchoring fails when
    docling detached the label's first word AND rotated the values ('Opus 5
    | 100% | Claude 82.1%', fable-5.1 p.73; 'Fable 5 88% | (± 6%) | Claude
    93% (± 5%)', p.76): no cell equals, prefixes, or contains any unique
    span. The multiset is the same guard _rebuild_row applies, so an anchor
    found here can only ever re-segment the row's own content; two bands
    with identical characters stay unanchored."""
    inviz = re.compile("[\u200b\u200c\u200d\ufeff\u00ad]")
    have = sorted(inviz.sub("", "".join(plain)))
    if not have:
        return None
    allspans = [s for s in _table_spans(oracle_page, bbox)
                if inviz.sub("", s["text"]).strip() and s.get("zone") != "fnref"]
    seen, hits = set(), []
    for y in sorted({round((s["bbox"][1] + s["bbox"][3]) / 2) for s in allspans}):
        chosen = [s for s in allspans
                  if y - tol <= (s["bbox"][1] + s["bbox"][3]) / 2 <= y + tol]
        for _ in range(2):
            for s in allspans:
                if s in chosen:
                    continue
                sb = s["bbox"]
                if any(min(sb[2], m["bbox"][2]) - max(sb[0], m["bbox"][0]) > 0
                       and -1 <= sb[1] - m["bbox"][3] <= 5 for m in chosen):
                    chosen.append(s)
        key = frozenset(id(s) for s in chosen)
        if key in seen:
            continue
        seen.add(key)
        want = sorted(_squash(inviz.sub("", "".join(s["text"] for s in chosen))))
        if want == have:
            hits.append(y)
    if len(hits) != 1:
        return None
    return hits[0] - tol, hits[0] + tol


def _rebuild_row(r, tags, plain, band, oracle_page, bbox, modal):
    """Rebuild a garbled row directly from its banded spans (x-order), merging
    stacked wraps and sub-line annotations (the small '±1.4%' under a score).
    Fires only when the merged-cell count == modal columns AND the char
    multiset of the row's cells equals the spans' — pure re-segmentation."""
    inviz = re.compile("[\u200b\u200c\u200d\ufeff\u00ad]")
    allspans = [s for s in _table_spans(oracle_page, bbox)
                if inviz.sub("", s["text"]).strip() and s.get("zone") != "fnref"]
    chosen = [s for s in allspans
              if band[0] <= (s["bbox"][1] + s["bbox"][3]) / 2 <= band[1]]
    # absorb sub-lines: x-overlapping spans hanging <= 5pt below a member
    # (wrapped cell second lines, small ± uncertainty rows)
    for _ in range(2):
        for s in allspans:
            if s in chosen:
                continue
            sb = s["bbox"]
            for m in chosen:
                mb = m["bbox"]
                if (min(sb[2], mb[2]) - max(sb[0], mb[0]) > 0
                        and -1 <= sb[1] - mb[3] <= 5):
                    chosen.append(s)
                    break
    chosen.sort(key=lambda s: s["bbox"][0])
    # merge into cells by x-range overlap (a sub-span may start a few pt
    # right of its column's number when centered)
    cells2 = []  # [x0, x1, [spans]]
    for s in chosen:
        sb = s["bbox"]
        if cells2 and min(sb[2], cells2[-1][1]) - max(sb[0], cells2[-1][0]) > 0:
            cells2[-1][1] = max(cells2[-1][1], sb[2])
            cells2[-1][2].append(s)
        else:
            cells2.append([sb[0], sb[2], [s]])
    # a row whose spans start far right of the table edge has an EMPTY
    # leading cell docling dropped (p.82 'API, without a system prompt'
    # header sub-row: PDF has [_, span(2-3), Claude.ai])
    if len(cells2) == len(tags) - 1 and cells2 and cells2[0][0] - bbox[0] > 60:
        cells2.insert(0, [bbox[0], bbox[0], []])

    # re-segmentation can only UN-glue: never fewer cells than docling
    # emitted (x-overlapping true columns fuse and are correctly rejected
    # here, e.g. the wide sentence-cell welfare tables) — UNLESS the
    # shortfall is docling's own EMPTY cells: a short row ('Claude Mythos 5
    # 100% | 0% | | |', fable-5.1 p.75) rebuilds to its non-empty cells,
    # each inside ONE column interval, and the empties refill by column
    if len(cells2) < max(2, len(tags)):
        n_empty = sum(1 for p in plain if not p)
        edges = _column_edges(allspans)
        if (len(cells2) < 2 or len(tags) - len(cells2) > n_empty
                or len(edges) != len(tags)):
            return None
        placed: dict = {}
        for x0, x1, members in cells2:
            ci = max((j for j, e in enumerate(edges) if x0 >= e - 2), default=None)
            if ci is None or ci in placed:
                return None
            nxt = edges[ci + 1] if ci + 1 < len(edges) else bbox[2] + 3
            if x1 > nxt - 2:      # a cell straddling two columns is a fuse
                return None
            placed[ci] = [x0, x1, members]
        cells2 = [placed.get(j, [edges[j], edges[j], []]) for j in range(len(tags))]
    texts = []
    for _, _, members in cells2:
        members.sort(key=lambda s: (round(s["bbox"][1]), s["bbox"][0]))
        import html as _h
        texts.append(_h.escape(inviz.sub("", _join_wrapped(s["text"] for s in members)).strip(),
                               quote=False) if members else "")
    have = sorted(inviz.sub("", "".join(plain)))
    want = sorted(_squash("".join(texts)))
    if have != want:
        # tolerate surplus equal to in-band fnref digits docling absorbed into
        # a cell ('Sonnet 4.6' + ref '4' -> 'Sonnet 4.64', p.51); the ref is
        # re-injected as a proper <sup> afterwards
        from collections import Counter as _C2
        fn = "".join(_squash(s["text"]) for s in _table_spans(oracle_page, bbox)
                     if s.get("zone") == "fnref"
                     and band[0] <= (s["bbox"][1] + s["bbox"][3]) / 2 <= band[1])
        if not fn or _C2(have) - _C2(sorted(fn)) != _C2(want):
            return None
    tg = tags[0][0]
    return "<tr>" + "".join(f"<{tg}>{c}</{tg}>" for c in texts) + "</tr>"


def _column_chains(spans, fills=()):
    """Maximal vertical chains of spans sharing a left-edge cluster with
    < 9pt line gaps — the geometry of a wrapped (multi-line) table cell.
    Two lines in separately drawn cell fills are two cells however tight the
    row pitch (opus-5.5 p.39: 21pt rows, one #dedcd1 rect per row label —
    the whole table read as one wrapped row); cf. _merge_cells_by_fill."""
    def fill_under(s):
        x, y = (s["bbox"][0] + s["bbox"][2]) / 2, (s["bbox"][1] + s["bbox"][3]) / 2
        hits = [f["bbox"] for f in fills
                if f["bbox"][0] <= x <= f["bbox"][2] and f["bbox"][1] <= y <= f["bbox"][3]]
        return min(hits, key=lambda b: (b[2] - b[0]) * (b[3] - b[1])) if hits else None

    def same_cell(a, b):
        fa, fb = fill_under(a), fill_under(b)
        return fa is None or fb is None or fa == fb

    by_x: dict[float, list] = {}
    for s in spans:
        key = next((k for k in by_x if abs(k - s["bbox"][0]) <= 2), None)
        by_x.setdefault(s["bbox"][0] if key is None else key, []).append(s)
    chains = []
    for col in by_x.values():
        col.sort(key=lambda s: s["bbox"][1])
        cur = [col[0]]
        for s in col[1:]:
            if s["bbox"][1] - cur[-1]["bbox"][3] < 9 and same_cell(cur[-1], s):
                cur.append(s)
            else:
                chains.append(cur)
                cur = [s]
        chains.append(cur)
    return [c for c in chains if len(c) > 1]


def _extend_truncated_cells(html: str, bbox: list, oracle_page: dict) -> str:
    """Docling sometimes drops the trailing line(s) of a wrapped cell
    ('Claude Mythos' sans 'Preview' p.72; a tall interview cell sans its
    final 'conversations?' line p.311). When a cell's text equals a
    consecutive span run of an x-column and the run's IMMEDIATE continuation
    (vertically adjacent, < 9pt) is claimed by no cell in the table, extend
    the cell with that continuation — and only while the table's cells lack
    those characters: a continuation some other cell already carries (glued
    '(Helpful-only) 29.5' in a rotated row, opus-5.5 p.82) is not dropped
    text, and appending it would duplicate it."""
    from collections import Counter
    spans = [s for s in _table_spans(oracle_page, bbox)
             if s["text"].strip() and s.get("zone") != "fnref"]
    deficit = (Counter("".join(_squash(s["text"]) for s in _table_spans(oracle_page, bbox)))
               - Counter("".join(_cell_sq(c) for c in
                                 re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", html, re.S))))
    by_x: dict[float, list] = {}
    for s in spans:
        key = next((k for k in by_x if abs(k - s["bbox"][0]) <= 2), None)
        by_x.setdefault(s["bbox"][0] if key is None else key, []).append(s)
    cols = []
    for col in by_x.values():
        col.sort(key=lambda s: s["bbox"][1])
        cols.append(col)
    spans_xy = _row_spans_xy(oracle_page, bbox)
    all_cells = {_cell_sq(c)
                 for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", html, re.S)}
    # OWNERSHIP: spans consumed by any cell's exact chain match may never be
    # appended as another cell's "continuation" — the §6.6 damage class:
    # 'Claude Opus 4.8' anchored onto its mid-sentence twin inside the
    # Sonnet row's capability cell and swallowed that cell's tail; 'See
    # the … System Card' fragments leaked across rows the same way.
    owned: set[int] = set()
    for sq in all_cells:
        if not sq:
            continue
        # x0-chains, the reading-order sequence, AND column regions: a cell
        # containing a link matches in reading order; a TALL one only
        # within its column region
        for col in cols + [_reading_seq(spans)] + _column_regions(spans):
            for st in range(len(col)):
                acc, run = "", []
                for j in range(st, len(col)):
                    acc += _squash(col[j]["text"])
                    run.append(col[j])
                    if len(acc) >= len(sq):
                        break
                if acc == sq:
                    owned.update(id(s) for s in run)
    out = html
    for r in re.findall(r"<tr>.*?</tr>", html, re.S):
        tags = re.findall(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", r, re.S)
        plain = [_cell_sq(c) for _, _, c in tags]
        band = _row_band(plain, spans_xy)
        cells = [c for _, _, c in tags]
        changed = False
        for i, p2 in enumerate(plain):
            # without a band (a mega-cell continuation row too tall for
            # composite anchors, p.311) the text match itself is the anchor —
            # but only for substantial text, where it's unique
            if not p2 or (band is None and len(p2) < 12):
                continue
            cand = []
            for col in cols:
                for st in range(len(col)):
                    y0 = (col[st]["bbox"][1] + col[st]["bbox"][3]) / 2
                    if band is not None and not band[0] <= y0 <= band[1]:
                        continue
                    acc = ""
                    for j in range(st, len(col)):
                        acc += _squash(col[j]["text"])
                        if len(acc) > len(p2):
                            break
                        if acc == p2:
                            # immediate adjacent continuation run below — but
                            # never across a horizontal table rule: in dense
                            # tables the next ROW starts <9pt below and the
                            # old guard cascaded its bullets into this cell
                            rules_y = [ru["bbox"][1] for ru in oracle_page.get("rules", [])
                                       if min(col[j]["bbox"][2], ru["bbox"][2])
                                       - max(col[j]["bbox"][0], ru["bbox"][0]) > 4]
                            tail = []
                            k = j + 1
                            while (k < len(col)
                                   and col[k]["bbox"][1] - col[k - 1]["bbox"][3] < 9
                                   and id(col[k]) not in owned
                                   and not any(col[k - 1]["bbox"][3] - 1 <= ry
                                               <= col[k]["bbox"][1] + 1
                                               for ry in rules_y)):
                                tail.append(col[k])
                                k += 1
                            if tail and all(_squash(s["text"]) not in all_cells
                                            for s in tail):
                                cand.append(col[st:j + 1] + tail)
                            break
            if len(cand) != 1:
                continue
            added = Counter("".join(_squash(s["text"]) for s in cand[0])) - Counter(p2)
            if added - deficit:
                continue
            deficit -= added
            import html as _h
            cells[i] = _h.escape(_join_wrapped(s["text"] for s in cand[0]),
                                 quote=False)
            changed = True
        if changed:
            rebuilt = "<tr>" + "".join(
                f"<{tg}{a}>{c}</{tg}>" for (tg, a, _), c in zip(tags, cells)) + "</tr>"
            out = out.replace(r, rebuilt, 1)
    return out


def _promote_white_text_headers(html: str, bbox: list, oracle_page: dict) -> str:
    """A header sub-row that docling tagged <td>: the column sub-labels
    ('Attempts'/'Scenarios') under a colspan group sit in the dark header
    band as bold WHITE text, but rendered plain (p.95/96/98 prompt-injection
    tables). White text occurs only in header bands in this card, so a
    non-first row whose every non-empty cell is white-text is a header
    continuation — promote its non-empty <td> to <th>."""
    hdr = [s for s in _table_spans(oracle_page, bbox)
           if s["text"].strip() and s.get("color") in HEADER_TEXT]
    # a header cell can span several spans ('Non-novel chemical/ biological
    # weapons' + 'production', p.12) — test containment in the header stream
    # rather than equality with one span, and group by COLUMN: reading order
    # interleaves the columns of a multi-column header row
    white_blobs = _header_blobs(hdr)
    if not white_blobs:
        return html
    rows = re.findall(r"<tr>.*?</tr>", html, re.S)
    out = html
    for r in rows:   # incl. row 0 — docling tagged the p.115 header <td>
        cells = re.findall(r"<(t[dh])([^>]*)>(.*?)</t[hd]>", r, re.S)
        nonempty = [(tg, a, c) for tg, a, c in cells if re.sub(r"<[^>]+>", "", c).strip()]
        if not nonempty or not all(
                any(_cell_sq(c) in b for b in white_blobs)   # entities decoded
                for _, _, c in nonempty):
            continue
        fixed = r
        for tg, a, c in cells:
            if tg == "td" and re.sub(r"<[^>]+>", "", c).strip():
                fixed = fixed.replace(f"<td{a}>{c}</td>", f"<th{a}>{c}</th>", 1)
        out = out.replace(r, fixed, 1)
    return out


def _fix_wrapped_header_cells(html: str, bbox: list, oracle_page: dict) -> str:
    """Colspan header sub-rows damaged by docling (p.82 family):
    (1) one span's text split across two adjacent cells ('API,' +
        'without a system prompt') -> merge to the span's true text;
    (2) the leading EMPTY cell dropped (the span starts well inside the
        table) -> restore it."""
    spans_xy = _row_spans_xy(oracle_page, bbox)
    sq2text = {}
    for s in _table_spans(oracle_page, bbox):
        if s["text"].strip():
            sq2text.setdefault(_squash(s["text"]), s["text"].strip())

    def logical_cols(row_tags):
        n = 0
        for _, a, _ in row_tags:
            m = re.search(r'colspan="(\d+)"', a)
            n += int(m.group(1)) if m else 1
        return n

    rows = re.findall(r"<tr>.*?</tr>", html, re.S)
    if not rows:
        return html
    full = logical_cols(re.findall(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", rows[0], re.S))
    out = html
    for ri, r in enumerate(rows):
        tags = re.findall(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", r, re.S)
        # a row under a lead cell that spans down to it has no lead of its own
        # to restore ('Accuracy' | 'Gap to English' under 'Evaluation',
        # claude-opus-4-7 p.215)
        if any(int(m.group(1)) > ri - k for k, above in enumerate(rows[:ri])
               if (m := re.match(r'<tr><t[hd][^>]*rowspan="(\d+)"', above))):
            continue
        # colspan rows are header-ish and always eligible; colspan-free
        # rows only when logically NARROWER than the table — full-width
        # data rows must never gain a spurious lead cell (the 0->35
        # displaced regression)
        has_colspan = any("colspan" in a for _, a, _ in tags)
        if len(tags) < 2 or (not has_colspan and logical_cols(tags) >= full):
            continue
        plain = [_cell_sq(c) for _, _, c in tags]
        changed = False
        # (1) merge a same-span split across cells 0/1
        if plain[0] and plain[1]:
            key = plain[0] + plain[1]
            if key in spans_xy and len(spans_xy[key]) == 1:
                tg, attr1 = tags[1][0], tags[1][1]
                import html as _h
                tags = ([(tg, attr1, _h.escape(sq2text[key], quote=False))]
                        + tags[2:])
                plain = [key] + plain[2:]
                changed = True
        # (2) restore the dropped empty lead cell
        hit = spans_xy.get(plain[0])
        if plain[0] and hit and len(hit) == 1 and hit[0][0] - bbox[0] > 60:
            tags = [(tags[0][0], "", "")] + tags
            changed = True
        # (3) distribute group labels over their column groups: ['', 'API…',
        # 'Claude.ai'] over 4 data columns -> colspan=2 each, so the label
        # visibly spans its group like the PDF (owner-flagged ambiguity)
        labels = [i for i, (_, a, c) in enumerate(tags)
                  if _cell_sq(c) and "colspan" not in a]
        if (tags and not _cell_sq(tags[0][2]) and labels
                and labels == list(range(1, len(tags)))):
            data_cols = full - 1
            n = len(labels)
            if n and data_cols % n == 0 and data_cols // n > 1:
                k = data_cols // n
                # group labels are bold in the PDF (span flags confirm on
                # every instance); rebuilt rows lost it — enforce uniformly
                tags = [tags[0]] + [
                    (g, f' colspan="{k}"',
                     c if "<b>" in c or g == "th" else f"<b>{c}</b>")
                    for g, a, c in tags[1:]]
                changed = True
        if changed:
            rebuilt = "<tr>" + "".join(
                f"<{g}{a}>{c}</{g}>" for g, a, c in tags) + "</tr>"
            out = out.replace(r, rebuilt, 1)
    return out


def _repair_rotation(html: str, bbox: list, oracle_page: dict) -> str:
    """Docling TableFormer cyclically mis-assigns columns on wide numeric
    tables. Repair per row from geometry: anchor the row's y-band via its
    unique-text cells, take each cell's span x within that band (duplicate
    values consume banded x's in order), and reorder cells by x. Rows that
    can't be fully matched are left alone — never half-repair."""
    rows = re.findall(r"<tr>.*?</tr>", html, re.S)
    if len(rows) < 3:
        return html
    spans_xy = _row_spans_xy(oracle_page, bbox)
    from collections import Counter as _C
    _counts = _C()
    for r in rows:
        tg = re.findall(r"<(t[hd])([^>]*)>", r)
        if not any("colspan" in a or "rowspan" in a for _, a in tg):
            _counts[len(tg)] += 1
    modal = _counts.most_common(1)[0][0] if _counts else 0
    # a row that already reads exactly as the PDF's tagged row needs no repair
    # (gemini-4-neon Table 5.1 p.45: 'High-risk' | 'health scenarios', one
    # label drawn as two abutting spans, was rebuilt into two cells and pushed
    # the row's scores a column right)
    tagged = {tuple(_tag_cell_sq(c) for c in tr["cells"])
              for t in _page_tags(oracle_page) for tr in t["rows"]}

    out = html
    for ri, r in enumerate(rows):
        tags = re.findall(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", r, re.S)
        if len(tags) < 2 or any("colspan" in a or "rowspan" in a for _, a, _ in tags):
            continue
        plain = [_cell_sq(c) for _, _, c in tags]
        sq = tuple(_squash(_INVISIBLE.sub("", p)) for p in plain)
        if sq in tagged:
            continue
        # nor does one whose filled cells do, where the tags hold FEWER cells
        # and none empty: docling wrote a merged label as the label plus an
        # empty cell, which the cell-fill merge settles. The rebuild put that
        # empty cell among the scores, moving them a column left (claude-
        # haiku-5-5 Table 8.1.A p.111, 'SWE-Bench Pro' over two columns)
        if "" in sq and sq[0] and tuple(c for c in sq if c) in tagged:
            continue
        band = _row_band(plain, spans_xy)
        if band is None:
            # no cell equals, prefixes, or contains a unique span: docling
            # detached the label's first word AND rotated the values ('Opus 5
            # | 100% | Claude 82.1%', fable-5.1 p.73). The row's characters
            # still identify its y-band exactly — rebuild from that band
            # under _rebuild_row's own multiset guard.
            band = _band_by_multiset(plain, oracle_page, bbox)
            if band is not None:
                rb = _rebuild_row(r, tags, plain, band, oracle_page, bbox, modal)
                # only a row whose CELL CONTENTS move is damaged; a row the
                # multiset merely re-spaces (a wrapped cell whose link span
                # sits mid-line, appendix 9.1 '(Section 7.2.1 only)') keeps
                # docling's own spacing
                if rb and [_cell_sq(c) for c in re.findall(
                        r"<t[hd][^>]*>(.*?)</t[hd]>", rb, re.S)] != plain:
                    out = out.replace(r, rb, 1)
            continue
        if any(not p for p in plain):
            # an empty cell defeats pool matching but not the geometric
            # rebuild (p.82 row with '' + glued 'N/A N/A')
            rb = _rebuild_row(r, tags, plain, band, oracle_page, bbox, modal)
            if rb:
                out = out.replace(r, rb, 1)
            continue
        if modal and len(tags) != modal:
            # cell count differs from the table's column count: shape damage
            # (a wrapped header cell split in two + dropped empty, p.82) —
            # geometric rebuild, never per-cell reorder
            rb = _rebuild_row(r, tags, plain, band, oracle_page, bbox, modal)
            if rb:
                out = out.replace(r, rb, 1)
            continue
        from collections import Counter
        fn_digits = [_squash(s["text"]) for s in _table_spans(oracle_page, bbox)
                     if s.get("zone") == "fnref"
                     and band[0] <= (s["bbox"][1] + s["bbox"][3]) / 2 <= band[1]]
        keymap = {}
        for t2 in set(plain):
            if t2 in spans_xy:
                keymap[t2] = t2
                continue
            # 'LLMtraining3(avgspeedup)': the 3 is a baked-in fnref digit —
            # match the digit-stripped variant instead of rebuilding
            for d in fn_digits:
                v = t2.replace(d, "", 1)
                if v in spans_xy:
                    keymap[t2] = v
                    break
        plain = [keymap.get(p2, p2) for p2 in plain]
        need = Counter(plain)
        pool = {t2: sorted(x for x, y in spans_xy.get(t2, []) if band[0] <= y <= band[1])
                for t2 in need}
        if any(len(pool[t2]) < n2 for t2, n2 in need.items()):
            # last resort for garbled rows (mis-glued AND rotated, p.269/297):
            # rebuild the whole row from the band's spans in x-order, but only
            # under char-multiset equality — same content, re-segmented
            rb = _rebuild_row(r, tags, plain, band, oracle_page, bbox, modal)
            if rb:
                out = out.replace(r, rb, 1)
            continue
        if ri == 0:
            continue
        taken = {t2: 0 for t2 in need}
        cell_x = []
        for p2 in plain:
            cell_x.append(pool[p2][taken[p2]])
            taken[p2] += 1
        if len(set(cell_x)) != len(cell_x):
            continue
        perm = sorted(range(len(cell_x)), key=lambda i: cell_x[i])
        if perm == list(range(len(cell_x))):
            continue
        inner = [tags[i][2] for i in perm]
        rebuilt = "<tr>" + "".join(
            f"<{tg}{a}>{c}</{tg}>" for (tg, a, _), c in zip(tags, inner)) + "</tr>"
        out = out.replace(r, rebuilt, 1)
    return out


def _row_geometry(plain, oracle_page, bbox, spans_xy):
    """(band, {cell_index: [x0, x1, y0, y1]}) for a row: its y-band and the
    x-clusters of its banded spans (plus hanging sub-lines), mapped in order
    onto the row's non-empty cells. (band, None) when the cluster count
    disagrees with the cell count; (None, None) when nothing anchors it."""
    band = _row_band(plain, spans_xy) or _band_by_multiset(plain, oracle_page, bbox)
    if band is None:
        return None, None
    inviz = re.compile("[\u200b\u200c\u200d\ufeff\u00ad]")
    allspans = [s for s in _table_spans(oracle_page, bbox)
                if inviz.sub("", s["text"]).strip() and s.get("zone") != "fnref"]
    chosen = [s for s in allspans
              if band[0] <= (s["bbox"][1] + s["bbox"][3]) / 2 <= band[1]]
    for _ in range(2):
        for s in allspans:
            if s in chosen:
                continue
            sb = s["bbox"]
            if any(min(sb[2], m["bbox"][2]) - max(sb[0], m["bbox"][0]) > 0
                   and -1 <= sb[1] - m["bbox"][3] <= 5 for m in chosen):
                chosen.append(s)
    chosen.sort(key=lambda s: s["bbox"][0])
    clusters: list = []
    for s in chosen:
        sb = s["bbox"]
        if clusters and min(sb[2], clusters[-1][1]) - max(sb[0], clusters[-1][0]) > 0:
            clusters[-1][1] = max(clusters[-1][1], sb[2])
            clusters[-1][2] = min(clusters[-1][2], sb[1])
            clusters[-1][3] = max(clusters[-1][3], sb[3])
        else:
            clusters.append([sb[0], sb[2], sb[1], sb[3]])
    nonempty = [i for i, p in enumerate(plain) if p]
    if len(clusters) != len(nonempty):
        return band, None
    return band, dict(zip(nonempty, clusters))


def _merge_cells_by_fill(html: str, bbox: list, oracle_page: dict) -> str:
    """Docling emits EMPTY grid cells where the PDF has ONE merged cell: the
    dark header corner ('Model' / 'Evaluation') spanning both header rows and
    both label columns (fable-5.1 pp.88, 167 — and the corner over the §4
    tables' sub-header rows), and a row label spanning its two sub-rows
    ('Humanity's Last Exam' over No tools / With tools, p.167, in a table with
    no other rowspan for _promote_split_rowspan's consistency test). The
    page's cell FILLS settle it: the fill rect under a non-empty cell's text
    that also covers the empty cell's region is one drawn cell — a left
    neighbour gives colspan, an upper neighbour gives rowspan; two separately
    drawn rects, even of one colour, never merge. Per-card manifest knob
    `merge_cells_by_fill` (D16 scoped idiom, cf. D46): the certified cards
    keep their canon until the owner adjudicates the same corners there."""
    fills = [f for f in oracle_page.get("fills", [])
             if bbox[0] - 3 <= f["bbox"][0] and f["bbox"][2] <= bbox[2] + 3
             and bbox[1] - 3 <= f["bbox"][1] and f["bbox"][3] <= bbox[3] + 3]
    if not fills:
        return html

    def fill_at(x, y):
        hits = [f for f in fills
                if f["bbox"][0] - 1 <= x <= f["bbox"][2] + 1
                and f["bbox"][1] - 1 <= y <= f["bbox"][3] + 1]
        if not hits:
            return None
        return min(hits, key=lambda f: (f["bbox"][2] - f["bbox"][0])
                   * (f["bbox"][3] - f["bbox"][1]))

    def span_of(attrs, name):
        m = re.search(rf'{name}="(\d+)"', attrs)
        return int(m.group(1)) if m else 1

    def set_span(attrs, name, n):
        attrs = re.sub(rf'\s*{name}="\d+"', "", attrs)
        return attrs + (f' {name}="{n}"' if n > 1 else "")

    rows = re.findall(r"<tr>.*?</tr>", html, re.S)
    if len(rows) < 2:
        return html
    spans_xy = _row_spans_xy(oracle_page, bbox)
    parsed = []
    for r in rows:
        tags = [list(t) for t in re.findall(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", r, re.S)]
        plain = [_cell_sq(c) for _, _, c in tags]
        band, geo = _row_geometry(plain, oracle_page, bbox, spans_xy)
        parsed.append({"tags": tags, "plain": plain, "band": band, "geo": geo,
                       "cols": [], "src": r})
    active: dict[int, int] = {}   # logical column -> last row index it is covered to
    changed = False
    for ri, row in enumerate(parsed):
        tags, plain, band, geo = row["tags"], row["plain"], row["band"], row["geo"]
        # colspan: an empty cell whose region lies inside the LEFT neighbour's fill
        if geo is not None and band is not None:
            ymid = (band[0] + band[1]) / 2
            j = 1
            while j < len(tags):
                if plain[j] or not plain[j - 1] or (j - 1) not in geo:
                    j += 1
                    continue
                g = geo[j - 1]
                f_left = fill_at((g[0] + g[1]) / 2, ymid)
                nxt = next((geo[k][0] for k in range(j + 1, len(tags))
                            if plain[k] and k in geo), bbox[2])
                if f_left is None or fill_at((g[1] + nxt) / 2, ymid) is not f_left:
                    j += 1
                    continue
                tags[j - 1][1] = set_span(
                    tags[j - 1][1], "colspan",
                    span_of(tags[j - 1][1], "colspan") + span_of(tags[j][1], "colspan"))
                del tags[j], plain[j]
                geo = {(k if k < j else k - 1): v for k, v in geo.items() if k != j}
                row["geo"] = geo
                changed = True
        covered = {c for c, last in active.items() if last >= ri}
        cols, col = [], 0
        for _, attrs, _ in tags:
            while col in covered:
                col += 1
            cols.append(col)
            col += span_of(attrs, "colspan")
        row["cols"] = cols
        # rowspan: an empty cell under a cell whose fill continues into this row
        if band is not None:
            ymid = (band[0] + band[1]) / 2
            drop: set = set()
            for ci in range(len(tags)):
                if plain[ci] or ci in drop:
                    continue
                cc = cols[ci]
                owner = None
                for rj in range(ri - 1, -1, -1):
                    prow = parsed[rj]
                    hit = next((cj for cj, pc in enumerate(prow["cols"])
                                if pc <= cc < pc + span_of(prow["tags"][cj][1], "colspan")), None)
                    if hit is not None:
                        owner = (rj, hit)
                        break
                if owner is None:
                    continue
                rj, cj = owner
                prow = parsed[rj]
                if not prow["plain"][cj] or prow["geo"] is None or cj not in prow["geo"]:
                    continue
                g = prow["geo"][cj]
                cx = (g[0] + g[1]) / 2
                f_up = fill_at(cx, (g[2] + g[3]) / 2)
                if f_up is None or fill_at(cx, ymid) is not f_up:
                    continue
                oc = prow["cols"][cj]
                ow = span_of(prow["tags"][cj][1], "colspan")
                members = [k for k in range(len(tags)) if oc <= cols[k] < oc + ow]
                if any(plain[k] for k in members):
                    continue
                need = ri - rj + 1
                if span_of(prow["tags"][cj][1], "rowspan") < need:
                    prow["tags"][cj][1] = set_span(prow["tags"][cj][1], "rowspan", need)
                for c2 in range(oc, oc + ow):
                    active[c2] = max(active.get(c2, -1), ri)
                drop.update(members)
                changed = True
            if drop:
                row["tags"] = [t for k, t in enumerate(tags) if k not in drop]
                row["plain"] = [p for k, p in enumerate(plain) if k not in drop]
                row["cols"] = [c for k, c in enumerate(cols) if k not in drop]
        # register this row's own rowspans for the rows below
        for ci, (_, attrs, _) in enumerate(row["tags"]):
            rs = span_of(attrs, "rowspan")
            if rs > 1:
                for c2 in range(row["cols"][ci], row["cols"][ci] + span_of(attrs, "colspan")):
                    active[c2] = max(active.get(c2, -1), ri + rs - 1)
    if not changed:
        return html
    out = html
    for row in parsed:
        rebuilt = "<tr>" + "".join(f"<{tg}{a}>{c}</{tg}>" for tg, a, c in row["tags"]) + "</tr>"
        if rebuilt != row["src"]:
            out = out.replace(row["src"], rebuilt, 1)
    return out


def _clean_html(html: str) -> str:
    html = re.sub(r"\s+", " ", html).replace("> <", "><").strip()
    return html


def extract(page_nos: list[int]):
    import fitz
    from docling.document_converter import DocumentConverter

    src = fitz.open(CARD / "source.pdf")
    conv = DocumentConverter()
    cache = _load()
    for pno in page_nos:
        H = src[pno - 1].rect.height
        mini = fitz.open()
        mini.insert_pdf(src, from_page=pno - 1, to_page=pno - 1)
        mp = Path(tempfile.mkdtemp()) / "p.pdf"
        mini.save(mp)
        doc = conv.convert(mp).document
        entries = []
        for t in doc.tables:
            bb = t.prov[0].bbox
            # docling BOTTOMLEFT -> PyMuPDF TOPLEFT (same page dimensions)
            x0, x1 = bb.l, bb.r
            y0, y1 = H - bb.t, H - bb.b
            entries.append({"bbox": [round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1)],
                            "html": _clean_html(t.export_to_html(doc))})
        cache[str(pno)] = entries
        print(f"p.{pno}: {len(entries)} table(s)")
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(cache, indent=1))
    print(f"cached {len(cache)} pages -> {CACHE}")


if __name__ == "__main__":
    pages = [int(a) for a in sys.argv[1:]]
    if not pages:
        import re as _re
        pages = sorted({int(m) for p in (CARD / "sections").glob("*.md")
                        for blk in _re.findall(r"<table.*?</table>", p.read_text(), _re.S)
                        for m in _re.findall(r"<!-- p\.(\d+) -->",
                                             p.read_text()[:p.read_text().find(blk)][-4000:])[-1:]})
        # simpler: just pass pages explicitly; fall back to known table pages
        pages = pages or [19, 20, 49, 51, 61, 72, 73, 77, 79, 80, 82, 85, 86, 89, 91,
                          95, 96, 98, 235, 236, 244, 252, 253, 264, 269, 297,
                          309, 310, 311, 312, 313, 314, 315, 316, 317, 318]
    extract(pages)
