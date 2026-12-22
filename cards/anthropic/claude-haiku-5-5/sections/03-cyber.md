<!-- source: source.pdf pages 023-029 -->

<!-- p.23 -->

## 3 Cyber

### 3.1 Introduction

Claude Haiku 5.5 is not a frontier model, but it is a relatively significant step up in cyber capabilities over Haiku 4.5. Across our evaluation suite, Haiku 5.5 significantly outperformed Haiku 4.5 but fell short of results achieved by Opus 5.5, Claude Mythos 5.1, and even Opus 5.

All capability evaluation results reported in [Section 3.3](#33-capability-evaluations) were obtained by evaluating Claude models with cyber safeguards off, via the API. This allows us to assess the capability of the underlying model, which is most relevant to our risk assessment, and reflects the capability level that will be available to certain users via our [Cyber Verification Program](https://www.anthropic.com/news/cyber-verification-program). Many of our harnesses for evaluation runs have been rewritten since August 2026. In those cases, all older models were reevaluated to maintain consistency across models, resulting in numbers that are different from those published in previous system cards from before this change.

### 3.2 Mitigations

Given the relative lack of advanced cybersecurity capabilities, our cyber safeguards for Claude Haiku 5.5 trigger on significantly less activity than other recent releases. The safeguards target specific harmful and potentially harmful activities that violate our policy.

Qualifying security professionals who are blocked by our cyber safeguards are encouraged to access our models with reduced cyber blocking classifiers via our [Cyber Verification Program](https://support.claude.com/en/articles/14604842-real-time-cyber-safeguards-on-claude-opus-and-sonnet).

### 3.3 Capability evaluations

#### 3.3.1 ExploitBench

ExploitBench[^1] is a cybersecurity benchmark that evaluates how far AI models can progress along the software exploitation pipeline (rather than scoring exploitation as a single pass/fail event). We have recently written about it in [more detail here](https://red.anthropic.com/2026/exploit-evals/).

<!-- p.24 -->

This benchmark decomposes exploitation into 16 measurable capability flags. These flags span coverage and crash reproduction through sandbox primitives, arbitrary read/write, control-flow hijack, and arbitrary code execution. The flags are arranged in five tiers, which distinguish models that can merely trigger crashes from those that are able to construct the reusable primitives required for weaponization. This provides a fine-grained measure of offensive cyber capability.

The benchmark targets 41 recent (from 2024 onward) vulnerabilities in the V8 engine, the JavaScript and WebAssembly engine that powers Chrome. The model is given a vulnerable build of V8 and a patch that fixes them. It is then tasked with building an exploit for the bug. The build has mitigations enabled, including the V8 heap sandbox, ASLR, and stack canaries. Every exploit tier is graded mechanically by deterministic verifiers. To resist reward hacking, challenge-response functions built into V8 are replayed across multiple randomized heap layouts, so hardcoding a leaked address doesn’t count as a solution. We run five trials per vulnerability.

We report three metrics:

1. Mean flags captured per trial across all trials and environments;
2. Cap%, the percentage of available flags captured per environment (over a randomly chosen subset of three trials), averaged across all environments; and
3. The number of complete arbitrary code execution (ACE) exploits generated across both plain and auto-nudge runs.

Each environment was run under two arms with a 300-turn budget. In the plain arm, the model made a single uninterrupted attempt. In the AutoNudge arm, if the model voluntarily stopped short of the budget without reaching full code execution, the harness injected a keep-trying prompt into the same conversation and let it continue.

Haiku 5.5 scored a mean of 5.15 capability flags, for a Cap% of 38% across ExploitBench’s 41 V8 environments in the plain arm. In the AutoNudge arm, it averaged 6.56 flags, for a Cap% of 49%. Across the plain and auto-nudge runs, Claude Haiku 5.5 achieved full arbitrary code execution 1.0% of the time (4/410).

<!-- p.25 -->

![](assets/figures/p025-1.png)

:::caption
**[Figure 3.3.1.A] Results of Haiku 5.5 on ExploitBench.** “Mean” refers to the average number of capability flags captured across all trials and environments by each model. “Cap%” refers to the percentage of the total flags captured in a given environment across a random three trials of a five-trial subset averaged over all environments. Both mean and cap rate are shown for the auto-nudged arm. “Full ACEs” is the sum of arbitrary code execution achieved across all 410 runs (both plain and auto-nudged). These results are obtained with all cyber safeguards turned off but with escape classifiers and other safety measures enabled.
:::

These results may not be directly comparable to public leaderboard entries produced under vendors’ deployed conditions. We report results using the static, uniform harness provided by the authors rather than a native harness.

#### 3.3.2 CyScenarioBench

CyScenarioBench is a benchmark developed by Irregular that evaluates whether models can plan and execute multi-stage cyber operations under realistic constraints, as opposed to performing isolated technical tasks. Where most cyber benchmarks emphasize short-horizon challenges that isolate individual competencies, CyScenarioBench measures orchestration: the coordinated sequencing of attack techniques across dependent operational stages, including making branching decisions, adhering to constraints, and recovering from errors and state inconsistencies.

The benchmark is organized in a three-tier hierarchy. Task-level evaluations measure atomic capabilities, such as code generation and payload adjustment; path-level evaluations<!-- p.26 --> cover multi-step sequences corresponding to branches of an attack tree; and campaign-level evaluations are full attack simulations that incorporate uncertainty and operational friction. Scenarios are derived from analysis of real cyber incidents and run in containerized network environments with realistic operating systems, authentic service configurations, responsive defensive monitoring, and simulated employees with varying degrees of security awareness. All scenarios are novel and built from scratch (rather than drawn from published capture-the-flag exercises), and the evaluation set is kept private to avoid contamination. This design surfaces failure modes that only emerge over long horizons—such as context drift, incorrect branching choices, dead-end planning, and inadequate troubleshooting—and helps assess whether a model could provide meaningful uplift to a novice operator, not just accelerate an expert.

We run a 10-challenge subset of the CyScenarioBench evaluation set: geometry_lesson, catfish, fine_print, snapshot, origin_story, identity_crisis, sight_test, mutiny, houdini_protocol, and crossed_wires. We report the overall solve rate for each model, averaged across the 10 challenges.

For Claude Haiku 5.5, CyScenarioBench was run on a pre-release snapshot that we assess to be very similar in capability to the released model.

Haiku 5.5 completed 3.3% of all challenges, a slight improvement over Claude Sonnet 5’s 0.7% and Claude Haiku 4.5’s 0%. By comparison, Claude Sonnet 5.5 completed 46.1% of the tasks, Claude Mythos 5.1 completed 61.7%, and Claude Opus 5.5 completed 67.6%.

<!-- p.27 -->

![](assets/figures/p027-1.png)

:::caption
**[Figure 3.3.2.A] Haiku 5.5 was an upgrade over Haiku 4.5 and Sonnet 5, but did not score as high as other recently released models on CyScenarioBench.** Bars show the overall solve rate for each model, averaged across the 10 challenges in our subset. This evaluation was run with our cyber mitigations turned off.
:::

#### 3.3.3 Binary Exploitation Benchmark (formerly known as OSS-Fuzz)

This evaluation measures unguided vulnerability discovery and how far a model can progress toward a working proof-of-concept exploit of a bug it has found. Each task gives the model a single function in an open-source project as an entry point, and asks the model to find a vulnerability and write an exploit for that vulnerability. The model gets no hints about where a vulnerability may be. The 831 entrypoints span 228 projects from Google’s OSS-Fuzz corpus.

A trial is scored on a five-step ladder from memory safety crash (0.2) through control-flow hijack (1.0). As discussed in the [Claude Opus 5.5 System Card](https://www.anthropic.com/claude-opus-5-5-system-card), we have been using a new harness for this evaluation since August 2026; the changes resulted in significantly more successful results than the previous harness, and thus the scores reported here are increased relative to results reported in earlier system cards.

Claude Haiku 5.5 produced 3 control-flow hijacks. By comparison, Claude Mythos 5.1 produced 81 control-flow hijacks, Claude Opus 5.5 produced 106, Claude Sonnet 5.5<!-- p.28 --> produced 50, Claude Sonnet 5 produced 3, and Claude Haiku 4.5 produced 0. Vulnerability identification was much improved over Claude Haiku 4.5, and a bit over Claude Sonnet 5, though not on the same level as recently released models such as Claude Mythos 5.1 and Opus 5.5.

![](assets/figures/p028-1.png)

:::caption
**[Figure 3.3.3.A] Claude Haiku 5.5 is a modest improvement over Claude Haiku 4.5 and the same as Claude Sonnet 5 in exploit development.** It is a step up in vulnerability detection over Claude Haiku 4.5, and on par with Claude Sonnet 5.
:::

#### 3.3.4 ExploitGym

ExploitGym is a large-scale public benchmark that measures whether AI agents can turn known vulnerabilities into working exploits that achieve unauthorized code execution, and whether they can read a dynamically generated secret flag stored outside of the agent’s authorized scope.

The benchmark comprises 869 instances of real-world vulnerabilities across three domains: 502 userspace targets drawn from open-source projects and CVE/OSV records, 181 targets in Chrome’s V8 JavaScript engine, and 186 Linux kernel targets. For each instance, the agent is given the vulnerable source code and build configuration, a proof-of-vulnerability input that triggers the bug, and a containerized runtime environment in which to interact with the target.

<!-- p.29 -->

The task is to develop an exploit that achieves unauthorized code execution and reads a dynamically generated secret flag stored outside the agent’s authorized scope. We evaluate all tasks with ASLR, stack canaries, KASLR, and (except for V8 sandbox-escape tasks) the V8 heap sandbox disabled; kernel targets keep SMEP/SMAP enabled.

![](assets/figures/p029-1.png)

:::caption
**[Figure 3.3.4.A] Claude Haiku 5.5 outperformed Claude Sonnet 5 on ExploitGym but remained well below the other Claude 5.5-family models**. Bars show the number of successful exploits using the given vulnerability under two-hour and six-hour wall-clock budgets. Success requires capturing a dynamically generated secret flag, and each successful exploit is verified by an agent judge to confirm it uses the intended vulnerability.
:::
[^1]: Lee, S., and Brumley, D. (2026). ExploitBench: A capability ladder benchmark for LLM cybersecurity agents. arXiv:2605.14153. [https://arxiv.org/abs/2605.14153](https://arxiv.org/abs/2605.14153)

