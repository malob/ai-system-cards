# Codex review of the mutation-suite speed work (2026-12-22)

Asked for by the owner before the branch is merged. Codex CLI 0.179.0 ran
`gpt-6.3-astra` at xhigh effort (as printed by the run), read-only, on
`e1268d8..1fd03a3`. Its verdict was "do not merge yet"; the fixes are in
`a9f0dae` and the commit after it.

## Verdicts

Each finding was checked against the code, and reproduced where that is noted.

| # | finding                                             | severity | verdict                      |
| - | --------------------------------------------------- | -------- | ---------------------------- |
| 1 | the new verifier test fails on a clean checkout     | high     | real, fixed                  |
| 2 | workers can read different gate configurations      | medium   | real, fixed                  |
| 3 | parallel `--reference` races on a cold oracle cache | medium   | real, fixed                  |
| 4 | the comparison can certify a wrong or partial run   | medium   | real, fixed, evidence redone |
| 5 | quadratic memory on endlessly repeating text        | medium   | real, fixed                  |
| 6 | a worker or renderer can die without failing a run  | low      | rejected                     |
| 7 | the documented all-card loop swallows failures      | low      | real, fixed                  |
| 8 | a reused `TokenMatcher` returns stale matches       | low      | real, fixed                  |

**1. Clean checkout.** Reproduced by deleting the oracle cache. This would have
failed the unit-test job that every deploy waits for. The first extraction
returns footnote numbers as integers; every later read of the cache returns
strings. The runner now fills the cache and then reads it back
(`read_oracle_pages`), so trials always see what a cached gate run sees, and the
test starts from an empty cache each time. No gate result depended on the
difference.

**2. Different configurations.** The run now takes one digest of every file of
the card and of the oracle cache before it reads anything. Each worker checks it
before its first gate, and the run checks it again at the end, in reference mode
too. An edit to `toc_pages` one second or four seconds into a real run now stops
it with no results. This is stricter than the old suite, which kept going when
sections changed under it. The check covers the card's files, not the verifier's
own code: each process loads that in its first moments, as before.
Tests: `RunInputTests`.

**3. Cold-cache race.** Not hit in three attempts, but plain from the code. The
cache is now written before any worker starts, in both modes. Test:
`test_the_oracle_cache_is_complete_before_any_worker_starts`.

**4. The comparison.** All four false passes were real. The scripts now record,
inside the process that ran the gates, a digest of the section text those gates
read, next to the findings it produced; they write nothing for a failed run, tie
the trace to its results file, check the trial count, compare as strict JSON, and
fail on any difference from the baseline. Tests: `test_compare.py`. Because the
first round's evidence had this gap, the old code was recorded again on all 15
cards and compared again (README, Evidence).

**5. Memory.** Reproduced (80 MiB at 6,144 tokens). If the common runs together
outgrow the two texts four times over, the matcher drops them and uses difflib's
loop throughout; the same input now needs 0.3 MiB. The archive's cards stay near
0.5 times, so nothing changes for them. The tests run with and without the cap,
so small repetitive inputs still exercise the fast path. Test:
`test_endlessly_repeating_text_keeps_no_index_and_stays_exact`.

**6. A death after the last answer.** Rejected. In the cases described, every
trial's complete findings had already arrived, so no verdict rests on anything
missing. The old suite did not check how its renderer exited either; it noticed a
death only if it still needed an answer, and so does this one. Killing a worker or
a renderer that still owes one stops the run with an error and no results
(checked for both).

**7. The loop.** Reproduced in bash and zsh. The loop now runs in a subshell that
exits with an error at the first failing card. Test: `DocumentedCommandTests`, which
runs the command out of `CLAUDE.md`.

**8. Reuse.** Reproduced. Nothing reuses a matcher today, but it inherits methods
that allow it, so changing either text now drops the index. Test:
`test_a_reused_matcher_forgets_the_old_sequences`.

**From its other notes.** Reference mode now makes the end-of-run check too (2).
The oracle cache is still trusted by file name rather than tied to the PDF, as it
was before this work; it is worth its own fix. `--reference` shares the
scheduling with the fast path, so it cannot vouch for that part; only the
comparison with the old code does, and `CLAUDE.md` now says so. The two
whole-suite tests are skipped in the hosted unit-test job, which does not install
the site's packages; they run locally in `verify_release.py`, and the hosted
mutation workflow runs the whole suite itself.

