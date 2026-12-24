# Project state

Rewritable snapshot of where the project stands. **Read this first.** Rewrite it
freely before any stopping point — history lives in git and decisions.md, not here.

**Last updated:** 2026-12-24. **25 cards LIVE**, the newest **Claude Sonnet 4.6** (D95).
The 2026 Anthropic queue is finished.
**Gemini Helium** follows Google's December 23 edition (D90).

## Open owner decisions

None. Mistakes the PDF itself prints are published as printed without asking (D92). New cards run under the owner's publishing rules (D88): a card that
passes every check without exceptions, matches its PDF page by page and needed no
judgment call is published without asking; anything else goes to the owner with a
preview first, and the next card waits. Corrections that ripple into published cards
are fine when they are plainly improvements (D81). The owner's Mac may hold two small
unpushed commits (the hosted mutation time limit and an edit of this file): expect a
conflict here. A push while a deploy is running cancels that deploy: the later one
carries both.

## Risk documents (D79, D81; experiment 25)

| card | pages | accepted majors | typed minors | L2 | P2/F3 |
| --- | ---: | --- | --- | ---: | --- |
| alignment-risk-update-2026-12 | 82 | — | — | 89/89 | 80/27 |
| aird-risk-update-2026-12 | 49 | 2 T1 (Table 5.A seam, pp.30–31) | — | 27/27 | 47/6 |
| alignment-risk-update-claude-mythos-preview | 61 | — | FN1 1 / T1 1 | 28/28 | 58/0 |
| sabotage-risk-report-claude-opus-4-6 | 53 | 1 T1 (Table 6.A seam, pp.31–32) | T1 4 | 57/57 | 50/0 |
| risk-report-2026-02 | 106 | 2 T1 (repeated header, pp.11–12) | T1 6 / TB2 1 | 98/98 | 101/0 |

The December Alignment update is its December 21 revision and the Mythos
Preview update its April 10 revision; both replaced the first prints before
publication (D81). The latter's FN1 minor is the publisher's footnote mark 17
on p.41 with no note (`source-footnote-dispositions.json`).

Every known defect was adjudicated (`docs/known-defects.md`); what remains
open on the site is its **Leave** list.

## Queue (inventory 2026-12-21)

Every published card is current as of 2026-12-21 (the live check passes with no
exceptions; Argon follows the 2026-10-20 re-upload, D82), and Gemini Helium as of
2026-12-23 (D90).

Not yet in the archive, in proposed order:

1. **Google DeepMind**: nothing queued. The owner passed on the shorter Frontier
   Safety Framework reports (2026-12-22): Gemini 3.7 Flash (41pp, Aug 2026) and
   Gemini 3 Pro (26pp, Nov 2025, before the 2026 cut).
2. **Anthropic 2026 system cards**: none left. The daily check (outside this repo) reports
   new ones. A browser's print (D92–D95) has no outline, no useful tags and drops spaces:
   check for that first.
3. **Out of scope (D79):** pre-2026 documents and RSP policy versions, unless
   compelling; the 9-page adversarial-review excerpts (owner call).

Work them one at a time on main (shared-pipeline fixes stack; each card's
regression net covers every certified card), with per-card scaffolding and
sweeps fanned out to agents.

## Current card gates (published cards)

| card | accepted majors | typed minors | L2 | P2/F3 | RF1 |
| --- | --- | --- | --- | --- | --- |
| fable-5 | 16 T1 | L1 34 / T1 12 | 109/109 | 309/151 | 76/76 |
| opus-5 | 3 T1 | T1 5 | 54/54 | 192/100 | 36/36 |
| risk-report-2026-08 | — | FN1 1 / T1 5 | 121/121 | 180/14 | 93/92 (p.126 disposition) |
| claude-fable-5-1 | 5 T1 | T1 3 | 66/66 | 206/103 | 30/30 |
| claude-opus-5-5 | 2 T1 (p.226) | T1 3 | 84/84 | 223/109 | 32/32 |
| gemini-4-argon | 3 T1 (pp.184–185) | T1 6 / TB2 3 | 23/23 | 212/85 | 28/28 |
| claude-fable-5-2 | 2 T1 (p.259) | T1 3 | 96/96 | 257/132 | 25/25 |
| gemini-4-carbon | 3 T1 (pp.33–34) | T1 2 | 36/36 | 90/48 | 4/4 |
| gemini-4-neon | 3 T1 (pp.11–12) | T1 1 | 36/36 | 72/46 | 7/7 |
| gemini-4-hydrogen | — | T1 1 | 47/47 | 76/42 | 7/7 |
| gemini-helium | — | L1 1 (p.72, a link the PDF does not define) | 39/39 | 79/47 | 7/7 |
| claude-haiku-5-5 | — | T1 1 | 41/41 | 139/84 | 21/21 |
| claude-sonnet-5-5 | — | T1 1 | 33/33 | 142/89 | 24/24 |
| claude-opus-5-6 | — | T1 7 / TB2 1 | 130/130 | 269/175 | 12/12 |
| claude-opus-4-8 | — | FN1 1 / L1 29 / T1 10 / TB2 1 | 80/80 | 239/111 | 66/65 (p.226 disposition) |
| claude-mythos-preview | — | L1 3 / T1 13 | 38/38 | 238/108 | 32/32 |
| claude-sonnet-5 | — | L1 29 / T1 4 | 24/24 | 141/81 | 36/36 |
| claude-opus-4-7 | — | FN1 1 / T1 18 / TB2 1 | 42/42 | 225/93 | 67/66 (p.211 disposition) |
| claude-opus-4-6 | — | T1 3 | 55/55 | 207/89 | 64/61 (notes 14–16 are cited twice) |
| claude-sonnet-4-6 | — | T1 2 | 36/36 | 131/68 | 38/35 (notes 3, 15 and 18 are cited twice) |

