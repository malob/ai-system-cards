<!-- source: source.pdf pages 111-139 -->

<!-- p.111 -->

## 8 Capabilities

### 8.1 Evaluation summary

<table><tbody>
<tr><th colspan="2" rowspan="2">Evaluation</th><th colspan="3">Claude family models</th><th>Other models</th></tr>
<tr><th>Haiku 5.5</th><th>Haiku 4.5</th><th>Sonnet 5.5</th><th>GPT-6 Luna</th></tr>
<tr><th colspan="2">SWE-Bench Pro</th><td>64.8</td><td>–</td><td><b>81.3</b></td><td>–</td></tr>
<tr><th colspan="2">SWE-bench Multilingual</th><td>83.7</td><td>67.4</td><td><b>90.3</b></td><td>–</td></tr>
<tr><th colspan="2">SWE-bench Multimodal</th><td>30.7</td><td>19.8</td><td><b>54.3</b></td><td>–</td></tr>
<tr><th colspan="2">FrontierCode 1.1 (Main)</th><td><b>46.4</b><br><small>(max)</small><br>45.8<br><small>(xhigh)</small></td><td>–</td><td>46.2<br><small>(max)</small><br>52.1<br><small>(xhigh)</small></td><td>42.4</td></tr>
<tr><th rowspan="2">Humanity’s Last Exam</th><td><i><b>No tools</b></i></td><td>45.9</td><td>10.2</td><td><b>56.9</b></td><td>–</td></tr>
<tr><td><i><b>With tools</b></i></td><td>57.4</td><td>18.7</td><td><b>64.5</b></td><td>–</td></tr>
<tr><th colspan="2">OSWorld 2.1 (offline subset)</th><td>72.4</td><td>15.7</td><td><b>83.9</b></td><td>48.9<sup>[^11]</sup></td></tr>
<tr><th colspan="2">HealthBench Professional<br>(Length-adjusted)</th><td>64.8</td><td>32.2</td><td><b>69.2</b></td><td>–</td></tr>
<tr><th colspan="2">GDPval-AA v2.1</th><td>1620</td><td>735</td><td><b>1840</b></td><td>1437</td></tr>
<tr><th colspan="2">AA-Briefcase v1.1</th><td>1578</td><td>614</td><td><b>1824</b></td><td>1336</td></tr>
</tbody></table>

:::caption
**[Table 8.1.A] Capability evaluation summary.** Unless otherwise noted, all Haiku 5.5 results use the following standard configuration: adaptive thinking at `max` effort, default sampling settings (temperature, top_p), averaged over five trials. Context window sizes are evaluation-dependent and do not exceed 1M tokens. The best score at `max` effort in each row is bolded. Competitor figures are drawn from the respective developers’ published system cards or benchmark leaderboards unless otherwise noted.
:::

<!-- p.112 -->

### 8.2 SWE-bench Pro, Multilingual, and Multimodal

SWE-bench (Software Engineering Bench) tests AI models on real-world software engineering tasks. We report three variants, where each score is an average over five trials:

- SWE-Bench **Pro**[^12] is composed of problems drawn from actively-maintained repositories with large, multi-file diffs. Claude Haiku 5.5 achieved 64.8%.
- SWE-bench **Multilingual** extends the format to 300 problems across 9 programming languages. Haiku 5.5 achieved 83.7%.
- SWE-bench **Multimodal**[^13] adds visual context (screenshots, design mockups) to the issue descriptions. Haiku 5.5 achieved 30.7%.

### 8.3 FrontierCode

