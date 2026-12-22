# Project state

Rewritable snapshot of where the project stands. **Read this first.** Rewrite it
freely before any stopping point — history lives in git and decisions.md, not here.

**Last updated:** 2026-12-21. **Nine cards LIVE (`53192b1`); everything since is
committed on main and NOT pushed:** the five Anthropic risk documents (D79),
links between archived documents (D80, merged), and the known-defects batch
(D81), which improves passages on all nine live cards. 14 cards pass the corpus-wide release gate.

## Open owner decisions

1. **Deploy** (push to main): five new cards, D80's links, and the published
   cards' improvements (composites: `docs/experiments/25-risk-batch-sweep/hunks/`
   for the D79 five, `hunks-d81/` for D81's). Standing rule (D81):
   clear inaccuracies get fixed without asking, ripples into published cards
   included, after checking each against its PDF; pushing needs a word.
2. **Figure alt text** is empty on ~950 figures. Proposal: use each figure's
   own caption (the document's words) rather than model-written descriptions.

## Risk documents (D79, D81; experiment 25)

| card | pages | accepted majors | typed minors | L2 | P2/F3 |
| --- | ---: | --- | --- | ---: | --- |
| alignment-risk-update-2026-12 | 82 | — | — | 89/89 | 80/27 |
| aird-risk-update-2026-12 | 49 | 2 T1 (Table 5.A seam, pp.30–31) | — | 27/27 | 47/6 |
| alignment-risk-update-claude-mythos-preview | 61 | — | FN1 1 / T1 2 | 28/28 | 58/0 |
| sabotage-risk-report-claude-opus-4-6 | 53 | 1 T1 (Table 6.A seam, pp.31–32) | T1 4 | 57/57 | 50/0 |
| risk-report-2026-02 | 106 | 2 T1 (repeated header, pp.11–12) | T1 6 / TB2 1 | 98/98 | 101/0 |

The December Alignment update is its December 21 revision and the Mythos
Preview update its April 10 revision; both replaced the first prints before
publication (D81). The latter's FN1 minor is the publisher's footnote mark 17
on p.41 with no note (`source-footnote-dispositions.json`).

Every known defect was adjudicated (`docs/known-defects.md`); what remains
open on the site is its **Leave** list.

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

## Current card gates (published cards)

| card | accepted majors | typed minors | L2 | P2/F3 | RF1 |
| --- | --- | --- | --- | --- | --- |
| fable-5 | 18 T1 | L1 34 / T1 10 | 109/109 | 309/151 | 76/76 |
| opus-5 | 4 T1 | T1 4 | 54/54 | 192/100 | 36/36 |
| risk-report-2026-08 | 1 T1 | FN1 1 / T1 4 | 121/121 | 180/14 | 93/92 (p.126 disposition) |
| claude-fable-5-1 | 5 T1 | T1 3 | 66/66 | 206/103 | 30/30 |
| claude-opus-5-5 | 2 T1 (p.226) | T1 3 | 84/84 | 223/109 | 32/32 |
| gemini-4-argon | 3 T1 (pp.184–185) | T1 7 / TB2 3 | 23/23 | 212/85 | 28/28 |
| claude-fable-5-2 | 2 T1 (p.259) | T1 3 | 96/96 | 257/132 | 25/25 |
| gemini-4-carbon | 3 T1 (pp.33–34) | T1 2 | 36/36 | 90/48 | 4/4 |
| claude-opus-5-6 | 1 T1 (p.219) | T1 6 / TB2 1 | 130/130 | 269/175 | 12/12 |

All 14 cards: 0 unsuppressed majors, seams 0. @@AUDIT@@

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
| Dec 2026 Alignment Update | 25 | 199 | 191 | 183 | 186 |
| Dec 2026 AI R&D Update | 24 | 192 | 179 | 172 | 179 |
| Mythos Preview Alignment Update | 19 | 152 | 134 | 126 | 131 |
| Opus 4.6 Sabotage Report | 20 | 160 | 143 | 135 | 138 |
| February 2026 Risk Report | 21 | 168 | 141 | 133 | 147 |

D81 batch, on the final code: all 14 pass. Every published card's counts held
exactly; fable-5, opus-5-5 and the AI R&D update re-sampled some sites because
their text moved (baselines refreshed), and the two re-onboarded updates and
February have new baselines. The replay found one verifier gap, now closed: a
decimal without its zero ('.02%') was not a critical number. A class may run
fewer than eight trials where a card has fewer eligible sites. Speeding the
suite up is being explored in its own session (experiment 26).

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
- **Live check before a deploy:** `cd site && node scripts/archive-link-inventory.mjs
  --check-live --out <scratch>` shows whether a publisher pointer has moved off an
  archived print (it caught two on 2026-12-21).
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
[decisions.md](decisions.md) (D1…D81),
[architecture-roadmap.md](architecture-roadmap.md),
[verification-contract.md](verification-contract.md), and
[verification-methodology.md](verification-methodology.md). D78 / experiment
23 is the most recent system-card onboarding, D79 / experiment 25 the
risk-document batch, D81 the defects batch that made the PDF's tags settle
table cells; D76 / experiment 22 the most recent Google DeepMind one (D70–D72 /
experiment 20 for the template's first card); D66 / experiment 16 record how a certified card follows a
publisher revision (D81 did it twice more). Write regenerated figures over the
old ones and delete leftovers by explicit name: F3 rejects unexplained files. For a changed corpus, experiment 11 remains the
regression-sweep template.
