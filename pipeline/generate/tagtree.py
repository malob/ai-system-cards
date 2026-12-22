"""The PDF's own structure tree, read for the generator.

Google Docs exports a tagged PDF: Table → TR → TD → P / L → LI, each with its
text. That is the document's record of what the page geometry only implies —
which lines are one wrapped paragraph and which are two, where a blank line was
typed, which bullet a sub-bullet belongs to, and which row a page break cut.

Facts only: this module decides nothing about Markdown. A character keeps its
bold/italic flags; footnote-reference numerals, the page footer and footnote
bodies (tagged into the cell or list item that cites them) are left out, as
they are elsewhere in the pipeline.
"""

import re

import cardcfg

INVISIBLE = re.compile("[\u200b\u200c\u200d\u2060\ufeff\u00ad]")
BULLETS = "●•◦▪‣○■□"
SUPER, ITALIC, BOLD = 1, 2, 16

_PAGES: dict[int, list] = {}
_DOC = None


def _raw(pno: int) -> list:
    """The page's top-level structure blocks ([] for an untagged PDF)."""
    global _DOC
    if pno not in _PAGES:
        import pymupdf as fitz
        if _DOC is None:
            _DOC = fitz.open(cardcfg.CARD / "source.pdf")
        try:
            _PAGES[pno] = _DOC[pno - 1].get_text(
                "rawdict", flags=fitz.TEXTFLAGS_RAWDICT | fitz.TEXT_COLLECT_STRUCTURE
            ).get("blocks", [])
        except Exception:
            _PAGES[pno] = []
    return _PAGES[pno]


def _role(b: dict) -> str:
    return b.get("std") or b.get("raw") or ""


def _line(ln: dict) -> dict:
    """{bbox, chars: [(char, bold, italic)], soft} — `soft`: the line ends in
    U+200B, a typed soft return."""
    chars = []
    for sp in ln["spans"]:
        text = "".join(c["c"] for c in sp["chars"])
        flags = sp.get("flags", 0)
        if flags & SUPER and text.strip().isdigit():
            continue
        font = sp.get("font", "")
        bold = bool(flags & BOLD) or "Bold" in font
        italic = bool(flags & ITALIC) or "Italic" in font
        chars += [(c["c"], bold, italic) for c in sp["chars"]]
    text = "".join(c for c, _, _ in chars)
    return {"bbox": list(ln["bbox"]), "chars": chars,
            "soft": text.rstrip(" ").endswith("\u200b") and bool(INVISIBLE.sub("", text).strip())}


def _visible(line: dict) -> str:
    return INVISIBLE.sub("", "".join(c for c, _, _ in line["chars"])).strip()


def _lines(b: dict, skip=()) -> list:
    """Every text line under `b`, document order, not descending into the
    roles in `skip`. Spans of one visual line tagged separately (a link inside
    a paragraph) are one line."""
    out = []

    def walk(x):
        if x.get("type") == 0:
            for ln in x.get("lines", []):
                rec = _line(ln)
                if not rec["chars"]:
                    continue
                if out:
                    a, c = out[-1]["bbox"], rec["bbox"]
                    if (min(a[3], c[3]) - max(a[1], c[1]) > 0.6 * min(a[3] - a[1], c[3] - c[1])
                            and -2 <= c[0] - a[2] < 12):   # never across a column
                        out[-1] = {"bbox": [a[0], min(a[1], c[1]), c[2], max(a[3], c[3])],
                                   "chars": out[-1]["chars"] + rec["chars"], "soft": rec["soft"]}
                        continue
                out.append(rec)
            return
        for c in x.get("blocks", []) or []:
            if c.get("type") == 2 and _role(c) in skip:
                continue
            walk(c)
    walk(b)
    return out


def _keep(lines: list, bottom: float) -> list:
    """Drop footnote bodies and the footer (everything from `bottom` down)."""
    return [l for l in lines if l["bbox"][1] < bottom]


