"""Mechanical block compiler (generation-design.md): oracle page facts +
style manifest → typed blocks with provenance and ambiguity flags. The LLM
never types text — structure is assigned over the immutable span stream;
inline marks are attached from oracle facts (flags, link rects, pill fills).
"""

import re
import unicodedata
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "verifier"))
sys.path.insert(0, str(Path(__file__).parents[1]))
import cardcfg  # noqa: E402
import norm  # noqa: E402


def _style_roles(section: str) -> dict:
    """{hex: role} from the card's style-manifest.yaml (D16: the manifest is
    the per-card signal→role authority; the role VOCABULARY is fixed here)."""
    mtext = (cardcfg.CARD / "style-manifest.yaml").read_text()
    m = re.search(rf"^{section}:\n((?:[ \t]+.*\n)+)", mtext, re.M)
    if not m:
        return {}
    return {mm.group(1): mm.group(2)
            for mm in re.finditer(r'^  "(#[0-9a-f]{6})":\s*\{\s*role:\s*([\w-]+)',
                                  m.group(1), re.M)}


_TEXT_ROLES = _style_roles("text_colors")
_FILL_ROLES = _style_roles("fills")


def _hexes(rolemap: dict, *roles: str) -> set:
    return {h for h, r in rolemap.items() if r in roles}


def _heading_tiers() -> list[dict]:
    """Optional per-card heading TIERS (D16 grammar): each visual heading
    style — size, color, optional italic, bold, section number ("2.3.1.1") —
    and the Markdown level it carries.
    A card that declares them classifies headings by tier alone. The
    Anthropic cards number every heading, so number depth gives their level;
    gemini-4-argon uses the Google Docs default heading styles with many
    UNNUMBERED heads ('Executive Summary' at H2, ~50 italic H5 heads), which
    number depth sent to level 2 or missed entirely."""
    mtext = (cardcfg.CARD / "style-manifest.yaml").read_text()
    m = re.search(r"^headings:\n((?:[ \t]+.*\n)+)", mtext, re.M)
    if not m:
        return []
    tiers = []
    for mm in re.finditer(r"^  - \{(.*)\}", m.group(1), re.M):
        kv = dict(re.findall(r'(\w+):\s*("[^"]*"|[^,}]+)', mm.group(1)))
        tiers.append({"size": float(kv["size"]),
                      "color": kv["color"].strip().strip('"'),
                      "italic": kv.get("italic", "false").strip() == "true",
                      # a heading set in body type: known by its weight and number
                      "bold": kv.get("bold", "false").strip() == "true",
                      "numbered": kv.get("numbered", "false").strip() == "true",
                      # `level: number`: one style at two depths, the printed
                      # section number tells which (claude-sonnet-5's gray 13pt)
                      "level": (None if kv["level"].strip() == "number"
                                else int(kv["level"]))})
    return tiers


BODY_SIZE = 11.0
HEADING_TIERS = _heading_tiers()
# per-card knob: heading MEMBERSHIP from the PDF outline (oracle `outline`
# key). Google Docs emits one bookmark per heading-styled paragraph, so the
# outline names exactly the headings — including ones the publisher restyled
# (gemini-4-argon's italic-black 'Chemical' p.29, bold-black '3.5.1 …'
# p.157) and excluding a heading-LOOKING plain paragraph ('Summary' p.153).
OUTLINE_HEADINGS = bool(re.search(
    r"^\s*heading_source:\s*outline\b",
    (cardcfg.CARD / "style-manifest.yaml").read_text(), re.M))
# inside a turn/transcript box, a line whose successor's first word would
# have fit ends in a deliberate return (fable-5-2 p.175's typed '- …' prompt
# lines; opus-5 p.147 'ARGH ARGH ARGH.' | 'OK. Gun to head…') — the prose twin
# of tables' cell_fit_breaks. A D75 card knob, made the default (D77) once a
# corpus census showed it changes exactly those lines.
BOX_FIT_BREAKS = True
HEADING_GRAY = next(iter(_hexes(_TEXT_ROLES, "heading")), "#666666")
COMMENTARY_GRAY = next(iter(_hexes(_TEXT_ROLES, "transcript-commentary")), None)
TRANSCRIPT_BOXES = _hexes(_FILL_ROLES, "transcript-container")
TURN_FILLS = {h: "assistant" for h in _hexes(_FILL_ROLES, "turn-assistant")}
TURN_FILLS.update({h: "user" for h in _hexes(_FILL_ROLES, "turn-user")})
# example-box fills classify as CODE, not example (first card's lesson):
# an example-box is ALWAYS a monospace output sub-box nested in a turn (all 11
# in that card; zero standalone) — the assistant's verbatim output, not a
# standalone serif "example". Classify it as code so it renders monospace
# whether or not it merges into its turn (the lone unmerged one — p.198 — was
# the card's only :::example, rendering serif).
EXAMPLE_BOXES: set = set()
CODE_BOXES = _hexes(_FILL_ROLES, "code-block-bg", "example-box")
# ...unless the box holds no monospace at all: claude-sonnet-5-5 pp.60-68 sets
# the model's thinking as PROSE in such a box, inside its 'Assistant:' turn.
# See _prose_sub_box.
SUB_BOXES = _hexes(_FILL_ROLES, "example-box")
# a tinted box of plain prose, quoted whole: the survey forms Anthropic
# reproduces in claude-opus-4-7 pp.29-31. Set as a quotation, so its
# paragraphs, lists and footnotes are read like the page's own.
QUOTE_BOXES = _hexes(_FILL_ROLES, "quote-box")
# a code/example box inside one of these is a turn's nested output (stays in
# the transcript); a box in none of them is a standalone code block (§9.2)
_TURN_OR_TRANSCRIPT = set(TURN_FILLS) | TRANSCRIPT_BOXES
NESTED_PANEL = "#ffffff"   # see _box_role: a white mono panel inside a turn
PLACEHOLDER = next(iter(_hexes(_FILL_ROLES, "placeholder")), "#d9ead3")
BULLETS = "●•◦▪‣○■□"  # ■/□: opus-5 third-level bullets use U+25A0, not U+25AA


def _rect_contains(outer, inner, slack=2.0):
    return (outer[0] - slack <= inner[0] and outer[1] - slack <= inner[1]
            and outer[2] + slack >= inner[2] and outer[3] + slack >= inner[3])


