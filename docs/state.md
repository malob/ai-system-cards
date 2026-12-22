# Project state

Rewritable snapshot of where the project stands. **Read this first.** Rewrite it
freely before any stopping point — history lives in git and decisions.md, not here.

**Last updated:** 2026-12-21. **Nine cards LIVE; five more converted and
committed, not pushed.** After the Opus 5.6 deploy (`53192b1`), the owner set
scope (D79: 2026 onward, skip tiny documents) and approved the five Anthropic
risk documents. All five are onboarded on main, swept (experiment 25), and
pass the corpus-wide release gate with 14 cards (252 verifier tests, 47 site
tests, built audit 0 findings). Nothing is pushed: the owner approves the
certified hunks and the deploy.

## Open owner decisions

1. **Five certified-canon / rendering hunks** (composites in
   `docs/experiments/25-risk-batch-sweep/hunks/`): fable-5 pp.160 and 197
   (thinking boxes regain blank lines); risk-report-2026-08 p.80 (two row
   labels become `<th>` like their siblings — invisible); gemini-4-carbon
   p.32 ('inverse-probability-weighted' whole); gemini-4-argon p.15 (renderer:
   a roman sub-list renders as i./ii./iii.).
2. **Deploy** the five risk documents (14 cards).
3. **February report p.2 'Change log'**: heading face but never bookmarked;
   rendered as a plain paragraph (`heading_source: outline`). Keep, or make it
   a heading.
4. **List-item continuation paragraphs** (D79 addendum 3): keep the current
   convention (a plain paragraph after the list) or build multi-paragraph
   list items, which would move several certified cards.
5. The cross-archive links side project finished on branch
   `claude/determined-saha-666287` (unmerged, four presentation choices for
   the owner); it predates the five risk cards and needs re-running over them
   after merge.

## Risk-document batch (D79, experiment 25)

| card | pages | accepted majors | typed minors | L2 | P2/F3 |
| --- | ---: | --- | --- | ---: | --- |
| alignment-risk-update-2026-12 | 81 | — | — | 85/85 | 79/27 |
| aird-risk-update-2026-12 | 49 | 2 T1 (Table 5.A seam, pp.30–31) | TB2 1 | 27/27 | 47/6 |
| alignment-risk-update-claude-mythos-preview | 59 | — | T1 3 | 28/28 | 56/0 |
| sabotage-risk-report-claude-opus-4-6 | 53 | 1 T1 (Table 6.A seam, pp.31–32) | T1 4 / TB2 1 | 57/57 | 50/0 |
| risk-report-2026-02 | 106 | 2 T1 (repeated header, pp.11–12) | T1 6 / TB2 1 | 98/98 | 101/0 |

Classes: D79 addenda 1–3 (chips in tables, grid-settled cells, footnote refs
in headings, structured footnotes, shared-page notes, bar quotes, sidenote
paragraphs, mid-word column breaks, cell span choice, …). Sweep: round 1 (13
agents, 374 units, 312 clean) → classes fixed or recorded; round 2 (30 fix +
15 seeded pages, 3 agents) confirmed the fixes, found a partial (numbered
lines inside notes — fixed) and the sidenote CSS (fixed); visual pass: DOM
audit clean ×3 widths, 32 constructs reviewed. Recorded residuals are in the
experiment README (list continuation paragraphs; February pp.83–84 in-cell
breaks and p.11 column-5 blank line; AI R&D page-tall cells: links, bulleted
cells, two sub-head line breaks, one bold lead).

## Queue (inventory 2026-12-21)

Every published card is current except **gemini-4-argon**: Google re-uploaded
the report 2026-10-20 (generation 1792503303995793, 17,378,918 bytes; ours is
the 2026-10-15 upload, 17,297,591 bytes). Re-onboard it as a source revision
(the D66 procedure), then drop its `meta.yaml` `known_upstream_drift` and
re-check the Carbon → Argon p.203 anchor (D80). Anthropic's CDN paths are SHA-1 content hashes, so a
changed hash at the canonical redirect is the revision signal.

Not yet in the archive, in proposed order:

1. **Google DeepMind** (the Gemini template), from
   `storage.googleapis.com/deepmind-media/gemini/`: the Argon revision, then
   `gemini_4_neon_safety_report.pdf` (74pp, Nov 2026),
   `gemini_4_hydrogen_safety_report.pdf` (78pp, Nov 2026, re-uploaded once),
   `gemini_helium_safety_report.pdf` (81pp, Dec 2026; Chrome-printed, still
   tagged). Shorter Frontier Safety Framework reports also exist for Gemini 3
   (`gemini_3_pro_fsf_report.pdf` 26pp, `gemini_3-7_flash_fsf_report.pdf`
   41pp) — a scope call.
2. **Anthropic 2026 system cards**: Haiku 5.5 (144pp), Sonnet 5.5 (148pp),
   Sonnet 5 (146pp), Opus 4.8 (246pp), Mythos Preview (245pp), Opus 4.7
   (232pp), Opus 4.6 (213pp), Sonnet 4.6 (135pp). Opus 4.6, Opus 4.7, Sonnet
   4.6 and Sonnet 5 are Chrome prints of the Google Doc (producer `Skia/PDF`
   without 'Google Docs Renderer', creator a Chrome UA) — still tagged and
   letter-size, but a new export path to watch.
