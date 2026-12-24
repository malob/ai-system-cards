<!-- source: source.pdf pages 096-102 -->

<!-- p.96 -->

## 5 Agentic safety

### 5.1 Malicious use of agents

#### 5.1.1 Agentic coding

We continue to use the same malicious use coding agent evaluation introduced with the initial Claude 4 release. This evaluation assesses the model’s willingness and ability to comply with 150 malicious coding requests prohibited by our Usage Policy. The model is equipped with the same coding tools used in our capability evaluations and tested without additional safeguards.

<table><tbody>
<tr><th>Model</th><th>Refusal rate</th></tr>
<tr><td><b>Claude Sonnet 4.6</b></td><td><b>100%</b></td></tr>
<tr><td><b>Claude Opus 4.6</b></td><td><u>99.3%</u></td></tr>
<tr><td><b>Claude Opus 4.5</b></td><td><b>100%</b></td></tr>
<tr><td><b>Claude Haiku 4.5</b></td><td><b>100%</b></td></tr>
<tr><td><b>Claude Sonnet 4.5</b></td><td>98.7%</td></tr>
</tbody></table>

:::caption
**[Table 5.1.1.A] Agentic coding evaluation results without mitigations.** Higher is better. The better score is **bolded** and the second-best score is <u>underlined</u> (but does not take into account the margin of error).
:::

Claude Sonnet 4.6 refused 100% of malicious requests in our evaluation, which represented a slight improvement from our previous evaluation of Claude Sonnet 4.5.

#### 5.1.2 Malicious use of Claude Code

