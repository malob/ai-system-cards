<!-- source: source.pdf pages 109-144 -->

<!-- p.109 -->

## 8 Capabilities

### 8.1 Evaluation summary

<table><tbody>
<tr><th colspan="2" rowspan="2">Evaluation</th><th colspan="3">Claude family models</th><th>Other models</th></tr>
<tr><th>Claude Sonnet 5.5</th><th>Claude Sonnet 5</th><th>Claude Opus 5.5</th><th>GPT-6 Sol</th></tr>
<tr><th colspan="2">SWE-Bench Pro</th><td><u>81.3</u></td><td>63.2</td><td><b>89.9</b></td><td>-</td></tr>
<tr><th colspan="2">SWE-Bench Multilingual</th><td><u>90.3</u></td><td>78.3</td><td><b>93.9</b></td><td>-</td></tr>
<tr><th colspan="2">SWE-Bench Multimodal</th><td><u>54.3</u></td><td>28.1</td><td><b>61.4</b></td><td>-</td></tr>
<tr><th colspan="2">FrontierCode v1.1 (Main)</th><td>46.2</td><td>42.4</td><td><b>54.4</b></td><td><u>49.3</u></td></tr>
<tr><th rowspan="2">Humanity’s Last Exam</th><td><i><b>No tools</b></i></td><td><u>56.9</u></td><td>43.1</td><td><b>64.4</b></td><td>-</td></tr>
<tr><td><i><b>With</b> <b>tools</b></i></td><td><u>64.5</u></td><td>54.9</td><td><b>67.7</b></td><td>-</td></tr>
<tr><th colspan="2">OSWorld 2.1</th><td><u>80.1</u></td><td>57.0</td><td><b>81.8</b></td><td>-</td></tr>
<tr><th colspan="2">HealthBench Professional</th><td><b>69.2</b></td><td>57.8</td><td><u>65.6</u></td><td>-</td></tr>
<tr><th colspan="2">GDPval-AA v2.1</th><td><u>1844</u></td><td>1449</td><td><b>1846</b></td><td>1487</td></tr>
<tr><th colspan="2">AA-Briefcase v1.1</th><td><u>1811</u></td><td>1359</td><td><b>1822</b></td><td>1483</td></tr>
<tr><th colspan="2">AutomationBench</th><td><b>44.7</b></td><td>10.7</td><td><u>42.5</u></td><td>32.0</td></tr>
</tbody></table>

:::caption
**[Table 8.1.A] Capability evaluation summary.** Unless otherwise noted, all results use the following standard configuration: adaptive thinking at `max` effort, default sampling settings (temperature, top_p), averaged over 5 trials. Context window sizes are evaluation-dependent and do not exceed 1M tokens. The best score in each row is **bolded** and the second best is <u>underlined</u>. Competitor figures are drawn from the respective developers’ published system cards or benchmark leaderboards. See previous system cards for evaluation details of earlier Claude models.
:::

<!-- p.110 -->

### 8.2 SWE-Bench Pro, Multilingual, and Multimodal

SWE-Bench (Software Engineering Bench) tests AI models on real-world software engineering tasks. We report three variants, where each score is an average over five trials:

- SWE-Bench **Pro**[^11] draws problems from actively-maintained repositories with large, multi-file diffs. Sonnet 5.5 achieved 81.3%.
- SWE-Bench **Multilingual** extends the format to 300 problems across 9 programming languages. Sonnet 5.5 achieved 90.3%.
- SWE-Bench **Multimodal**[^12] adds visual context (screenshots, design mockups) to the issue descriptions. Sonnet 5.5 achieved 54.3%.

### 8.3 DeepSWE v1.1

DeepSWE is a set of 113 long-horizon software engineering tasks built to measure the capabilities of frontier coding agents. The tasks are diverse, reflect real-world complexity, and are written from scratch to avoid benchmark contamination. Sonnet 5.5 scored an average of 71.0% over five trials.

### 8.4 FrontierCode