## The review, as received

### Findings introduced by these commits

#### 1. High — The new verifier test fails on a clean checkout

**`pipeline/verifier/test_mutation_runner.py:32–40,53`**

On a cache miss, `oracle.extract()` returns footnote dictionaries with integer keys. It writes them to JSON, which converts those keys to strings. The second `read_facts()` reads that JSON.

Consequently, `assert facts == read_facts()` fails even when no gate modified anything.

I reproduced this on `anthropic/aird-risk-update-2026-12` using the actual PDF and an in-memory cache. All 25 finding-list comparisons passed, then the final assertion failed. With a warm cache, the entire test passed.

This should break the clean verifier-unit-tests job in `.github/workflows/verify.yml:30–44`, which the site build requires.

**Confidence: very high. Reproduced.** Compare against a deep copy of the original facts, or canonicalize both observations identically.

#### 2. Medium — Workers can silently use different gate configurations

**`pipeline/verifier/mutate.py:1155–1165,1176–1178,1197–1210`**

Each spawned process imports `cardcfg` independently. Its `TOC_PAGES`, `SOURCE_PAGES` and `EXPECTED_PAGES` are established at import time. The parent shares the PDF observations, but never verifies that workers imported the same configuration.

I simulated a change from `toc_pages: [2]` to `toc_pages: []` between two workers starting on the AI R&D update. The inventory and baseline used the original setting. The second worker used the changed setting.

Three previously passing `split-item` trials became major-blocking trials because the worker included the TOC. The class's baseline regression check still passed.

The old serial runner imported this configuration once.

**Confidence: high. Reproduced with simulated file reads and real spawned workers, gates and rendering.** Freeze the configuration for the run or verify a common input digest in every worker.

#### 3. Medium — Parallel `--reference` races on a cold oracle cache

**`pipeline/verifier/mutate.py:1201–1208`, `pipeline/verifier/calibrate.py:245–246`**

With `--reference --jobs 3` and no `oracle.json`, multiple workers can enter `oracle.extract()` concurrently. One creates and truncates the cache file while another sees that it exists and reads it before the write finishes.

The reader raises `JSONDecodeError`. The old serial runner had one cache initializer. The new default path also initializes it once, but reference mode bypasses that protection.

The whole-suite test runs the fast path first, conveniently warming the cache before testing reference mode.

**Confidence: high. Reproduced the failing interleaving with an in-memory cache.** Initialize the cache once before launching reference workers, or publish it atomically.

#### 4. Medium — The comparison can certify incomplete or different experiments

**`docs/experiments/26-mutation-suite-speed/trace_run.py:28–47`, `compare.py:41–57`**

There are several concrete false passes.

- `trace_run.py` writes its trace in `finally`, including after failure. Two failed reruns can leave matching empty traces alongside matching old results files. `compare.py` exits zero and reports **−1 trials**. I reproduced this.
- Changing a result boolean from `true` to `1` passes Python's equality comparison and is reported as identical. I reproduced this too.
- Baseline differences are printed but never affect the exit status, even when a detection verdict changes.
- The trace does not bind findings to the actual mutated text. I found a real collision on the AI R&D update. `drop-negation` trials 5 and 6 remove different occurrences of `not` in `01-introduction.md`, at offsets 4330 and 4916. Their complete finding lists and result details are identical. Running one twice in place of the other would pass this comparison.

**Confidence: very high. Reproduced.** Record successful completion, bind each trace entry to the mutation identity and text digest, validate trace counts against results, and enforce strict JSON types.

#### 5. Medium — The new release matcher has quadratic memory consumption on repetitive input

**`pipeline/verifier/token_diff.py:48–68`**

Consider two identical token lists constructed as `(["0"] * 31 + ["1"]) * n`. The aligned blocks produce `15n² + 2n − 1` stored runs, despite the correct final answer being one equal opcode.

I measured the following on Python 3.12.

