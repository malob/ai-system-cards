# Experiment 37 — Claude Opus 4.6 inspection sweep (2026-12-24)

**Question:** what does inspection find on the third Anthropic card printed from a browser
(213pp, Chrome; no outline, no table tags), which has an earlier Google Docs export online?

**Method:** as experiment 36. Before the sweep the words were compared with the February 6
export (nothing lost or invented outside the passages its changelog names), and every
table, box and code block was looked at in the browser. Then five page comparators over
all 207 content pages (A–E) and one linter over the section files (F), against
`rulebook.md`; findings in `findings-round1/`. Layout audit at three widths
(`dom-audit.json`, 0 problems).

**Result:** every table value, bold and underline matches. Looking at the rendered page
beforehand again found the worst errors, each with every gate passing: 'τ' and '²-bench'
in two columns (p.18), a table cut in two at a page break with its first header row set
as data (pp.30–31), a table's last six rows printed as prose (p.198) and a monospace box
cut out of its message (pp.128–129). The sweep then found, and D94 fixed: two labelled
boxes merged into one message (p.122), a quotation set as prose (p.72), an item cut in two
by the page break (pp.121–122; one paragraph in the February export's tags), '---' drawn
as a rule (p.63), '[…]' set off as a paragraph (p.65), '.[⏎]' without its bold (p.122), an
invisible mark in the blocklist (p.213), and two charts duller than the PDF (pp.28, 75).

**Left:** code lines wrapped by a narrow box keep the wrap (pp.33, 213, as on every card);
typed '1.' names are a numbered list (p.63); a page label stands after a code box, not in it
(p.129); '8.3.' has no number colour, for its full stop (p.182); 'C' stands outside the
'laude.ai' link, as in the PDF's link area (p.71); invisible marks after '1.' and '2.' in a
code box (p.130, as on Opus 4.8).

**Printed by the PDF and kept** (the source-faithful findings list about 65): the Chinese
question and answers of Table 6.3.10.B are missing from the PDF (pp.141–142; the February
export has them); text and charts disagree on scores (pp.36–37, 173–175, 180, 190–191) and
on the number of CTF challenges (pp.198–202); '53.1.%' and '1.4 pp' for 1.2 (p.45); the
caption of Table 6.2.3.2.A compares Opus 4.6 with itself (p.101); 'five major metrics',
six listed (p.115); '[model]' (p.147) and 'Figure 6.Y.3' (p.152) left from a draft; the
text names Chinese where the figure shows Hindi (pp.126–127); a 'Section 2.4' link opens a
Google Docs draft (p.187).
