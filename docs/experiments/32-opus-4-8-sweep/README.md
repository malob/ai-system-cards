# Experiment 32 — Claude Opus 4.8 inspection sweep (2026-12-23)

**Question:** what does inspection find on a long card (246pp) whose transcripts and
tables needed new classes?

**Method:** as experiment 31. Before the sweep the orchestrator read every table as text
and the transcripts of pp.33–42 against the PDF, and fixed what turned up. Then a
snapshot of the gated conversion; five page comparators over all 239 content pages (A–E)
and one linter over the fourteen section files (F), against `rulebook.md`; findings in
`findings-round1/`. The layout audit at three widths (`dom-audit.json`, 0 problems). After
the fixes, browser shots of all 43 tables, boxes and code blocks, read by the orchestrator.

**Result:** no wrong, missing or invented words or numbers. Three majors, each found by
two inspectors, all at page cuts: a paragraph joined to the one before it (pp.3→4), one
split in two (pp.39→40), and two joined inside a turn (pp.129→130). A fourth, on p.39:
the authors' note in a white box inside a turn read as the model's words. All four are
fixed as classes (D89), with three minors: a typed '2.' or '3.' after a turn label shown
as a list, a monospace word on p.78, a space on p.180.

Reading the tables beforehand found the one wrong-column defect, which every gate had
passed: Table 2.2.3.B's first row after the page break sat a column to the right.

**Left:** the twelve language rows of Table 8.15.1.B are not indented under
'Low-resource average' (the caption says so in words); four bulleted lines in p.129's
code box are flush left; the second chart on p.21 keeps a title the PDF crops off; two
question cells of the welfare table (pp.238, 243) have slightly wider gaps; the label-less
prompt on p.86 carries the assistant's accent colour, as on the sibling cards.

**Printed by the PDF and kept:** a stray footnote number 60 on p.226 (the note belongs to
p.227); 'Section 6.2.3' on p.175 linking to a private Google Doc; an underlined lowest
score in Table 4.4.2.A; a wrong figure number in Figure 7.4.3.C's caption; several missing
spaces and doubled stops.
