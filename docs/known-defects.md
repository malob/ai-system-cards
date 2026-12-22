# Known defects — for owner adjudication (2026-12-21)

Every place we know the site differs from its PDF in a way that is **wrong**
(not a deliberate convention), across the nine published cards and the five
D79 risk documents. Sources: experiments 14–25 "recorded, not fixed" lists and
docs/state.md's deferred minors, each re-checked against current canon (items
since fixed are dropped). Conventions and verifier-only artifacts are listed
separately at the end so they can be challenged too.

Severity: **A** changes what a reader understands or loses content; **B**
structure is wrong but every word is there in order; **C** cosmetic.
Recommendation: *fix* / *tolerate* / *owner call*.

## Owner decisions (walkthrough, 2026-12-21)

Each item was shown as a PDF | site composite
(`docs/experiments/25-risk-batch-sweep/walkthrough/`). Every approved fix is
implemented (D81; after-shots in `walkthrough/after/`, the published cards'
other changes in `hunks-d81/`). The tables below are kept as the record of what
was wrong; only the items under **Leave** are still open on the site.

- **Fix:** A1, A2, B1, B2, B3, B4, B5, B6, B7, B9, C1, C2, C3, C9, C13.
- **Leave:** B8 (looks fine as it is), C4 (a linked email address is a fine
  convenience), C5, C6, C7, C8, C10, C11 (extremely minor).
- **Dropped, already correct on the site:** C12.
- **Figure alt text:** done (D82), named from the captions.

Rules the owner set along the way: published cards may change when the change
improves them; and a line that wraps only because the PDF's column is narrow
must not become a forced break on the site.

## A — meaning or content