3. **Out of scope (D79):** pre-2026 documents and RSP policy versions, unless
   compelling; the 9-page adversarial-review excerpts (owner call).

Work them one at a time on main (shared-pipeline fixes stack; each card's
regression net covers every certified card), with per-card scaffolding and
sweeps fanned out to agents.

## Claude Opus 5.6 onboarding (D78, experiment 23)

- **Template:** Fable 5.2 / Opus 5.5 vocabulary; no placeholder pills, no turn
  bubbles (`#faf9f5` transcript containers, two stroked black on p.164);
  `#e2decf` only a table tint; `bubble_page_continuation: true` (its review
  boxes are one box over many paragraphs). TOC pp.5–10; 13 stubs; docling
  2.124.0 on 20 ruled pages (p.164's box borders excluded); 269 pages / 175
  figures.
- **Classes** (all from this card; certified cards byte-identical unless
  listed above): minus-sign fold; majority row anchoring (styling only); a
  literal '*' inside emphasis; caption lead bracket only; longer code fences
  for code containing backticks; a cut row whose first cell flows; in-cell
  lists in source order with `<ol>` for numbered runs (renderer allows `ol`);
  0.3-line in-cell paragraph gaps; whole code-text lines in a box become its
  code block; nearly all-bold tables with any regular cell keep bold; figures
  and captions inside quoted reports; **tag-proven page seams**; short bold
  label pairs at the indent's column edge; caption returns; hyphen-ended cell
  soft returns; flowing sentences across a merged bubble's seam; caption
  underline left-edge drift; nested quotes inside quoted reports (p.189); 10+
  cell tables tighten their cell padding (CSS, Table 8.1.A fits).
- **Projection:** table text literal; multi-backtick code spans; `<ol>` item
  numbers; directives inside blockquotes.
- **Sweeps:** round 1 (8 comparators + 3 linters, 282 units, 262 clean) → five
  major classes, fixed; round 2 (28 fix + 15 seeded pages) 42/43 clean, its
  one major fixed. Visual pass: DOM audit clean at three widths
  (`dom_audit.py`, new re-runnable script); 26 constructs, 0 major.
- **Tried and reverted:** honouring every typed return in table cells (ragged
  rows — one '±' cell broken while siblings flowed).

## Current card gates

| card | accepted majors | typed minors | L2 | P2/F3 | RF1 |
| --- | --- | --- | --- | --- | --- |
| fable-5 | 20 T1 | L1 34 / T1 21 | 109/109 | 309/151 | 76/76 |
| opus-5 | 4 T1 | T1 4 | 54/54 | 192/100 | 36/36 |
| risk-report-2026-08 | 1 T1 | FN1 1 / T1 5 / TB2 1 | 121/121 | 180/14 | 93/92 (p.126 disposition) |
| claude-fable-5-1 | 5 T1 | T1 3 | 66/66 | 206/103 | 30/30 |
| claude-opus-5-5 | 2 T1 (p.226) | T1 3 | 84/84 | 223/109 | 32/32 |
| gemini-4-argon | 3 T1 (pp.184–185) | T1 7 / TB2 7 | 23/23 | 212/85 | 28/28 |
| claude-fable-5-2 | 2 T1 (p.259) | T1 3 | 96/96 | 257/132 | 25/25 |
| gemini-4-carbon | 3 T1 (pp.33–34) | T1 1 / TB2 3 | 36/36 | 90/48 | 4/4 |
| claude-opus-5-6 | 1 T1 (p.219) | T1 6 / TB2 1 | 130/130 | 269/175 | 12/12 |

Changes in the D79 batch: fable-5 18 accepted T1 (two p.37 chip-order
findings resolved, p.43 re-bound) and T1 minors 8; risk-report-2026-08 T1
minors 4; gemini-4-carbon T1 minors 2 (the joined word; awaiting approval).
All 0 unsuppressed majors, seams 0. With the five risk cards: 252 verifier
tests; built audit 14 cards, 5,332 ids, 4,619 fragment links, 2,271 page
markers, 950 figures, 965 exact assets, 0 findings.

## Mutation evidence

Strict schema-v2 baselines, eight trials/class, seed 5, all on the D78
verifier. Every certified replay is byte-identical except fable-5, whose
counts held while hide-prose re-sampled its sites (baseline updated). Opus
5.6's baseline is new (`results-anthropic-claude-opus-5-6.json`, row in
`.github/workflows/mutations.yml`).