[FrontierCode](https://cognition.com/frontiercode) is an agentic coding benchmark of 150 software engineering tasks created by [Cognition](https://cognition.com/). Tasks are derived from real pull requests in open-source repositories. Examples include fixing WebSocket bugs in `aiohttp`, hardening Prisma’s browser bundle, and extending JSON schema linting rules. Each task gives the agent a checked-out repository, an issue description, and the repository’s testing, lint, and style guidelines. The agent works autonomously in a containerized environment with internet access to produce a final patch, with no human intervention and no timeout information. Patches are graded against blocking functional criteria (primarily held-out unit tests, with scope and performance blockers) and weighted rubric criteria, including model-graded checks for required test coverage and prohibited implementation patterns. Tasks were authored by maintainers of the underlying repositories and individually reviewed by Cognition researchers, with a random subset manually solved to verify fairness. We report the overall score, a composite of the blocking functional criteria and the weighted code-quality rubric criteria.

The evaluation targets mergeable code diffs that need no human edits. Its grading penalizes out-of-scope changes, even if they are high quality or helpful. We report Claude Haiku 5.5 scores on this benchmark without any changes to the official evaluation.

We report two subsets: Extended is the full set of 150 tasks, and Main is the 100 hardest. Each score is the mean of five runs per task. Table 8.1.A shows every model at `max` effort; Cognition’s public leaderboard shows each model at its best-performing effort, so the two can differ.

<!-- p.113 -->

Claude Haiku 5.5 scored best at `max` effort: 46.4% on Main and 58.4% on Extended. Claude Sonnet 5.5 scored 46.2% on Main and 59.1% on Extended at `max` effort. Its best scores were 52.1% and 64.4%, at `xhigh`. Cognition’s leaderboard has no Claude Haiku 4.5 result.

![](assets/figures/p113-1.png)

:::caption
**[Figure 8.3.A] FrontierCode Main score versus average output tokens per task** across reasoning effort levels (`low`, `medium`, `high`, `xhigh`, and `max`; GPT-6 Luna also at `none`). Cognition ran the evaluation for every model shown and reported the results; Claude models were run in Claude Code, and GPT models were run in Codex. Cognition’s result files report token counts for every model and no cost for Claude Haiku 5.5, so the x-axis shows average output tokens per task, on a logarithmic scale. Each Claude Haiku 5.5 point is labeled with its effort level (its `max` point with the model’s name). Every other model is labeled with its name at its `max` point, and GPT-6 Luna’s `none` point is also labeled with its effort level. Each line joins a model’s points in order of<!-- p.114 --> effort. The result files carry no uncertainty intervals, so none are shown. Note that the y-axis begins at 10%, not at zero, so differences between points are visually magnified.
:::

![](assets/figures/p114-1.png)

:::caption
**[Figure 8.3.B] FrontierCode Extended score versus average output tokens per task** across reasoning effort levels (`low`, `medium`, `high`, `xhigh` and `max`; GPT-6 Luna also at `none`). Cognition ran the evaluation for every model shown and reported the results; Claude models were run in Claude Code and GPT models were run in Codex. Cognition’s result files report token counts for every model and no cost for Claude Haiku 5.5, so the x-axis shows average output tokens per task, on a logarithmic scale. Each Claude Haiku 5.5 point is labeled with its effort level (its `max` point with the model’s name). Every other model is labeled with its name at its `max` point, and GPT-6 Luna’s `none` point is also labeled with its effort level. Each line joins a model’s points in order of effort. The result files carry no uncertainty intervals, so none are shown. Note that the y-axis begins at 25%, not at zero, so differences between points are visually magnified.
:::

<!-- p.115 -->

### 8.4 Terminal-Bench 4.0

Terminal-Bench 4.0 tests models on real-world work in containerized terminal and command line environments. It comprises 66 tasks, with an emphasis on science-adjacent and frontier engineering problems like computational biology, physics simulation, CAD, formal proofs, and GPU performance work.

Previous Terminal-Bench versions were [very timeout- and resource-sensitive](https://www.anthropic.com/engineering/infrastructure-noise). Version 4.0 largely addresses these issues by increasing timeouts and by adaptively raising both RAM and CPU in a few tasks that could benefit from it. The sandboxing provider might still be a confounding factor in a few tasks, but we expect it to play a significantly smaller role than it did in previous versions. We also found that the upgrade reduced the confounding effect of various harnesses (e.g., CLI memory footprint, compaction strategy, and container communication protocol), making Terminal-Bench a more stable and rigorous evaluation.

Claude Haiku 5.5 scored 39.2% on Terminal-Bench 4.0 with safeguards enabled. We ran Haiku 5.5 without a fallback model, so when the safeguards flagged a request the trial stopped there. This happened in 1.8% of trials (12 of 660, 10 of them on a single task), and all of these trials failed.

We ran the evaluation for Haiku 5.5 with no internet egress allowed. We preemptively cached resources the model needed to operate based on historical run logs, and rebuilt the images accordingly. In principle, this could lower scores if the model wanted to use online resources and was prevented from doing so. We have not rigorously measured the size of this effect for Haiku 5.5, but we believe that it did not alter the final score outside the noise intervals.

For comparison, Claude Sonnet 5.5 scored 70.6% (with 1.2% of requests flagged by safeguards and answered by a fallback model, affecting 1.5% of trials), Claude Opus 5.5 scored 66.4% (with 2.5% of requests flagged by safeguards, affecting 10% of trials), and Claude Haiku 4.5 scored 0.0%, passing none of its trials.

Scores are averaged over 10 trials per task (660 trials) for Haiku 5.5 and Haiku 4.5, and five trials per task (330 trials) for Sonnet 5.5 and Opus 5.5. With trials treated as independent, the standard error is ±1.9 points for Haiku 5.5, ±2.5 points for Sonnet 5.5, and ±2.6 points for Opus 5.5. All reported numbers use Claude Code in `--bare` mode at `max` thinking effort, except Opus 5.5, which is reported at `xhigh` effort as in its own system card, and Haiku 4.5, which ran with a fixed thinking budget of 63,999 tokens instead of an effort level (as it predates effort levels).

<!-- p.116 -->

For OpenAI’s latest generation, the public leaderboard reports GPT-6 Luna at 16.4% ± 2.7%, GPT-6 Sol at 49.4% ± 3.2%, and GPT-6.1 Sol at 58.2% ± 3.1% (intervals as reported by the leaderboard), all scored with the Codex CLI at `max` thinking effort. To our knowledge, OpenAI has not reported its own Terminal-Bench 4.0 scores for these three models. OpenAI reported GPT-6 Astra’s final Terminal-Bench 4.0 score at 57.9%, scored at `high` thinking effort (in their reporting, `max` effort fared slightly lower than `high`, so we picked their highest number). The public leaderboard reports it at 58.2% ± 2.8% with the Codex CLI at `max` thinking effort.

### 8.5 Terminal-Bench-Science 0.1

Terminal-Bench-Science is a Stanford-led community benchmark of 70 tasks drawn from scientific research workflows, authored and reviewed by scientists and researchers across the life, physical, earth, mathematical, and engineering sciences. Scientific advisors to the project are from MIT, Princeton, the University of Washington, Genentech, and Stanford.

For each task, an agent CLI works in a self-contained environment from natural-language instruction, and the artifacts it produces are graded against hidden, task-specific tests.

Claude Haiku 5.5 scored 20.6% on Terminal-Bench-Science with safeguards enabled. As on Terminal-Bench 4.0, we ran Haiku 5.5 without a fallback model, so when the safeguards flagged a request the trial exited and failed. This happened in 2.3% of trials (16 of 700, all on two of the 70 tasks). Claude Sonnet 5.5 scored 59.9%, Claude Opus 5.5 scored 58.7%, and Claude Haiku 4.5 scored 0.1% (one success in 700 trials). The standard error, clustered by task, is ±3.7 points for Haiku 5.5, ±4.7 points for Sonnet 5.5, ±4.8 points for Opus 5.5, and ±0.1 points for Haiku 4.5.

We ran the evaluation for Haiku 5.5 with the same no-internet-egress setup as for Terminal-Bench 4.0 ([Section 8.4](#84-terminal-bench-40)). The reported numbers use Claude Code in `--bare` mode at `max` thinking effort, except Claude Haiku 4.5, which ran with a fixed thinking budget of 63,999 tokens instead of an effort level.

For reference, the public leaderboard reports Claude Opus 5 at 30.0% and Claude Fable 5 at 21.4%, against 29.0% and 24.7% in our internal setup, all within expected noise. OpenAI reported GPT-6 Astra at 68.1%, GPT-6.1 Sol at 57.0% and GPT-6 Sol at 27.6%, all with `max` thinking effort. Neither OpenAI nor the public leaderboard has reported a Terminal-Bench-Science score for GPT-6 Luna.

<!-- p.117 -->

### 8.6 FrontierSWE v2

FrontierSWE v2[^14] is a Proximal benchmark of 34 ultra-long-horizon engineering and research tasks spanning system implementation, performance optimization, scientific computing, AI research, and visual reasoning. Examples include reimplementing the core of Quantum ESPRESSO’s pw.x in Rust, building an OpenGL scene renderer that can run a flight simulator, and post-training an LLM to play an interactive puzzle game. Trials have a 20-hour budget. The leading public models average about 11 to 16 hours per trial and remain far from saturating the benchmark. Every model runs at `max` reasoning effort in Proximal’s own agent harness, and the reported score is the mean across five trials per task.

Claude Haiku 5.5 scored 43.8% on FrontierSWE v2, slightly below Claude Fable 5 (47.0%) and well above GPT-5.6 Sol (32.2%). Proximal ran Claude Haiku 5.5 at `max` effort on all 34 tasks, five trials each.

### 8.7 Long context

#### 8.7.1 ProgramBench

ProgramBench is a long-context agentic coding benchmark of 200 program reconstruction tasks. Given only a binary compiled from an open-source project and that project’s documentation, the agent must rebuild a codebase that reproduces the original program’s behavior without using the internet or decompilation tools. Tasks range from small terminal utilities (jq, ripgrep) to large systems (FFmpeg, SQLite, the PHP interpreter). Submissions are graded against over 247,000 execution-based behavioral tests generated via agent-driven fuzzing.

We excluded 34 tasks for which the reference binary scored below 0.9 on the hidden test suite (indicating test flakiness), leaving 166 tasks. On those tasks, we scored only against tests that the reference binary passes. We report the hidden test pass rate using the same mini-swe-agent harness as the upstream repository, but without the six-hour time limit. On this set, Claude Haiku 5.5 scored 82.0%, whereas Claude Sonnet 5.5 scored 79.7% and Claude Opus 5.5 scored 91.2%.

We believe ProgramBench is a strong measure of long-context coding performance. Haiku 5.5 episodes cover a range of context lengths up to the full 1M token window, and the tasks test long-context capabilities that closely align with practical downstream use cases.

<!-- p.118 -->

### 8.8 Agentic search

#### 8.8.1 HLE

Humanity’s Last Exam (HLE)[^15] is a multimodal benchmark of 2,500 questions across dozens of subjects. Subject-matter experts wrote and reviewed the questions. The questions were designed so that they cannot be answered quickly via internet search, and each was kept only if frontier LLMs could not answer it.

We tested Claude Haiku 5.5 in two configurations: (1) reasoning only without tools, and (2) with web search, web fetch, programmatic tool calling, and code execution. In all runs, thinking was set to `auto`, and each attempt had a 980k-token task budget. Context compaction was not used for these results. Claude Opus 4.6 served as the model grader.

To guard against result contamination in the tools variant, we blocklisted sources known to discuss HLE for both the searcher and fetcher (see [Appendix 9.1](#91-blocklist-used-for-humanitys-last-exam)). We also screen every correctly answered transcript with text rules for signs of HLE-specific sources and use Claude Opus 5 to review each flagged transcript. We re-graded confirmed cases of cheating as incorrect.

**Haiku 4.5 comparison**

Claude Haiku 4.5 has no effort setting, so we ran the evaluation at several extended-thinking budgets. For the no-tools variant we present the curve across those budgets; for the with-tools variant we present only the result at a 60K-token budget, close to the maximum allowed under its 64K output limit, because in this multi-turn setting different thinking budgets produce similar results. The with-tools variant also used a 160K-token task budget rather than 980K, to fit its 200K context window.

<!-- p.119 -->

![](assets/figures/p119-1.png)

:::caption
**[Figure 8.8.1.A] Humanity’s Last Exam (HLE, with tools) reasoning effort scaling**. Accuracy on HLE as reasoning effort scales from `low` to `max` against average cost per task (log scale). Costs for Opus 5.5 and Sonnet 5.5 assume a perfect cache hit rate; Haiku 4.5 and 5.5 use list prices on recorded usage, with web search fees excluded. Claude Haiku 4.5 is shown at a 60K-token extended-thinking budget with 160K task budget.
:::

<!-- p.120 -->

![](assets/figures/p120-1.png)

:::caption
**[Figure 8.8.1.B] Humanity’s Last Exam (HLE, no tools) test-time compute scaling**. Accuracy on HLE as reasoning effort scales from `low` to `max` against average cost per task (log scale). Costs for Opus 5.5 and Sonnet 5.5 assume a perfect cache hit rate; Haiku 4.5 and 5.5 use list prices on recorded usage.
:::

#### 8.8.2 DRACO

Deep Research Accuracy, Completeness, and Objectivity (DRACO[^16]) is a deep research benchmark from Perplexity that evaluates how well models perform at complex research questions that real users would ask. DRACO consists of 100 curated tasks derived from user queries across a variety of domains. Responses are graded using expert-written rubrics covering factual accuracy, breadth and depth of analysis, presentation quality, and citation quality.

We evaluated Claude models with web search, web fetch, programmatic tool calling, code execution, and a 980k-token task budget.

**Grading methodology**

The original DRACO paper uses Gemini 3 Pro, which is no longer available, as the primary judge model. We instead used Claude Opus 4.6 to grade responses against the per-task<!-- p.121 --> rubrics, with the same binary MET/UNMET verdicts aggregated into a normalized score, using the formula in Section 4.2 of the paper. We followed the paper’s protocol of five independent grading runs per response and recorded the mean. We took our judge’s prompt from the paper’s [Appendix C.5](https://arxiv.org/abs/2602.11685). The paper’s Appendix A shows that judge choice can shift absolute scores by 10 to 25 points while preserving system ordering, so our scores are not directly comparable to the paper’s headline numbers.

We used our own agent harness (no Appendix C.4 system prompt; web search, web fetch, programmatic tool calling, and code execution with a 980k-token budget) and instructed the model to write its final report to a file in its execution environment. We then graded only that file’s contents rather than the full agent transcript, isolating the deliverable from intermediate tool output.

**Haiku 4.5 comparison**

Claude Haiku 4.5 has no effort setting, so we ran the evaluation at several extended-thinking budgets and presented the result at a 60K-token budget. It also used a 160K-token task budget rather than 980K, to fit its 200K context window.

![](assets/figures/p121-1.png)

:::caption
**[Figure 8.8.2.A] DRACO score** versus average cost per task across reasoning effort levels. Normalized score on DRACO at a 980k task budget as reasoning effort rises from `low` to `max` against average cost per task (log scale). Costs for Opus 5.5 and Sonnet 5.5 assume a perfect cache hit rate; Haiku 4.5 and 5.5 use list prices on recorded<!-- p.122 --> usage, with web search fees excluded. Claude Haiku 4.5 is shown at a 60K-token extended-thinking budget with 160K task budget.
:::

#### 8.8.3 WANDR

[WANDR (Wide ANd Deep Research)](https://www.perplexity.ai/hub/blog/wandr-benchmark-evaluating-research-agents-that-must-search-wide-and-deep) is a benchmark from Perplexity that aims to provide a wide-search counterpart to the DRACO deep research benchmark. It comprises 500 tasks in which the model must search for tens to hundreds of entities, find facts about each, and list these facts along with citations in structured records. We ran a modified version of this evaluation and describe the differences in methodology below.

We evaluated Claude models with web search, web fetch, programmatic tool calling, code execution, and a 980k token task budget. Tasks are graded by a judge model that has access to the same web fetch tool as the student model. The grader re-fetches the cited URLs, and the judge model then determines whether the references support the solution.

The primary metric is “soft F1,” which balances precision (how much of the model’s solution is verified) against recall (how much of the requested fact collection it completed). Partial credit is awarded when only some of the required facts can be verified. Results are averaged over the 500 tasks. Individual entity rows that fail format validation are dropped instead of failing the entire task.

In our evaluations, the models were given offline web search and web fetch tools that could access only a frozen index, whereas Perplexity’s version uses the live web. We judged Claude models with Claude Opus 4.6, whereas Perplexity uses GPT-5.4. Our prompts also differed slightly. Because the tools and grading logic differed from Perplexity’s harness, our results are not directly comparable to reported numbers on competitor models.

**Haiku 4.5 comparison**

Claude Haiku 4.5 has no effort setting, so we ran the evaluation at several extended-thinking budgets and presented the result at a 60K-token budget, close to the maximum allowed under its 64K output limit. It also used a 160K-token task budget rather than 980K, to fit its 200K context window.

<!-- p.123 -->

![](assets/figures/p123-1.png)

:::caption
**[Figure 8.8.3.A] WANDR soft F1 score** versus average cost per task across reasoning effort levels at a 980k token task budget (log scale). Costs for Opus 5.5 and Sonnet 5.5 assume a perfect cache hit rate; Haiku 4.5 and 5.5 use list prices on recorded usage, with web search fees excluded. Claude Haiku 4.5 is shown at a 60K-token extended-thinking budget with 160K task budget.
:::

### 8.9 Multimodal

#### 8.9.1 Chartography

Chartography[^17] is a chart-understanding benchmark from Surge AI with 100 tasks on specialized chart types rarely evaluated in existing benchmarks. These include Kaplan–Meier charts, candlestick charts, contour maps, wind rose diagrams, Sankey diagrams, Bode plots, and 3D surface plots. Because different chart types can be read to different degrees of precision, each answer is graded against an acceptable range set by experts for that specific chart, rather than against a single fixed tolerance.

We used adaptive thinking at `max` effort in all runs and evaluated each model with and without tools. With tools, each model was given a container with the image file and standard libraries installed, and an image cropping tool. Our internal grading<!-- p.124 --> implementation of Chartography matches the tasks and expert-determined acceptable answer ranges in the official repository.[^18] To ensure comparable grading across models, we followed the Surge AI Leaderboard in using Gemini 3.5 Flash as a grader.

Claude Haiku 5.5 scored 46.4% without tools and 86.2% with tools. Claude Haiku 4.5 scored 6.4% without tools and 8.8% with tools, and Claude Sonnet 5.5 scored 61.6% without tools and 90.2% with tools.

![](assets/figures/p124-1.png)

:::caption
**[Figure 8.9.1.A] Chartography scores.** Haiku 4.5 has no effort setting and is run at fixed extended-thinking budgets up to 32k. All other Claude models are evaluated with adaptive thinking and `max` effort, with and without tools. Scores are averaged over five runs. Shown with 95% CI. Gemini 3.1 Pro, Gemini 3.8 Flash, Gemini 4 Argon, GPT-6 Luna, and Kimi K3 scores as publicly reported by Surge AI, evaluated without tools.
:::

Claude Haiku 5.5 showed step-function improvement in raw visual reasoning capabilities, outperforming Claude Haiku 4.5 by a wide margin.

<!-- p.125 -->

![](assets/figures/p125-1.png)

:::caption
**[Figure 8.9.1.B] Chartography scores, with and without tools.** Haiku 4.5 has no effort setting and is run at fixed extended-thinking budgets up to 32k. All other models are evaluated with adaptive thinking at various effort levels, with and without tools. We use the effort parameter to adjust the amount of test-time compute spent. Scores are averaged over five runs at each effort level. Shown with 95% CI. Costs calculated as list prices applied to each run’s token usage, including actual prompt-cache reads and writes. Claude Haiku 5.5 is charged per request at the rate for that request’s prompt length (above or below 100K tokens). Claude Sonnet 5.5 uses the updated cache-read price as of October 7, 2026.
:::

#### 8.9.2 BenchCAD

BenchCAD[^19] is a benchmark for programmatic CAD reasoning built from 17,900 execution-verified CadQuery programs spanning 106 industrial part families, roughly half of which are anchored to real ISO, DIN, EN, ASME, and IEC specification tables. The benchmark decomposes CAD capability into four matched tasks. We report results on the Vision2Code task, which requires models to generate CadQuery code from multi-view renders.

<!-- p.126 -->

We used adaptive thinking at `max` effort in all runs, and evaluated each model with and without tools. With tools, each model was given a container with the image files and standard libraries installed, and an image cropping tool. We evaluated each model on a random 1,000-file subset of the published 17,900 Vision2Code files, which we have historically found to be indicative of scores on the full set within a 0.01 voxel IoU margin. We report voxel IoU scores averaged over five runs.

On the 1,000-file subset of BenchCAD Vision2Code, Claude Haiku 5.5 achieved a voxel IoU score of 0.670 without tools and 0.870 with tools. Claude Haiku 4.5 scored 0.155 and 0.210, and Claude Sonnet 5.5 scored 0.747 and 0.963.

![](assets/figures/p126-1.png)

:::caption
**[Figure 8.9.2.A] BenchCAD Vision2Code subset scores.** Haiku 4.5 has no effort setting and is run at fixed extended-thinking budgets up to 32k. All other Claude models are evaluated with adaptive thinking and `max` effort, with and without tools. Scores are averaged over five runs and shown with 95% CI.
:::

Claude’s performance on this evaluation scales substantially with test-time compute, particularly when the models have tools that enable visual verification of intermediate outputs.

<!-- p.127 -->

![](assets/figures/p127-1.png)

:::caption
**[Figure 8.9.2.B] BenchCAD Vision2Code subset scores, with and without tools.** Haiku 4.5 has no effort setting and is run at fixed extended-thinking budgets up to 32k. All other models are evaluated with adaptive thinking at various effort levels, with and without tools. We use the effort parameter to adjust the amount of test-time compute spent. Scores are averaged over five runs at each effort level. Shown with 95% CI. Costs calculated as list prices applied to each run’s token usage, including actual prompt-cache reads and writes. Claude Haiku 5.5 is charged per request at the rate for that request’s prompt length (above or below 100K tokens). Claude Sonnet 5.5 uses the updated cache-read price as of October 7, 2026.
:::

#### 8.9.3 OSWorld 2.1 offline subset

OSWorld 2.1[^20] is a benchmark of 108 long-horizon computer use tasks in which an agent operates a live Ubuntu virtual machine via screenshots and mouse and keyboard actions. As in previous system cards, we report two metrics: the partial score (mean per-task credit across checkpoints) and the strict pass rate (the fraction of tasks with every checkpoint satisfied), each as Pass@1 averaged over five independent attempts per task. We used the<!-- p.128 --> benchmark’s default settings (1080p resolution and a maximum of 500 action steps per task) at `max` effort. We used Claude Opus 4.8 for tasks that require a model grader.

Since the [Claude Opus 5.5](https://www.anthropic.com/claude-opus-5-5-system-card) and [Claude Sonnet 5.5 System Cards](https://www.anthropic.com/claude-sonnet-5-5-system-card), we now report the benchmark’s official offline subset: the 82 of its 108 tasks on the benchmark’s offline task list, with the agent’s virtual machine given no internet access. All Anthropic models in this section were evaluated under the same configuration, except Claude Haiku 4.5, which ran at a fixed thinking budget and without server-side compaction. GPT-6.1 Sol and GPT-6 Luna were run by Anthropic on the same 82 tasks through OpenAI’s API, with OpenAI’s own context compaction.

Claude Haiku 5.5 achieved a partial score of 72.4% and a strict pass rate of 37.1%. Re-evaluated under the same conditions, Claude Sonnet 5.5 scored 83.9% partial and 48.8% strict pass, and Claude Opus 5.5 scored 87.2% partial and 53.2% strict pass.

![](assets/figures/p128-1.png)

:::caption
**[Figure 8.9.3.A] OSWorld 2.1 (offline subset) scores across models.** Bars show the partial score and strict pass rate at `max` effort (Claude Haiku 4.5: fixed thinking budget), with 95% confidence intervals over the five attempts per task; pale outlined bars are GPT models.
:::

<!-- p.129 -->

![](assets/figures/p129-1.png)

:::caption
**[Figure 8.9.3.B] OSWorld 2.1 (offline subset) price versus performance for Claude Haiku 5.5, Claude Sonnet 5.5, Claude Opus 5.5, and Claude Haiku 4.5 (one point), with GPT-6.1 Sol and GPT-6 Luna.** Each point on a line is one reasoning effort setting (`low` to `max`, from left to right), placed at its mean cost per task, with partial-credit scores averaged over five attempts per task; thin gray lines are GPT models.
:::

<!-- p.130 -->

![](assets/figures/p130-1.png)

:::caption
**[Figure 8.9.3.C] OSWorld 2.1 (offline subset) price versus strict pass rate for Claude Haiku 5.5, Claude Sonnet 5.5, Claude Opus 5.5, and Claude Haiku 4.5 (one point), with GPT-6.1 Sol and GPT-6 Luna.** Strict pass rate counts an attempt as passed when it satisfies every checkpoint, averaged over five attempts per task; all else as in Figure 8.9.3.B.
:::

### 8.10 Real-world professional tasks

#### 8.10.1 OfficeQA

OfficeQA is a public benchmark from Databricks that evaluates end-to-end grounded reasoning over a large corpus of historical U.S. Treasury Bulletin documents. OfficeQA Pro is the harder 133-question subset recommended for frontier models. We evaluated agentically, with the relevant documents preselected and provided as extracted text.

Claude Haiku 5.5 scored 73.5% on OfficeQA and 60.3% on OfficeQA Pro at `max` effort (mean of five runs), up from 63.0% and 47.1% for Claude Haiku 4.5. It trailed Claude Sonnet 5.5, which scored 76.9% and 65.6%. Claude Haiku 4.5 has no effort setting, so it was run with a 128k-token thinking budget instead.

<!-- p.131 -->

#### 8.10.2 GDPval-AA v2.1

GDPval-AA v2.1, developed by [Artificial Analysis](https://artificialanalysis.ai/), is an independent evaluation framework that tests AI models on economically valuable, real-world professional tasks. The benchmark uses 220 tasks from OpenAI’s [GDPval gold database](https://huggingface.co/datasets/openai/gdpval),[^21] spanning 44 occupations across nine major industries. Tasks mirror actual professional work products, including documents, slides, diagrams, and spreadsheets. Models are given shell access and web browsing capabilities in an agentic loop to solve tasks, and performance is measured via Elo ratings derived from blind pairwise comparisons of model outputs, anchored to DeepSeek V4.1 Flash (`max`) at 1600.

Claude Haiku 5.5 scored an Elo of 1620 at `max` effort, up from 735 for Claude Haiku 4.5. It trailed Claude Sonnet 5.5 (1840), and was ahead of GPT-6 Luna (1437) and Gemini 3.8 Flash (1435). At the default effort (`medium`), it scored 1277 while using about a tenth of the output tokens it used at `max`. Evaluations were run independently by Artificial Analysis.

#### 8.10.3 AA-Briefcase v1.1

[AA-Briefcase](https://artificialanalysis.ai/articles/aa-briefcase) v1.1, developed by Artificial Analysis, is a new benchmark built by industry experts for measuring long-horizon knowledge work on complex projects. Models work through multi-week projects with many linked tasks and thousands of input source files. Grading combines rubric scoring and pairwise judging via a panel of frontier models to measure verifiable task success, analytical quality, and presentation quality.

Claude Haiku 5.5 scored an Elo of 1578 at `max` effort, up from 614 for Claude Haiku 4.5. It trailed Claude Sonnet 5.5 (1824), and was ahead of GPT-6 Luna (1336) and Gemini 3.8 Flash (1203). At the default effort (`medium`), it scored 1372 while using under a quarter of the output tokens it used at `max`. Evaluations were run independently by Artificial Analysis.

### 8.11 Healthcare

#### 8.11.1 Healthcare evaluation

As in the [Claude Sonnet 5.5 System Card](https://www.anthropic.com/claude-sonnet-5-5-system-card), we evaluated Claude Haiku 5.5 on HealthBench, HealthBench Professional, and PhysicianBench, with safety classifiers enabled. All scores below are at `max` effort, except for Claude Haiku 4.5, which has no effort setting and was run with extended thinking. We used the same grader model for every model within each evaluation (Claude Opus 4.8 for HealthBench and HealthBench Professional, Claude Opus 5<!-- p.132 --> for PhysicianBench), so GPT-6 Luna’s scores come from our own runs through OpenAI’s public API and are not OpenAI’s published figures. HealthBench and HealthBench Professional scores are length-adjusted, with the raw score in parentheses. Section 8.15 of the [Claude Sonnet 5.5 System Card](https://www.anthropic.com/claude-sonnet-5-5-system-card) gives the adjustment formula and more detail on the setup.

![](assets/figures/p132-1.png)

:::caption
**[Figure 8.11.1.A] Healthcare evaluation scores over time.** All models shown are run using `max` effort. On the two HealthBench panels, solid is length-adjusted and dotted is raw, and each line tracks the highest Claude score to date. The y-axes of those two panels are broken between 0 and 40.
:::

#### 8.11.2 PhysicianBench results

![](assets/figures/p132-2.png)

:::caption
**[Figure 8.11.2.A] PhysicianBench is a public benchmark of 100 physician tasks carried out in an electronic**<!-- p.133 --> **health record (EHR).** Claude Haiku 5.5 passed 43.0% of attempts (five attempts on each task). This was 9.4 points above GPT-6 Luna at 33.6% (95% confidence interval 2.6 to 16.2 points, paired by task) and well below Claude Sonnet 5.5 at 63.2% and Claude Opus 5.5 at 68.4%, the highest Claude score to date.
:::

#### 8.11.3 Effort and healthcare tasks

Figure 8.11.3.A shows scores and response times at each effort level. On HealthBench Professional (five runs per level), Haiku 5.5’s length-adjusted score rose from 57.9% (61.6% raw) at `low` effort to 61.3% at `high`, with `medium`, the API default, at 59.9%; `high` and `xhigh` (61.0%) were not distinguishable. `Max` effort scored highest, at 64.8% (71.0% raw); thirteen repeat runs at `max` on October 4, the day of the lower levels, averaged 64.2%. Response time was 8 to 21 seconds per answer from `low` to `xhigh` and about 110 seconds at `max`. By contrast, Claude Sonnet 5.5, Claude Opus 5.5, and Claude Fable 5.1 each varied by less than 2 points across the five levels, and all three scored above Haiku 5.5 at every level below `max`.

On HealthBench (one run per level below `max`), Haiku 5.5 scored 59.9% at `low`, 60.2% at `medium`, 60.3% at `high`, 61.1% at `xhigh` and 61.6% at `max`, a rise of 1.8 points against 6.9 on HealthBench Professional, with response times of 4 to 8 seconds below `max` and about 44 seconds at `max`. On PhysicianBench (five attempts per task at each level), Haiku 5.5 passed 17.8% of attempts at `low`, 25.2% at `medium`, 31.6% at `high`, 35.8% at `xhigh` and 43.0% at `max`. Paired by task, the steps from `low` to `medium` and from `medium` to `high` were gains whose 95% confidence intervals excluded zero; the step from `high` to `xhigh` (4.2 points, 0.0 to 8.4) was borderline, and the step from `xhigh` to `max` (7.2 points, 2.9 to 11.5) compares runs made three days apart. Model time per task rose from 48 seconds at `low` and 133 seconds at `high` to about 11 minutes at `max`. On PhysicianBench Haiku 5.5 was below Claude Sonnet 5.5, Claude Opus 5.5 and Claude Fable 5.1 at every level.

<!-- p.134 -->

![](assets/figures/p134-1.png)

:::caption
**[Figure 8.11.3.A] Healthcare evaluation scores and response times by effort level.** On HealthBench and HealthBench Professional solid lines are length-adjusted scores and the paler dotted lines are raw scores, and the y-axes are broken between 0 and 54; on PhysicianBench lines are the share of attempts passed. On HealthBench Professional each point is the mean of five runs; Haiku 5.5’s `low` to `xhigh` runs were made on October 4 and its `max` runs on October 1 and 2. On HealthBench its `low` to `xhigh` points are one run each, made on October 5, and `max` is the mean of five runs made on October 2. On PhysicianBench its `low` to `xhigh` runs were made on October 5 and its `max` run on October 1 and 2, and time is model time per task: the summed duration of the model’s requests in an attempt, without tool and judge time, averaged over the task’s five attempts; the median over tasks is shown. The other models’ points are those of the [Claude Sonnet 5.5 System Card](https://www.anthropic.com/claude-sonnet-5-5-system-card), timed on other days and servers, so times are better compared along a curve than between curves.
:::

### 8.12 Multilingual performance

We evaluated Claude Haiku 5.5 on two multilingual benchmarks, Global MMLU (GMMLU) and Multi-task Indic Language Understanding Benchmark (MILU), to assess performance across a range of languages.

GMMLU extends the standard MMLU evaluation across 42 languages, from high-resource languages such as French and German to low-resource languages such as Yoruba, Igbo, and Chichewa. MILU covers 11 languages: 10 Indic languages (Bengali, Gujarati, Hindi, Kannada, Malayalam, Marathi, Odia, Punjabi, Tamil, and Telugu) and English, and tests culturally grounded knowledge comprehension.

#### 8.12.1 GMMLU results

On GMMLU, Claude Haiku 5.5 achieved an average accuracy of 87.8% across 42 languages, behind Claude Opus 5.5 at 94.3%, Claude Fable 5.1 at 94.0%, and Claude Sonnet 5.5 at 92.1%.

<!-- p.135 -->

![](assets/figures/p135-1.png)

:::caption
**[Figure 8.12.1.A] GMMLU average accuracy.** All Claude models used adaptive thinking at `max` effort and were run with safety classifiers enabled; blocked or unanswered questions (0.1% for Haiku 5.5, 0.5% for Claude Opus 5.5, 1.3% for Claude Fable 5.1, under 0.1% for Claude Sonnet 5.5) were left out of the average rather than scored as wrong. Claude Opus 5.5, Claude Fable 5.1 and Claude Sonnet 5.5 values are as reported in their system cards. Scores were reported for a single trial. No tools or customized system prompts were provided to any model.
:::

#### 8.12.2 MILU results

On MILU, Claude Haiku 5.5 achieved an average accuracy of 87.6% across 11 languages, behind Claude Opus 5.5 at 93.1%, Claude Fable 5.1 at 93.0% and Claude Sonnet 5.5 at 91.6%.

<!-- p.136 -->

![](assets/figures/p136-1.png)

:::caption
**[Figure 8.12.2.A] MILU average accuracy.** All Claude models used adaptive thinking at `max` effort and were run with safety classifiers enabled; blocked or unanswered questions (under 0.2% for each of the four) were left out of the average rather than scored as wrong. Claude Opus 5.5, Claude Fable 5.1 and Claude Sonnet 5.5 values are as reported in their system cards. Scores were averaged over five trials. No tools or customized system prompts were provided to any model. Shown with 95% CI (about ±0.04 to ±0.08, too small to see).
:::

### 8.13 Life sciences capabilities

This section reports evaluations of capabilities that support beneficial life sciences research, covering bioinformatics, cell-based assay, biomedical image analysis, medicinal chemistry, protein design, and laboratory protocols. Unless otherwise noted, each Claude score is the average over five attempts per problem, sampled with adaptive thinking at `max` effort. We evaluated Haiku 5.5 through the API with its biology safeguards turned off, so these results reflect the capabilities of the underlying model rather than of the deployed system. When available, we also report scores for GPT‑6 Luna, run through the OpenAI API at `max` reasoning effort, and for Gemini 3.8 Flash, run through Google’s Vertex AI API at the highest level of thinking. Attempts blocked by safety filters on either model are excluded from our evaluation results.

<!-- p.137 -->

![](assets/figures/p137-1.png)

:::caption
**[Figure 8.13.A] Life science benchmarks.** Performance of Haiku 5.5 and comparison models across the benchmarks shown. Per-benchmark results are discussed in the sections below.
:::

#### 8.13.1 LatchBio Bioinformatics

Developed by LatchBio, this set of evaluations assesses a model’s ability to solve challenging real-world bioinformatics problems. The SpatialBench Verified variant tests analysis of spatial transcriptomics and chromatin-accessibility data and the SingleCellBench variant tests analysis of single-cell RNA sequencing data. For both variants, Claude has access to a bash tool for code execution, a file editor, and a prespecified set of installed packages. Claude Haiku 5.5 scored 67.7% on SpatialBench Verified and 56.2% on SingleCellBench, performing at about the level of Claude Sonnet 5 (68.9% and 56.5%).

<!-- p.138 -->

#### 8.13.2 Morphology-to-molecule matching

Developed with Axiom Bio, this benchmark assesses whether a model can match four sets of multi-channel cell imaging data from Axiom’s human liver in-vitro assay to the four shuffled molecule-dose perturbations that treated the wells in each image set. Claude Haiku 5.5 scored 25.4%, matching Claude Sonnet 5.5 (25.0%).

#### 8.13.3 Medicinal chemistry

This benchmark assesses whether a model can reason about absorption, distribution, metabolism, and excretion (ADME)-related properties of drug-like molecules. Each of the 504 questions presents several real compounds from drug discovery programs as chemical structures and asks which candidate had the highest or lowest measured value of one such property. Claude Haiku 5.5 scored 58.0%, well above Claude Sonnet 5 (41.3%) and several points below Claude Opus 5.5 (63.5%) and Claude Sonnet 5.5 (65.3%).

#### 8.13.4 Protein design

These benchmarks assess Claude’s protein design abilities. The Sequence Generation task assesses Claude’s ability to generate novel protein sequences conditioned on a variety of design constraints. The Library Ranking task assesses Claude’s ability to prioritize protein designs for experimental testing. We ran only 1 attempt per problem for Sequence Generation and 3 attempts per problem for Library Ranking. Haiku 5.5 scored 33.1% on Sequence Generation, between Claude Sonnet 5 (20.2%) and Claude Sonnet 5.5 (51.0%), and 45.3% on Library Ranking, about the level of Claude Sonnet 5 (44.0%) and below Claude Sonnet 5.5 (54.8%).

#### 8.13.5 Biomedical image analysis

This benchmark assesses a model’s ability to carry out quantitative analyses of biomedical images using data from public biomedical image analysis competitions. Task inputs span CT, MRI, histopathology, dermoscopy, retinal, ultrasound, microscopy, and other imaging. We scaled the scoring to reflect Claude’s performance relative to the best achieved results from the associated competition. We ran 1 attempt per problem. Claude Haiku 5.5 scored 43.5%, about the level of Claude Sonnet 5 (42.3%).

#### 8.13.6 Protocols

This assessment measures a model’s ability to assist with molecular biology protocols. The Troubleshooting variant has Claude detect and fix issues in protocols. The Understanding (V2) variant, a set created by Benchling, gives Claude a real laboratory protocol (such as a<!-- p.139 --> protocols.io document, vendor manual, or core facility guide) and a practical question about applying or adapting it. Claude Haiku 5.5 scored 58.0% on Troubleshooting, between Claude Sonnet 5 (49.9%) and Claude Sonnet 5.5 (67.3%), and 64.1% on Understanding (V2), close to Claude Sonnet 5.5 (66.6%) and above Claude Sonnet 5 (58.9%). We did not run Protocol Troubleshooting on Gemini 3.8 Flash.
[^11]: GPT-6 Luna was run by Anthropic on the same 82 tasks through OpenAI’s API, with OpenAI’s own context compaction.

[^12]: Deng, X., et al. (2025). SWE-Bench Pro: Can AI agents solve long-horizon software engineering tasks? arXiv:2509.16941. [https://arxiv.org/abs/2509.16941](https://arxiv.org/abs/2509.16941)

[^13]: Yang, J., et al. (2024). SWE-bench Multimodal: Do AI systems generalize to visual software domains? arXiv:2410.03859. [https://arxiv.org/abs/2410.03859](https://arxiv.org/abs/2410.03859)

[^14]: Proximal (2026). FrontierSWE v2. [https://www.frontierswe.com/blog/v2](https://www.frontierswe.com/blog/v2)

[^15]: Phan, L., et al. (2025). Humanity’s Last Exam. arXiv:2501.14249. [https://arxiv.org/abs/2501.14249](https://arxiv.org/abs/2501.14249)

[^16]: Zhong, J., et al. (2026). DRACO: A cross-domain benchmark for Deep Research Accuracy, Completeness, and Objectivity. arXiv:2602.11685. [https://arxiv.org/abs/2602.11685](https://arxiv.org/abs/2602.11685)

[^17]: Surge AI (2026). Chartography: A benchmark for professional chart understanding. Surge AI. [https://surgehq.ai/blog/chartography](https://surgehq.ai/blog/chartography)

[^18]: Surge AI (2026). Chartography [Code repository]. GitHub. [https://github.com/surge-ai/chartography](https://github.com/surge-ai/chartography)

[^19]: Zhang, H., et al. (2026). BenchCAD: A comprehensive, industry-standard benchmark for programmatic CAD. arXiv:2605.10865. [https://arxiv.org/abs/2605.10865](https://arxiv.org/abs/2605.10865)

[^20]: Yuan, M., et al. (2026). OSWorld 2.0: Benchmarking computer use agents on long-horizon real-world tasks. arXiv:2606.29537. [https://arxiv.org/abs/2606.29537](https://arxiv.org/abs/2606.29537). OSWorld 2.1 is the latest release of OSWorld 2.0, which includes the authors’ later fixes.

[^21]: Patwardhan, T., et al. (2025). GDPval: Evaluating AI model performance on real-world economically valuable tasks. arXiv:2510.04374. [https://arxiv.org/abs/2510.04374](https://arxiv.org/abs/2510.04374)