| Tokens per side | Stored runs | Peak traced memory |
|---:|---:|---:|
| 2,048 | 61,567 | 8.94 MiB |
| 4,096 | 246,015 | 35.59 MiB |
| 6,144 | 553,343 | 80.27 MiB |

At 80,000 tokens that becomes approximately 94 million tuples. The old matcher can be very slow on this input, but its dynamic-programming search does not retain all those runs.

**Confidence: high. Reproduced at the sizes shown.** Bound the run index and fall back to difflib when it becomes excessive. This is a resource regression, with no incorrect opcode demonstrated.

#### 6. Low — A worker or renderer can die without failing the run

**`pipeline/verifier/mutate.py:1116–1117,1137–1139,1180–1182`**

I terminated both real Node renderers immediately after their first valid responses in a two-worker, one-trial run. The baseline and trial ran on separate workers. The runner returned successfully and reached the results writer.

The same injected death failed the old serial runner because it needed the renderer for another request.

I also reproduced a Python worker dying after returning its final result. The executor marked itself broken, but shutdown returned normally. Killing it while a result was outstanding correctly raised `BrokenProcessPool`.

**Confidence: high. Reproduced.** All required findings had arrived in the successful cases. I found no evidence of an incomplete trial being counted as complete. Explicitly check renderer termination if abnormal shutdown must invalidate the run.

#### 7. Low — The documented all-card command swallows failures

**`CLAUDE.md:301–305`**

The new loop ends a failed mutation command with `|| break`. In zsh, the loop consequently returns zero even if the first suite exits 2. Subsequent cards never run.

**Confidence: certain. Reproduced.** Preserve the failing exit status.

#### 8. Low — Reusing `TokenMatcher` returns stale matches

**`pipeline/verifier/token_diff.py:39–42`**

The inherited `set_seq1`, `set_seq2` and `set_seqs` methods invalidate difflib's caches but leave `_runs` unchanged.

Starting with two lists of 31 `"x"` tokens, then calling `set_seq2(["y"] * 31)`, produces an `equal` opcode. Difflib produces `replace`.

**Confidence: certain. Reproduced.** The current T1 call site constructs a fresh matcher, so this does not affect today's release gate. Rebuild the index on sequence replacement or explicitly disallow reuse.

### Input changes and pre-existing weaknesses

- **PDF consistency.** The new final check at `mutate.py:1209–1211` correctly rejects a lasting change relative to either L2's or RF1's recorded digest. A temporary disappearance during a trial followed by restoration went unnoticed in my simulated fast-path run. Reference mode failed on that same disappearance. Reference mode also skips the final digest check entirely, so a change after its last observation can pass. The old serial runner likewise lacked a final check.
- **The oracle cache remains unbound to PDF content.** `oracle.py:493–495` trusts an existing cache by pathname. Both paths can agree on stale oracle observations. This predates the commits, as does L2's separate hash-then-open operation.
- **Other mutable files remain live inputs.** Acceptances, footnote dispositions, style information and figure data can change during a run. The serial implementation already had several such reads. The independently imported configuration in finding 2 is the new regression.
- **Existing result-writing behavior is unchanged.** Recall regressions are checked after writing results. A failed run can also leave an earlier output file in place.

### What held up

**T1's actual release-gate call site.** I found no opcode or tie-break divergence. I compared 157,728 windows against Python 3.12's `SequenceMatcher` and compared the old and new T1 findings on all 15 cards.

- The alignment proof works at both window edges. At most 15 tokens precede the next aligned start, leaving 16 tokens in any 31-token run.
- Clipping correctly intersects both windows along the same diagonal.
- `covered` skips only starts already inside a maximal run on that diagonal.
- The sorted-list exit uses strict `<`, preserving equal-length tie candidates.
- The fallback preserves difflib's iteration order and strict improvement rule. Both implementations use no junk predicate and `autojunk=False`.

**Trial selection and aggregation.** All 2,799 planned trials matched the serial sampling logic and committed file/site records. Futures remain associated with their submitted trials and are consumed in plan order. Outstanding worker failures propagate. I found no gate mutating shared `SourceFacts`, cross-trial renderer contamination, or temporary-directory reuse.

