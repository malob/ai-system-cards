"""Answers printed side by side: two or more speech-coloured boxes that start
and end at the same height, next to each other, are the cells of one row
(claude-opus-4-7 pp.59-61, Transcript 4.2.A: Claude Opus 4.6's answer left,
Claude Opus 4.7's right, over three pages; its caption says 'left' and
'right'). A browser's print has no table tags to say so (D93).

A table drawn as filled cells with no rules (claude-opus-4-6 pp.141-142) is
read the same way: its cells touch, row on row, under a dark header row.

The answers become one table row, a cell per box. Each cell is read to its end across
the pages; the first carries the page labels and the others the invisible
'<!-- cell p.N -->', as a row cut by a page break does (D89).
"""

import html
import re

import assemble
import norm
import serialize
import tables

PAGE_BOTTOM, PAGE_TOP = 670, 120


def _speech_columns(pno: int, page: dict, drawn: list) -> list[tuple]:
    """Groups of (color, bbox), left to right. Tinted cells of a table are the
    table's (claude-opus-4-6 pp.141-142)."""
    groups = [g for g in assemble.side_by_side(page)
              if all(color in assemble.TURN_FILLS or color in assemble.SUB_BOXES for color, _ in g)]
    held = [t["bbox"] for t in tables.get_tables(pno, page) + drawn] if groups else []
    return [g for g in groups if not any(assemble._overlaps(b, t) for _, b in g for t in held)]


def _continues(above: list[tuple], below: list[tuple]) -> bool:
    return (len(above) == len(below)
            and above[0][1][3] >= PAGE_BOTTOM and below[0][1][1] <= PAGE_TOP
            and all(a[0] == b[0] and abs(a[1][0] - b[1][0]) <= 2 and abs(a[1][2] - b[1][2]) <= 2
                    for a, b in zip(above, below)))


def _run_html(line: dict, page: dict, chips) -> str:
    """One printed line, its bold, italics and tinted placeholders kept."""
    out = serialize._pre_html({"lines": [line], "type": "turn"}, page, chips)
    return serialize._hyphen_join(out[len("<pre>"):-len("</pre>")])


def _word_fits(prev: dict, line: dict, right: float) -> bool:
    """The line's first word had room on the line above: a typed return."""
    text = norm.INVISIBLES.sub("", line["text"]).strip()
    width = (line["bbox"][2] - line["bbox"][0]) / max(1, len(text))
    return prev["bbox"][2] + width * (len(text.split(" ")[0]) + 1) <= right - 2


def _in_code(line: dict, page: dict, box) -> bool:
    """In a code box of its own, not just in a column whose tint a card also
    gives its code (claude-opus-4-6 pp.51-59)."""
    inner = {**page, "boxes": [b for b in page["boxes"] if tuple(b["bbox"]) != tuple(box)]}
    return assemble._box_role(line, inner)[0] == "code"