def _cell_blocks(b: dict, bottom: float, path=(), lv=0) -> list:
    """A cell's blocks in order: {"k": "p"|"li"|"blank", "id", "lv", "marker",
    "lines"}. `id` is the structure path, so the two halves of a paragraph cut
    by a page break carry the same one."""
    out = []
    for c in b.get("blocks", []) or []:
        if c.get("type") != 2:
            continue
        here = path + ((_role(c), c.get("index")),)
        if _role(c) == "L":
            for li in c.get("blocks", []) or []:
                if li.get("type") != 2:
                    continue
                lid = here + ((_role(li), li.get("index")),)
                own = [l for l in _keep(_lines(li, skip=("L",)), bottom) if _visible(l)]
                if own:
                    text = _visible(own[0])
                    m = re.match(rf"([{BULLETS}]|\d{{1,2}}\.|[a-z]\.|[ivx]+\.)", text)
                    out.append({"k": "li", "id": lid, "lv": lv, "lines": own,
                                "marker": m.group(1) if m else ""})
                # nested lists hang off LI or its LBody
                for sub in [li] + [x for x in li.get("blocks", []) or []
                                   if x.get("type") == 2 and _role(x) == "LBody"]:
                    if any(x.get("type") == 2 and _role(x) == "L"
                           for x in sub.get("blocks", []) or []):
                        out += [x for x in _cell_blocks(
                            {"blocks": [y for y in sub["blocks"]
                                        if y.get("type") == 2 and _role(y) == "L"]},
                            bottom, lid, lv + 1)]
            continue
        lines = _keep(_lines(c), bottom)
        seen = [l for l in lines if _visible(l)]
        if seen:
            # a bullet TYPED into an ordinary paragraph is a list item to a
            # reader (claude-fable-5-1 Table 7.4.1.C p.152 '• High-stakes …')
            typed = _visible(seen[0])[:1]
            out.append({"k": "li" if typed in BULLETS else "p", "id": here, "lv": lv,
                        "marker": typed if typed in BULLETS else "", "lines": seen})
        elif lines:
            out.append({"k": "blank", "id": here, "lv": lv, "marker": "", "lines": lines})
    return out


def cells(pno: int, bottom: float) -> list:
    """[{"key": (table, tr, cell), "tag", "page", "blocks"}] on one page."""
    out = []

    def walk(b, path):
        if b.get("type") != 2:
            return
        here = path + ((_role(b), b.get("index")),)
        if _role(b) == "Table":
            for tr in b.get("blocks", []) or []:
                if tr.get("type") != 2 or _role(tr) != "TR":
                    continue
                for cell in tr.get("blocks", []) or []:
                    if cell.get("type") == 2 and _role(cell) in ("TD", "TH"):
                        out.append({"key": (here, tr.get("index"), cell.get("index")),
                                    "tag": _role(cell), "page": pno,
                                    "blocks": _cell_blocks(cell, bottom)})
            return
        for c in b.get("blocks", []) or []:
            walk(c, here)
    for b in _raw(pno):
        walk(b, ())
    return out


def loose_lines(pno: int, bottom: float) -> list:
    """Text lines the export filed outside every table. When a page break cuts
    a paragraph, its remainder at the top of the next page is untagged, or
    lands in whatever tag comes next (risk-report-2026-08 p.114: under the
    heading that follows Table 3.10.A)."""
    out = []

    def walk(b):
        if b.get("type") == 0:
            out.extend(_lines({"blocks": [b]}))
        elif b.get("type") == 2 and _role(b) != "Table":
            for c in b.get("blocks", []) or []:
                walk(c)
    for b in _raw(pno):
        walk(b)
    return [l for l in _keep(out, bottom) if _visible(l)]


def _squash(text: str) -> str:
    return re.sub(r"\s+", "", INVISIBLE.sub("", text))


