<!-- source: source.pdf pages 194-215 -->

<!-- p.194 -->

## 8 Capabilities

### 8.1 Evaluation summary

<table><tbody>
<tr><th colspan="2" rowspan="2">Evaluation</th><th colspan="2">Claude family models</th><th colspan="2">Other models</th></tr>
<tr><th>Claude Opus 4.8</th><th>Claude Opus 4.7</th><th>GPT-5.5</th><th>Gemini 3.1 Pro</th></tr>
<tr><th colspan="2">SWE-bench Verified</th><td><b>88.6</b></td><td>87.6</td><td>-</td><td>80.6</td></tr>
<tr><th colspan="2">SWE-bench Pro</th><td><b>69.2</b></td><td>64.3</td><td>58.6</td><td>54.2</td></tr>
<tr><th colspan="2">SWE-bench Multilingual</th><td><b>84.4</b></td><td>80.5</td><td>-</td><td>-</td></tr>
<tr><th colspan="2">SWE-bench Multimodal</th><td><b>38.4</b></td><td>34.5</td><td>-</td><td>-</td></tr>
<tr><th colspan="2">BrowseComp<sup>[^27]</sup></th><td>84.3<br><small>(single-agent)</small><br>88.5 <small>(multi-agent)</small></td><td>79.8</td><td>84.4</td><td><b>85.9</b></td></tr>
<tr><th colspan="2">Terminal-Bench 2.1</th><td>74.6</td><td>66.1</td><td><b>78.2</b></td><td>70.3</td></tr>
<tr><th rowspan="2">Humanity’s Last Exam</th><td><i><b>No tools</b></i></td><td><b>49.8</b></td><td>46.9</td><td>41.4</td><td>44.4</td></tr>
<tr><td><i><b>With tools</b></i></td><td><b>57.9</b></td><td>54.7</td><td>52.2</td><td>51.4</td></tr>
<tr><th rowspan="2">ChartQAPro</th><td><i><b>No tools</b></i></td><td><b>69.4</b></td><td>67.6</td><td>-</td><td>-</td></tr>
<tr><td><i><b>With tools</b></i></td><td><b>72.3</b></td><td>69.8</td><td>-</td><td>-</td></tr>
<tr><th colspan="2">OSWorld-Verified<sup>[^28]</sup></th><td><b>83.4</b></td><td>82.8</td><td>78.7</td><td>76.2<br>(3.5 Flash: 78.4)</td></tr>
<tr><th colspan="2">GPQA Diamond</th><td>93.6</td><td>94.2</td><td>-</td><td><b>94.3</b></td></tr>
<tr><th>ScreenSpot-Pro</th><td><i><b>No tools</b></i></td><td><b>82.3</b></td><td>79.5</td><td>-</td><td>-</td></tr><!-- p.195 --><tr><td><b>ScreenSpot-Pro</b></td><td><i><b>With tools</b></i></td><td><b>87.9</b></td><td>87.6</td><td>-</td><td>-</td></tr>
<tr><td colspan="2"><b>Finance Agent v2</b></td><td>53.9</td><td>51.5</td><td>51.8</td><td>43.0<br>(3.5 Flash: <b>57.9</b>)</td></tr>
<tr><td colspan="2"><b>GDPval-AA</b></td><td><b>1890</b></td><td>1753</td><td>1769</td><td>1314</td></tr>
<tr><td colspan="2"><b>MCP-Atlas</b></td><td>82.2</td><td>79.1</td><td>75.3</td><td>78.2<br>(Gemini 3.5 Flash: <b>83.6</b>)</td></tr>
<tr><td colspan="2"><b>Automation Bench</b></td><td><b>15.5</b></td><td>9.9</td><td>12.9</td><td>9.6<br>(3.5 Flash: 14.5)</td></tr>
<tr><td colspan="2"><b>GraphWalks BFS</b> <i><b>256K</b></i></td><td><b>85.9</b></td><td>76.9</td><td>73.7</td><td><b>-</b></td></tr>
<tr><td colspan="2"><b>GraphWalks Parents</b> <i><b>256K</b></i></td><td><b>99.3</b></td><td>93.6</td><td>90.1</td><td>-</td></tr>
</tbody></table>