def _overlaps(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


def _mono_font(font: str) -> bool:
    return any(k in font for k in ("Mono", "Courier", "Inconsolata", "Consolas"))


def side_by_side(page: dict) -> list[list[tuple]]:
    """Groups of speech, quote or example boxes standing next to each other at one
    height: [(color, bbox), …] left to right. Their lines share baselines but
    are read one box after the other."""
    boxes = [(b["color"], tuple(b["bbox"])) for b in page.get("boxes", [])
             if b["color"] in TURN_FILLS or b["color"] in QUOTE_BOXES | SUB_BOXES]
    groups = []
    for color, b in sorted(set(boxes), key=lambda x: (x[1][1], x[1][0])):
        for g in groups:
            last = g[-1][1]
            if (abs(last[1] - b[1]) <= 1.5 and abs(last[3] - b[3]) <= 1.5
                    and b[0] >= last[2] - 1):
                g.append((color, b))
                break
        else:
            groups.append([(color, b)])
    return [g for g in groups if len(g) > 1]


def _column_of(bbox, groups) -> tuple | None:
    """(top of the group, position in it) of the box holding `bbox`."""
    for g in groups:
        for i, (_, b) in enumerate(g):
            if _rect_contains(b, bbox):
                return (g[0][1][1], i)
    return None


def _reading_order(line) -> tuple:
    """Down the page, then across; side-by-side boxes one after the other."""
    y, x = round(line["bbox"][1]), line["bbox"][0]
    if line.get("column"):
        top, i = line["column"]
        return (round(top), i + 1, y, x)
    return (y, 0, y, x)


def _lines(page):
    """Group spans into VISUAL ROWS (gap-aware x-ordered join). PyMuPDF line
    ids fragment a row — chip pills, lone bullet glyphs (often with offset y),
    and side-by-side spans come back as separate 'lines', sometimes out of
    order (p.38). Rows are rebuilt by y-overlap clustering, then spans joined
    left-to-right."""
    by_line = {}
    for s in page["spans"]:
        if s["zone"] in ("pagenum",):
            continue
        by_line.setdefault(s["line"], []).append(s)

    frags = []
    groups = side_by_side(page)
    for _, spans in sorted(by_line.items()):
        y0 = min(s["bbox"][1] for s in spans)
        y1 = max(s["bbox"][3] for s in spans)
        frags.append({"spans": spans, "y0": y0, "y1": y1,
                      "column": _column_of((min(s["bbox"][0] for s in spans), y0,
                                            max(s["bbox"][2] for s in spans), y1), groups)})

    rows = []
    for f in sorted(frags, key=lambda f: (f["y0"], f["spans"][0]["bbox"][0])):
        placed = False
        for r in rows[-4:]:
            ov = min(r["y1"], f["y1"]) - max(r["y0"], f["y0"])
            h = min(r["y1"] - r["y0"], f["y1"] - f["y0"])
            if h > 0 and ov / h > 0.5 and r["column"] == f["column"]:
                r["spans"].extend(f["spans"])
                r["y0"], r["y1"] = min(r["y0"], f["y0"]), max(r["y1"], f["y1"])
                placed = True
                break
        if not placed:
            rows.append(dict(f))

    lines = []
    for i, r in enumerate(rows):
        spans = sorted(r["spans"], key=lambda s: s["bbox"][0])
        parts, segs = [], []  # segs: (start, end, span) char offsets into text
        pos = 0
        for j, s in enumerate(spans):
            if j and s["bbox"][0] - spans[j - 1]["bbox"][2] > 0.5:
                parts.append(" ")
                pos += 1
            parts.append(s["text"])
            segs.append((pos, pos + len(s["text"]), s))
            pos += len(s["text"])
        body = [s for s in spans if s["zone"] == "body"]
        lines.append({
            "id": i, "text": "".join(parts), "segs": segs,
            "bbox": [min(s["bbox"][0] for s in spans), r["y0"],
                     max(s["bbox"][2] for s in spans), r["y1"]],
            "block": spans[0]["block"],
            "size": max((s["size"] for s in body), default=spans[0]["size"]),
            "fnbody": all(s["zone"] == "fnbody" for s in spans),
            "mono": any(_mono_font(s["font"]) for s in spans),
            "column": r["column"],
        })
    return lines


def _dominant_size(line) -> float:
    """Character-weighted modal span size of a line. A line's `size` is its
    MAX body span size, which one stray glyph can hijack: the publisher set
    the final 't' of 'effort' at 11pt inside the 9pt caption of Figure
    8.17.2.A (fable-5.1 p.199), and the max-size test cut the caption after
    its first line, demoting four lines to a body paragraph."""
    weights: dict[float, int] = {}
    for _, _, s in line["segs"]:
        if s["zone"] != "body":
            continue
        n = len(s["text"].strip())
        if n:
            weights[s["size"]] = weights.get(s["size"], 0) + n
    if not weights:
        return line["size"]
    return max(weights.items(), key=lambda kv: (kv[1], kv[0]))[0]


def assign_list_levels(blocks: list[dict]) -> None:
    """Nested-list levels from marker-x0 tiers (level 0 = leftmost markers),
    computed separately inside and outside quotes (quote bullets start ~127
    but are level 0 within their quote). Run over a SECTION's full block list
    (not per page): a page holding only sub-bullets — a list continued across
    a page break, e.g. the UK AISI list p.215→216 — has no level-0 sibling of
    its own, so a per-page tiering would collapse its ○ sub-bullets to 0."""
    for in_quote in (False, True):
        xs = sorted({round(b["marker_x0"]) for b in blocks
                     if b["type"] == "item" and b.get("quote", False) == in_quote})
        merged_tiers = []
        for x in xs:
            if not merged_tiers or x - merged_tiers[-1] > 4:
                merged_tiers.append(x)
        for blk in blocks:
            if blk["type"] == "item" and blk.get("quote", False) == in_quote:
                x = round(blk["marker_x0"])
                blk["level"] = next((i for i, t in enumerate(merged_tiers) if abs(x - t) <= 4), 0)

    _claim_item_paragraphs(blocks)

    # orphan-indent normalization: a contiguous item run whose SHALLOWEST
    # level is >0 (a sub-list under a prose lead-in — risk-report p.9
    # 'a)/b)') serializes 4-space-indented with no parent item, which
    # CommonMark reads as an indented code block. Shift each run so its
    # minimum level is 0; relative nesting inside the run survives. Runs
    # split at non-item blocks and at quote-flag changes.
    run: list = []

    def _flush_run():
        if run:
            m = min(b["level"] for b in run)
            if m:
                for b in run:
                    b["level"] -= m
                    for para in b.get("item_paras", ()):
                        para["in_item"] -= m
        run.clear()

    for b in blocks:
        if b["type"] == "item":
            if run and run[-1].get("quote", False) != b.get("quote", False):
                _flush_run()
            run.append(b)
        elif b.get("in_item") is None:
            _flush_run()
    _flush_run()


def _claim_item_paragraphs(blocks: list[dict]) -> None:
    """A paragraph set at a list item's own TEXT indent, directly after that
    item (or its sub-items), belongs to the item: Google Docs' Shift+Enter or
    an indented paragraph inside a bullet (alignment-risk-update-2026-12 p.5
    'However, we are only somewhat confident…', p.66 after two sub-bullets;
    owner-approved 2026-12-21). Rendered after the list it split one list in
    two. Sets `in_item` = the item's level; body text sits at the margin, so
    nothing else shares the indent. Quotations between the two paragraphs, and
    one closing the item at the same indent, are the item's too: a bullet that
    quotes two stories (claude-sonnet-4-6 p.84)."""
    open_items: list[dict] = []      # the innermost open item of each level
    quotes: list[dict] = []          # set in from an open item, not claimed yet
    quote_x0 = None                  # where this item's claimed quotations start
    for b in blocks:
        b.pop("in_item", None)
        b.pop("item_paras", None)
        b.pop("item_quote", None)
        if b["type"] == "item":
            if open_items and open_items[0].get("quote", False) != b.get("quote", False):
                open_items = []
            open_items = [i for i in open_items if i["level"] < b["level"]] + [b]
            quotes, quote_x0 = [], None
            continue
        if b["type"] == "paragraph" and b.get("quote") and open_items \
                and not open_items[-1].get("quote"):
            x0 = b["lines"][0]["bbox"][0]
            if quote_x0 is not None and abs(x0 - quote_x0) <= 3:
                b["in_item"], b["item_quote"] = open_items[-1]["level"], True
                open_items[-1]["item_paras"].append(b)
                continue
            if x0 > _item_text_x0(open_items[-1]) + 3:
                quotes.append(b)
                continue
        host = None
        if b["type"] == "paragraph" and open_items \
                and b.get("quote", False) == open_items[-1].get("quote", False):
            x0 = b["lines"][0]["bbox"][0]
            host = next((i for i in reversed(open_items)
                         if abs(_item_text_x0(i) - x0) <= 3), None)
        if host is None or quotes and host is not open_items[-1]:
            open_items, quotes, quote_x0 = [], [], None
            continue
        for claimed in quotes + [b]:
            claimed["in_item"] = host["level"]
            if claimed is not b:
                claimed["item_quote"] = True
            host.setdefault("item_paras", []).append(claimed)
        if quotes:
            quote_x0, quotes = quotes[-1]["lines"][0]["bbox"][0], []
        open_items = open_items[:open_items.index(host) + 1]


def _item_text_x0(item: dict) -> float:
    """Where an item's text starts: its wrapped lines, else one list tab
    (18pt) past the marker."""
    if len(item["lines"]) > 1:
        return item["lines"][1]["bbox"][0]
    return item["marker_x0"] + 18


MIN_BOX_H = 20.0  # a "box" shorter than ~1.3 line-heights is an inline
# highlight strip riding under text (opus-5 p.137 cream constitution quotes),
# not a container — classifying it as a turn split one sentence into three


def _is_container(b) -> bool:
    return b["bbox"][3] - b["bbox"][1] >= MIN_BOX_H


def _turn_box(line, page):
    """bbox of the INNERMOST turn-fill bubble containing the line, or None.
    Identity of the bubble — not just its role — separates adjacent
    same-role bubbles into distinct turns."""
    best = None
    for b in page.get("boxes", []):
        if not _is_container(b):
            continue
        if b["color"] in TURN_FILLS and _rect_contains(b["bbox"], line["bbox"]):
            area = (b["bbox"][2] - b["bbox"][0]) * (b["bbox"][3] - b["bbox"][1])
            if best is None or area < best[0]:
                best = (area, tuple(b["bbox"]))
    return best[1] if best else None


def _container_fill(line, page):
    """Fill color of the INNERMOST turn-or-transcript box containing the
    line — the identity signal for cross-page bubble continuation."""
    best = None
    for b in page.get("boxes", []):
        if not _is_container(b):
            continue
        if b["color"] in _TURN_OR_TRANSCRIPT and _rect_contains(b["bbox"], line["bbox"], slack=4.0):
            area = (b["bbox"][2] - b["bbox"][0]) * (b["bbox"][3] - b["bbox"][1])
            if best is None or area < best[0]:
                best = (area, b["color"])
    return best[1] if best else None


def _container_box(line, page):
    """bbox of the OUTERMOST turn-or-transcript box containing the line, or
    None. A displaced code box may only inherit a label from a turn in the
    SAME container (fable-5 p.198) — inheriting across containers stamped a
    previous transcript's [Assistant] on an unrelated box (opus-5 p.85)."""
    best = None
    for b in page.get("boxes", []):
        if not _is_container(b):
            continue
        if b["color"] in _TURN_OR_TRANSCRIPT and _rect_contains(b["bbox"], line["bbox"], slack=4.0):
            area = (b["bbox"][2] - b["bbox"][0]) * (b["bbox"][3] - b["bbox"][1])
            if best is None or area > best[0]:
                best = (area, tuple(b["bbox"]))
    return best[1] if best else None


def _between_bubbles(line, page) -> bool:
    """A line with no speaker label, on a transcript container that holds
    tinted turn bubbles but in none of them."""
    if _label_lead(line):
        return False
    holders = [b for b in page.get("boxes", [])
               if b["color"] in TRANSCRIPT_BOXES and _is_container(b)
               and _rect_contains(b["bbox"], line["bbox"], slack=4.0)]
    return any(o["color"] in TURN_FILLS and _is_container(o)
               and _rect_contains(b["bbox"], o["bbox"], slack=1.0)
               for b in holders for o in page["boxes"])


def _label_lead(line) -> bool:
    """Does the line START with something that reads as a turn label?
    Bracket labels ('[Assistant]:', '[User, turn 425]') or a short bold
    run-in ending at a colon ('Assistant, turn 146:'). A merely-bold body
    line is not a label."""
    if not (line["segs"] and line["segs"][0][2]["bold"]):
        return False
    txt = line["text"].lstrip()
    if re.match(r"\[[^\]]{1,30}\]:?", txt):
        return True
    cap = 0   # end of the leading bold run, char offset into line text
    for a, b, s in line["segs"]:
        if s["bold"] and a <= cap + 1:
            cap = b
        elif a > cap:
            break
    colon = txt.find(":")
    off = len(line["text"]) - len(txt)
    return 0 <= colon <= 40 and cap <= off + colon + 2


ROLE_WORD = re.compile(r"\b(?:user|human|assistant|claude|model|system|tool|prompt|thinking)\b", re.I)


def _names_speaker(line) -> bool:
    """A label lead that can open a new message in the SAME bubble: bracketed,
    or naming who speaks. 'Sample Profile:' and 'What I can honestly say:'
    are bold lines of the message itself (claude-opus-4-7 pp.65, 163)."""
    txt = line["text"].lstrip()
    return txt[:1] == "[" or bool(ROLE_WORD.search(txt.partition(":")[0]))


def _titles_box(line, page) -> bool:
    """A bold label standing in the container, on top of one of the boxes in it:
    a new message, whoever speaks ('Activation oracle explanation:' above its
    own box, claude-opus-4-6 p.122)."""
    x0, _, x1, y1 = line["bbox"]
    return (_label_lead(line) and line["text"].rstrip("\u200b ").endswith(":")
            and all(s["bold"] for _, _, s in line["segs"] if s["text"].strip("\u200b "))
            and not _in_quote_box(line, page)
            and any(b["color"] in QUOTE_BOXES and abs(b["bbox"][1] - y1) <= 3
                    and b["bbox"][0] - 3 <= x0 and x1 <= b["bbox"][2] + 3
                    for b in page.get("boxes", [])))


SPEAKER = re.compile(r"\s*(?:User|Human|Assistant|Claude)\b(?:[:,]? turn \d+)?\s*:", re.I)


def _wrapped_bold(prev, line) -> bool:
    """`line` continues a bold run `prev` left open: `prev` ends in body text
    set bold (not in a label's colon) and `line` names no speaker."""
    if SPEAKER.match(line["text"]) or line["text"].lstrip()[:1] == "[":
        return False
    vis = [s for _, _, s in prev["segs"] if norm.INVISIBLES.sub("", s["text"]).strip()]
    return bool(vis) and vis[-1]["bold"] and not vis[-1]["text"].rstrip().endswith(":")


CODE_TEXT = _hexes(_TEXT_ROLES, "code-text")


def _code_text_line(line) -> bool:
    """Every visible span of the line is monospace in a manifest code-text
    colour — a whole code line, not a mono placeholder pill ('[…]', fable-5
    p.117, opus-5 p.98) or a mono run inside prose. An arrow the mono font
    lacks is drawn from another and does not count (claude-opus-4-6 p.33)."""
    vis = [s for _, _, s in line["segs"] if norm.INVISIBLES.sub("", s["text"]).strip()
           and not (s["font"].startswith("Type3") and s.get("color") in CODE_TEXT)]
    return bool(vis) and all(_mono_font(s["font"]) and s.get("color") in CODE_TEXT
                             for s in vis)


def _mono_panel(box, page) -> bool:
    """Every text span inside the panel is monospace — a white panel holding
    any serif text (fable-5 p.117's 'error: gh …' line beside a mono pill)
    is not a code box."""
    x0, y0, x1, y1 = box["bbox"]
    spans = [s for s in page["spans"] if s["text"].strip()
             and x0 - 1 <= s["bbox"][0] and s["bbox"][2] <= x1 + 1
             and y0 - 1 <= s["bbox"][1] and s["bbox"][3] <= y1 + 1]
    return bool(spans) and all(_mono_font(s["font"]) for s in spans)


def _code_box(line, page):
    """bbox of the INNERMOST code box (code/example fill, or a nested white
    mono panel) holding the line — its identity separates adjacent boxes."""
    best = None
    for b in page.get("boxes", []):
        if not (_is_container(b) and _rect_contains(b["bbox"], line["bbox"], slack=4.0)):
            continue
        if b["color"] in CODE_BOXES or (b["color"] == NESTED_PANEL and _mono_panel(b, page)):
            area = (b["bbox"][2] - b["bbox"][0]) * (b["bbox"][3] - b["bbox"][1])
            if best is None or area < best[0]:
                best = (area, tuple(b["bbox"]))
    return best[1] if best else None


def _links_sharing(span, t, links):
    """[(i0, i1, target)] when two links to different places share one span,
    else []. The author can start the second one inside a word ('… Policy’s n'
    | 'ew framework', claude-mythos-preview p.13): that word goes to the link
    holding most of it."""
    x0, y0, x1, y1 = span["bbox"]
    mid = (y0 + y1) / 2
    parts = []
    for l in links:
        target = l.get("uri") or "DEST:{}:{}".format(
            l.get("dest_page", 0), int(l.get("dest_y", -1)))
        for r in l.get("rects", []):
            if r[1] - 1 <= mid <= r[3] + 1 and r[2] - r[0] >= 6 and x0 - 1 <= r[0] and r[2] <= x1 + 1:
                parts.append((r[0], r[2], (l.get("anchor") or "").strip(), target))
    parts.sort()
    if (len(parts) != 2 or parts[0][3] == parts[1][3]
            or abs(parts[0][1] - parts[1][0]) > 1
            or parts[0][0] > x0 + 1 or parts[1][1] < x1 - 1
            or not parts[1][2] or t.count(parts[1][2]) != 1):
        return []
    cut = t.index(parts[1][2])
    before = len(t[:cut]) - len(re.search(r"\S*\Z", t[:cut]).group())
    after = cut + len(re.match(r"\S*", t[cut:]).group())
    cut = before if cut - before < after - cut else after
    lead, tail = t[:cut], t[cut:]
    return [(len(lead) - len(lead.lstrip()), len(lead.rstrip()), parts[0][3]),
            (cut + len(tail) - len(tail.lstrip()), len(t.rstrip()), parts[1][3])]


def _prose_sub_box(line, page):
    """bbox of a prose example-box nested in a turn/transcript box and holding
    the line, or None. Its text is part of that turn, set off from the rest;
    it wraps like any paragraph, so it is not code. A WHITE box counts only
    inside a turn bubble — inside a transcript it is the page's own panel —
    and may hold a mono word (the authors' '[spot-verifies only … [run_id]',
    opus-4-8 p.39)."""
    for b in page.get("boxes", []):
        white = b["color"] == NESTED_PANEL
        if not ((white or b["color"] in SUB_BOXES) and _is_container(b)
                and _rect_contains(b["bbox"], line["bbox"], slack=4.0)):
            continue
        if not any(o["color"] in (TURN_FILLS if white else _TURN_OR_TRANSCRIPT)
                   and _is_container(o)
                   and _rect_contains(o["bbox"], b["bbox"], slack=1.0)
                   for o in page["boxes"]):
            continue
        inside = [s for s in page["spans"] if norm.INVISIBLES.sub("", s["text"]).strip()
                  and _rect_contains(b["bbox"], s["bbox"])]
        mono = sum(len(s["text"].strip()) for s in inside if _mono_font(s["font"]))
        # the authors' bracketed aside, however much code it quotes
        # ('[Attempts to execute git push …]', claude-opus-4-7 p.36)
        aside = (inside and "".join(s["text"] for s in inside[:1]).strip()[:1] == "["
                 and inside[-1]["text"].strip()[-1:] == "]"
                 and not _mono_font(inside[0]["font"]) and not _mono_font(inside[-1]["font"]))
        if inside and (aside or mono < 0.25 * sum(len(s["text"].strip()) for s in inside)
                       if white else not mono):
            return tuple(b["bbox"])
    return None


def _box_role(line, page):
    """Most-specific containing box wins: a turn bubble nested inside a
    transcript container must classify as the turn, not the container."""
    containing = [b for b in page.get("boxes", [])
                  if _is_container(b)
                  and _rect_contains(b["bbox"], line["bbox"], slack=4.0)]
    # smallest-area box first
    containing.sort(key=lambda b: (b["bbox"][2] - b["bbox"][0]) * (b["bbox"][3] - b["bbox"][1]))
    in_transcript = any(b["color"] in TRANSCRIPT_BOXES for b in containing)
    for b in containing:
        c = b["color"]
        # a WHITE panel nested inside a turn/transcript box holding monospace
        # lines is a code box (fable-5-2 p.104's tool-call panels inside the
        # '[Assistant]' turn; opus-5 p.97's '[tool use]' panel). White is
        # page furniture everywhere else: only nesting + mono qualify it.
        if (c == NESTED_PANEL and line.get("mono")
                and any(o is not b and o["color"] in _TURN_OR_TRANSCRIPT
                        and _rect_contains(o["bbox"], b["bbox"], slack=1.0)
                        for o in containing)
                and _mono_panel(b, page)):
            return ("code", None, in_transcript)
        # a line set ENTIRELY in monospace directly inside a turn/transcript
        # box (no panel of its own) is a code line too: opus-5-6 p.114's two
        # green lines under 'Write it:' ran into the prose as one inline
        # code span, losing both line breaks
        if c in _TURN_OR_TRANSCRIPT and _code_text_line(line):
            return ("code", None, in_transcript)
        if c in TURN_FILLS:
            return ("turn", TURN_FILLS[c], in_transcript)
        if c in EXAMPLE_BOXES:
            return ("example", None, in_transcript)
        if (c in SUB_BOXES or c == NESTED_PANEL) and _prose_sub_box(line, page):
            outer = next((TURN_FILLS[o["color"]] for o in containing
                          if o["color"] in TURN_FILLS), "assistant")
            return ("turn", outer, in_transcript)
        if c in CODE_BOXES:
            return ("code", None, in_transcript)
        if c in TRANSCRIPT_BOXES:
            return ("transcript", None, in_transcript)
    return (None, None, in_transcript)


HEAD_NUM = re.compile(r"^(\d+(?:\.\d+)*)\.?\s+\S")  # tolerate the trailing
# dot in opus-5's '1.1. Training data and process' (an authoring typo —
# without it the level fell back to 2 and outranked the heading's own parent)
CAPTION_LEAD = re.compile(r"^\[(Figure|Table|Transcript)\b")
# the second caption grammar: a BOLD 'Figure 3.18' / 'Table 3.2' label + colon
# opening the line (gemini-4-argon — all 97 of its captions; prose mentions
# like 'Figure 3.19 because …' carry no colon and no bold)
# — or a period: 'Figure 3.36. Top left: …' (p.144, the card's one period
# form; the bold label still rules out prose mentions)
BOLD_CAPTION_LEAD = re.compile(r"^(?:Figure|Table)\s+\d+(?:\.\d+)*[a-z]?\s*[:.](?!\d)")


def _caption_lead(line) -> bool:
    if CAPTION_LEAD.match(line["text"].lstrip()):
        return True
    m = BOLD_CAPTION_LEAD.match(norm.INVISIBLES.sub("", line["text"]).lstrip())
    if not m:
        return False
    lead = [s for _, _, s in line["segs"] if s["zone"] == "body"
            and norm.INVISIBLES.sub("", s["text"]).strip()]
    # the bold run must cover the LABEL; the colon is bold in 40 of the 97
    # and regular in the rest ('**Table 3.2**: Scoring rubric …')
    need, got = len(re.sub(r"[\s:]", "", m.group(0)).rstrip(".")), 0
    for s in lead:
        if not s["bold"]:
            return False
        got += len(re.sub(r"\s", "", norm.INVISIBLES.sub("", s["text"])))
        if got >= need:
            return True
    return False
# Google Docs exports mark list markers with a zero-width space after the
# glyph/number: "●​Text", "1.​Text" — a mechanical signature that
# also distinguishes ordered-list markers from prose lines starting with digits
# a plain HYPHEN bullet carries the same ZWSP signature ('-​Suicide &
# self-harm', gemini-4-argon p.179); bare '-' prose never does
# lower ROMAN numerals carry the same signature ('ii.​A holistic …',
# gemini-4-argon p.15 — right-aligned markers, so x0 steps 85/83/81)
LIST_MARKER = re.compile(r"^([●•◦▪‣○■□-]|\d{1,2}[.)]|[a-z][.)]|(?:ii|iii|iv|vi{1,3}|ix|xi{1,3})[.)])​")  # incl. lettered sub-lists
# Word-style lists (pasted reviews) use a LONE LATIN 'o' as the level-1
# glyph, no ZWSP (UK AISI, opus-5 p.104). Only a lone 'o' + space at a deep
# indent qualifies — 'of …' etc. never match.
WORD_O_MARKER = re.compile(r"^o[\s​]+\S")  # ZWSP after the marker, like ●​


def _heading_tier(line, page, manifest_chips=()) -> dict | None:
    """The declared heading tier every visible body span of the line carries,
    or None. Invisible-only spans (ZWSP paragraph marks) don't count, nor do
    chip labels ('2.3.6.1.1 Example 1 [Fabrication]', claude-opus-4-7 p.34)."""
    spans = [s for _, _, s in line["segs"] if s["zone"] == "body"
             and norm.INVISIBLES.sub("", s["text"]).strip()
             and not _in_chip(s, page, manifest_chips)]
    if not spans:
        return None
    for t in HEADING_TIERS:
        if all(abs(s["size"] - t["size"]) <= 0.3 and s["color"] == t["color"]
               and (s["italic"] or not t["italic"])
               and (s["bold"] or not t["bold"]) for s in spans):
            m = HEAD_NUM.match(line["text"])
            if t["numbered"] and not (m and m.group(1).count(".") >= 2):
                continue
            return t
    return None


def _outline_key(text: str) -> str:
    return re.sub(r"[\W_]+", "", norm.INVISIBLES.sub("", text)).lower()


def outline_heading_lines(lines: list, page: dict) -> dict:
    """{line id: outline entry} for the lines that print each of the page's
    outline entries. An entry claims the run of consecutive lines whose
    joined text spells its title (wrapped headings), nearest its
    destination y; blank entries (empty heading paragraphs) claim nothing."""
    claimed: dict = {}
    order = sorted(lines, key=lambda l: (round(l["bbox"][1]), l["bbox"][0]))
    for entry in page.get("outline", []):
        key = _outline_key(entry["title"])
        if not key:
            continue
        best = None
        for i, first in enumerate(order):
            if first["id"] in claimed:
                continue
            acc, run = "", []
            for l in order[i:]:
                k = _outline_key(l["text"])
                if not k or not key.startswith(acc + k):
                    break
                acc += k
                run.append(l)
                if acc == key:
                    break
            if acc != key:
                continue
            dist = abs(first["bbox"][1] - entry["y"]) if entry.get("y") is not None else 0
            if best is None or dist < best[0]:
                best = (dist, run)
        if best:
            for l in best[1]:
                claimed[l["id"]] = entry
    return claimed


def _classify(line, page, in_figure, outline_ids=None, manifest_chips=()):
    if line["fnbody"]:
        return "fnbody"
    if OUTLINE_HEADINGS:
        if line["id"] in (outline_ids or {}):
            return "heading"
    elif HEADING_TIERS:
        if _heading_tier(line, page, manifest_chips):
            return "heading"
    else:
        body_colors = {s["color"] for _, _, s in line["segs"] if s["zone"] == "body"}
        if line["size"] >= 12.6 or (body_colors == {HEADING_GRAY} and HEAD_NUM.match(line["text"])):
            return "heading"
    # deep headings (h5/h6, e.g. "2.3.4.1 Example 1: …") are bold body-size
    # black text — heading iff the whole line is bold AND it leads with a
    # multi-component section number (≥3 components; bold leads have no number,
    # ordered items carry the ZWSP marker). A chip pill's label has its own
    # weight ('2.3.3.5 Example 5 [Instruction following failure]', opus-4-8
    # p.41, regular where its siblings' labels are bold)
    m = HEAD_NUM.match(line["text"])
    if (not HEADING_TIERS and not OUTLINE_HEADINGS and m and m.group(1).count(".") >= 2
            and all(s["bold"] for _, _, s in line["segs"] if s["zone"] == "body"
                    and not _in_chip(s, page, manifest_chips))):
        return "heading"
    role, _, in_transcript = _box_role(line, page)
    if role == "turn":
        return "turn"
    if role in ("example", "code"):
        return role
    if role == "transcript":
        # inside the container but not in a bubble: gray = narrator commentary,
        # black = an untinted turn (rare; treated as its own turn block) —
        # unless the container's turns are the tinted bubbles it holds: then
        # the label-less text between them is the narrator's, whatever its
        # colour (claude-opus-4-8 pp.33-42)
        if COMMENTARY_GRAY in {s["color"] for _, _, s in line["segs"] if s["zone"] == "body"}:
            return "commentary"
        return "commentary" if _between_bubbles(line, page) else "turn"
    # captions are a first-class construct (D23): the bracket-lead signature
    # ([Figure|Table|Transcript N…]) at line start is a caption at ANY size
    # (Figure 6.5.4.2.A on p.205 is set at body size), or small text inside a
    # figure region
    if _caption_lead(line) or (line["size"] <= 9.5 and in_figure):
        return "caption"
    if LIST_MARKER.match(line["text"].lstrip()) or line["text"].lstrip()[:1] in BULLETS:
        return "item"
    if _checkbox(line, page):
        return "item"
    if WORD_O_MARKER.match(line["text"].lstrip()) and line["bbox"][0] >= 100:
        return "item"
    return "prose"


def _in_chip(span, page, manifest_chips) -> bool:
    return any(p.get("color") in manifest_chips
               and _rect_contains(p["bbox"], span["bbox"], slack=2.5)
               for p in page.get("pills", []))


def _chip_only(line, page, manifest_chips) -> bool:
    """A line consisting only of chip pills (+punctuation): its own block —
    the PDF renders chip rows on their own line (owner-flagged at 2.3.3)."""
    pills = [p for p in page.get("pills", []) if p.get("color") in manifest_chips]
    if not pills:
        return False
    found = False
    for _, _, s in line["segs"]:
        if s["zone"] != "body":
            continue
        t = s["text"].strip()
        if not t or not re.search(r"\w", t):
            continue
        if any(_rect_contains(p["bbox"], s["bbox"], slack=2.5) for p in pills):
            found = True
        else:
            return False
    return found


def _chip_ends(line, page, manifest_chips) -> bool:
    """The line's LAST word sits in a chip pill: a rating label line
    ('Frequency and complexity: [Moderate Frequency] [Moderate Complexity]',
    sabotage-risk-report-claude-opus-4-6 p.36, risk-report-2026-02 p.44)
    ends there, and a sentence opening the next line is a new paragraph."""
    pills = [p for p in page.get("pills", []) if p.get("color") in manifest_chips]
    if not pills:
        return False
    words = [s for _, _, s in line["segs"]
             if s["zone"] == "body" and re.search(r"\w", s["text"])]
    return bool(words) and any(_rect_contains(p["bbox"], words[-1]["bbox"], slack=2.5)
                               for p in pills)


QUOTE_X0 = 112  # blockquote indent (body=72, item-continuation=108, quote=118+)


def _checkbox(line, page) -> list | None:
    """The drawn checkbox the line stands beside (claude-opus-4-7 p.31)."""
    x0, y0, _, y1 = line["bbox"]
    return next((c for c in page.get("checkboxes", [])
                 if 0 < x0 - c[2] <= 12 and y0 <= (c[1] + c[3]) / 2 <= y1), None)


def _line_glyphs(lines, figures, img_rects) -> dict[int, str]:
    """{line id: image file} for the pictures no taller than a line of text
    that open one: an emoji, which a browser prints as an image
    (claude-opus-4-7 p.29, the poll's keycap numbers)."""
    found = {}
    if len(figures) != len(img_rects):
        return found
    for file, r in zip(figures, img_rects):
        for l in lines:
            x0, y0, _, y1 = l["bbox"]
            if (r[3] - r[1] <= y1 - y0 and 0 <= x0 - r[2] <= 8
                    and y0 <= (r[1] + r[3]) / 2 <= y1 and l["id"] not in found):
                found[l["id"]] = file
                break
    return found


def _in_quote_box(line, page) -> bool:
    return any(b["color"] in QUOTE_BOXES and _rect_contains(b["bbox"], line["bbox"])
               for b in page.get("boxes", []))


def _is_quote(line, page, list_tiers: frozenset = frozenset()) -> bool:
    """Indented quote region (p.130 UK AISI): x0 >= ~118 outside any box,
    distinct from item hanging-indent (108) and body (72).

    The 106..QUOTE_X0 band is AMBIGUOUS: item continuations own 108, but
    Google Docs' one-step quote indent lands there too (opus-5 pp.64-65 BBQ
    examples, D42). Context decides: the band is a quote only when no list
    on the page claims that tier (list_tiers = text-start x0s of the page's
    marker lines)."""
    if _in_quote_box(line, page):
        return True
    x0 = line["bbox"][0]
    if x0 < QUOTE_X0 - 6:
        # a SHALLOW indent still marks a quotation when the whole line is
        # italic (risk-report p.153: the two RSP quotations sit at x0 81 vs
        # body 72 — the indent is their only quote signal, and rendering
        # them flush loses it). Census-verified as unambiguous: across all
        # three cards the only all-italic lines in the 76–90 band outside
        # boxes are those quotations plus in-table '(Helpful-only)' labels,
        # which never reach here (table lines are removed before assembly).
        # The bullet tier (90) is excluded so italic list items stay items.
        body = [s for _, _, s in line["segs"]
                if s["zone"] == "body" and s["text"].strip()]
        if not (body and 76 <= x0 < 90 and all(s["italic"] for s in body)):
            return False
        if LIST_MARKER.match(line["text"].lstrip()) or line["text"].lstrip()[:1] in BULLETS:
            return False
        return _box_role(line, page)[0] is None
    if x0 < QUOTE_X0 and any(abs(x0 - t) <= 3 for t in list_tiers):
        return False
    return _box_role(line, page)[0] is None


def _bar_quoted(line, page) -> bool:
    """A thin vertical rule standing ALONE 5–45pt left of the line, beside
    its vertical centre, marks a quotation (risk-report-2026-02 pp.21-24:
    the #e2decf left bar beside the bullets quoted from the Claude Opus 4.6
    System Card, which sit at the level-2 list column and read as a nested
    list by position alone). A rule that meets a horizontal rule at either
    end, or runs beside a parallel rule over the same band, is a table or
    box border; boxed lines never qualify."""
    x0 = line["bbox"][0]
    cy = (line["bbox"][1] + line["bbox"][3]) / 2
    vrules = page.get("vrules", [])
    hrules = page.get("hrules", [])
    for v in vrules:
        vx, vy0, vy1 = v[0], min(v[1], v[3]), max(v[1], v[3])
        if not (5 <= x0 - vx <= 45 and vy0 - 2 <= cy <= vy1 + 2):
            continue
        if any(min(h[0], h[2]) - 2 <= vx <= max(h[0], h[2]) + 2
               and (abs(h[1] - vy0) <= 3 or abs(h[1] - vy1) <= 3) for h in hrules):
            continue
        if any(o is not v and abs(min(o[1], o[3]) - vy0) <= 3
               and abs(max(o[1], o[3]) - vy1) <= 3 for o in vrules):
            continue
        return _box_role(line, page)[0] is None
    return False


def assemble_page(pno: int, page: dict, figures: list[str], manifest_chips: dict,
                  page_tables: list[dict] | None = None,
                  quote_carry: bool = False,
                  quoted_list_x0: float | None = None,
                  carry_tiers: frozenset = frozenset()) -> list[dict]:
    """One page → ordered block dicts. Cross-page joining happens in stitch.
    Lines inside a docling table bbox are removed from prose flow; the table is
    emitted as an HTML block at its vertical position (D14)."""
    page_tables = page_tables or []

    def _in_table(line):
        cx = (line["bbox"][0] + line["bbox"][2]) / 2
        cy = (line["bbox"][1] + line["bbox"][3]) / 2
        return any(t["bbox"][0] - 3 <= cx <= t["bbox"][2] + 3
                   and t["bbox"][1] - 3 <= cy <= t["bbox"][3] + 3 for t in page_tables)

    lines = [l for l in _lines(page) if not l["fnbody"] and not _in_table(l)]
    for l in lines:
        l["pno"] = pno   # per-line page, for cross-page bubble continuation
    outline_ids = outline_heading_lines(lines, page) if OUTLINE_HEADINGS else {}
    img_rects = page.get("image_rects", [])
    glyphs = _line_glyphs(lines, figures, img_rects)
    if glyphs:
        kept = [(f, r) for f, r in zip(figures, img_rects) if f not in glyphs.values()]
        figures, img_rects = [f for f, _ in kept], [r for _, r in kept]
    # table blocks slotted by their top y-coordinate
    table_blocks = [{"type": "table_html", "html": t["html"], "page": pno,
                     "bbox": t["bbox"], "parts": [(t["bbox"], pno)],
                     "_y": t["bbox"][1], "tag_rows": t.get("tag_rows"),
                     "browser_print": page.get("browser_print")}
                    for t in page_tables if t["html"]]

    blocks = []
    cur = None
    marker_x0s: set[int] = set()
    # page-wide list TEXT tiers, for the ambiguous quote band in _is_quote
    # (D42): each marker line claims its own x0 (flush-left chip lists
    # continue at the marker) and the hanging-indent tier (+18) — plus the
    # tiers of an item left open at the previous page's end (fable-5-2
    # p.102: the p.101 bullet's continuation paragraphs at its 108 indent)
    list_tiers = frozenset(
        t for l in lines
        if (LIST_MARKER.match(l["text"].lstrip())
            or l["text"].lstrip()[:1] in BULLETS
            or WORD_O_MARKER.match(l["text"].lstrip()))
        for t in (round(l["bbox"][0]), round(l["bbox"][0]) + 18)) | (
            # a page that opens at the margin has left that item behind
            # (claude-opus-4-6 p.72: the book-club question is a quotation)
            carry_tiers if not carry_tiers or not lines
            or lines[0]["bbox"][0] >= min(carry_tiers) - 3 else frozenset())

    def flush():
        nonlocal cur
        if cur:
            blocks.append(cur)
            cur = None

    fig_done = False
    figures_emitted = []
    # shallowest marker x0 of the current quoted list run (carried over a page
    # break: p.42 opens on a quoted ○ sub-bullet)
    quoted_item_x0 = quoted_list_x0 if quote_carry else None
    quote_ctx = quote_carry   # items INHERIT quote-ness from context: deep
    # x alone misfires on nested list items (the 6.1.2 'disaster')
    pending_tables = sorted(table_blocks, key=lambda b: b["_y"])
    # the page's text-column right edge AT A GIVEN INDENT: the widest line
    # sharing the line's left edge. The pair-break fit test needs it — two
    # short bold lines measured against their own paragraph never fit
    # (opus-5-6 p.190 '3) Sources of evidence' | 'Capabilities tasks')
    _edges = [(l["bbox"][0], l["bbox"][2]) for l in lines
              if norm.INVISIBLES.sub("", l["text"]).strip()]

    def _indent_right(x0):
        return max((r for x, r in _edges if abs(x - x0) <= 3), default=0)
    for line in sorted(lines, key=_reading_order):
        # emit any table whose top is above this line, in reading order
        while pending_tables and pending_tables[0]["_y"] <= line["bbox"][1]:
            flush()
            blocks.append(pending_tables.pop(0))
        in_figure = any(_overlaps(r, line["bbox"]) for r in img_rects)
        # an invisible-only line (a ZWSP-bearing empty paragraph — Google
        # Docs blank line) is a PARAGRAPH SEPARATOR in prose: break the
        # continuation chain, never contribute content (p.87 glue). But INSIDE
        # a code/example box it's a real blank line of verbatim output (the
        # separator lines in a <thinking> transcript, p.118/161) — keep it.
        if not norm.INVISIBLES.sub("", line["text"]).strip():
            if (cur and cur["type"] in ("example", "code")
                    and _box_role(line, page)[0] in ("example", "code")):
                cur["lines"].append(line)
                continue
            flush()
            cur = None
            continue
        kind = _classify(line, page, in_figure, outline_ids, manifest_chips)
        # figure blocks are emitted once, when we first pass their region
        # emit each figure AS ITS REGION IS PASSED (interleaved with its own
        # caption) — emitting all at once put both captions below both
        # figures (7.5.1.A/B)
        while (img_rects and not fig_done
               and len(figures_emitted) < len(figures)
               and line["bbox"][1] > img_rects[min(len(figures_emitted), len(img_rects) - 1)][1]):
            flush()
            blocks.append({"type": "figure", "file": figures[len(figures_emitted)],
                           "page": pno, "alt": "", "caption_lines": [],
                           "x0": img_rects[min(len(figures_emitted), len(img_rects) - 1)][0]})
            figures_emitted.append(1)
            if len(figures_emitted) == len(figures):
                fig_done = True
        if kind in ("heading", "turn", "commentary", "example", "code", "table"):
            quote_ctx = False if kind != "table" else quote_ctx
        if kind == "prose" and cur and cur["type"] == "heading":
            # wrapped heading continuation: the second line of a wrapped
            # heading has no leading number so it classifies as paragraph
            # (p.177 'patterns in coding environments'). Title-wrap pitch is
            # ~2-4pt vs >=8pt heading->body spacing; require identical style
            # (colors + uniform boldness) so adjacent body text never merges
            prev = cur["lines"][-1]
            def _prof(l):
                segs = [s for _, _, s in l["segs"] if s["zone"] == "body"]
                return (frozenset(s["color"] for s in segs),
                        all(s["bold"] for s in segs) if segs else False)
            if (line["bbox"][1] - prev["bbox"][3] < 6
                    and abs(line["size"] - prev["size"]) < 0.6
                    and _prof(line) == _prof(prev)):
                cur["lines"].append(line)
                continue
        if kind == "heading":
            # multi-line headings (wrapped titles) merge into one block — a
            # split heading produced the duplicate-TOC-entry bug
            # (outline mode: the lines one outline entry claimed, exactly)
            if (cur and cur["type"] == "heading"
                    and (outline_ids.get(line["id"]) is outline_ids.get(cur["lines"][-1]["id"])
                         if OUTLINE_HEADINGS else
                         line["bbox"][1] - cur["lines"][-1]["bbox"][3] < 10
                         and abs(line["size"] - cur["lines"][-1]["size"]) < 0.6)):
                cur["lines"].append(line)
                continue
            flush()
            m = HEAD_NUM.match(line["text"])
            tier = _heading_tier(line, page, manifest_chips) if HEADING_TIERS else None
            level = ((tier and tier["level"])
                     or ((m.group(1).count(".") + 2) if m else 2))
            if OUTLINE_HEADINGS and not tier and not m and line["id"] in outline_ids:
                # an unnumbered head the publisher restyled off-tier: its
                # outline depth (Google Docs nests one level per heading
                # style when no level is skipped, as here)
                level = outline_ids[line["id"]]["level"]
            cur = {"type": "heading", "level": min(level, 6),
                   "lines": [line], "page": pno}
        elif kind == "caption":
            if (cur and cur["type"] == "caption"
                    and not _caption_lead(line)):
                cur["lines"].append(line)
            else:
                # a bracket lead starts its OWN caption — two figures' captions
                # were merging into one block (7.5.1.A/B)
                flush()
                # a caption set at the quote indent INSIDE a quote belongs to
                # the quoted report (opus-5-6 METR Figures 2.4.1.A/B pp.41–42,
                # inside the quote's left rule) — so does its indented figure
                cur = {"type": "caption", "lines": [line], "page": pno,
                       "quote": bool(quote_ctx and _is_quote(line, page, list_tiers))}
        elif kind == "item":
            flush()
            # glyph-tier check: geometry alone can't tell a QUOTED level-0
            # bullet from a normal level-1 bullet (both sit ~x0 126) — but
            # the GLYPH advances with the tier (● → ○/o → ■), while a quote
            # shifts the whole list right (fable quoted L0 ●≈127/L1 ○≈145;
            # opus normal L1 ○≈126.8). A marker within ~12pt of its glyph's
            # HOME column (● 90 / ○ 126 / ■ 162) is a normal nested item,
            # never a quote (opus-5 p.83 vs fable UK AISI, both geometries).
            g = line["text"].lstrip()[:1]
            tier = (0 if g in "●•" else 1 if g in "○◦o" else
                    2 if g in "■▪□‣" else None)
            shift_ok = tier is None or line["bbox"][0] - (90 + 36 * tier) >= 12
            q_item = _is_quote(line, page, list_tiers)
            marker_x0 = (_checkbox(line, page) or line["bbox"])[0]
            if re.match(r"[ivx]{1,4}[.)]​", line["text"].lstrip()) and len(line["segs"]) > 1:
                # Google Docs RIGHT-aligns roman numerals (gemini-4-argon p.15:
                # 'i.' / 'ii.' / 'iii.' start at x 85/83/80), so their x0
                # splits one list into tiers; the item TEXT is aligned — tier
                # on it, less the 18pt hanging indent (a left-aligned marker
                # gives its own x0 back unchanged)
                txt = next((sg for _, _, sg in line["segs"][1:]
                            if norm.INVISIBLES.sub("", sg["text"]).strip()), None)
                if txt is not None:
                    marker_x0 = txt["bbox"][0] - 18
            # a deeper item directly under a QUOTED item is quoted too: inside
            # a quote the sub-list steps 18pt, not the 36pt home grid, so a ○
            # lands only 10.5pt right of its home column (fable-5-2 METR
            # quote pp.39-42) and fails shift_ok on its own
            nested_in_quote = (quoted_item_x0 is not None
                               and marker_x0 > quoted_item_x0 + 6)
            bar = q_item and _bar_quoted(line, page)
            cur = {"type": "item", "lines": [line], "page": pno,
                   "marker_x0": marker_x0,
                   "quote": _in_quote_box(line, page)
                   or q_item and (quote_ctx or bar) and (shift_ok or nested_in_quote or bar)}
            quoted_item_x0 = (min(marker_x0, quoted_item_x0 if quoted_item_x0 is not None else marker_x0)
                              if cur["quote"] else None)
            if _checkbox(line, page):
                cur["lead"] = "\u2610 "
            marker_x0s.add(round(marker_x0))
            # an item that is clearly NOT at quote depth closes any quote
            # context: a page-leading hanging-indent continuation of the
            # previous page's item self-classifies as a quote paragraph and
            # its stale ctx was blockquoting the nested a/b/c taxonomy that
            # followed a flush level-0 item (risk-report p.42). A genuinely
            # quoted list never contains a flush item, so quoted runs keep
            # their context.
            if not q_item:
                quote_ctx = False
        elif kind in ("turn", "commentary", "example", "code"):
            role = _box_role(line, page)[1] if kind == "turn" else None
            # a new turn starts when the role changes, the line sits in a
            # DIFFERENT turn bubble (adjacent same-fill bubbles, claude-opus-5
            # p.80), or a label lead opens a new message. A merely-bold line is
            # NOT a label — opus-5 turns carry whole bold paragraphs, and the
            # old any-bold trigger shredded them into label-only turns (p.85).
            sub_box = _prose_sub_box(line, page) if kind == "turn" else None
            line_box = sub_box or _turn_box(line, page) if kind == "turn" else None
            # nor is the second line of a wrapped bold run that happens to end
            # in a colon ('✅ **Done — your scan completed successfully, full' |
            # 'lifecycle end-to-end:**', opus-4-8 p.42)
            new_turn = (kind == "turn" and cur and cur.get("type") == "turn"
                        and (cur.get("role") != role
                             or cur.get("box") != line_box
                             or _titles_box(line, page)
                             or (_label_lead(line) and _names_speaker(line)
                                 and not _wrapped_bold(cur["lines"][-1], line))))
            # adjacent code boxes stay apart: a new physical box opens a new
            # block (fable-5-2 p.104's thinking box and two tool-call panels)
            code_box = _code_box(line, page) if kind in ("code", "example") else None
            new_box = (kind in ("code", "example") and cur and cur["type"] == kind
                       and cur.get("code_box") != code_box)
            if cur and cur["type"] == kind and not new_turn and not new_box:
                # paragraph breaks INSIDE turns/boxes (PDF turn 229 has two
                # paragraphs): record split indices for the serializer
                prev_l = cur["lines"][-1]
                gap = line["bbox"][1] - prev_l["bbox"][3]
                if (gap > max(4.0, 0.55 * (prev_l["bbox"][3] - prev_l["bbox"][1]))
                        or kind == "turn" and _titles_box(prev_l, page)):
                    cur.setdefault("breaks", []).append(len(cur["lines"]))
                cur["lines"].append(line)
            else:
                flush()
                cur = {"type": kind, "lines": [line], "page": pno,
                       "container": _container_box(line, page)}
                if kind == "turn":
                    cur["role"] = role
                    cur["box"] = line_box
                    cur["fill"] = _container_fill(line, page)
                    if sub_box:
                        cur["sub_box"] = True
                if kind in ("code", "example"):
                    cur["code_box"] = code_box
                    # a mono output box nested inside a turn/transcript box is
                    # the assistant's output WITHIN the transcript — flag it so
                    # the serializer keeps it inside ::::transcript instead of
                    # closing the box (p.198 'Here is my design'). A standalone
                    # code box (the §9.2 blocklist) is in no turn box → unflagged.
                    cur["in_transcript"] = any(
                        _is_container(b)
                        and b["color"] in _TURN_OR_TRANSCRIPT
                        and _rect_contains(b["bbox"], line["bbox"], slack=4.0)
                        for b in page.get("boxes", []))
        else:  # prose
            # caption continuation: a line directly under an open caption that
            # is either small (the usual 9pt caption) or the SAME size as the
            # caption lead (a body-size caption — Figure 6.5.4.2.A p.205 — whose
            # continuation sentences read as prose); tight gap = same flow, so a
            # real following paragraph (larger gap, or a size jump) is not pulled
            if (cur and cur["type"] == "caption"
                    and (_dominant_size(line) <= 9.5
                         or abs(_dominant_size(line)
                                - _dominant_size(cur["lines"][0])) < 0.6
                         # or the size the line above ends in: a 9pt bold lead
                         # with a 10pt body (claude-sonnet-5 p.121)
                         or abs(_dominant_size(line)
                                - cur["lines"][-1]["segs"][-1][2]["size"]) < 0.1)
                    and line["bbox"][1] - cur["lines"][-1]["bbox"][3] < 8):
                cur["lines"].append(line)
                continue
            # continuation of a wrapped list item — two layouts in this card:
            # hanging indent (text ~18pt right of marker, p.12) and flush-left
            # (chip-definition lists, p.38: continuation at the marker x0, only
            # joinable when the item is mid-sentence)
            if cur and cur["type"] == "item":
                prev = cur["lines"][-1]
                gap = line["bbox"][1] - prev["bbox"][3]
                hanging = line["bbox"][0] > cur["marker_x0"] + 6
                prev_open = prev["text"].rstrip()[-1:] not in ".!?;:”\"’"
                flush_left = (abs(line["bbox"][0] - cur["marker_x0"]) <= 2
                              and (prev_open or line["text"].lstrip()[:1].islower()))
                if gap < 8 and (hanging or flush_left):
                    cur["lines"].append(line)
                    continue
            same_para = False
            if cur and cur["type"] == "paragraph":
                prev = cur["lines"][-1]
                gap = line["bbox"][1] - prev["bbox"][3]
                line_h = prev["bbox"][3] - prev["bbox"][1]
                # vertical gap is the paragraph signal (Google Docs exports
                # whole columns as one PDF block, and chip pills fragment block
                # ids mid-paragraph — block identity is unreliable both ways).
                # A bold-lead start breaks ONLY when the previous line also
                # ended short of the column edge — run-in bold leads
                # ('**Results** On the long-form…') continue the paragraph
                # when the prior line is full-width (ST2-found class)
                col_right = max([l["bbox"][2] for l in cur["lines"]] + [line["bbox"][2]])
                prev_short = prev["bbox"][2] < col_right - 40
                starts_bold_lead = (line["segs"] and line["segs"][0][2]["bold"]
                                    and prev["text"].rstrip().endswith((".", "!", "?", ":", "”", '"'))
                                    and prev_short)
                chip_boundary = (_chip_only(line, page, manifest_chips)
                                 or _chip_only(prev, page, manifest_chips)
                                 or (_chip_ends(prev, page, manifest_chips)
                                     and line["text"].lstrip()[:1].isupper()))
                # mirror case: a SHORT fully-bold line is a standalone label —
                # the next non-bold line starts a new paragraph even at a
                # tight gap ('**Level 0: Overall spirit**' | 'Does the
                # model…', p.136; siblings split only thanks to bullets)
                # invisible-only spans don't count: a trailing non-bold ZWSP
                # span defeated the all-bold test on 'Autonomy threat model 2:
                # …' (opus-5 p.14) while its twin TM1 split fine
                prev_body = [s for _, _, s in prev["segs"] if s["zone"] == "body"
                             and s["text"].strip("​‌‍﻿­ ")]
                # a FULL-WIDTH all-bold CLAIM lead is a standalone lead too:
                # risk-report Claim leads that exactly fill their line hid
                # the short-line signal (pp.35/52/62). Gated on the claim
                # grammar — a full-width bold run-in that flows into its
                # paragraph (opus-5 welfare p.223 'most common concern…')
                # is typographically identical and must keep flowing.
                prev_all_bold = bool(prev_body) and all(s["bold"] for s in prev_body)
                # the grammar tests the PARAGRAPH's first line — a wrapped
                # claim lead's last line starts mid-sentence (p.52 Claim 4.1)
                # — and every accumulated line must be bold
                cur_all_bold = all(
                    s["bold"] for l in cur["lines"] for _, _, s in l["segs"]
                    if s["zone"] == "body" and s["text"].strip("​‌‍﻿­ "))
                claim_lead = (cur_all_bold and bool(re.match(
                    r"(?:Sub-?c|C)laim\s+\d", cur["lines"][0]["text"].lstrip())))
                ends_bold_label = (prev_all_bold
                                   and (prev_short
                                        or (claim_lead
                                            and prev["text"].rstrip().endswith((".", ":", "?", "!"))
                                            and line["text"].lstrip()[:1].isupper()))
                                   and line["segs"] and not line["segs"][0][2]["bold"])
                # two all-bold lines: a deliberate break when the next line's
                # first word would have fit on the previous one (fable-5-2
                # p.40 '**2) Summary of findings**' over '**2a) …**' — no end
                # punctuation for the bold-lead test, no regular start for
                # the label test)
                line_body = [s for _, _, s in line["segs"] if s["zone"] == "body"
                             and s["text"].strip("​‌‍﻿­ ")]
                bold_pair_break = False
                if prev_all_bold and line_body and all(s["bold"] for s in line_body):
                    first = line_body[0]
                    word = first["text"].strip().split(" ")[0]
                    w = ((first["bbox"][2] - first["bbox"][0]) * len(word)
                         / max(1, len(first["text"].rstrip())))
                    bold_pair_break = prev["bbox"][2] + 0.25 * line_h + w <= col_right - 2
                    # two SHORT label lines (each well short of the widest
                    # line at their indent, the second opening a new label
                    # with a capital or digit) — their own paragraph is no
                    # measure; a wrapped bold sentence continues lowercase
                    # or mid-phrase ('…stayed calm after' | 'mistakes…')
                    ind_r = _indent_right(prev["bbox"][0])
                    head = line["text"].lstrip("​‌‍﻿­ ")[:1]
                    if (not bold_pair_break and (head.isupper() or head.isdigit())
                            and line["bbox"][2] < ind_r - 40
                            and prev["bbox"][2] < ind_r - 40):
                        bold_pair_break = prev["bbox"][2] + 0.25 * line_h + w <= ind_r - 2
                # a browser's print has no tags to name the paragraphs, but it
                # wraps by one measure: a sentence that ends with room to spare
                # for the next line's first word ends in a typed return
                # (claude-opus-4-7 pp.17, 195)
                typed_return = False
                if page.get("browser_print") and line["segs"]:
                    s = line["segs"][0][2]
                    word = s["text"].strip().split(" ")[0]
                    w = ((s["bbox"][2] - s["bbox"][0]) * len(word)
                         / max(1, len(s["text"].rstrip())))
                    typed_return = (
                        word[:1].isupper()
                        and bool(re.search(r"[.!?][”\"’)]*$", norm.INVISIBLES.sub("", prev["text"]).rstrip()))
                        and prev["bbox"][2] + 0.25 * line_h + w
                        <= _indent_right(prev["bbox"][0]) - 12)
                same_para = (gap < max(4.0, 0.55 * line_h)
                             and not typed_return
                             and line["id"] not in glyphs
                             and not starts_bold_lead
                             and not ends_bold_label
                             and not bold_pair_break
                             and not chip_boundary
                             and cur.get("quote", False) == _is_quote(line, page, list_tiers))
            if same_para:
                cur["lines"].append(line)
            else:
                flush()
                q_here = _is_quote(line, page, list_tiers)
                quote_ctx = q_here
                cur = {"type": "paragraph", "lines": [line], "page": pno,
                       "quote": q_here}
                if line["id"] in glyphs:
                    cur["lead"] = f"![](assets/figures/{glyphs[line['id']]}) "
    flush()
    for tb in pending_tables:  # tables below all prose
        blocks.append(tb)
    for i in range(1, len(blocks)):
        if (blocks[i]["type"] == "caption" and blocks[i].get("quote")
                and blocks[i - 1]["type"] == "figure"
                and blocks[i - 1].get("x0", 0) >= QUOTE_X0 - 6):
            blocks[i - 1]["quote"] = True
    # an indented figure with no caption of its own, BETWEEN two quoted
    # blocks, is inside the quote too (opus-5-6 p.188, METR's MCI chart)
    # (a page-top figure's predecessor is the previous page's quote state)
    for i in range(0, len(blocks) - 1):
        prev_q = blocks[i - 1].get("quote") if i else quote_carry
        if (blocks[i]["type"] == "figure" and not blocks[i].get("quote")
                and blocks[i].get("x0", 0) >= QUOTE_X0 - 6
                and prev_q and blocks[i + 1].get("quote")):
            blocks[i]["quote"] = True
    # a quote INSIDE a quoted report: a whole quoted paragraph one indent step
    # (>=12pt) deeper than the page's shallowest quoted paragraph, at no list
    # tier, is set off with its own rule in the PDF (opus-5-6 p.189, the
    # chain-of-thought excerpt METR quotes at x0 135 inside its 117 report)
    qx = [b["lines"][0]["bbox"][0] for b in blocks
          if b["type"] == "paragraph" and b.get("quote") and b.get("lines")]
    if qx:
        base = min(qx)
        for b in blocks:
            if (b["type"] == "paragraph" and b.get("quote") is True and b.get("lines")
                    and min(l["bbox"][0] for l in b["lines"]) >= base + 12
                    and not any(abs(b["lines"][0]["bbox"][0] - t) <= 3 for t in list_tiers)
                    and not _in_quote_box(b["lines"][0], page)):
                b["quote"] = 2

    assign_list_levels(blocks)

    # a turn whose ENTIRE body is a bracketed editorial sentence is a NARRATOR
    # interjection between messages ('[The model proceeds to work on the task.]',
    # '[final response flags …]'), not a user message — reclassify to commentary
    # so it renders as inter-turn framing prose (like the gray narration in the
    # #f3f3f3 transcripts, p.40-41) instead of a user bubble. Block-level (joined
    # body) so it catches the multi-line wrapped ones too. Inner length > 30
    # separates a sentence from a role label ('[Assistant]', '[User, turn 425]').
    for blk in blocks:
        if blk["type"] == "turn":
            body = " ".join(l["text"] for l in blk["lines"]).strip()
            # NO internal ']' — the bracket must span the whole body as ONE
            # unit. A real turn that merely starts and ends with '[…]' pills
            # ('[…] I want to be upfront … users]) […]') has interior ']' and
            # must NOT convert (06d p.153 regression).
            if re.fullmatch(r"\[[^\]]{31,}\]", body):
                blk["type"] = "commentary"
                blk.pop("role", None)

    # a label-only turn followed by a code/example box is ONE construct: the
    # turn's content is the boxed code (p.118 displaced-thinking class)
    merged = []
    for blk in blocks:
        if (merged and merged[-1]["type"] == "turn" and blk["type"] in ("code", "example")
                and (_turn_is_label_only(merged[-1]) or "code_lines" in merged[-1]
                     # code lines set directly in the turn's own box (no
                     # panel of their own) close that turn's content
                     # (opus-5-6 p.114 'Write it:' + two green lines)
                     or (blk["type"] == "code" and blk.get("code_box") is None
                         and blk.get("container") is not None
                         and blk.get("container") == merged[-1].get("container"))
                     # a panel inside the very bubble the turn's text sits in
                     # is that turn's output (opus-4-8 pp.35-36, 39, 130);
                     # re-printing the speaker label for it says it twice
                     or (merged[-1].get("box") is not None
                         and _turn_box(blk["lines"][0], page) == merged[-1]["box"]))):
            # APPEND: a box can split into several code/example blocks (the
            # '<thinking>' opener/closer rows) — overwrite lost all but the last.
            # A block from a DIFFERENT physical box flags its first line so the
            # serializer gives that box its own <pre>
            if merged[-1].get("code_lines") and blk.get("code_box") != merged[-1].get("last_code_box"):
                blk["lines"][0]["box_start"] = True
            merged[-1]["code_lines"] = merged[-1].get("code_lines", []) + blk["lines"]
            merged[-1]["last_code_box"] = blk.get("code_box")
            continue
        merged.append(blk)
    blocks = merged

    # an in-transcript code box that did NOT merge into a label-only turn — a
    # narrator interjection sits between it and its [Assistant] label — is the
    # assistant's CONTINUED output (p.198 'Here is my design'). Render it as its
    # own assistant card by inheriting the most recent turn's role and label
    # line, so it matches the sibling [ASSISTANT] turns instead of a bare <pre>.
    last_turn = None
    for blk in blocks:
        if blk["type"] == "turn":
            last_turn = blk
        elif (blk["type"] == "code" and blk.get("in_transcript")
              and last_turn and last_turn.get("role") and last_turn.get("lines")
              and blk.get("container") == last_turn.get("container")):
            blk["type"] = "turn"
            blk["role"] = last_turn["role"]
            blk["code_lines"] = blk["lines"]
            blk["lines"] = [last_turn["lines"][0]]   # reuse the [Assistant] label line
            blk["breaks"] = []                        # old breaks indexed the code lines
            last_turn = blk

    # consecutive turns sharing ONE physical bubble (identical turn-fill box)
    # are one turn interrupted by nested code boxes — the [Assistant] bubble
    # that contains thinking box + [tool use] pill + output box + narrator
    # line (opus-5 p.93, owner-spotted, D42). A genuine LABEL lead starts a
    # new logical turn even in a shared box (fable pp.39-43 'Assistant,
    # turn N:' — accepted rendering); label-less continuations merge back:
    # the serializer splices a turn_cont body into the previous bubble.
    prev_turn = None
    for blk in blocks:
        if blk["type"] == "turn":
            if (prev_turn is not None and blk.get("box") is not None
                    and blk.get("box") == prev_turn.get("box")
                    and blk.get("lines")
                    and not _label_lead(blk["lines"][0])):
                blk["turn_cont"] = True
            # a prose sub-box belongs to the turn whose box holds it, and so
            # does the label-less text after it (claude-sonnet-5-5 p.61)
            elif (prev_turn is not None and blk.get("container") is not None
                    and blk.get("container") == prev_turn.get("container")
                    and (blk.get("sub_box")
                         or (prev_turn.get("sub_box") and blk.get("lines")
                             and not _label_lead(blk["lines"][0])))):
                blk["turn_cont"] = True
            prev_turn = blk
        elif (blk["type"] == "table_html" and prev_turn is not None and prev_turn.get("box")
              and _rect_contains(prev_turn["box"], blk["bbox"])):
            # a table the speaker drew inside the message (claude-opus-4-6 p.64)
            blk["in_turn"] = True
        else:
            prev_turn = None
    # a turn that is nothing but its sub-box has nothing to be set off from:
    # the bubble already is that box (fable-5 p.117 'error: gh …')
    for blk, after in zip(blocks, blocks[1:] + [{}]):
        if (blk.get("sub_box") and not blk.get("turn_cont")
                and not after.get("turn_cont")):
            del blk["sub_box"]

    figures = figures[len(figures_emitted):] if figures else figures
    if not fig_done and figures:
        for f in figures:
            blocks.append({"type": "figure", "file": f, "page": pno, "alt": "", "caption_lines": []})

    # footnote blocks built from fnbody spans (grouped by number) so links/
    # emphasis inside citations attach via block_text_and_marks
    fn_lines_by_n: dict[int, list] = {}
    for line in _lines(page):
        body = [s for s in line["segs"] if s[2]["zone"] == "fnbody"]
        if not body:
            continue
        n = body[0][2].get("fn")
        if n is None:
            continue
        # drop the leading marker-digit span from the first line of a footnote
        segs = [(a, b, s) for a, b, s in line["segs"] if not s.get("fn_marker")]
        if segs:
            fn_lines_by_n.setdefault(n, []).append({**line, "segs": segs})
    # "cont" (cross-page continuation of the previous page's last footnote)
    # precedes this page's own numbered footnotes in document order
    for n in sorted(fn_lines_by_n, key=lambda n: -1 if n == "cont" else n):
        blocks.append({"type": "footnote", "n": n, "lines": fn_lines_by_n[n], "page": pno})
    return blocks


def _turn_is_label_only(blk) -> bool:
    """A turn whose entire text is a bracketed label like '[Assistant:]'."""
    text = " ".join(l["text"] for l in blk["lines"]).strip()
    return bool(re.fullmatch(r"\[[^\]]{1,30}\]:?\s*", text))


def _extend(cur, kind, line, pno, flush_cb):
    if cur and cur["type"] == kind:
        cur["lines"].append(line)
        return cur
    flush_cb()
    return {"type": kind, "lines": [line], "page": pno}


def _mostly_mono(line: dict) -> bool:
    """A mono line — not a prose line holding a mono pill ('Ugh. […]',
    opus-4-8 p.171)."""
    if not line.get("mono"):
        return False
    vis = [s for _, _, s in line["segs"]]
    n = sum(len(s["text"].strip()) for s in vis)
    return sum(len(s["text"].strip()) for s in vis if _mono_font(s["font"])) >= 0.5 * n


# a cut in a quoted transcript, set in a mono pill: on a line of its own it is
# prose like the lines around it (claude-mythos-preview p.209)
CUT_MARK = re.compile(r"\[\s*(?:…|\.\.\.)\s*\]")


# one mark of the sentence's own punctuation left in the code font: the stop
# after a green file name (claude-mythos-preview p.143), a pasted opening quote
# (p.96). It is not code
STRAY_MONO = re.compile(r"[.,“”\"‘’]")


def _box_fit_break(block: dict, prev: dict, line: dict) -> bool:
    """A turn/transcript line whose successor's first word would have fit on
    it ends in a deliberate return (the cell_fit_breaks test, measured
    against the box's text measure: its right edge less the left inset)."""
    box = block.get("box") or block.get("container")
    if block.get("type") not in ("turn", "commentary") or not box or not line["segs"]:
        return False
    if any(_mostly_mono(ln) and not CUT_MARK.fullmatch(norm.INVISIBLES.sub("", ln.get("text", "")).strip())
           for ln in (prev, line)):
        return False  # mono lines keep their own line structure
    inset = min(ln["bbox"][0] for ln in block["lines"]) - box[0]
    right = box[2] - max(inset, 0)
    line_h = prev["bbox"][3] - prev["bbox"][1]
    s = line["segs"][0][2]
    word = s["text"].strip().split(" ")[0]
    if re.fullmatch(r"([═─━_=*-])\1{9,}", word):
        return True   # a rule typed in characters (claude-opus-4-7 p.173)
    w = (s["bbox"][2] - s["bbox"][0]) * len(word) / max(1, len(s["text"].rstrip()))
    return bool(word) and prev["bbox"][2] + 0.25 * line_h + w <= right - 12


def _caption_fit_break(block: dict, prev: dict, line: dict) -> bool:
    """The same deliberate-return test inside a multi-line CAPTION, measured
    against the caption's own widest line: Table 8.1.A's symbol key (opus-5-6
    p.219) sets '* Our own runs…', '† Artificial Analysis’s runs…' etc. each
    on its own line under the caption text."""
    if block.get("type") != "caption" or len(block["lines"]) < 3 or not line["segs"]:
        return False
    right = max(ln["bbox"][2] for ln in block["lines"])
    line_h = prev["bbox"][3] - prev["bbox"][1]
    s = line["segs"][0][2]
    word = s["text"].strip().split(" ")[0]
    w = (s["bbox"][2] - s["bbox"][0]) * len(word) / max(1, len(s["text"].rstrip()))
    return bool(word) and prev["bbox"][2] + 0.25 * line_h + w <= right - 12


def block_text_and_marks(block: dict, page: dict, manifest_chips: dict) -> tuple[str, list]:
    """Join a block's lines into text; compute inline marks as char ranges:
    bold/italic from span flags; links from annotation rects; chips and
    placeholders from pill fills; footnote refs from superscript spans."""
    text_parts, marks = [], []
    pos = 0
    pills = page.get("pills", [])
    # full-line-width green highlights exceed the pill extractor's width cap
    # and arrive as BOXES (p.197 narration turn): a line-height d9ead3 box is
    # a placeholder pill all the same
    # a placeholder pill is one by its fill alone, whatever its width: the
    # oracle `fills` key also holds wide pills just under the box height
    # (fable-5-2 p.104's 313–400pt × 11.9pt code-line pills) that neither the
    # pill nor the box extractor admits
    seen = {tuple(p["bbox"]) for p in pills}
    # (with the text it covers: a pill wrapped at the margin is recognised by
    # its open bracket, claude-sonnet-5-5 p.60)
    def _covered_text(bb):
        return "".join(s["text"] for s in page.get("spans", [])
                       if bb[1] <= (s["bbox"][1] + s["bbox"][3]) / 2 <= bb[3]
                       and bb[0] <= (s["bbox"][0] + s["bbox"][2]) / 2 <= bb[2])
    pills = pills + [{"bbox": b["bbox"], "color": b["color"], "text": _covered_text(b["bbox"])}
                     for b in page.get("boxes", []) + page.get("fills", [])
                     if b["color"] == PLACEHOLDER
                     and 6 < (b["bbox"][3] - b["bbox"][1]) < 30
                     and not (tuple(b["bbox"]) in seen or seen.add(tuple(b["bbox"])))]
    # sub-container tint strips (a turn-fill color at line height) are INLINE
    # HIGHLIGHTS riding under prose — opus-5 p.137's cream constitution
    # quotes — and mark their covered range like placeholder pills do
    pills = pills + [{"bbox": b["bbox"], "color": b["color"]}
                     for b in page.get("boxes", [])
                     if b["color"] in TURN_FILLS
                     and 6 < (b["bbox"][3] - b["bbox"][1]) < MIN_BOX_H]
    # a sub-3pt internal link whose anchor holds no letter or digit is the
    # publisher's mechanical sliver (the comma after 'pathways',
    # alignment-risk-update-claude-mythos-preview p.27) — L2's source side
    # sets the same shape aside (l2_links.blank_source_disposition)
    links = page["links"]["uri"] + [
        lk for lk in page["links"]["goto"]
        if any(ch.isalnum() for ch in (lk.get("anchor") or ""))
        or max((r[2] - r[0] for r in (lk.get("rects") or [])), default=99) >= 3.0]

    def _full_span_hit(l, s):
        sx0, sy0, sx1, sy1 = s["bbox"]
        scy = (sy0 + sy1) / 2
        sw = max(sx1 - sx0, 0.1)
        return any(r[1] - 1 <= scy <= r[3] + 1
                   and (min(sx1, r[2]) - max(sx0, r[0])) / sw > 0.5
                   for r in l.get("rects", []))

    # links that already own a whole span somewhere in this BLOCK never fall
    # back to partial-span mapping on another span: a wrapped URL carries a
    # ~3pt sliver rect at the previous line's edge (fable-5 fn6 p.83), and the
    # fallback bit the sliver and linked the preceding 'arXiv:…' token
    block_full = {i for i, l in enumerate(links)
                  if any(_full_span_hit(l, s)
                         for ln in block.get("lines", [])
                         for _, _, s in ln["segs"])}

    for li, line in enumerate(block.get("lines", [])):
        if li:
            # line-join separator — but never stack onto whitespace the spans
            # already carry (wrapped headings keep trailing spaces at the
            # break: 'Risk ' + 'Report' must not become 'Risk  Report')
            nxt0 = line["segs"][0][2]["text"] if line["segs"] else ""
            # a continuation opening with a hyphen joins TIGHT — the wrap
            # fell inside a hyphenated compound or a bare URL (fn50 p.118)
            # (a compound's own hyphen too, where its two halves are not code:
            # 'git push …=[Hand-' | 'crafted …', claude-opus-4-7 p.36)
            ends = (block["lines"][li - 1]["segs"][-1:] + line["segs"][:1])
            tight = (not line.get("mono") and not block["lines"][li - 1].get("mono")
                     and (norm.wrap_joins_tight("".join(text_parts), line["text"])
                          or norm.cuts_word("".join(text_parts), nxt0))
                     or norm.open_compound("".join(text_parts), nxt0)
                     and not any(_mono_font(s["font"]) for _, _, s in ends))
            if (not (text_parts and text_parts[-1].endswith(" "))
                    and not nxt0.startswith(" ") and not tight):
                text_parts.append(" ")
                pos += 1
            if BOX_FIT_BREAKS and (_box_fit_break(block, block["lines"][li - 1], line)
                                   or _caption_fit_break(block, block["lines"][li - 1], line)):
                # the separator space (or the span's own trailing space)
                # becomes a hard return
                # with the indent the author typed (claude-mythos-preview p.217,
                # 'K T V T K' / '    G G', a hairpin drawn in letters)
                lead = len(nxt0) - len(nxt0.lstrip(" "))
                spaced = bool(text_parts) and text_parts[-1].endswith(" ")
                marks.append(("br", pos - spaced, pos + (lead if lead > 1 or not spaced else 0),
                              lead if lead > 1 else 0))
        prev_span = None
        for a, b, s in line["segs"]:
            # a >=1pt x-gap between same-line spans is a word space the
            # span texts may not carry ('…5 is' + 'overall…' -> 'isoverall')
            if (prev_span is not None
                    and s["bbox"][0] - prev_span["bbox"][2] > 1.0
                    and text_parts and not text_parts[-1].endswith(" ")
                    and not s["text"].startswith(" ")):
                text_parts.append(" ")
                pos += 1
            prev_span = s
            start = pos
            t = s["text"]
            # a hyphen-space inside the span is the publisher's own text, not
            # a wrap (norm.guard_inline_hyphens; same length, marks unmoved)
            text_parts.append(t if line.get("mono") else norm.guard_inline_hyphens(t))
            pos += len(t)
            # trim mark range to non-space content
            t_strip_l = len(t) - len(t.lstrip())
            t_strip_r = len(t) - len(t.rstrip())
            m_start, m_end = start + t_strip_l, pos - t_strip_r
            if s["zone"] == "fnref":
                # an ORPHAN ref (no def anywhere in the document — source
                # artifact, oracle-tagged) renders as a plain superscript:
                # a [^N] without a def would print literally
                if s.get("orphan"):
                    marks.append(("sup", m_start, m_end, None))
                else:
                    marks.append(("fnref", m_start, m_end, int(s["text"].strip())))
                continue
            # SUBSCRIPT: a tiny non-superscript span riding a body-size line
            # (risk-report §2.6 math: R_total, P_K H_K U_K … — 6.6pt, no
            # super flag, on 11pt lines). Rendered <sub>, stripped tag-only
            # by the projection so tokens stay glued like the oracle's.
            if (s["zone"] == "body" and s["size"] <= 7.5
                    and not s.get("super") and t.strip()
                    and line["size"] >= 10):
                marks.append(("sub", m_start, m_end, None))
            if (_mono_font(s.get("font", "")) and s["zone"] in ("body", "fnbody")
                    and (_mostly_mono(line) or not STRAY_MONO.fullmatch(t.strip()))):
                # monospace span = inline code (RobotoMono in this card) —
                # but NOT an early-out: a mono span can also be bold and can
                # sit under a green placeholder pill (the code boxes on
                # pp.107/182 lost both to a 'continue' here)
                marks.append(("code", m_start, m_end, None))
            if s["bold"]:
                marks.append(("bold", m_start, m_end, None))
            if s["italic"]:
                marks.append(("italic", m_start, m_end, None))
            # prose underline: CAPTION blocks read the page's short rules
            # (the legend's literal 'underlined' word); other prose reads
            # only the oracle's `underlines` — dark strokes of ANY width that
            # hug a body span's baseline (the METR quote's underlined run,
            # opus-5.5 p.42). The unrestricted rules version over-fired on
            # chart-axis/table-border rules under ordinary prose (T1 6->33).
            # The rule must hug the baseline and span most of the word.
            is_caption = block.get("type") == "caption"
            if s["zone"] == "body" and (is_caption or page.get("underlines")):
                sb = s["bbox"]
                scy = (sb[1] + sb[3]) / 2
                # linked text is underlined by LINK styling — never mark it
                # (a <u> straddling '[text](url)' also breaks the syntax)
                in_link = any(
                    lr[1] <= scy <= lr[3]
                    and min(sb[2], lr[2]) - max(sb[0], lr[0]) > 0.5 * (sb[2] - sb[0])
                    for lk in page["links"]["uri"] + page["links"]["goto"]
                    for lr in (lk.get("rects") or [lk.get("rect")]) if lr)
                if not in_link and len(t.strip()) > 1:
                    link_rects = [lr for lk in page["links"]["uri"] + page["links"]["goto"]
                                  for lr in (lk.get("rects") or [lk.get("rect")]) if lr]
                    for ru in page.get("rules" if is_caption else "underlines", []):
                        rb = ru["bbox"]
                        if not (sb[3] - 2.5 <= rb[1] <= sb[3] + (5.0 if is_caption else 0.5)):
                            continue
                        # a rule under a link rect is that LINK's underline
                        # (a black-styled link inside a longer span, opus-5.5
                        # p.174 — word-centre drift pulled in the next 'for')
                        if any(lr[1] <= rb[1] <= lr[3] + 1
                               and rb[0] >= lr[0] - 2 and rb[2] <= lr[2] + 2
                               for lr in link_rects):
                            continue
                        ov0, ov1 = max(sb[0], rb[0]), min(sb[2], rb[2])
                        if ov1 - ov0 <= 2:
                            continue
                        # the rule usually covers a few WORDS of a longer
                        # span ('underlined' inside the legend sentence):
                        # map its x-range to chars proportionally, snap to
                        # word boundaries, drop trailing punctuation
                        # a word is underlined iff its estimated CENTER sits
                        # under the rule — robust to proportional-width drift
                        # (end-mapping pulled in the next word: 'underlined (but')
                        cw = (sb[2] - sb[0]) / max(1, len(t))
                        words = [(w.start(), w.end())
                                 for w in re.finditer(r"\S+", t)]
                        hit = [(ws, we) for ws, we in words
                               if ov0 - 1 <= sb[0] + cw * (ws + we) / 2 <= ov1 + 1]
                        # a short word ENDING inside the rule's first char
                        # cell is the word before it (proportional drift):
                        # 'is' before 'underlined' (opus-5-6 p.65)
                        if (len(hit) > 1 and sb[0] + cw * hit[0][0] < ov0 - 0.5 * cw
                                and sb[0] + cw * hit[0][1] < ov0 + 1.5 * cw):
                            hit = hit[1:]
                        if not hit:
                            continue
                        a2, b2 = start + hit[0][0], start + hit[-1][1]
                        while is_caption and b2 > a2 and t[b2 - start - 1] in ".,;:":
                            b2 -= 1
                        if b2 > a2:
                            marks.append(("underline", a2, b2, None))
            for pi, pill in enumerate(pills):
                if "bbox" not in pill:
                    continue
                if _rect_contains(pill["bbox"], s["bbox"], slack=2.5):
                    if pill["color"] in manifest_chips:
                        # data = pill identity so two distinct chips don't merge
                        marks.append(("chip", m_start, m_end, pi))
                    elif pill["color"] == PLACEHOLDER:
                        marks.append(("placeholder", m_start, m_end, pi))
                    elif pill["color"] in TURN_FILLS:
                        marks.append(("highlight", m_start, m_end, pi))
                    break
                if pill["color"] in TURN_FILLS:
                    # partial inline highlight: map the strip's x-range to
                    # chars, snap to whitespace (no bracket snapping — these
                    # cover ordinary quoted prose)
                    pb, sb = pill["bbox"], s["bbox"]
                    if (min(sb[3], pb[3]) - max(sb[1], pb[1])
                            > 0.6 * (pb[3] - pb[1])
                            and min(sb[2], pb[2]) - max(sb[0], pb[0]) > 2):
                        cw = (sb[2] - sb[0]) / max(1, len(t))
                        i0 = max(0, int((pb[0] - sb[0]) / cw))
                        i1 = min(len(t), int((pb[2] - sb[0]) / cw + 0.5))
                        while i0 > 0 and not t[i0 - 1].isspace():
                            i0 -= 1
                        while i1 < len(t) and not t[i1].isspace():
                            i1 += 1
                        seg = t[i0:i1]
                        a2 = start + i0 + (len(seg) - len(seg.lstrip()))
                        b2 = start + i1 - (len(seg) - len(seg.rstrip()))
                        if b2 > a2:
                            marks.append(("highlight", a2, b2, pi))
                    continue
                if pill["color"] == PLACEHOLDER:
                    # green placeholder pills highlight a RANGE INSIDE a longer
                    # span (unlike chips, which own theirs): map the pill's
                    # x-range to chars proportionally, snap to whitespace
                    pb, sb = pill["bbox"], s["bbox"]
                    if (min(sb[3], pb[3]) - max(sb[1], pb[1])
                            > 0.6 * (pb[3] - pb[1])
                            and min(sb[2], pb[2]) - max(sb[0], pb[0]) > 2):
                        cw = (sb[2] - sb[0]) / max(1, len(t))
                        i0 = max(0, int((pb[0] - sb[0]) / cw))
                        i1 = min(len(t), int((pb[2] - sb[0]) / cw + 0.5))
                        # most pills highlight a BRACKETED token: snap to the
                        # bracket pair near the estimate (whitespace-snapping
                        # swallowed neighbors: '[user]-authored,', 'Create [')
                        lb = t.find("[", max(0, i0 - 4), min(len(t), i0 + 4))
                        # the matching close is the FIRST ']' after the open —
                        # an estimate-window search grabbed the NEXT pill's
                        # bracket when two pills sit side by side
                        # prefer the close bracket nearest the END estimate
                        # (a wide pill spans several bracket groups); fall
                        # back to first-after-open. Containment dedup below
                        # resolves adjacent-pill ambiguity.
                        rb = -1
                        if lb >= 0:
                            rb = t.find("]", max(lb + 1, i1 - 4), min(len(t), i1 + 5))
                            if rb < 0:
                                rb = t.find("]", lb + 1, min(len(t), max(i1 + 4, lb + 40)))
                        # a pill WRAPPED onto this line has only its close
                        # bracket here: end at it, not at the next space
                        # ('statement] —' took the em dash, opus-5.5 p.98)
                        # — the FIRST close with no open before it: the
                        # last one in the window was a neighbouring pill's
                        # ('transcripts] […]', fable-5-2 p.105)
                        first_close = t.find("]", 0, min(len(t), i1 + 5))
                        rb_only = (first_close if lb < 0 and first_close >= 0
                                   and "[" not in t[:first_close] else -1)
                        # the estimate drifts where capitals precede the pill
                        # ('…an ALREADY ASSEMBLED [object], isn't it', opus-4-8
                        # p.35): take the one bracket pair that spells the
                        # characters read under the pill
                        near = [] if lb >= 0 and rb > lb else [
                            g for g in re.finditer(r"\[[^\[\]]*\]", t)
                            if g.group() == (pill.get("text") or "").strip()]
                        if lb >= 0 and rb >= 0 and rb > lb:
                            i0, i1 = lb, rb + 1
                        elif len(near) == 1:
                            i0, i1 = near[0].span()
                        else:
                            while i0 > 0 and not t[i0 - 1].isspace():
                                i0 -= 1
                            if rb_only >= max(0, i1 - 4):
                                i1 = rb_only + 1
                            else:
                                while i1 < len(t) and not t[i1].isspace():
                                    i1 += 1
                        seg = t[i0:i1]
                        a2 = start + i0 + (len(seg) - len(seg.lstrip()))
                        b2 = start + i1 - (len(seg) - len(seg.rstrip()))
                        if b2 > a2:
                            marks.append(("placeholder", a2, b2, pi))
            linked = False
            for i0, i1, target in _links_sharing(s, t, links):
                marks.append(("link", start + i0, start + i1, target))
                linked = True
            for l in links if not linked else []:
                # span belongs to a link if its vertical center sits in the
                # rect's y-band AND >50% of its width overlaps the rect — recovers
                # thin URI rects while excluding edge-touching neighbor words
                sx0, sy0, sx1, sy1 = s["bbox"]
                scy = (sy0 + sy1) / 2
                sw = max(sx1 - sx0, 0.1)
                if any(r[1] - 1 <= scy <= r[3] + 1
                       and (min(sx1, r[2]) - max(sx0, r[0])) / sw > 0.5
                       for r in l.get("rects", [])):
                    target = l.get("uri") or "DEST:{}:{}".format(
                        l.get("dest_page", 0), int(l.get("dest_y", -1)))
                    marks.append(("link", m_start, m_end, target))
                    linked = True
                    break
            if not linked:
                # PARTIAL-span link: a URL embedded mid-span (plain-black
                # footnote URLs, opus-5 p.72 — fable-5 set them as their own
                # colored spans, so full-span overlap never missed there).
                # The rect sits INSIDE the span; map its x-range to chars
                # like pills do, snapped to non-space.
                sx0, sy0, sx1, sy1 = s["bbox"]
                scy = (sy0 + sy1) / 2
                for lidx, l in enumerate(links):
                    if lidx in block_full:
                        continue
                    goto_anchor = None
                    if not l.get("uri"):
                        # GoTo dests have sloppy rects (13/28 landed on a
                        # neighboring section by geometry) — a partial-span
                        # fallback on them fabricated a link over unrelated
                        # prose (opus-5 p.81 'discussion, it'). Only an
                        # anchor the PDF names, found ONCE in the span AT the
                        # rect's own position, maps (risk-report-2026-02 p.76
                        # 'bug bounty', set in plain black body text)
                        goto_anchor = (l.get("anchor") or "").strip()
                        if (len(goto_anchor) < 3 or t.count(goto_anchor) != 1
                                or not any(ch.isalpha() for ch in goto_anchor)):
                            continue
                    hit = None
                    for r in l.get("rects", []):
                        rw = max(r[2] - r[0], 0.1)
                        ov = min(sx1, r[2]) - max(sx0, r[0])
                        # rw >= 6: a rect too narrow to hold a character is a
                        # wrap sliver, not an anchor
                        if (r[1] - 1 <= scy <= r[3] + 1 and rw >= 6
                                and ov > 0.8 * rw
                                and rw < 0.9 * max(sx1 - sx0, 0.1)):
                            hit = r
                            break
                    if hit is None:
                        continue
                    if goto_anchor is not None:
                        cw = (sx1 - sx0) / max(1, len(t))
                        if (abs((hit[0] - sx0) / cw - t.index(goto_anchor)) > 3
                                or abs((hit[2] - sx0) / cw
                                       - (t.index(goto_anchor) + len(goto_anchor))) > 3):
                            continue
                    anchor = (l.get("anchor") or "").strip()
                    if anchor and t.count(anchor) == 1:
                        # the PDF names the link's own anchor text — exact
                        # beats geometric estimate (the estimate's whitespace
                        # snap pulled in 'arXiv:2603.15714 ' before the URL)
                        i0 = t.index(anchor)
                        i1 = i0 + len(anchor)
                    else:
                        cw = (sx1 - sx0) / max(1, len(t))
                        i0 = max(0, int((hit[0] - sx0) / cw))
                        i1 = min(len(t), int((hit[2] - sx0) / cw + 0.5))
                        while i0 > 0 and not t[i0 - 1].isspace():
                            i0 -= 1
                        while i1 < len(t) and not t[i1].isspace():
                            i1 += 1
                    seg = t[i0:i1]
                    a2 = start + i0 + (len(seg) - len(seg.lstrip()))
                    b2 = start + i1 - (len(seg) - len(seg.rstrip()))
                    if b2 > a2:
                        target = l.get("uri") or "DEST:{}:{}".format(
                            l.get("dest_page", 0), int(l.get("dest_y", -1)))
                        marks.append(("link", a2, b2, target))
                        break
    text = "".join(text_parts)
    # drop emphasis over invisible-only text: a ZWSP-only bold serializes to
    # '**​**' → '****' after invisible-stripping, and a literal '****'
    # re-pairs every later '**' in the document during verification
    marks = [m for m in marks
             if not (m[0] in ("bold", "italic", "chip")
                     and not text[m[1]:m[2]].translate(_INVIS))]
    # nested pill rects (a wide highlight + an inner one) produce CONTAINED
    # placeholder marks — keep only the outermost
    phs = sorted([m for m in marks if m[0] == "placeholder"],
                 key=lambda m: (m[1], -m[2]))
    keep, last_end = [], -1
    for m in phs:
        if m[1] >= last_end:
            keep.append(m)
            last_end = m[2]
    # a multi-line green highlight extracts as ONE box per line, so a highlight
    # that WRAPS yields adjacent ph marks split at the line break ('[model … the
    # | solution … methods]', p.197) — merge them into one continuous pill. But
    # only when the source boxes are VERTICALLY STACKED (same x, consecutive y):
    # two DISTINCT pills side-by-side on one line ('[…] [Error 1]', p.40) are
    # whitespace-separated too and must stay separate.
    def _stacked(pa, pb):
        if pa is None or pb is None or not (0 <= pa < len(pills) and 0 <= pb < len(pills)):
            return False
        ba, bb = pills[pa].get("bbox"), pills[pb].get("bbox")
        if not (ba and bb and bb[1] >= ba[3] - 3):
            return False
        if min(ba[2], bb[2]) - max(ba[0], bb[0]) > 0:
            return True
        # a pill wrapped at the right margin: no x-overlap, but the next line
        # closes the bracket this line opened ('[a phrase quoted from the task
        # | statement]', opus-5.5 p.98); distinct pills balance their own
        ta, tb = pills[pa].get("text", ""), pills[pb].get("text", "")
        return (bb[1] - ba[3] < 6 and ta.count("[") > ta.count("]")
                and tb.count("]") > tb.count("["))
    merged_ph = []
    for m in keep:
        if (merged_ph and not text[merged_ph[-1][2]:m[1]].strip()
                and _stacked(merged_ph[-1][3], m[3])):
            p = merged_ph[-1]
            merged_ph[-1] = ("placeholder", p[1], m[2], p[3])
        else:
            merged_ph.append(m)
    marks = [m for m in marks if m[0] != "placeholder"] + merged_ph
    # inline cream highlights wrap the same way (p.138 'imagine how | a
    # thoughtful senior…', D42): a highlight continuing on the next PDF line
    # arrives as a second strip — merge whitespace-gap, vertically-stacked
    # hl marks into one span. Same stacking guard as placeholders; code
    # marks never coalesce (the p.193 lesson).
    hls = sorted([m for m in marks if m[0] == "highlight"],
                 key=lambda m: (m[1], m[2]))
    merged_hl = []
    for m in hls:
        if (merged_hl and not text[merged_hl[-1][2]:m[1]].strip()
                and _stacked(merged_hl[-1][3], m[3])):
            p = merged_hl[-1]
            merged_hl[-1] = ("highlight", p[1], max(p[2], m[2]), p[3])
        else:
            merged_hl.append(m)
    marks = [m for m in marks if m[0] != "highlight"] + merged_hl
    # a placeholder pill that sits in a mono span got BOTH a code and a ph
    # mark; in a normal turn the code backticks render literally inside the
    # green pill ('`[…]`', p.118 user turn). The pill styling supersedes —
    # drop a code mark contained in a placeholder
    marks = [m for m in marks
             if not (m[0] == "code"
                     and any(p[0] == "placeholder" and p[1] <= m[1] and m[2] <= p[2]
                             for p in keep))]

    # emphasis over punctuation-only text ('**;**' after chips) is
    # meaningless — but filter AFTER merging, so a bold ':' that belongs to
    # an adjacent bold run joins it instead of dying ('[Bottom left:]')
    import re as _re
    merged = _merge_marks(marks, text)
    merged = [m for m in merged
              if not (m[0] in ("bold", "italic")
                      and not _re.search(r"\w", text[m[1]:m[2]])
                      # a sign the text is about keeps it ('.[⏎]', opus-4-6 p.122)
                      and not any(unicodedata.category(c) == "So" and c not in BULLETS
                              for c in text[m[1]:m[2]]))]
    return text, merged


_INVIS = str.maketrans("", "", "​‌‍﻿­ \t")


def _merge_marks(marks, text=""):
    """Drop bold/italic inside chip ranges FIRST (chips render as pills, not
    emphasis), then coalesce adjacent same-kind marks. Order matters: filtering
    after merging lets a bold bridge across a chip boundary and re-leak '**'
    into the label."""
    atomic = [m for m in marks if m[0] in ("chip", "fnref")]
    marks = [m for m in marks
             if not (m[0] in ("bold", "italic")
                     and any(c[1] <= m[1] and m[2] <= c[2] for c in atomic))]
    out = []
    for kind, a, b, data in sorted(marks, key=lambda m: (m[0], m[1])):
        # tolerance 2: span trailing-space trim + the line-join space leave a
        # 2-char gap at line wraps; without this, wrapped links/bolds fragment
        # ("Project|Glasswing" double anchors; "**…** **…**" split bolds).
        # WHITESPACE-ONLY gaps only: a plain-text ', ' between two mono spans
        # is content, not a wrap ('`chartjs/Chart.js`, `processing/p5.js`',
        # opus-5 p.193 — bridging it swallowed the serif comma into the code)
        gap = text[out[-1][2]:a] if (out and text) else ""
        if (out and out[-1][0] == kind and out[-1][3] == data
                and a <= out[-1][2] + 2 and not gap.strip()):
            out[-1][2] = max(out[-1][2], b)
        else:
            out.append([kind, a, b, data])
    return out
