"""Answers printed side by side: two or more speech-coloured boxes that start
and end at the same height, next to each other, are the cells of one row
(claude-opus-4-7 pp.59-61, Transcript 4.2.A: Claude Opus 4.6's answer left,
Claude Opus 4.7's right, over three pages; its caption says 'left' and
'right'). A browser's print has no table tags to say so (D93).

They become one table row, a cell per box. Each cell is read to its end across
the pages; the first carries the page labels and the others the invisible
'<!-- cell p.N -->', as a row cut by a page break does (D89).
"""

import html
import re

import assemble
import norm
import serialize

PAGE_BOTTOM, PAGE_TOP = 670, 120


def _speech_columns(page: dict) -> list[tuple]:
    """Groups of (color, bbox), left to right."""
    return [g for g in assemble.side_by_side(page)
            if all(color in assemble.TURN_FILLS for color, _ in g)]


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


def _cell(parts: list[tuple], chips, first: bool) -> str:
    """`parts`: (page number, page facts, box) for each page of the column."""
    blocks = []            # [kind, html]
    prev = None
    for pno, page, box in parts:
        lines = [l for l in assemble._lines(page) if assemble._rect_contains(box, l["bbox"])
                 and norm.INVISIBLES.sub("", l["text"]).strip()]
        lines.sort(key=lambda l: l["bbox"][1])
        mark = "" if pno == parts[0][0] else f"<!-- {'' if first else 'cell '}p.{pno} -->"
        inset = min(l["bbox"][0] for l in lines) - box[0]
        seam, code = bool(mark), []
        for i, line in enumerate(lines):
            if assemble._box_role(line, page)[0] == "code":
                code.append(line)
                if i + 1 < len(lines) and assemble._box_role(lines[i + 1], page)[0] == "code":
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
                text = re.sub(r"^\s*[●•◦▪‣○■□-]\s*", "", text)
            height = line["bbox"][3] - line["bbox"][1]
            fits = prev is not None and _word_fits(prev, line, box[2] - inset)
            new = (prev is None or marker
                   or (fits if seam else line["bbox"][1] - prev["bbox"][3] > 0.55 * height))
            if new:
                blocks.append(["li" if marker else "p", mark + text])
            else:
                # a typed '- ' list: each of its lines is a return
                fits = fits or text.startswith("- ") and "<br>- " in blocks[-1][1]
                blocks[-1][1] += (" " + mark if seam or not fits else "<br>") + text
            mark, seam, prev = "", False, line
    out = []
    for kind, body in blocks:
        body = body.replace("</b> <b>", " ").replace("</i> <i>", " ")
        if kind == "li":
            if out and out[-1].endswith("</li></ul>"):
                out[-1] = out[-1][:-len("</ul>")] + f"<li>{body}</li></ul>"
            else:
                out.append(f"<ul><li>{body}</li></ul>")
        else:
            out.append(body if kind == "pre" else f"<p>{body}</p>")
    return "".join(out)


def column_tables(pages: list[dict], chips) -> dict[int, list[dict]]:
    """{page: [table]} in the shape tables.get_tables returns. A page the row
    runs on to gets the table's area with no HTML: its lines are spoken for."""
    found, open_row = {}, None
    rows = []
    for pno, page in enumerate(pages, 1):
        groups = _speech_columns(page)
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
