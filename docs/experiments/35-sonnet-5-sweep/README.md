# Experiment 35 — Claude Sonnet 5 inspection sweep (2026-12-24)

**Question:** what does inspection find on an Anthropic card printed from a browser
(146pp, Chrome; no outline, no table tags)?

**Method:** as experiment 34. Before the sweep the orchestrator compared all 20 tables
with their PDF pages, looked at every table, box and code block in the browser, and
compared the whole text with the first print of June 30, a Google Docs export of the same
document (`9e6a1044…`, 145pp): 149 of 149 headings and levels agree, and so does every
word and space but the footnote numbers the revision moved. Then five page comparators
over all 141 content pages (A–E) and one linter over the section files (F), against
`rulebook.md`; findings in `findings-round1/`. Layout audit at three widths
(`dom-audit.json`, 0 problems).

**Result:** one major, found by two inspectors and fixed (D92): the Figure 8.7.A caption
(p.121) was cut after its first line, where a 9pt bold lead stands over a 10pt body. The
tables read beforehand held one more, with every gate passing: the Claude Mythos 5 row of
Table 4.2.B (p.42) had its words in the wrong cells. An inspector also saw that a link to
an earlier Mythos Preview print did not open the archive's page; 35 links in ten
documents had that gap (D92).

**Left:** a stray bold full stop (pp.3, 106, 124) prints regular; p.25's 'Similarly, we did
not compile AECI' starts a line in the PDF and runs on here, since neither print shows a
typed return; the pale highlight on 'system card' (p.69) is not drawn.

**Printed by the PDF and kept** (the source-faithful findings list about 50): p.72 leaves a
blank where the first print has '随', the character its transcript is about; the Figure
6.5.2.A caption (p.90) describes an honesty rate under a chart of the lying rate; a garbled
sentence runs over pp.91–92; p.118 gives Sonnet 4.6 49% on CursorBench where the chart
tops out at 48.2%; p.133 names 'Mythos' among models its chart does not show; the caption on
p.17 announces three evaluations over a chart of one.