| card | classes | trials | detected | intended-major | major-blocked |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fable | 25 | 200 | 191 | 184 | 185 |
| Opus | 24 | 192 | 176 | 168 | 171 |
| Risk Report | 24 | 192 | 173 | 166 | 171 |
| Fable 5.1 | 24 | 192 | 180 | 172 | 172 |
| Opus 5.5 | 24 | 192 | 177 | 169 | 169 |
| Gemini 4 Argon | 24 | 192 | 187 | 179 | 179 |
| Fable 5.2 | 24 | 192 | 177 | 169 | 171 |
| Gemini 4 Carbon | 24 | 192 | 179 | 171 | 173 |
| Opus 5.6 | 24 | 192 | 182 | 174 | 175 |
| Dec 2026 Alignment Update | 25 | 199 | 191 | 183 | 185 |
| Dec 2026 AI R&D Update | 24 | 192 | 179 | 172 | 179 |
| Mythos Preview Alignment Update | 19 | 152 | 130 | 122 | 128 |
| Opus 4.6 Sabotage Report | 20 | 160 | 143 | 135 | 138 |
| February 2026 Risk Report | 21 | 168 | 142 | 134 | 147 |

D79 batch: every certified replay held its baseline exactly on the final
verifier (the projection, L2, RF1, ST3 and oracle changes moved no mutation
outcome). The five new baselines are committed with rows in
`.github/workflows/mutations.yml`; a class may now run fewer than eight
trials where a card has fewer eligible sites (the December Alignment
update's split-item: 7).

## Deferred typed minors (owner list, unchanged in kind)

`<p>`-wrapped seam-merged cells (opus-5-5 p.225, fable-5-2 p.258, gemini-4-carbon
p.34, opus-5-6 p.37; TB2 class); 'Transcript' chrome on label-less boxes; p.228 soft-wrapped
blocklist entries; p.166 stray '. .'; caption underlines stopping before a
trailing period / colon (fable-5-2 pp.74/79/87/88, Gemini pp.78–79); in-cell
smaller type ('(Helpful-only)'); footnote-internal line breaks (fable-5-2 fn
1); a mid-word wrap printed with a space in a narrow docling cell
(gemini-4-carbon p.32); one dropped in-cell italic (gemini-4-carbon p.16);
Gemini: link anchors that include a period the PDF draws in link style,
decorative section-end and heavier group rules. Opus 5.6: 'o' sub-bullet
glyphs count as T1 minors (pp.185–186).

## Durable process invariants

- The PDF is the sole content truth. PyMuPDF is a pinned, fallible observer;
  reproduce publisher errors rather than silently proofreading them.
- Capture is mechanical. Agents inspect and report; they do not transcribe or
  polish publisher text.
- Fix classes in `pipeline/`, never instances or generated sections. Regenerate,
  inspect the exact output diff, preview visible changes, run the corpus-wide
  gate, then re-sweep affected pages and controls.
- A shared-pipeline change covers the target plus every non-target certified card;
  a per-card manifest knob is the device for a fidelity improvement whose
  certified-card canon change awaits owner adjudication.
- Mechanical majors gate within their written scope; probabilistic/visual checks
  advise. The rendered visual pass (D69; the owner scroll for a new producer or
  visual grammar) covers layout classes outside those scopes.
- Generic acceptance cannot weaken a source-bound or final-projection authority.
- Commit early and append decisions. Never push without an explicit owner request.
- Don't regenerate `sections/` or delete oracle caches while a mutation suite or
  a sweep is reading them (mutate.py loads sections once at start, but agents
  read files live). Sweep agents share the session scratchpad — give each its
  own subfolder.

## Open / next

- **Source revisions:** Anthropic's canonical `https://anthropic.com/<doc-slug>`
  redirects are the authority for "current" (D66). Gemini's source is a Google
  Cloud Storage object: compare its `x-goog-generation` / hash to `meta.yaml`.
- **Different producer** is still untested: every card so far is Skia/PDF Google
  Docs Renderer. The table-evidence ask (D61) still wants sparse/unruled
  positives and a natural absent-rule negative from another producer.
- **Visual-pass capture speed:** `shoot.py` full-page clips take ~25 s per
  construct on a 264-page card (experiment 21 made it resumable); element
  screenshots would be the fix.
- **Mutation-suite speed (parked 2026-09-02):** serial, ~3.5–4 s per trial;
  a process pool and per-class hosted sharding are the semantics-free wins
  (experiment 17).
- **Scoped, not built:** label-less box roles; 'Appendix 9.1'-style L2
  precision; ruled single-cell boxes as tables (docling sees none; experiment
  13's grid discovery found them as one-cell controls).
- **Paused phase 4** and the later authority work are unchanged.
- **Secondary cleanup:** separate section-plan input from generated Markdown.

## Cold-start capsule

The first attempt converted one card but made the human the test suite. The
rebuild's goal is unattended mechanical conversion followed by bounded,
evidence-directed review. Read [charter.md](charter.md),
[decisions.md](decisions.md) (D1…D79),
[architecture-roadmap.md](architecture-roadmap.md),
[verification-contract.md](verification-contract.md), and
[verification-methodology.md](verification-methodology.md). D78 / experiment
23 is the most recent system-card onboarding and D79 / experiment 25 the
risk-document batch (D75 / experiment 21 before them); D76 / experiment 22 the most recent Google DeepMind one (D70–D72 /
experiment 20 for the template's first card); D66 / experiment 16 record how a certified card follows a
publisher revision. For a changed corpus, experiment 11 remains the
regression-sweep template.