def _return_cut_lines(prev: list, cur: list, loose: list, region: list, heads: set) -> None:
    """Give a row cut by the page break its lines back, in place. The export
    leaves the cut paragraph's remainder untagged, or files it under the
    neighbouring cell of the same row (aird-risk-update-2026-12 Table 5.A
    p.30→31, both columns): each such line belongs to the column it sits in,
    continuing that cell's last block. `heads`: the texts of the header cells
    seen so far; the header row a table repeats on every page is untagged too."""
    if not prev:
        return
    table, tr = prev[-1]["key"][:2]
    row = [c for c in prev if c["key"][:2] == (table, tr)]
    n = len(row)
    edges: dict = {}
    for c in prev:
        same = [x for x in prev if x["key"][:2] == c["key"][:2]]
        if c["key"][0] != table or (len(same) != n and c not in row):
            continue
        xs = [l["bbox"][0] for b in c["blocks"] for l in b["lines"] if _visible(l)]
        if xs:
            ix = same.index(c)
            edges[ix] = min(edges.get(ix, 1e9), min(xs))
    if not edges:
        return
    column = lambda l: max((i for i, e in edges.items() if e <= l["bbox"][0] + 3),
                           key=lambda i: edges[i], default=None)
    cont = {c["key"]: c for c in cur if c["key"][:2] == (table, tr)}
    later = [l["bbox"][1] for c in cur if c["key"][:2] != (table, tr)
             for b in c["blocks"] for l in b["lines"]]
    middle = lambda l: (l["bbox"][1] + l["bbox"][3]) / 2
    stray = [l for l in loose if region[1] - 2 <= middle(l) < min(later + [region[3] + 1])]
    # lines filed under the wrong cell of the cut row
    for c in list(cont.values()):
        own = next((i for i, x in enumerate(row) if x["key"] == c["key"]), None)
        for b in list(c["blocks"]):
            if b["k"] == "blank" or own is None or own not in edges:
                continue
            away = [l for l in b["lines"] if column(l) not in (own, None)]
            if away:
                stray += away
                b["lines"] = [l for l in b["lines"] if l not in away]
                if not b["lines"]:
                    c["blocks"].remove(b)
    if not stray:
        return
    for i, host in enumerate(row):
        mine = sorted((l for l in stray if column(l) == i), key=lambda l: l["bbox"][1])
        for k in range(len(mine), 0, -1):
            if _squash("".join(_visible(l) for l in mine[:k])) in heads:
                mine = mine[k:]
                break
        if not mine:
            continue
        c = cont.get(host["key"])
        if c is None:
            c = {**host, "page": cur[0]["page"] if cur else None, "blocks": []}
            cont[host["key"]] = c
        last = next((b for b in reversed(host["blocks"]) if b["k"] != "blank"), None)
        groups = [[mine[0]]]
        for a, b in zip(mine, mine[1:]):
            gap = b["bbox"][1] - a["bbox"][3]
            if gap > 0.45 * (a["bbox"][3] - a["bbox"][1]) or _visible(b)[:1] in BULLETS:
                groups.append([])
            groups[-1].append(b)
        head = []
        for g, lines in enumerate(groups):
            bullet = _visible(lines[0])[:1] in BULLETS
            joins = g == 0 and last is not None and not bullet
            head.append({"k": last["k"] if joins else ("li" if bullet else "p"),
                         "id": last["id"] if joins else ("cut", i, g, mine[0]["bbox"][1]),
                         "lv": last["lv"] if joins else 0,
                         "marker": _visible(lines[0])[:1] if bullet else "", "lines": lines})
        c["blocks"] = head + c["blocks"]
    # the cut row opens the page, its cells in column order
    cur[:] = ([cont[x["key"]] for x in row if x["key"] in cont]
              + [c for c in cur if c["key"][:2] != (table, tr)])


def joined_cells(pages: list) -> list:
    """The logical cells of `pages` = [(page number, bottom, table region)]: a
    cell cut by page breaks is one entry whose blocks run on; a paragraph or
    list item cut mid-way is one block. Each line carries its page."""
    order, by_key, prev, heads = [], {}, [], set()
    for pno, bottom, region in pages:
        here = [{**c, "blocks": [dict(b) for b in c["blocks"]]} for c in cells(pno, bottom)]
        _return_cut_lines(prev, here, loose_lines(pno, bottom), region, heads)
        heads |= {_squash("".join(_visible(l) for b in c["blocks"] for l in b["lines"]))
                  for c in here if c["tag"] == "TH"} - {""}
        for c in here:
            blocks = [{**b, "lines": [{**l, "page": pno} for l in b["lines"]]}
                      for b in c["blocks"]]
            if c["key"] not in by_key:
                by_key[c["key"]] = {**c, "blocks": blocks}
                order.append(c["key"])
                continue
            host = by_key[c["key"]]["blocks"]
            if (host and blocks and host[-1]["id"] == blocks[0]["id"]
                    and host[-1]["k"] == blocks[0]["k"]):
                host[-1]["lines"] += blocks.pop(0)["lines"]
            host += blocks
        prev = here
    return [by_key[k] for k in order]


def list_items(pno: int, bottom: float) -> list:
    """[(item id, line bbox)] for every line a list item owns OUTSIDE tables,
    nested items owning their own lines."""
    out = []

    def walk(b, path, owner):
        if b.get("type") == 0:
            if owner is not None:
                out.extend((owner, list(ln["bbox"])) for ln in b.get("lines", [])
                           if ln["bbox"][1] < bottom
                           and INVISIBLE.sub("", "".join(c["c"] for sp in ln["spans"]
                                                         for c in sp["chars"])).strip())
            return
        if b.get("type") != 2 or _role(b) == "Table":
            return
        here = path + ((_role(b), b.get("index")),)
        for c in b.get("blocks", []) or []:
            walk(c, here, here if _role(b) == "LI" else owner)
    for b in _raw(pno):
        walk(b, (), None)
    return out