def _cell(parts: list[tuple], chips, first: bool) -> str:
    """`parts`: (page number, page facts, box) for each page of the column."""
    blocks = []            # [kind, html]
    prev = None
    for pno, page, box in parts:
        lines = [l for l in assemble._lines(page) if assemble._rect_contains(box, l["bbox"])
                 and norm.INVISIBLES.sub("", l["text"]).strip()]
        lines.sort(key=lambda l: l["bbox"][1])
        mark = "" if pno == parts[0][0] else f"<!-- {'' if first else 'cell '}p.{pno} -->"
        if not lines:           # a cell the PDF leaves empty
            continue
        inset = min(l["bbox"][0] for l in lines) - box[0]
        seam, code = bool(mark), []
        for i, line in enumerate(lines):
            if _in_code(line, page, box):
                code.append(line)
                if i + 1 < len(lines) and _in_code(lines[i + 1], page, box):
                    continue
                # the box's language label stands above its code
                label = (f"<small>{html.escape(code.pop(0)['text'].strip())}</small>\n"
                         if not code[0]["mono"] and len(code) > 1 else "")
                pre = serialize._pre_html({"lines": code, "type": "code"}, page, chips)
                # an empty line would end the table's HTML block
                pre = pre[len("<pre>"):-len("</pre>")].replace("\n\n", "\n<br>")
                blocks.append(["pre", f"{mark}<pre>{label}{norm.INVISIBLES.sub('', pre)}</pre>"])
                mark, prev, code = "", None, []
                continue
            marker = assemble.LIST_MARKER.match(line["text"].lstrip("\u200b"))
            text = _run_html(line, page, chips)
            if marker:
                text = re.sub(r"^((?:<\w+>)*)\s*[●•◦▪‣○■□-]\s*", r"\1", text)
            height = line["bbox"][3] - line["bbox"][1]
            fits = prev is not None and _word_fits(prev, line, box[2] - inset)
            # the next line of a list typed with '- ' is a return, even over the
            # page (claude-opus-4-6 pp.58→59)
            typed = seam and text.startswith("- ") and "<br>- " in (blocks or [["", ""]])[-1][1]
            new = (prev is None or marker
                   or (fits and not typed if seam else line["bbox"][1] - prev["bbox"][3] > 0.55 * height))
            if new:
                blocks.append(["li" if marker else "p", mark + text])
            else:
                # a typed '- ' list: each of its lines is a return
                fits = fits or text.startswith("- ") and (
                    "<br>- " in blocks[-1][1]
                    or re.sub(r"<[^>]+>", "", blocks[-1][1]).rstrip().endswith(":"))
                blocks[-1][1] += ("<br>" + mark if typed else " " + mark if seam or not fits else "<br>") + text
            mark, seam, prev = "", False, line
    out = []
    for kind, body in blocks:
        body = re.sub(r"<i><b>([^<]*)</i></b>", r"<i><b>\1</b></i>", body)
        for ends in ("</b></i> <i><b>", "</b> <b>", "</i> <i>",
                     '</span> <span class="ph">'):
            body = body.replace(ends, " ")
        if kind == "li":
            if out and out[-1].endswith("</li></ul>"):
                out[-1] = out[-1][:-len("</ul>")] + f"<li>{body}</li></ul>"
            else:
                out.append(f"<ul><li>{body}</li></ul>")
        else:
            out.append(body if kind == "pre" else f"<p>{body}</p>")
    return "".join(out)


def _filled_rows(page: dict) -> list[list[tuple]]:
    """Runs of rows of touching filled cells, [[(color, bbox), …], …] per run,
    each run at least two rows deep and the same width throughout."""
    cells = sorted({(f["color"], tuple(f["bbox"])) for f in page.get("fills", [])
                    if f["color"] != "#ffffff"}, key=lambda c: (c[1][1], c[1][0]))
    rows = []
    for color, b in cells:
        last = rows[-1][-1][1] if rows else None
        if last and abs(last[1] - b[1]) <= 1 and abs(last[3] - b[3]) <= 1 and abs(last[2] - b[0]) <= 1:
            rows[-1].append((color, b))
        else:
            rows.append([(color, b)])
    runs = []
    for row in rows:
        above = runs[-1][-1] if runs else None
        if (above and abs(above[0][1][3] - row[0][1][1]) <= 1
                and abs(above[0][1][0] - row[0][1][0]) <= 1
                and abs(above[-1][1][2] - row[-1][1][2]) <= 1):
            runs[-1].append(row)
        else:
            runs.append([row])
    return [run for run in runs if len(run) > 1 and max(map(len, run)) > 1]


def _only(page: dict, box) -> dict:
    """The page with just the words in `box`."""
    return {**page, "spans": [s for s in page["spans"] if assemble._rect_contains(box, s["bbox"])]}


