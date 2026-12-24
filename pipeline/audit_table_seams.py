"""Seam auditor for merged tables: flags paragraph-structure damage that the
text gates can't see (T1 excludes tables).

    python3 pipeline/audit_table_seams.py

Checks every <table> in sections:
- S1: bare text directly followed by a block <p> inside a cell (mixed
  flat/block — renders a spurious line break);
- S2: a paragraph boundary '</p><p>' where the next paragraph starts
  lowercase/'(' (suspicious mid-sentence break);
- S3: a cell's last paragraph ending without terminal punctuation while the
  NEXT ROW's same column starts lowercase (unmerged continuation row). On one
  page a next row that opens with its own label (in lower case, where the
  table writes nearly all of its labels so), or under a label spanning
  both rows, is a row of its own (claude-mythos-preview Table 5.7.1.A: every
  cell 'indifferent −0.61 …'); after a page break it is still flagged;
- S4: a row that does not fill its table's grid (colspans and rowspans
  counted): a cell split or dropped, which leaves every word in place and so
  is invisible to T1 (gemini-4-neon Table 5.1, p.45). 0 of the archive's 215
  tables on 2026-12-21.
"""
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cardcfg  # noqa: E402

SECTIONS = cardcfg.SECTIONS


def _span(attrs: str, name: str) -> int:
    m = re.search(rf'{name}="(\d+)"', attrs)
    return int(m.group(1)) if m else 1


def row_widths(table: str) -> list[int]:
    """Columns each row fills, counting cells spanning into it from above."""
    widths, open_spans = [], []
    for row in re.findall(r"<tr>.*?</tr>", table, re.S):
        width = len(open_spans)
        open_spans = [n - 1 for n in open_spans if n > 1]
        for attrs in re.findall(r"<t[hd]([^>]*)>", row):
            cols, rows_ = _span(attrs, "colspan"), _span(attrs, "rowspan")
            width += cols
            open_spans += [rows_ - 1] * cols if rows_ > 1 else []
        widths.append(width)
    return widths



def _label(row: str) -> str:
    first = re.search(r"<t[hd][^>]*>(.*?)</t[hd]>", row, re.S)
    return re.sub(r"<[^>]+>", "", first.group(1)).strip() if first else ""


def own_row(rows: list[str], ri: int, between: str) -> bool:
    """Whether row `ri` + 1 is plainly not row `ri` going on: no page break
    between them, and the row has a label of its own or shares a spanning one."""
    if re.search(r"<!--\s*p\.\d+\s*-->", between):
        return False
    labels = [_label(r) for r in rows]
    if re.match(r"[A-Z0-9]", labels[ri + 1]):
        return True
    # a table that writes its labels in lower case ('corrigibility' | 'hard
    # constraints', claude-opus-4-7 p.166)
    written = [x for x in labels[1:] if x]
    if labels[ri + 1] and sum(x[0].islower() for x in written) > 0.75 * len(written):
        return True
    lead = re.search(r"<t[hd]([^>]*)>", rows[ri])
    return bool(lead and _span(lead.group(1), "rowspan") > 1)


def main() -> int:
    flags = 0
    for f in sorted(SECTIONS.glob("*.md")):
        text = f.read_text()
        for tbl in re.findall(r"<table>.*?</table>", text, re.S):
            rows = re.findall(r"<tr>.*?</tr>", tbl, re.S)
            gaps = re.split(r"<tr>.*?</tr>", tbl, flags=re.S)
            grid = [re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, re.S) for r in rows]
            widths = row_widths(tbl)
            full = Counter(widths).most_common(1)[0][0] if widths else 0
            for ri, width in enumerate(widths):
                if width != full:
                    text_ = " | ".join(re.sub(r"<[^>]+>", "", c).strip() for c in grid[ri])
                    print(f"S4 {f.name} row{ri}: fills {width} of {full} columns: {text_[:90]!r}")
                    flags += 1
            for ri, cells in enumerate(grid):
                for ci, c in enumerate(cells):
                    if "<p>" in c and re.match(r"\s*[^<\s]", c):
                        print(f"S1 {f.name} row{ri}: flat+block mix: {re.sub(r'<[^>]+>', '¶', c)[:90]!r}")
                        flags += 1
                    for m in re.finditer(r"</p>\s*<p>\s*([a-z(‘’])", c):
                        ctx = re.sub(r"<[^>]+>", " ", c[max(0, m.start()-60):m.end()+60])
                        print(f"S2 {f.name} row{ri}c{ci}: mid-sentence <p> break: …{' '.join(ctx.split())}…")
                        flags += 1
                    last = re.sub(r"<[^>]+>", "", c).strip()
                    if (last and not re.search(r"[.!?:;…\"”')\]]$|^$", last)
                            and ri + 1 < len(grid) and ci < len(grid[ri + 1])
                            and not own_row(rows, ri, gaps[ri + 1])):
                        nxt = re.sub(r"<[^>]+>", "", grid[ri + 1][ci]).strip()
                        if nxt and re.match(r"[a-z(‘’]", nxt):
                            print(f"S3 {f.name} row{ri}c{ci}: unmerged continuation: …{last[-50:]!r} -> {nxt[:40]!r}")
                            flags += 1
    print(f"\n{flags} seam flag(s)")
    return 1 if flags else 0


if __name__ == "__main__":
    sys.exit(main())
