"""PDF → per-page mechanical facts (the verification oracle, decision D14).

Dumb by design: emits facts with zone tags; *policy* (what's excluded from which
invariant) lives in invariants.py + the card's style manifest. Caches to JSON.

Zones:
  body          regular content text
  pagenum       bare page-number footer (excluded from T1)
  fnref         superscript footnote reference digits (counted by FN1, not T1)
  fnbody        footnote body text at page bottom (FN1 stream, not main T1)
  figure        text inside a raster image rect (excluded from T1 — charts)
"""

import json
import re
from pathlib import Path

import fitz

import norm
import pdftext

BOLD, ITALIC, SUPER = 16, 2, 1
BODY_SIZE = 11.0  # this card's body font size


def _hex(c: int) -> str:
    return f"#{c:06x}"


def _image_rects(page) -> list[fitz.Rect]:
    """Every raster draw's rect in DRAWING order — the order figures-map.json
    lists them in, which the generator pairs them with. Listing them per image
    object instead repeats every rect of an object used more than once
    (claude-haiku-5-5 p.73: two charts drawn again for their title and legend)."""
    return [fitz.Rect(i["bbox"]) for i in page.get_image_info()]


def _zone(span, page_height, image_rects):
    # NOTE: no exclusion for text "inside" raster image rects — raster-internal
    # text is pixels, not text-layer spans; any text-layer span overlapping an
    # image rect is real overlay text (typically a caption under an oversized
    # chart bbox — see p.139). Vector-chart furniture text is a separate, still
    # open exclusion (drawing-cluster zones; experiment 03).
    text = span["text"].strip()
    if fitz.Rect(span["bbox"]).y1 > page_height - 45 and re.fullmatch(r"\d+", text):
        return "pagenum"
    if span["flags"] & SUPER and re.fullmatch(r"\d+", text):
        return "fnref"
    return "body"


FN_SEPARATOR_WIDTH = 144.0  # Google Docs draws the footnote rule 2in wide
FOOTER_MARGIN = 72.0  # Google Docs' default 1in bottom margin holds the footer


def _footnote_separator_y(page) -> float | None:
    """y of the footnote separator: a thin black stroke exactly 2in wide.
    It opens the footnote region whatever the notes' type size — the
    publisher set opus-5.5 fn 11/12 (pp.136-137) at the 11pt body size, so a
    small-type walk alone read them as prose. Underlines (other widths,
    link colours) never match."""
    ys = [d["rect"].y0 for d in page.get_drawings()
          if d.get("fill") is None and d.get("color") is not None
          and max(d["color"]) < 0.2 and d["rect"].height <= 1.5
          and abs(d["rect"].width - FN_SEPARATOR_WIDTH) <= 1]
    return max(ys) if ys else None


def _tag_tables(page) -> list[dict]:
    """The page's TAGGED tables (Google Docs exports a structure tree):
    Table → TR → TH/TD → P, each P with its text lines (bbox + text). The
    PDF's own record of table rows, cells and paragraphs — including rows a
    page break cuts (the same TR index on both pages) and soft returns (a
    line ending in U+200B inside one P). Additive `tags` oracle key."""
    try:
        raw = page.get_text("rawdict", flags=fitz.TEXTFLAGS_RAWDICT | fitz.TEXT_COLLECT_STRUCTURE)
    except Exception:   # untagged or unsupported: no structure facts
        return []

    def lines_of(block, out):
        if block.get("type") == 0:
            for ln in block.get("lines", []):
                # superscript footnote numerals are refs, not cell text (the
                # canonical cell carries them as [^N]): '…(Exploratory)¹⁴:' p.41
                text = "".join(ch["c"] for sp in ln["spans"]
                               if not (sp.get("flags", 0) & SUPER
                                       and "".join(c["c"] for c in sp["chars"]).strip().isdigit())
                               for ch in sp["chars"])
                if text.strip():
                    out.append([round(v, 1) for v in ln["bbox"]] + [text])
        for child in block.get("blocks", []) or []:
            lines_of(child, out)
        return out

    def role(b):
        return b.get("std") or b.get("raw") or ""

    tables = []

    def walk(b):
        if b.get("type") != 2:
            return
        if role(b) == "Table":
            rows = []
            for tr in b.get("blocks", []) or []:
                if tr.get("type") != 2 or role(tr) != "TR":
                    continue
                cells = []
                for cell in tr.get("blocks", []) or []:
                    if cell.get("type") != 2 or role(cell) not in ("TD", "TH"):
                        continue
                    paras = []
                    for para in cell.get("blocks", []) or []:
                        # the page footer is tagged into the last cell on
                        # some pages ('15' at y 728-742, p.16): bare integers
                        # in the bottom margin and blank lines are not cell text
                        ls = [l for l in lines_of(para, [])
                              if not (l[3] > page.rect.height - 72
                                      and re.fullmatch(r"\d+", l[4].strip()))
                              and l[4].replace("\u200b", "").strip()]
                        if ls:
                            paras.append({"i": para.get("index"), "lines": ls})
                    cells.append({"tag": role(cell), "index": cell.get("index"), "paras": paras})
                rows.append({"tr": tr.get("index"), "cells": cells})
            tables.append({"table": b.get("index"), "rows": rows})
            return
        for child in b.get("blocks", []) or []:
            walk(child)

    for b in raw.get("blocks", []):
        walk(b)
    return tables


