<!-- source: source.pdf pages 115-144 -->

<!-- p.115 -->

## 8 Capabilities

### 8.1 Evaluation summary

<table><tbody>
<tr><th colspan="2" rowspan="2">Evaluation</th><th colspan="2">Claude models</th><th colspan="2">Other models</th></tr>
<tr><th>Claude Sonnet 5</th><th>Claude Sonnet 4.6</th><th>GPT-5.5</th><th>Gemini 3.5 Flash</th></tr>
<tr><th colspan="2">SWE-bench Pro</th><td><b>63.2</b></td><td>58.1</td><td>58.6</td><td>55.1</td></tr>
<tr><th colspan="2">Terminal-Bench 2.1</th><td>80.4</td><td>67.0</td><td><b>83.4</b><br><small>(Codex CLI)</small></td><td>76.2</td></tr>
<tr><th colspan="2">BrowseComp</th><td><b>84.7</b><br><small>(single agent)</small><br><b>86.6</b><br><small>(multi agent)</small></td><td>76.2</td><td>84.4</td><td>-</td></tr>
<tr><th rowspan="2">Humanity’s Last Exam</th><td><i><b>No tools</b></i></td><td><b>43.2</b></td><td>34.6</td><td>41.4</td><td>40.2</td></tr>
<tr><td><i><b>With tools</b></i></td><td><b>57.4</b></td><td>46.8</td><td>52.2</td><td>-</td></tr>
<tr><th colspan="2">OSWorld-Verified<sup>[^14]</sup></th><td><b>81.2</b></td><td>78.5</td><td>78.7</td><td>78.4</td></tr>
<tr><th colspan="2">FrontierCode v1</th><td><b>38.8</b></td><td>15.1</td><td>25.5</td><td>-</td></tr>
<tr><th colspan="2">GDPval-AA v2<sup>[^15]</sup></th><td><b>1618</b></td><td>1395</td><td>1509</td><td>1357</td></tr>
<tr><th colspan="2">AutomationBench</th><td>13.5</td><td>5.3</td><td>12.9</td><td><b>14.5</b></td></tr>
<tr><th rowspan="2">Legal Agent Benchmark</th><td><b>Full Public Set</b></td><td><b>8.9</b></td><td>8.0</td><td>-</td><td>-</td></tr>
<tr><td><b>Harvey’s Held-Out Set</b></td><td><b>5.8</b></td><td>5.4</td><td>2.1</td><td>0.8</td></tr>
<tr><th colspan="2">HealthBench Professional</th><td><b>57.8</b></td><td>44.2</td><td>51.8</td><td>-</td></tr>
</tbody></table>

<!-- p.116 -->

:::caption
**[Table 8.1.A] Capability evaluation summary.** Unless otherwise noted, all Claude Sonnet 5 results use the following standard configuration: adaptive thinking at max effort, default sampling settings (temperature, top_p), averaged over 5 trials. Context window sizes are evaluation-dependent. Standard configurations use 1M tokens; BrowseComp uses a 10M-token limit with context compaction (triggered at 200k). Other evaluations range from 300k to 1M tokens. The best score in each row is **bolded**. Competitor figures are drawn from the respective developers’ published system cards or benchmark leaderboards.
:::

### 8.2 SWE-bench Verified, Pro, Multilingual, and Multimodal

SWE-bench (Software Engineering Bench) tests AI models on real-world software engineering tasks. We report four variants, where the score is the average over five trials:

- SWE-bench **Verified**[^16] is a 500-problem subset, each verified by human engineers as solvable. Claude Sonnet 5 achieved 85.2%.
- SWE-bench **Pro**[^17] is a harder variant: problems drawn from actively-maintained repositories with larger, multi-file diffs and reduced public ground-truth leakage. Sonnet 5 achieved 63.2%.
- SWE-bench **Multilingual** extends the format to 300 problems across 9 programming languages. Sonnet 5 achieved 78.3%.
- SWE-bench **Multimodal**[^18] adds visual context (screenshots, design mockups) to the issue descriptions (see Section 9.3 of the [Claude Opus 4.7 System Card](https://cdn.sanity.io/files/4zrzovbb/website/037f06850df7fbe871e206dad004c3db5fd50340.pdf) for details on the internal harness). Sonnet 5 achieved 28.1%.

All SWE-bench variants use the standard configuration, with thinking blocks included in the sampling results. For our memorization screening, see Section 6.2.1 in the [Mythos Preview System Card](https://www-cdn.anthropic.com/08ab9158070959f88f296514c21b7facce6f52bc.pdf).

### 8.3 Terminal-Bench 2.1

Terminal-Bench 2.1[^19] tests AI models on real-world coding tasks in terminal and command-line environments. We’re using [mini-SWE-agent](https://swe-agent.com/latest/) as a harness, as it’s more robust to timeouts compared to the Terminus-2. At `xhigh` effort, Terminus-2 experiences 2.7× more timeouts than mini-SWE-agent, due to the way it waits for command execution through a tmux session; this makes final scores noisier and less legible.

<!-- p.117 -->

On a [GKE cluster](https://www.anthropic.com/engineering/infrastructure-noise) with 1× timeout rate and 3× memory ceiling before pod preemption, Claude Sonnet 5 achieves 80.4% mean reward, averaged over 5 attempts for each one of the 89 unique tasks (for a total of 445 trials), at `xhigh` effort.

Sonnet 4.6 achieved a 67% score on the same evaluation and same infrastructure, at `high` effort.

### 8.4 FrontierCode

FrontierCode[^20] is an agentic coding benchmark of 150 software engineering tasks created by Cognition. Tasks are derived from real pull requests in open-source repositories: e.g. fixing websocket bugs in the Python framework `aiohttp`, hardening Prisma’s browser bundle, or extending JSON schema linting rules.

Each task gives the agent a checked-out repository and a single issue description; the agent then works autonomously in a containerized environment to produce a final patch, with no human intervention and no timeout information. Patches are graded against blocking functional criteria (primarily held-out unit tests) plus weighted rubric criteria, including model-graded checks for required test coverage and prohibited implementation patterns. Tasks were authored by maintainers of the underlying repositories and individually reviewed by Cognition researchers, with a random subset manually solved to verify fairness.

<!-- p.118 -->

![](assets/figures/p118-1.png)

:::caption
**[Figure 8.4.A] FrontierCode v1 score as a function of average cost per task (USD, log scale)** across effort settings for five models. Costs are recomputed from Cognition’s published per-task token splits at API list rates (Sonnet $3/$15, Opus 4.8 $5/$25, Fable 5 $10/$50, GPT-5.5 $5/$0.50/$30 per MTok; Claude cache 0.1× read / 1.25× write, 5-minute TTL). GPT-5.5 was not evaluated at max effort and Claude Sonnet 4.6 was not evaluated at low or x-high.
:::

### 8.5 CursorBench

CursorBench[^21] is an agentic coding benchmark from Cursor, composed of real coding tasks (drawn from internal use and external traffic) and executed in Cursor’s production agent harness. All scores and per-task costs were measured and reported independently by Cursor. Claude Sonnet 5 scored 61.2% compared to Sonnet 4.6 at 49% and Opus 4.8 at 63.8%.

<!-- p.119 -->

![](assets/figures/p119-1.png)

:::caption
**[Figure 8.5.A] CursorBench score as a function of average cost per task (USD, log scale)** across effort settings for six models. Claude Fable 5, Claude Opus 4.8, Claude Opus 4.7, and GPT-5.5 scores and costs were measured and reported by Cursor in their production harness; Claude Sonnet 5 and Claude Sonnet 4.6 costs are recomputed at $3/$15 per MTok (in/out) with a 5-minute cache TTL. GPT-5.5 was not evaluated at max effort and Claude Sonnet 4.6 was not evaluated at xhigh.
:::

### 8.6 USAMO 2026

The USA Mathematical Olympiad (USAMO) is a six-problem, two-day proof-based competition for high school students. It is the next step of the math olympiad track in the US after the American Invitational Mathematics Examination (AIME), which was a popular AI benchmark last year but is now saturated. The 2026 USAMO took place on March 21–22, 2026, after almost all of Claude Sonnet 5’s pretraining data was collected, and we are confident that there was no contamination.

Because USAMO solutions are proofs rather than short answers, grading can be challenging and subjective. We base our grading on the MathArena methodology, where each proof is rewritten by a neutral model (Gemini 3.1 Pro) and judged by a panel of 3 frontier models (we<!-- p.120 --> used Gemini 3.1 Pro, Claude Opus 4.6, and Claude Mythos Preview) according to defined rubrics. The final score is the minimum given by any judge.

Claude Sonnet 5 scored 79.5%, averaging over 10 attempts per problem. We used high effort with a 300k token limit; higher effort settings sometimes exceeded the token limit. Under similar settings, Sonnet 4.6 scored 55.0%, Opus 4.8 scored 96.7% and Mythos 5 scored 99.8% on the same evaluation.

### 8.7 ArxivMath

ArXivMath is a final-answer benchmark of research-level mathematics maintained by MathArena. Problems are extracted monthly from recent arXiv paper abstracts, then filtered through automated and manual checks to ensure they are self-contained, non-trivial, and verifiable. Because problems are drawn from active research, the benchmark is more realistic and more closely connected to mathematical research than contest or olympiad benchmarks.

We evaluate using the April and May 2026[^22] releases (81 problems total), chosen to avoid contamination with Sonnet 5’s training data. Sonnet 5 scored 65.7% without tools and 72.2% with tools, both with extended thinking and averaged over four attempts per problem.[^23]

<!-- p.121 -->

![](assets/figures/p121-1.png)

:::caption
**[Figure 8.7.A] ArxivMath (April and May) accuracy scores.** Claude Opus 4.8 and Claude Sonnet 5 were
:::

evaluated internally with extended thinking; Claude Fable 5, GPT-5.5, and Gemini 3.5 Flash scores are from the MathArena leaderboard.

### 8.8 ProgramBench

ProgramBench[^24] is a long context agentic coding benchmark of 200 program-reconstruction tasks. Given only a binary compiled from an open-source project and that project’s documentation, the agent must rebuild a codebase that reproduces the original program’s behavior without internet access or decompilation tools. Tasks range from small terminal utilities (jq, ripgrep) to large systems (FFmpeg, SQLite, the PHP interpreter). Submissions are graded against execution-based behavioral tests—247,000+ across the benchmark, generated via agent-driven fuzzing.

We exclude 34 tasks for which the reference binary itself scores below 0.9 on the hidden test suite (indicating test flakiness), leaving 166 tasks, and within those tasks we score only against tests the reference binary passes. We report hidden test pass rate across 5 episodes, each continuing from the previous episode’s codebase with a fresh context budget of up to 1M tokens. On this set, Claude Sonnet 5 scores 76–86%, compared to 52–74% for Claude Sonnet 4.6. For reference, Claude Opus 4.8 scores 80–90% and Mythos 5<!-- p.122 --> scores 84–93%. We believe ProgramBench is a strong measure of long context coding performance: Sonnet 5 episodes cover a range of context lengths up to the full 1M token window, and the tasks test long context capabilities that closely align with practical downstream use cases.

### 8.9 Agentic search

#### 8.9.1 HLE

Humanity’s Last Exam (HLE) is a multi-modal benchmark at the frontier of human knowledge, comprising 2,500 questions.

We tested Claude Sonnet 5 in two configurations: (1) reasoning-only without tools, and (2) with web search, web fetch, programmatic tool calling, and code execution. In all runs, thinking was set to auto and the total tokens used across contexts was capped at 1M. Context compaction was not used for these results. Claude Opus 4.6 served as the model grader. “No tools” results are not reproducible via the Public API as some problems exceed its 1 hour sampling limit.

To guard against result contamination in the tools variant, we blocklist known HLE-discussing sources for both the searcher and fetcher (see Appendix 9.1). We also use Claude Opus 4.6 to review all transcripts and flag any that appear to have retrieved answers from HLE-specific sources; confirmed cases are re-graded as incorrect.

![](assets/figures/p122-1.png)

:::caption
**[Figure 8.9.1.A] Humanity’s Last Exam accuracy scores.** Gemini and GPT model scores are taken from published results.
:::

<!-- p.123 -->

![](assets/figures/p123-1.png)

:::caption
**[Figure 8.9.1.B] HLE scores at varying reasoning effort levels.** Each datapoint represents a single run per model up to 1M total tokens used at various effort levels.
:::

#### 8.9.2 BrowseComp

BrowseComp[^25] tests an agent’s ability to find hard-to-locate information on the open web. We ran Claude Sonnet 5 with web search, web fetch, programmatic tool calling, and code execution.[^26] Sonnet 5 scored 84.7% using adaptive thinking at maximum effort with a 10M-token limit. To extend beyond the 1M-token context window, we used context compaction, triggered at 200k tokens. We use an evaluation blocklist to avoid contamination (see [Appendix 9.2](#92-blocklist-used-for-browsecomp)).

Claude Sonnet 5 is comparable to Claude Opus 4.8 in accuracy for a given task cost.

<!-- p.124 -->

![](assets/figures/p124-1.png)

:::caption
**[Figure 8.9.2.A] BrowseComp test-time compute scaling** at max effort when varying token limits.
:::

### 8.10 Multimodal

Claude Sonnet 5 narrows the gap to Claude Opus 4.8 on multimodal reasoning, with the largest gains over Claude Sonnet 4.6 on chart understanding (ChartMuseum +10.8pp without tools) and in tool-assisted settings. We report five benchmarks spanning professional document QA (GDP.pdf), GUI agents (OSWorld-Verified), programmatic CAD generation (BenchCAD), and scientific chart reasoning (ChartMuseum, CharXiv Reasoning). Where the harness supports it, we evaluate both with and without tools—a Python execution environment and an image-cropping tool—and find that tool access yields consistent, large gains.

#### 8.10.1 GDP.pdf

[GDP.pdf](https://surgehq.ai/benchmarks/gdp-pdf) is an expert multimodal reasoning benchmark from Surge AI consisting of 100 real-world prompts and PDFs drawn directly from professional workflows across ten domains, including finance, healthcare, legal, engineering, and insurance. The benchmark tests whether models can parse, cross-reference, and synthesize the dense documents that underpin enterprise work—interpreting multi-page dosage tables, isolating clauses buried in nested exhibits, and reconciling figures across quarterly filings.

<!-- p.125 -->

We evaluated GDP.pdf on an internal harness, both with and without tools. When evaluated without tools, the model is provided with base64-encoded PDFs to match Surge’s input prompts. However, unlike Surge, we truncate (rather than drop) any PDFs that do not fit our API’s 32MB request size limit. We use Opus 4.7 as a judge instead of Gemini 3 Flash. When evaluated *with* tools, the model is provided with a container—with the PDF file and standard Python libraries installed—and an image cropping tool. We report mean criteria pass rate, the fraction of rubric conditions satisfied per task, rather than strict pass rate. We evaluate the model on the full 100 prompts and average scores over five runs.

On GDP.pdf, Claude Sonnet 5 achieved a mean criteria pass rate of 67.5% without tools and a score of 81.6% with tools. Sonnet 5 beats Claude Sonnet 4.6, which scores a 66.9% without tools and a 78.6% with tools. We note that we were not able to reproduce Surge’s reported numbers and that both mean criteria pass rates and strict pass rates trail behind those from Surge’s runs. We view these scores as directionally representative of differences in performances between Claude models. We updated these numbers from the previous Claude Fable 5 and Mythos 5 system cards by increasing the max output tokens to 128k which slightly increased performance.

![](assets/figures/p125-1.png)

:::caption
**[Figure 8.10.1.A] GDP.pdf scores.** Models are evaluated with adaptive thinking and max effort, with and without Python tools. Mean criteria pass rate scores are averaged over five runs. Shown with 95% CI.
:::

<!-- p.126 -->

#### 8.10.2 OSWorld-Verified

OSWorld[^27] is a multimodal benchmark that evaluates an agent’s ability to complete real-world computer tasks, such as editing documents, browsing the web, and managing files, by interacting with a live Ubuntu virtual machine via mouse and keyboard actions. We followed the default settings with 1080p resolution and a maximum of 100 action steps per task.

We changed how we run the OSWorld-Verified evaluation to better reflect real-world performance. As noted in the [Claude Opus 4.8 System Card](http://anthropic.com/claude-opus-4-8-system-card), the changes are a zoom-tool bug fix affecting batched actions and an increase in the per-turn token limit from 16K to 128K. We then re-evaluated Claude Sonnet 4.6 with these changes and found that we have been underreporting OSWorld performance on it. We report performance below.

Claude Sonnet 5 achieved an OSWorld score of 81.2% (first-attempt success rate, averaged over five runs).

![](assets/figures/p126-1.png)

:::caption
**[Figure 8.10.2.A] External OSWorld-Verified scores on max effort across models.** Claude models evaluated on OSWorld-Verified (361 tasks, 100 steps) with adaptive thinking at max effort. Scores are pass@1 averaged over five runs. Gemini and GPT model scores are taken from published results.
:::

<!-- p.127 -->

#### 8.10.3 BenchCAD

BenchCAD is a benchmark for programmatic CAD reasoning built from 17,900 execution-verified CadQuery programs spanning 106 industrial part families, roughly half of which are anchored to real ISO, DIN, EN, ASME, and IEC specification tables. The benchmark decomposes CAD capability into four matched tasks and we report results on the Vision2Code task which requires models to generate CadQuery code from multi-view renders.

Our internal implementation of BenchCAD matches the reference implementation, except for several minor modifications, including the following. First, we corrected a typo in the reference system prompt that swapped the top-left/top-right and bottom-left/bottom-right camera positions in the rendered views provided to the model. Second, we updated the grading to accept raw shapes in addition to Workplanes. Third, we omit 26 records whose CadQuery code failed to produce a STEP file. Both the system-prompt correction and the grading change have since been merged into the reference repository.

We incorrectly stated in the Claude Fable 5 and Mythos 5 System Card that the results reflected both the system prompt change and the grading change. We have since issued a correction to the system card indicating that the scores reflected only the system prompt change, not the grading change. The scores reported in this section are the first computed with both changes in place. We note that scores were not meaningfully affected by the grading change.

We ran an ablation on a subset of Vision2Code files, both with and without tools. When evaluated with Python tools, the model was provided with a container—with the image files and standard Python libraries installed—and an image cropping tool. We evaluate the model on a random subset of 1,000 of the full 17,874 Vision2Code files and average voxel IoU over five runs.

On this subset, Sonnet 5 achieved a voxel IoU of 0.266 without tools and 0.373 with tools. Claude Sonnet 4.6 scored 0.267 and 0.327 in the same settings—effectively tied with Sonnet 5 in the no-tools condition, but trailing it by 0.046 with tools.

<!-- p.128 -->

![](assets/figures/p128-1.png)

:::caption
**[Figure 8.10.3.A] BenchCAD Vision2Code subset scores.** Models are evaluated with adaptive thinking and max effort, with and without Python tools. Scores are averaged over five runs. Shown with 95% CI.
:::

#### 8.10.4 ChartMuseum

ChartMuseum is a chart question answering benchmark consisting of 1,162 expert-annotated questions over real-world chart images drawn from 184 sources, including academic figures, infographics, and unconventional chart designs. The benchmark specifically targets questions that require visual reasoning—for example, comparing unlabeled visual elements, tracking trajectories, and judging spatial relationships.

Our internal implementation of ChartMuseum matches student and teacher prompts in the official ChartMuseum repository. However, we use a Claude Sonnet 4.6 grader instead of GPT-4.1-mini. The model is configured with adaptive thinking and max effort enabled in all runs, both with and without Python tools. When evaluated with Python tools, the model is provided with a container—with the image file and standard Python libraries installed—and an image cropping tool. We evaluate the model on the test split and average scores over five runs.

On ChartMuseum, Claude Sonnet 5 achieved 70.1% without tools and 86.7% with tools, improving over Claude Sonnet 4.6 (59.3% and 80.9%). It trails Claude Opus 4.8 (75.8% and 89.7%).

<!-- p.129 -->

![](assets/figures/p129-1.png)

:::caption
**[Figure 8.10.4.A] ChartMuseum scores.** Models are evaluated with adaptive thinking and max effort, with and without Python tools. Scores are averaged over five runs. Shown with 95% CI.
:::

#### 8.10.5 CharXiv Reasoning

CharXiv Reasoning is a comprehensive chart understanding evaluation suite built from 2,323 real-world charts sourced from arXiv papers spanning eight major scientific disciplines. The benchmark tests whether models can synthesize visual information across complex scientific charts to answer questions requiring multi-step reasoning.

The model is configured with adaptive thinking and max effort enabled in all runs, both with and without Python tools. When evaluated with Python tools, the model is provided with a container—with the image file and standard Python libraries installed—and an image cropping tool. The model is graded using the same prompts as in the reference implementation. However, instead of GPT-4o, we use Claude Sonnet 4.6 as the grader model. We evaluate the model on 1,000 questions from the validation split and average scores over five runs.

On CharXiv Reasoning, Claude Sonnet 5 achieved 77.0% without tools and 88.3% with tools, improving over Claude Sonnet 4.6 (71.6% and 85.3%). It slightly trails Claude Opus 4.8 (80.5% and 89.9%).

<!-- p.130 -->

![](assets/figures/p130-1.png)

:::caption
**[Figure 8.10.5.A] CharXiv Reasoning scores.** Claude models are evaluated with adaptive thinking and max effort, with and without Python tools. Scores for Claude models are averaged over five runs. Shown with 95% CI.
:::

<!-- p.131 -->

### 8.11 Real-world professional tasks

#### 8.11.1 OfficeQA

![](assets/figures/p131-1.png)

:::caption
**[Figure 8.11.1.A] OfficeQA and OfficeQA Pro exact-match accuracy on Anthropic’s internal agentic harness.** All models were run with adaptive thinking at max effort except Claude Opus 4.7, which was run at its default effort setting. Scores are the mean of 5 trials for Claude Sonnet 5 and Claude Opus 4.7, and a single trial for Claude Sonnet 4.6 and Claude Opus 4.8.
:::

[OfficeQA](https://www.databricks.com/blog/introducing-officeqa-benchmark-end-to-end-grounded-reasoning) is a public benchmark from Databricks that evaluates end-to-end grounded reasoning over a large corpus of historical U.S. Treasury Bulletin documents. Models must locate relevant tables across the corpus and perform precise numerical reasoning over them. We evaluate agentically, with documents provided as extracted text in a sandboxed environment and code-execution tools available; OfficeQA Pro is the harder 133-question subset recommended for frontier models. Scores are exact-match (mean of five trials), with episodes that exhaust the output budget scored as incorrect.

Claude Sonnet 5 achieves 73.3% on OfficeQA and 59.4% on OfficeQA Pro, improving over Claude Sonnet 4.6 (68.7% and 53.4%). Both models produce long reasoning at maximum<!-- p.132 --> effort, and a fraction of episodes (~9–15%) reach the per-turn output limit before emitting a final answer; these are scored as incorrect, so figures are conservative.

OfficeQA scores are highly sensitive to the evaluation harness: settings that require the model to parse the raw PDF corpus directly yield substantially lower absolute scores for all models, and cross-report comparisons should account for this.

#### 8.11.2 Real-World Finance V2

Real-World Finance v2 is an internally developed evaluation that assesses a model’s ability to complete complex, long-horizon financial-analysis tasks of the kind performed by finance professionals—for example, building and auditing financial models, valuation analyses, and producing client-ready work products from realistic input materials. The suite comprises 294 complex, realistic tasks representative of the day-to-day work of finance professionals. Because these tasks have open-ended deliverables rather than single correct answers, we evaluate them as pairwise comparisons: two models attempt the same task, and a model-based grader expresses a preference between the two work products. We report head-to-head win rates (and Elo derived from them), an approach similar to other published evaluations of professional work products.

Sonnet 5 (1219) is statistically tied with Opus 4.7 (1207) and Opus 4.8 (1222), +219 over Sonnet 4.6 (Sonnet 5 wins 69% vs. Sonnet 4.6), and clearly below Fable 5 (Fable wins 69% vs. Sonnet 5).

<!-- p.133 -->

![](assets/figures/p133-1.png)

:::caption
**[Figure 8.11.2.A] Real-World Finance v2 ELO.** Each model attempts 294 quantitative-finance tasks; a Claude Opus 4.8 grader compares deliverables pairwise, and ratings are fit via Bradley-Terry with Sonnet 4.6, Opus 4.8, Mythos, and Fable 5 anchored to their previously published values. Error bars are 95% bootstrap CIs.
:::

#### 8.11.3 Legal Agent Benchmark

Legal Agent Benchmark[^28] (LAB) is an open-source benchmark created by [Harvey AI](https://www.harvey.ai/). The benchmark consists of 1,200+ tasks across 24 distinct practice areas. Each task contains a closed universe of documents (.xlsx, .docx, .eml, .pptx) which include email communication, firm templates, procedural files, and other client-matter materials the agent must sift through in order to accomplish the task. The task instructions are written as a minimal “request for work” from partner to associate. Task instructions also stipulate the expected output document and format. Evaluation is conducted pass/fail using an LLM-as-Judge across a suite of expert-written rubric criteria (criteria per evaluated task: min=23, median=56, max=194). The LAB standard reporting considers the task a success only if all criteria are met.

We tested Claude Sonnet 5 against 1,235 problems (16 of the 1,251 problems were excluded due to data defects; exclusions were identified before testing) and achieved 8.92% (± 0.36, n=5) all-pass rate and 88.26% mean criterion-pass rate (adaptive thinking, max effort). Sonnet 4.6 achieved 8.00% (± 0.19, n=5) with an 88.48% mean criterion-pass rate. Per<!-- p.134 --> Harvey’s evaluation on their held-out set, Claude Sonnet 5 achieves a 5.8% all-pass rate and a 91.2% mean criterion-pass rate. Our harness is an internal reimplementation that preserves LAB’s task content, rubric criteria, all-pass scoring, default judge model (Sonnet 4.6), with a reduced toolset. The public harness exposes bash, read, write, edit, glob, grep tools, whereas we only expose bash and a Python tool.

#### 8.11.4 GDPval-AA v2

GDPval-AA v2, developed by [Artificial Analysis](https://artificialanalysis.ai/), is an independent evaluation framework that tests AI models on economically valuable, real-world professional tasks. The benchmark uses 220 tasks from OpenAI’s [GDPval gold database](https://huggingface.co/datasets/openai/gdpval)[^29], spanning 44 occupations across 9 major industries. Tasks mirror actual professional work products including documents, slides, diagrams, and spreadsheets. Models are given shell access and web browsing capabilities in an agentic loop to solve tasks, and performance is measured via ELO ratings derived from blind pairwise comparisons of model outputs. Claude models sweep the top three positions on the leaderboard. Claude Sonnet 5 ranks second (ELO 1618), statistically tied with Opus 4.8 (ELO 1615) and trailing only Fable 5 (ELO 1783). Evaluation was run independently by Artificial Analysis.

#### 8.11.5 Toolathlon

Toolathlon[^30] is an agentic benchmark of 108 real-world tool-use tasks spanning office productivity, e-commerce and operations, data analysis, and web research. Tasks are seeded from authentic application state and graded by execution-based checkers that verify resulting artifacts and their side effects. The benchmark exposes 604 tools across 32 applications; tasks average roughly 20 turns and require correct tool selection, multi-step sequencing, and checker-exact outputs.

We ran our internal harness with adaptive thinking at max effort. Following the Toolathlon paper’s protocol, we report Pass@1 averaged over 3 trials across all 108 tasks, alongside Pass@3 (at least one of three trials correct), Pass³ (all three trials correct), and the average number of turns per trajectory.

Claude Sonnet 5 achieved 54.3% Pass@1, averaged over three trials. This places it ahead of the Sonnet-tier models — Claude Sonnet 4.6 (49.4%) and Claude Sonnet 4.5 (41.0%) — but<!-- p.135 --> short of the frontier Claude models, including Claude Opus 4.8 (59.9%) and both Claude Fable 5 and Claude Mythos 5 (61.7%).

<table><tbody>
<tr><th>Model</th><th>Pass@1</th><th>Pass@3</th><th>Pass³</th><th>Avg turns</th></tr>
<tr><td><b>Claude Sonnet 5</b></td><td>54.3</td><td>63.0</td><td>40.7</td><td>26.0</td></tr>
<tr><td><b>Claude Fable 5</b></td><td>61.7</td><td>68.5</td><td>55.6</td><td>19.8</td></tr>
<tr><td><b>Claude Mythos 5</b></td><td>61.7</td><td>66.7</td><td>58.3</td><td>19.0</td></tr>
<tr><td><b>Claude Opus 4.8</b></td><td>59.9</td><td>67.6</td><td>48.1</td><td>24.5</td></tr>
<tr><td><b>Claude Opus 4.7</b></td><td>59.3</td><td>66.7</td><td>52.8</td><td>25.9</td></tr>
<tr><td><b>Claude Mythos Preview</b></td><td>61.1</td><td>66.7</td><td>55.6</td><td>17.6</td></tr>
<tr><td><b>Claude Sonnet 4.6</b></td><td>49.4</td><td>60.2</td><td>38.0</td><td>16.5</td></tr>
<tr><td><b>Claude Opus 4.6</b></td><td>56.8</td><td>66.7</td><td>47.2</td><td>16.9</td></tr>
<tr><td><b>Claude Sonnet 4.5</b></td><td>41.0</td><td>54.6</td><td>28.7</td><td>32.0</td></tr>
</tbody></table>

:::caption
**[Table 8.11.5.A] Toolathlon scores using an internal harness.** Models are evaluated with adaptive thinking at max effort. Pass@1, Pass@3, and Pass³ are computed over all 108 tasks across 3 trials per the paper’s protocol.
:::

Note on comparability to the published leaderboard. Our harness mirrors the upstream task definitions, prompts, and execution-based checkers, validated by replaying the published claude-sonnet-4.5 trajectories. To control for live-dependency drift and upstream repository changes since the published trajectories, we pin financial-data feeds and container images to an offline snapshot and mirror current upstream state. Roughly a quarter of tasks are unsatisfiable as published; we leave these unchanged. Net effect of the pinning: our scores run ~3 points above a strictly upstream-equivalent harness—an offset that is constant across the Claude models reported here. Separately, the published leaderboard’s Opus 4.7 figure uses the authors’ default configuration rather than max effort.

<!-- p.136 -->

#### 8.11.6 AutomationBench

AutomationBench[^31] is a benchmark from Zapier that measures whether an agent can complete a realistic end-to-end business workflow. Tasks are seeded from real customer workflow patterns across Sales, Marketing, Operations, Support, Finance, and HR. Each task drops the agent into a simulated company with dozens of REST API endpoints spanning 47 apps (CRM, Slack, Google Workspace, etc.). Given a single natural-language instruction, the agent must autonomously discover the right endpoints via search, make dozens of sequential, interdependent API calls, consult and obey layered business-policy documents, as well as sidestep deliberately planted distractors. Grading is pass or fail for each task based on meeting all deterministic assertions on simulated app state (e.g., were the right CRM updates applied).

On AutomationBench’s leaderboard, which measures performance on a private held-out evaluation set, Claude Sonnet 5 (max effort) scores 13.5%, a significant gain over Claude Sonnet 4.6 (max effort) at 5.3%.

![](assets/figures/p136-1.png)

:::caption
**[Figure 8.11.6.A] AutomationBench scores** on [Zapier leaderboard](http://zapier.com/benchmarks) private held-out tasks.
:::

<!-- p.137 -->

#### 8.11.7 AA-Briefcase

[AA-Briefcase](https://artificialanalysis.ai/articles/aa-briefcase), developed by Artificial Analysis, is a new benchmark for long-horizon knowledge work in complex projects built by industry experts. Models work through multi-week projects with many linked tasks and thousands of input source files; grading combines rubric scoring and pairwise judging via a panel of frontier models to measure verifiable task success, analytical quality, and presentation quality. Claude models sweep the top three positions on the leaderboard. Claude Sonnet 5 ranks second (ELO 1393), statistically tied with Opus 4.8 (ELO 1352) and trailing only Fable 5 (ELO 1586). Relative to Opus 4.8 it improves on both rubric score and analytical quality Elo, with a small dip in presentation Elo. Similar to GDPval-AA v2, Claude Sonnet 5 runs much longer trajectories than peers: 183 turns on average vs 67 for Fable 5 and 55 for Opus 4.8. Evaluation was run independently by Artificial Analysis.

### 8.12 Healthcare

#### 8.12.1 HealthBench results

HealthBench[^32] is an open-source evaluation developed to assess safety, accuracy, and communication across realistic healthcare contexts. The benchmark uses over 48,000 expert-written rubric items to grade 5,000 multi-turn patient conversations across 26 medical specialties.

<!-- p.138 -->

![](assets/figures/p138-1.png)

:::caption
**[Figure 8.12.1.A] HealthBench length-adjusted scores**. All Claude models used adaptive thinking at max effort. Claude Opus 4.8 was the grader model. Scores were averaged over 5 trials. No tools or customized system prompts were provided to any model. Length-adjusted scores were calculated using the method published in the HealthBench paper. GPT-5.5 score is reported from OpenAI’s latest system card. Shown with 95% CI.
:::

#### 8.12.2 HealthBench Professional results

HealthBench Professional[^33] is a clinical task benchmark composed of 525 physician-authored conversations spanning clinical consults, documentation, and research tasks, each graded against rubric criteria by an LLM-as-a-Judge model.

<!-- p.139 -->

![](assets/figures/p139-1.png)

:::caption
**[Figure 8.12.2.A] HealthBench Professional length-adjusted scores**. All Claude models used adaptive thinking at max effort. Claude Opus 4.8 was the grader model. Scores were averaged over 5 trials. No tools or customized system prompts were provided to any model. Length-adjusted scores were calculated using the method published in the HealthBench Professional paper. GPT-5.5 score is reported from OpenAI’s latest system card. Shown with 95% CI.
:::

### 8.13 Multilingual performance

We evaluated Claude Sonnet 5 on three multilingual benchmarks—Global MMLU (GMMLU)[^34], INCLUDE[^35], and Multi-task Indic Language Understanding Benchmark (MILU)[^36]—to assess model performance across a range of languages.

GMMLU extends the standard MMLU evaluation across 42 languages from high-resource languages such as French and German to low-resource languages such as Yoruba, Igbo, and Chichewa. MILU covers 11 languages—10 Indic languages (Bengali, Gujarati, Hindi, Kannada, Malayalam, Marathi, Odia, Punjabi, Tamil, and Telugu) and English—and tests culturally grounded knowledge comprehension. INCLUDE covers 44 languages with questions drawn<!-- p.140 --> from regional academic and professional examinations, emphasizing in-language and in-culture knowledge rather than translated content.

#### 8.13.1 GMMLU results

![](assets/figures/p140-1.png)

:::caption
**[Figure 8.13.1.A] GMMLU average accuracy.** All Claude models used adaptive thinking at max effort. Only a single trial was run for each model.
:::

<!-- p.141 -->

#### 8.13.2 MILU results

![](assets/figures/p141-1.png)

:::caption
**[Figure 8.13.2.A] MILU average accuracy.** All Claude models used adaptive thinking at max effort. Scores were averaged over 5 trials.
:::

<!-- p.142 -->

#### 8.13.3 INCLUDE results

![](assets/figures/p142-1.png)

:::caption
**[Figure 8.13.3.A] INCLUDE average accuracy.** All Claude models used adaptive thinking at max effort. Scores were averaged over 5 trials.
:::

### 8.14 Life sciences capabilities

Claude Sonnet 5 substantially outperforms Claude Sonnet 4.6 on life sciences capabilities, performing close to Claude Opus 4.8 on average and below Claude Mythos 5. We report evaluations in multiple areas including computational biology, structural biology, organic chemistry, and protocol troubleshooting. These evaluations, many of which were developed internally by domain experts, focus on the capabilities that drive beneficial applications in basic research and drug development, complementing the CB risk assessments in [Section 2.2](#22-chemical-and-biological-risk-evaluations), which focus on misuse potential.

Although many of these evaluations are not publicly released, we briefly describe each below.

#### 8.14.1 BioMysteryBench

[BioMysteryBench](https://www.anthropic.com/research/Evaluating-Claude-For-Bioinformatics-With-BioMysteryBench) assesses a model’s ability to solve difficult, analytical challenges that require interleaving computational analysis with biological reasoning. Given unprocessed datasets, the model must answer questions such as identifying a knocked-out gene from<!-- p.143 --> transcriptomic data or determining what virus infected a sample. For this benchmark, we report the subset of problems that independent human experts were able to solve (“Human Solvable”) as well as the subset that remain unsolved by humans but have an objective, ground-truth solution (“Human Difficult”).

#### 8.14.2 LatchBio Bioinformatics

Developed by LatchBio, these evaluations assess the ability to solve challenging real-world bioinformatics problems. The [SpatialBench](https://arxiv.org/abs/2512.21907) Verified variant tests the analysis of spatial transcriptomics data across a set of 115 externally validated problems, requiring the model to answer biological questions about the sample from those results. The [SingleCellBench](https://arxiv.org/html/2602.09063v1) variant tests the analysis of single-cell RNA sequencing data across 195 problems spanning standard workflows such as labeling cell types, finding differentially expressed genes, and correcting batch effects.

#### 8.14.3 Structural biology, open-ended

We evaluated the model’s ability to understand the relationship between biomolecular structure and function. Given only structural data and basic tools, the model must answer open-ended questions about a biomolecule’s function.

#### 8.14.4 ProteinGym Hard

The [ProteinGym](https://proteingym.org/) benchmark assesses a model’s ability to predict the effects of protein mutations.

#### 8.14.5 Organic chemistry

We evaluated models’ fundamental skills spanning tasks like predicting molecular structures from spectroscopy data, designing multi-step synthetic routes, predicting reaction products, and converting between IUPAC names, SMILES notation, and chemical structure images.

#### 8.14.6 Protocol troubleshooting

This assessment looks at models’ ability to detect and fix errors in molecular biology protocols, including by using web search tools to find additional details about protocols online.

<!-- p.144 -->

![](assets/figures/p144-1.png)

![](assets/figures/p144-2.png)

![](assets/figures/p144-3.png)

:::caption
**[Figure 8.14.6.A] Evaluation results for life sciences capabilities.** Claude Sonnet 5 improves over Claude Sonnet 4.6 across six life-science benchmarks, performing close to Claude Opus 4.8 on average and below Claude Mythos 5. Scores are task-specific 0–1 metrics (higher is better). Paired panels show two sub-benchmarks per model (lighter shade = first condition).
:::
[^14]: Changes to the Sonnet OSWorld score are due to a bug fix on our zoom tool when paired with batched actions, and increasing the max tokens per turn from 16K to 128K.

[^15]: Elo score as of June 17, 2026.

[^16]: Jimenez, C. E., et al. (2024). SWE-bench: Can Language Models Resolve Real-World GitHub Issues? arXiv:2310.06770. [https://arxiv.org/abs/2310.06770](https://arxiv.org/abs/2310.06770)

[^17]: Deng, X., et al. (2025). SWE-Bench Pro: Can AI Agents Solve Long-Horizon Software Engineering Tasks? arXiv:2509.16941. [https://arxiv.org/abs/2509.16941](https://arxiv.org/abs/2509.16941)

[^18]: Yang, J., et al. (2024). SWE-bench Multimodal: Do AI Systems Generalize to Visual Software Domains? arXiv:2410.03859. [https://arxiv.org/abs/2410.03859](https://arxiv.org/abs/2410.03859)

[^19]: Merrill, M. A., et al. (2026). Terminal-Bench: Benchmarking Agents on Hard, Realistic Tasks in Command Line Interfaces. arXiv:2601.11868. [https://arxiv.org/abs/2601.11868](https://arxiv.org/abs/2601.11868)

[^20]: Lu, E., et al. (2026). Introducing FrontierCode. Cognition. [https://cognition.ai/blog/frontier-code](https://cognition.ai/blog/frontier-code)

[^21]: Cursor. (2026). CursorBench. [https://cursor.com/cursorbench](https://cursor.com/cursorbench)

[^22]: As of this writing, the MathArena lists 41 problems for April and 40 for May in the ArXivMath dataset on Hugging Face, which is where these scores are reported.

[^23]: Claude Fable 5, GPT-5.5, and Gemini 3.5 Flash scores are taken from the MathArena leaderboard for the same releases. Claude Opus 4.8 and Claude Sonnet 5 scores are internal evaluations.

[^24]: Yang, J., et al. (2026). ProgramBench: Can language models rebuild programs from scratch? arXiv:2605.03546. [https://arxiv.org/abs/2605.03546](https://arxiv.org/abs/2605.03546)

[^25]: Wei, J., et al. (2025). BrowseComp: A simple yet challenging benchmark for browsing agents. arXiv:2504.12516. [https://arxiv.org/abs/2504.12516](https://arxiv.org/abs/2504.12516)

[^26]: For a reproduction recipe via the public Messages API, see the [agentic-search cookbook](https://platform.claude.com/cookbook/evals-agentic-search-reproduce-agentic-search-benchmarks).

[^27]: Xie, T., et al. (2024). OSWorld: Benchmarking multimodal agents for open-ended tasks in real computer environments. arXiv:2404.07972. [https://arxiv.org/abs/2404.07972](https://arxiv.org/abs/2404.07972)

[^28]: Harvey AI. (2026). Legal Agent Benchmark. [https://www.harvey.ai/blog/introducing-harveys-legal-agent-benchmark](https://www.harvey.ai/blog/introducing-harveys-legal-agent-benchmark)

[^29]: Patwardhan, T., et al. (2025). GDPval: Evaluating AI model performance on real-world economically valuable tasks. arXiv:2510.04374. [https://arxiv.org/abs/2510.04374](https://arxiv.org/abs/2510.04374)

[^30]: Li, J., et al. (2025). The Tool Decathlon: Benchmarking language agents for diverse, realistic, and long-horizon task execution. arXiv:2510.25726. [https://arxiv.org/abs/2510.25726](https://arxiv.org/abs/2510.25726)

[^31]: Shepard, D., & Salimans, R. (2026). AutomationBench. arXiv:2604.18934. [https://arxiv.org/abs/2604.18934](https://arxiv.org/abs/2604.18934)

[^32]: Arora, R. K., et al. (2025). HealthBench: Evaluating large language models toward improved human health. arXiv:2505.08775. [https://arxiv.org/abs/2505.08775](https://arxiv.org/abs/2505.08775)

[^33]: Soskin Hicks, R., et al. (2026). HealthBench Professional: Evaluating large language models on real clinician chats. arXiv:2604.27470. [https://arxiv.org/abs/2604.27470](https://arxiv.org/abs/2604.27470)

[^34]: Singh, S., et al. (2024). Global MMLU: Understanding and addressing cultural and linguistic biases in multilingual evaluation. arXiv:2412.03304. [https://arxiv.org/abs/2412.03304](https://arxiv.org/abs/2412.03304)

[^35]: Romanou, A., et al. (2024). INCLUDE: Evaluating multilingual language understanding with regional knowledge. arXiv:2411.19799. [https://arxiv.org/abs/2411.19799](https://arxiv.org/abs/2411.19799)

[^36]: Verma, S., et al. (2024). MILU: A Multi-task Indic Language Understanding benchmark. arXiv:2411.02538. [https://arxiv.org/abs/2411.02538](https://arxiv.org/abs/2411.02538)

