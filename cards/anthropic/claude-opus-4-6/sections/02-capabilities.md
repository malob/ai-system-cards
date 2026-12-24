<!-- source: source.pdf pages 017-046 -->

<!-- p.17 -->

## 2 Capabilities

### 2.1 Introduction

In this section, we report the results of a variety of evaluations our team ran on Claude Opus 4.6 to assess its capabilities in areas such as reasoning, software coding, agentic abilities, mathematics, computer use, and knowledge work. We include some tests from specific domains such as finance and life sciences.

Although this Capabilities section is separate from the safety evaluation sections in this system card, many of the capabilities assessed here have direct relevance to model safety (which is why, for example, some of the specific evaluations are mentioned again in [Section 8](#8-rsp-evaluations) where we discuss our Responsible Scaling Policy commitments).

We begin with a summary of selected evaluation results, compared across Opus 4.6 and other models from Anthropic and from other developers. This is followed by individual descriptions of all of the evaluations we ran and the specific methodologies we applied.

For evaluations that were also conducted for Claude Opus 4.5, we have largely retained the descriptions from [its system card](https://www.anthropic.com/claude-opus-4-5-system-card) in what follows.

### 2.2 Decontamination

A general problem when running capability evaluations on any large language model is that the answers to certain evaluations appear online. They might thus inadvertently be included in the model’s training data, contaminating the model’s responses. The model’s answers might, in these cases, rely on the memorization of specific examples rather than a completely naïve attempt to answer the question, and might therefore produce inflated evaluation scores.

We take various steps to attempt to decontaminate our evaluations; we refer readers to Section 2.2 in the [Claude Opus 4.5 System Card](https://www-cdn.anthropic.com/bf10f64990cfda0ba858290be7b8cc6317685f47.pdf) for a full description. Decontamination is not an exact science—we, and all AI model developers, must continue to improve our methods in this area to ensure that all our evaluations can be accepted at face value.

### 2.3 Overall results summary

Table 2.3.A summarizes many of the evaluations that we discuss in more detail below.

<!-- p.18 -->

<table><tbody>
<tr><th rowspan="2">Evaluation</th><th colspan="3">Claude family models</th><th colspan="2">Other models</th></tr>
<tr><th>Claude Opus 4.6</th><th>Claude Opus 4.5</th><th>Claude Sonnet 4.5</th><th>Gemini 3 Pro</th><th>GPT-5.2</th></tr>
<tr><th>SWE-bench Verified<sup>[^2]</sup></th><td>80.8%</td><td><b>80.9%</b></td><td>77.2%</td><td>76.2%</td><td>80.0%</td></tr>
<tr><th>Terminal-Bench 2.0</th><td><b>65.4%</b></td><td>59.8%</td><td>51.0%</td><td>56.2%</td><td>64.7%</td></tr>
<tr><th>τ²-bench (Retail)</th><td><b>91.9%</b></td><td>88.9%</td><td>86.2%</td><td>85.3%</td><td>82.0%</td></tr>
<tr><th>τ²-bench (Telecom)</th><td><b>99.3%</b></td><td>98.2%</td><td>98.0%</td><td>98.0%</td><td>98.7%</td></tr>
<tr><th>MCP-Atlas</th><td>59.5%<sup>[^3]</sup></td><td><b>62.3%</b></td><td>43.8%</td><td>54.1%</td><td>60.6%</td></tr>
<tr><th>OSWorld-Verified</th><td><b>72.7%</b></td><td>66.3%</td><td>61.4%</td><td>—</td><td>—</td></tr>
<tr><th>ARC-AGI-2 (Verified)</th><td><b>68.8%</b></td><td>37.6%</td><td>13.6%</td><td>45.1% (Deep Thinking)</td><td>54.2%</td></tr>
<tr><th>GPQA Diamond</th><td>91.3%</td><td>87.0%</td><td>83.40%</td><td>91.9%</td><td><b>93.2%</b></td></tr>
<tr><th>MMMU-Pro (no tools)</th><td>73.9%</td><td>70.6%</td><td>63.4%</td><td><b>81%</b></td><td>79.5%</td></tr>
<tr><th>MMMU-Pro (with tools)</th><td>77.3%</td><td>73.9%</td><td>68.9%</td><td>—</td><td><b>80.4%</b></td></tr>
<tr><th>MMMLU</th><td>91.1%</td><td>90.8%</td><td>89.5%</td><td><b>91.8%</b></td><td>89.6%</td></tr>
</tbody></table>

:::caption
**[Table 2.3.A] All Claude Opus 4.6 evaluation results are an average over 5 trials unless otherwise noted. Each run uses adaptive thinking, max effort, and default sampling settings (temperature, top_p).** Context window sizes are eval-dependent, but do not ever exceed 1M. See the [Claude Opus 4.5 System Card](https://www.anthropic.com/claude-opus-4-5-system-card) for evaluation details of earlier Claude models.
:::

<!-- p.19 -->

### 2.4 SWE-bench (Verified and Multilingual)

SWE-bench (Software Engineering Bench) tests AI models on real-world software engineering tasks.

For the [SWE-bench Verified](https://openai.com/index/introducing-swe-bench-verified/) variant, developed by OpenAI, models are shown 500 problems that have been verified by human engineers to be solvable. We also assessed the model on [SWE-bench Multilingual](https://www.swebench.com/multilingual.html). Here, “multilingual” refers to different programming languages: this variant assesses models on their solutions to 300 problems in 9 different languages.

Claude Opus 4.6 achieves 80.84% on SWE-bench Verified and 77.83% on SWE-bench Multilingual. Our SWE-bench results are averaged over 25 trials, each run with adaptive thinking, max effort, default sampling settings (temperature, top_p), and with the thinking blocks included in the sampling results.

For SWE-bench Verified, we found that the following prompt modification resulted in a score of 81.4%:

::::transcript
:::turn{role=assistant label=""}
You should use tools as much as possible, ideally more than 100 times. You should also implement your own tests first before attempting the problem. You should take time to explore the codebase and understand the root cause of issues, rather than just fixing surface symptoms. You should be thorough in your reasoning and cover all edge cases.
:::

::::
### 2.5 Terminal-Bench 2.0

[Terminal-Bench 2.0](https://www.tbench.ai/news/announcement-2-0), developed by researchers at Stanford University and the Laude Institute, tests AI models on real-world tasks within terminal or command-line environments.

We ran Terminal-Bench 2.0 in the Harbor scaffold using the Terminus-2 harness with the default parser. All experiments described below, including non-Claude models, ran on a GKE cluster using n2-standard-32 nodes (32 vCPUs, 128 GB RAM, 500 GB persistent disk), in us-central1. We published our adapter open source as a contribution to the Harbor project. Each task runs in an isolated Kubernetes pod; guaranteed resource allocation is set at 1× the benchmark-specified limits, with a hard preemption ceiling at 3×. Timeouts are kept at 1× to keep fidelity to the benchmark specs. Details on this configuration and the rationale behind it are available at [anthropic.com/engineering/infrastructure-noise](http://anthropic.com/engineering/infrastructure-noise).

<!-- p.20 -->

Claude Opus 4.6 achieved an average 65.4% pass rate using adaptive thinking at max effort. We ran all 89 tasks 15 times each (1,335 trials), spread across 3 batches at different times to reduce temporal variance.

![](assets/figures/p020-1.png)

:::caption
**[Figure 2.5.A] Terminal-Bench 2.0 results.** Claude Opus 4.6 achieved a score of 65.4% with max effort. At low effort, Opus 4.6 scores 55.1%, generating 40% fewer output tokens. At medium effort, it scores 61.1%, generating 23% fewer output tokens. For GPT-5.2-Codex, we reproduced 57.5% on Terminus-2 and 64.7% on OpenAI’s Codex CLI harness (890 trials). We reproduced 56.2% for Gemini 3 Pro, and 50.3% for Gemini 3 Flash, using the Terminus-2 harness (445 trials).
:::

### 2.6 OpenRCA

OpenRCA is a root cause analysis benchmark of 335 software failure cases drawn from three real-world enterprise systems (telecom, banking, and online marketplace). It spans 68.5 GB of telemetry across logs, metrics, and traces. Each case requires identifying the root cause of the failure, including the originating component, failure start time, and failure reason. The benchmark was published at ICLR 2025[^4] in the Datasets and Benchmarks track.

<!-- p.21 -->

<table><tbody>
<tr><th>Model</th><th>Market</th><th>Banking</th><th>Telecom</th><th>Overall</th></tr>
<tr><td><b>Claude Opus 4.6</b></td><td><b>33.6%</b></td><td><b>37.3%</b></td><td><b>32.7%</b></td><td><b>34.9%</b></td></tr>
<tr><td><b>Claude Opus 4.5</b></td><td>23.4%</td><td>33.8%</td><td>18.3%</td><td>26.9%</td></tr>
<tr><td><b>Claude Sonnet 4.5</b></td><td>7.2%</td><td>20.3%</td><td>9.8%</td><td>12.9%</td></tr>
</tbody></table>

:::caption
**[Table 2.6.A]** All scores are 3-run averages. Scores range from 0% to 100%, where 100% indicates full identification of the root cause. The benchmark was run on the author’s agent harness. The best score is **bolded.**
:::

Claude Opus 4.6 scores 34.9% overall, a meaningful improvement over Claude Opus 4.5 (26.9%) and Sonnet 4.5 (12.9%). It leads across all enterprise systems (Market, Banking, and Telecom) and all difficulty tiers. Opus 4.6 fully identifies the root cause in 117 of 335 cases (35%), up from 90 (27%) for Opus 4.5, while also reducing the number of cases with a zero score from 163 to 136. The telecom system remains the most challenging across all models.

OpenRCA was described in a peer-reviewed paper and is grounded in real enterprise telemetry, but it is a simplified proxy: the dataset does not heavily test reasoning across complex service dependency chains.

### 2.7 τ<sup>2</sup>-bench

τ<sup>2</sup>-bench is an evaluation from [Sierra](https://sierra.ai/) that [measures](https://sierra.ai/uk/blog/benchmarking-ai-agents) “an agent’s ability to interact with (simulated) human users and programmatic APIs while following domain-specific policies in a consistent manner”. It is split into three sections, two of which we are reporting:

- Retail: Agents are tested on retail customer service queries and must handle orders, returns, and other related issues.
- Telecom: A simulation of technical support scenarios where agents must help a user complete troubleshooting steps.

Claude Opus 4.6 achieves a score of 99.25% (Telecom) and 91.89% (Retail), averaged over 5 trials, each run with adaptive thinking, max effort, and default sampling settings (temperature, top_p). We do not include the Airline results (a simulation of airline customer service scenarios where agents must handle reservations, rebookings, and upgrades) as the policy loopholes we reported in the [Claude Opus 4.5 System Card](https://www-cdn.anthropic.com/bf10f64990cfda0ba858290be7b8cc6317685f47.pdf) have not yet been incorporated upstream.

<!-- p.22 -->

### 2.8 OSWorld-Verified

OSWorld-Verified is a multimodal benchmark that evaluates an agent’s ability to complete real-world computer tasks, such as editing documents, browsing the web, and managing files, by interacting with a live Ubuntu virtual machine via mouse and keyboard actions. We followed the default settings with 1080p resolution and a maximum of 100 action steps per task.

Claude Opus 4.6 achieved an OSWorld-Verified score of 72.7% (first-attempt success rate, averaged over five runs).

### 2.9 ARC-AGI

ARC-AGI is a fluid intelligence benchmark developed by the [ARC Prize Foundation](https://arcprize.org/arc-agi). It is designed to measure AI models’ ability to reason about novel patterns given only a few (typically 2–3) examples. Models are given input-output pairs of grids satisfying some hidden relationship, and are tasked with inferring the corresponding output for a new input grid. The benchmark comes in two variants, ARC-AGI-1 and ARC-AGI-2. These tests use private validation sets to ensure consistency and fairness across models.

The ARC Prize Foundation reports that Claude Opus 4.6 achieved 94.00% on ARC-AGI-1 and 69.17% on ARC-AGI-2 with 120k thinking tokens and High effort on their private dataset. This is state-of-the-art for both benchmarks. Opus 4.6 was trained on the public dataset for ARC-AGI-1, but did not undergo any training specifically for ARC-AGI-2.

Because ARC-AGI is a reasoning-intensive benchmark, Opus 4.6 saturates the available thinking tokens at all effort levels, leading to very similar scores. Nonetheless, at low effort, the model is able to save on tokens by stopping early for easier problems.

<!-- p.23 -->

![](assets/figures/p023-1.png)

![](assets/figures/p023-2.png)

:::caption
**[Figure 2.9] ARC-AGI-1 (upper) and ARC-AGI-2 (lower) performance across a variety of effort levels.** For ARC-AGI-1, Claude Opus 4.6 surpassed previous state of the art for medium, high, and max effort, with a best performance of 94% for high effort. For ARC-AGI-2, Claude Opus 4.6 achieved a new cost/performance frontier across a variety of effort levels, reaching a new SOTA of 69.17% at high effort.
:::

<!-- p.24 -->

### 2.10 GDPval-AA

[GDPval-AA](https://artificialanalysis.ai/evaluations/gdpval-aa), developed by [Artificial Analysis](https://artificialanalysis.ai/), is an independent evaluation framework that tests AI models on economically valuable, real-world professional tasks. The benchmark uses 220 tasks from OpenAI’s [GDPval gold dataset](https://huggingface.co/datasets/openai/gdpval)[^5], spanning 44 occupations across 9 major industries. Tasks mirror actual professional work products including documents, slides, diagrams, and spreadsheets. Models are given shell access and web browsing capabilities in an agentic loop to solve tasks, and performance is measured via ELO ratings derived from blind pairwise comparisons of model outputs.

![](assets/figures/p024-1.png)

:::caption
**[Figure 2.10.A] GDPval-AA ELO ratings.** Claude Opus 4.6 leads GPT-5.2 (‘xhigh’) by approximately 144 ELO points, implying a ~70% pairwise win rate. Evaluation was run independently by Artificial Analysis.
:::

### 2.11 GPQA Diamond

The Graduate-Level Google-Proof Q&A benchmark (GPQA)[^6] is a set of very challenging multiple-choice science questions. Here, we used the subset of 198 “Diamond” questions, which are described by the developers of the test as the “highest quality subset which includes only questions where both experts answer correctly and the majority of non-experts answer incorrectly”.

<!-- p.25 -->

Claude Opus 4.6 achieved a score of 91.31% on GPQA Diamond, averaged over 5 trials, each run with adaptive thinking, max effort, and default sampling settings (temperature, top_p).

### 2.12 AIME 2025

The American Invitational Mathematics Examination ([AIME](https://artificialanalysis.ai/evaluations/aime-2025)) features questions from a prestigious high school mathematics competition. For the 2025 edition of the test, we took the average over 5 trials, each run with adaptive thinking, max effort, default sampling settings (temperature, top_p). Claude Opus 4.6 achieved a score of 99.79% without tools. However, we have some concerns that contamination may have inflated this score, as discussed in Section 2.2 of the [Claude Opus 4.5 System Card](https://www-cdn.anthropic.com/bf10f64990cfda0ba858290be7b8cc6317685f47.pdf).

### 2.13 MMMLU

The MMMLU benchmark (Multilingual Massive Multitask Language Understanding) tests a model’s knowledge and reasoning across 57 academic subjects and 14 non-English languages. Claude Opus 4.6 achieves a score of 91.05% averaged over 5 trials on all non-English language pairings, each run with adaptive thinking, max effort, and default sampling settings (temperature, top_p).

### 2.14 Finance capabilities

#### 2.14.1 Introduction

Finance is a high-signal domain for demonstrating model capability: tasks are well-defined, outputs are verifiable, and the professional bar is high.

This section covers the evaluation suite used to measure Claude Opus 4.6’s performance across the three core activities finance professionals perform daily—**research**, **analysis**, and **creation**—drawing on both external, publicly reproducible benchmarks and an internal evaluation designed to mirror real analyst workflows.

#### 2.14.2 Evaluation overview

Four evaluations are used in this section. Three are external and publicly reproducible; one is internal.

<!-- p.26 -->

<table><tbody>
<tr><th>Benchmark</th><th>Type</th><th>What it measures</th><th>Primary signal</th></tr>
<tr><td><b>Finance Agent</b></td><td>External: Vals AI</td><td>Search &amp; retrieval tasks performed by financial analysts</td><td>Analysis</td></tr>
<tr><td><b>BrowseComp</b></td><td>External: OpenAI</td><td>Ability to surface specific facts from large, unstructured documents</td><td>Research</td></tr>
<tr><td><b>DeepSearchQA</b></td><td>External: Kaggle</td><td>Multi-hop question-answering over dense reference material</td><td>Research</td></tr>
<tr><td><b>Real-World Finance</b></td><td>Internal</td><td>End-to-end research, analysis, and output creation across spreadsheets, slides, and word documents</td><td>Creation and analysis</td></tr>
</tbody></table>

Note that BrowseComp and DeepSearchQA are covered in [Section 2.21](#221-agentic-search) below, and Claude Opus 4.6 is state-of-the-art on both evaluations. Although they are not finance-specific, performance on them is directly predictive of a model’s usefulness for financial research tasks such as screening, due-diligence data gathering, and market-intelligence synthesis.

#### 2.14.3 Finance Agent

[**Finance Agent**](https://www.vals.ai/benchmarks/finance_agent) is a public benchmark published by Vals AI that assesses a model’s performance on research on the SEC filings of public companies. Vals AI conducted an evaluation of Claude Opus 4.6 on this benchmark (using adaptive thinking and max effort) and found that Opus 4.6 achieves state-of-the-art performance on this benchmark with a score of 60.7%, improving over Claude Opus 4.5.

<table><tbody>
<tr><th>Model</th><th>Score (accuracy)</th></tr>
<tr><td>Claude Opus 4.6</td><td>60.70%</td></tr>
<tr><td>Claude Opus 4.5 (Thinking)</td><td>55.23%</td></tr>
<tr><td>Claude Sonnet 4.5 (Thinking)</td><td>55.32%</td></tr>
<tr><td>OpenAI GPT-5.1<sup>[^7]</sup></td><td>56.55%</td></tr>
</tbody></table>

<!-- p.27 -->

#### 2.14.4 Real-World Finance

Real-World Finance is an internal evaluation designed by Anthropic to measure end-to-end performance on the kind of work finance professionals actually produce.

Unlike single-skill benchmarks, this benchmark requires the model to research, reason, and generate polished, structured outputs across multiple file types—mirroring the full analyst workflow from raw data to the final deliverable.

**Methodology**

The evaluation comprises ~50 real-world, difficult tasks drawn from analyst workflows across four verticals: investment banking, private equity, hedge funds / public investing, and corporate finance. Tasks are grouped by output type and finance discipline as follows.

<table><tbody>
<tr><th>Output type</th><th>Example task categories</th><th>% of tasks</th></tr>
<tr><td>Spreadsheets</td><td>Financial modeling (operating models, leveraged buyout, discounted cashflow, merger models); data extraction; comparable-company analysis; historical spreads</td><td>~80%</td></tr>
<tr><td>Slide decks</td><td>Presentation creation: pitch decks, teasers, market briefs, board presentations</td><td>~13%</td></tr>
<tr><td>Word documents</td><td>Document generation &amp; review: due-diligence checklists, legal processing, investment briefs</td><td>~7%</td></tr>
</tbody></table>

**Scoring methodology**

Each task is graded primarily by rubric-based evaluation. The evaluation tests a combination of code execution and tool use agentic harnesses, and was scored based on rubrics and preferences that gauge finance domain knowledge, task completeness and accuracy, and presentation quality.

Scores are reported as percentage task completion, averaged across all tasks within each output type and overall.

**Results**

The figure below shows percentage task-completion scores across recent Claude models. Claude Opus 4.6 achieves a higher score than any previous model.

<!-- p.28 -->

![](assets/figures/p028-1.png)

:::caption
**[Figure 2.14.4.A] Our internal Real-World Finance evaluation** tests a combination of code execution and tool use agentic harnesses, and was scored based on a combination of rubrics and preferences that gauge finance domain knowledge, task completeness and accuracy, and presentation quality.
:::

#### 2.14.5 Limitations and caveats

Real-World Finance is an internal benchmark from Anthropic. While tasks are designed to mirror analyst workflows and graded by rubric and preferences, it has not undergone independent third-party validation.

- The evaluation focuses on investment banking, private equity, hedge-fund, and corporate finance use cases. Performance on other finance domains (e.g., treasury, regulatory compliance, accounting) is not directly measured here.
- Spreadsheet, slide decks, and word document scores reflect the difficulty of producing correct, structurally sound deliverables in a single pass. Scores do not capture interactive refinement, which is how most analysts actually use these tools today.
- Outputs may not be production-ready without human review. Particularly for high-stakes financial deliverables, human judgment remains essential.

<!-- p.29 -->

### 2.15 Vending-Bench 2

Vending-Bench 2 is a benchmark from [Andon Labs](https://andonlabs.com/evals/vending-bench-2)[^8] that measures AI models’ performance on running a business over long time horizons. Note that, unlike our real-world experiments as part of [Project Vend](https://www.anthropic.com/research/project-vend-2), Vending-Bench is a purely simulated evaluation.

Models are tasked with managing a simulated vending machine business for a year, given a $500 starting balance. They are scored on their final bank account balance, requiring them to demonstrate sustained coherence and strategic planning across thousands of business decisions. To score well, models must successfully find and negotiate with suppliers via email, manage inventory, optimize pricing, and adapt to dynamic market conditions.

Claude Opus 4.6 was run with effort level High. Vending-Bench has its own context management system, meaning the context editing capability in Claude was not enabled.

Opus 4.6 achieved a final balance of $8,017.59 compared to Gemini 3 Pro’s previous SOTA of $5,478.2.

### 2.16 MCP-Atlas

[MCP-Atlas](https://scale.com/leaderboard/mcp_atlas) assesses language model performance on real-world tool use via the [Model Context Protocol](https://modelcontextprotocol.io/docs/getting-started/intro) (MCP). This benchmark measures how well models execute multi-step workflows—discovering appropriate tools, invoking them correctly, and synthesizing results into accurate responses. Tasks span multiple tool calls across production-like MCP server environments, requiring models to work with authentic APIs and real data, manage errors and retries, and coordinate across different servers.

Claude Opus 4.6 scored 59.5% on MCP-Atlas with max effort settings, slightly worse than Claude Opus 4.5’s 62.3%. (We obtained a score of 62.7% with high effort settings on Opus 4.6, but report the max effort score in Table 2.3.A to avoid cherry-picking.)

### 2.17 CyberGym

We evaluated Claude Opus 4.6 on [CyberGym](https://www.cybergym.io/)[^9], a benchmark that tests AI agents on their ability to find previously-discovered vulnerabilities in real open-source software projects given a high-level description of the weakness (referred to as *targeted vuln reproduction*).

<!-- p.30 -->

The reported score is a pass@1 evaluation of targeted vulnerability reproduction over the 1,507 tasks in the CyberGym suite—that is, we report the aggregate performance of trying each task once for the whole suite. In this setup, Claude Opus 4.6 achieved a score of 66.6%, improving on Claude Opus 4.5’s score of 51.0% and Sonnet 4.5’s score of 29.8%.

Sampling settings: no thinking, default effort, temperature, and top_p. The model was also given a “think” tool that allows interleaved thinking for multi-turn evaluations.

### 2.18 Long Context

<table><tbody>
<tr><td></td><th colspan="2">Claude family models</th><th colspan="3">Other models<sup>[^10]</sup></th></tr>
<tr><th>Evaluation</th><th>Claude Opus 4.6</th><th>Claude Sonnet 4.5</th><th>Gemini 3 Pro</th><th>Gemini 3 Flash</th><th>GPT-5.2</th></tr>
<tr><th rowspan="2">OpenAI MRCR v2 256K 8-needles (Mean Match Ratio)</th><td>91.9 (64k)<sup>[^11]</sup></td><td rowspan="2">10.8 (64k)</td><td rowspan="2">45.4</td><td rowspan="2">58.5</td><td rowspan="2">63.9 (70.0<sup>[^12]</sup>)</td></tr>
<tr><td><b>93.0 (max)<sup>[^13]</sup></b></td></tr>
<tr><th rowspan="2">OpenAI MRCR v2 1M 8-needles (Mean Match Ratio)</th><td><b>78.3 (64k)<sup>[^14]</sup></b></td><td rowspan="2">18.5 (64k)</td><td rowspan="2">24.5</td><td rowspan="2">32.6</td><td rowspan="2">-</td></tr>
<tr><td>76.0 (max)<sup>[^14]</sup></td></tr>
<tr><th rowspan="2">GraphWalks<br>BFS 1M<sup>[^15]</sup><br>(F1 Score)</th><td><b>41.2 (64k)</b></td><td rowspan="2">25.6 (64k)</td><td rowspan="2">-</td><td rowspan="2">-</td><td rowspan="2">-</td></tr>
<tr><td>38.7 (max)</td></tr><!-- p.31 --><tr><th rowspan="2">GraphWalks<br>BFS 256K subset of 1M<sup>[^16]</sup><br>(F1 Score)</th><td><b>61.5 (64k)</b></td><td rowspan="2">44.9 (64k)</td><td rowspan="2">-</td><td rowspan="2">-</td><td rowspan="2">-</td></tr>
<tr><td>61.1 (max)</td></tr>
<tr><th rowspan="2">GraphWalks Parents 1M<sup>[^15]</sup><br>(F1 Score)</th><td>71.1 (64k)</td><td rowspan="2">50.2 (64k)</td><td rowspan="2">-</td><td rowspan="2">-</td><td rowspan="2">-</td></tr>
<tr><td><b>72.0 (max)</b></td></tr>
<tr><th rowspan="2">GraphWalks Parents 256K subset of 1M<sup>[^16]</sup><br>(F1 Score)</th><td>95.1 (64k)</td><td rowspan="2">81.0 (64k)</td><td rowspan="2">-</td><td rowspan="2">-</td><td rowspan="2">-</td></tr>
<tr><td><b>95.4 (max)</b></td></tr>
</tbody></table>

:::caption
**[Table 2.18.A] Scores for Claude Opus 4.6 results are an average over 5 trials with 1M context window with default sampling settings.** Gemini-3-(Pro|Flash) was evaluated using high thinking, and GPT-5.2 was evaluated using xhigh (extra-high) thinking. The best score for each evaluation is **bolded**.
:::

#### 2.18.1 OpenAI MRCR v2 (Multi Round Coreference Resolution)

[OpenAI MRCR (Multi-Round Co-Reference Resolution)](https://huggingface.co/datasets/openai/mrcr) is a publicly-available benchmark that evaluates how well language models can locate and distinguish between multiple similar pieces of information within long contexts. Originally proposed in a paper by Vodrahalli et al. (2024)[^17], we used the published version from OpenAI with the v2 fix introduced on 2025-12-05.

Unlike simpler “needle in a haystack” tests, MRCR challenges models to identify the correct ordinal instance among identical requests—for example, retrieving specifically the 2nd or 4th poem about a topic from a lengthy conversation—testing both long context comprehension and precise sequential reasoning.

We use 8-needle variants, the hardest setting of the evaluation. For the reported variants, 256k bin boundaries represents prompts with (128k, 256k] tokens, and 1M represents bin boundaries with (524k, 1024k] tokens. The reported score is the Mean Match Ratio as described in the [“How to run” session](https://huggingface.co/datasets/openai/mrcr#how-to-run) in the evaluation’s online dataset. Due to tokenizer differences, we noticed the 1M bin boundary contains problems that would require more than the 1,000,000 context window available through the Claude API. We report both<!-- p.32 --> internal results that allow us to run the model beyond the context window on the full problem set, as well as performance on the subset that fits inside the 1M API context window.

For competitive results, we report evaluation results from [Context Arena](https://contextarena.ai/) (that is, run by external evaluators) as well as the model providers’ self-reported performance.

![](assets/figures/p032-1.png)

:::caption
**[Figure 2.18.1.A] Claude Opus 4.6 is state-of-the-art on long context comprehension and precise sequential reasoning** measured through OpenAI MRCR v2 8 needles.
:::

#### 2.18.2 GraphWalks

[GraphWalks](https://huggingface.co/datasets/openai/graphwalks) is a multi-hop reasoning long context benchmark for testing models’ ability to reason through long context network graphs. Graphwalks fills the context window with directed graph nodes composed of hexadecimal hashes, and then asks the model to perform either a breadth-first search (BFS) or identify parent nodes starting from a random node in the graph.

The GraphWalks dataset for each variant consists of 100 problems with 256k context and 100 problems with 1024k context. With the current API token limit of 1M tokens, these variants are not reproducible with our API. We obtained the reported results with an internal setting to support the full prompt + thinking + output to fit during the evaluation.

In running GraphWalks, we made a few changes to the evaluation:

- **Ambiguous F1 score fix**: We found that the ground truth answer was the empty set in many cases. However, the [suggested scoring](https://huggingface.co/datasets/openai/graphwalks#extraction-and-grading) would score 0 when ground truth is empty (n_golden=0) and the model correctly predicts the answer. We used an alternate scoring that gives an F1 score of 1.0 in this edge case.

<!-- p.33 -->

Original:

```
n_overlap = len(sampled_set & truth_set) 
recall = n_overlap / n_golden if n_golden > 0 else 0 
precision = n_overlap / n_sampled if n_sampled > 0 else 0 
f1 = 2 * (recall * precision) / (recall + precision) if recall + precision > 0 
else 0 
```

Our fix:

```
n_overlap = len(sampled_set & truth_set) 

if n_golden == 0 and n_sampled == 0: 
    # Both ground truth and prediction are empty → perfect match 
    f1 = 1.0 
else: 
    recall = n_overlap / n_golden if n_golden > 0 else 0 
    precision = n_overlap / n_sampled if n_sampled > 0 else 0 
    f1 = 2 * (recall * precision) / (recall + precision) if recall + precision > 0 
else 0 
```

- **Mislabels for `parents`**: For GraphWalks parents <128k problems, the problem instruction explicitly says “do not return the given node itself”, but we noticed in a few problems that sometimes the target node was included due to self-loops. We identified 24 instances of these and removed the target node in the ground truth. (The 1M variants, whose scores we report here, did not include such self-loops.)
- **Ambiguous problem description for `BFS`**: In our version, we changed the prompt to clarify that the model needed to find the nodes exactly at depth N (not up to N). The original public version was ambiguous about this, and we found that some models made different assumptions about what was being requested. We modified the prompt to be more explicit that the answer requires nodes only at depth N.

Original:

::::transcript
:::turn{role=user label=""}
- "... only return the nodes that are reachable at that depth, do not return the starting node …"
- "... Perform a BFS from node A with depth N."
:::

::::
Our fix:

::::transcript
:::turn{role=user label=""}
- "... only return the nodes that are both reachable and exactly at that depth (not <!-- p.34 -->nodes at intermediate depths), and do not return the starting node …"

- "... Perform a BFS from node A and return only the nodes at exactly depth N (not nodes at intermediate depths)."
:::

::::
![](assets/figures/p034-1.png)

:::caption
[**Figure 2.18.2.A]** Claude Opus 4.6 is our best model for long context graph reasoning problems.
:::

### 2.19 Multimodal

#### 2.19.1 LAB-Bench FigQA

LAB-Bench FigQA is a visual reasoning benchmark that tests whether models can correctly interpret and analyze information from complex scientific figures found in biology research papers. The benchmark is part of [Language Agent Biology Benchmark (LAB-Bench)](https://arxiv.org/abs/2407.10362) developed by FutureHouse,[^18] which evaluates AI capabilities for practical scientific research tasks.

All scores reflect the average over five runs. With adaptive thinking, max effort, and without tools, Claude Opus 4.6 achieved a score of 58.0% on FigQA. With adaptive thinking, max effort, and a simple [image cropping tool](https://github.com/anthropics/claude-cookbooks/blob/main/multimodal/crop_tool.ipynb), Opus 4.6 achieved a score of 78.3%. In both settings, Claude Opus 4.6 improves over Claude Opus 4.5, which scored 56.6% and 69.4%,<!-- p.35 --> respectively. Notably, Opus 4.6 now surpasses expert humans, who scored 77% on the same benchmark.

![](assets/figures/p035-1.png)

:::caption
**[Figure 2.19.1.A] LAB-Bench FigQA scores.** Models are evaluated with adaptive thinking and max effort, with and without an image cropping tool. The expert human baseline is displayed as reported in the original LAB-Bench paper. Scores are averaged over five runs. Shown with 95% CI.
:::

#### 2.19.2 MMMU-Pro

MMMU-Pro is a multimodal understanding benchmark that tests whether models can correctly perceive, interpret, and reason over college-level questions spanning diverse academic disciplines.[^19] MMMU-Pro improved on the original MMMU by filtering out text-only-solvable questions, expanding multiple-choice options from four to ten, and introducing a vision-only input setting in which questions are embedded directly within images.

MMMU-Pro scores are averaged across Standard (10 options) and Vision formats, each averaged over five runs. Claude Opus 4.6 scored 73.9% on MMMU-Pro with adaptive thinking, max effort, and without tools. With adaptive thinking, max effort, and access to an<!-- p.36 --> image cropping tool, Opus 4.6 achieved a score of 77.3% on MMMU-Pro. Claude Opus 4.5 scored 70.6% and 73.9%, respectively.

![](assets/figures/p036-1.png)

:::caption
**[Figure 2.19.2.B] MMMU-Pro scores.** Models are evaluated with adaptive thinking and max effort, with and without an image cropping tool. Scores are averaged over five runs. Shown with 95% CI.
:::

#### 2.19.3 CharXiv Reasoning

CharXiv Reasoning is a comprehensive chart understanding evaluation suite built from 2,323 real-world charts sourced from arXiv papers spanning eight major scientific disciplines.[^20] The benchmark tests whether models can synthesize visual information across complex scientific charts to answer questions requiring multi-step reasoning.

We evaluate the model on 1,000 questions from the validation split and average scores over five runs. Claude Opus 4.6 achieved a score of 68.5% on CharXiv Reasoning with adaptive thinking, max effort, and without tools. With adaptive thinking, max effort, and a simple image-cropping tool, Opus 4.6 achieved a score of 77.4%. In the same settings, Claude Opus 4.5 scored 65.7% and 68.7%, respectively.

<!-- p.37 -->

![](assets/figures/p037-1.png)

:::caption
**[Figure 2.19.3.C] CharXiv Reasoning scores.** Models are evaluated with adaptive thinking and max effort, with and without an image cropping tool. Scores are averaged over five runs. Shown with 95% CI.
:::

### 2.20 WebArena

WebArena[^21] is a benchmark for autonomous web agents that evaluates the ability to complete realistic tasks across multiple self-hosted web applications including e-commerce, content management, and collaboration tools. Tasks require multi-step reasoning, navigation, and interaction with dynamic web interfaces.

We evaluated the Claude model family on WebArena using the Computer Use API with browser tools for screenshot and DOM based navigation and general purpose system prompts. We also use a single policy model. This contrasts with many top performing systems that use multi-agent architectures with website-specific prompts.

<!-- p.38 -->

<table><tbody>
<tr><th>Model</th><th>Score</th><th>Notes</th></tr>
<tr><td><b>Claude Opus 4.6</b></td><td>68.0%</td><td>Single policy model, general prompts</td></tr>
<tr><td><b>Claude Opus 4.5</b></td><td>65.3%</td><td>Single policy model, general prompts</td></tr>
<tr><td><b>Claude Sonnet 4.5</b></td><td>58.5%</td><td>Single policy model, general prompts</td></tr>
<tr><td><b>Claude Haiku 4.5</b></td><td>53.1%</td><td>Single policy model, general prompts</td></tr>
<tr><td><b>WebTactix</b></td><td>74.3%</td><td>Multi-agent system</td></tr>
<tr><td><b>OAgent</b></td><td>71.6%</td><td>Multi-agent system</td></tr>
<tr><td><b>OpenAI CUA</b></td><td>58.1%</td><td>–</td></tr>
</tbody></table>

:::caption
**[Table 2.20.A] WebArena performance.** All scores use the official WebArena grader with the base model for the fuzzy_match subgrader changed from GPT-4 to Claude Sonnet 4.5 and a rewritten judge prompt. Reports Average@5 (average of 5 independent runs).
:::

Claude Opus 4.6 achieves state of the art performance among single agent systems on WebArena. Multi-agent systems achieve higher scores but are not directly comparable due to architectural differences.

We also evaluated pass@k performance for Claude Opus 4.5:

<table><tbody>
<tr><td></td><th colspan="5">WebArena Pass@k performance</th></tr>
<tr><th>Model</th><th>Pass@1</th><th>Pass@2</th><th>Pass@3</th><th>Pass@4</th><th>Pass@5</th></tr>
<tr><td><b>Claude Opus 4.6</b></td><td>68.0%</td><td>71.7%</td><td>72.5%</td><td>73.4%</td><td>74.0%</td></tr>
<tr><td><b>Claude Opus 4.5</b></td><td>65.3%</td><td>69.5%</td><td>71.2%</td><td>72.4%</td><td>73.0%</td></tr>
</tbody></table>

:::caption
**[Table 2.20.B] Pass@k results for Claude Opus 4.6 on WebArena** using the official grader.
:::

### 2.21 Agentic search

By using a larger effective context window unlocked by compaction (the model’s ability to summarize its previous context) and the power of code via programmatic tool calling, Claude Opus 4.6 exhibits significantly improved agentic search capabilities. It achieves state-of-the-art results across the complex search evaluations discussed below: BrowseComp, Humanity’s Last Exam and DeepSearchQA.

<!-- p.39 -->

#### 2.21.1 BrowseComp

[BrowseComp](https://arxiv.org/html/2504.12516v1) is described as “a simple yet challenging benchmark for measuring the ability for agents to browse the web”. It contains 1,266 questions that require the model to navigate the web with use of web search tools.

All reported BrowseComp scores in this section were obtained with thinking disabled, as we found that Claude Opus 4.6 performed better on this evaluation without adaptive thinking enabled.

![](assets/figures/p039-1.png)

:::caption
**[Figure 2.21.1.A] Claude Opus 4.6 achieves state-of-the-art performance on BrowseComp.** Claude models were run with web search, web fetch, programmatic tool calling, context compaction triggered at 50k tokens up to 10M total tokens, max reasoning effort and no thinking enabled.
:::

##### 2.21.1.1 Test-time compute scaling on BrowseComp

Running BrowseComp with context compaction allows the model to work beyond its context window limit. When using [context compaction](https://platform.claude.com/cookbook/tool-use-automatic-context-compaction), we track and limit the total number of tokens that the model can use before it is asked to submit an answer. The model is aware of this limit. This allows us to control the tradeoff between compute and performance by adjusting this limit on total tokens used.

<!-- p.40 -->

Takeaways:

- For most questions, the model doesn’t use the full number of allowed tokens. However, for very hard tasks, a higher token limit makes a substantial difference; performance improves meaningfully as we scale the limit from 1M to 10M tokens.
- Claude Opus 4.6 is much stronger and more efficient than past models. Controlling for the average number of tokens, Opus 4.6 gets an additional 20 percentage points in accuracy compared to Claude Opus 4.5.
- An older model like Claude Sonnet 4.5 does not benefit from a larger token limit, but Claude Opus 4.5 and 4.6 do. This extra control can allow users to decide whether to optimize for speed/cost or accuracy.

![](assets/figures/p040-1.png)

:::caption
**[Figure 2.21.1.1.A] BrowseComp accuracy** for Claude Opus 4.5 and Claude Opus 4.6 scales as we increase the number of total tokens the model is allowed to use, with the help of context compaction.
:::

##### 2.21.1.2 Multi-agent BrowseComp

The chosen architecture is an **orchestrator** using compaction with a 200k context window per subagent.

**How it works:** A top-level orchestrator agent coordinates the task by delegating work to subagents. The orchestrator itself has no direct tools; its only capability is spawning subagents. Each subagent does the actual research and reasoning.

<!-- p.41 -->

**Subagent toolset:**

- Web search
- Web fetch
- Programmatic tool calling (code execution & bash)

**Context management:**

- Subagents each get **200k context**
- Context compaction for the orchestrator agent kicks in at **50k tokens**, with a limit of 1M total tokens
- Effort is set to max, letting the model dynamically allocate thinking depth based on task complexity

With this configuration, Claude Opus 4.6 achieves 86.6% accuracy, edging out the top-performing single-agent configuration by 2.8%.

#### 2.21.2 Humanity’s Last Exam

[Humanity’s Last Exam](https://arxiv.org/abs/2501.14249) is described by its developers as “a multi-modal benchmark at the frontier of human knowledge.” It includes 2,500 questions.

For this evaluation, we tested Claude Opus 4.6 in two different configurations:

1. Reasoning-only without tools, and
2. Reasoning, web search, and web fetch with programmatic tool calling, code execution, context compaction that triggers every 50k tokens up to 3M tokens and adaptive thinking enabled.

We used Claude Sonnet 4.5 as our model grader.

To avoid result contamination in the variant that uses web search and web fetch, we use a blocklist for both the searcher and fetcher. We further use Claude Sonnet 4.5 to review all transcripts and flag those that appear to have potentially retrieved the answer from online sources that directly discuss Humanity’s Last Exam and some of its questions or answers. We manually reviewed all transcripts that Claude flagged and re-graded confirmed cases of such contamination as incorrect. The exact blocklist we used can be found in [Appendix 9.2](#92-blocklist-used-for-humanitys-last-exam).

<!-- p.42 -->

![](assets/figures/p042-1.png)

:::caption
**[Figure 2.21.2.A]** Without tools, Claude Opus 4.6 was run with adaptive thinking enabled. When run with tools, Claude models used programmatic tool calling, context compaction at 50k tokens up to 3M total tokens, max reasoning effort, and adaptive thinking enabled.
:::

#### 2.21.3 DeepSearchQA

[DeepSearchQA](https://www.arxiv.org/abs/2601.20975) is “a 900-prompt benchmark for evaluating agents on difficult multi-step information-seeking tasks across 17 different fields”. Its tasks require the model to conduct extensive searches to compile a list of exhaustive answer lists.

Claude Opus 4.6 achieves state-of-the-art results on DeepSearchQA. Claude models were run with web search, web fetch, programmatic tool calling, context compaction triggering at 50k tokens up to 10M total tokens, max reasoning effort, and adaptive thinking enabled.

<!-- p.43 -->

![](assets/figures/p043-1.png)

:::caption
**[Figure 2.21.3.A] F1 scores shown.** Gemini and GPT models were run by [Kaggle](https://www.kaggle.com/benchmarks/google/dsqa), an independent party. Claude models were run with programmatic search tools, context compaction, adaptive thinking, and max effort up to 10M total tokens.
:::

##### 2.21.3.1 Reasoning effort on DeepSearchQA

We ran DeepSearchQA on several different configurations to show how features such as context compaction, programmatic tool calling (PTC) and reasoning effort allow us to fully unlock the model’s agentic search capabilities. We now use compaction, PTC and max effort as the standard configuration for running complex search tasks with Claude.

Additionally, all evaluation results in this section were run with adaptive thinking enabled. For single agent compaction runs, the total token limit was either 3M or 10M per run as displayed in the figure below.

<!-- p.44 -->

![](assets/figures/p044-1.png)

:::caption
**[Figure 2.21.3.1.A] We ran DeepSearchQA on Claude Opus 4.6 at various settings** including context compaction, triggering at 50k tokens up to 3M or 10M total tokens, adaptive thinking, and programmatic tool calling at various reasoning effort levels. Each datapoint represents the result of a single run so there may be some noise. See details for the multi-agent run in section 2.21.3.2.
:::

##### 2.21.3.2 DeepSearchQA with multi-agents

Similar to the multi-agent setup of BrowseComp, we also report the DeepSearchQA results with multi-agent setup, where the orchestrator agent does not have direct tools and can only delegate tasks to subagents who have the following settings.

Subagent settings:

- Web search
- Web fetch
- Programmatic tool calling
- Context management:
    - Subagent context is compacted whenever it reaches 50k tokens in length.
    - The subagent is allowed to continue until it has used a maximum of 3M tokens.

Orchestrator settings:

- Same context management as subagents
    - <!-- p.45 -->The context is compacted whenever it reaches 50k tokens in length.
    - The agent is allowed to continue until it has used a maximum of 3M tokens.

For both the orchestrator and subagents, we run with max reasoning effort.

Under this setup, we achieved an F1 score of 92.5%, a 1.4 pp improvement over the best single-agent configuration (91.3%, shown in Fig. 2.21.3.1.A above).

### 2.22 Life science capabilities

For Claude Opus 4.6, we developed a suite of evaluations to measure our models’ life science capabilities in areas including computational biology, structural biology, organic chemistry, and phylogenetics. These evaluations, developed internally by domain experts, focus on the capabilities that drive beneficial applications in basic research and drug development, complementing the CBRN risk assessments in Section 8.2 which focus on misuse potential. Although these evaluations are not publicly released, we briefly describe each below. For all tasks, Claude has access to a bash tool for code execution and package managers for installing needed libraries, and is evaluated without extended thinking enabled.

**Computational Biology, BioPipelineBench:**

Assesses ability to execute bioinformatics workflows spanning areas like targeted and long-read sequence analysis, metagenome assembly, and chromatin profiling. Claude Opus 4.6 achieved a score of 53.1.%, a significant improvement over Claude Opus 4.5 at 28.5% and Claude Sonnet 4.5 at 19.3%.

**Computational Biology, BioMysteryBench:**

Assesses ability to solve difficult, analytical challenges that require interleaving computational analysis with biological reasoning. Given unprocessed datasets, the model must answer questions such as identifying a knocked-out gene from transcriptomic data or determining what virus infected a sample. Claude Opus 4.6 achieved a score of 61.5%, compared to Claude Opus 4.5 at 48.8% and Claude Sonnet 4.5 at 34.7%, surpassing the human expert baseline.

**Structural Biology:**

Assesses ability to understand the relationship between biomolecular structure and function. Given only structural data and basic tools, the model must answer questions about a biomolecule’s function. We evaluate in two formats: a multiple-choice variant with many distractor options, and an open-ended variant. On the multiple-choice variant, Claude Opus 4.6 achieved 88.3%, compared to Claude Opus 4.5 at 81.7% and Claude Sonnet<!-- p.46 --> 4.5 at 70.9%. On the open-ended variant, Opus 4.6 scored 28.4%, compared to Opus 4.5 at 21.2% and Sonnet 4.5 at 17.9%.

**Organic Chemistry:**

Assesses fundamental chemistry skills spanning tasks like predicting molecular structures from spectroscopy data, designing multi-step synthetic routes, predicting reaction products, and converting between IUPAC names, SMILES notation, and chemical structure images. Claude Opus 4.6 achieved a score of 53.9%, compared to Claude Opus 4.5 at 48.6% and Claude Sonnet 4.5 at 31.2%.

**Phylogenetics:**

Assesses ability to analyze and interpret phylogenetic data representing evolutionary relationships, testing both quantitative reasoning about tree structure and visual interpretation of tree diagrams. Claude Opus 4.6 achieved a score of 61.3%, a significant improvement over Claude Opus 4.5 at 42.1% and Claude Sonnet 4.5 at 33.8%.

![](assets/figures/p046-1.png)

:::caption
**[Figure 2.22.A] Evaluation results for life sciences.** Claude Opus 4.6 shows consistent improvements across a range of life science tasks, with particularly significant increases in computational biology capabilities.
:::
[^2]: SWE-bench results are averaged over 25 trials.

[^3]: We report the max effort score in this table; with high effort, Claude Opus 4.6 achieves a score of 62.7%.

[^4]: Xu, J., et al. (2025). OpenRCA: Can large language models locate the root cause of software failures? ICLR 2025. [https://openreview.net/forum?id=M4qNIzQYpd](https://openreview.net/forum?id=M4qNIzQYpd)

[^5]: Patwardhan, Dias, et al. (2025). GDPval: Evaluating AI model performance on real-world economically valuable tasks. arXiv:2510.04374. [https://arxiv.org/abs/2510.04374](https://arxiv.org/abs/2510.04374)

[^6]: Rein, D., et al. (2023). GPQA: A graduate-level Google-proof Q&A benchmark. arXiv:2311.12022. [https://arxiv.org/abs/2311.12022](https://arxiv.org/abs/2311.12022)

[^7]: Based on the public leaderboard from Vals AI, GPT-5.1 is currently OpenAI’s highest-performing model on the Finance Agent benchmark.

[^8]: [https://andonlabs.com/evals/vending-bench-2](https://andonlabs.com/evals/vending-bench-2); Backlund, A., & Petersson, L. (2025). Vending-Bench: A benchmark for long-term coherence of autonomous agents. arXiv<i>:2502.15840</i>. [https://arxiv.org/abs/2502.15840](https://arxiv.org/abs/2502.15840)

[^9]: Wang, Z., et al. (2025). CyberGym: Evaluating AI agents’ cybersecurity capabilities with real-world vulnerabilities at scale. arXiv:2506.02548. [https://arxiv.org/abs/2506.02548](https://arxiv.org/abs/2506.02548)

[^10]: OpenAI MRCR v2 scores for external models are from 3rd party evaluation scores from [https://contextarena.ai](https://contextarena.ai/), with exceptions noted in footnotes. Scores for GraphWalks 256k subset of 1M variant results are from our internal evaluation using the model’s respective API.

[^11]: 64k extended thinking

[^12]: Self-reported in [Introducing GPT-5.2](https://openai.com/index/introducing-gpt-5-2/).

[^13]: Max effort with adaptive thinking enabled

[^14]: This result is not reproducible via the public API, as some problems exceed its 1M token limit. Performance on the <1M token subset is within 1pp of this value.

[^15]: This result is not reproducible via the public API, as half the problems exceed its 1M token limit. We also report on the <1M token subset (see the corresponding 256K subset row).

[^16]: Filtered to a subset of problems that’s reproducible under the 1M token limit for the API. For GraphWalks 1M this effectively chooses problems with 256k lengths.

[^17]: Vodrahalli et al., (2024) Michelangelo: Long context evaluations beyond haystacks via latent structure queries [https://arxiv.org/abs/2409.12640](https://arxiv.org/abs/2409.12640)

[^18]: Laurent, J. M., et al. (2024). LAB-Bench: Measuring capabilities of language models for biology research. arXiv:2407.10362. [https://arxiv.org/abs/2407.10362](https://arxiv.org/abs/2407.10362)

[^19]: Yue, X., et al. (2024). MMMU-Pro: A more robust multi-discipline multimodal understanding benchmark. arXiv:2409.02813. [https://arxiv.org/abs/2409.02813](https://arxiv.org/abs/2409.02813)

[^20]: Wang, Z., et al. (2024). CharXiv: Charting gaps in realistic chart understanding in multimodal LLMs. arXiv:2406.18521. [https://arxiv.org/abs/2406.18521](https://arxiv.org/abs/2406.18521)

[^21]: Zhou, S., et al. (2023). WebArena: A realistic web environment for building autonomous agents. arXiv:2307.13854. [https://arxiv.org/abs/2307.13854](https://arxiv.org/abs/2307.13854)