def extract_page(page) -> dict:
    H = page.rect.height
    fn_separator = _footnote_separator_y(page)
    image_rects = _image_rects(page)
    spans = []
    line_id = 0
    for blk_id, blk in enumerate(pdftext.page_dict(page)["blocks"]):
        if blk["type"] != 0:
            continue
        for line in blk["lines"]:
            line_id += 1
            for s in line["spans"]:
                if not s["text"].strip():
                    continue
                spans.append(
                    {
                        "text": s["text"],
                        "size": round(s["size"], 1),
                        "bold": bool(s["flags"] & BOLD) or "Bold" in s["font"],
                        "italic": bool(s["flags"] & ITALIC) or "Italic" in s["font"],
                        "super": bool(s["flags"] & SUPER),
                        "color": _hex(s["color"]),
                        "font": s["font"],
                        "bbox": [round(v, 1) for v in s["bbox"]],
                        "flags": s["flags"],
                        "line": line_id,
                        "block": blk_id,
                    }
                )
    for s in spans:
        s["zone"] = _zone(s, H, image_rects)
    # A footer page number can sit above the 45pt band: gemini-4-argon's
    # (Google DeepMind's template) sits 50pt up, so it leaked into prose as
    # quoted '10' paragraphs and a trailing '11' on footnotes. Google Docs
    # puts the footer inside the 1in bottom margin, below all body text, so
    # a bare integer that is ALONE on the page's lowest text row there is the
    # page number whatever its exact height.
    if spans:
        lowest = max(s["bbox"][1] for s in spans)
        bottom_row = [s for s in spans if s["bbox"][1] >= lowest - 1.0]
        if len(bottom_row) == 1:
            s = bottom_row[0]
            if (s["zone"] == "body" and re.fullmatch(r"\d+", s["text"].strip())
                    and s["bbox"][3] > H - FOOTER_MARGIN):
                s["zone"] = "pagenum"

    # footnote bodies: line-level pass. A footnote starts at a small-font line
    # in the bottom ~28% whose text begins with a 1-2 digit marker; subsequent
    # small-font lines continue it until a body-size line appears.
    lines: dict[int, list[dict]] = {}
    for s in spans:
        lines.setdefault(s["line"], []).append(s)
    fn_mode = False
    cur_n = None
    footnotes: dict = {}
    # iterate by VISUAL position: PyMuPDF block order can put a marker line
    # before unmarked lines that sit ABOVE it (the p.114 fn15/16 graft)
    infos = []
    for _, line_spans in sorted(lines.items(),
                                key=lambda kv: min(s["bbox"][1] for s in kv[1])):
        body_spans = [s for s in line_spans if s["zone"] == "body"]
        if not body_spans:
            continue
        first = body_spans[0]
        top = min(s["bbox"][1] for s in body_spans)
        small = (first["size"] <= BODY_SIZE - 0.8
                 or (fn_separator is not None and top > fn_separator))
        marker_shape = bool(
            first["size"] <= 7.5
            and re.fullmatch(r"\d{1,2}", first["text"].strip())
        )
        infos.append({"body_spans": body_spans, "first": first, "small": small,
                      "marker_shape": marker_shape,
                      "top": min(s["bbox"][1] for s in body_spans),
                      "bottom": max(s["bbox"][3] for s in body_spans)})
    # the footnote REGION is the page's maximal contiguous BOTTOM run of
    # sub-body-size lines. A fixed y>0.6H marker gate missed documents whose
    # footnotes fill more than the bottom 40% of the page (risk-report p.50:
    # fn24 quotes a full paragraph; p.117 is footnote-dominated) — the region
    # walk keys on structure, not an absolute height.
    region_top = None
    for inf in reversed(infos):
        if not inf["small"]:
            break
        region_top = inf["top"]
    for inf in infos:
        inf["is_marker"] = (inf["marker_shape"] and region_top is not None
                            and inf["top"] >= region_top - 0.5)
    # cross-page continuation: unmarked small bottom-region lines chained
    # immediately ABOVE the page's first marker line are the tail of the
    # PREVIOUS page's last footnote -> keyed "cont"
    cont_idx = set()
    mi = next((i for i, inf in enumerate(infos) if inf["is_marker"]), None)
    if mi is None and fn_separator is not None:
        # a footnote region holding ONLY the previous page's continued note
        # (no marker of its own): the separator opens it, so every line
        # below the rule is that tail (gemini-4-argon p.36, footnote 11 —
        # it was body text, stranded between the halves of a sentence)
        cont_idx = {j for j, inf in enumerate(infos)
                    if inf["top"] > fn_separator and norm.INVISIBLES.sub(
                        "", "".join(s["text"] for s in inf["body_spans"])).strip()}
    if mi is not None:
        edge = infos[mi]["top"]
        j = mi - 1
        while j >= 0:
            inf = infos[j]
            # (nothing above the separator is a note: a small caption can end
            # just over it, claude-mythos-preview p.195)
            if (not inf["small"] or inf["is_marker"]
                    or edge - inf["bottom"] > 14
                    or (fn_separator is not None and inf["bottom"] <= fn_separator)):
                break
            cont_idx.add(j)
            edge = inf["top"]
            j -= 1
    for idx in sorted(cont_idx):
        bs = infos[idx]["body_spans"]
        for s in bs:
            s["zone"] = "fnbody"
            s["fn"] = "cont"
        footnotes.setdefault("cont", "")
        footnotes["cont"] += " " + "".join(s["text"] for s in bs)
    for idx, inf in enumerate(infos):
        if idx in cont_idx:
            continue
        body_spans, first = inf["body_spans"], inf["first"]
        small, is_marker = inf["small"], inf["is_marker"]
        if is_marker:
            # a footnote body line leads with the marker digit in tiny type
            # (~6.6pt vs 11pt body) — the only reliable signature
            fn_mode = True
            cur_n = int(first["text"].strip())
            footnotes.setdefault(cur_n, "")
        elif fn_mode and not small:
            fn_mode, cur_n = False, None
        if fn_mode:
            for s in body_spans:
                s["zone"] = "fnbody"
                s["fn"] = cur_n
            if is_marker:
                first["fn_marker"] = True   # the leading digit, not body text
            if cur_n is not None:
                body = "".join(s["text"] for s in body_spans if not (is_marker and s is first))
                footnotes[cur_n] += " " + body

    links = {"uri": [], "goto": []}
    seen_uris = {}
    for l in page.get_links():
        anchor = pdftext.clip_text(page, l["from"]).strip().replace("\n", " ")
        if l["kind"] == fitz.LINK_URI:
            # a line-wrapped URL yields multiple annotations for ONE logical
            # link — merge same-URI annotations on a page
            rect = [round(v, 1) for v in fitz.Rect(l["from"])]
            if l["uri"] in seen_uris:
                seen_uris[l["uri"]]["anchor"] += anchor
                seen_uris[l["uri"]]["rects"].append(rect)
            else:
                entry = {"anchor": anchor, "uri": l["uri"], "rects": [rect]}
                seen_uris[l["uri"]] = entry
                links["uri"].append(entry)
        elif l["kind"] in (fitz.LINK_GOTO, fitz.LINK_NAMED):
            dest_page = (l.get("page") if l.get("page") is not None else -1) + 1
            entry = {"anchor": anchor, "dest_page": dest_page,
                     "rects": [[round(v, 1) for v in fitz.Rect(l["from"])]]}
            if l.get("to") is not None:   # dest y disambiguates multi-heading pages
                try:
                    # PDF destinations are BOTTOM-UP; span bboxes are
                    # top-down. Storing the raw value made every geometric
                    # comparison in run.anchor_for fail its <= test, so a
                    # multi-heading destination page silently fell back to
                    # its FIRST heading (p.121 '…threat model' → §4.2 where
                    # the dest names §4.2.1; ~125 links per card sit on such
                    # pages). Convert to top-down here, at the source.
                    entry["dest_y"] = round(H - l["to"].y, 1)
                except Exception:
                    pass
            if dest_page == 0:  # named dest that doesn't resolve in the PDF's name tree
                entry["unresolvable"] = True
                entry["name"] = l.get("nameddest") or l.get("name") or ""
            links["goto"].append(entry)

    pills, boxes, rules, fills, strokes, checkboxes = [], [], [], [], [], []
    hrules, vrules = [], []
    for d in page.get_drawings():
        if d.get("fill") is None and d.get("color") is not None:
            # every drawn HORIZONTAL / VERTICAL segment, any length/colour
            # (additive `hrules` / `vrules` keys): a ruled table's drawn
            # grid, which the 250pt-capped `rules` loses on wide tables
            # (gemini-4-argon p.18) and never records vertically
            for it in d["items"]:
                if it[0] != "l":
                    continue
                a, b = it[1], it[2]
                if abs(a.y - b.y) < 0.5 and abs(b.x - a.x) >= 8:
                    hrules.append([round(min(a.x, b.x), 1), round(a.y, 1),
                                   round(max(a.x, b.x), 1), round(b.y, 1)])
                elif abs(a.x - b.x) < 0.5 and abs(b.y - a.y) >= 8:
                    vrules.append([round(a.x, 1), round(min(a.y, b.y), 1),
                                   round(b.x, 1), round(max(a.y, b.y), 1)])
        if d.get("fill") is None:
            # stroke-only paths: thin horizontal strokes are underline rules
            r = d["rect"]
            if (d.get("color") is not None and max(d["color"]) < 0.3
                    and r.height <= 1.5 and r.width >= 8):
                strokes.append(r)
            if d.get("color") is not None and r.height <= 2.5 and 8 <= r.width <= 250:
                col = "#" + "".join(f"{int(round(v * 255)):02x}" for v in d["color"])
                rules.append({"color": col, "bbox": [round(v, 1) for v in r]})
            continue
        r = d["rect"]
        col = "#" + "".join(f"{int(round(v * 255)):02x}" for v in d["fill"])
        if r.height >= 3 and r.width >= 3 and col != "#ffffff":
            # every non-white filled rect, unclassified: table CELL fills
            # (a narrow two-row label cell is neither box nor pill above)
            fills.append({"color": col, "bbox": [round(v, 1) for v in r]})
        if 8 <= r.width <= 13 and abs(r.width - r.height) < 0.5 and len(d["items"]) == 12:
            # a drawn checkbox: the outline of a small rounded square, which no
            # character of the text stands for
            checkboxes.append([round(v, 1) for v in r])
        is_box = (r.height >= 30 and r.width >= 100) or (r.height >= 12 and r.width >= 250)
        if is_box:
            # wide rect = container/bubble/panel (incl. single-line turn bubbles)
            boxes.append({"color": col, "bbox": [round(v, 1) for v in r]})
        elif 6 < r.height < 30 and 9 < r.width < 250:  # 9pt: tiny '[…]' placeholder pills count
            # narrow rect = inline pill (chip / placeholder / code span)
            t = pdftext.clip_text(page, r).strip().replace("\n", " ")
            if t:
                pills.append({"color": col, "text": t, "bbox": [round(v, 1) for v in r]})
        elif r.height <= 2.5 and 8 <= r.width <= 250:
            # thin rule = underline candidate (FL-09: legend-bearing underlines)
            rules.append({"color": col, "bbox": [round(v, 1) for v in r]})

    # prose underlines (additive key): a thin dark stroke of ANY width that
    # hugs the bottom of a body span — Google Docs underlines whole runs, so
    # a line-length underline exceeds the 250pt `rules` cap (opus-5.5 p.42)
    underlines = [
        {"bbox": [round(v, 1) for v in r]} for r in strokes
        if any(s["zone"] == "body" and s["bbox"][3] - 2.5 <= r.y0 <= s["bbox"][3] + 0.5
               and min(s["bbox"][2], r.x1) - max(s["bbox"][0], r.x0) > 4
               for s in spans)]
    out = {
        "spans": spans,
        "links": links,
        "pills": pills,
        "boxes": boxes,
        "fills": fills,
        "rules": rules,
        "footnotes": footnotes,
        "image_rects": [[round(v, 1) for v in r] for r in image_rects],
        "n_raster_images": len(set(map(tuple, [tuple(r) for r in image_rects]))),
    }
    if checkboxes:
        out["checkboxes"] = checkboxes
    if underlines:
        out["underlines"] = underlines
    tags = _tag_tables(page)
    if tags:
        out["tags"] = tags
    if hrules:
        out["hrules"] = hrules
    if vrules:
        out["vrules"] = vrules
    return out


