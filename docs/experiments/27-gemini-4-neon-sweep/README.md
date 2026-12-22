# Experiment 27 — Gemini 4 Neon inspection sweep (2026-12-22)

**Question:** does the third report in the gemini-4-argon template convert
faithfully on the settings of the second, and what can the gates not see?

**Method:** snapshot of the gated conversion (`pipeline/.cache/g4n-sweep1/`:
sections, per-page slices, served page); three page comparators (pp.3–26,
27–50, 51–74) and one linter over all seven sections, on `rulebook.md`. Then
the layout audit (experiment 23's `dom_audit.py`) and browser shots of all five
tables (experiment 19's `shoot.py`) against the page renders.

**Result:** 72 pages, 0 major. Seven minors: two fixed as classes, the rest
left or the PDF's own (D84). Findings are in `findings-round1/`. The one real
defect of this card, a label split into two cells (Table 5.1), was caught
before the sweep by an unrelated seam heuristic, not by the text gates; it is
why every row must now fill its table's grid (S4).

**Conclusion:** the template transfers. One round was enough: nothing major was
found, and both fixes were verified in the diff and in the browser.
