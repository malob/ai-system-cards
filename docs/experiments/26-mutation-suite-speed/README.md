# Experiment 26 — making the mutation suite fast (2026-12-21)

**Question.** The mutation suite had become the slowest step before publishing.
Can it be made much faster while every trial still faces every real gate, and
every result stays the same?

**Answer.** Yes. All 15 cards now take about seven minutes, one after another,
instead of about 90. Every card writes the same results as before, and all
2,799 trials produce the same complete list of findings, in the same order, as
the old code. No trial, class or gate was removed or narrowed.

## What the suite does

It tests the checkers, not the documents. It takes a finished card, plants one
deliberate error (a changed number, a dropped "not", a link pointed at the
wrong heading, a missing figure), runs the whole release gate on the damaged
copy, and records three things: did the right check notice, did it call the
error serious, and would the release have been stopped. There are 25 kinds of
error and up to eight trials of each, so about 190 full gate runs per card.

## Where the time went

One gate run of the old code, after the first, measured by timing every stage
with nothing else running in the suite (`claude-fable-5` is the largest card,
the AI R&D update the smallest):

| part of one trial                          | claude-fable-5 | AI R&D update |
| ------------------------------------------ | -------------: | ------------: |
| T1's word-by-word comparison (`difflib`)   |  2.79 s (73%)  |  0.09 s (40%) |
| rendering the page and auditing it (Node)  |  0.63 s (16%)  |  0.06 s (27%) |
| every other gate, and parsing the sections |  0.39 s (10%)  |  0.07 s (30%) |
| re-reading the PDF's facts                 |  0.03 s  (1%)  |  0.004 s (2%) |
| **total**                                  |   **3.85 s**   |  **0.23 s**   |

Each run also reads the PDF three independent ways before the first trial:
24 s on `claude-fable-5` (10.6 s of it the source inventory hashing every
image), 1.8 s on the small card. Starting Python takes 0.1 s, and Node was
already kept alive between trials.

So the suite was slow for two reasons: one comparison took most of every trial,
and the trials ran one at a time on a machine with 18 cores.

## What changed

**1. The word comparison finds the same answer faster**
(`pipeline/verifier/token_diff.py`; 2.8 s → 0.02 s on `claude-fable-5`).
T1 compares the PDF's words with the card's words using Python's `difflib`,
which repeatedly asks for the longest run of words the two share. To answer, it
visits every occurrence of every word on the other side, and "the" occurs
thousands of times. The replacement keeps `difflib`'s algorithm and changes
only how that one question is answered:

- Cut the PDF's words into blocks of 16. Any shared run of 31 words or more
  must contain one whole block, wherever it starts. So looking up each block
  and extending each hit in both directions finds every long run there is.
- If the longest run in the current window has at least 31 words, all its
  rivals were found too, and `difflib`'s tie-break (earliest in the PDF, then
  earliest in the card) is applied to all of them.
- If not, `difflib`'s own search runs on that window, which is now small.
- Text that repeats itself endlessly would have a long run for every pair of
  repeats. Past a fixed limit the blocks are dropped and `difflib`'s own search
  does all the work, as before. No card comes near the limit.

Experiment 17 looked at the same cost and gave up, because it tried to trim the
input before calling `difflib`: that needs a delicate guard to stay exact, and
saves little when differences sit near both ends. Speeding up the inner
question needs no guard and does not care where the differences are. The
release gate uses the same code, so the suite still tests the real gate.

**2. Trials run side by side** (`--jobs`, by default one per CPU up to 8).
Each worker process has its own renderer. All trials are chosen up front with
the same random draws in the same order, so the number of workers cannot change
a result. The verdicts are worked out in one place, in the original order.

**3. The PDF is read once per run.** L2's and RF1's readings and the extracted
page facts are taken once and handed to every worker; without this each worker
would spend 14 s repeating them on the largest card. The three readings happen
at the same time, and trials start while the source inventory is still hashing
images; its findings are added to every trial's before any verdict. Ordinary
gate runs (`calibrate.py`) still read the PDF afresh every time.

Because several processes now read the card, the run takes a digest of all its
files first. Every worker checks it before its first gate and the run checks it
again at the end, so an edit part-way (to the PDF, a section or the
configuration) stops the run with no results.

**4. The renderer skips a pattern that cannot match** (`site/src/lib/cards.js`;
0.14 s of 0.63 s per render on `claude-fable-5`). A regular expression that
removes a document's own title tried every pairing of page markers before giving
up, and no current card has such a title. It is now tried only if `# ` opens
the text or follows a comment, which it needs in order to match. The built site
is byte-identical before and after (3,283 files).

## Why the results mean the same thing

Every trial still runs every gate, in full, over the whole damaged card, and
the whole page is still rendered and audited. Nothing is skipped because "this
mutation could not affect it". What is shared between trials is only what the
gates read from the PDF, which a change to section text cannot alter. The
source inventory never sees section text; it was already run once per card.

`--reference` runs the plain path: every trial re-reads the PDF and uses
`difflib` itself. It checks those two shortcuts. It shares the scheduling, so it
cannot vouch for that; the comparison with the old code below does.

## Evidence

Machine: Apple silicon, 18 cores (6 performance), macOS. "Before" is the old
code (`e1268d8`, where the suite and gates are still those of `fcf8cb1`) in its own
checkout, serial, four cards at a time. "After" is `a9f0dae` at its default of 8
workers, one card at a time. Both started without an oracle cache, like a fresh
checkout.

