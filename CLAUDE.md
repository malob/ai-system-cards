# AI System Cards

Archive of AI system cards and safety reports, each converted from its source PDF into
a faithful web page (Astro → GitHub Pages) by a mechanical, verifier-gated pipeline
— no LLM transcribes the content. The pipeline is a ground-up rebuild of a
labor-intensive first attempt (the rebuild was called "v2" during development; that's
why the design docs say v2). README.md is the human-facing overview; **this file is the
operational playbook** — how to run the pipeline, add or improve a document, and the
process rules. `docs/` holds the design notes and decision log.

## Orientation — read before working

1. [docs/state.md](docs/state.md) — current status, next actions, cold-start
   capsule. **Always read this first.**
2. [docs/charter.md](docs/charter.md) — goal, principles, roadmap.
3. [docs/decisions.md](docs/decisions.md) — append-only decision log (D1…).
4. [docs/design-brief.md](docs/design-brief.md) — retrospective on the labor-intensive
   first attempt; its §2 defect taxonomy is load-bearing. Superseded where decisions.md says so.
5. [docs/markdown-conventions.md](docs/markdown-conventions.md) — early transcription
   rules (input to the spec, not gospel).
6. [docs/verification-methodology.md](docs/verification-methodology.md) — how output is
   checked: extraction inputs, the automated gate, the two agent inspection sweeps
   (markdown-smell linter + triple-pane comparator), and the convergence loop.
   [docs/verification-contract.md](docs/verification-contract.md) holds the invariant IDs.

## Where this is headed

The D35 question — one shared pipeline vs per-document pipelines — now has a
twenty-five-document answer: **Claude Fable 5 & Claude Mythos 5** (317pp), **Claude Opus 5**
(198pp), **Risk Report: August 2026** (186pp), **Claude Fable 5.1 & Claude
Mythos 5.1** (212pp), **Claude Opus 5.5** (230pp), and Google DeepMind's **Gemini 4
Argon Safety & Security Report** (217pp, `google-deepmind/gemini-4-argon`, D70–D71),
**Claude Fable 5.2 & Claude Mythos 5.2** (264pp, D75), Google DeepMind's **Gemini 4
Carbon Safety & Security Report** (94pp, `google-deepmind/gemini-4-carbon`, D76),
**Gemini 4 Neon Safety & Security Report** (74pp, `google-deepmind/gemini-4-neon`, D84), **Gemini 4
Hydrogen Safety & Security Report** (78pp, `google-deepmind/gemini-4-hydrogen`, D85), **Gemini Helium Safety & Security
Report** (81pp, `google-deepmind/gemini-helium`, D86, first printed from a browser; its December 23
edition is an ordinary export, D90),
**Claude Opus 5.6 & Claude Sonnet 5.6** (276pp, D78), **Claude Haiku 5.5** (144pp, D87), **Claude Sonnet 5.5** (148pp, D88), **Claude Opus 4.8** (246pp, D89), **Claude Mythos Preview** (245pp, D91), **Claude Sonnet 5** (146pp, D92), **Claude Opus 4.7** (232pp, D93), **Claude Opus 4.6** (213pp, D94) and **Claude Sonnet 4.6** (135pp, D95), the last four printed from a browser, all convert through the shared pipeline,
and so do five Anthropic risk documents (D79): the December
2026 **Alignment Risk Update** (81pp) and **AI R&D Risk Update** (49pp), the **Claude Mythos
Preview Alignment Risk Update** (59pp), the **Claude Opus 4.6 Sabotage Risk Report** (53pp)
and the **February 2026 Risk Report** (106pp, its July 8 revision). Per-document config supplies manifest roles, section stubs, and narrowly
scoped grammar knobs; generalization fixes live as classes in `pipeline/`, never as
document-instance patches (D38–D48, D62, D67–D68, D70–D71, D75–D79, D84–D95). The Gemini card is the first
DIFFERENT VENDOR and visual grammar (Google Sans, unnumbered style-tier headings,
light header bands, bold `Figure N:` captions, fully ruled tables) — but the SAME
producer (Skia/PDF Google Docs Renderer), so a different producer remains
untested. Phase-4 structural-authority integration is paused. The
immediate task is the shadow table extraction/grid program in
`docs/experiments/13-table-candidate-shadow/`: a raw-rule origin/projection overlay now
composes topology and word ownership for the fully ruled hard set without mutating
extractor claims. Challenge its candidate-conditioned grid, add the missing natural
absent-rule negative and sparse/unruled coverage, preserve style/link semantics,
establish second-platform and different-producer replay, and prove all-card net legacy
deletion before any production adoption. A different producer, clean
bootstrap, every projection, and computed-browser visibility remain later
architectural tests, not implied current capability.

## How a document is produced

The conversion is **mechanical — no LLM transcribes or edits the content** — so
fidelity is reproducible and checkable. Four stages:

1. **Observe** the PDF: PyMuPDF facts (text spans with style flags, links, raw
   footnotes, highlight/chip fills, geometry, raster occurrences, per-page renders) +
   docling table candidates → `cards/<vendor>/<slug>/extracted/`. The PDF is source
   truth; these are pinned, fallible observations.
2. **Assemble** (`pipeline/generate/`): a block compiler builds the document from those
   facts and serializes to `sections/*.md`.
