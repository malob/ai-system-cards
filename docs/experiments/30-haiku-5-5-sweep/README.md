# Experiment 30 — Claude Haiku 5.5 inspection sweep, run in the cloud (2026-12-22)

**Question:** does the inspection stack find what is left on an ordinary
Anthropic card, and does all of it work in a Claude Code cloud container?

**Method:** as experiment 23. A snapshot of the gated conversion
(`pipeline/.cache/h55-sweep1/`); four page comparators over all 139 content
pages, each with the PDF render, the Markdown and the served page, and one
linter over the ten section files (`rulebook.md`, `findings-round1/`; A–D are
the comparators, E the linter). The layout audit at three widths
(`dom-audit.json`). Browser shots of every table and box (21) beside their PDF
pages; the orchestrator compared the 20 tables and boxes, and the p.140
blocklist was covered by its page comparator.

**Result:** no wrong, missing or invented words or numbers. Two majors, both
the same class: a paragraph run into the one above it (pp.93, 134), because
the PDF leaves no space between them. One figure split in two by the note for
a skipped image (p.73). All fixed as classes (D87) and rechecked: the two
paragraphs in the regenerated text, the figure in a browser shot. Left as they
are: a bold full stop (p.118), two joined header lines (pp.51, 53), a chart
image shown with an axis title the PDF crops (p.132), and two blocklist entries
that break where the PDF wraps them (p.141).

There was no second round. Outside those fixes the regenerated text is
identical to what the inspectors read.

**Before the sweep** the scores in Table 8.1.A stood a column off with every
gate green. Reading each table against its page found it; no gate compares
columns.

**In the cloud:** everything ran. The differences are in D87.
