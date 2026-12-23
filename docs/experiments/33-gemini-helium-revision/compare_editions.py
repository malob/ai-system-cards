"""Compare two editions of one PDF page by page: text, type style, line moves, links
and images. Spaces and U+200B are ignored, so a browser's print compares with
a Google Docs export.

    uv run --with pymupdf==1.28.2 python compare_editions.py OLD.pdf NEW.pdf
"""
import collections
import hashlib
import sys

import pymupdf

SKIP = "\u200b \xa0"


def chars(page):
    out = []
    for b in page.get_text("rawdict")["blocks"]:
        for line in b.get("lines", []):
            for s in line["spans"]:
                font = s["font"]
                style = ("Bold" in font, "Ital" in font, round(s["size"], 1), s["color"])
                out += [(c["c"], style, c["origin"][1]) for c in s["chars"] if c["c"].strip(SKIP)]
    return out


def links(page):
    return collections.Counter(l.get("uri") or l.get("nameddest") or "" for l in page.get_links())


def images(doc, page):
    out = []
    for im in page.get_images(full=True):
        pix = pymupdf.Pixmap(doc, im[0])
        out.append(hashlib.sha1(pix.samples).hexdigest()[:12])
    return sorted(out)


def main(old, new):
    a, b = pymupdf.open(old), pymupdf.open(new)
    print(f"pages {a.page_count} -> {b.page_count}")
    for i in range(min(a.page_count, b.page_count)):
        x, y = chars(a[i]), chars(b[i])
        notes = []
        if [c[0] for c in x] != [c[0] for c in y]:
            notes.append("TEXT")
        else:
            style = sum(p[1] != q[1] for p, q in zip(x, y))
            moved = sum(abs(p[2] - q[2]) > 4 for p, q in zip(x, y))
            notes += [f"style {style}"] * bool(style) + [f"rewrapped {moved}"] * bool(moved)
        gone, come = links(a[i]) - links(b[i]), links(b[i]) - links(a[i])
        if gone or come:
            notes.append(f"links -{list(gone)} +{list(come)}")
        if images(a, a[i]) != images(b, b[i]):
            notes.append("IMAGE")
        if notes:
            print(f"p.{i + 1}: " + "; ".join(notes))


if __name__ == "__main__":
    main(*sys.argv[1:3])
