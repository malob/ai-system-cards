# Experiment 34 — Claude Mythos Preview inspection sweep (2026-12-24)

**Question:** what does inspection find on a long card (245pp) with many merged-cell
tables, coloured cells and transcripts cut by page breaks?

**Method:** as experiment 32. Before the sweep the orchestrator read every table as text
and against its PDF page, and looked at all 52 tables, boxes and code blocks in the
browser; what turned up was fixed as classes. Then five page comparators over all 238
content pages (A–E) and one linter over the section files (F), against `rulebook.md`;
findings in `findings-round1/`. Layout audit at three widths (`dom-audit.json`, 0
problems).

**Result:** no majors: no wrong, missing or invented words or numbers. Minors confirmed
and fixed (D91): a full stop in code type (p.143), scored entries run together in two
cells (pp.168–169), typed indents lost in a poem (pp.217–218).

The tables read beforehand held the real defects, all with every gate passing: header
words in the wrong columns (p.168, 'Claude Sonnet' | 'Claude Haiku 4.5' | '4.6'), row
labels standing beside the wrong rows (pp.25, 188–189, 235). They are now read from the
PDF's own row and column spans (`generate/taggrid.py`).

**Left:** a tight return after a sentence end inside a turn (pp.209, 210) shows as a
paragraph, the archive's convention.

**Printed by the PDF and kept** (the findings marked source-faithful list about 60):
p.175's 91% and 83% look swapped against its chart; SWE-bench Multilingual is 297, 303
and 300 problems on pp.186 and 190; p.185 says Sonnet 4.5 where the table has 4.6; p.159
announces seven dimensions and lists six; captions on pp.97 and 99 name the opposite rate
to the one charted; p.104 says twenty transcripts, then 21; the chart on p.164 has a
tooltip caught in the picture; p.241's caption promises red highlights and has none.