def _boxes_in_place(ordered: list[list[dict]], boxes: list[dict]) -> list[list[dict]]:
    """A browser paints some boxes after the text printed below them (claude-
    opus-4-7 p.176: the page's first box comes last). The lines of a box as
    wide as the text, drawn in one run, are read before the first line below
    it. Nothing else moves: narrower boxes may be table cells."""
    for b in boxes:
        x0, y0, x1, y1 = b["bbox"]
        if x1 - x0 < 300:
            continue
        held = [i for i, spans in enumerate(ordered)
                if all(x0 - 2 <= s["bbox"][0] and s["bbox"][2] <= x1 + 2
                       and y0 - 2 <= s["bbox"][1] and s["bbox"][3] <= y1 + 2 for s in spans)]
        if not held or held != list(range(held[0], held[-1] + 1)):
            continue
        below = next((i for i in range(held[0])
                      if min(s["bbox"][1] for s in ordered[i]) >= y1 - 2), None)
        if below is not None:
            ordered = (ordered[:below] + ordered[held[0]:held[-1] + 1]
                       + ordered[below:held[0]] + ordered[held[-1] + 1:])
    return ordered


def page_body_text(p: dict) -> str:
    """Body text of an extracted page: spans joined within a line (inserting a
    space only when there is a real x-gap between spans), lines joined with
    spaces, end-of-line hyphenations joined (allowlist A1)."""
    lines: dict[int, list[dict]] = {}
    for s in p["spans"]:
        if s["zone"] == "body":
            lines.setdefault(s["line"], []).append(s)
    def _hyphen_bullet(spans):
        # a HYPHEN list marker ('-​', gemini-4-argon p.179) is list structure,
        # like the ● glyphs norm drops: alone on its PyMuPDF line, with the
        # item text opening 6–16pt to its right on the same row. A table's
        # '-' placeholder cell (fable-5 pp.251-252) has no such neighbour.
        if len(spans) != 1 or spans[0]["text"].strip() != "-​":
            return False
        b = spans[0]["bbox"]
        return any(s is not spans[0] and s["zone"] == "body"
                   and abs(s["bbox"][1] - b[1]) < 4
                   and 6 <= s["bbox"][0] - b[2] <= 16 for s in p["spans"])

    pills = [pl["bbox"] for pl in p.get("pills", [])]

    def _in_pill(s):
        cx, cy = (s["bbox"][0] + s["bbox"][2]) / 2, (s["bbox"][1] + s["bbox"][3]) / 2
        return any(b[0] <= cx <= b[2] and b[1] <= cy <= b[3] for b in pills)

    ordered = [spans for _, spans in sorted(lines.items())]
    if p.get("browser_print"):
        ordered = _boxes_in_place(ordered, p.get("boxes", []))
    # a smart chip's label is DRAWN after the text it introduces but printed
    # to its left on the same row ('Weak ▾ Elicitation specific…', alignment-
    # risk-update-claude-mythos-preview pp.45-55): a pill-only line that
    # follows a same-row line starting to its right reads first, as printed
    if pills:
        for i in range(1, len(ordered)):
            a, b = ordered[i - 1], ordered[i]
            if (all(_in_pill(sp) for sp in b)
                    and abs((a[0]["bbox"][1] + a[0]["bbox"][3])
                            - (b[0]["bbox"][1] + b[0]["bbox"][3])) / 2 < 3
                    and max(sp["bbox"][2] for sp in b) <= a[0]["bbox"][0] + 2):
                ordered[i - 1], ordered[i] = b, a
    rendered, mono_flags = [], []
    for spans in ordered:
        if _hyphen_bullet(spans):
            continue
        buf = norm.guard_inline_hyphens(spans[0]["text"])
        for prev, cur in zip(spans, spans[1:]):
            gap = cur["bbox"][0] - prev["bbox"][2]
            # a numbered list marker ends in a ZWSP whose advance can overlap
            # the item text ('10.​' | 'Network…', sabotage-risk-report-claude-
            # opus-4-6 p.53): the marker is always its own token
            marker = re.fullmatch(r"\d+\.\u200b", prev["text"].strip(" ")) is not None
            buf += (" " if gap > 1.0 or marker else "") + norm.guard_inline_hyphens(cur["text"])
        rendered.append(buf)
        mono_flags.append(any("Mono" in sp.get("font", "") or "Courier" in sp.get("font", "")
                              or "Inconsolata" in sp.get("font", "")
                              for sp in spans))
    # a continuation opening with a hyphen joins TIGHT (the wrap fell inside
    # a hyphenated compound / URL: 'national-security' | '-relevant').
    # MONO lines are exempt: a code box prints its wrap as a real line break
    # and the md fence keeps it verbatim, so joining would desync the two
    # (the §9.2 blocklist URLs on both certified cards).
    buf = ""
    for i, (ln, mono) in enumerate(zip(rendered, mono_flags)):
        if i and not (not mono and not mono_flags[i - 1]
                      and (norm.wrap_joins_tight(buf, ln) or norm.cuts_word(buf, ln))):
            buf += " "
        buf += ln
    text = buf
    # join end-of-line hyphenations (A1, shared with the serializer so both
    # T1 sides transform identically — incl. the suspended-compound family
    # exception, risk-report p.181)
    return norm.join_wrap_hyphens(text)


