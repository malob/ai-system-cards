# Risk-batch round 2 — fix verification (risk-sweep2)

Same task and rules as `rulebook.md` (read it first: inputs, DO-NOT-FLAG,
severity, output schema). Differences:

- Inputs are the round-2 SNAPSHOT: `pipeline/.cache/risk-sweep2/<slug>/`
  (`slices/`, `sections/`, `served.html`), rebuilt after the round-1 fixes.
  Findings files go to `pipeline/.cache/risk-sweep2/findings-<you>.jsonl`.
- Your pages are either FIX pages (round 1 found a defect there; confirm the
  fix in the served HTML and look for anything the fix broke) or SAMPLE
  pages (clean in round 1; a regression check). Your task lists which.
- Add `"fix_confirmed": true|false` to each fix page's line, and say in
  `desc` what you checked.

Round-1 fixes to confirm (see `README.md`):

| card | pages | what should now be true |
| --- | --- | --- |
| risk-report-2026-02 | 11, 53 | no blank line inside 'We discuss Claude Opus 4.6…', '…Claude Opus 4.6, our most capable model.', '5⨉ the RL episodes', '5⨉ compute' |
| risk-report-2026-02 | 104–105 | 'General-purpose' and 'national-security-relevant' whole |
| risk-report-2026-02 | 19–20, 65–66, 88 | footnotes 4, 26, 39 keep their paragraphs and lists (fn 39: two lead-ins, two separate lists) |
| risk-report-2026-02 | 68 | 'Claude Sonnet 4 / Legacy model / ASL-2' is a body row |
| risk-report-2026-02 | 44 | the Pathway 4 chip line is its own paragraph |
| alignment-risk-update-claude-mythos-preview | 46 | 'Self-exfiltration' whole |
| sabotage-risk-report-claude-opus-4-6 | 10–11, 36 | footnote 1 keeps its structure; the p.36 chip line is its own paragraph |
| alignment-risk-update-2026-12 | 8–9 | the 'a.' sub-item and the i./ii./iii. sub-list are ordered lists without a literal marker |
| aird-risk-update-2026-12 | 25–30, 43–49 | §4 and §6.3 roadmap tables are each ONE table with stitched cut rows; bold sub-heads ('Security subgoal', 'Alignment subgoal', 'Security team subgoal' with its bold goal sentence, 'Alignment team subgoal') |

KNOWN and recorded, do not re-flag (README 'Recorded, not fixed'): list-item
continuation paragraphs rendered after the list; Feb pp.83–84 in-cell line
breaks; aird links 'Updated' p.25, 'Constitution' p.47, second 'bug bounty'
p.49; aird Table 5.A literal '●' and p.45 '○' sub-items; heading inline
emphasis; page markers of cut rows at the next row's start; `<p>` in
stitched cells; Feb p.70 email autolink; bold ';' after 'ordinary usage'.
