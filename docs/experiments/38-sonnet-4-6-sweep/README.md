# Experiment 38 — Claude Sonnet 4.6 inspection sweep (2026-12-24)

**Question:** what does inspection find on the fourth Anthropic card printed from a browser
(135pp, Chrome; no outline, no table tags), which has an earlier Google Docs export online?

**Method:** as experiment 37. Before the sweep the words and headings were compared with the
earlier export (nothing lost or invented outside the BrowseComp numbers its changelog names),
and every table, box and code block was looked at in the browser. Then four page comparators
over all 131 content pages (A–D) and one linter over the section files (F), against
`rulebook.md`; findings in `findings-round1/`. Layout audit at three widths
(`dom-audit.json`, 0 problems; Opus 4.7, which links to p.19, also 0).

**Result:** every table value, bold and underline matches. Looking at the rendered page
beforehand again found the worst errors, each with every gate passing: headers and values in
the wrong cells of four tables (pp.29, 30, 41, 43). The sweep then found, and D95 fixed: two
paragraphs cut by a page break (pp.92–93, 104–105), two quotations set outside their bullet
(p.84) and a code word in a footnote (p.91).

**Left:** the twelve low-resource languages of Table 2.19.1.A stand flush, where the PDF
indents them (p.42, as on Opus 4.7 and 4.8); code lines wrapped by a narrow box keep the wrap
(p.135, as on every card); double spaces print as one, as browsers do.

**Printed by the PDF and kept** (the source-faithful findings list about 100): Table 2.16.B
has '97.9 (max)' where 'GraphWalks Parents 1M' belongs, and the score beside it is wrong
(p.30); the numbers of CTF challenges in the text and the figures disagree (pp.121–124);
'below previously released models in all evaluations' (pp.13, 105), which p.109 contradicts;
77.4% in the text and 79.4% in the chart (pp.36–37); 25 trials in a footnote, 10 in the text
(pp.15–16); 'Sonnet Opus 4.6' (p.13); 'Fig. 2.22.3.A' and 'Section 8.2', which do not exist
(p.49); 'In the dual-use and benign requests. However' (p.97).
