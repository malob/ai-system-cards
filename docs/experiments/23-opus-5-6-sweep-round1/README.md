# Experiment 23 — claude-opus-5-6 inspection sweep (2026-12-21)

**Question:** after the automated gate converged at 0 unsuppressed majors on
the ninth card (anthropic/claude-opus-5-6 — Claude Opus 5.6 & Claude Sonnet
5.6, 276pp, same Google Docs export family, D78), what does the layer-2 agent
inspection find that the gates cannot see?

**Method:** the experiment-21 design, re-rulebooked for this card
(`rulebook.md`): 8 triple-pane comparators over all 269 content pages (PDF
render vs md slice vs served production HTML, zoom crops for dense
constructs) + 3 markdown-smell linters over the 13 section files, reading a
SNAPSHOT (`pipeline/.cache/o56-sweep1/`). Findings are copied into
`findings-round1/` (the cache is gitignored). New here: `dom_audit.py`, the
experiment-19 DOM layout audit as a re-runnable Playwright script (it had
lived only as browser-pane JavaScript), and `hunks.py` taking several PDF
clips per hunk so a page seam shows both pages.

**Context going in:** gate at 0 unsuppressed majors (1 exact p.219 repeated-
header acceptance), T1 6 / TB2 1 typed minors; L2 130/130; P2/F3 269/175;
RF1 12/12; fast release gate green with nine cards. Eight classes had
already been fixed from the first gate and a construct review (D78): the
minus-sign fold, majority row anchoring, stars inside emphasis, the caption
lead bracket, backtick code fences, flowing cut rows, ordered in-cell lists,
code lines inside boxes.

## Round 1 result

11 agents, 282 units (269 pages + 13 files), 262 clean. Majors collapse to
five classes, none visible to the gates:

| class | pages | root cause → fix |
| --- | --- | --- |
| a nearly all-bold table lost its bold | 81 | every score in Table 4.4.3.A ties at best, so bold share 0.935 tripped the 'table set entirely in bold' suppression → any regular-weight body text (Haiku's '0.33% (± 0.46%)') makes bold meaningful. No other table in the corpus reaches the threshold |
| figures escape the quoted report | 41, 42, 188 | a caption at the quote indent inside a quote context is quoted, so is its indented figure; an uncaptioned indented figure between two quoted blocks (or after a page-top quote carry) too. The projection reads directives inside blockquotes |
| paragraph split at a page seam after a sentence end | 101, 103, 177 | the sentence-end test refuses such seams; the PDF's tags decide: the same P on both pages, or untagged page-top text followed by the very next paragraph index (an empty spacing paragraph counts). Generator-side (`run._tag_continues`), reading the structure tree directly |
| two short bold labels merged | 190, 191 | the pair-break fit test measured against the paragraph's own widest line; two short label lines (the second opening with a capital or digit, both well short of the widest line at their indent) now measure against that indent's column edge. The broad version broke two wrapped bold sentences and was narrowed |
| caption key lines run together | 219 | Table 8.1.A's symbol key ('*', '†', '‡', '§', '¶') — the D77 deliberate-return test applied inside multi-line (≥3) captions |

**Minors fixed:** the review boxes on pp.104–107 split into per-page bubbles
(`bubble_page_continuation: true` for this card — one box, many paragraphs,
each one tagged table cell across the pages, the risk report's convention);
'Terminal-Bench- Science 0.1' (a typed return after a hyphen in a cell is a
line break, not a join space).

**Not fixed, recorded:** p.171's link styling includes ')' (the PDF's
styled run does too). Fixed later (owner follow-up): p.65's caption
underline (see the visual pass) and p.189's further-indented excerpt — a
whole quoted paragraph one indent step deeper than the page's shallowest
quoted paragraph, at no list tier, is a nested `> >` quote (the projection
strips nested markers; certified cards byte-identical).