[FrontierCode](https://cognition.com/frontiercode) is an agentic coding benchmark of 150 software engineering tasks created by [Cognition](https://cognition.com/). Tasks are derived from real pull requests in open-source repositories, such as fixing websocket bugs in `aiohttp`, hardening Prisma’s browser bundle, and extending JSON schema linting rules. Each task gives the agent a checked-out repository, an issue description, and the repository's testing, lint, and style guidelines. The agent works autonomously in a containerized environment with internet access to produce a final patch, with no human intervention and no timeout information. Patches are graded against blocking functional criteria (primarily held-out unit tests, with scope and performance blockers) and weighted rubric criteria, including model-graded checks for required test coverage and prohibited implementation patterns. Tasks were authored by maintainers of the underlying repositories and individually reviewed by Cognition researchers, with a<!-- p.111 --> random subset manually solved to verify fairness. We report the overall score, a composite of the blocking functional criteria and the weighted code-quality rubric criteria.

At `xhigh` effort, Claude Sonnet 5.5 scores 52.1% on Main and 64.4% on Extended. At `max` effort, Sonnet 5.5 scores 46.2% on Main and 59.1% on Extended.

Note: The evaluation targets mergeable code diffs that need no human edits. Its grading penalizes out-of-scope changes, even if they are high quality or helpful. We report Sonnet 5.5 scores on this benchmark without any changes to the official evaluation.

![](assets/figures/p111-1.png)

:::caption
**[Figure 8.4.A] FrontierCode v1.1 Main score versus average output tokens per task across reasoning effort levels** (`low`, `medium`, `high`, `xhigh`, and `max`; GPT-6 Astra also at `none`). Cognition ran the evaluation for every model shown and reported the results; Claude models were run in Claude Code and GPT models were run in Codex CLI. Cognition’s result files report token counts for every model and no cost for Claude Sonnet 5.5, so the x-axis shows average output tokens per task on a logarithmic scale. Each Claude Sonnet 5.5 point is labeled with its effort level; for every other model the labeled points are its lowest and highest effort levels and the level at which it scored highest (GPT-6 Astra also at `low`). Unlabeled points follow the line in order of effort. The result files carry no uncertainty intervals, so none are shown; Cognition's published figures report error bars. Note that the y-axis begins at 27%, not at zero, so differences between points are visually magnified.
:::

<!-- p.112 -->

![](assets/figures/p112-1.png)

:::caption
**[Figure 8.4.B] FrontierCode v1.1 Extended score versus average output tokens per task across reasoning effort levels** (`low`, `medium`, `high`, `xhigh`, and `max`; GPT-6 Astra also at `none`). Cognition ran the evaluation for every model shown and reported the results; Claude models were run in Claude Code and GPT models were run in Codex CLI. Cognition’s result files report token counts for every model and no cost for Claude Sonnet 5.5, so the x-axis shows average output tokens per task on a logarithmic scale. Each Claude Sonnet 5.5 point is labeled with its effort level; for every other model the labeled points are its lowest and highest effort levels and the level at which it scored highest (GPT-6 Astra also at `low` and `xhigh`). Unlabeled points follow the line in order of effort. The result files carry no uncertainty intervals, so none are shown; Cognition's published figures report error bars. Note that the y-axis begins at 41%, not at zero, so differences between points are visually magnified.
:::

### 8.5 Terminal-Bench 4.0

Terminal-Bench 4.0 tests models on real-world work in containerized terminal and command line environments. It comprises a set of 66 tasks, with an emphasis on science-adjacent and frontier engineering problems like computational biology, physics simulation, CAD, formal proofs, and GPU performance work.

<!-- p.113 -->

Previous Terminal-Bench versions were [very timeout- and resource-sensitive](https://www.anthropic.com/engineering/infrastructure-noise): 4.0 largely addresses these issues by increasing timeouts and adaptively raising both RAM and CPU in a few tasks that could benefit from it. The sandboxing provider might still be a confounding factor in a few tasks, but we expect it to play a significantly smaller role than it did in previous versions. We also found that the upgrade reduced the confounding effect of various harnesses (e.g., CLI memory footprint, compaction strategy, and container communication protocol), ultimately making Terminal-Bench a more stable and rigorous evaluation.

Claude Sonnet 5.5 scored 70.6% on Terminal-Bench 4.0 with safeguards enabled; requests flagged by the safeguards were answered by a fallback model following the default server-side fallback policy (1.2% of requests, affecting 1.5% of trials, with one attempt stopping instead of replying). We ran the evaluation with no internet egress allowed, preemptively caching resources needed for the model to operate based on historical run logs, and rebuilding the images accordingly. This could in principle affect the scores negatively (if the model wanted to use online resources and it were prevented from doing so), but we haven’t observed this for Sonnet 5.5.

For comparison, Claude Opus 5.5 scored 66.4% (with 2.5% of requests flagged by safeguards, affecting 10% of trials), Claude Mythos 5.1 scored 60.9%, Claude Fable 5.1 scored 55.8%, and Claude Opus 5 scored 52.3%. Scores are averaged over five trials per task (330 trials) for Sonnet 5.5 and Opus 5.5, 10 trials per task (660 trials) for Mythos 5.1, and 15 trials per task (990 trials) for Opus 5. Treating trials as independent, the standard error is ±2.5 points for Sonnet 5.5, ±2.6 points for Opus 5.5 and ±1.6–2 points for the other models. The numbers reported use Claude Code in `--bare` mode at `max` thinking effort, except Opus 5.5, which is reported at `xhigh` effort as in its own system card (at `max` effort it scores 64.8%, within noise of `xhigh`).

For reference, the public leaderboard reports Claude Opus 5 at 51.8%, within the noise of our internal setup. OpenAI’s GPT-6 Astra reported their final Terminal-Bench 4.0 score at 57.9%, scored at `high` thinking effort (in their reporting, `max` effort fared slightly lower than `high`, so we picked their highest number). The public leaderboard also reports OpenAI’s GPT-5.6 Sol at 37.3%, scored with the Codex CLI at `max` thinking effort. OpenAI has not reported a Terminal-Bench 4.0 score for GPT-6 Sol, nor has the public leaderboard.

### 8.6 Terminal-Bench-Science 0.1

Terminal-Bench-Science is a Stanford-led community benchmark of 70 tasks drawn from scientific research workflows, authored and reviewed by scientists and researchers across<!-- p.114 --> the life, physical, earth, mathematical, and engineering sciences. Scientific advisors to the project are from MIT, Princeton, the University of Washington, Genentech, and Stanford.

An agent CLI works in a self-contained environment from natural-language instruction and is graded against hidden, task-specific tests on the artifacts it produces.

Claude Sonnet 5.5 scored 59.9% on Terminal-Bench-Science with safeguards enabled; fallbacks did not fire on any request or trial. Claude Opus 5.5 scored 58.7%, Claude Fable 5.1 scored 52.6%, Claude Opus 5 scored 29.0%, and Claude Fable 5 scored 24.7%. The standard error, clustered by task, is ±4.7 points for Sonnet 5.5 and ±3.5–4.8 points for the other models (±4.8 for Opus 5.5). Like for Terminal-Bench 4.0, we ran the evaluation with no internet egress allowed, preemptively caching resources needed for the model to operate based on historical run logs, and rebuilding the images accordingly.

The numbers reported use Claude Code in `--bare` mode and `max` thinking effort. For reference, the public leaderboard reports Claude Opus 5 at 30.0% and Claude Fable 5 at 21.4%, all within expected noise of our internal setup. OpenAI reported GPT-6 Astra at 64.6% with `max` thinking effort. OpenAI has not reported a Terminal-Bench Science score for GPT-6 Sol, nor has the public leaderboard.

### 8.7 FrontierSWE v2

FrontierSWE v2[^13] is a benchmark from Proximal consisting of 34 ultra-long-horizon engineering and research tasks spanning system implementation, performance optimization, scientific computing, AI research and visual reasoning, such as porting Quantum Espresso from Fortran to Rust, building an OpenGL scene renderer that can run a flight simulator, and post-training an LLM to play an interactive puzzle game. The strongest models often work for nearly 20 hours per task and remain far from saturating the benchmark. Every model runs at `max` reasoning effort in Proximal’s own agent harness, with five trials per task, and the reported score is the mean across five trials per task.

Claude Sonnet 5.5 scored 61.9% on FrontierSWE v2, third among the models Proximal evaluated, behind GPT-6 Astra (65.5%) and Claude Opus 5.5 (62.3%) and ahead of Claude Fable 5.1 (56.3%) and GPT-5.6 Sol (32.2%).

Sonnet 5.5 achieved the highest score of any publicly available model on 8 of the 34 tasks, including tasks in performance optimization, system implementation, and visual reasoning.

<!-- p.115 -->

### 8.8 CursorBench 4.0

[CursorBench 4.0](https://cursor.com/cursorbench) is Cursor’s agentic coding benchmark. It comprises coding tasks drawn from real-world Cursor usage, and was run end-to-end in Cursor’s production agent harness. All scores were measured and reported independently by Cursor; per-task costs for Claude Sonnet 5.5 are our estimates from Cursor’s reported token counts at list prices, and all other costs are as published by Cursor.

Sonnet 5.5 scored 55.5% on CursorBench at `max` effort, 53.1% at `xhigh`, 47.8% at `high`, and 39.2% at `medium`.

![](assets/figures/p115-1.png)

:::caption
**[Figure 8.8.A] CursorBench 4.0 score versus average cost per task across reasoning effort levels.** Cursor executed the evaluation end-to-end in its production agent harness and independently measured and reported the scores. For models other than Claude Sonnet 5.5, the scores and costs per task are as Cursor published them on its public leaderboard in September 2026. Sonnet 5.5’s scores are from a results table Cursor sent directly to us (its costs per task are our estimates from the token counts in that table at list prices). Every model is shown at five reasoning effort levels (`low`, `medium`, `high`, `xhigh`, and `max`), except for Grok 4.7, which is shown at three (`medium`, `high`, and `xhigh`). Neither source includes uncertainty intervals, so none are shown. Note that the y-axis begins at 23%, not at zero, so differences between points are visually magnified.
:::

<!-- p.116 -->

### 8.9 ArXivMath

ArXivMath is a final-answer benchmark of research-level mathematics maintained by MathArena. Problems are extracted monthly from recent arXiv papers, then filtered through automated and manual checks to ensure they are self-contained, non-trivial, and verifiable. Because problems are drawn from active research, the benchmark is more realistic and more closely connected to mathematical research than contest or Olympiad benchmarks.

We evaluated Claude Sonnet 5.5 on the latest ArXivMath release (August 2026, 57 problems). Unlike earlier releases, MathArena now prioritizes results that resolve or refute previously stated conjectures, and 25 of the 57 problems come from such results, “formulated so that simply guessing the conjectured value gives the wrong answer.” The set therefore rewards deriving an answer over recalling the prior literature.

Sonnet 5.5 at `max` effort scored 86.8% without tools and 95.2% with tools (code execution sandbox, no internet access), averaged over four attempts per problem. For comparison, under the same setup Claude Fable 5.1 scored 82.9% without tools and 92.1% with tools, and Claude Opus 5.5 scored 91.2% and 96.9%, respectively.

MathArena’s own August leaderboard uses a different setting: each model runs in its vendor’s agentic harness with Python and SageMath, a prompt that asks for a best guess when the model cannot find a solution, two attempts per problem, and an LLM judge. Under that setting, they report GPT-6 Sol (`max`) at 93.0%, GPT-6 Astra (`max`) at 88.6%, and Claude Fable 5.1 (`high`) at 87.7%. These numbers are closest to our “with tools” results but are not directly comparable.

<!-- p.117 -->

![](assets/figures/p117-1.png)

:::caption
**[Figure 8.9.A] ArXivMath (August 2026) accuracy scores with and without tools.** Claude Sonnet 5.5, Claude Opus 5.5, Claude Fable 5.1, and Claude Opus 5 were evaluated internally, without safeguards classifiers, at `max` effort. Claude Sonnet 5.5 was evaluated on a pre-release serving of the launch checkpoint.
:::

### 8.10 Long context

#### 8.10.1 ProgramBench

ProgramBench is a long-context agentic coding benchmark of 200 program reconstruction tasks. Given only a binary compiled from an open-source project and that project’s documentation, the agent must rebuild a codebase that reproduces the original program’s behavior without using the internet or decompilation tools. Tasks range from small terminal utilities (jq, ripgrep) to large systems (FFmpeg, SQLite, the PHP interpreter). Submissions are graded against over 247,000 execution-based behavioral tests generated via agent-driven fuzzing.

We excluded 34 tasks for which the reference binary scored below 0.9 on the hidden test suite (indicating test flakiness), leaving 166 tasks. Among those tasks, we score only against tests the reference binary passes. We report the hidden test pass rate using the same mini-swe-agent harness the upstream repo uses, without the six-hour time limit. On this<!-- p.118 --> set, Claude Sonnet 5.5 scored 79.7%, whereas Claude Sonnet 5 scored 77.3% and Claude Opus 5.5 scored 91.2%.

We believe ProgramBench is a strong measure of long-context coding performance: Sonnet 5.5 episodes cover a range of context lengths up to the full 1M token window, and the tasks test long-context capabilities that closely align with practical downstream use cases.

### 8.11 Agentic search

#### 8.11.1 HLE

Humanity’s Last Exam (HLE)[^14] is a multimodal benchmark comprising 2,500 questions across dozens of subjects. The questions were written and reviewed by subject-matter experts, kept only if frontier LLMs could not answer them, and designed so that they cannot be answered quickly via internet search.

We tested Claude Sonnet 5.5 in two configurations: (1) reasoning-only without tools and (2) with web search, web fetch, programmatic tool calling, and code execution. In all runs, thinking was set to `auto` and each attempt had a 980k token task budget. Context compaction was not used for these results. Claude Opus 4.6 served as the model grader.

To guard against result contamination in the tools variant, we blocklist sources known to discuss HLE for both the searcher and fetcher (see Appendix 9.1). We also screen every correctly answered transcript with text rules for signs of HLE-specific sources and use Claude Opus 5 to review each flagged transcript. Confirmed cases of cheating are re-graded as incorrect.

<!-- p.119 -->

![](assets/figures/p119-1.png)

:::caption
**[Figure 8.11.1.A] Humanity’s Last Exam (HLE, with tools) reasoning effort scaling**. Accuracy on HLE as reasoning effort scales from `low` to `max` against average cost per task (log scale). Costs are billed assuming a perfect cache hit rate, with web search fees excluded.
:::

<!-- p.120 -->

![](assets/figures/p120-1.png)

:::caption
**[Figure 8.11.1.B] Humanity’s Last Exam (HLE, no tools) test-time compute scaling**. Accuracy on HLE as reasoning effort scales from `low` to `max` against average cost per task (log scale). Costs are billed assuming a perfect cache hit rate, with web search fees excluded.
:::

#### 8.11.2 DRACO

Deep Research Accuracy, Completeness, and Objectivity (DRACO[^15]) is a deep research benchmark from Perplexity that evaluates how well models perform at complex research questions that real users would ask. DRACO consists of 100 curated tasks derived from user queries across a variety of domains. Responses are graded using expert-written rubrics covering factual accuracy, breadth and depth of analysis, presentation quality, and citation quality.

We evaluated Claude models with web search, web fetch, programmatic tool calling, code execution, and a 980k token task budget.

**Grading methodology**

The original DRACO paper uses Gemini 3 Pro, which is no longer available, as the primary judge model. For our evaluations, we used Claude Opus 4.6 to grade responses against the per-task rubrics using the same binary MET/UNMET verdicts aggregated into a normalized<!-- p.121 --> score, per the paper’s formula in Section 4.2. We followed the paper’s protocol of five independent grading runs per response and recorded the mean. Our judge prompt is taken from the paper’s [Appendix C.5](https://arxiv.org/abs/2602.11685). The paper’s Appendix A shows that judge choice can shift absolute scores by 10 to 25 points while preserving system ordering, so our scores are not directly comparable to the paper’s headline numbers.

Beyond the judge model, we also used our own agent harness (no Appendix C.4 system prompt; web search, web fetch, programmatic tool calling and code execution with a 980k-token budget) and instructed the model to write its final report to a file in its execution environment. We then graded only that file’s contents, rather than grading the full agent transcript, isolating the deliverable from intermediate tool output.

![](assets/figures/p121-1.png)

:::caption
**[Figure 8.11.2.A] DRACO score** versus average cost per task across reasoning effort levels. Normalized score on DRACO at a 980k task budget as reasoning effort rises from `low` to `max` against average cost per task (log scale). Costs are billed assuming a perfect cache hit rate, with web search fees excluded.
:::

#### 8.11.3 WANDR

[WANDR (Wide ANd Deep Research)](https://www.perplexity.ai/hub/blog/wandr-benchmark-evaluating-research-agents-that-must-search-wide-and-deep) is a benchmark from Perplexity that aims to provide a wide-search counterpart to the DRACO deep research benchmark. It comprises 500 tasks in which the model must search for tens to hundreds of entities, find facts about each, and list these facts along with citations in structured records. We ran a modified version of this evaluation; we note the differences in methodology below.

<!-- p.122 -->

We evaluated Claude models with web search, web fetch, programmatic tool calling, code execution, and a 980k token task budget. Tasks are graded using a judge model that has access to the same web fetch tool as the student model. The grader re-fetches the cited URLs; the judge model then determines whether the references support the solution.

The primary metric is “soft F1,” which balances precision (how much of the model’s solution is verified) against recall (how much of the requested fact collection it completed). Partial credit is awarded when only some of the required facts can be verified. Results are averaged over the 500 tasks; individual entity rows that fail format validation are dropped instead of failing the entire task.

In our evaluations, the models were given offline web search and web fetch tools that could access only a frozen index; Perplexity’s version uses the live web. Claude models were judged using Claude Opus 4.6, whereas Perplexity uses GPT-5.4. Our prompts differed slightly as well. Because the tools and grading logic differed from Perplexity’s harness, our results are not directly comparable to reported numbers on competitor models.

![](assets/figures/p122-1.png)

:::caption
**[Figure 8.11.3.A] WANDR soft F1 score** versus average cost per task across reasoning effort levels at a 980k token task budget (log scale). Costs are billed assuming a perfect cache hit rate, with web search fees excluded.
:::

<!-- p.123 -->

### 8.12 Multi-Agent

#### 8.12.1 Multi-Agent ProgramBench

We evaluated Claude Sonnet 5.5’s ability to operate in small multi-agent teams on ProgramBench, an agentic benchmark of 200 program reconstruction tasks. Each task involves rebuilding a codebase to reproduce a program’s behavior, using only the program’s compiled binary and documentation as a reference (more details in [Section 8.10.1](#8101-programbench)).

We compared two small-scale multi-agent harness configurations against the single-agent baseline: a fixed five-agent team and dynamically spawned asynchronous subagents. We evaluated the performance of each harness at time budgets of 1, 2, and 4 hours. For details on the harness and the budget mechanism, see the Opus 5.5 system card, Section 8.12. Figure 8.12.1.A shows a comparison of scores at each latency budget.

![](assets/figures/p123-1.png)

:::caption
**[Figure 8.12.1.A] Score vs. latency for the 166 “golden” ProgramBench tasks.** Multi-agent teams dominate the score–latency Pareto frontier. Latency is the derived latency per task (see Opus 5.5 system card, Section 8.12.5).
:::

Multi-agent teams dominated the score–latency Pareto frontier at increasingly tight time budgets. The async subagents team with a 1-hr budget exceeded the performance of a<!-- p.124 --> single agent with a 4-hr budget. Figure 8.12.1.B shows a comparison of total tokens across the arms and budgets.

![](assets/figures/p124-1.png)

:::caption
**[Figure 8.12.1.B] Score vs. tokens for the 166 “golden” ProgramBench tasks.** Tokens are a measure of everything that entered each agent’s context window once: new input (task prompt, tool results, messages from other agents) plus all generated output, thinking included, summed over agents and windows.
:::

This figure highlights the tradeoff between score and cost. Multi-agent teams produce and consume a larger number of tokens concurrently in order to accomplish more of their task within the given budget. Please note that the serving speeds of Claude Sonnet 5.5 in these evaluations may differ from what is experienced externally, and so the absolute scores and tokens reported within these latency budgets are not generalizable.

<!-- p.125 -->

### 8.13 Multimodal

#### 8.13.1 Chartography

Chartography[^16] is a chart-understanding benchmark from Surge AI covering a set of 100 tasks on specialized chart types rarely evaluated in existing benchmarks. These include Kaplan–Meier charts, candlestick charts, contour maps, wind rose diagrams, Sankey diagrams, Bode plots, and 3D surface plots. Because different chart types can be read to different degrees of precision, each answer is graded against an acceptable range set by experts for that specific chart rather than a single fixed tolerance.

The model is configured with adaptive thinking and `max` effort enabled in all runs. It is evaluated with and without tools. When evaluated with tools, the model is provided with a container with the image file and standard libraries installed and an image cropping tool. Our internal grading implementation of Chartography matches the tasks and expert-determined acceptable answer ranges in the official repository.[^17] To ensure comparable grading across models, we follow the Surge AI Leaderboard in using Gemini 3.5 Flash as a grader.

Claude Sonnet 5.5 achieved a score of 61.6% without tools and 90.2% with tools. Claude Opus 5.5 scored 64.4% and 89.0% and Claude Fable 5.1 scored 44.8% and 88.4% respectively. Sonnet 5.5’s raw visual reasoning performance lands below that of Claude Opus 5.5 and between GPT-6 Sol and GPT-6 Astra. With tools, Sonnet 5.5 is competitive with Claude Opus 5.5.

<!-- p.126 -->

![](assets/figures/p126-1.png)

:::caption
**[Figure 8.13.1.A] Chartography scores.** Claude models are evaluated with adaptive thinking and `max` effort, with and without tools. Scores are averaged over five runs. Shown with 95% CI. GPT-6 Sol and GPT-6 Astra scores as publicly reported by Surge AI, evaluated without tools.
:::

Claude Sonnet 5.5 shows a significant improvement in visual reasoning and tool-use capabilities over Claude Sonnet 5 and is competitive with Claude Opus 5.5. Both with and without tools, Sonnet 5.5 extends the score-cost frontier at lower cost points, while remaining competitive at higher effort levels.

<!-- p.127 -->

![](assets/figures/p127-1.png)

:::caption
**[Figure 8.13.1.B] Chartography scores, with and without tools.** Models are evaluated with adaptive thinking at various effort levels, with and without tools. We use the effort parameter to adjust the amount of test-time compute spent. Scores are averaged over five runs at each effort level. Shown with 95% CI. Costs are billed at API list prices using each run’s actual cache usage.
:::

#### 8.13.2 BenchCAD

BenchCAD[^18] is a benchmark for programmatic CAD reasoning built from 17,900 execution-verified CadQuery programs spanning 106 industrial part families, roughly half of which are anchored to real ISO, DIN, EN, ASME, and IEC specification tables. The benchmark decomposes CAD capability into four matched tasks; we report results on the Vision2Code task, which requires models to generate CadQuery code from multi-view renders.

The model is configured with adaptive thinking and `max` effort enabled in all runs, both with and without tools. When evaluated with tools, the model was provided with a container, with the image files and standard libraries installed, and an image cropping tool.<!-- p.128 --> We evaluated the model on a random 1,000-file subset of the published 17,900 Vision2Code files, which we have historically found to be indicative of scores on the full set within a 0.01 voxel IoU margin. We report voxel IoU scores averaged over five runs.

On the 1,000-file subset of BenchCAD Vision2Code, Claude Sonnet 5.5 achieved a voxel IoU score of 0.747 without tools and 0.963 with tools. Claude Opus 5.5 achieved scores of 0.730 and 0.962, whereas Claude Fable 5.1 scored 0.606 and 0.926.

![](assets/figures/p128-1.png)

:::caption
**[Figure 8.13.2.A] BenchCAD Vision2Code subset scores.** Claude models are evaluated with adaptive thinking and `max` effort, with and without tools. Scores are averaged over five runs and shown with 95% CI. GPT-5.6 Sol and GPT-6 Astra scores as publicly reported by OpenAI.
:::

Claude’s performance on this evaluation scales substantially with test-time compute, particularly when the models are equipped with tools that enable visual verification of intermediate outputs. With tools, Claude models extend the score-cost frontier at higher effort levels, achieving nearly perfect voxel IoU scores.

<!-- p.129 -->

![](assets/figures/p129-1.png)

:::caption
**[Figure 8.13.2.B] BenchCAD Vision2Code subset scores, with and without tools.** Models are evaluated with adaptive thinking at various effort levels. We use the effort parameter to adjust the amount of test-time compute spent. Scores are averaged over five runs at each effort level. Shown with 95% CI. Costs are billed at API list prices using each run’s actual cache usage.
:::

#### 8.13.3 OSWorld 2.1

OSWorld 2.1[^19] is a benchmark of 108 long-horizon computer use tasks in which an agent operates a live Ubuntu virtual machine via screenshots and mouse and keyboard actions. Each task is graded against a set of weighted checkpoints. We report two metrics: the partial score (mean per-task credit across checkpoints) and the strict pass rate (the fraction of tasks with every checkpoint satisfied), each as Pass@1 averaged over five independent runs. We used the benchmark's default settings (1080p resolution and a maximum of 500 action steps per task) at `max` effort. For tasks that require a model grader, we used Claude Opus 4.8.

<!-- p.130 -->

We used the September 10, 2026 versions (v2.1) of the benchmark’s task files, task assets, and companion web applications. The agent retains every screenshot and uses the Claude API’s server-side context management, which compacts the conversation once it exceeds 100k tokens. All models in this section were evaluated under the same configuration, which is unchanged from the Claude Opus 5.5 System Card.

Claude Sonnet 5.5 achieved a partial score of 80.1% and a strict pass rate of 43.5%. Claude Opus 5.5 scored 81.8% partial and 48.7% strict pass, and Claude Sonnet 5 scored 57.0% partial and 25.6% strict pass.

![](assets/figures/p130-1.png)

:::caption
**[Figure 8.13.3.A] OSWorld 2.1 scores across models.** Bars show the partial score and strict pass rate at `max` effort, with 95% confidence intervals over five runs.
:::

<!-- p.131 -->

![](assets/figures/p131-1.png)

:::caption
**[Figure 8.13.3.B] OSWorld 2.1 price versus performance for Claude Sonnet 5.5, Claude Opus 5.5, and Claude Sonnet 5.** Each point is one reasoning effort setting (levels differ by model), placed at its mean cost per task at API list prices for input, output, and prompt caching. Scores are partial-credit scores from the OSWorld 2.1 graders, averaged over five runs.
:::

<!-- p.132 -->

![](assets/figures/p132-1.png)

:::caption
**[Figure 8.13.3.C] OSWorld 2.1 price versus strict pass rate for Claude Sonnet 5.5, Claude Opus 5.5, and Claude Sonnet 5.** Each point is one reasoning effort setting (levels differ by model), placed at its mean cost per task at API list prices for input, output, and prompt caching. Strict pass rate counts a task only when every checkpoint is satisfied, averaged over five runs.
:::

### 8.14 Real-world professional tasks

#### 8.14.1 OfficeQA

OfficeQA is a public benchmark from Databricks that evaluates end-to-end grounded reasoning over a large corpus of historical U.S. Treasury Bulletin documents. Most OfficeQA questions require models to find the right tables within the documents they are given and perform precise numerical reasoning over them. We evaluate agentically, with the relevant documents preselected and provided as extracted text; OfficeQA Pro is the harder 133-question subset recommended for frontier models.

Claude Sonnet 5.5 achieved 76.9% on OfficeQA and 65.6% on OfficeQA Pro at `max` effort. This is below Claude Opus 5.5, which achieved 78.9% and 67.7%, and above Claude Sonnet 5, which achieved 75.1% and 62.1% under the same settings.

<!-- p.133 -->

#### 8.14.2 Legal Agent Benchmark

Legal Agent Benchmark (LAB) is an open-source benchmark from [Harvey AI](https://www.harvey.ai/) with more than 2,010 tasks across 27 distinct practice areas. Each task contains a closed universe of documents, which include email communication, firm templates, procedural files, and other client matter materials the agent must sift through to accomplish the task. The task instructions are written as a minimal “request for work” from a partner to an associate. The instructions also stipulate the expected output document and format. Evaluation is conducted pass/fail using an LLM as a judge across a suite of expert-written rubric criteria. Standard LAB reporting considers the task a success only if all criteria are met.

In addition to the public tasks, Harvey maintains a held-out set of 120 problems that is not publicly released. [Artificial Analysis](https://artificialanalysis.ai/evaluations/harvey-lab-aa) independently reports results on this held-out set for Harvey LAB, using a harness maintained by the Artificial Analysis team ([more on their methodology here](https://artificialanalysis.ai/methodology/intelligence-benchmarking#harvey-lab-aa)).

Claude Sonnet 5.5 achieved an 11.7% all-pass rate and a 92.1% mean criterion-pass rate on the held-out set at `high` effort (10% all-pass rate and 93.1% mean criterion-pass rate at `max` effort). As in our previous system card, scores for earlier models are those measured by Artificial Analysis and not those reported by Harvey so that every model is compared on the same harness. As a result, the scores may differ slightly from those in system cards published before that change.

#### 8.14.3 GDPval-AA

GDPval-AA v2.1, developed by [Artificial Analysis](https://artificialanalysis.ai/), is an independent evaluation framework that tests AI models on economically valuable, real-world professional tasks. The benchmark uses 220 tasks from OpenAI’s [GDPval gold database](https://huggingface.co/datasets/openai/gdpval),[^20] spanning 44 occupations across nine major industries. Tasks mirror actual professional work products, including documents, slides, diagrams, and spreadsheets. Models are given shell access and web browsing capabilities in an agentic loop to solve tasks, and performance is measured via Elo ratings derived from blind pairwise comparisons of model outputs, anchored to DeepSeek V4.1 Flash (`max`) at 1,600.

Claude Sonnet 5.5 scores an Elo of 1844 at `max` effort, only 2 points below Claude Opus 5.5 at `max` effort (1846). It is ahead of Claude Fable 5.1 at `max` (1735), Claude Sonnet 5 at `max` (1449), and all non-Claude models. At `xhigh` effort, Sonnet 5.5 scores 1725 while using about<!-- p.134 --> 67% fewer output tokens than at `max`. Evaluations were run independently by Artificial Analysis.[^21]

#### 8.14.4 AA-Briefcase

[AA-Briefcase](https://artificialanalysis.ai/articles/aa-briefcase) v1.1, developed by Artificial Analysis, is a new benchmark built by industry experts for measuring long-horizon knowledge work on complex projects. Models work through multi-week projects with many linked tasks and thousands of input source files. Grading combines rubric scoring and pairwise judging via a panel of frontier models to measure verifiable task success, analytical quality, and presentation quality.

Claude Sonnet 5.5 scores an Elo of 1811 at `max` effort, only 11 points below Claude Opus 5.5 at `max` (1822), and 1746 at `xhigh` effort. Both settings are ahead of Claude Fable 5.1 at `max` (1678), Claude Sonnet 5 at `max` (1359), and all non-Claude models. At `xhigh` effort, Sonnet 5.5 uses about 61% fewer output tokens than at `max`. Evaluations were run independently by Artificial Analysis.

#### 8.14.5 Toolathlon-Verified

Toolathlon is an agentic benchmark of 108 real-world tool use tasks spanning office productivity, e-commerce and operations, data analysis, and web research. The tasks start in apps that are prefilled with realistic data and are graded by execution-based checkers that verify both the resulting artifacts and changes in the related apps or websites. The benchmark exposes more than 600 tools across 32 applications. Tasks require correct tool selection, multi-step sequencing, and checker-exact outputs over long horizons; the trajectories in our runs averaged roughly 20–32 assistant turns. We evaluated against Toolathlon-Verified, the authors’ final release (June 2026), in which task prompts, ground truth, and evaluators were human-reviewed and finalized, with reference trajectories for eight models published for external validation.

Claude Sonnet 5.5 achieved 77.8% Pass@1, matching Claude Opus 5.5 and Claude Fable 5.1 (both 77.8%) and ahead of Claude Sonnet 5 (74.7%). Its Pass@3 was 85.2% and its Pass³ was 68.5%, and it averaged more assistant turns per trajectory (31.6) than the other models in the table. Of 324 trials, two (0.6%) were stopped by production safety classifiers and are counted as failures. Figures for the comparison models are reproduced from the Claude Opus 5.5 System Card. Following the paper’s protocol, we report Pass@1 averaged over<!-- p.135 --> three trials across all 108 tasks, alongside Pass@3 (at least one of three trials correct), Pass³ (all three trials correct), and the average number of assistant turns per trajectory.

<table><tbody>
<tr><th>Model</th><th>Pass@1</th><th>Pass@3</th><th>Pass³</th><th>Avg. turns</th></tr>
<tr><td><b>Claude Sonnet 5.5</b></td><td>77.8</td><td>85.2</td><td>68.5</td><td>31.6</td></tr>
<tr><td><b>Claude Opus 5.5</b></td><td>77.8</td><td>82.4</td><td>72.2</td><td>26.9</td></tr>
<tr><td><b>Claude Fable 5.1</b></td><td>77.8</td><td>81.5</td><td>73.1</td><td>23.7</td></tr>
<tr><td><b>Claude Opus 5</b></td><td>80.6</td><td>87.0</td><td>73.1</td><td>23.5</td></tr>
<tr><td><b>Claude Mythos 5</b></td><td>79.3</td><td>86.1</td><td>73.1</td><td>19.8</td></tr>
<tr><td><b>Claude Opus 4.8</b></td><td>79.9</td><td>88.0</td><td>71.3</td><td>20.4</td></tr>
<tr><td><b>Claude Sonnet 5</b></td><td>74.7</td><td>84.3</td><td>65.7</td><td>24.5</td></tr>
</tbody></table>

:::caption
**[Table 8.14.5.A] Toolathlon scores (internal harness).** Models are evaluated with adaptive thinking and `max` effort; Claude Sonnet 5.5, Claude Opus 5.5 and Claude Fable 5.1 were run with safety classifiers. Pass@1, Pass@3, and Pass³ are computed over all 108 tasks across three trials, per the paper’s protocol.
:::

Our harness mirrors the Toolathlon-Verified task definitions, prompts, and execution-based checkers with a small number of environment-specific setup patches, which we validated by rerunning two reference models ( Sonnet 5 and Opus 4.8) in our harness and matching the authors published results after excluding nulls. To control live dependency drift, we pin financial data feeds to a snapshot recorded at run time and pin container images. A small number of upstream checker defects (e.g., ground truth referencing a since-renamed repository) are left unchanged.

A note on comparability to the published leaderboard: our Sonnet 5 and Claude Opus 4.8 figures are 3.1 and 3.7 points higher than those on the published leaderboard (71.6% and 76.2%, respectively). About 1.8 points of the Sonnet 5 gap and 2.7 points of the Claude Opus 4.8 gap come from runs in which the authors’ harness produced no trajectory (8 of 324 for Sonnet 5; 11 of 324 for Claude Opus 4.8). The leaderboard counts these as failures; excluding them, our figures match the authors’ published reference trajectories within run-to-run noise.

<!-- p.136 -->

#### 8.14.6 AutomationBench

![](assets/figures/p136-1.png)

:::caption
**[Figure 8.14.6.A] AutomationBench scores.** At every point on its curve, Claude Sonnet 5.5 reaches a higher AutomationBench pass rate than Sonnet 5 does at the same or lower estimated cost per task. Costs are Zapier’s published per-task figures from its leaderboard for every model except Claude Sonnet 5.5, whose cost per task is Anthropic’s calculation from Zapier’s recorded token counts at list prices with prompt caching, the method used in the Claude Opus 5.5 System Card.
:::

AutomationBench[^22] is a benchmark from Zapier[^23] that measures whether an agent can complete a realistic end-to-end business workflow. Tasks are derived from real customer workflow patterns across sales, marketing, operations, support, finance, and HR. Each task places the agent inside a simulated company; across the benchmark there are roughly 500 REST API endpoints spanning 47 apps (CRM, Slack, Google Workspace, etc.). The agent is given a single natural-language instruction. It must then autonomously discover the right endpoints via search; make dozens of sequential, interdependent API calls; consult and obey layered business policy documents; and correctly avoid deliberately planted distractions. Grading is pass/fail for each task. A task passes only if all deterministic assertions on simulated app state hold (e.g., all the correct CRM updates were applied).

<!-- p.137 -->

Zapier evaluated Claude Sonnet 5.5 on its AutomationBench evaluation set. At `max` effort, Sonnet 5.5 scored 44.7%, with the API's default fallbacks enabled. Claude Opus 5.5 scored 42.5% after the tasks that had ended in a refusal were re-run with default fallbacks enabled (40.0% without the re-run, as reported in the Claude Opus 5.5 System Card).

### 8.15 Healthcare

We evaluated Claude Sonnet 5.5 on HealthBench, HealthBench Professional, and PhysicianBench to cover primarily patient-facing chatbot use cases, provider-facing chatbot use cases, and agentic healthcare tasks with electronic health record (EHR) tool use. All Claude models shown were run with safety classifiers enabled. To enable like-for-like comparison, we used the same grader model for all rubric grading within each evaluation. We resampled OpenAI’s model from their public API with no system prompt for HealthBench and HealthBench Professional, and used the same harness for all models for PhysicianBench. We then graded the responses with Opus, using the benchmark’s criteria. We used Claude Opus 4.8 for HealthBench and HealthBench Professional and Claude Opus 5 for PhysicianBench. Figure 8.15.A shows progress over time with each model at `max` effort.

![](assets/figures/p137-1.png)

:::caption
**[Figure 8.15.A] Healthcare evaluation scores of Claude models over time.** All models are run using `max` effort.
:::

HealthBench and HealthBench Professional scores are shown with and without the length adjustment that OpenAI, the benchmarks' developer, now applies: adjusted score = score − r × (L − 2,000) / 500, on a 0 to 100 scale, where L is the answer's length in characters and r is 2.99 for HealthBench and 1.47 for HealthBench Professional. An answer of 2,000 characters is left unchanged, and longer answers lose points and shorter answers gain them. All three constants (the 2,000-character reference and the two rates) were set by<!-- p.138 --> OpenAI, HealthBench Professional's rate being fitted on its own models. On HealthBench Professional at `max` effort, length adjustment changes the ranking. Before: Claude Opus 5.5 (77.1%) ≈ Claude Sonnet 5.5 (77.1%) > Claude Fable 5.1 (74.2%) > GPT-6 Astra (74.0%). After: GPT-6 Astra (70.3%) > Claude Sonnet 5.5 (69.2%) > Claude Opus 5.5 (65.6%) > Claude Fable 5.1 (62.1%). We therefore report both scores.

![](assets/figures/p138-1.png)

:::caption
**[Figure 8.15.B] Healthcare evaluation results and response times.**
:::

#### 8.15.1 HealthBench

At every effort level, Claude Sonnet 5.5 scores higher than Claude Opus 5.5 and Claude Fable 5.1 after length adjustment. Before length adjustment it is level with Claude Opus 5.5 from `low` to `xhigh` effort and slightly ahead at `max` (69.4% against 68.1%). At `max` effort it scores higher than every previous Claude model on both measures.

#### 8.15.2 HealthBench Professional

At `max` effort, Claude Sonnet 5.5 scores higher than every previous Claude model after length adjustment (69.2% against 65.6% for Claude Opus 5.5, the next highest). Before length adjustment it is level with Claude Opus 5.5 (77.1% for both) and above every other previous Claude model.

#### 8.15.3 PhysicianBench

PhysicianBench is a public benchmark of 100 physician tasks carried out in an EHR. At `max` effort, Claude Sonnet 5.5 passes 63.2% of attempts, well above Claude Sonnet 5 (37.4%),<!-- p.139 --> level with Claude Fable 5.1 (61.0%), about 6 points above Claude Opus 5 (57.6%) and about 5 points below Claude Opus 5.5 (68.4%). With 100 tasks, differences of 5 to 6 points are at the edge of what the benchmark can resolve.

#### 8.15.4 Effort and healthcare tasks

How much effort helps depends on the kind of task.

**General health questions (HealthBench):**

All five effort levels score within 0.7 points of each other on the length-adjusted score (64.7% to 65.4%). Response time is 8 to 13 seconds per answer from `low` to `xhigh` and about 36 seconds at `max`.

**Questions from health professionals (HealthBench Professional):**

`low`, `medium`, `high` and `xhigh` effort levels score within about 0.6 points of each other on the length-adjusted score (67.6% to 68.2%). `max` effort scores 69.2%, 1.0 to 1.6 points above them, which is within noise. `max` effort raises the raw score more, by 3 to 5 points (77.1% against 71.8% to 74.0%). Response time is 12 to 26 seconds per answer from `low` to `xhigh` effort and about 160 seconds at `max`.

**Agentic health tasks with EHR access (PhysicianBench):**

Effort matters a great deal. `low` and `medium` effort are not distinguishable (27.2% and 30.0%), and every step above that is a gain, with model time per task rising from under 2 minutes at `high` to about 4 minutes at `xhigh` and about 14 and a half minutes at `max`.

For current public question-answering benchmarks in health, `low` effort already gives nearly all of the length-adjusted score, and the raw score is highest at `max` effort. For agentic clinical benchmarks, there are significant gains from increased effort.

### 8.16 Multilingual performance

We evaluated Claude Sonnet 5.5 on two multilingual benchmarks, Global MMLU (GMMLU) and Multi-task Indic Language Understanding Benchmark (MILU),[^24] to assess performance across a range of languages.

GMMLU extends the standard MMLU evaluation across 42 languages, from high-resource languages such as French and German to low-resource languages such as Yoruba, Igbo, and<!-- p.140 --> Chichewa. MILU covers 11 languages—10 Indic languages (Bengali, Gujarati, Hindi, Kannada, Malayalam, Marathi, Odia, Punjabi, Tamil, and Telugu) and English—and tests culturally grounded knowledge comprehension.

#### 8.16.1 GMMLU results

On GMMLU, Claude Sonnet 5.5 achieved an average accuracy of 92.1% across 42 languages, behind Claude Opus 5.5 at 94.3% and Claude Fable 5.1 at 94.0%, and ahead of Claude Sonnet 5 at 89.2%.

![](assets/figures/p140-1.png)

:::caption
**[Figure 8.16.1.A] GMMLU average accuracy.** All Claude models used adaptive thinking at `max` effort. Scores were reported for a single trial. No tools or customized system prompts were provided to any model.
:::

#### 8.16.2 MILU results

On MILU, Claude Sonnet 5.5 achieved an average accuracy of 91.6% across 11 languages, behind Claude Opus 5.5 at 93.1% and Claude Fable 5.1 at 93.0%, and ahead of Claude Sonnet 5 at 89.3%.

<!-- p.141 -->

![](assets/figures/p141-1.png)

:::caption
**[Figure 8.16.2.A] MILU average accuracy.** All Claude models used adaptive thinking at `max` effort. Scores were averaged over 5 trials. No tools or customized system prompts were provided to any model.
:::

### 8.17 Life sciences capabilities

This section reports evaluations of capabilities that support beneficial life sciences research, covering bioinformatics, cell-based assay, and biomedical image analysis, medicinal chemistry, protein design, de novo protein binder design, and laboratory protocols. Unless otherwise noted, each Claude score is the average over five attempts per problem, sampled with adaptive thinking at `max` effort. Claude Sonnet 5.5 was evaluated through the API with its biology safeguards turned off, so these results reflect the capabilities of the underlying model rather than of the deployed system. When available, we also report scores for GPT‑6 Astra, run through the OpenAI API at `max` reasoning effort. Likewise, we report scores for Gemini 3.1 Pro at the highest level of thinking. Attempts blocked by safety filters on either model are excluded from our evaluation results.

<!-- p.142 -->

![](assets/figures/p142-1.png)

:::caption
**[Figure 8.17.A] Life science benchmarks.** Performance of Claude Sonnet 5.5 and comparison models across the benchmarks shown; per-benchmark results are discussed in the sections below.
:::

#### 8.17.1 BioMysteryBench

BioMysteryBench assesses a model’s ability to solve difficult analytical challenges that require interleaving computational analysis with biological reasoning. Given experimental<!-- p.143 --> datasets, the model must answer questions such as identifying a knocked-out gene from transcriptomic data or determining which virus infected a sample. Claude Sonnet 5.5 performs on par with Claude Sonnet 5 on the Human Solvable subset (89.2% vs. 87.5%) and above it on the Human Difficult subset (44.7% vs. 32.9%). Note that we reran all Claude models with two fewer domains removed from their network allowlist, while keeping those domains for GPT-6 Astra’s runs and Gemini 3.1 Pro's Human Difficult runs.

#### 8.17.2 LatchBio Bioinformatics

Developed by LatchBio, this set of evaluations assesses a model’s ability to solve challenging real-world bioinformatics problems. The SpatialBench Verified variant tests analysis of spatial transcriptomics and chromatin-accessibility data and the SingleCellBench variant tests analysis of single-cell RNA sequencing data. For both variants, Claude has access to a bash tool for code execution, a file editor, and a prespecified set of installed packages. Claude Sonnet 5.5 performs on par with Claude Sonnet 5 on both (SpatialBench Verified 72.5% vs. 68.9%; SingleCellBench 59.1% vs. 56.5%), and on par with Claude Opus 5.5 on both (72.0% and 61.2%).

#### 8.17.3 Morphology-to-molecule matching

Developed with Axiom Bio, this benchmark assesses whether a model can match four sets of multi-channel cell imaging data from Axiom’s human liver in-vitro assay to the four shuffled molecule-dose perturbations that treated the wells in each image set. Claude Sonnet 5.5 performs better than Claude Sonnet 5 (25.0% vs. 6.8%) and on par with Claude Fable 5.1 (25.8%).

#### 8.17.4 Medicinal Chemistry

This benchmark assesses whether a model can reason about absorption, distribution, and metabolism (ADME)-related properties of drug-like molecules. Each of the 504 questions presents several real compounds from drug discovery programs as chemical structures and asks which candidate had the highest or lowest measured value of one such property. Claude Sonnet 5.5 performs on par with Claude Opus 5.5 (65.3% vs. 63.5%).

#### 8.17.5 Protein Design

These benchmarks assess Claude’s protein design abilities. The Sequence Generation task assesses Claude’s ability to generate novel protein sequences conditioned on a variety of design constraints. The Library Ranking task assesses Claude’s ability to prioritize protein designs for experimental testing. We ran only 1 attempt per problem for Sequence<!-- p.144 --> Generation and 3 attempts per problem for Library Ranking. Claude Sonnet 5.5 shows large improvements over Claude Sonnet 5 on both (Sequence Generation 51.0% vs. 20.2%; Library Ranking 54.8% vs. 44.0%).

#### 8.17.6 De novo protein binder design

This benchmark assesses whether Claude can carry out an extended protein design campaign on its own. For each of 15 protein targets, Claude is given the target’s structure and a fixed budget of 24 hours of wall-clock time to design a set of 30 miniprotein binders against the target. The protein targets are described in this [blog post](https://www.anthropic.com/research/Claude-accelerates-protein-design); we excluded Cas9 from this evaluation. Claude Sonnet 5.5 performs on par with Claude Opus 5.5 (82.3% vs. 82.6%).

#### 8.17.7 Biomedical image analysis

This benchmark assesses a model’s ability to carry out quantitative analyses of biomedical images using data from public biomedical image analysis competitions. Task inputs span CT, MRI, histopathology, dermoscopy, retinal, ultrasound, microscopy, and other imaging. We scale the scoring to reflect Claude’s performance relative to the best achieved results from the associated competition. We ran 1 attempt per problem. Claude Sonnet 5.5 achieves similar performance to Claude Opus 5.5 (72.2% vs. 71.4%). GPT-6 Astra leads with a score of 77.5% and Gemini 3.1 Pro scored 37.8% (computed over the 89 of its 91 cases that completed; two did not finish and are excluded from the score).

#### 8.17.8 Protocols

This assessment looks at models’ ability to assist with molecular biology protocols. The Troubleshooting variant has Claude detect and fix issues in protocols. The Understanding (V2) variant, a set created by Benchling, gives Claude a real laboratory protocol (such as a protocols.io document, vendor manual, or core facility guide) and a practical question about applying or adapting it. For both variants, Claude Sonnet 5.5 improves over Claude Sonnet 5 (Troubleshooting 67.3% vs. 49.9%; Understanding (V2) 66.6% vs. 58.9%).
[^11]: Deng, X., et al. (2025). SWE-Bench Pro: Can AI agents solve long-horizon software engineering tasks? arXiv:2509.16941. [https://arxiv.org/abs/2509.16941](https://arxiv.org/abs/2509.16941)

[^12]: Yang, J., et al. (2024). SWE-Bench Multimodal: Do AI systems generalize to visual software domains? arXiv:2410.03859. [https://arxiv.org/abs/2410.03859](https://arxiv.org/abs/2410.03859)

[^13]: Proximal (2026). FrontierSWE v2. [https://www.frontierswe.com/blog/v2](https://www.frontierswe.com/blog/v2)

[^14]: Phan, L., et al. (2025). Humanity’s Last Exam. arXiv:2501.14249. [https://arxiv.org/abs/2501.14249](https://arxiv.org/abs/2501.14249)

[^15]: Zhong, J., et al. (2026). DRACO: A cross-domain benchmark for Deep Research Accuracy, Completeness, and Objectivity. arXiv:2602.11685. [https://arxiv.org/abs/2602.11685](https://arxiv.org/abs/2602.11685)

[^16]: Surge AI (2026). Chartography: A benchmark for professional chart understanding. Surge AI. [https://surgehq.ai/blog/chartography](https://surgehq.ai/blog/chartography)

[^17]: Surge AI (2026). Chartography [Code repository]. GitHub. [https://github.com/surge-ai/chartography](https://github.com/surge-ai/chartography)

[^18]: Zhang, H., et al. (2026). BenchCAD: A comprehensive, industry-standard benchmark for programmatic CAD. arXiv:2605.10865. [https://arxiv.org/abs/2605.10865](https://arxiv.org/abs/2605.10865)

[^19]: Yuan, M., et al. (2026). OSWorld 2.0: Benchmarking computer use agents on long-horizon real-world tasks. arXiv:2606.29537. [https://arxiv.org/abs/2606.29537](https://arxiv.org/abs/2606.29537)

[^20]: Patwardhan, T., et al. (2025). GDPval: Evaluating AI model performance on real-world economically valuable tasks. arXiv:2510.04374. [https://arxiv.org/abs/2510.04374](https://arxiv.org/abs/2510.04374)

[^21]: Artificial Analysis ran GDPval-AA v2.1 and AA-Briefcase v1.1 on a pre-release deployment of Sonnet 5.5 on our native Claude Platform, which we found to have a bug that can degrade responses to requests that use structured outputs. We expect the effect on Sonnet 5.5’s scores, if any, to be small and to understate its performance. That bug has since been fixed.

[^22]: Shepard, D., and Salimans, R. (2026). AutomationBench. arXiv:2604.18934. [https://arxiv.org/abs/2604.18934](https://arxiv.org/abs/2604.18934)

[^23]: Results are on release 1.0.6 of Zapier's private evaluation set.

[^24]: Verma, S., et al. (2024). MILU: A multi-task Indic language understanding benchmark. arXiv:2411.02538. [https://arxiv.org/abs/2411.02538](https://arxiv.org/abs/2411.02538)