| # | where | defect | recommendation |
| --- | --- | --- | --- |
| A1 | aird-risk-update-2026-12 p.25, p.49 | Two links missing inside the page-tall roadmap cells: 'Updated' (to the roadmap-updates page) and the second 'bug bounty'. The text is there, unlinked. | fix (the in-table link injector's context match fails in page-tall cells) |
| A2 | aird-risk-update-2026-12 p.47 | The 'Constitution' link sits on the wrong occurrence of the word in its cell. | fix (same class as A1) |

## B — structure wrong, words intact

| # | where | defect | recommendation |
| --- | --- | --- | --- |
| B1 | Dec alignment pp.5, 15, 66; Sabotage p.41; Feb p.50 | A paragraph the PDF indents as part of a list item renders as a plain paragraph after the list; on pp.15 and 41/50 it splits one list into two. | owner call — fixing means real multi-paragraph list items, which would also move certified cards (fable-5-2 p.102 and others) |
| B2 | aird p.30 (Table 5.A), p.45 | Bullets inside table cells print as literal '●' glyphs with line breaks; '○' sub-items flatten into their parent. The same table on the published August report renders a real list. | fix (the list builder cannot locate a cell that spans a page break) |
| B3 | aird p.44 | 'Security team subgoal' runs straight into its bold goal sentence; the PDF puts the sub-head on its own line. | fix (small) |
| B4 | aird p.47 | The bold lead 'Keeping the Constitution up to date…' renders regular weight, and sits flush against the list above it (the PDF has a blank line). | fix (bulleted cells skip the run restyler) |
| B5 | Feb pp.83–84 (§5.4 table) | Deliberate line breaks inside cells are lost: 'Full evaluation: 0.737 Subset with human baseline: 0.732 Exceeds…' runs together. The PDF's tags mark each result as its own paragraph. | fix: break at tagged paragraph boundaries only, never at a wrap ('baseline:' / '0.732' is one paragraph) |
| B6 | Feb p.11 (summary table, column 5) | An invented blank line mid-sentence: 'Claude Opus 4.6,' / 'our most capable model.' | fix (two attempts moved certified cards; needs a better span-choice rule) |
| B7 | Feb pp.57, 61, 68 | Invented line breaks inside table cells where the PDF wraps naturally (after a bold lead on pp.57 and 61; mid-paragraph on p.68). The tags show one paragraph across each break. | fix (with B5) |
| B8 | Feb p.42, Sabotage pp.32, 34 | One tagged paragraph (a soft return after the rating line) renders as two paragraphs. | tolerate |
| B9 | Sabotage p.16, Feb p.25 | Italic words inside a heading lose their emphasis ('Goodhart’s Law'). A search of single-line headings on all 14 documents finds only these two. | fix |

## C — cosmetic

| # | where | defect | recommendation |
| --- | --- | --- | --- |
| C1 | opus-5-5 p.225, fable-5-2 p.258, gemini-4-carbon p.34, opus-5-6 p.37, Mythos pp.33/45, aird pp.29/44/48 | A table row cut by a page break and stitched back together has its cell wrapped in `<p>`, adding extra space at the seam (aird: a visibly large gap). | fix (one class, long deferred) |
| C2 | Mythos pp.33/45, Sabotage pp.44–45, aird pp.27/28/46 | For a row cut by a page break, the gutter page label sits at the start of the next row instead of at the cut. | tolerate |
| C3 | aird p.44, p.46 | A blank line before an in-cell list where the PDF has none; 'Alignment team subgoal' gets a paragraph gap where the PDF has a line break. | tolerate |
| C4 | Feb p.70 | The plain-text address usersafety@anthropic.com renders as a mailto link; the PDF has no link. | fix (one renderer switch; check other cards for bare emails) |
| C5 | Mythos pp.49, 50, 54 | A bold ';' / ',' after 'ordinary usage' prints regular. | tolerate |
| C6 | Mythos p.58 | The prompt box loses its trailing blank line at the page cut. | tolerate |
| C7 | opus-5-5 p.166 | A stray publisher '.' line joins as '. .'. | tolerate |
| C8 | fable-5-2 pp.74 (Table 4.4.2.B)/79/87, gemini-4-argon pp.78–79 | Caption underlines stop before a trailing period / colon the PDF underlines. | tolerate |
| C9 | gemini-4-carbon p.16 | One in-cell italic '(carried forward from Argon)' renders upright. | fix (small) |
| C10 | gemini-4-carbon p.79 | An italic colon after a bold lead renders upright. | tolerate |
| C11 | gemini-4-argon p.167 | A link includes a sentence period the PDF's link rect covers but does not style. | tolerate |
| C12 | gemini-4-argon | Stacked in-cell values ('1.8%' / '(1/55)', '68.8' / '(56.5)') on one line: already fixed, both print stacked. | dropped |
| C13 | fable-5-2 p.14 | Footnote 1's internal line break is lost. | tolerate |

## Gaps that are not fidelity defects

- **Figure alt text is empty on every card** (`![]`): a screen reader hears
  nothing for ~950 figures. Designed-deferred since the start (an LLM-written
  alt text pass is the one step the mechanical pipeline cannot do). Owner call
  on whether and how.

## Conventions (deliberate; listed so they can be challenged)

- Typography follows the site, not the PDF: fonts, colours, heading styles,
  chip colours (a per-card palette), the 'Transcript' box chrome.
- Multi-page tables are one stitched table; repeated header rows appear once.
- Footnotes become sidenotes / end notes; internal links go to headings, not
  pages; links to other archived documents go to the publisher until the
  cross-archive links branch merges.
- Code boxes keep the PDF's line breaks exactly (soft-wrapped blocklist URLs
  stay two lines, opus-5-5 p.228).
- In-cell smaller type ('(Helpful-only)') and decorative rules (Gemini
  section-end rules, heavier group rules) are not reproduced.
- February p.2 'Change log': heading face but no bookmark → plain paragraph
  (open owner decision).

## Verifier-only (nothing wrong on the page)

- Typed T1 minors where the verifier's own PDF reading differs from correct
  output: joined mid-word breaks (Carbon, February, Mythos), Opus 5.6's 'o'
  sub-bullet glyphs, page-seam attributions of stitched rows.