All 25 cards: 0 unsuppressed majors, seams 0 (S4 included). 426 verifier tests,
70 site tests. Built audit: 9,558 ids, 8,094 fragment links, 3,963 page markers,
1,808 figures, 1,841 exact assets, 707 links to archived documents, 0 findings.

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
| Haiku 5.5 | 24 | 192 | 176 | 168 | 171 |
| Sonnet 5.5 | 24 | 192 | 175 | 167 | 172 |
| Opus 5.6 | 24 | 192 | 182 | 174 | 175 |
| Opus 4.8 | 25 | 200 | 186 | 178 | 180 |
| Mythos Preview | 24 | 192 | 182 | 174 | 175 |
| Sonnet 5 | 24 | 192 | 176 | 168 | 173 |
| Opus 4.7 | 25 | 200 | 186 | 178 | 180 |
| Opus 4.6 | 24 | 192 | 177 | 169 | 171 |
| Sonnet 4.6 | 24 | 192 | 167 | 160 | 167 |
| Gemini 4 Neon | 24 | 192 | 179 | 170 | 173 |
| Gemini 4 Hydrogen | 24 | 192 | 178 | 170 | 172 |
| Gemini Helium | 23 | 184 | 175 | 167 | 169 |
| Dec 2026 Alignment Update | 25 | 199 | 191 | 183 | 186 |
| Dec 2026 AI R&D Update | 24 | 192 | 179 | 172 | 179 |
| Mythos Preview Alignment Update | 19 | 152 | 134 | 126 | 131 |
| Opus 4.6 Sabotage Report | 20 | 160 | 143 | 135 | 138 |
| February 2026 Risk Report | 21 | 168 | 141 | 133 | 147 |

D95 changed the verifier (contents that end mid-page, cropped figures, quotations in items,
code in notes): Sonnet 4.6's baseline is new, Sonnet 5 and Opus 4.7 hold theirs exactly, and
the hosted suite replays all 25.
D94 changed the verifier (powers, fences, lists in code boxes): Opus 4.6's baseline is new,
Opus 4.7 holds its own on its moved list, and the hosted suite replays all 24.
D93 changed the verifier (hyphens at line ends, pills beside headings, footnote separators):
Opus 4.7's baseline is new, Sonnet 5 holds its counts, and the hosted suite replays all 23.
D89 changed the verifier (repeated headers, cut rows, chips in headings): Opus 4.8's baseline is new,
and the six baselines replayed before the pull request (the three Fable cards, both
December updates and the Mythos Preview update) are byte-identical; the hosted suite replays
all 20.
D88 changed no verifier code and no other card's text, so only Sonnet 5.5 was new.
Every other card holds its counts on the D87 code (2026-12-22); Argon re-sampled some
sites because its text moved (baseline refreshed). D81 batch: all 14 pass. Every published card's counts held
exactly; fable-5, opus-5-5 and the AI R&D update re-sampled some sites because
their text moved (baselines refreshed), and the two re-onboarded updates and
February have new baselines. The replay found one verifier gap, now closed: a
decimal without its zero ('.02%') was not a critical number. A class may run
fewer than eight trials where a card has fewer eligible sites.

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
- **Different producer** is still untested: every card so far is a Google Doc
  written by Skia/PDF, Gemini Helium's first edition through a browser's print (D86). The table-evidence ask (D61) still wants sparse/unruled
  positives and a natural absent-rule negative from another producer.
- **Visual-pass capture speed:** `shoot.py` full-page clips take ~25 s per
  construct on a 264-page card (experiment 21 made it resumable); element
  screenshots would be the fix.
- **Mutation-suite speed:** done (D83, experiment 26). On the merged code all 17
  cards match their baselines in 4m48s, 5–37 s each; Hydrogen's and Helium's
  baselines came from the old code, an independent check. The hosted time is unmeasured; after the first hosted run,
  lower the 45-minute limit in `.github/workflows/mutations.yml`. A further
  speed-up of every ordinary gate run (not decoding images that L2 and RF1
  discard) is measured there and needs a decision.
- **Scoped, not built:** label-less box roles; 'Appendix 9.1'-style L2
  precision; ruled single-cell boxes as tables (docling sees none; experiment
  13's grid discovery found them as one-cell controls).
- **Paused phase 4** and the later authority work are unchanged.
- **Secondary cleanup:** separate section-plan input from generated Markdown.

## Cold-start capsule

The first attempt converted one card but made the human the test suite. The
rebuild's goal is unattended mechanical conversion followed by bounded,
evidence-directed review. Read [charter.md](charter.md),
[decisions.md](decisions.md) (D1…D95),
[architecture-roadmap.md](architecture-roadmap.md),
[verification-contract.md](verification-contract.md), and
[verification-methodology.md](verification-methodology.md). D78 / experiment
23 is the most recent system-card onboarding, D79 / experiment 25 the
risk-document batch, D81 the defects batch that made the PDF's tags settle
table cells; D95 / experiment 38 the most recent Anthropic one, D86 / experiment 29 the most recent Google DeepMind one (D70–D72 /
experiment 20 for the template's first card); D66 / experiment 16 and D90 / experiment 33 record how a certified card follows a
publisher revision (D81 did it twice more). Write regenerated figures over the
old ones and delete leftovers by explicit name: F3 rejects unexplained files. For a changed corpus, experiment 11 remains the
regression-sweep template.
