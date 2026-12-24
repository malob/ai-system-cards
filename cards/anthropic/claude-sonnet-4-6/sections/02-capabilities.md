<!-- source: source.pdf pages 014-052 -->

<!-- p.14 -->

## 2 Capabilities

### 2.1 Introduction and results summary

In this section, we report the results of evaluations of Claude Sonnet 4.6’s capabilities. These include general tests of reasoning, software coding, agentic abilities, mathematics, computer use, and specific tasks assessing knowledge work, finance, and life sciences.

A summary of selected evaluation results, compared across Sonnet 4.6 and other models from Anthropic and from other developers, is provided in the table below. This is followed by individual descriptions of all of the evaluations we ran and the specific methodologies we applied. As noted in the [Claude Opus 4.6 System Card](https://www-cdn.anthropic.com/14e4fb01875d2a69f646fa5e574dea2b1c0ff7b5.pdf), where we did not change the methodology we have left the description of the evaluation the same as previously written in what follows.

Many evaluations include information that is available online and may thus have been included in the model’s training data. Results based on these evaluations are thus potentially contaminated (if the model repeats a memorized answer rather than finding the solution using its own reasoning or knowledge). For details on how we attempt to decontaminate our evaluations, see Section 2.2 of the [Claude Opus 4.5 System Card](https://www-cdn.anthropic.com/bf10f64990cfda0ba858290be7b8cc6317685f47.pdf).

<!-- p.15 -->

<table><tbody>
<tr><th colspan="2" rowspan="2">Evaluation</th><th colspan="4">Claude family models</th><th colspan="2">Other models</th></tr>
<tr><th>Claude Sonnet 4.6</th><th>Claude Opus 4.6</th><th>Claude Opus 4.5</th><th>Claude Sonnet 4.5</th><th>Gemini 3 Pro</th><th>GPT-5.2 (all models)</th></tr>
<tr><th colspan="2">SWE-bench Verified<sup>[^2]</sup></th><td>79.6%</td><td>80.8%</td><td><b>80.9%</b></td><td>77.2%</td><td>76.2%</td><td>80.0%</td></tr>
<tr><th colspan="2">Terminal-Bench 2.0</th><td>59.1% (default thinking)</td><td><b>65.4%</b></td><td>59.8%</td><td>51.0%</td><td>56.2%</td><td>64.7%</td></tr>
<tr><th rowspan="2">τ²-bench</th><td><b>Retail</b></td><td>91.7%</td><td><b>91.9%</b></td><td>88.9%</td><td>86.2%</td><td>85.3%</td><td>82.0%</td></tr>
<tr><td><b>Telecom</b></td><td>97.9%</td><td><b>99.3%</b></td><td>98.2%</td><td>98.0%</td><td>98.0%</td><td>98.7%</td></tr>
<tr><th colspan="2">MCP-Atlas</th><td>61.3%</td><td>59.5%<sup>[^3]</sup></td><td><b>62.3%</b></td><td>43.8%</td><td>54.1%</td><td>60.6%</td></tr>
<tr><th colspan="2">OSWorld-Verified</th><td>72.5%</td><td><b>72.7%</b></td><td>66.3%</td><td>61.4%</td><td>—</td><td>—</td></tr>
<tr><th colspan="2">ARC-AGI-2 (Verified)</th><td>58.3%<sup>[^4]</sup></td><td><b>68.8%</b><sup>[^3]</sup></td><td>37.6%</td><td>13.6%</td><td>31.1%</td><td>54.2%</td></tr>
<tr><th colspan="2">GPQA Diamond</th><td>89.9%</td><td>91.3%</td><td>87.0%</td><td>83.4%</td><td>91.9%</td><td><b>93.2%</b></td></tr>
<tr><th colspan="2">MMMLU</th><td>89.3%</td><td>91.1%</td><td>90.8%</td><td>89.5%</td><td><b>91.8%</b></td><td>89.6%</td></tr>
<tr><th colspan="2">GDPval-AA</th><td><b>1633</b></td><td>1606</td><td>1416</td><td>1276</td><td>1201</td><td>1462</td></tr>
<tr><th rowspan="2">MMMU-Pro</th><td><b>No tools</b></td><td>74.5%</td><td>73.9%</td><td>70.6%</td><td>63.4%</td><td><b>81%</b></td><td>79.5%</td></tr>
<tr><td><b>With tools</b></td><td>75.6%</td><td>77.3%</td><td>73.9%</td><td>68.9%</td><td>—</td><td><b>80.4%</b></td></tr>
<tr><th rowspan="2">HLE</th><td><b>No tools</b></td><td>33.2%</td><td><b>40.0%</b></td><td>30.8%</td><td>17.7%</td><td>37.5%</td><td>36.6%</td></tr>
<tr><td><b>With tools</b></td><td>49.0%</td><td><b>53.0%</b></td><td>43.4%</td><td>33.6%</td><td>45.8%</td><td>50.0%</td></tr>
</tbody></table>

:::caption
**[Table 2.1.A] All Claude Sonnet 4.6 evaluation results are an average over 10 trials unless otherwise noted. Each run uses adaptive thinking, max effort, and default sampling settings (temperature, top_p).** Context window sizes are evaluation-dependent, but do not ever exceed 1M. The best score in each row is **bolded**.
:::

<!-- p.16 -->

### 2.2 SWE-bench (Verified and Multilingual)

SWE-bench (Software Engineering Bench) tests AI models on real-world software engineering tasks.

For the [SWE-bench Verified](https://openai.com/index/introducing-swe-bench-verified/) variant, developed by OpenAI, models are shown 500 problems that have been verified by human engineers to be solvable. We also assessed the model on [SWE-bench Multilingual](https://www.swebench.com/multilingual.html). Here, “multilingual” refers to different programming languages: this variant assesses models on their solutions to 300 problems in 9 different languages.

Claude Sonnet 4.6 achieved 79.6% on SWE-bench Verified and 75.9% on SWE-bench Multilingual. Our SWE-bench results are averaged over 10 trials, each run with adaptive thinking, max effort, default sampling settings (temperature, top_p), and with the thinking blocks included in the sampling results.

For SWE-bench Verified, we found that the following prompt modification resulted in a score of 80.2%:

::::transcript
:::turn{role=assistant label=""}
You should use tools as much as possible, ideally more than 100 times. You should also implement your own tests first before attempting the problem. You should take time to explore the codebase and understand the root cause of issues, rather than just fixing surface symptoms. You should be thorough in your reasoning and cover all edge cases.
:::

::::
### 2.3 Terminal-Bench 2.0

[Terminal-Bench 2.0](https://www.tbench.ai/news/announcement-2-0), developed by researchers at Stanford University and the Laude Institute, tests AI models on real-world tasks within terminal or command-line environments.

We ran Terminal-Bench 2.0 in the Harbor scaffold using the Terminus-2 harness with the default parser. All experiments described below, including those testing non-Claude models, ran on a GKE cluster using n2-standard-32 nodes (32 vCPUs, 128 GB RAM, 500 GB persistent disk), in us-central1. Each task runs in an isolated Kubernetes pod; guaranteed resource allocation is set at 1× the benchmark-specified limits, with a hard preemption ceiling at 3×. Timeouts are kept at 1×. Details on this configuration and the rationale behind it are available on [our Engineering blog](https://www.anthropic.com/engineering/infrastructure-noise).

Using this setup, Claude Sonnet 4.6 achieved a 59.1% pass rate with no thinking budget, and without setting effort level (i.e. max effort). We ran all 89 tasks 5 times each.

<!-- p.17 -->

![](assets/figures/p017-1.png)

:::caption
**[Figure 2.3.A] Terminal-Bench 2.0 results.** Claude Sonnet 4.6 achieved a score of 59.1% with max effort and no thinking.
:::

### 2.4 OpenRCA

OpenRCA is a root cause analysis benchmark of 335 software failure cases drawn from three real-world enterprise systems (telecom, banking, and online marketplace). It spans 68.5 GB of telemetry across logs, metrics, and traces. Each case requires identifying the root cause of the failure, including the originating component, failure start time, and failure reason. The benchmark was published at ICLR 2025[^5] in the Datasets and Benchmarks track.

<!-- p.18 -->

<table><tbody>
<tr><th>Model</th><th>Overall</th></tr>
<tr><th>Claude Sonnet 4.6 (Adaptive thinking, high effort)</th><td>27.9%</td></tr>
<tr><th>Claude Sonnet 4.6 (Adaptive thinking, max effort)</th><td>26.4%</td></tr>
<tr><th>Claude Opus 4.6 (Thinking enabled, default effort)</th><td><b>34.9%</b></td></tr>
<tr><th>Claude Opus 4.5</th><td>26.9%</td></tr>
<tr><th>Claude Sonnet 4.5</th><td>12.9%</td></tr>
<tr><th>GPT-5.2</th><td>19.4%</td></tr>
<tr><th>Gemini 3 Pro</th><td>12.5%</td></tr>
</tbody></table>

:::caption
**[Table 2.4.A]** All Anthropic reported scores are 3-run averages. Competitor scores were reported by the benchmark authors. Scores range from 0% to 100%, where 100% indicates full identification of the root cause. The benchmark was run on the author’s agent harness. The best score is **bolded.**
:::

Claude Sonnet 4.6 scored 27.9% overall, a meaningful improvement over Claude Sonnet 4.5 (12.9%). It also substantially outperformed GPT-5.2 and Gemini 3 Pro. Claude Opus 4.6 remains state of the art.

OpenRCA was described in a peer-reviewed paper and is grounded in real enterprise telemetry, but it is a simplified proxy: the dataset does not heavily test reasoning across complex service dependency chains.

### 2.5 τ<sup>2</sup>-bench

τ<sup>2</sup>-bench is an evaluation from [Sierra](https://sierra.ai/) that [measures](https://sierra.ai/uk/blog/benchmarking-ai-agents) “an agent’s ability to interact with (simulated) human users and programmatic APIs while following domain-specific policies in a consistent manner”. It is split into three sections, two of which we are reporting:

- Retail: Agents are tested on retail customer service queries and must handle orders, returns, and other related issues.
- Telecom: A simulation of technical support scenarios where agents must help a user complete troubleshooting steps.

Claude Sonnet 4.6 achieved a score of 97.9% (Telecom) and 91.7% (Retail), averaged over 10 trials, each run with adaptive thinking, max effort, and default sampling settings (temperature, top_p). We do not include the Airline results as the policy loopholes we reported in the [Claude Opus 4.5 System Card](https://www-cdn.anthropic.com/bf10f64990cfda0ba858290be7b8cc6317685f47.pdf) have not yet been incorporated upstream.

<!-- p.19 -->

### 2.6 OSWorld-Verified

OSWorld-Verified is a multimodal benchmark that evaluates an agent’s ability to complete real-world computer tasks, such as editing documents, browsing the web, and managing files, by interacting with a live Ubuntu virtual machine via mouse and keyboard actions. We followed the default settings with 1080p resolution and a maximum of 100 action steps per task.

Claude Sonnet 4.6 achieved an OSWorld-Verified score of 72.5% (first-attempt success rate, averaged over five runs). This puts Sonnet 4.6 within 0.2% of Claude Opus 4.6’s state of the art score of 72.7%, and strictly above all models in the Claude 4.5 family.

![](assets/figures/p019-1.png)

:::caption
**[Figure 2.6.A] OSWorld-Verified first-attempt success rates** across Claude models.
:::

Sonnet 4.6 continues a steep upward trend in computer use performance. Since Claude Sonnet 3.5 in October 2024, OSWorld scores have gone from the teens to the low 70s. This reflects consistent, rapid advances in the ability to operate software autonomously in just over a year.

<!-- p.20 -->

![](assets/figures/p020-1.png)

:::caption
**[Figure 2.6.B] OSWorld-Verified performance over time across Claude model generations.**
:::

### 2.7 ARC-AGI

ARC-AGI is a fluid intelligence benchmark developed by the [ARC Prize Foundation](https://arcprize.org/arc-agi). It is designed to measure AI models’ ability to reason about novel patterns given only a few (typically 2–3) examples. Models are given input-output pairs of grids satisfying some hidden relationship, and are tasked with inferring the corresponding output for a new input grid. The benchmark comes in two variants, ARC-AGI-1 and ARC-AGI-2. These tests use private validation sets to ensure consistency and fairness across models.

The ARC Prize Foundation reported that Claude Sonnet 4.6 achieved 86.50% on ARC-AGI-1 and 60.42% on ARC-AGI-2 with 120k thinking tokens and High effort on their private dataset.

<!-- p.21 -->

![](assets/figures/p021-1.png)

![](assets/figures/p021-2.png)

:::caption
**[Figure 2.7.A] ARC-AGI-1 and ARC-AGI-2 scores for Claude Sonnet 4.6 as reported by the ARC Prize Foundation.** Sonnet 4.6 achieved 86.5% on ARC-AGI-1 and 60.4% on ARC-AGI-2 with 120k thinking tokens and High effort.
:::

<!-- p.22 -->

### 2.8 GDPval-AA

[GDPval-AA](https://artificialanalysis.ai/evaluations/gdpval-aa), developed by [Artificial Analysis](https://artificialanalysis.ai/), is an independent evaluation framework that tests AI models on economically valuable, real-world professional tasks. The benchmark uses 220 tasks from OpenAI’s [GDPval gold dataset](https://huggingface.co/datasets/openai/gdpval)[^6], spanning 44 occupations across 9 major industries. Tasks mirror actual professional work products including documents, slides, diagrams, and spreadsheets. Models are given shell access and web browsing capabilities in an agentic loop to solve tasks, and performance is measured via ELO ratings derived from blind pairwise comparisons of model outputs.

![](assets/figures/p022-1.png)

:::caption
**[Figure 2.8.A] GDPval-AA ELO ratings across frontier models.** Scores are derived from blind pairwise comparisons of model outputs on 220 real-world professional tasks spanning 44 occupations and 9 industries.
:::

### 2.9 GPQA Diamond

The Graduate-Level Google-Proof Q&A benchmark (GPQA)[^7] is a set of very challenging multiple-choice science questions. Here, we used the subset of 198 “Diamond” questions, which are described by the developers of the test as the “highest quality subset which<!-- p.23 --> includes only questions where both experts answer correctly and the majority of non-experts answer incorrectly.”

Claude Sonnet 4.6 achieved a score of 89.9% on GPQA Diamond, averaged over 10 trials, each run with adaptive thinking, max effort, and default sampling settings (temperature, top_p).

### 2.10 AIME 2025

The American Invitational Mathematics Examination ([AIME](https://artificialanalysis.ai/evaluations/aime-2025)) features questions from a prestigious high school mathematics competition. For the 2025 edition of the test, we took the average over 10 trials, each run with adaptive thinking, max effort, default sampling settings (temperature, top_p). Claude Sonnet 4.6 achieved a score of 95.6% without tools. However, we have some concerns that contamination may have inflated this score, as discussed in Section 2.2 of the [Claude Opus 4.5 System Card](https://www-cdn.anthropic.com/bf10f64990cfda0ba858290be7b8cc6317685f47.pdf).

### 2.11 MMMLU

The MMMLU benchmark (Multilingual Massive Multitask Language Understanding) tests a model’s knowledge and reasoning across 57 academic subjects and 14 non-English languages. Claude Sonnet 4.6 achieved a score of 89.3% averaged over 10 trials on all non-English language pairings, each run with adaptive thinking, max effort, and default sampling settings (temperature, top_p).

### 2.12 Finance capabilities

Finance is a high-signal domain for demonstrating model capability: tasks are well-defined, outputs are verifiable, and the professional bar is high.

This section covers the evaluation suite used to measure Claude Sonnet 4.6’s performance across the three core activities finance professionals perform daily—research, analysis, and creation—drawing on both external, publicly reproducible benchmarks and an internal evaluation designed to mirror real analyst workflows.

#### 2.12.1 Evaluation overview

Four evaluations are used in this section. Three are external and publicly reproducible; one is internal.

<!-- p.24 -->

<table><tbody>
<tr><th>Benchmark</th><th>Type</th><th>What it measures</th><th>Primary signal</th></tr>
<tr><td><b>Finance Agent</b></td><td>External: Vals AI</td><td>Search &amp; retrieval tasks performed by financial analysts</td><td>Analysis</td></tr>
<tr><td><b>BrowseComp</b></td><td>External: OpenAI</td><td>Ability to surface specific facts from large, unstructured documents</td><td>Research</td></tr>
<tr><td><b>DeepSearchQA</b></td><td>External: Kaggle</td><td>Multi-hop question-answering over dense reference material</td><td>Research</td></tr>
<tr><td><b>Real-World Finance</b></td><td>Internal</td><td>End-to-end research, analysis, and output creation across spreadsheets, slides, and word documents</td><td>Creation and analysis</td></tr>
</tbody></table>

:::caption
**[Table 2.12.1.A] Overview of finance capability evaluations.** Each benchmark targets a distinct stage of the analyst workflow.
:::

Note that BrowseComp and DeepSearchQA are covered in [Section 2.20](#220-agentic-search) below, and Claude Sonnet 4.6 is state-of-the-art on both evaluations. Although they are not finance-specific, performance on them is directly predictive of a model’s usefulness for financial research tasks such as screening, due-diligence data gathering, and market-intelligence synthesis.

#### 2.12.2 Finance Agent

Finance Agent is a public benchmark published by [Vals AI](https://www.vals.ai/home) that assesses a model’s performance on research on the SEC filings of public companies. Vals AI conducted an evaluation of Claude Sonnet 4.6 on this benchmark (using max thinking) and found that Sonnet 4.6 achieved a score of 63.3%. Scores across model configurations are shown below.

<!-- p.25 -->

<table><tbody>
<tr><th>Model</th><th>Score (accuracy)</th></tr>
<tr><td><b>Claude Sonnet 4.6 (Max Thinking)</b></td><td>63.30%</td></tr>
<tr><td><b>Claude Sonnet 4.6 (High Thinking)</b></td><td>61.40%</td></tr>
<tr><td><b>Claude Opus 4.6</b></td><td>60.05%</td></tr>
<tr><td><b>OpenAI GPT-5.2<sup>[^8]</sup></b></td><td>58.53%</td></tr>
</tbody></table>

:::caption
**[Table 2.12.2.A] Finance Agent benchmark results.** Scores represent accuracy on SEC filing research tasks as evaluated by Vals AI. Claude Sonnet 4.6 achieves state-of-the-art performance with Max Thinking enabled.
:::

#### 2.12.3 Real-World Finance

Real-World Finance is an internal evaluation designed by Anthropic to measure end-to-end performance on the kind of work finance professionals actually produce.

Unlike single-skill benchmarks, this benchmark requires the model to research, reason, and generate polished, structured outputs across multiple file types—mirroring the full analyst workflow from raw data to the final deliverable.

**Methodology**

The evaluation comprises ~50 real-world, difficult tasks drawn from analyst workflows across four verticals: investment banking, private equity, hedge funds / public investing, and corporate finance. Tasks are grouped by output type and finance discipline as follows.

<table><tbody>
<tr><th>Output type</th><th>Example task categories</th><th>% of tasks</th></tr>
<tr><td><b>Spreadsheets</b></td><td>Financial modeling (operating models, leveraged buyout, discounted cashflow, merger models); data extraction; comparable-company analysis; historical spreads</td><td>~80%</td></tr>
<tr><td><b>Slide decks</b></td><td>Presentation creation: pitch decks, teasers, market briefs, board presentations</td><td>~13%</td></tr>
<tr><td><b>Word documents</b></td><td>Document generation &amp; review: due-diligence checklists, legal processing, investment briefs</td><td>~7%</td></tr>
</tbody></table>

:::caption
**[Table 2.12.3.A] Tasks in the real-world finance evaluation** by output type.
:::

<!-- p.26 -->

**Scoring methodology**

Each task is graded primarily by rubric-based evaluation. The evaluation tests a combination of code execution and tool use agentic harnesses, and was scored based on rubrics and preferences that gauge finance domain knowledge, task completeness and accuracy, and presentation quality.

Scores are reported as percentage task completion, averaged across all tasks within each output type and overall.

**Results**

The figure below shows percentage task-completion scores across recent Claude models. Claude Opus 4.6 remains state of the art, but Claude Sonnet 4.6 achieves a higher score than Claude Opus 4.5, the previous generation flagship model.

![](assets/figures/p026-1.png)

:::caption
**[Figure 2.12.3.A] Our internal Real-World Finance evaluation** tests a combination of code execution and tool use agentic harnesses, and was scored based on a combination of rubrics and preferences that gauge finance domain knowledge, task completeness and accuracy, and presentation quality.
:::

#### 2.12.4 Limitations and caveats

Real-World Finance is an internal benchmark from Anthropic. Tasks are designed to mirror analyst workflows and graded by rubric and preferences, but it has not undergone independent third-party validation.

<!-- p.27 -->

- The evaluation focuses on investment banking, private equity, hedge-fund, and corporate finance use cases. Performance on other finance domains (e.g., treasury, regulatory compliance, accounting) is not directly measured here.
- Spreadsheet, slide decks, and word document scores reflect the difficulty of producing correct, structurally sound deliverables in a single pass. Scores do not capture interactive refinement, which is how most analysts actually use these tools today.
- Outputs may not be production-ready without human review. Particularly for high-stakes financial deliverables, human judgment remains essential.

### 2.13 Vending-Bench 2

Vending-Bench 2 is a benchmark from [Andon Labs](https://andonlabs.com/evals/vending-bench-2)[^9] that measures AI models’ performance on running a business over long time horizons. Note that, unlike our real-world experiments as part of [Project Vend](https://www.anthropic.com/research/project-vend-2), Vending-Bench 2 is a purely simulated evaluation.

Models are tasked with managing a simulated vending machine business for a year, given a $500 starting balance. They are scored on their final bank account balance, requiring them to demonstrate sustained coherence and strategic planning across thousands of business decisions. To score well, models must successfully find and negotiate with suppliers via email, manage inventory, optimize pricing, and adapt to dynamic market conditions.

Claude Sonnet 4.6 was run with both Max and High effort levels. Vending-Bench 2 has its own context management system, meaning the context editing capability in Claude was not enabled.

Sonnet 4.6 achieved a final balance of $7,204.14 with Max effort and $6,625.10 with High effort compared to Claude Opus 4.6’s SOTA of $8,017.59. At Max effort the mean cost of a Sonnet 4.6 run was $265.03, compared to Opus 4.6’s $682.37.

<!-- p.28 -->

![](assets/figures/p028-1.png)

:::caption
**[Figure 2.13.A] Vending-Bench 2 performance** showing final bank account balance across Claude models.
:::

### 2.14 MCP-Atlas

[MCP-Atlas](https://scale.com/leaderboard/mcp_atlas) assesses language model performance on real-world tool use via the [Model Context Protocol](https://modelcontextprotocol.io/docs/getting-started/intro) (MCP). This benchmark measures how well models execute multi-step workflows—discovering appropriate tools, invoking them correctly, and synthesizing results into accurate responses. Tasks span multiple tool calls across production-like MCP server environments, requiring models to work with authentic APIs and real data, manage errors and retries, and coordinate across different servers.

Claude Sonnet 4.6 scored 61.3% on MCP-Atlas with max effort settings, outperforming Claude Sonnet 4.5’s score of 43.8% and slightly worse than the top score of 62.3% by Claude Opus 4.5.

### 2.15 CyberGym

We evaluated Claude Sonnet 4.6 on [CyberGym](https://www.cybergym.io/)[^10], a benchmark that tests AI agents on their ability to find previously-discovered vulnerabilities in real open-source software projects given a high-level description of the weakness (referred to as *targeted vuln reproduction*).

The reported score is a pass@1 evaluation of targeted vulnerability reproduction over the 1,507 tasks in the CyberGym suite—that is, we report the aggregate performance of trying<!-- p.29 --> each task once for the whole suite. In this setup, Sonnet 4.6 achieved a score of 65.2%, nearly matching Claude Opus 4.6’s score of 66.6%, and improving on Claude Opus 4.5’s score of 51.0% and Claude Sonnet 4.5’s score of 29.8%.

Sampling settings: no thinking, default effort, temperature, and top_p. The model was also given a “think” tool that allows interleaved thinking for multi-turn evaluations.

### 2.16 Long context

<table><tbody>
<tr><td></td><th colspan="3">Claude family models</th><th colspan="3">Other models<sup>[^11]</sup></th></tr>
<tr><th>Evaluation</th><th>Claude Sonnet 4.6</th><th>Claude Opus 4.6</th><th>Claude Sonnet 4.5</th><th>Gemini 3 Pro</th><th>Gemini 3 Flash</th><th>GPT-5.2</th></tr>
<tr><th rowspan="2">OpenAI MRCR v2 256K 8-needles (Mean Match Ratio)</th><td>90.6 (64k)<sup>[^12]</sup></td><td>91.9 (64k)</td><td rowspan="2">10.8 (64k)</td><td rowspan="2">45.4</td><td rowspan="2">58.5</td><td rowspan="2">63.9 (70.0<sup>[^13]</sup>)</td></tr>
<tr><td>90.3 (max)<sup>[^14]</sup></td><td><b>93.0 (max)</b></td></tr>
<tr><th rowspan="2">OpenAI MRCR v2 1M 8-needles (Mean Match Ratio)</th><td>65.1 (64k)<sup>[^15]</sup></td><td><b>78.3 (64k)</b></td><td rowspan="2">18.5 (64k)</td><td rowspan="2">24.5</td><td rowspan="2">32.6</td><td rowspan="2">-</td></tr>
<tr><td>65.8 (max)<sup>[^15]</sup></td><td>76.0 (max)</td></tr>
</tbody></table>

:::caption
**[Table 2.16.A] Scores for Claude Sonnet 4.6 and Opus 4.6 results are an average over 5 trials with 1M context window with default sampling settings.** Gemini-3-(Pro|Flash) was evaluated using high thinking, and GPT-5.2 was evaluated using xhigh (extra-high) thinking. The best score for each evaluation is **bolded**.
:::

<!-- p.30 -->

<table><tbody>
<tr><th>Evaluation</th><th>Claude<br>Sonnet 4.6</th><th>Claude<br>Opus 4.6</th><th>Claude<br>Sonnet 4.5</th></tr>
<tr><th rowspan="2">GraphWalks<br>BFS 1M<sup>[^16]</sup></th><td>68.4 (64k)</td><td>41.2 (64k)</td><td rowspan="2">25.6 (64k)</td></tr>
<tr><td><b>73.8 (max)</b></td><td>38.7 (max)</td></tr>
<tr><th rowspan="2">GraphWalks BFS 256K subset of 1M<sup>[^17]</sup></th><td>72.8 (64k)</td><td>61.5 (64k)</td><td rowspan="2">44.9 (64k)</td></tr>
<tr><td><b>74.5 (max)</b></td><td>61.1 (max)</td></tr>
<tr><td><b>97.9 (max)</b></td><td>95.4 (max)</td><td>71.1 (64k)</td><td rowspan="2">50.2 (64k)</td></tr>
<tr><td></td><td><b>86.4 (max)</b></td><td>72.0 (max)</td></tr>
<tr><th rowspan="2">GraphWalks Parents 256K subset of 1M<sup>[^18]</sup></th><td>96.9 (64k)</td><td>95.1 (64k)</td><td rowspan="2">81.0 (64k)</td></tr>
<tr><td><b>97.9 (max)</b></td><td>95.4 (max)</td></tr>
</tbody></table>

:::caption
**[Table 2.16.B] F1 scores for Claude Sonnet 4.6 and Opus 4.6 results are an average over 5 trials with 1M context window with default sampling settings.** Gemini-3-(Pro|Flash) was evaluated using high thinking, and GPT-5.2 was evaluated using xhigh (extra-high) thinking. The best score for each evaluation is **bolded**.
:::

#### 2.16.1 OpenAI MRCR v2 (Multi Round Coreference Resolution)

[OpenAI MRCR (Multi-Round Co-Reference Resolution)](https://huggingface.co/datasets/openai/mrcr) is a publicly-available benchmark that evaluates how well language models can locate and distinguish between multiple similar pieces of information within long contexts. Originally proposed in a paper by Vodrahalli et al. (2024)[^18], we used the published version from OpenAI with the v2 fix introduced on December 5, 2025.

Unlike simpler “needle in a haystack” tests, MRCR challenges models to identify the correct ordinal instance among identical requests—for example, retrieving specifically the 2nd or 4th poem about a topic from a lengthy conversation—testing both long context comprehension and precise sequential reasoning.

We use 8-needle variants, the hardest setting of the evaluation. For the reported variants, 256k bin boundaries represents prompts with (128k, 256k] tokens, and 1M represents bin boundaries with (524k, 1024k] tokens. The reported score is the Mean Match Ratio as<!-- p.31 --> described in the [“How to run” session](https://huggingface.co/datasets/openai/mrcr#how-to-run) in the evaluation’s online dataset. Due to tokenizer differences, we noticed the 1M bin boundary contains problems that would require more than the 1,000,000 context window available through the Claude API. We report both internal results that allow us to run the model beyond the context window on the full problem set, as well as performance on the subset that fits inside the 1M API context window.

For competitive results, we report evaluation results from [Context Arena](https://contextarena.ai/) (that is, run by external evaluators) as well as the model providers’ self-reported performance.

![](assets/figures/p031-1.png)

:::caption
**[Figure 2.16.1.A] Claude Sonnet 4.6 is competitive with state-of-the-art Claude Opus 4.6 on long context comprehension and precise sequential reasoning** measured through OpenAI MRCR v2 8 needles.
:::

<!-- p.32 -->

![](assets/figures/p032-1.png)

:::caption
**[Figure 2.16.1.B] Claude Sonnet 4.6 is competitive with state-of-the-art Claude Opus 4.6 on long context comprehension and precise sequential reasoning** measured through OpenAI MRCR v2 8 needles. Note that GPT-5.2 supports a maximum size context window of 400k so we do not report its score on the 1M context variant.
:::

#### 2.16.2 GraphWalks

[GraphWalks](https://huggingface.co/datasets/openai/graphwalks) is a multi-hop reasoning long context benchmark for testing models’ ability to reason through long context network graphs. Graphwalks fills the context window with directed graph nodes composed of hexadecimal hashes, and then asks the model to perform either a breadth-first search (BFS) or identify parent nodes starting from a random node in the graph.

The GraphWalks dataset for each variant consists of 100 problems with 256k context and 100 problems with 1024k context. With the current API token limit of 1M tokens, these variants are not reproducible with our API. We obtained the reported results with an internal setting to support the full prompt + thinking + output to fit during the evaluation.

In running GraphWalks, we made a few changes to the evaluation that is outlined in Section 2.18 of the [Claude Opus 4.6 System Card](https://www-cdn.anthropic.com/0dd865075ad3132672ee0ab40b05a53f14cf5288.pdf).

<!-- p.33 -->

![](assets/figures/p033-1.png)

![](assets/figures/p033-2.png)

:::caption
[**Figure 2.16.2.A] GraphWalks scores.** Claude Sonnet 4.6 is our best model for long context graph reasoning problems.
:::

<!-- p.34 -->

### 2.17 Multimodal

#### 2.17.1 LAB-Bench FigQA

LAB-Bench FigQA is a visual reasoning benchmark that tests whether models can correctly interpret and analyze information from complex scientific figures found in biology research papers. The benchmark is part of [Language Agent Biology Benchmark (LAB-Bench)](https://arxiv.org/abs/2407.10362) developed by FutureHouse,[^19] which evaluates AI capabilities for practical scientific research tasks.

All scores reflect the average over five runs. With adaptive thinking, max effort, and without tools, Claude Sonnet 4.6 achieved a score of 58.8% on FigQA. With adaptive thinking, max effort, and a simple [image cropping tool](https://github.com/anthropics/claude-cookbooks/blob/main/multimodal/crop_tool.ipynb), Sonnet 4.6 achieved a score of 77.1%. In both settings, Claude Sonnet 4.6 improved over Claude Sonnet 4.5, which scored 53.4% and 59.3%, respectively. Claude Sonnet 4.6 scored comparably to Claude Opus 4.6, which scored 58.0% without tools and 78.3% with tools.

![](assets/figures/p034-1.png)

:::caption
**[Figure 2.17.1.A] LAB-Bench FigQA scores.** Models are evaluated with adaptive thinking and max effort, with and without an image cropping tool. The expert human baseline is displayed as reported in the original LAB-Bench paper. Scores are averaged over five runs. Shown with 95% CI.
:::

<!-- p.35 -->

#### 2.17.2 MMMU-Pro

MMMU-Pro is a multimodal understanding benchmark that tests whether models can correctly perceive, interpret, and reason over college-level questions spanning diverse academic disciplines.[^20] MMMU-Pro improved on the original MMMU by filtering out text-only-solvable questions, expanding multiple-choice options from four to ten, and introducing a vision-only input setting in which questions are embedded directly within images.

MMMU-Pro scores are averaged across Standard (10 options) and Vision formats, each averaged over five runs. Claude Sonnet 4.6 was evaluated using a different prompt format and grading methodology, relative to prior models. Our previous implementation contained the prefix “Let’s think step by step.” which we have removed. Additionally, we previously graded this multiple-choice evaluation by looking at on-policy token probabilities of the multiple-choice options; we now grade it using a separate model (Claude Sonnet 4). In our experiments, these changes did not significantly affect scores except in the case of Claude Sonnet 4.5, when evaluated without tools.

Claude Sonnet 4.6 scored 74.5% on MMMU-Pro with adaptive thinking, max effort, and without tools. With adaptive thinking, max effort, and access to an image cropping tool, Sonnet 4.6 achieved a score of 75.6% on MMMU-Pro. This is a significant improvement over Sonnet 4.5, which scored 67.5% and 68.0%, respectively. Claude Opus 4.6 scored 75.0% and 76.6% with the same settings.

<!-- p.36 -->

![](assets/figures/p036-1.png)

:::caption
**[Figure 2.17.2.A] MMMU-Pro scores.** Models are evaluated with adaptive thinking and max effort, with and without an image cropping tool. Scores are averaged over five runs. Shown with 95% CI. Previously published results (under “Old Format”) reflect minor prompting and grading differences in the evaluation harness.
:::

#### 2.17.3 CharXiv Reasoning

CharXiv Reasoning is a comprehensive chart understanding evaluation suite built from 2,323 real-world charts sourced from arXiv papers spanning eight major scientific disciplines.[^21] The benchmark tests whether models can synthesize visual information across complex scientific charts to answer questions requiring multi-step reasoning.

We evaluate the model on 1,000 questions from the validation split and average scores over five runs. Claude Sonnet 4.6 achieved a score of 72.4% on CharXiv Reasoning with adaptive thinking, max effort, and without tools. With adaptive thinking, max effort, and a simple image-cropping tool, Sonnet 4.6 achieved a score of 77.4%, outperforming Claude Opus 4.6. In the same settings, Opus 4.6 scored 68.7% and 77.4%, respectively.

<!-- p.37 -->

![](assets/figures/p037-1.png)

:::caption
**[Figure 2.17.3.A] CharXiv Reasoning scores.** Models are evaluated with adaptive thinking and max effort, with and without an image cropping tool. Scores are averaged over five runs. Shown with 95% CI.
:::

### 2.18 WebArena and WebArena-Verified

#### 2.18.1 WebArena

WebArena[^22] is a benchmark for autonomous web agents that evaluates the ability to complete realistic tasks across multiple self-hosted web applications including e-commerce, content management, and collaboration tools. Tasks require multi-step reasoning, navigation, and interaction with dynamic web interfaces.

We evaluated the Claude model family on WebArena using the Computer Use API with browser tools for screenshot and DOM based navigation and general purpose system prompts. We also use a single policy model. This contrasts with many top performing systems that use multi-agent architectures with website-specific prompts.

<!-- p.38 -->

<table><tbody>
<tr><th>Model</th><th>Score</th><th>Notes</th></tr>
<tr><td><b>Claude Sonnet 4.6</b></td><td>65.6%</td><td>Single policy model, general prompts</td></tr>
<tr><td><b>Claude Opus 4.6</b></td><td>68.0%</td><td>Single policy model, general prompts</td></tr>
<tr><td><b>Claude Opus 4.5</b></td><td>65.3%</td><td>Single policy model, general prompts</td></tr>
<tr><td><b>Claude Sonnet 4.5</b></td><td>58.5%</td><td>Single policy model, general prompts</td></tr>
<tr><td><b>Claude Haiku 4.5</b></td><td>53.1%</td><td>Single policy model, general prompts</td></tr>
<tr><td><b>WebTactix</b></td><td>74.3%</td><td>Multi-agent system</td></tr>
<tr><td><b>OAgent</b></td><td>71.6%</td><td>Multi-agent system</td></tr>
<tr><td><b>OpenAI CUA</b></td><td>58.1%</td><td>–</td></tr>
</tbody></table>

:::caption
**[Table 2.18.1.A] WebArena performance.** All scores use the official WebArena grader with the base model for the fuzzy_match subgrader changed from GPT-4 to Claude Sonnet 4.5 and a rewritten judge prompt. Reports Average@5 (average of 5 independent runs).
:::

Claude Sonnet 4.6 achieved near state-of-the-art performance among single agent systems on WebArena. Although Multi-agent systems achieved higher scores, those reflect the performance of custom agentic harnesses rather than single model evaluation and are not directly comparable due to those architectural differences.

#### 2.18.2 WebArena-Verified

WebArena-Verified[^23] is the verified release of the WebArena benchmark that re-audits every task, reference answer, and evaluator to eliminate brittle string matching and ambiguous success criteria. It also includes a hard subset which contains 258 problems in total. We use the official prompts and evaluator, and the same scaffolding we describe in 2.18.1 for evaluation. Claude Sonnet 4.6 showed state of the art performance, exceeding Claude Opus 4.6 on the full set.

<!-- p.39 -->

![](assets/figures/p039-1.png)

:::caption
**[Figure 2.18.2.A] Pass@1 results for Claude Sonnet 4.6 on WebArena-Verified** using the official prompt and grader. Reports Average@5 (average of 5 independent runs).
:::

<!-- p.40 -->

![](assets/figures/p040-1.png)

![](assets/figures/p040-2.png)

:::caption
**[Figure 2.18.2.B] Pass@k results for Claude Sonnet 4.6 on WebArena-Verified** using the official prompt and grader.
:::

<!-- p.41 -->

### 2.19 Multilingual performance

We evaluated Claude Sonnet 4.6 on two multilingual benchmarks—[Cohere Labs](https://cohere.com/research)’ [Global MMLU (GMMLU)](https://huggingface.co/datasets/CohereLabs/Global-MMLU) and [AI4Bharat](https://ai4bharat.iitm.ac.in/)’s [Multi-task Indic Language Understanding Benchmark (MILU)](https://huggingface.co/datasets/ai4bharat/MILU)—to assess the model’s performance across a wide range of languages. These evaluations complement the aggregate MMMLU score reported in Table 2.1.A by providing a more granular view of multilingual performance, particularly for low-resource languages where degradation from English-language performance is most pronounced.

GMMLU extends the standard MMLU evaluation across 42 languages spanning diverse language families and resource levels, from high-resource languages such as French and German to low-resource languages such as Yoruba, Igbo, and Chichewa. MILU focuses specifically on 10 Indic languages (Bengali, Gujarati, Hindi, Kannada, Malayalam, Marathi, Odia, Punjabi, Tamil, and Telugu) alongside English, testing culturally grounded knowledge comprehension across languages that collectively are spoken by over a billion people.

All models were evaluated with provider defaults using structured JSON output. Gemini 3 Pro and OpenAI models use reasoning by default (high and medium effort, respectively). Claude Sonnet 4.6 and Claude Opus 4.6 were configured with adaptive thinking at max effort, while Claude Sonnet 4.5, which doesn’t support adaptive thinking, was given a max thinking budget of 1,024 tokens.

#### 2.19.1 GMMLU results

<table><tbody>
<tr><th rowspan="3">Evaluation</th><th colspan="4">Claude family models</th><th colspan="2">Other models</th></tr>
<tr><th colspan="2">Claude Sonnet 4.6</th><th rowspan="2">Claude Sonnet 4.5</th><th rowspan="2">Claude Opus 4.6</th><th rowspan="2">Gemini 3 Pro</th><th rowspan="2">GPT-5.2 Pro</th></tr>
<tr><td></td><th><i>Gap to English</i></th></tr>
<tr><td><b>English</b></td><td>92.9%</td><td><i>0.0%</i></td><td>93.1%</td><td>93.9%</td><td>94.4%</td><td>93.1%</td></tr>
<tr><td><b>High-resource average</b></td><td>91.0%</td><td><i>-1.9%</i></td><td>91.1%</td><td>92.2%</td><td>92.9%</td><td>91.5%</td></tr>
<tr><td><b>Mid-resource average</b></td><td>90.2%</td><td><i>-2.7%</i></td><td>90.0%</td><td>91.6%</td><td>92.5%</td><td>90.9%</td></tr>
<tr><td><b>Low-resource average</b></td><td>83.8%</td><td><i>-9.1%</i></td><td>81.3%</td><td>85.5%</td><td>89.4%</td><td>87.2%</td></tr><!-- p.42 --><tr><td><b>Igbo</b></td><td>76.7%</td><td><i>-16.2%</i></td><td>77.9%</td><td>80.8%</td><td>88.1%</td><td>85.3%</td></tr>
<tr><td><b>Chichewa</b></td><td>78.8%</td><td><i>-14.2%</i></td><td>75.9%</td><td>81.3%</td><td>88.0%</td><td>85.5%</td></tr>
<tr><td><b>Yoruba</b></td><td>80.3%</td><td><i>-12.6%</i></td><td>73.2%</td><td>81.3%</td><td>86.2%</td><td>82.4%</td></tr>
<tr><td><b>Shona</b></td><td>82.2%</td><td><i>-10.7%</i></td><td>79.5%</td><td>85.3%</td><td>89.3%</td><td>87.4%</td></tr>
<tr><td><b>Somali</b></td><td>82.3%</td><td><i>-10.6%</i></td><td>78.5%</td><td>83.3%</td><td>90.0%</td><td>87.9%</td></tr>
<tr><td><b>Malagasy</b></td><td>83.9%</td><td><i>-9.0%</i></td><td>80.9%</td><td>86.4%</td><td>89.8%</td><td>88.2%</td></tr>
<tr><td><b>Hausa</b></td><td>84.1%</td><td><i>-8.8%</i></td><td>78.8%</td><td>85.0%</td><td>88.8%</td><td>86.7%</td></tr>
<tr><td><b>Amharic</b></td><td>86.7%</td><td><i>-6.2%</i></td><td>85.7%</td><td>88.2%</td><td>90.3%</td><td>87.9%</td></tr>
<tr><td><b>Kyrgyz</b></td><td>86.9%</td><td><i>-6.0%</i></td><td>84.2%</td><td>85.9%</td><td>88.3%</td><td>86.6%</td></tr>
<tr><td><b>Swahili</b></td><td>87.0%</td><td><i>-5.9%</i></td><td>84.3%</td><td>88.9%</td><td>90.6%</td><td>88.7%</td></tr>
<tr><td><b>Sinhala</b></td><td>88.1%</td><td><i>-4.8%</i></td><td>86.9%</td><td>89.5%</td><td>92.2%</td><td>90.0%</td></tr>
<tr><td><b>Nepali</b></td><td>89.1%</td><td><i>-3.8%</i></td><td>89.1%</td><td>89.8%</td><td>91.8%</td><td>90.3%</td></tr>
<tr><td><b>Overall average (all languages)</b></td><td>88.7%</td><td>-</td><td>87.9%</td><td>90.1%</td><td>91.8%</td><td>90.1%</td></tr>
<tr><td><b>Average gap to English</b></td><td>-</td><td>-4.4%</td><td>-5.4%</td><td>-3.9%</td><td>-2.7%</td><td>-3.1%</td></tr>
<tr><td><b>Worst gap to English</b></td><td>-</td><td>-16.2%</td><td>-19.9%</td><td>-13.2%</td><td>-8.2%</td><td>-10.7%</td></tr>
</tbody></table>

:::caption
**[Table 2.19.1.A] GMMLU results by resource tier.** English is shown as a baseline. High- and mid-resource tiers are reported as unweighted mean accuracy; low-resource languages are shown individually, ordered by Claude Sonnet 4.6 performance. Overall average includes English. Scores reflect accuracy on successfully parsed responses; a small fraction of API calls produced invalid outputs and were excluded. High-resource languages (15): French, German, Spanish, Portuguese, Russian, Chinese, Japanese, Arabic, Italian, Dutch, Korean, Polish, Turkish, Swedish, Czech. Mid-resource languages (14): Hindi, Vietnamese, Indonesian, Persian, Greek, Hebrew, Romanian, Ukrainian, Serbian, Filipino, Malay, Bengali, Lithuanian, Telugu.
:::

<!-- p.43 -->

#### 2.19.2 MILU results

<table><tbody>
<tr><th rowspan="3">Evaluation</th><th colspan="4">Claude family models</th><th colspan="2">Other models</th></tr>
<tr><th colspan="2">Claude Sonnet 4.6</th><th rowspan="2">Claude Sonnet 4.5</th><th rowspan="2">Claude Opus 4.6</th><th rowspan="2">Gemini 3 Pro</th><th rowspan="2">GPT-5.2 Pro</th></tr>
<tr><td></td><th><i>Gap to English</i></th></tr>
<tr><td><b>English</b></td><td>91.7%</td><td><i>0.0%</i></td><td>90.1%</td><td>92.1%</td><td>95.0%</td><td>91.7%</td></tr>
<tr><td><b>Bengali</b></td><td>90.9%</td><td><i>-0.8%</i></td><td>89.0%</td><td>90.7%</td><td>93.7%</td><td>90.2%</td></tr>
<tr><td><b>Gujarati</b></td><td>89.0%</td><td><i>-2.7%</i></td><td>87.0%</td><td>89.0%</td><td>92.7%</td><td>88.4%</td></tr>
<tr><td><b>Hindi</b></td><td>92.8%</td><td><i>+1.1%</i></td><td>91.0%</td><td>92.4%</td><td>96.3%</td><td>92.4%</td></tr>
<tr><td><b>Kannada</b></td><td>91.5%</td><td><i>-0.2%</i></td><td>89.3%</td><td>91.8%</td><td>94.4%</td><td>90.7%</td></tr>
<tr><td><b>Malayalam</b></td><td>87.0%</td><td><i>-4.7%</i></td><td>85.0%</td><td>87.6%</td><td>91.3%</td><td>86.6%</td></tr>
<tr><td><b>Marathi</b></td><td>89.2%</td><td><i>-2.5%</i></td><td>86.4%</td><td>89.1%</td><td>92.5%</td><td>88.5%</td></tr>
<tr><td><b>Odia</b></td><td>87.9%</td><td><i>-3.8%</i></td><td>85.8%</td><td>87.2%</td><td>91.8%</td><td>87.8%</td></tr>
<tr><td><b>Punjabi</b></td><td>87.2%</td><td><i>-4.5%</i></td><td>85.8%</td><td>87.3%</td><td>91.3%</td><td>87.3%</td></tr>
<tr><td><b>Tamil</b></td><td>88.8%</td><td><i>-2.9%</i></td><td>86.7%</td><td>89.2%</td><td>93.0%</td><td>88.7%</td></tr>
<tr><td><b>Telugu</b></td><td>89.3%</td><td><i>-2.4%</i></td><td>87.2%</td><td>89.6%</td><td>93.1%</td><td>88.7%</td></tr>
<tr><td><b>Average</b></td><td>89.6%</td><td><i>-</i></td><td>87.6%</td><td>89.6%</td><td>93.2%</td><td>89.2%</td></tr>
<tr><td><b>Average gap to English</b></td><td>-</td><td>-2.3%</td><td>-2.8%</td><td>-2.7%</td><td>-2.0%</td><td>-2.7%</td></tr>
<tr><td><b>Worst gap to English</b></td><td>-</td><td>-4.7%</td><td>-5.1%</td><td>-4.9%</td><td>-3.8%</td><td>-5.0%</td></tr>
</tbody></table>

:::caption
**[Table 2.19.2.A] MILU results by language.** Scores represent accuracy on the Multi-task Indic Language Understanding Benchmark across 10 Indic languages plus English. Higher is better. Scores reflect accuracy on successfully parsed responses; a small fraction of API calls produced invalid outputs and were excluded. “Gap to English” column shows the difference from Claude Sonnet 4.6’s English score; positive values indicate the model exceeded its English baseline on that language. “Average” row includes English in addition to the 10 Indic languages.
:::

<!-- p.44 -->

#### 2.19.3 Findings

On GMMLU, the average gap to English was -4.4% for Claude Sonnet 4.6 compared to -5.4% for Claude Sonnet 4.5, -3.9% for Claude Opus 4.6, -2.7% for Gemini 3 Pro, and -3.1% for GPT-5.2 Pro. Performance degradation is concentrated in low-resource African languages—Igbo, Chichewa, Yoruba, Shona, and Somali—a pattern consistent across Claude family models. We have an active research effort underway to improve Claude performance across low-resource languages.

On MILU, Claude Sonnet 4.6’s average English-to-Indic gap was -2.3%, an improvement over Claude Sonnet 4.5 (-2.8%) with gains in performance on all evaluated languages. This English-to-Indic gap is smaller than that of other models like Claude Opus 4.6 (-2.7%) and GPT-5.2 Pro (-2.7%), but larger than that of Gemini 3 Pro (-2.0%).

Finally, we observed that additional test-time compute improved performance on these benchmarks: on GMMLU, for example, Sonnet 4.6 scored ~7.0 percentage points higher with adaptive thinking + max effort compared to Sonnet 4.6 with thinking disabled. With this in mind, we measured median thinking token usage across all models on 100 GMMLU English questions and found that it varied significantly: Gemini 3 Pro used 1,078 tokens/question, Sonnet 4.5 used 437, Sonnet 4.6 used 246, Opus 4.6 used 191, and GPT-5.2 Pro used 127—indicating that models can achieve comparable accuracy at very different levels of test-time compute efficiency.

### 2.20 Agentic Search

#### 2.20.1 BrowseComp

##### 2.20.1.1 BrowseComp

[BrowseComp](https://arxiv.org/html/2504.12516v1) is described as “a simple yet challenging benchmark for measuring the ability for agents to browse the web”. It contains 1,266 questions that require the model to navigate the web with use of web search tools.

All reported BrowseComp scores in this section were obtained with thinking disabled, as we found that Claude Sonnet 4.6 performed better on this evaluation without adaptive thinking enabled.

Claude Sonnet 4.6 achieved 74.01% on BrowseComp, placing it above Claude Opus 4.5 and well ahead of the previous Sonnet model.

<!-- p.45 -->

![](assets/figures/p045-1.png)

:::caption
**[Figure 2.20.1.1.A] Claude Sonnet 4.6 achieves highly competitive performance on BrowseComp.** Claude models were run with web search, web fetch, programmatic tool calling, context compaction triggered at 50k tokens up to 10M total tokens, max reasoning effort and no thinking enabled.
:::

##### 2.20.1.2 Test-time compute scaling on BrowseComp

Running BrowseComp with context compaction allows the model to work beyond its context window limit. When using [context compaction](https://platform.claude.com/cookbook/tool-use-automatic-context-compaction), we track and limit the total number of tokens that the model can use before it is asked to submit an answer. The model is aware of this limit. This allows us to control the tradeoff between compute and performance by adjusting this limit on total tokens used.

Performance improves with test-time compute: Claude Sonnet 4.6 scored 64.69% when limited to 1M sampled tokens, 69.67% at 3M, and 74.01% at 10M.

##### 2.20.1.3 Multi-agent BrowseComp

The chosen architecture is an **orchestrator** using compaction with a 200k context window per subagent.

**How it works:** A top-level orchestrator agent coordinates the task by delegating work to subagents. The orchestrator itself has no direct tools; its only capability is spawning subagents. Each subagent does the actual research and reasoning.

<!-- p.46 -->

**Subagent toolset:**

- Web search
- Web fetch
- Programmatic tool calling (code execution & bash)

**Context management:**

- Subagents each get **200k context**
- Context compaction for the orchestrator agent kicks in at **50k tokens**, with a limit of 1M total tokens
- Effort is set to max, letting the model dynamically allocate thinking depth based on task complexity

With this configuration, Claude Sonnet 4.6 achieved 82.07% accuracy, edging out the top-performing single-agent configuration by 8.1 percentage points.

#### 2.20.2 Humanity’s Last Exam

[Humanity’s Last Exam](https://arxiv.org/abs/2501.14249) is described by its developers as “a multi-modal benchmark at the frontier of human knowledge.” It includes 2,500 questions.

For this evaluation, we tested Claude Sonnet 4.6 in two different configurations:

1. Reasoning-only without tools, and
2. Reasoning, web search, and web fetch with programmatic tool calling, code execution, context compaction that triggers every 50k tokens up to 3M tokens and adaptive thinking enabled.

We used Claude Sonnet 4.5 as our model grader.

To avoid result contamination in the variant that uses web search and web fetch, we use a blocklist for both the searcher and fetcher. We further use Claude Sonnet 4.5 to review all transcripts and flag those that appear to have potentially retrieved the answer from online sources that directly discuss Humanity’s Last Exam and some of its questions or answers. We manually reviewed all transcripts that Claude flagged and re-graded confirmed cases of such contamination as incorrect. The exact blocklist we used can be found in [Appendix 7.2](#72-blocklist-used-for-humanitys-last-exam).

<!-- p.47 -->

![](assets/figures/p047-1.png)

![](assets/figures/p047-2.png)

:::caption
**[Figure 2.20.2.A] Humanity’s Last Exam results across frontier models.** Models were evaluated in two configurations: reasoning-only without tools, and reasoning with web search, web fetch, code execution, and context compaction up to 3M tokens.
:::

#### 2.20.3 DeepSearchQA

[DeepSearchQA](https://www.arxiv.org/abs/2601.20975) is “a 900-prompt benchmark for evaluating agents on difficult multi-step information-seeking tasks across 17 different fields”. Its tasks require the model to conduct extensive searches to compile a list of exhaustive answer lists.

<!-- p.48 -->

Claude Sonnet 4.6 achieved state-of-the-art results on DeepSearchQA. Claude models were run with web search, web fetch, programmatic tool calling, context compaction triggering at 50k tokens up to 10M total tokens, max reasoning effort, and adaptive thinking enabled.

![](assets/figures/p048-1.png)

:::caption
**[Figure 2.20.3.A] F1 scores shown.** Gemini and GPT models were run by [Kaggle](https://www.kaggle.com/benchmarks/google/dsqa), an independent party. Claude models were run with programmatic search tools, context compaction, adaptive thinking, and max effort up to 10M total tokens.
:::

##### 2.20.3.1 DeepSearchQA with multi-agents

Similar to the multi-agent setup of BrowseComp, we also report the DeepSearchQA results with multi-agent setup, where the orchestrator agent does not have direct tools and can only delegate tasks to subagents who have the following settings.

Subagent settings:

- Web search
- Web fetch
- Programmatic tool calling
- Context management:
    - Subagent context is compacted whenever it reaches 50k tokens in length.
    - The subagent is allowed to continue until it has used a maximum of 3M tokens.

Orchestrator settings:

<!-- p.49 -->

- Same context management as subagents
    - The context is compacted whenever it reaches 50k tokens in length.
    - The agent is allowed to continue until it has used a maximum of 3M tokens.

For both the orchestrator and subagents, we run with max reasoning effort.

Under this setup, we achieved an F1 score of 91.1%, a 1.9 pp improvement over the best single-agent configuration (89.2%, shown in Fig. 2.22.3.A above).

### 2.21 Healthcare and life sciences capabilities

#### 2.21.1 Life sciences capabilities

Our life science capabilities evaluations measure areas including computational biology, structural biology, organic chemistry, and phylogenetics. These evaluations, developed internally by domain experts, focus on the capabilities that drive beneficial applications in basic research and drug development, complementing the CBRN risk assessments in Section 8.2 which focus on misuse potential. Although these evaluations are not publicly released, we briefly describe each below. For all tasks, Claude has access to a bash tool for code execution and package managers for installing needed libraries, and is evaluated without extended thinking enabled.

**Computational Biology, BioPipelineBench:**

Assesses ability to execute bioinformatics workflows spanning areas like targeted and long-read sequence analysis, metagenome assembly, and chromatin profiling. Claude Sonnet 4.6 achieved a score of 52.1%, nearly equivalent to Claude Opus 4.6 at 53.1% and representing a significant improvement over Claude Sonnet 4.5 at 19.3%.

**Computational Biology, BioMysteryBench:**

Assesses ability to solve difficult, analytical challenges that require interleaving computational analysis with biological reasoning. Given unprocessed datasets, the model must answer questions such as identifying a knocked-out gene from transcriptomic data or determining what virus infected a sample. Claude Sonnet 4.6 achieved a score of 50.4%, a significant improvement over Claude Sonnet 4.5 at 34.7%. Claude Opus 4.6 achieved a score of 61.5%.

**Structural Biology:**

Assesses ability to understand the relationship between biomolecular structure and function. Given only structural data and basic tools, the model must answer questions about a biomolecule’s function. We evaluate in two formats: a multiple-choice variant with<!-- p.50 --> many distractor options, and an open-ended variant. On the multiple-choice variant, Claude Sonnet 4.6 achieved 85.3%, compared to Claude Opus 4.6 at 88.3% and Claude Sonnet 4.5 at 70.9%. On the open-ended variant, Sonnet 4.6 scored 24.7%, compared to Opus 4.6 at 28.4% and Sonnet 4.5 at 17.9%.

**Organic Chemistry:**

Assesses fundamental chemistry skills spanning tasks like predicting molecular structures from spectroscopy data, designing multi-step synthetic routes, predicting reaction products, and converting between IUPAC names, SMILES notation, and chemical structure images. Claude Sonnet 4.6 achieved a score of 48.4%, approaching Claude Opus 4.6 at 53.9% and a significant improvement over Claude Sonnet 4.5 at 31.2%.

**Phylogenetics:**

Assesses ability to analyze and interpret phylogenetic data representing evolutionary relationships, testing both quantitative reasoning about tree structure and visual interpretation of tree diagrams. Claude Sonnet 4.6 achieved a score of 49.1%, compared to Claude Opus 4.6 at 61.3% and a significant improvement over Claude Sonnet 4.5 at 33.8%.

<!-- p.51 -->

![](assets/figures/p051-1.png)

:::caption
**[Figure 2.21.1.A] Evaluation results for life sciences.** Claude Sonnet 4.6 shows consistent improvements across a range of life science tasks when compared to Claude Sonnet 4.5, with particularly significant increases in computational biology capabilities.
:::

#### 2.21.2 MedCalc-Bench Verified

[MedCalc-Bench](https://arxiv.org/abs/2406.12036), published at NeurIPS 2024, evaluates an LLM’s ability to perform quantitative medical calculations from clinical patient notes. Given a de-identified patient note and a calculator-specific question covering 55 medical calculators from MDCalc, the model must extract relevant clinical values and compute the correct numerical result. This variant uses the code-augmented methodology from the original paper and the authors’<!-- p.52 --> latest verified dataset, where the model is placed in a multi-turn agentic loop with access to a Python REPL tool and instructions to write and execute Python code for computations.

![](assets/figures/p052-1.png)

:::caption
**[Figure 2.21.2.A] All scores reported as accuracy (percentage of correctly computed medical calculations) averaged over 5 runs.** Claude Sonnet 4.5 and Claude Opus 4.5 were evaluated with a 64K thinking token budget. Claude Opus 4.6 and Claude Sonnet 4.6 were evaluated using adaptive thinking and max effort. The best score is bolded.
:::

Claude Sonnet 4.6 achieved 86.24% accuracy, slightly outperforming Claude Opus 4.6 (85.24%), while both 4.6 models demonstrated improvements in patient note interpretation and medical calculation accuracy compared to our previous 4.5 models.
[^2]: SWE-bench results are averaged over 25 trials.

[^3]: We report the max effort score in this table; with high effort, Claude Opus 4.6 achieves a score of 62.7% (on MCP-Atlas) and 69.2% (on ARC-AGI-2).

[^4]: We report the max effort score in this table; with high effort, Claude Sonnet 4.6 achieves a score of 60.42%.

[^5]: Xu, J., et al. (2025). OpenRCA: Can large language models locate the root cause of software failures? ICLR 2025. [https://openreview.net/forum?id=M4qNIzQYpd](https://openreview.net/forum?id=M4qNIzQYpd)

[^6]: Patwardhan, T., Dias, R., et al. (2025). GDPval: Evaluating AI model performance on real-world economically valuable tasks. arXiv:2510.04374. [https://arxiv.org/abs/2510.04374](https://arxiv.org/abs/2510.04374)

[^7]: Rein, D., Hou, B. L., et al. (2023). GPQA: A graduate-level Google-proof Q&A benchmark. arXiv:2311.12022. [https://arxiv.org/abs/2311.12022](https://arxiv.org/abs/2311.12022)

[^8]: Based on the public leaderboard from Vals AI, GPT-5.2 is currently OpenAI’s highest-performing model on the Finance Agent benchmark.

[^9]: Backlund, A., & Petersson, L. (2025). Vending-Bench: A benchmark for long-term coherence of autonomous agents. arXiv:2502.15840. [https://arxiv.org/abs/2502.15840](https://arxiv.org/abs/2502.15840)

[^10]: Wang, Z., et al. (2025). CyberGym: Evaluating AI agents’ cybersecurity capabilities with real-world vulnerabilities at scale. arXiv:2506.02548. [https://arxiv.org/abs/2506.02548](https://arxiv.org/abs/2506.02548)

[^11]: OpenAI MRCR v2 scores for external models are from 3rd party evaluation scores from [https://contextarena.ai](https://contextarena.ai/), with exceptions noted in footnotes. Scores for GraphWalks 256k subset of 1M variant results are from our internal evaluation using the model’s respective API.

[^12]: 64k extended thinking.

[^13]: Self-reported in [Introducing GPT-5.2](https://openai.com/index/introducing-gpt-5-2/).

[^14]: Max effort with adaptive thinking enabled.

[^15]: This result is not reproducible via the public API, as some problems exceed its 1M token limit. Performance on the <1M token subset is 71.3 (64k, 54 problems) and 77.8 (max, 29 problems).

[^16]: This result is not reproducible via the public API, as half the problems exceed its 1M token limit. We also report on the <1M token subset (see the corresponding 256K subset row).

[^17]: Filtered to a subset of problems that’s reproducible under the 1M token limit for the API. For GraphWalks 1M this effectively chooses problems with 256k lengths.

[^18]: Vodrahalli, K. et al. (2024). Michelangelo: Long context evaluations beyond haystacks via latent structure queries. arXiv:2409.12640. [https://arxiv.org/abs/2409.12640](https://arxiv.org/abs/2409.12640)

[^19]: Laurent, J. M., et al. (2024). LAB-Bench: Measuring capabilities of language models for biology research. arXiv:2407.10362. [https://arxiv.org/abs/2407.10362](https://arxiv.org/abs/2407.10362)

[^20]: Yue, X., et al. (2024). MMMU-Pro: A more robust multi-discipline multimodal understanding benchmark. arXiv:2409.02813. [https://arxiv.org/abs/2409.02813](https://arxiv.org/abs/2409.02813)

[^21]: Wang, Z., et al. (2024). CharXiv: Charting gaps in realistic chart understanding in multimodal LLMs. arXiv:2406.18521. [https://arxiv.org/abs/2406.18521](https://arxiv.org/abs/2406.18521)

[^22]: Zhou, S., et al. (2023). WebArena: A realistic web environment for building autonomous agents. arXiv:2307.13854. [https://arxiv.org/abs/2307.13854](https://arxiv.org/abs/2307.13854)

[^23]: Thakkar, M., Chapados, N., & Pal, C. (2025). WebArena Verified: Reliable evaluation for web agents. Workshop on Scaling Environments for Agents. [https://openreview.net/pdf?id=94tlGxmqkN](https://openreview.net/pdf?id=94tlGxmqkN)