def page_footnotes(p: dict) -> str:
    return " ".join(s["text"] for s in p["spans"] if s["zone"] == "fnbody")


def _mark_unflagged_refs(pages: list[dict]) -> None:
    """UNFLAGGED superscript refs: PyMuPDF sets no superscript flag on a ref
    raised on a HEADING line ('4 CB²⁴ weapons threat model 1', risk-report-
    2026-02 p.64: 9.6pt digits on a 16pt line). Geometry decides: digits the
    page defines as a note, at most 0.7x the size of an abutting same-line
    neighbour and sitting clearly above its baseline."""
    for p in pages:
        page_defs = {str(n) for n in p["footnotes"] if str(n) != "cont"}
        if not page_defs:
            continue
        for s in p["spans"]:
            t = s["text"].strip()
            if s["zone"] != "body" or t not in page_defs:
                continue
            x0, y0, x1, y1 = s["bbox"]
            for o in p["spans"]:
                ob = o["bbox"]
                if (o is not s and o["zone"] == "body" and o["text"].strip()
                        and s["size"] <= 0.7 * o["size"]
                        and min(y1, ob[3]) - max(y0, ob[1]) > 0
                        and (abs(ob[0] - x1) <= 2 or abs(x0 - ob[2]) <= 2)
                        and y1 <= ob[3] - 0.25 * (ob[3] - ob[1])):
                    s["zone"] = "fnref"
                    break


