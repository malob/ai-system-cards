"""The table grid the PDF's structure tree records: which cells span rows and
columns, and which column each cell sits in.

Google Docs tags a table's cells with RowSpan / ColSpan. That settles what the
drawing leaves open: a white label cell merged over the row below it, two
header rows sharing one corner, a row label over two columns on one page of a
table and split on the next (claude-mythos-preview pp.25, 168, 188-189, 235).

Only the SHAPE comes from here. The cells keep the text, links and emphasis the
table already has, and a table whose text the tagged cells do not account for,
cell by cell, is left as it is.
"""

import html as _html
import re

import cardcfg

_DOC = None
_GRIDS: dict[int, dict | None] = {}


def _squash(text: str) -> str:
    text = re.sub(r"[\s\u200b\u200c\u200d\u2060\ufeff\u00ad]+", "", text)
    text = re.sub(r"[\u2010-\u2015\u2212]", "-", text)
    return text.translate(str.maketrans("‘’“”", "''\"\""))


def _visible(cell_html: str) -> str:
    cell_html = re.sub(r"<!--.*?-->|\[\^\w+\]", "", cell_html)
    return _squash(_html.unescape(re.sub(r"<[^>]+>", "", cell_html)))


def _kids(xref: int) -> list[int]:
    """Structure children by K position (0 for marked content)."""
    kind, val = _DOC.xref_get_key(xref, "K")
    if kind == "xref":
        return [int(val.split()[0])]
    if kind != "array":
        return []
    out = []
    for m in re.finditer(r"(\d+) 0 R|<<.*?>>|(\d+)", val):
        out.append(int(m.group(1)) if m.group(1) else 0)
    return out


def _role(xref: int) -> str:
    return _DOC.xref_get_key(xref, "S")[1].lstrip("/") if xref else ""


def document_grid(index: int) -> dict | None:
    """{(TR, cell): (column, rowspan, colspan)} of the document's child
    `index` when it is a Table whose rows all fill the same number of columns,
    else None. Keys are positions in the structure tree, as MuPDF reports."""
    global _DOC
    if index in _GRIDS:
        return _GRIDS[index]
    if _DOC is None:
        import pymupdf
        _DOC = pymupdf.open(cardcfg.CARD / "source.pdf")
    _GRIDS[index] = None
    kind, root = _DOC.xref_get_key(_DOC.pdf_catalog(), "StructTreeRoot")
    if kind != "xref":
        return None
    top = _kids(int(root.split()[0]))
    if len(top) != 1 or _role(top[0]) != "Document":
        return None
    blocks = _kids(top[0])
    if index >= len(blocks) or _role(blocks[index]) != "Table":
        return None
    trs = _kids(blocks[index])
    if not trs or any(_role(t) != "TR" for t in trs):
        return None
    grid, taken, widths = {}, {}, set()
    for ri, tr in enumerate(trs):
        col = 0
        for ci, cell in enumerate(_kids(tr)):
            if _role(cell) not in ("TD", "TH"):
                return None
            attrs = _DOC.xref_get_key(cell, "A")[1]
            rs, cs = (int(m.group(1)) if (m := re.search(rf"/{k} (\d+)", attrs)) else 1
                      for k in ("RowSpan", "ColSpan"))
            while (ri, col) in taken:
                col += 1
            grid[(ri, ci)] = (col, rs, cs)
            for dr in range(rs):
                for dc in range(cs):
                    if (ri + dr, col + dc) in taken:
                        return None
                    taken[(ri + dr, col + dc)] = True
            col += cs
        widths.add(sum(1 for r, _ in taken if r == ri))
    if len(widths) != 1 or max(r for r, _ in taken) >= len(trs):
        return None
    _GRIDS[index] = grid
    return grid


def _shape(rows: list) -> list:
    """[(row, column, rowspan, colspan)] of parsed HTML rows."""
    out, taken = [], set()
    for ri, row in enumerate(rows):
        col = 0
        for _, attrs, _ in row:
            rs, cs = (int(m.group(1)) if (m := re.search(rf'{k}="(\d+)"', attrs)) else 1
                      for k in ("rowspan", "colspan"))
            while (ri, col) in taken:
                col += 1
            out.append((ri, col, rs, cs))
            taken |= {(ri + r, col + c) for r in range(rs) for c in range(cs)}
            col += cs
    return out