:::caption
**[Table 8.1.A] Capability evaluation summary.** Unless otherwise noted, all Claude Opus 4.8 results use the following standard configuration: adaptive thinking at max effort, default sampling settings (temperature, top_p), averaged over 5 trials. Context window sizes are evaluation-dependent and do not exceed 1M tokens. The best score in each row is **bolded**. Competitor figures are drawn from the respective developers’ published system cards or benchmark leaderboards. See the [Claude Opus 4.7 System Card](https://cdn.sanity.io/files/4zrzovbb/website/037f06850df7fbe871e206dad004c3db5fd50340.pdf) for evaluation details of earlier Claude models.
:::

### 8.2 SWE-bench Verified, Pro, Multilingual, and Multimodal

SWE-bench (Software Engineering Bench) tests AI models on real-world software engineering tasks. We report four variants, where the score is the average over 5 trials:

- SWE-bench **Verified**[^29] is a 500-problem subset, each verified by human engineers as solvable. Opus 4.8 achieves 88.6%.
- SWE-bench **Pro**[^30] is a harder variant: problems drawn from actively-maintained repositories with larger, multi-file diffs and no public ground-truth leakage. Opus 4.8 achieves 69.2%.
- SWE-bench **Multilingual** extends the format to 300 problems across 9 programming languages. Opus 4.8 achieves 84.4%.
- <!-- p.196 -->SWE-bench **Multimodal**[^31] adds visual context (screenshots, design mockups) to the issue descriptions. Opus 4.8 achieves 38.4% (evaluated on an internal harness; Section 9.3 of the [Claude Opus 4.7 System Card](https://cdn.sanity.io/files/4zrzovbb/website/037f06850df7fbe871e206dad004c3db5fd50340.pdf)).

All SWE-bench variants use the standard configuration, with thinking blocks included in the sampling results. For our memorization screening, see Section 6.2.1 in the [Mythos Preview System Card](https://www-cdn.anthropic.com/08ab9158070959f88f296514c21b7facce6f52bc.pdf).

![](assets/figures/p196-1.png)

:::caption
**[Figure 8.2.A] SWE-Bench Pro** pass rate across reasoning effort levels with mean output tokens per task on a log scale. Opus 4.8 reaches its peak pass rate at extra-high effort, with maximum effort performing comparably. At minimum effort, Opus 4.8 matches the peak performance of Opus 4.7 at maximum effort.
:::

### 8.3 Terminal-Bench 2.1

Terminal-Bench 2.1[^32] tests AI models on real-world tasks in terminal and command-line environments. The third-party evaluation framework Harbor runs it on the Daytona cloud provider, using the official integration. On Harbor’s leaderboard, using the Terminus-2 harness, Opus 4.8 achieved 74.6% mean reward, averaged over 5 attempts for each one of the 89 unique tasks (for a total of 445 trials) compared to Opus 4.7’s score of 66.1%. We<!-- p.197 --> configured Opus 4.8 to run with high effort. Terminal-Bench is sensitive to inference latency: fixed wall-clock timeouts mean a slower-decoding endpoint completes fewer episodes per task.

### 8.4 FrontierSWE

FrontierSWE[^33] is an open-ended benchmark of 17 ultra-long-horizon engineering problems spanning performance engineering, large-scale implementation, and ML research—e.g., optimizing a production compiler, designing new training optimizers, and building a PostgreSQL-compatible server backed by SQLite.

Agents are given 20 hours per task; because the tasks are too large for binary grading, each is scored continuously on metrics like speedup or functional coverage, with models ranked by mean@5 and best@5 across five trials.

Claude Opus 4.8 ranks #1 on both mean@5 (avg rank 2.74) and best@5 (avg rank 2.26) on the FrontierSWE leaderboard (all models at xhigh reasoning effort), improving on GPT-5.5 (#2 3.06/3.41 and Opus 4.7 (#3 on both; 4.15 / 3.68). Proximal’s analysis of earlier Opus models found they pursued more ambitious solutions than other frontier agents, producing the strongest peak results at the cost of run-to-run variance; Opus 4.8 retains that ceiling while also leading on consistency.

### 8.5 ProgramBench

ProgramBench[^34] is an agentic benchmark of 200 program-reconstruction tasks. Given only a binary compiled from an open-source project and that project’s documentation, the agent must rebuild a codebase that reproduces the original program’s behavior without internet access or decompilation tools. Tasks range from small terminal utilities (jq, ripgrep) to large systems (FFmpeg, SQLite, the PHP compiler). Submissions are graded against execution-based behavioral tests—248,000+ across the benchmark, generated via agent-driven fuzzing.

We exclude 34 tasks for which the reference binary itself scores below 0.9 on the hidden test suite (indicating test flakiness), leaving 166 tasks. We report hidden test pass rate<!-- p.198 --> across 1–5 episodes, each with a context budget of up to 1M tokens. On this set, Claude Opus 4.8 scores 79–88%[^35], compared to 71–84% for Claude Opus 4.7.

![](assets/figures/p198-1.png)

:::caption
**[Figure 8.5.A]** ProgramBench hidden test pass rate scales with the context budget allotted to the model (1–5 episodes of up to 1M tokens each).
:::

### 8.6 GPQA Diamond

The Graduate-Level Google-Proof Q&A benchmark (GPQA)[^36] is a set of challenging multiple-choice science questions. We use the 198-question Diamond subset—questions that domain experts answer correctly but most non-experts do not. Opus 4.8 achieved 93.6% on GPQA Diamond, averaged over 25 trials.

### 8.7 USAMO 2026

The USA Mathematical Olympiad (USAMO) is a six-problem, two-day proof-based competition for high school students. It is the next step of the math olympiad track in the US after the AIME, which was a popular AI benchmark last year but is now saturated. The<!-- p.199 --> 2026 USAMO took place on March 21–22, 2026, after almost all of Opus 4.8training data was collected, and we are confident that there was no contamination.

Because USAMO solutions are proofs rather than short answers, grading can be challenging and subjective. We follow the MathArena[^37] grading methodology, where each proof is rewritten by a neutral model (Gemini 3.1 Pro) and judged by a panel of 3 frontier models (we used Gemini 3.1 Pro, Claude Opus 4.6, and Claude Mythos Preview) according to defined rubrics. The final score is the minimum given by any judge.

Opus 4.8 scored 96.7%, averaging over 10 attempts per problem. We used high effort in the batch API with a 300k token limit; higher effort sometimes exceeded the API’s token limit. Under similar settings, Opus 4.7 scored 69.3%.

### 8.8 ArxivMath

ArXivMath is a final-answer benchmark of research-level mathematics maintained by MathArena. Problems are extracted monthly from recent arXiv paper abstracts, then filtered through automated and manual checks to ensure they are self-contained, non-trivial, and verifiable. Because problems reflect results from active research, the benchmark is harder than competition math, though final-answer accuracy remains a narrow proxy for actual research ability.

We evaluate using the March and April 2026 releases (71 problems total), chosen to avoid contamination with Opus 4.8’s training data. Opus 4.8 scored 71.82% with extended thinking—effectively tied with GPT-5.5 (xhigh) at 71.48% and ahead of Gemini 3.1 Pro Preview at 64.79%[^38].

<!-- p.200 -->

### 8.9 Long context: GraphWalks

<table><tbody>
<tr><th>Evaluation<br>(F1 Score)</th><th>Claude Opus 4.8</th><th>Claude Opus 4.7</th><th>Claude Opus 4.6</th><th>GPT-5.5</th></tr>
<tr><td><b>GraphWalks BFS 256K subset</b></td><td><b>85.9</b></td><td>76.9</td><td>61.1</td><td>73.7</td></tr>
<tr><td><b>GraphWalks BFS 1M subset</b></td><td><b>68.1</b></td><td>40.3</td><td>16.3</td><td>45.4</td></tr>
<tr><td><b>GraphWalks Parents 256k subset</b></td><td><b>99.3</b></td><td>93.6</td><td>95.4</td><td>90.1</td></tr>
<tr><td><b>GraphWalks Parents 1M subset</b></td><td><b>83.3</b></td><td>56.6</td><td>48.6</td><td>58.5</td></tr>
</tbody></table>

:::caption
**[Table 8.9.A] F1 scores for Claude family model results are an average over 5 trials with default sampling settings.** GPT-5.5 was evaluated using xhigh thinking as reported in [https://openai.com/index/introducing-gpt-5-5/](https://openai.com/index/introducing-gpt-5-5/). The best score for each evaluation is **bolded**.
:::

GraphWalks[^39] is a multi-hop long-context reasoning benchmark: the context window is filled with a directed graph of hexadecimal-hash nodes, and the model must perform a breadth-first search (BFS) or identify parent nodes from a random starting node.

Claude Opus 4.8 scored 85.9% on the BFS 256K subset and 99.3% on the parents 256k subset, averaged over 5 trials. On the same subset, Opus 4.7 scored 76.9% on BFS and 93.6% on parents. Compared to prior Claude system cards, we are separating out the 256K context subset and 1M context subset. 1M context subset results are not reproducible via the public API, as the problems exceed its 1M token limit. Claude Opus 4.8 scored 68.1% on the BFS 1M subset and 83.3% on the parents 1M subset, averaged over 5 trials.

As with prior Claude models, our scoring corrects an ambiguity in the published F1 metric (empty ground-truth sets score 1.0 on an empty prediction rather than 0) and clarifies the BFS prompt to request nodes at exactly depth N rather than up to depth N. See the [Claude Opus 4.6 System Card](https://www.anthropic.com/claude-opus-4-6-system-card) for detail.

<!-- p.201 -->

![](assets/figures/p201-1.png)

:::caption
**[Figure 8.9.B] Claude Opus 4.8 on long context reasoning measured by GraphWalks BFS scores**
:::

![](assets/figures/p201-2.png)

:::caption
**[Figure 8.9.C] Claude Opus 4.8 on long context reasoning measured by GraphWalks Parents scores**
:::

<!-- p.202 -->

### 8.10 Agentic search

#### 8.10.1 Humanity’s Last Exam

Humanity’s Last Exam (HLE)[^40] is a multi-modal benchmark at the frontier of human knowledge, comprising 2,500 questions. Opus 4.8 scored 49.8% without tools and 57.9% with tools at max reasoning effort.

We tested Opus 4.8 in two configurations: (1) reasoning-only without tools, and (2) with web search, web fetch, programmatic tool calling, and code execution. In all runs, thinking was set to auto and the total tokens used across contexts was capped at 1M. Context compaction was not used for these results. Claude Opus 4.6 served as the model grader. “No tools” results are not reproducible via the Public API as some problems exceed its 1 hour sampling limit.

To guard against result contamination in the tools variant, we blocklist known HLE-discussing sources for both the searcher and fetcher (see Appendix 8.2). We also use Claude Opus 4.6 to review all transcripts and flag any that appear to have retrieved answers from HLE-specific sources; confirmed cases are re-graded as incorrect.

![](assets/figures/p202-1.png)

<!-- p.203 -->

:::caption
**[Figure 8.10.1.A] HLE accuracy scores**. Gemini and GPT model scores are taken from published results.
:::

![](assets/figures/p203-1.png)

:::caption
**[Figure 8.10.1.B] HLE scores at varying reasoning effort levels**. Each datapoint represents a single run per model up to 1M total tokens used at various effort levels.
:::

#### 8.10.2 BrowseComp

BrowseComp[^41] tests an agent’s ability to find hard-to-locate information on the open web. We ran Claude Opus 4.8 with web search, web fetch, programmatic tool calling, and code execution. Opus 4.8 scored 84.3% using adaptive thinking at maximum effort with a 10M-token limit. To extend beyond the 1M-token context window, we used context compaction, triggered at 200k tokens.

Results for past models differ from those reported in previous system cards. This is because we made the following changes to the harness and reran the benchmark to ensure the results are comparable and more reliable:

- Improved the evaluation blocklist to avoid contamination (see Appendix 9.3);
- All data points now use context compaction, triggered at 200k tokens; and
- All data points now use adaptive thinking.

<!-- p.204 -->

Claude Opus 4.8 improves on Claude Opus 4.6 and 4.7 in test-time compute scaling while keeping similar token efficiency. Claude Mythos Preview remains the most performant and token-efficient model on this benchmark, but Opus 4.8 has partially closed the gap.

![](assets/figures/p204-1.png)

:::caption
**[Figure 8.10.2.A] BrowseComp accuracy generally scales as we increase the number of total tokens** the model is allowed to use, with the help of context compaction.
:::

<!-- p.205 -->

#### 8.10.3 DeepSearchQA

DeepSearchQA[^42] is “a 900-prompt benchmark for evaluating agents on difficult multi-step information-seeking tasks across 17 different fields”. Its tasks require the model to conduct extensive searches to compile a list of exhaustive answers.

Claude models were run with web search, web fetch, programmatic tool calling, max reasoning effort, and adaptive thinking enabled. We used a 1M token budget and did not use context compaction (as we did in previous system cards).

![](assets/figures/p205-1.png)

:::caption
**[Figure 8.10.3.A] DeepSearchQA F1 scores**.
:::

<!-- p.206 -->

<table><tbody>
<tr><th>Model</th><th>F1</th><th>Fully Correct</th><th>Fully Incorrect</th><th>Correct w/ Excessive Answers</th></tr>
<tr><td><b>Claude Mythos Preview</b></td><td>94.4%<br>±1.3%</td><td>86.9%<br>±2.2%</td><td>3.1%<br>±1.1%</td><td>4.7%<br>±1.4%</td></tr>
<tr><td><b>Claude Opus 4.6</b></td><td>88.7%<br>±1.8%</td><td>77.3%<br>±2.7%</td><td>6.8%<br>±1.6%</td><td>5.7%<br>±1.5%</td></tr>
<tr><td><b>Claude Opus 4.7</b></td><td>89.4%<br>±1.8%</td><td>79.8%<br>±2.6%</td><td>6.6%<br>±1.6%</td><td>3.6%<br>±1.2%</td></tr>
<tr><td><b>Claude Opus 4.8</b></td><td>93.1%<br>±1.4%</td><td>84.8%<br>±2.4%</td><td>3.9%<br>±1.3%</td><td>4.3%<br>±1.3%</td></tr>
</tbody></table>

:::caption
**[Table 8.10.3.B] DeepSearchQA results for Claude models, broken down by outcome category.**
:::

**Reasoning effort**

We ran DeepSearchQA against all reasoning effort levels available for Claude Opus 4.6, Opus 4.8 and Mythos Preview. We used a 1M token budget and did not use context compaction for these runs, which is why we are reporting slightly lower scores for older models compared to those reported in previous system cards.

![](assets/figures/p206-1.png)

:::caption
**[Figure 8.10.3.B] DeepSearchQA F1 scores at varying reasoning effort levels**.
:::

<!-- p.207 -->

#### 8.10.4 DRACO

Deep Research Accuracy, Completeness, and Objectivity (DRACO[^43]) is a deep research benchmark from Perplexity that aims to evaluate how well models perform at the type of complex research questions that real users would ask. DRACO consists of 100 curated tasks derived from real user queries across a variety of domains. The questions are graded using expert written rubrics that cover four categories: factual accuracy, breadth and depth of analysis, presentation quality, and citation quality.

We evaluated Claude models with web search, web fetch, programmatic tool calling, and code execution. Opus 4.8 scored 80.4% with adaptive thinking at max effort and a 1M token limit. We used context compaction (triggered at 200k tokens).

**Grading methodology**

The original DRACO paper uses Gemini-3-Pro as the primary judge model, which is no longer available. For our evaluations, we use Opus 4.6 as the LLM judge to grade responses against the per-task rubrics using the same binary MET/UNMET verdicts aggregated into a normalized score per the paper’s §4.2 formula. We follow the paper’s protocol of 5 independent grading runs per response and report the mean. Our judge prompt is taken from the paper’s Appendix C.2. The paper’s Appendix A shows judge choice can shift absolute scores by 10–25 points while preserving system ordering, so our scores are not directly comparable to the paper’s headline numbers.

Aside from the change in the judge model, our only other difference from the original paper is that we instruct the model to enclose its final report in `<result>` tags and grade only that span, rather than grading the full agent transcript; this isolates the deliverable from intermediate tool output.

<!-- p.208 -->

![](assets/figures/p208-1.png)

:::caption
**[Figure 8.10.4.A] DRACO normalized scores**. These represent a single run per model being evaluated, where each model’s score is an average over five grading runs against Opus 4.6 as a judge model.
:::

![](assets/figures/p208-2.png)

:::caption
**[Figure 8.10.4.B] DRACO normalized scores**. These represent a single run per model being evaluated, where each model’s score is an average over five grading runs against Opus 4.6 as a judge model.
:::

**Test-time compute scaling**

We ran DRACO at various effort levels to compare how Opus 4.8 performs relative to previous Opus models and found that it is a strict improvement over Opus 4.7 at max effort level.

<!-- p.209 -->

![](assets/figures/p209-1.png)

:::caption
**[Figure 8.10.4.C] DRACO test-time compute scaling.** These represent a single run per model being evaluated, where each model’s score is an average over five grading runs against Opus 4.6 as a judge model.
:::

### 8.11 Multi-Agent

We evaluated Claude Opus 4.8 in a variety of multi-agent configurations. In these setups, several instances of the model collaborate on a single task. Below, we highlight our results across two benchmarks: BrowseComp ([§8.11.1](#8111-multi-agent-browsecomp)) and ProgramBench ([§8.11.2](#8112-multi-agent-programbench)), and describe the harnesses we tested ([§8.11.3](#8113-multi-agent-harnesses)) and the measurement methodology ([§8.11.4](#8114-evaluation-methodology)).

#### 8.11.1 Multi-Agent BrowseComp

BrowseComp is a search evaluation targeting hard-to-find facts. Figure 8.11.1.A and Figure 8.11.1.B present multi-agent BrowseComp results alongside single-agent ones.

<!-- p.210 -->

![](assets/figures/p210-1.png)

:::caption
**[Figure 8.11.1.A**] **Accuracy vs. latency for BrowseComp** on both single-agent and multi-agent configurations
:::

**Multi-agent harnesses achieved the highest scores**. The *Orchestrator with Blocking Subagents* reached our highest score of 88.5%. Notably, the five-agent team (85.4%) also exceeded the single-agent baseline (84.3%), demonstrating that multi-agent configurations can productively absorb additional token budget by distributing work across agents.

**The fixed-agent team harness substantially reduced latency**. The five-agent team, operating under a 5M-token total limit (1M token limit per agent), scored higher than a single agent with a 10M-token limit (85.4% vs. 84.3%), using just 20% of the latency. This Pareto dominance reflects the harness’s high degree of parallelism. Among the multi-agent harnesses, the fixed-agents team and the async subagents substantially reduced the long-pole in the blocking subagents, and resulted in significant latency reduction.

**Multi-agent harnesses offer a tradeoff between latency and token usage**. It is worth noting that the latency improvement is at the cost of higher token usage than single-agent counterparts. Figure 8.11.1.B illustrates the higher token usage by the multi-agent harnesses and implies the token-latency tradeoff: when latency matters, a fixed-agents team can reach the same score faster, but will be at the cost of higher token consumption.

<!-- p.211 -->

![](assets/figures/p211-1.png)

:::caption
**[Figure 8.11.1.B**] **Accuracy vs. token for BrowseComp** on both single-agent and multi-agent configurations.
:::

To further explore the latency improvements, we sorted the aggregate latency gain reported above into per-problem speedups ranked by problem difficulty in Figure 8.11.1.C. We use the average pass rate of prior Claude model runs (a total of 10 variants across 4 model families, excluding Claude Opus 4.8) as a difficulty proxy, and find that speedup is strongly correlated with difficulty. On the easiest problems with 100% pass rate, the *five-agent team* delivered no speedup, likely because coordination overhead roughly offset the gains from parallelism. On the hard tail where the pass rate is below 0.5, the median speedup is around 3×. **The aggregate latency improvement is therefore driven by the hard tail**. The problems with the highest latency dominate average latency, and those are precisely the problems on which multi-agent strategies help the most.

<!-- p.212 -->

![](assets/figures/p212-1.png)

:::caption
**[Figure 8.11.1.C] Per-problem speedup of the five-agent team over the per-problem empirical pass rate on the full set of 1266 BrowseComp problems.** The x-axis is per-problem pass rate from prior Claude model runs (a total of 10 variants across 4 model families, excluding Claude Opus 4.8), used as a proxy for task difficulty. The y-axis is Opus 4.8 multi-agent speedup (single-agent latency / five-agent-team latency), one point per problem, colored by whether the single-agent and five-agents team answered correctly or incorrectly. The solid line is the geometric mean of the multi-agent speedup at every pass rate when the five-agent team gets the task correct. The symbols are jittered for better visualization.
:::

#### 8.11.2 Multi-Agent ProgramBench

ProgramBench[^44] is a benchmark of 200 real open-source programs, in which the agent is given only a compiled reference binary and its documentation, and must architect and implement a working clone from scratch in any language that it chooses. Single agent results were presented in Section 8.5 and we present the multi-agent ProgramBench results in this section.

<!-- p.213 -->

We evaluated both the fixed-agent team and async-subagent harnesses on ProgramBench and compared them against a single-agent baseline. As outlined in Section 8.5 we exclude the 34 tasks where the reference binary scores below 0.9 on the hidden test suite, leaving 166 “golden” tasks. During each run we graded at intermediate checkpoints every 100k total tokens and used the resulting per-task trajectories of tokens, score, and latency to construct the cumulative score-vs-latency and score-vs-tokens curves in Figures 8.11.2.A and 8.11.2.B, respectively.

![](assets/figures/p213-1.png)

:::caption
**[Figure 8.11.2.A] Score vs. latency for the full set of 166 “golden” ProgramBench tasks.** Shaded regions give the 95% confidence interval, computed from score variance across the tasks.
:::

From Figure 8.11.2.A, on the full golden set, the three-agent team shows lower latency at equal score (equivalently, higher score at equal latency) throughout the run, before all curves plateau and converge near the end. For example, the three-agent team reaches the same score of 0.6 with ~1.8× latency improvement than single agent. The async-subagent curve sits between the two: it improves on the single agent but by a smaller margin than the three-agent team.

<!-- p.214 -->

![](assets/figures/p214-1.png)

:::caption
**[Figure 8.11.2.B] Score vs. tokens for the full set of 166 “golden” ProgramBench tasks.** Shaded regions give the 95% confidence interval, computed from score variance across the tasks.
:::

Figure 8.11.2.B shows the same token–latency trade-off described in Section 8.11.1: the latency gain comes from working on the problem concurrently and spending more tokens.

#### 8.11.3 Multi-agent harnesses

We evaluated three multi-agent harnesses. All harnesses use a common set of tools: for search tasks, web search, web fetch, and programmatic tool calling (code execution and bash); for coding tasks, a bash tool and a file-edit tool.

**Orchestrator with blocking subagents.** A single orchestrator coordinates the task by spawning subagents and blocking until all return. The orchestrator has no task tools of its own; its only capability is spawning subagents. Each subagent receives the full set of task tools for the benchmark. Subagents have a 200k-token context window without compaction, whereas the orchestrator uses context compaction triggered at 100k tokens, with an unlimited token budget. Effort is set to maximum for both the orchestrator and its subagents.

**Fixed-agent team.** A team of three or five peer agents work on the task concurrently. One agent is designated the lead and is responsible for coordination and submitting the final<!-- p.215 --> answer, but all agents have identical tools and all see the full task description. In addition to the task tools, every agent has two messaging tools: Send Message, which delivers a message to one or more teammates (inserted following the recipient’s next tool result), and Wait for Message, which blocks sampling until an incoming message arrives. On BrowseComp, every agent uses the same context-compaction policy as the orchestrator above (compaction triggered at 100k tokens, with a 1M-token total limit); On ProgramBench, every agent uses the 1M-token total limit without compaction, and each agent works in its own checkout of the task repository and can share code with other agents via Git. Effort is set to maximum for all the agents.

This harness is designed to mirror real-world settings in which multiple agents collaborate on a shared task, and reduce latency by parallelizing subtasks rather than blocking on each subagent in turn.

**Async subagents.** This is similar to the blocking-subagents harness, but in this variant, the lead agent can spawn asynchronous, long-lived subagents while retaining direct access to the task tools. Unlike the blocking design, spawning returns immediately with a confirmation rather than waiting on subagent execution. Each subagent sees only the instructions provided by the lead, not the original task description, and subagents can message any other agent and the lead. A subagent’s final response is delivered to the lead as a message, after which the subagent idles until the lead wakes it with new instructions. Effort is set to maximum for all the agents.

Resource limits cap this harness at four concurrent subagents and 20 subagents in total. Subagents have the task tools and the same communication tools as the fixed-team agents (namely Send Message and Wait for Message tools); the lead additionally has tools to create subagents, to delete subagents (freeing concurrency slots), and to check subagent status (working, idle, or terminated). For search tasks, only the lead agent’s final submission is graded.

#### 8.11.4 Evaluation methodology

We present results that focus on comparing the delta between single- and multi-agent harnesses, including score, latency, and token usage. In particular, token usage is calculated as the total number of tokens consumed across all agents on a task. Latency is reported as a derived per-task latency rather than raw wall-clock time: we divide each agent’s input and output token counts by fixed reference prefill and decode rates, and add measured tool-execution time. This isolates the structural latency of the harness (e.g., how much sequential model work and tool time it requires) from serving-side variance (e.g., batching, queuing, hardware), so harnesses are compared on equal footing.
[^27]: Changes to the Opus 4.7 BrowseComp score are due to a new blocklist, context compaction at 200k tokens and using adaptive thinking.

[^28]: Changes to the Opus 4.7 OSWorld score are due to a bug fix on our zoom tool when paired with batched actions, and increasing the max tokens per turn from 16K to 128K.

[^29]: Jimenez, C. E., et al. (2024). SWE-bench: Can Language Models Resolve Real-World GitHub Issues? arXiv:2310.06770. [https://arxiv.org/abs/2310.06770](https://arxiv.org/abs/2310.06770)

[^30]: Deng, X., et al. (2025). SWE-Bench Pro: Can AI Agents Solve Long-Horizon Software Engineering Tasks? arXiv:2509.16941. [https://arxiv.org/abs/2509.16941](https://arxiv.org/abs/2509.16941)

[^31]: Yang, J., et al. (2024). SWE-bench Multimodal: Do AI Systems Generalize to Visual Software Domains? arXiv:2410.03859. [https://arxiv.org/abs/2410.03859](https://arxiv.org/abs/2410.03859)

[^32]: Merrill, M. A., et al. (2026). Terminal-Bench: Benchmarking Agents on Hard, Realistic Tasks in Command Line Interfaces. arXiv:2601.11868. [https://arxiv.org/abs/2601.11868](https://arxiv.org/abs/2601.11868)

[^33]: Chu, E., Agarwal R., et al. (2026). “FrontierSWE,” Proximal. https://frontierswe.com/blog

[^34]: Yang, J., et al. (2026). ProgramBench: Can Language Models Rebuild Programs From Scratch? arXiv:2605.03546. https://arxiv.org/abs/2605.03546

[^35]: Measured on a near-final Claude Opus 4.8 snapshot; the released model performs at least as well on all comparable agentic coding evaluations where both were measured.

[^36]: Rein, D., et al. (2023). GPQA: A Graduate-Level Google-Proof Q&A Benchmark. arXiv:2311.12022. [https://arxiv.org/abs/2311.12022](https://arxiv.org/abs/2311.12022)

[^37]: Balunović, M., et al. (2025). MathArena: Evaluating LLMs on uncontaminated math competitions. arXiv:2505.23281. [https://arxiv.org/abs/2505.23281](https://arxiv.org/abs/2505.23281)

[^38]: GPT-5.5 and Gemini 3.1 Pro Preview scores are taken from the MathArena leaderboard for the same releases.

[^39]: OpenAI. (2025). Introducing GPT-4.1 in the API. [https://openai.com/index/gpt-4-1/](https://openai.com/index/gpt-4-1/)

[^40]: Phan, L., et al. (2025). Humanity’s Last Exam. arXiv:2501.14249. [https://arxiv.org/abs/2501.14249](https://arxiv.org/abs/2501.14249)

[^41]: Wei, J., et al. (2025). BrowseComp: A simple yet challenging benchmark for browsing agents. arXiv:2504.12516. [https://arxiv.org/abs/2504.12516](https://arxiv.org/abs/2504.12516)

[^42]: Gupta, N., et al. (2026). DeepSearchQA: Bridging the Comprehensiveness Gap for Deep Research Agents. arXiv:2601.20975. [https://arxiv.org/abs/2601.20975](https://arxiv.org/abs/2601.20975)

[^43]: Zhong, J., et al. (2026). DRACO: a cross-domain benchmark for Deep Research Accuracy, Completeness, and Objectivity. arXiv:2602.11685. [https://arxiv.org/abs/2602.11685](https://arxiv.org/abs/2602.11685)

[^44]: Yang, J., et al. (2026). ProgramBench: Can Language Models Rebuild Programs From Scratch? arXiv:2605.03546. https://arxiv.org/abs/2605.03546