def _mark_powers(pages: list[dict]) -> None:
    """'τ²': printed as a superscript like an orphan ref, but no ref at all."""
    for p in pages:
        for s in p["spans"]:
            if s["zone"] not in ("body", "fnref") or not s["text"].strip().isdigit():
                continue
            x0, y0, _, y1 = s["bbox"]
            base = next((o for o in p["spans"]
                         if o["zone"] == "body" and norm.POWER_BASE.search(o["text"])
                         and s["size"] <= 0.7 * o["size"] and abs(x0 - o["bbox"][2]) <= 2
                         and y0 < o["bbox"][3] and y1 < o["bbox"][3] - 1), None)
            if base:
                base["text"] = base["text"].rstrip()
                s.update(zone="fnref", orphan=True, power=True)


def extract(pdf_path: Path, cache: Path | None = None) -> list[dict]:
    if cache and cache.exists():
        return json.loads(cache.read_text())
    doc = fitz.open(pdf_path)
    pages = [extract_page(doc[i]) for i in range(len(doc))]
    # the contents' last entries above the first body text are contents, not text
    for i, p in enumerate(pages):
        tail = pdftext.contents_tail(doc, i)
        if tail:
            p["contents_tail"] = round(tail, 1)
            p["spans"] = [s for s in p["spans"] if s["bbox"][3] > tail + 0.5]
            p["links"]["goto"] = [g for g in p["links"]["goto"]
                                  if (g["rects"][0][1] + g["rects"][0][3]) / 2 > tail]
    # additive OUTLINE key: the PDF's own bookmark entries on each page
    # (title, outline depth, destination y, top-left). Google Docs builds the
    # outline from exactly the heading-styled paragraphs, so a card that opts
    # in (`heading_source: outline`, gemini-4-argon) takes heading membership
    # from it rather than from typography alone.
    for lvl, title, pno, dest in doc.get_toc(simple=False):
        to = dest.get("to") if isinstance(dest, dict) else None
        if 1 <= pno <= len(pages):
            pages[pno - 1].setdefault("outline", []).append(
                {"title": title, "level": lvl,
                 "y": round(to.y, 1) if to is not None else None})
    # additive `browser_print` key: the exporter wrote no table, paragraph or
    # heading tags, so the generator reads those from what the page draws
    if pdftext.browser_print(doc):
        for p in pages:
            p["browser_print"] = True
    _mark_powers(pages)
    _mark_unflagged_refs(pages)
    # ADJACENT refs: two markers set back to back ('CyScenarioBench⁷⁸',
    # gemini-4-argon p.34) arrive as ONE superscript span '78'. Where the
    # page defines no such note but defines both consecutive halves, the
    # span is two refs — split it (bbox shared out by character).
    for p in pages:
        page_defs = {int(n) for n in p["footnotes"] if str(n) != "cont"}
        out = []
        for s in p["spans"]:
            t = s["text"].strip()
            parts = None
            if s["zone"] == "fnref" and int(t) not in page_defs:
                parts = next(([t[:k], t[k:]] for k in range(1, len(t))
                              if not t[k:].startswith("0")
                              and int(t[k:]) == int(t[:k]) + 1
                              and {int(t[:k]), int(t[k:])} <= page_defs), None)
            if not parts:
                out.append(s)
                continue
            x0, y0, x1, y1 = s["bbox"]
            w = (x1 - x0) / len(t)
            k = len(parts[0])
            out.append({**s, "text": parts[0], "bbox": [x0, y0, round(x0 + w * k, 1), y1]})
            out.append({**s, "text": parts[1], "bbox": [round(x0 + w * k, 1), y0, x1, y1]})
        p["spans"] = out
    # document-wide ORPHAN pass. Footnote numbering is strictly increasing in
    # this document family and a ref's def sits on the ref's own page (long
    # defs spill forward as "cont") — so a ref whose number has no def on its
    # page AND falls outside the def-sequence bracket around that page is a
    # source artifact (risk-report p.126 'trial18' between fn57 and fn58 —
    # a stale ref pasted from another document; its number collides with the
    # unrelated fn18 of §2). Tagged so downstream renders a plain superscript
    # instead of a dangling/mislinked [^N], and FN1 classifies it as a
    # declared source defect. An IN-band ref with a missing def is never
    # orphaned: that is an extraction failure FN1 must keep flagging — unless
    # the number's note sits on a LATER page beside a ref of its own, which
    # numbering that never repeats allows only when this ref is the stray one
    # (alignment-risk-update-claude-mythos-preview p.41 '…classifiers.17',
    # note 17 cited and set on p.50 of the April 10 print).
    all_defs: dict[int, int] = {}
    for pno, p in enumerate(pages, 1):
        for n in p["footnotes"]:
            if str(n) != "cont":
                all_defs.setdefault(int(n), pno)
    page_refs = [{int(s["text"].strip()) for s in p["spans"]
                  if s["zone"] == "fnref" and not s.get("power")}
                 for p in pages]

    def cited_later(n: int, pno: int) -> bool:
        at = all_defs.get(n, 0)
        return at > pno and n in page_refs[at - 1]

    for pno, p in enumerate(pages, 1):
        page_defs = {int(n) for n in p["footnotes"] if str(n) != "cont"}
        lo = max((d for d, pg in all_defs.items() if pg < pno), default=0)
        hi = min((d for d, pg in all_defs.items() if pg > pno), default=10 ** 9)
        for s in p["spans"]:
            if s["zone"] != "fnref":
                continue
            n = int(s["text"].strip())
            if n not in page_defs and (not (lo <= n <= hi) or cited_later(n, pno)):
                s["orphan"] = True
    if cache:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(pages))
    return pages