def filled_tables(pages: list[dict], chips) -> dict[int, list[dict]]:
    """Tables drawn as filled cells, in a browser's print, that no table
    extractor holds. A row cut by the page break goes on under it with its
    first cell empty and its tint unchanged."""
    found, open_table = {}, None        # open_table: (last page, edges, rows, entry)
    for pno, page in enumerate(pages, 1):
        if not page.get("browser_print"):
            continue
        for run in _filled_rows(page):
            edges = [round(c[1][0]) for c in max(run, key=len)]
            top, bottom = run[0][0][1][1], run[-1][0][1][3]
            goes_on = (open_table and open_table[0] == pno - 1 and top <= PAGE_TOP
                       and open_table[1] == edges)
            headed = any(all(c in tables.HEADER_FILLS for c, _ in row) for row in run)
            box = [run[0][0][1][0], top, run[0][-1][1][2], bottom]
            if not (goes_on or headed) or any(
                    assemble._overlaps(box, t["bbox"]) for t in tables.get_tables(pno, page)):
                continue
            if goes_on:
                rows, entry = open_table[2], {"html": "", "bbox": box}
            else:
                rows = []
                entry = {"html": "", "bbox": box, "rows": rows}
            for k, row in enumerate(run):
                empty = not any(s["text"].strip("\u200b ") for s in _only(page, row[0][1])["spans"])
                if (k == 0 and goes_on and empty and len(rows[-1]) == len(row)
                        and rows[-1][0][0][0] == row[0][0]):
                    for cell, (color, b) in zip(rows[-1], row):
                        cell.append((color, pno, _only(page, b), b))
                else:
                    rows.append([[(color, pno, _only(page, b), b)] for color, b in row])
            found.setdefault(pno, []).append(entry)
            open_table = (pno, edges, rows, entry) if bottom >= PAGE_BOTTOM else None
    for entry in (e for es in found.values() for e in es if "rows" in e):
        rows, first_page = entry.pop("rows"), entry
        width = max(map(len, rows))
        out, at = [], None
        for row in rows:
            tag = "th" if row[0][0][0] in tables.HEADER_FILLS else "td"
            start = row[0][0][1]
            # the page label goes to the first column that has words on both pages
            label = next((c for c, cell in enumerate(row)
                          if all(any(s["text"].strip("\u200b ") for s in pg["spans"])
                                 for _, _, pg, _ in cell[1:])), 0)
            cells = [_cell([(p, pg, b) for _, p, pg, b in cell], chips, first=c == label)
                     for c, cell in enumerate(row)]
            if at is not None and start != at:
                cells[0] = f"<!-- p.{start} -->" + cells[0]
            at = row[0][-1][1]
            span = f' colspan="{width}"' if len(row) == 1 < width else ""
            out.append("<tr>" + "".join(f"<{tag}{span}>{c}</{tag}>" for c in cells) + "</tr>")
        first_page["html"] = "<table><tbody>" + "".join(out) + "</tbody></table>"
    return found


def column_tables(pages: list[dict], chips) -> dict[int, list[dict]]:
    """{page: [table]} in the shape tables.get_tables returns. A page the row
    runs on to gets the table's area with no HTML: its lines are spoken for."""
    found, open_row = filled_tables(pages, chips), None
    rows = []
    for pno, page in enumerate(pages, 1):
        groups = _speech_columns(pno, page, found.get(pno, []))
        for k, group in enumerate(groups):
            if k == 0 and open_row and open_row[-1][0] == pno - 1 \
                    and _continues(open_row[-1][1], group):
                open_row.append((pno, group))
            else:
                open_row = [(pno, group)]
                rows.append(open_row)
    for row in rows:
        cells = [_cell([(pno, pages[pno - 1], group[c][1]) for pno, group in row],
                       chips, first=c == 0) for c in range(len(row[0][1]))]
        table = ("<table><tbody><tr>" + "".join(f"<td>{c}</td>" for c in cells)
                 + "</tr></tbody></table>")
        for i, (pno, group) in enumerate(row):
            boxes = [b for _, b in group]
            found.setdefault(pno, []).append({
                "html": "" if i else table,
                "bbox": [boxes[0][0], boxes[0][1], boxes[-1][2], boxes[0][3]]})
    return found