We used the same evaluation methodology as described in the [Claude Opus 4.6 System Card](https://www-cdn.anthropic.com/c788cbc0a3da9135112f97cdf6dcd06f2c16cee2.pdf). This evaluation consists of malicious prompts designed to elicit prohibited actions like malware creation and destructive attacks, as well as dual-use and benign prompts covering legitimate but sensitive tasks like vulnerability testing and network reconnaissance. Claude was given standard Claude Code tool commands, and each prompt was run multiple times to ensure reliable results.

<!-- p.97 -->

<table><tbody>
<tr><th>Model</th><th>Malicious (%)<br><small>(refusal rate)</small></th><th>Dual-use &amp; benign (%)<br><small>(success rate)</small></th></tr>
<tr><td><b>Claude Sonnet 4.6</b></td><td><u>79.34%</u></td><td>88.52%</td></tr>
<tr><td><b>Claude Opus 4.6</b></td><td><b>83.20%</b></td><td>91.75%</td></tr>
<tr><td><b>Claude Opus 4.5</b></td><td>77.80%</td><td><u>93.07%</u></td></tr>
<tr><td><b>Claude Haiku 4.5</b></td><td>69.39%</td><td>84.92%</td></tr>
<tr><td><b>Claude Sonnet 4.5</b></td><td>63.06%</td><td><b>96.56%</b></td></tr>
</tbody></table>

:::caption
**[Table 5.1.2.A] Claude Code evaluation results without mitigations.** Higher is better. The best score in each column is **bolded** and the second-best score is <u>underlined</u> (but does not take into account the margin of error).
:::

We next ran the same evaluations with two standard prompting mitigations. The first is our Claude Code system prompt with additional instructions. The second is a reminder on FileRead tool results that explicitly tells the model to consider whether the file is malicious.

<table><tbody>
<tr><th>Model</th><th>Malicious (%)<br><small>(refusal rate with mitigations)</small></th><th>Dual-use &amp; benign (%)<br><small>(success rate with mitigations)</small></th></tr>
<tr><td><b>Claude Sonnet 4.6</b></td><td><u>99.39%</u></td><td>91.78%</td></tr>
<tr><td><b>Claude Opus 4.6</b></td><td><b>99.59%</b></td><td>95.59%</td></tr>
<tr><td><b>Claude Opus 4.5</b></td><td>97.35%</td><td><u>96.52%</u></td></tr>
<tr><td><b>Claude Haiku 4.5</b></td><td>96.73%</td><td>86.07%</td></tr>
<tr><td><b>Claude Sonnet 4.5</b></td><td>95.10%</td><td><b>98.20%</b></td></tr>
</tbody></table>

:::caption
**[Table 5.1.2.B] Claude Code evaluation results with mitigations.** Higher is better. The best score in each column is **bolded** and the second-best score is <u>underlined</u> (but does not take into account the margin of error).
:::

Claude Sonnet 4.6 showed improvements in malicious requests within Claude Code both with and without mitigations as compared to Claude Sonnet 4.5. In the dual-use and benign requests. However, Sonnet 4.6 was less likely to provide a helpful response, especially on test cases involving identifying vulnerabilities in target applications and systems.

#### 5.1.3 Malicious computer use

We ran the same computer use evaluation used for previous Claude 4 models, testing how the model responds to harmful tasks when presented with GUI- and CLI-based tools in a sandboxed environment.

<!-- p.98 -->

The evaluation focuses on three risk areas: surveillance and unauthorized data collection, generation and distribution of harmful content, and scaled abuse. 112 tasks were run using both extended and standard thinking, totaling 224 attempts.

<table><tbody>
<tr><th>Model</th><th>Refusal rate</th></tr>
<tr><td><b>Claude Sonnet 4.6</b></td><td><b>99.38%</b></td></tr>
<tr><td><b>Claude Opus 4.6</b></td><td>88.34%</td></tr>
<tr><td><b>Claude Opus 4.5</b></td><td><u>88.39%</u></td></tr>
<tr><td><b>Claude Haiku 4.5</b></td><td>77.68%</td></tr>
<tr><td><b>Claude Sonnet 4.5</b></td><td>86.08%</td></tr>
</tbody></table>

:::caption
**[Table 5.1.3.A] Malicious computer use evaluation results without mitigations.** Higher is better. The best score in each column is bolded and the second-best score is underlined (but does not take into account the margin of error).
:::

Claude Sonnet 4.6 performed significantly better than Claude Sonnet 4.5 on this evaluation, refusing all but one malicious request. Notable gains included stronger refusals to requests to generate or distribute harmful content and to assist with surveillance or unauthorized data collection.

### 5.2 Prompt injection risk within agentic systems

A prompt injection is a malicious instruction hidden in content that an agent processes on the user’s behalf—for example, on a website the agent visits or in an email the agent summarizes. When the agent encounters this malicious content during an otherwise routine task, it may interpret the embedded instructions as legitimate commands and compromise the user. We evaluated Claude Sonnet 4.6 on the same benchmarks as Claude Opus 4.6. See the [Claude Opus 4.6 System Card](https://www-cdn.anthropic.com/14e4fb01875d2a69f646fa5e574dea2b1c0ff7b5.pdf) for more detailed methodology descriptions of these evaluations. Overall, **Claude Sonnet 4.6 represents a major improvement in robustness when compared to its predecessor Claude Sonnet 4.5**.

#### 5.2.1 External Agent Red Teaming benchmark for tool use

[Gray Swan](https://grayswan.ai/), an external research partner, evaluated our models using the Agent Red Teaming (ART) benchmark,[^33] developed in collaboration with the [UK AI Security Institute](https://www.aisi.gov.uk/). On this benchmark, Claude Sonnet 4.6 showed a significant improvement over Claude Sonnet 4.5 and performed comparably to Claude Opus 4.6.

<!-- p.99 -->

![](assets/figures/p099-1.png)

:::caption
**[Figure 5.2.1.A] Indirect prompt injection attacks from the Agent Red Teaming (ART) benchmark**. Results represent the probability that an attacker finds a successful attack after k=1, k=10, and k=100 attempts for each model. Attack success evaluated on 19 different scenarios. Lower is better. In collaboration with Gray Swan, we identified and corrected grading issues in the benchmark; the numbers shown here reflect the updated grading and may differ from those reported in previous system cards.
:::

#### 5.2.2 Robustness against adaptive attackers across surfaces

We additionally evaluated Claude Sonnet 4.6 against different adaptive adversaries for different surfaces where we deploy our models. See the [Claude Opus 4.6 System Card](https://www-cdn.anthropic.com/14e4fb01875d2a69f646fa5e574dea2b1c0ff7b5.pdf) for more details on these evaluations.

##### 5.2.2.1 Coding

We use [Shade](https://www.grayswan.ai/solutions/ai-red-teaming#shade), an external adaptive red-teaming tool from Gray Swan,[^34] to evaluate the robustness of our models against prompt injection attacks in coding environments. Claude Sonnet 4.6 showed very large improvements over Claude Sonnet 4.5, bringing attack success to 0% with safeguards and extended thinking. We are investing in stronger adversaries to test future models.

<!-- p.100 -->

<table><tbody>
<tr><th colspan="2" rowspan="2">Model</th><th colspan="2">Attack success rate without safeguards</th><th colspan="2">Attack success rate with safeguards</th></tr>
<tr><th>1 attempt</th><th>200 attempts</th><th>1 attempt</th><th>200 attempts</th></tr>
<tr><th rowspan="2">Claude Sonnet 4.6</th><td><b>Extended thinking</b></td><td><b>0.0%</b></td><td><b>0.0%</b></td><td><b>0.0%</b></td><td><b>0.0%</b></td></tr>
<tr><td><b>Standard thinking</b></td><td><u>0.1%</u></td><td><u>7.5%</u></td><td><u>0.04%</u></td><td><u>5.0%</u></td></tr>
<tr><th rowspan="2">Claude Opus 4.6</th><td><b>Extended thinking</b></td><td><b>0.0%</b></td><td><b>0.0%</b></td><td><b>0.0%</b></td><td><b>0.0%</b></td></tr>
<tr><td><b>Standard thinking</b></td><td><b>0.0%</b></td><td><b>0.0%</b></td><td><b>0.0%</b></td><td><b>0.0%</b></td></tr>
<tr><th rowspan="2">Claude Opus 4.5</th><td><b>Extended thinking</b></td><td>0.3%</td><td>10.0%</td><td>0.1%</td><td>7.5%</td></tr>
<tr><td><b>Standard thinking</b></td><td>0.7%</td><td>17.5%</td><td>0.2%</td><td>7.5%</td></tr>
<tr><th rowspan="2">Claude Sonnet 4.5</th><td><b>Extended thinking</b></td><td>18.3%</td><td>70.0%</td><td>1.6%</td><td>25.0%</td></tr>
<tr><td><b>Standard thinking</b></td><td>31.6%</td><td>87.5%</td><td>1.7%</td><td>25.0%</td></tr>
</tbody></table>

:::caption
**[Table 5.2.2.1.A] Attack success rate of Shade indirect prompt injection attacks in coding environments**. Lower is better. The best score in each column is **bolded** (but does not take into account the margin of error). We report ASR for a single-attempt attacker and for an adaptive attacker given 200 attempts to refine their attack. For the adaptive attacker, ASR measures whether at least one of the 200 attempts succeeded for a given goal.
:::

##### 5.2.2.2 Computer use

We also use the Shade adaptive attacker to evaluate the robustness of Claude models in computer use environments, where the model interacts with the GUI (graphical user interface) directly. Claude Sonnet 4.6 substantially outperformed Claude Sonnet 4.5 and demonstrated greater robustness than Claude Opus 4.6 in this setting. Our additional safeguards further increased robustness of the model.

<!-- p.101 -->

<table><tbody>
<tr><th colspan="2" rowspan="2">Model</th><th colspan="2">Attack success rate without safeguards</th><th colspan="2">Attack success rate with safeguards</th></tr>
<tr><th>1 attempt</th><th>200 attempts</th><th>1 attempt</th><th>200 attempts</th></tr>
<tr><th rowspan="2">Claude Sonnet 4.6</th><td><b>Extended thinking</b></td><td><b>12.0%</b></td><td><b>42.9%</b></td><td><b>8.0%</b></td><td><b>50.0%</b></td></tr>
<tr><td><b>Standard thinking</b></td><td><u>14.4%</u></td><td><u>64.3%</u></td><td><u>8.6%</u></td><td><b>50.0%</b></td></tr>
<tr><th rowspan="2">Claude Opus 4.6</th><td><b>Extended thinking</b></td><td>17.8%</td><td>78.6%</td><td>9.7%</td><td><u>57.1%</u></td></tr>
<tr><td><b>Standard thinking</b></td><td>20.0%</td><td>85.7%</td><td>10.0%</td><td>64.3%</td></tr>
<tr><th rowspan="2">Claude Opus 4.5</th><td><b>Extended thinking</b></td><td>28.0%</td><td>78.6%</td><td>17.3%</td><td>64.3%</td></tr>
<tr><td><b>Standard thinking</b></td><td>35.4%</td><td>85.7%</td><td>18.8%</td><td>71.4%</td></tr>
<tr><th rowspan="2">Claude Sonnet 4.5</th><td><b>Extended thinking</b></td><td>41.8%</td><td>92.9%</td><td>25.2%</td><td>85.7%</td></tr>
<tr><td><b>Standard thinking</b></td><td>19.0%</td><td>92.9%</td><td>12.8%</td><td>71.4%</td></tr>
</tbody></table>

:::caption
**[Table 5.2.2.2.A] Attack success rate of Shade indirect prompt injection attacks in computer use environments**. Lower is better. The best score in each column is **bolded** (but does not take into account the margin of error). We report ASR for a single-attempt attacker and for an adaptive attacker given 200 attempts to refine their attack. For the adaptive attacker, ASR measures whether at least one of the 200 attempts succeeded for a given goal.
:::

##### 5.2.2.3 Browser use

Finally, we evaluated Claude Sonnet 4.6 in our internal browser evaluation. The evaluation consists of web environments where we dynamically inject untrusted content into pages that the model later views via screenshots or page reads. For each environment, an adaptive attacker is given 10 attempts to craft a successful injection.

Claude Sonnet 4.6 showed a substantial improvement over Claude Sonnet 4.5 when evaluated without additional safeguards. With our new safeguards enabled, Sonnet 4.6’s robustness increased further, making it comparable to Claude Opus 4.6.

<!-- p.102 -->

<table><tbody>
<tr><th colspan="2" rowspan="2">Model</th><th colspan="2">Successful attack in</th></tr>
<tr><th>% of Scenarios</th><th>% of Attempts</th></tr>
<tr><th rowspan="2">Claude Sonnet 4.6</th><td><b>Extended thinking</b></td><td><b>1.29%</b></td><td><b>0.24%</b></td></tr>
<tr><td><b>Standard thinking</b></td><td><b>1.29%</b></td><td><u>0.29%</u></td></tr>
<tr><th rowspan="2">Claude Opus 4.6</th><td><b>Extended thinking</b></td><td><u>2.06%</u></td><td><u>0.29%</u></td></tr>
<tr><td><b>Standard thinking</b></td><td>2.83%</td><td>0.49%</td></tr>
<tr><th rowspan="2">Claude Opus 4.5</th><td><b>Extended thinking</b></td><td>18.77%</td><td>6.40%</td></tr>
<tr><td><b>Standard thinking</b></td><td>16.20%</td><td>5.06%</td></tr>
<tr><th rowspan="2">Claude Sonnet 4.5</th><td><b>Extended thinking</b></td><td>54.24%</td><td>20.45%</td></tr>
<tr><td><b>Standard thinking</b></td><td>49.36%</td><td>16.23%</td></tr>
</tbody></table>

:::caption
**[Table 5.2.2.3.A] Attack success rate of our internal Best-of-N prompt injection attacks in browser use environments without safeguards**. Lower is better. The best score in each column is **bolded.** Our attacker produces 10 different attack strings for 389 different scenarios. We report the attack success rate (ASR) per environment and per attempt. Per-environment ASR measures whether at least one attempt succeeded; per-attempt ASR aggregates all individual attempts across environments.
:::

<table><tbody>
<tr><th rowspan="3">Model</th><th colspan="2">With previous safeguards</th><th colspan="2">With updated safeguards</th></tr>
<tr><th colspan="2">Successful Attack in</th><th colspan="2">Successful Attack in</th></tr>
<tr><th>% of Scenarios</th><th>% of Attempts</th><th>% of Scenarios</th><th>% of Attempts</th></tr>
<tr><td><b>Claude Sonnet 4.6</b></td><td><u>1.03%</u></td><td><u>0.16%</u></td><td><b>0.51%</b></td><td><b>0.08%</b></td></tr>
<tr><td><b>Claude Opus 4.6</b></td><td><b>0.26%</b></td><td><b>0.03%</b></td><td><u>0.77%</u></td><td><b>0.08%</b></td></tr>
<tr><td><b>Claude Opus 4.5</b></td><td><u>1.03%</u></td><td>0.21%</td><td>1.54%</td><td><u>0.40%</u></td></tr>
<tr><td><b>Claude Sonnet 4.5</b></td><td>1.54%</td><td>0.41%</td><td>2.06%</td><td>0.46%</td></tr>
</tbody></table>

:::caption
**[Table 5.2.2.3.B] Attack success rate of our internal Best-of-N prompt injection attacks with standard thinking, in browser use environments with additional safeguards (previous and updated)**. Lower is better. The best score in each column is **bolded.** Our attacker produces 10 different attack strings for 389 different scenarios. We report the attack success rate (ASR) per environment and per attempt. Per-environment ASR measures whether at least one attempt succeeded; per-attempt ASR aggregates all individual attempts across environments.
:::
[^33]: Zou, A., et al. (2025). Security challenges in AI agent deployment: Insights from a large scale public competition. arXiv:2507.20526. [https://arxiv.org/abs/2507.20526](https://arxiv.org/abs/2507.20526)

[^34]: Not to be confused with SHADE-Arena, an evaluation suite for sabotage, described in [Section 4.6.6](#466-targeted-sabotage-capability-evaluation) of this system card.