3. **Verify** (`pipeline/verifier/`): independent invariant gates compare output to
   source observations. L2 binds exact internal destinations; P2/F3 independently bind
   every source page/raster and carry exact page/figure/event/asset expectations into
   the rendered DOM; RF1 checks a narrow raw-PDF footnote lane without generator/oracle
   zoning; V1 prevents authored raw HTML from hiding semantic content. Consequence-
   aware T1/FN1 severity blocks critical numbers, dates, units/currencies, negations,
   and comparators even at one or two tokens. Unsuppressed majors fail; typed minors
   route attention. Every scope is explicit and mutation-tested.
4. **Render** (`site/`): Astro stitches `sections/*.md`, makes page markers into PDF
   deep links, footnotes into sidenotes, per-page OG images, md exports (`card.md`,
   one `.md` per top-level section, `llms.txt` index — all with provenance headers
   and, when the text links to other archived documents, a lookup of their
   archive Markdown; the text keeps the publisher's URLs, D80); links to other
   archived documents open the archive's pages, with a ↗ to the original (D80);
   Pagefind search. No typographic rewriting: quotes print exactly as the PDF
   prints them, curly or straight (D73).

## Pipeline modules

Core, run every regen:

| Module | Role |
| --- | --- |
| `verifier/pdftext.py` | page text as printed: restores the spaces a browser's print drops (D86) |
| `verifier/oracle.py` | legacy structured PyMuPDF observations (the historical "oracle") |
| `generate/assemble.py` | oracle facts → typed blocks |
| `generate/tables.py` | table reconstruction (docling structure + oracle geometry) |
| `generate/tagtree.py` | the PDF's structure tree: cell paragraphs, nested lists, soft returns; lines a page cut misfiled |
| `generate/taggrid.py` | merged cells from the PDF's tags: a table takes their row and column spans when every cell's text is accounted for (D91) |
| `generate/columns.py` | boxes side by side, one table cell each, read across pages (D93); tables painted as filled cells without rules (D94) |
| `generate/cellstruct.py` | stitched table cells take their paragraphs, lists, italics and page labels from the tags (D81) |
| `generate/serialize.py` | typed blocks → `sections/*.md` |
| `generate/run.py` | orchestrates assemble → `sections/` |
| `verifier/{invariants,mdproj,norm}.py` | canonical gates · md→facts projection · production text normalization |
| `verifier/l2_links.py` | source-first `/GoTo` occurrence → exact accepted-heading target |
| `verifier/source_inventory.py` | PDF-first page/raster authority (P2/F3) + deterministic final-DOM artifact |
| `verifier/raw_footnotes.py` | zoning-independent numeric footnote occurrence/body authority (RF1) |
| `verifier/{dangling_footnotes,critical_tokens}.py` | output footnote closure · consequence-aware T1/FN1 atoms |
| `verifier/token_diff.py` | T1's token matcher: difflib's exact answer, faster (D83) |
| `verifier/calibrate.py` | run the gates (sections vs oracle) |
| `site/src/lib/{l2-artifact,article-dom,source-projection}.js` | strict artifacts · serialized/final DOM link/page/figure/asset audits |
| `site/src/lib/markdown.js` | production renderer + authored-raw-HTML V1 policy |
| `site/src/lib/archive-links.js` | links to other archived documents → the archive's pages (D80) + their audit; tracked expectation `site/archive-links.json` |
| `pipeline/verify_release.py` | one pinned local fast-release graph over every discovered card + site build |

Not per-regen: `generate/extract_figures.py` (PDF figure images → `assets/figures/` +
`extracted/figures-map.json`; run once when onboarding a document), `verifier/mutate.py`
(mutation-tests gate recall — run when verifier inputs or document canon change), `slice_pages.py` /
`render_region.py` (per-page md slices / zoom crops for the sweeps), `audit_table_seams.py`
(table cross-page seam check).

## Running the pipeline

**Fresh checkout or cloud container (D87).** The docling table caches
(`pipeline/.cache/`) and page renders are gitignored. `run.py` refuses a card whose
sections hold tables when its cache is missing; rebuild it first with
`tables.py <pages>`, using the pages and docling version in that card's `meta.yaml`
(models: `HF_HUB_DISABLE_XET=1`; hosts `huggingface.co`, `us.aws.cdn.hf.co`). Gates,
the site build and the mutation suite do not need it. Behind a proxy the live link
check needs `NODE_USE_ENV_PROXY=1`. Pin `pymupdf==1.28.2` in every command below.

The pipeline targets the document named by the `CARD` env var (`vendor/slug`; default
`anthropic/claude-fable-5` — see `pipeline/cardcfg.py`, D38). Regenerate its markdown
from the PDF, then run the verifier gates (`uv` fetches the Python deps inline —
`pymupdf`, and `docling` for tables):

```sh
env CARD=anthropic/claude-fable-5 uv run --with pymupdf python pipeline/generate/run.py --all
env CARD=anthropic/claude-fable-5 uv run --with pymupdf python pipeline/verifier/calibrate.py WORKTREE

env CARD=anthropic/claude-opus-5 uv run --with pymupdf python pipeline/generate/run.py --all
env CARD=anthropic/claude-opus-5 uv run --with pymupdf python pipeline/verifier/calibrate.py WORKTREE

env CARD=anthropic/risk-report-2026-08 uv run --with pymupdf python pipeline/generate/run.py --all
env CARD=anthropic/risk-report-2026-08 uv run --with pymupdf python pipeline/verifier/calibrate.py WORKTREE

env CARD=anthropic/claude-fable-5-1 uv run --with pymupdf python pipeline/generate/run.py --all
env CARD=anthropic/claude-fable-5-1 uv run --with pymupdf python pipeline/verifier/calibrate.py WORKTREE

env CARD=anthropic/claude-opus-5-5 uv run --with pymupdf python pipeline/generate/run.py --all
env CARD=anthropic/claude-opus-5-5 uv run --with pymupdf python pipeline/verifier/calibrate.py WORKTREE

env CARD=google-deepmind/gemini-4-argon uv run --with pymupdf python pipeline/generate/run.py --all
env CARD=google-deepmind/gemini-4-argon uv run --with pymupdf python pipeline/verifier/calibrate.py WORKTREE

env CARD=anthropic/claude-fable-5-2 uv run --with pymupdf python pipeline/generate/run.py --all
env CARD=anthropic/claude-fable-5-2 uv run --with pymupdf python pipeline/verifier/calibrate.py WORKTREE

env CARD=google-deepmind/gemini-4-carbon uv run --with pymupdf python pipeline/generate/run.py --all
env CARD=google-deepmind/gemini-4-carbon uv run --with pymupdf python pipeline/verifier/calibrate.py WORKTREE

env CARD=google-deepmind/gemini-4-neon uv run --with pymupdf python pipeline/generate/run.py --all
env CARD=google-deepmind/gemini-4-neon uv run --with pymupdf python pipeline/verifier/calibrate.py WORKTREE

env CARD=google-deepmind/gemini-4-hydrogen uv run --with pymupdf python pipeline/generate/run.py --all
env CARD=google-deepmind/gemini-4-hydrogen uv run --with pymupdf python pipeline/verifier/calibrate.py WORKTREE

env CARD=google-deepmind/gemini-helium uv run --with pymupdf python pipeline/generate/run.py --all
env CARD=google-deepmind/gemini-helium uv run --with pymupdf python pipeline/verifier/calibrate.py WORKTREE

env CARD=anthropic/claude-opus-5-6 uv run --with pymupdf python pipeline/generate/run.py --all
env CARD=anthropic/claude-opus-5-6 uv run --with pymupdf python pipeline/verifier/calibrate.py WORKTREE

env CARD=anthropic/claude-haiku-5-5 uv run --with pymupdf python pipeline/generate/run.py --all
env CARD=anthropic/claude-haiku-5-5 uv run --with pymupdf python pipeline/verifier/calibrate.py WORKTREE

env CARD=anthropic/claude-sonnet-5-5 uv run --with pymupdf python pipeline/generate/run.py --all
env CARD=anthropic/claude-sonnet-5-5 uv run --with pymupdf python pipeline/verifier/calibrate.py WORKTREE

env CARD=anthropic/claude-opus-4-8 uv run --with pymupdf python pipeline/generate/run.py --all
env CARD=anthropic/claude-opus-4-8 uv run --with pymupdf python pipeline/verifier/calibrate.py WORKTREE

env CARD=anthropic/claude-mythos-preview uv run --with pymupdf python pipeline/generate/run.py --all
env CARD=anthropic/claude-mythos-preview uv run --with pymupdf python pipeline/verifier/calibrate.py WORKTREE

env CARD=anthropic/claude-sonnet-5 uv run --with pymupdf python pipeline/generate/run.py --all
env CARD=anthropic/claude-sonnet-5 uv run --with pymupdf python pipeline/verifier/calibrate.py WORKTREE

env CARD=anthropic/claude-opus-4-7 uv run --with pymupdf python pipeline/generate/run.py --all
env CARD=anthropic/claude-opus-4-7 uv run --with pymupdf python pipeline/verifier/calibrate.py WORKTREE

env CARD=anthropic/claude-opus-4-6 uv run --with pymupdf python pipeline/generate/run.py --all
env CARD=anthropic/claude-opus-4-6 uv run --with pymupdf python pipeline/verifier/calibrate.py WORKTREE

env CARD=anthropic/claude-sonnet-4-6 uv run --with pymupdf python pipeline/generate/run.py --all
env CARD=anthropic/claude-sonnet-4-6 uv run --with pymupdf python pipeline/verifier/calibrate.py WORKTREE

# the five D79 risk documents, same two commands each
for c in alignment-risk-update-2026-12 aird-risk-update-2026-12 \
         alignment-risk-update-claude-mythos-preview \
         sabotage-risk-report-claude-opus-4-6 risk-report-2026-02; do
  env CARD=anthropic/$c uv run --with pymupdf python pipeline/generate/run.py --all
  env CARD=anthropic/$c uv run --with pymupdf python pipeline/verifier/calibrate.py WORKTREE
done
```

Full generation now prints the pinned, corpus-wide handoff below. After the site
lockfile is installed, this is the preferred fast release command: it discovers the
same cards the site can publish, runs all verifier tests, gates/artifact comparisons
and seams in parallel, then runs the production renderer tests and clean build.

```sh
uv run --python 3.12 --with 'pymupdf==1.28.2' python pipeline/verify_release.py
```

All twenty-five gates pass at **0 unsuppressed majors**, and each has a 0-seam baseline.
The five risk documents' exact acceptances are seam classes only (aird Table 5.A
pp.30–31 ×2, Sabotage Table 6.A pp.31–32, February repeated header pp.11–12 ×2);
every card's current typed minors are in docs/state.md. The figures below describe
the nine published cards.
Fable has 16 exact accepted T1 majors (20 until D79's chip-order fix; 18 until D89): historical
owner-adjudicated visual-order findings and maintainer/source-adjudicated table-order findings under broad owner
authorization. Opus has 3 maintainer/source-adjudicated exact T1 findings; Fable 5.1 has 5
(the pp.159–160 seam attribution of a table row cut mid-cell, and the p.210 code-box
label 'None' stream-order class, D62); Opus 5.5 has 2 (the same p.226 code-box
label class merged with its appendix table's dropped repeated header, D67); Gemini 4
Argon has 3 (the pp.184–185 seam attribution of Table 5.3's cut first row, D71; its five
p.147 column-order entries went stale when D72 rebuilt Figure 3.38 from the PDF's tags);
Fable 5.2 has 2 (the p.259 code-box label class merged with its appendix table's dropped
repeated header, D75); Gemini 4 Carbon has 3 (the pp.33–34 seam attribution of Table 3.2's
cut row, the Argon pp.184–185 class, D76). Risk, Opus 5.6 and Gemini 4 Hydrogen have none
since D89: a table's own header row, printed again on a page it continues on, is now
recognised by the gate and listed as a T1 minor instead of accepted by hand.
The 22 new findings were exposed by removing blanket table demotion, not by changing
card content. A new finding on the same page is not covered, and a stale acceptance
makes a full `WORKTREE` gate fail. Typed minor baselines are fable-5 `L1 34` / `T1 12`;
opus-5 `T1 5`; risk-report-2026-08 `FN1 1` (declared orphan-ref source defect,
D45) / `T1 5`; claude-fable-5-1, claude-opus-5-5 and claude-fable-5-2 `T1 3` each
(repeated-header drops of their multi-page appendix tables); gemini-4-argon `T1 6`
(page-seam displacements) / `TB2 3` (seam-cell advisors); gemini-4-carbon `T1 2`;
and claude-opus-5-6 `T1 7` (four 'o' sub-bullet glyphs, a stitched cut row's seam
attribution, a blocklist URL wrapped at its hyphen) / `TB2 1`. The counts have
fallen as projection and seam-attribution classes removed false minors (D62, D67,
D71, D79, D81).
L2 is clean at 109 Fable, 54 Opus, 66 Fable 5.1 (67 authored occurrences), 84
Opus 5.5, 23 Gemini 4 Argon, 96 Fable 5.2, 36 Gemini 4 Carbon and 130 Opus 5.6 authored destinations, plus
121 Risk Report logical destinations over 123 authored occurrences; source expectations cover all
719 authored occurrences (Fable's June 25 revision
repaired the §7.2.1 'Appendix 9.1' link, D66). Fable's three additional L1 minors are publisher-broken
named destinations, reported even when one uniquely printed heading can be recovered
under R2.
P2/F3 source authority requires 309 pages/151 rendered figures for Fable, 192/100 for
Opus (August 19 revision, D66), 180/14 for Risk, 206/103 for Fable 5.1, 223/109
for Opus 5.5, 212/85 for Gemini 4 Argon, 257/132 for Fable 5.2, 90/48 for Gemini 4
Carbon, and 269/175 for Opus 5.6. The built audit totals 1,938 page markers, 917 rendered
figures, and 927 exact copied raster assets (4,382 ids, 3,601 fragment links), with 0 findings. RF1 is clean at raw reference/definition counts 76/76, 36/36,
93/92, 30/30 (Fable 5.1), 32/32 (Opus 5.5, whose notes 11/12 are set at body size — the
144pt separator opens the region, D67), and 28/28 (Gemini 4 Argon, whose fn 11 tail sits
alone under the separator on p.36, D71), 25/25 (Fable 5.2), 4/4 (Gemini 4 Carbon), and
12/12 (Opus 5.6);
Risk's difference is the exact,
source-hash-bound disposition for the publisher's stray p.126 superscript 18.
These are measured residuals, not permission to ignore drift; re-baseline here only
after an owner-approved fix batch moves them. `calibrate.py` takes a git ref, the
literal `WORKTREE` (the current sections), or an absolute sections directory.
Unsuppressed majors exit 1; malformed/stale acceptance configuration exits 2.
`--report-only` is the explicit diagnostic escape hatch for majors and never masks
acceptance-configuration errors (D49).

Generic `accepted.json` entries are deliberately invalid for L2, P2, F3, RF1, and
V1. P2/F3/RF1 exceptions must use their exact source-bound authority, and L2/V1 allow
no generic exception.

L2 runs only on a complete document graph. After a source or canonical-section change,
regenerate the tracked, hash-bound expectation artifact as part of the full gate:

```sh
env CARD=anthropic/claude-fable-5 uv run --python 3.12 --with pymupdf==1.28.2 \
  python pipeline/verifier/calibrate.py WORKTREE \
  --l2-json cards/anthropic/claude-fable-5/l2-links.json \
  --source-projection-json cards/anthropic/claude-fable-5/source-projection.json
```

CI regenerates both artifacts to temporary paths and requires byte identity with the
tracked files. Site tests independently recompute source, inventory, figure-map,
aggregate canonical, and per-section hashes before trusting any expected target or
event stream; stale, malformed, or incomplete artifacts fail closed.

**Regression scope is the target plus every non-target certified document.** For the
current corpus, a shared-pipeline change therefore requires regenerating and gating
all twenty-five documents. Each non-target's `sections/` must remain byte-identical (`git
diff`) unless a PDF-verified fidelity improvement intentionally moves its canon: the
owner approves those in general (D81) — check every moved hunk against the PDF, revert
any that is not better, and report them before a deploy. This regression net has repeatedly caught real cross-document damage.

After regeneration, run the seam audit for each regenerated document. If verifier
code/inputs or document canon changed, run the seeded mutation suite for the target
and every certified document; 8 trials per class is the current default/calibration
size. The `repoint-link` class preserves a live internal link but changes it to a
different existing heading; L2 must catch what existence-only audits cannot. Current
seed-5 schema-v2 floors separate detection, intended-major severity, and actual major
blocking. Fable's 25 classes / 200 trials are 191 / 184 / 185; Opus's 24 / 192 are
176 / 168 / 171 (re-sampled on the August 19 revision, D66); Risk's 24 / 192 are 173 / 166 / 171;
Fable 5.1's 24 / 192 are 180 / 172 / 172; Opus 5.5's 24 / 192 are 177 / 169 / 169; Gemini 4
Argon's 24 / 192 are 187 / 179 / 179; Fable 5.2's 24 / 192 are 177 / 169 / 171; Gemini 4
Carbon's 24 / 192 are 179 / 171 / 173; Opus 5.6's 24 / 192 are 182 / 174 / 175 (its ST1/ST2
misses are bullets on table pages, which ST skips by design; `flatten-chip` is inapplicable
on all but Fable: no chips). Across 1,736 trials the totals are 1,622 detected, 1,552
intended-major, and 1,566 major-blocked. D78's projection classes (table text literal,
multi-backtick code spans, numbered cell lists, quoted directives) left every certified replay
byte-identical, fable-5-1 and Argon on their moved canon too; fable-5's held every count and
re-sampled only its hide-prose sites (one paragraph fewer). D76's two verifier fixes (S1 checks every manifest body colour; a numbered
heading is not an ordered item) raised Opus drop-bold 6→7, Fable 5.1 drop-bold 5→7 and Argon
item-to-paragraph 6→7; every other certified replay held byte-identically. V1/P2/F3/L2 and
every critical T1/FN1 class are 8/8 wherever
eligible; misses concentrate in ST1/ST2/ST3, L1, S1, and ordinary advisory word swaps.
The strict artifacts combine independent per-class runs with the final hide-image/V1
refresh. Hosted mutation run
[31929996953](https://github.com/malob/ai-system-cards/actions/runs/31929996953)
replayed all 584 trials on deployed HEAD `3d7b851`; downloaded artifacts normalized
with key-sorted `jq` match the committed baselines exactly. The steps took 12m54s for
Opus, 20m05s for the Risk Report, and 37m36s for Fable. The earlier run
[31928741823](https://github.com/malob/ai-system-cards/actions/runs/31928741823)
was cancelled only because Fable exceeded the old 30-minute timeout; the 45-minute
follow-up completed the unchanged floor. Hosted fast-release / Pages run
[31929997079](https://github.com/malob/ai-system-cards/actions/runs/31929997079)
also succeeded for `3d7b851`, so phase 3 is deployed and certified. Canonical sections
and the byte-identical built site did not change. D58 pauses further phase-4
integration and pulls the isolated table-candidate experiment forward. D59 records
its typed source-word alignment slice: 10 cases on nine pages, 790 PDF words and 274
reviewed cell labels; 43 changes across four tables, three natural no-ops, and three
fail-closed cases under deterministic two-run replay and 17/17 new tests. It remains
shadow research. D60 records the raw-rule origin/projection follow-up: 274/274 ranges
and 790/790 words derived across the ruled set, joint resolution of Opus p.56 table 1
and raw Fable p.95, 12/12 root plus 10/10 source-reopening tests, and an independent
9/12 verdict of commit shadow yes / production no. Neither slice has any hosted,
deployed, production, card-content, or site-output effect.
Classes use independent digest-derived RNG streams, so adding one cannot resample the
others:

```sh
# Repeat for every document in the regression scope.
env CARD=anthropic/claude-fable-5 python3 pipeline/audit_table_seams.py

# The mutation suite on every certified document, one after another (about 7
# minutes). Stops, and exits nonzero, at the first card that fails.
( for b in docs/experiments/05-mutation-testing/results-{anthropic,google-deepmind}-*.json; do
  env CARD="$(jq -r .card_id "$b")" uv run --python 3.12 --with pymupdf==1.28.2 \
    python pipeline/verifier/mutate.py --per-class 8 --seed 5 \
    --baseline "$b" --json "/tmp/mutation-$(basename "$b" | sed 's/^results-//')" || exit 1
done )
```

Each run uses up to 8 worker processes, so run cards one at a time (D83;
10–70 s per card on the owner's machine). `--jobs N` changes
that, never the results. `--reference` re-reads the PDF and uses difflib itself
on every trial; after a change to `token_diff.py` or `calibrate.SourceFacts`,
both must write the same file. It shares the scheduling, so after a change to
how `mutate.py` runs trials, compare against the previous code instead
(`docs/experiments/26-mutation-suite-speed/{trace_run,compare}.py`). A run fails
if any of the card's files, its sections included, changes while it is going.

Build and serve the site:

```sh
cd site && pnpm install && pnpm dev   # local dev (search needs a production build)
pnpm test                             # exports, inventory, raw-HTML policy, L2/P2/F3 DOM
pnpm build && pnpm preview            # dist/ + link/page/figure/asset audit + Pagefind
```

`.github/workflows/verify.yml` derives its card matrix from the same repository
inventory the site publishes, then runs the unit suite, every discovered card's full
gate + tracked L2/source-projection freshness checks + seam audit, the export/inventory/
hash-bound article-DOM tests, and a clean site build with link/page/figure/asset audits directly
on pull requests and non-main branch pushes. A synthetic-fourth-card test prevents
site/CI inventory drift. On `main`, the Pages workflow calls that same workflow and
will not build/deploy until it passes. Mutation sensitivity is a separate baseline-
aware relevant-change push/pull-request, weekly, and manual workflow because it is
intentionally slower. Pushing to `main` deploys to GitHub Pages via Actions — never
push without explicit owner request (D13), except a card that meets the owner's
publishing rules (D88).

## Adding (or generalizing for) a document

The site picks up any new system card or safety report under
`cards/<vendor>/<slug>/` automatically. The procedure proven across the five current
documents is:

Manual setup is acceptable when it records genuine document-specific judgment, such
as visual roles or editorial section boundaries. Automate derived observations and
make reviewed inputs explicit; do not optimize away a small setup step without
measured conversion leverage. The current section stubs mix reviewed plan input with
generated output. Separating that plan is useful secondary cleanup, not the immediate
table task and not a mandate to automate editorial decisions.

1. Create `cards/<vendor>/<slug>/` with `source.pdf` and a `meta.yaml` (copy the
   existing field shape; `source_pages` is read by the pipeline). That `meta.yaml`
   makes the card discoverable by both the site and the full-gate CI matrix; never add
   a separate workflow literal. Record the publisher's pointers as `canonical_urls`
   (every `anthropic.com/<doc-slug>` that redirects to these bytes; required for a
   CDN-hosted source, `[]` if none) and, when other cards cite an earlier print, its
   SHA-1 under `prior_revisions` (look for them among `inventory.md`'s unresolved prints, D92): links between archived documents open the
   archive's pages from these facts and the bytes' SHA-1 (D80; step 6 checks them).
2. **Census the signals** (pymupdf probe over all pages: text colors, fill colors,
   fonts, per-page counts) and author `style-manifest.yaml`: every recurring hex gets a
   role from the fixed vocabulary (D39) — verify ambiguous ones against page renders,
   never guess. Same hex, different card, different role is NORMAL (D39). Set
   `document: toc_pages` (the PDF's own contents pages; one whose last entries stand above
   the first body text is not listed: that part is recognised, D95). No chips → `chips: {}`.
   A template whose headings are not all numbered by depth (Google DeepMind's) declares
   `headings:` style tiers and `document: heading_source: outline` (D70); cross-check the
   generated headings against the PDF outline. Other template knobs from D70–D71:
   `link_text_resolution: geometry`, `cell_fit_breaks`, `header_rows_by_fill`,
   `cell_run_restyle`, a `highlight` fill role with a declared class, and
   `tagged_tables` (D72): Google Docs PDFs are TAGGED (Table/TR/TD/P), and the tags
   settle tables docling misses, in-cell paragraphs and soft returns (U+200B line
   ends), and rows cut by a page break (same TR index; an untagged continuation is
   recognised by shape, D76). Deliberate returns inside transcript/turn boxes (a line
   whose successor's first word would have fit) are default behaviour (D77). A
   paragraph cut by a page break where the outgoing line ends a sentence is joined when
   the PDF's own tags say it is one paragraph (D78); a box holding many paragraphs across
   a page cut needs `bubble_page_continuation: true` (the risk report, opus-5-6, opus-4-8, mythos-preview). A row cut
   by a page break in several cells takes `cell_page_marks: true` (opus-4-8, mythos-preview, D89): each cut
   cell gets an invisible `<!-- cell p.N -->`, so T1 compares both halves with their own
   pages and no reading-order entry has to be accepted. On every
   tagged card, whatever its knobs, stitched table cells take their inner structure from the
   tags (D81). A document PRINTED FROM A BROWSER (creator `Mozilla/…`, producer `Skia/PDF`
   without 'Google Docs Renderer') has no outline and no tags beyond links and figures: leave
   out `heading_source` and `tagged_tables`, and give every heading style a `headings:` tier,
   which L2 then reads its heading inventory from (D86). Look at every table and box
   as rendered before the sweep: on such a card wrong header columns and split messages
   have passed every gate (D93). A tinted box of quoted prose takes the fill role
   `quote-box`.
   A tier can require `bold: true` and `numbered: true` (a heading in body type) and take its
   depth from the printed number with `level: number` (D92). An earlier Google Docs export of
   the same document, if one is still online, is an independent check of words and headings.
3. Extract candidate observations: oracle (auto-cached per-document on first run), page renders
   (`pdftoppm -png -r 150 source.pdf extracted/pages/p`), figures (`pdfimages -p -png`
   + `extract_figures.py` — note the `-p`), docling tables (`tables.py <pages>` with
   candidate pages from a rule-line scan, then REMOVE pages whose rules are box
   borders — transcript and prompt boxes on a candidate page become phantom tables
   (fable-5 p.43 during the D66 re-onboarding); chart-page false positives are
   harmless — docling returns 0 tables). Pin the docling version with
   `--with docling==<version>` and record it in `meta.yaml`: the cache is
   gitignored, and a newer docling changes table structure on unchanged pages.
   These are claims about the PDF, not self-authorizing truth.
4. **Establish source authority.** Observe every page and raw raster with
   `source_inventory.py`; review cover/TOC/blank and duplicate-draw proposals against
   the PDF; commit an exact `source-inventory.json` bound to the source SHA-256,
   PyMuPDF version, observer schema, and repeated observation. Every occurrence is
   required by default (`docs/experiments/31-sonnet-5-5-sweep/propose_inventory.py`
   drafts the file and lists duplicate draws and images the PDF crops: a chart cut over
   two pages is shown whole on the site, so its other pieces need `allow-skip`, D88; a chart the PDF crops to one part is cut the same way by a
   `figure_crops` entry, whose pixels the gate reads from the PDF's own clip, D95).
   Do not copy `toc_pages` or `figures-map.json` into exclusions:
   the gate challenges those generator claims. If RF1 finds a genuine publisher
   artifact, add only the exact source occurrence to
   `source-footnote-dispositions.json`; never widen RF1 to keep the gate green.
5. Create `sections/*.md` stubs from the PDF's bookmark TOC: one file per top-level
   section, `<!-- source: source.pdf pages AAA-BBB -->` headers, split >40pp sections
   at page-top subsection boundaries. Non-overlapping ranges when sections start on
   fresh pages (the shared-page machinery only engages for mid-page boundaries).
6. Run assemble + the card diagnostic (`CARD=… run.py --all` /
   `calibrate.py WORKTREE`), iterate to 0 unsuppressed majors, and generate both
   `l2-links.json` and `source-projection.json`. L2 must bind every source
   `/GoTo` occurrence to an exact accepted heading or a declared R2 source defect; its
   source/canonical hashes must match current bytes. P2/F3 must bind every source page,
   raw raster, disposition, map/asset claim, and ordered final-DOM event. Fix CLASSES
   in `pipeline/`, never instances. After every fix, regenerate and gate the target
   plus every non-target certified document; inspect every diff, and require non-target
   byte identity unless a PDF-verified canon improvement was explicitly approved.
   Once the canon is final, run `cd site && node scripts/archive-link-inventory.mjs
   --check-live --update --out <scratch dir>` (D80). The live check probes every
   distinct URL form any card cites for an archived document, plus each card's
   source URL, declared pointers (both anthropic.com forms), earlier prints and
   their pointers, and requires each to serve exactly the print it should (CDN key,
   storage MD5, or with `--fetch-sources` the downloaded SHA-1; a PDF of unknown
   identity is inconclusive). It also probes every cited anthropic.com pointer the
   archive does not resolve: one serving an archived print is an undeclared identity
   (declare it), and a document-like one that cannot be checked is inconclusive.
   Failures exit 1 and block `--update`; `--accept-inconclusive` lets one run pass
   a known dead link to a document the archive does not hold (still listed). It
   cannot vouch for a URL form nobody cites yet — that is checked when a citation
   first appears. `--update` then rewrites `site/archive-links.json`, the tracked
   expectation the site tests and built audit enforce, and prints every change by
   kind (identity, added, count, changed representation, removed from canon, LOST);
   review them and the `inventory.md` table of document links the archive does not
   host (every unresolved PDF, CDN file and document-like pointer: a citation of
   this card in an unfamiliar URL form belongs in its identities), then commit the
   file with the card. Re-onboarding a revision (D66): when the old source was a
   CDN print, `--update` refuses until that SHA-1 is in `prior_revisions` (a
   storage object has no per-print URL; a move between hosts follows the old
   source's kind); a LOST identity or citation needs `--accept-removals`; and a
   hand-reviewed page anchor into the card (`REVIEWED_MUTABLE_PAGE_ANCHORS` in
   `archive-links.test.js`, keyed by the target's SHA-1) must be re-checked
   against the new page.
7. Run the pinned corpus-wide `pipeline/verify_release.py`; it owns all card gates,
   artifact freshness, seams, site tests, and the clean build. If verifier/renderer
   code, source authority, or document canon changed, run the strict 8-trial, seed-5
   schema-v2 mutation suite across every certified document. The new card's baseline
   (`docs/experiments/05-mutation-testing/results-<vendor>-<slug>.json`) is generated on
   its final canon and needs its own row in `.github/workflows/mutations.yml` (the one
   per-card workflow literal). Compare each class with the sibling cards' baselines: a class
   far below them means a gate is blind to this source, not that the card is clean (D86). Then run the two agent sweeps (latest rulebooks: Anthropic system
   cards `docs/experiments/34-mythos-preview-sweep/rulebook.md`, or `docs/experiments/38-sonnet-4-6-sweep/rulebook.md` for a browser print; Anthropic risk documents
   `docs/experiments/25-risk-batch-sweep/rulebook.md`; Google DeepMind cards
   `docs/experiments/29-gemini-helium-sweep/rulebook.md`) to convergence.
8. Verify the production preview: the hash-bound article-DOM lane must preserve every
   authored link/target and source-bound page/figure event; copied source PDF/PNG bytes
   must be exact; the full page must have a closed, unique fragment graph. Check the
   document page, sidenotes, turns, exported Markdown, search, and responsive behavior.
   V1 rejects authored raw HTML with known browser-hidden semantics, but computed CSS,
   clipping/occlusion, and viewport visibility still require this inspection.
9. **Rendered visual pass before certification (replaces the owner scroll, D69).**
   The sweep stack verifies per-page CONTENT from markup; it is demonstrably weak on
   what only shows once rendered — cross-element overlap (page-marker smear),
   intra-cell typography tiers, bubble scoping, seam artifacts, a pill that is
   correct markup but renders split (opus-5.5 p.98, caught by the owner in the
   curated review of 2026-09-28). Run experiment 19's pass on the production build
   (`docs/experiments/19-rendered-visual-pass/README.md`):
   - **DOM layout audit** (`docs/experiments/23-opus-5-6-sweep-round1/dom_audit.py`,
     exits 1 on any problem; it also checks every shown original-link companion is
     drawn and focusable and follows the page's first page-anchored link to another
     archived document, D80 — so run it on the card under review AND on each card
     `inventory.md`'s page-anchored table lists as citing it) at ~1340px, 1680px
     (sidenotes on) and 375px: overlapping
     gutter page labels, sidenote collisions (with each other, labels, body text),
     horizontal page scroll, content wider than the column outside a scroll
     wrapper, broken images.
   - **Construct screenshots** of every table, box and code block with its caption
     (`shoot.py`), split across reviewer agents who compare each against the PDF
     page render(s) for visual-only defects. Any flagged screenshot goes to the
     orchestrator for class fixes and re-shoot.
   - **One PDF | live | new composite per certified-canon hunk** (`hunks.py`).
   The owner sees only those composites, any flagged screenshot the orchestrator
   cannot settle against the PDF, and genuine judgment calls — not a full scroll.
   This applies to same-family (Google Docs export) cards; a new producer or visual
   grammar gets a full owner scroll again until the pass is re-calibrated on it.
   Certification evidence is not permission to push; the no-push rule still applies.

## Process rules

- **Commit early and often, without asking** — standing authorization from the
  owner (D12). Commit at milestones and decision points so git history is
  queryable; imperative, concise messages.
- **Never push** — pushes happen only on explicit owner request, or for a card that
  meets every one of the owner's publishing rules (D88); push to main
  also triggers the Pages deploy (D13).
- **Record decisions in decisions.md when they're made**, not at session end —
  sessions can compact or die at any time. Append-only; supersede, don't rewrite.
- **Rewrite state.md before stopping** or after any milestone. It's a snapshot;
  git and decisions.md are the history.
- **Experiments** live in `docs/experiments/NN-name/` with a README (question,
  method, result, conclusion) and committed scripts — re-runnable from the writeup
  alone.
- **Sub-agent findings must land in files**, never only in conversation.
- **Diff-per-fix (D25):** `sections/` is git-tracked. After every fix:
  regen → `git diff` the output → confirm the expected change AND scan for
  unexpected ones (regression catch) → preview-check if renderer-visible →
  commit pipeline + output together. Never hand-edit generated files.
- **Do not weaken source authority with generic acceptance.** `accepted.json` may not
  contain L2, P2, F3, RF1, or V1. Use an exact source-bound inventory/disposition only
  where that invariant defines one; L2 and V1 permit no generic exception.
- **Never rewrite the verifier calibration corpus** — the pre-fix git refs (`f60899a`,
  `fb483fb`) and the retired `tools/` / old `sections/` (removed in D28, intact in git
  history); the gates calibrate against those refs (D5). The *working-tree*
  `cards/*/*/extracted/` carries only what the current process uses — the figure map,
  image inventory, and page renders (D36); dead v1 extraction artifacts were removed
  (recoverable from the refs, regenerable from `source.pdf`).
- **Fresh-session test:** these docs must let a cold session continue correctly.
  If they didn't orient you, fixing them is part of your task.
- **Look at the page when data is ambiguous** (owner-encouraged): per-page
  renders live at `cards/*/*/extracted/pages/p-NNN.png` — Read them to resolve
  anything the structured extraction leaves unclear, and `open` them for the
  owner when discussing a page.
- **Never gate on the owner for visual verification** (owner feedback
  2026-06-10): after each fix batch, verify in the rendered DOM/preview and
  page renders YOURSELF, then run the convergence loop — regen → re-slice →
  re-sweep (affected pages + rotating sample) → triage → fix → repeat. The
  owner sees only editorial decisions and converged results, not per-fix
  demos.