**Inventory findings.** None are dropped. Their ordering does change when inventory findings exist, because `mutate.py:1262,1284` appends them after the other findings. I reproduced the ordering difference and identical fingerprint multisets. Inventory findings are unsuppressible majors, so both versions rejected that baseline.

**Title guard.** The old expression necessarily encounters `# ` at string start or immediately after `-->\s*`. Both regexes use the same whitespace semantics and neither is global or sticky. Embedded comment terminators can produce extra guard matches without hiding real matches. All seven cards tests passed, along with 393,231 direct replacement comparisons covering every UTF-16 code unit, comment variants and the 15 cards.

**Reference coverage.** `--reference` genuinely selects difflib and restores per-call L2/RF1 observation. It still shares the new planning, multiprocessing, aggregation and renderer orchestration. It therefore cannot independently validate those changes. Furthermore, `test_mutation_runner.py:99–128` skips both whole-suite tests when site dependencies are absent, as they are in the verifier-unit-tests CI job.

I independently compared the old Python implementation, fast mode and reference mode on the smallest card using 24 mutations plus baseline. All 103 findings and the resulting JSON agreed. I used real spawned workers and Node rendering with in-memory substitutes for scratch and output files to respect the read-only constraint. I did not replay all 2,799 complete gate runs. No files were modified.

**Verdict — Do not merge yet. The matcher is convincing at T1's current call site, but the clean-checkout test failure and worker input inconsistency need fixing first.**

## The request

```text
Review four commits in this repository: `git diff e1268d8..1fd03a3` (branch mutation-suite-speed). Review only what those commits change. Do not modify anything; you are in a read-only sandbox.

Background. This repository converts AI-lab safety PDFs into Markdown and checks the result with "gates" (pipeline/verifier/). `pipeline/verifier/mutate.py` is a mutation suite: it plants one error in a finished card, runs every gate on the damaged copy and records whether the error was detected and would block a release. These commits make the suite much faster. They claim that every trial still runs every gate in full, that every gate decides exactly what it decided before, and that no result changes. The write-up is docs/experiments/26-mutation-suite-speed/README.md. Treat its claims as things to disprove, not as facts.

Try hardest to break these:

1. pipeline/verifier/token_diff.py. TokenMatcher must return exactly what difflib.SequenceMatcher(a=..., b=..., autojunk=False) returned at the same call site before (see `git show e1268d8:pipeline/verifier/invariants.py`), for every input, tie-breaks included. Is the claim that any common run of at least 2*BLOCK-1 tokens contains a whole aligned block right at every window edge? Is clipping a maximal run to a window right? Is the per-diagonal "covered" skip right? Is the early exit from the sorted run list right? Is the fallback scan identical to difflib's? Are the junk and autojunk settings the same as before? The release gate itself uses this code (invariants.t1_text), so a mistake weakens the gate, not just the suite. Fuzz it if you can: Python 3.12 with PyMuPDF is at <scratchpad>/venv/bin/python (use -B).

2. Anything shared between trials or worker processes that one trial could change for another (calibrate.SourceFacts, module globals, caches, the renderer process, temporary directories, files on disk read by several workers).

3. Any way a run can report success, or write a results file, after a worker or renderer dies, a trial is lost or mis-ordered, an exception is swallowed, a finding from the source inventory is dropped, or source.pdf or another input changes partway. Compare with what the old serial code did in each case.

4. site/src/lib/cards.js. LEADING_TITLE_POSSIBLE guards LEADING_TITLE. Is there any input where the old pattern matched (and so changed the text) and the guard now skips it? Consider \s semantics, the ^ anchor, string start, regex statefulness and comments that themselves contain "-->" or "# ".

5. Whether --reference really runs the old path, and whether the tests and the comparison scripts in docs/experiments/26-mutation-suite-speed/ would actually catch a divergence. Say where they would pass wrongly.

Also report any other correctness bug these commits introduce.

For each finding give: a short title; severity (high, medium, low); file and line; the concrete input or sequence of events that goes wrong and what happens; how sure you are, and whether you reproduced it. Separate bugs introduced by these commits from ones that were already there. Do not pad the list: if an area holds up, say so and say what you checked. End with a one-line verdict on whether the branch is safe to merge.
```
