"""Page text as printed, whichever program wrote the PDF.

Google Docs exports a PDF in two ways. Its own renderer writes ordinary text.
Printing the document from a browser (producer 'Skia/PDF' with a browser as
creator; gemini-helium) brackets every text run in U+200B and drops the space
between two runs: 'Gemini' U+200B U+200B 'Helium', with the space left only as
a gap on the page. There the gap is the evidence, and it is unambiguous: 697
of gemini-helium's 704 bare run boundaries measure 0.16–0.39 em, and the other
seven, all footnote numerals, measure zero.

It also leaves off the space the ordinary renderer writes at the end of a
line, which is how the generator tells a wrap between words from one inside a
word ('out-of-' / 'model'); a line ending in anything but a hyphen or a slash
gets it back. A browser never hyphenates, so a letter's hyphen or slash there is
the author's own, and U+200B after it says so ('evaluation-' / 'awareness'). A list marker, a run of its own at the start of a line, keeps
the U+200B the ordinary renderer writes after it: that is the signature the
list builder and the ST gate count items by.

Every reader of page text goes through here, so a word boundary means the same
thing to the generator and to each gate. A PDF from the ordinary renderer is
passed through untouched.
"""

import re

import norm
import pymupdf as fitz

ZWSP = "\u200b"
GAP_EM = 0.1
HANG = 12       # pt from a list hyphen's left edge to its text; Google Docs hangs 18
BULLETS = "●•◦▪‣○■□"
_MARKER = re.compile(rf"[{BULLETS}-]|\d{{1,2}}[.)]|[a-z][.)]|(?:ii|iii|iv|vi{{1,3}}|ix|xi{{1,3}})[.)]")


def browser_print(doc) -> bool:
    """The PDF is a browser's print of a Google Doc."""
    meta = doc.metadata or {}
    return ("Mozilla/" in (meta.get("creator") or "")
            and (meta.get("producer") or "").startswith("Skia/PDF")
            and "Google Docs Renderer" not in (meta.get("producer") or ""))


def _union(boxes) -> tuple:
    return (min(b[0] for b in boxes), min(b[1] for b in boxes),
            max(b[2] for b in boxes), max(b[3] for b in boxes))


def printed_line(line: dict, hanging: bool = False) -> dict | None:
    """A rawdict line with its run brackets removed and the spaces between
    runs restored; None when nothing visible is on it. A restored space takes
    the width of its gap. `hanging`: the next line on the page is this lone
    hyphen's item text."""
    raw = [c for span in line["spans"] for c in span["chars"]]
    runs = [r for r in re.split(f"{ZWSP}+", "".join(c["c"] for c in raw)) if r.strip()]
    # a bullet glyph is a marker even on a line of its own; a lone '-' or
    # number can be a table value, so it needs its item's text beside it. A
    # hyphen typed before a bold run is a run of its own too, with no more than
    # a space after it: a list hangs its text an indent away (claude-opus-4-7
    # pp.65, 163)
    marker = (len(runs[0]) if runs and _MARKER.fullmatch(runs[0])
              and (len(runs) > 1 or runs[0] in BULLETS) else 0)
    if marker and runs[0] == "-" and not hanging:
        ink = [c for c in raw if c["c"] != ZWSP and not c["c"].isspace()]
        if ink[1]["bbox"][0] - ink[0]["bbox"][0] < HANG:
            marker = 0
    elif hanging and runs == ["-"]:
        marker = 1
    spans, prev = [], None      # prev: (char, its span, a bracket followed it)
    seen = 0
    for span in line["spans"]:
        chars = []
        for c in span["chars"]:
            if c["c"] == ZWSP:
                if prev:
                    prev = (prev[0], prev[1], True)
                continue
            if prev and prev[2] and not (prev[0]["c"].isspace() or c["c"].isspace()):
                a, b = prev[0]["bbox"], c["bbox"]
                if b[0] - a[2] > GAP_EM * prev[1]["size"]:
                    home = chars if chars else spans[-1]["chars"]
                    home.append({**prev[0], "c": " ", "bbox": (a[2], a[1], b[0], a[3])})
            chars.append(c)
            prev = (c, span, False)
            seen += 1
            if seen == marker:
                x1 = c["bbox"][2]
                chars.append({**c, "c": ZWSP, "bbox": (x1, c["bbox"][1], x1, c["bbox"][3])})
        if chars:
            spans.append({**span, "chars": chars})
    if not spans:
        return None
    last = spans[-1]["chars"][-1]
    x1 = last["bbox"][2]
    ink = "".join(c["c"] for s in spans for c in s["chars"])
    end = "" if last["c"].isspace() else ZWSP if norm.OPEN_WORD.search(ink) \
        else "" if last["c"] in "-\u2010/" else " "
    if end:
        spans[-1]["chars"].append({**last, "c": end, "bbox": (x1, last["bbox"][1], x1, last["bbox"][3])})
    for s in spans:
        s["bbox"] = _union([c["bbox"] for c in s["chars"]])
        s["text"] = "".join(c["c"] for c in s["chars"])
    return {**line, "spans": spans, "bbox": _union([s["bbox"] for s in spans])}