**Tried and reverted:** honouring every typed return (U+200B) in table cells.
It is faithful text, but it forced single cells onto two lines while their
naturally wrapped siblings flowed (fable-5 p.267's '4.7%' / '±1.4%', composite
review) — ragged rows, no reader benefit. Only the hyphen case stays.

**Source-faithful (rulebook growth):** '(LMCA)' and 'A' on p.43 sit in a
Lora-Italic span; the faint fill behind footnote refs 5–6 on p.193; Figure
8.20.A's caption bold stops before its period; 'pass^5' is a literal caret;
Figure 8.18.11.A starts on p.264 and ends with its caption on p.265.

**Regression net:** every class regenerated all eight certified cards. The
tag-proven seam class moves four certified hunks, each a PDF-verified
fidelity improvement awaiting owner adjudication (`hunks/`): fable-5
pp.153–154 and pp.281–282 ('First, … Second, …'), fable-5-1 pp.188–189,
gemini-4-argon pp.117–118 (the same P tag on both pages). Everything else
is byte-identical.

## Round 2 result (fix verification)

3 comparators over the 28 fix pages plus 15 seeded clean pages
(`random.seed(23)` over the content pages less the fix pages: 12, 29, 45,
88, 92, 113, 121, 132, 159, 179, 233, 246, 262, 270, 276),
`rulebook-round2.md`, inputs `pipeline/.cache/o56-sweep2/` (findings in
`findings-round2/`): **42/43 clean**, every fix confirmed in the served
HTML, no regression on the sample. One major: inside the merged review
bubble, a sentence cut by the p.106→107 turn still opened a new paragraph
(the geometry merge always broke at its seam) → the merge keeps its per-page
segments but joins a flowing seam (prose seam tests or tags) with a space,
page label inline; verified in the rebuilt HTML.

## Rendered visual pass (experiment 19 method)

- **DOM audit** (`dom_audit.py`, production build, `dom-audit.json`): 1338px
  — 269 page labels, 0 overlaps, 175 images decoded, no horizontal scroll,
  nothing wider than the column; 1680px — 12 sidenotes, 0 sidenote/sidenote,
  sidenote/label or sidenote/body overlaps; 375px — no horizontal scroll,
  nothing outside its scroll wrapper (gutter labels hidden by design).
- **Construct screenshots** (`shoot.py`): 26 constructs (19 tables, 5
  transcript boxes, 2 code boxes incl. the 275-line blocklist), three
  reviewer agents vs the PDF (`visual-findings.jsonl`): **0 major, 5
  minor** — p.65's caption underline took in 'is' (fixed: a short word
  ending inside the rule's first character cell is the word before it);
  Table 2.3.7.A's paragraphs sat flush under its lists (fixed in CSS: the
  paragraph gap after an in-cell list); narrow 'Model' columns wrap labels
  the PDF sets on one line (the site's table layout). Table 8.1.A's ninth
  column sat behind horizontal scroll at desktop widths — measured, the only
  table in the corpus wider than the text column (57px at 1338 and 1680px),
  and the only one with more than 8 cells in a row: a table with 10+ cells
  in a row now tightens its horizontal cell padding, and it fits.
- **Certified hunks** (`hunks.py`): one PDF | live | new composite each in
  `hunks/`.

## Mutation evidence

Every certified replay (seed 5, 8 per class) on the D78 verifier is
byte-identical to its committed baseline — fable-5-1 and gemini-4-argon on
their moved canon too — except fable-5, whose counts all held (191 / 184 /
185) while hide-prose re-sampled its sites (one paragraph fewer); its
baseline is updated. The new card's baseline, on its final canon: 24
classes / 192 trials, 182 detected / 174 intended-major / 175 major-blocked;
misses in ST1 (3/8) and ST2 (4/8) — bullets on table pages, which the ST
checks skip by design — ST3 7/8 detected, and advisory swap-words.

**Conclusion:** converged — round 1's five major classes fixed at the class
level, round 2 confirmed them and its one new major is fixed, the visual
pass is clean of majors. Owner items: the four certified hunks (composites
in `hunks/`) and the deploy decision.
