# Experiment 36 — Claude Opus 4.7 inspection sweep (2026-12-24)

**Question:** what does inspection find on the second Anthropic card printed from a
browser (232pp, Chrome; no outline, no table tags, no other edition to compare with)?

**Method:** as experiment 35. Before the sweep the orchestrator compared all 36 tables
with their PDF pages and looked at every table, box and code block in the browser. Then
five page comparators over all 225 content pages (A–E) and one linter over the section
files (F), against `rulebook.md`; findings in `findings-round1/`. Layout audit at three
widths (`dom-audit.json`, 0 problems).

**Result:** every table value, bold and underline matches. Looking at the rendered page
beforehand found the worst errors, each with every gate passing: two column headers over
the wrong columns (pp.215, 217), a header row set as data (p.191), and messages split in
two at a bold line of their own (pp.65, 163). The sweep then found, and D93 fixed: a
typed return lost on pp.17 and 195; a paragraph cut at pp.177–178 after a quoted word;
'[Hand-crafted' without its hyphen (p.36); the §9.3 code list without its indents
(pp.231–232); the authors' aside in its own box (p.36), a box title set as a speaker
(p.94), a space inside a path (p.35) and after a bracket (p.228).

**Left:** '1)' prints as '1.' (p.26, as on every card); `{transcript}` is a code block
where the PDF sets one line (p.173); code lines wrapped by a narrow box keep the wrap
(pp.37, 60, 231, as on every card); two bold '[...]' marks inside code are plain (p.96);
the low-resource languages of Table 8.12.1.B are not indented (p.215, as on Opus 4.8);
one list is set a little looser after a page cut (p.168).

**Printed by the PDF and kept** (the source-faithful findings list about 75): the stray
footnote mark 60 on p.211; '64.4%%' (p.210); 'Claud Opus 4.7' (p.212); p.83 swaps the two
rates its chart shows; p.88 calls 54.05% 'with thinking' where the table says 55.41%; the
consistency rating is 8.46 in the text (p.156) and 8.34 in the figure (p.157); p.177 names
Transcript 7.3.4.3.A for 7.3.4.3.B; pp.192 and 196 point to Appendix 8.3 and 8.2 for 9.3
and 9.2; p.175 leaves blanks where characters failed to print; section 8.13.2 is skipped.