def _width(rows: list) -> int:
    return max((col + cs for _, col, _, cs in _shape(rows)), default=0)


def regrid(html: str, table: dict, bbox: list | None = None) -> str:
    """`html` in the shape the tags record. `table` is the page's tagged table
    (oracle `tags`: rows of cells with their lines). Rows above the first
    tagged one (a header the export prints again on each page, untagged) are
    kept, and so is a label's empty lead cell on each row it goes on covering
    after a page break (the stitch extends the label over those). Lines tagged
    into a cell but printed outside `bbox` are a neighbour's. Returns `html`
    itself unless every cell's text is accounted for."""
    def inside(line):
        return bbox is None or bbox[1] - 3 <= (line[1] + line[3]) / 2 <= bbox[3] + 3

    grid = document_grid(table["table"])
    rows = [r for r in table["rows"] if r["cells"]]
    if not grid or not rows:
        return html
    srcs = re.findall(r"<tr>.*?</tr>", html, re.S)
    parsed = [re.findall(r"<(t[hd])([^>]*)>(.*?)</t[hd]>", r, re.S) for r in srcs]
    extra = len(parsed) - len(rows)
    if extra < 0:
        return html
    head, body = parsed[:extra], parsed[extra:]
    text = {(r["tr"], c["index"]): _squash("".join(l[4] for pa in c["paras"]
                                              for l in pa["lines"] if inside(l)))
            for r in rows for c in r["cells"]}
    trs = [r["tr"] for r in rows]
    if trs != list(range(trs[0], trs[-1] + 1)):
        return html
    # the header printed again on this page is filed into a cell of the last row
    again = "".join(_visible(c) for row in head for _, _, c in row)
    first = trs[0]
    want = []      # (row, column, rowspan, colspan, key) on this page
    for (tr, ci), (col, rs, cs) in grid.items():
        top, end = max(tr, first), min(tr + rs, trs[-1] + 1)
        if tr >= first:
            want.append((top - first, col, end - top, cs, (tr, ci)))
        else:
            want += [(r - first, col, 1, cs, None) for r in range(top, end)]
    want.sort(key=lambda w: w[:2])
    filled = {w[1] + k for w in want if w[4] is None or text.get(w[4]) for k in range(w[3])}
    if len(filled) < max(w[1] + w[3] for w in want) and _width(body) == len(filled):
        return html      # an empty column that only spaces two boxes apart
    loose = [[(tag, c) for tag, _, c in row if _visible(c)] for row in body]
    placed = {}
    for exact in (True, False):
        for w in want:
            row, key = w[0], w[4]
            said = text.get(key, "") if key else ""
            if again and said.endswith(again) and said != again:
                said = said[: -len(again)]
            if not said or w in placed:
                continue
            for tag, c in loose[row]:
                if _visible(c) == said:
                    placed[w] = (tag, c)
                    loose[row].remove((tag, c))
                    break
            else:
                if exact:
                    continue
                # one cell's words split over several (a wrapped header, a
                # label over the rows it spans)
                bits = [(r, p) for r in range(row, row + w[2]) for p in loose[r]]
                bits = [b for b in bits if _visible(b[1][1]) in said]
                if "".join(_visible(p[1]) for _, p in bits) != said:
                    return html
                placed[w] = (bits[0][1][0], " ".join(p[1].strip() for _, p in bits))
                for r, p in bits:
                    loose[r].remove(p)
    if any(loose):
        return html
    if ([w[:4] for w in want] == _shape(body)
            and [_visible(placed[w][1]) if w in placed else "" for w in want]
            == [_visible(c) for row in body for _, _, c in row]):
        return html
    out = []
    for ri, row in enumerate(body):
        tags = {t for t, _, _ in row}
        blank = tags.pop() if len(tags) == 1 else "td"
        cells = []
        for w in want:
            if w[0] != ri:
                continue
            tag, content = placed.get(w, (blank, ""))
            attrs = (f' colspan="{w[3]}"' if w[3] > 1 else "") + (f' rowspan="{w[2]}"' if w[2] > 1 else "")
            cells.append(f"<{tag}{attrs}>{content}</{tag}>")
        out.append("<tr>" + "".join(cells) + "</tr>")
    for src, new in zip(srcs[extra:], out):
        html = html.replace(src, new, 1)
    return html
