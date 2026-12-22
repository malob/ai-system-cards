# Experiment 25 — risk-document batch inspection sweep (2026-12-21)

**Question:** after the five Anthropic risk documents of the D79 batch gated
at 0 unsuppressed majors, what does the layer-2 agent inspection find that
the gates cannot see?

Cards: `alignment-risk-update-2026-12` (81pp), `aird-risk-update-2026-12`
(49pp), `alignment-risk-update-claude-mythos-preview` (59pp),
`sabotage-risk-report-claude-opus-4-6` (53pp), `risk-report-2026-02`
(106pp, the July 8 revision).

**Method:** experiment 23's design re-rulebooked for the batch
(`rulebook.md`): 10 triple-pane comparators over all 333 converted pages
(PDF render vs md slice vs the served production page, zoom crops for dense
constructs) and 3 markdown-smell linters over the 41 section files, reading
a SNAPSHOT (`pipeline/.cache/risk-sweep1/`, findings copied to
`findings-round1/`). Before the sweep the experiment-19 DOM layout audit ran
on the production build (`dom-audit.json`): no page-label or sidenote
overlap, no horizontal scroll, no over-wide content, no broken image on any
of the five cards at 1338, 1680 or 375px.

## Round 1 result

13 agents, 374 units, 312 clean; 48 major and 29 minor findings before
de-duplication (comparators and linters often flag the same defect).

**Fixed as classes** (every certified card byte-identical unless noted):

| class | where | fix |
| --- | --- | --- |
| invented blank lines in cells | Feb p.11, p.53 | the cell restyler keeps a span instance in its own column, and of a key repeated inside one cell takes the next in reading order |
| a word broken mid-word by the column | Mythos p.46, Feb pp.104–105 | a line ending in a letter with no trailing space, followed by a lowercase letter, joins tight. Certified gemini-4-carbon p.32 'inverse-probability-weighted' moves (PDF-verified, awaiting owner approval) |
| one-item lettered and roman sub-lists | Dec alignment pp.8–9 | renderer: rendered as `<ol type="a">` / `<ol type="i">` without the literal marker (Argon's roman lists render the same way now) |
| footnotes with paragraphs and lists | Sabotage fn 1, Feb fns 4, 26, 39 | GFM continuation blocks; fn 39's two lists had merged so risk-decreasing items read as risk-increasing. Projection and RF1 accept a blank line before a 4-space continuation |
| header-styled body row | Feb p.68 | an unlocatable all-th row is data when its fragment holds no dark header band |
| chip label line runs into the next paragraph | Sabotage p.36, Feb p.44 | a line ending on a chip, followed by a capitalised line, closes the paragraph |
| roadmap tables (bold sub-heads, a stray one-cell table) | aird pp.26, 29, 44, 46 | `cell_run_restyle` for the card; ruled column regions start only at drawn rules; bulleted cells stay with the list builder; the grid's empty-column adoption tolerates baked footnote digits |

**Recorded, not fixed this round:**

- *List-item continuation paragraphs* (Dec alignment pp.5, 15, 66; Sabotage
  p.41; Feb p.50): a paragraph the PDF indents to the item text renders as a
  plain paragraph after the list, sometimes splitting the list in two. This
  is the pipeline's convention (the fable-5-2 p.102 precedent); making list
  items carry paragraphs would move several certified cards and is an owner
  decision.
- *In-cell deliberate line breaks without punctuation* (Feb pp.83–84 §5.4):
  the fit test overfires in these narrow cells (`cell_fit_breaks` broke
  almost every line); text is intact and in order. *Corrected 2026-12-21:* the
  structure tags do mark each result as its own paragraph, so this is fixable
  from the tags; see `docs/known-defects.md` B5.
- *Links in page-tall cells* (aird p.25 'Updated', p.47 'Constitution' on
  the wrong occurrence, p.49 the second 'bug bounty'): the in-table link
  injector's context matching fails in these cells.
- *Bulleted cells cut by a page break* (aird Table 5.A p.30 literal '●';
  p.45 '○' sub-items flattened): the list builder cannot locate a cell that
  spans pages.
- *Minors:* heading inline emphasis is not kept (corpus convention; Sabotage
  p.16, Feb p.25 'Goodhart’s Law'); page markers of rows cut mid-cell sit at
  the next row's start; stitched cells wrapped in `<p>`; a bold ';' / ','
  after 'ordinary usage'; a bare email autolinked (Feb p.70); a few invented
  `<br>` after bold cell leads (Feb pp.57, 61, 68); a box's trailing blank
  line at a page cut (Mythos p.58).

**Source-faithful (rulebook growth):** 'Section 4' links that land on §5
(Sabotage pp.8, 23); 'Appendix 7.12' → §7.8 (Feb p.98); the U+201A comma
(aird p.30); duplicate 'Table 5.5.2.2.A' captions (Mythos); repeated
footnote refs 2/3/4/17; 'possess..'.

## Round 2 result (fix verification + visual pass)

3 comparators over the 30 fix pages plus 15 seeded clean pages
(`random.seed(25)`; `rulebook-round2.md`, findings in `findings-round2/`):
every sample page clean (no regression). Fixes confirmed except three:

- *Numbered lines inside a note* (Sabotage fn 1 p.11, February fn 4 p.20:
  'Provide a brief summary of:' and its three numbered lines ran together)
  — fixed: a numbered line after a short one opens its own block.
- *Sidenotes* above 1500px set every `.sidenote p` inline, so a note's
  restored paragraphs ran together again — fixed in CSS (later paragraphs
  are blocks); verified by DOM geometry at 1680px.
- *February p.11 column 5* still shows one invented blank line: columns 3
  and 5 hold the same sentence wrapped differently, and the restyler reuses
  column 3's spent spans. Two attempts moved certified cards or did nothing;
  recorded.

Visual pass: the DOM audit (above) plus 32 construct screenshots (all
tables and boxes of the five cards) reviewed against the PDF: 27 clean.
Beyond recorded classes, the AI R&D §6.3 table keeps two defects —
'Security team subgoal' runs into its bold goal sentence (p.44), and the
bold lead 'Keeping the Constitution…' renders plain (p.47) — and a few
invented in-cell breaks after bold leads (February pp.57, 61, 68). Recorded.

Certified hunks for owner adjudication (`hunks/`, `hunks.py`): fable-5
pp.160 and 197, risk-report-2026-08 p.80, gemini-4-carbon p.32, and the
renderer change on gemini-4-argon p.15.
