# Risk-document batch — open items found during setup (D79)

Running list of defects found while bringing the five risk documents to a
clean gate, before the inspection sweeps. Each is fixed as a class or left
here with the reason.

| Card | Page | Item | Status |
| --- | --- | --- | --- |
| sabotage-risk-report-claude-opus-4-6 | 10–11 | Footnote 1 holds a lead paragraph, an indented “Core Prompt” block, numbered points and ● lists; `_fn_def` flattens it, so “2. Power-seeking…” runs into the last bullet. Needs paragraph structure inside footnote definitions (shared with risk-report-2026-02 fn 26, pp.65–66). | open |
| sabotage-risk-report-claude-opus-4-6 | 31–32 | Table 6.A’s last row is cut by the page break; stitched as printed, accepted exact T1 seam finding. | accepted |
| alignment-risk-update-claude-mythos-preview | 45–46 | Table 6.A’s cut row stitched as printed (no T1 major after the chip-order fix). | fixed |
| risk-report-2026-02 | 2 | “Change log” is set in the 14pt heading face but the PDF never bookmarks it; with `heading_source: outline` it renders as a plain paragraph. Owner judgment call: keep as paragraph (source structure) or ask for a heading. | owner |
| risk-report-2026-02 | 21–24 | Bullets quoted from the Opus 4.6 System Card sit at the level-2 list column; the lone #e2decf left rule now quotes them (same passage in sabotage-risk-report-claude-opus-4-6 pp.12–13). | fixed |
| risk-report-2026-02 | 64, 102 | Footnote refs inside headings (CB²⁴, redacted⁴⁵) were glued into heading text and anchors. | fixed |
| risk-report-2026-02 | 65–66 | Footnote 26 (multi-paragraph quotation) reads as one paragraph; RF1 now pairs it. Paragraph structure inside notes shares the open footnote class above. | open |