| card                                                  | trials | before |  after | results   | findings  | baseline  |
| ----------------------------------------------------- | -----: | -----: | -----: | --------- | --------- | --------- |
| anthropic/aird-risk-update-2026-12                    |    192 |   50 s |    8 s | identical | identical | identical |
| anthropic/alignment-risk-update-2026-12               |    199 |   84 s |   14 s | identical | identical | identical |
| anthropic/alignment-risk-update-claude-mythos-preview |    152 |   57 s |    8 s | identical | identical | identical |
| anthropic/claude-fable-5-1                            |    192 |  302 s |   35 s | identical | identical | identical |
| anthropic/claude-fable-5-2                            |    192 |  506 s |   43 s | identical | identical | identical |
| anthropic/claude-fable-5                              |    200 | 1118 s |   56 s | identical | identical | identical |
| anthropic/claude-opus-5-5                             |    192 |  413 s |   37 s | identical | identical | identical |
| anthropic/claude-opus-5-6                             |    192 |  791 s |   46 s | identical | identical | identical |
| anthropic/claude-opus-5                               |    192 |  322 s |   33 s | identical | identical | identical |
| anthropic/risk-report-2026-02                         |    168 |  135 s |   15 s | identical | identical | identical |
| anthropic/risk-report-2026-08                         |    192 |  664 s |   28 s | identical | identical | identical |
| anthropic/sabotage-risk-report-claude-opus-4-6        |    160 |   54 s |    9 s | identical | identical | identical |
| google-deepmind/gemini-4-argon                        |    192 |  644 s |   35 s | identical | identical | identical |
| google-deepmind/gemini-4-carbon                       |    192 |   80 s |   16 s | identical | identical | identical |
| google-deepmind/gemini-4-neon                         |    192 |   58 s |   14 s | identical | identical | identical |
| **all 15**                                            |   2799 |   88 m |  6.6 m |           |           |           |

The old code is faster on an idle machine than these times suggest: the profile
above implies about 800 s for `claude-fable-5`, which took 946 to 1,384 s in
practice. The new code took it 40–67 s, depending on what else was running.

- *results*: the results file, before against after, and *baseline*: the
  committed `05-mutation-testing/results-*.json` against the new results. Both
  as strict JSON.
- *findings*: for each trial, a digest of the section text its gates read and
  of its complete ordered list of findings, recorded in the process that ran them
  (`trace_run.py`, `compare.py`). This is much stricter than the results file,
  which keeps only verdicts and one count per trial.

**This evidence was taken twice.** The first round (at `08187ac`) recorded the
findings but not the text they came from, and a review by Codex pointed out that
two trials with the same findings could then have changed places unseen. After
the review's fixes, the old code was recorded again on all 15 cards with that
text, and the new code compared with it: the table above. In the first round, too,
every card's results and findings were identical.

At `fcf8cb1` three committed baselines were slightly stale: their cards' text
had changed since they were recorded, which moved one sampled site label in each
and no verdict. The old code wrote the same new labels, and `main` had refreshed
the files independently (`fc4dac9`). Nothing was re-baselined for this
experiment.

Also checked:

- `--reference` against the fast path: results file and findings identical on
  the smallest card and the largest (145 s).
- `token_diff` against `difflib`: identical on all 15 cards' full word streams,
  on every pair of texts up to 8 words from a two-word vocabulary and up to 5 from
  a three-word one (1.17 million cases), and on about 7,000 random cases chosen to
  provoke ties (`test_token_diff.py`). Codex separately found no difference in
  157,728 windows.
- No gate modifies the shared PDF facts: compared before and after two trials of
  every class on all 15 cards.
- 4, 6, 8, 12 and 18 workers write byte-identical files. On `claude-fable-5`
  they took 61, 47, 44, 40 and 45 s, so more than 8 mostly burns CPU.
- Killing a run leaves no worker or renderer behind. A baseline that does not
  pass, a renderer that cannot start, a worker or renderer killed while it still
  owes an answer, and a PDF or configuration file edited mid-run each stop the run
  with an error and write no results.

## Review

Codex (`gpt-6.3-astra`) reviewed the finished branch and advised against merging
it as it stood. It confirmed that the word comparison is exact, and found seven
real problems around it, one of which would have failed the next deploy's tests.
All seven are fixed with tests; an eighth finding was rejected.
[codex-review.md](codex-review.md) has the review and each verdict.

## Deliberately left alone

- **Trials, classes and gates.** Unchanged. At this speed there is no reason to
  thin them out.
- **Skipping a gate, or reusing part of one, per trial.** Caching the parts
  that depend only on unchanged sections or on the PDF would save perhaps
  another 20%. It would also replace "every trial runs everything" with an
  argument to maintain for each gate.
- **Skipping unchanged cards in CI.** It would save machine time but not much
  waiting, since cards already run in parallel, and a wrong rule would silently
  skip a check.
- **Splitting a card's classes across hosted jobs.** The parallel suite uses
  all of a hosted runner's CPUs, so this would mostly repeat the setup and the
  PDF reading. The hosted time has not been measured: that needs a push. The
  45-minute limit stays until it has been.
- **Image bytes in L2's and RF1's PDF reading.** Both ask PyMuPDF for page text
  in a form that also decodes every image, then discard the images. Not asking
  for them gives identical facts on all 14 cards and cuts 14 s to 4 s on
  `claude-fable-5`, in every ordinary gate run too. But an image drawn in the
  middle of a line could change how a future PDF's text is grouped, so it is a
  change to what a gate observes and needs its own decision.

## Reproduce

```sh
# from a checkout of the code to measure, once per card, before and after
env CARD=anthropic/claude-fable-5 uv run --python 3.12 --with pymupdf==1.28.2 \
  python docs/experiments/26-mutation-suite-speed/trace_run.py \
  <checkout> <out dir> --per-class 8 --seed 5
python docs/experiments/26-mutation-suite-speed/compare.py <before> <after>
```