def _hangs(line: dict, after: dict | None) -> bool:
    """`after` prints on the same line, a list's 18pt indent further right."""
    return bool(after and abs(after["bbox"][1] - line["bbox"][1]) < 1
                and abs(after["bbox"][0] - line["bbox"][0] - 18) < 1.5)


def _printed(page) -> dict:
    raw = page.get_text("rawdict")
    blocks = []
    for block in raw["blocks"]:
        if block.get("type") == 0:
            rows = block["lines"]
            lines = [ln for ln in (printed_line(l, _hangs(l, after))
                                   for l, after in zip(rows, rows[1:] + [None])) if ln]
            if not lines:
                continue
            block = {**block, "lines": lines, "bbox": _union([ln["bbox"] for ln in lines])}
        blocks.append(block)
    return {**raw, "blocks": blocks}


def page_dict(page) -> dict:
    """`page.get_text("dict")`, with the text as printed."""
    return _printed(page) if browser_print(page.parent) else page.get_text("dict")


def clip_text(page, rect) -> str:
    """The text inside `rect`, one line per printed line."""
    if not browser_print(page.parent):
        return page.get_text(clip=rect)
    rect = fitz.Rect(rect)
    out = []
    for block in _printed(page)["blocks"]:
        for line in block.get("lines", []):
            text = "".join(
                c["c"] for s in line["spans"] for c in s["chars"]
                if rect.x0 <= (c["bbox"][0] + c["bbox"][2]) / 2 <= rect.x1
                and rect.y0 <= (c["bbox"][1] + c["bbox"][3]) / 2 <= rect.y1)
            if text.strip():
                out.append(text)
    return "\n".join(out)


def _contents_rows(page) -> tuple[float, bool]:
    """(bottom of the contents rows this page opens with, whether text
    follows them). A contents row is a printed line under a link that spans
    it, whose text ends with the number of the page the link goes to; an entry
    set on two lines has a link over each and the number on the second."""
    rows = []
    for link in page.get_links():
        if link["kind"] not in (fitz.LINK_GOTO, fitz.LINK_NAMED):
            continue
        rect = fitz.Rect(link["from"])
        number = re.search(r"\s(\d+)$", " " + norm.INVISIBLES.sub(
            "", clip_text(page, rect)).strip())
        rows.append((rect, bool(number) and int(number.group(1)) == link.get("page", -1) + 1))
    if not any(numbered for _, numbered in rows):
        return 0.0, True
    end, last, footer = 0.0, True, page.rect.height - 72
    for y0, y1, x0, x1 in sorted(
            (l["bbox"][1], l["bbox"][3], l["bbox"][0], l["bbox"][2])
            for b in page_dict(page)["blocks"] if b["type"] == 0 for l in b["lines"]
            if norm.INVISIBLES.sub("", "".join(s["text"] for s in l["spans"])).strip()):
        if y0 >= footer:
            break
        mid = (y0 + y1) / 2
        over = [numbered for r, numbered in rows
                if r.y0 <= mid <= r.y1 and r.x0 <= x0 + 2 and r.x1 >= x1 - 2]
        if not over:
            return end, True
        if any(over):
            end, last = max(end, y1), True
        else:   # an entry's first line of two, or a number that is a slip
            last = False
    return end, not last


def contents_tail(doc, index: int) -> float:
    """Where the contents end on a page the body text starts on too
    (claude-sonnet-4-6 p.7: the last 33 entries, then '1 Introduction'), else 0.
    The page before must be all contents, so a linked 'Section 12' that opens
    an ordinary page is never one."""
    if index < 1:
        return 0.0
    end, body = _contents_rows(doc[index])
    if not (end and body):
        return 0.0
    before, mixed = _contents_rows(doc[index - 1])
    return end if before and not mixed else 0.0
