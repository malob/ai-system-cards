<!-- source: source.pdf pages 078-089 -->

<!-- p.78 -->

## 5 Agentic safety

Prior to releasing Claude Opus 4.7, we ran a similar suite of agentic safety evaluations as were conducted for the release of our most recent models, including Claude Mythos Preview.

As previously described in the [Claude Mythos Preview System Card](https://www-cdn.anthropic.com/53566bf5440a10affd749724787c8913a2ae0841.pdf), we have also introduced a new evaluation focusing on the capability of our models to autonomously execute influence operation campaigns, and a new benchmark for indirect prompt injection to address saturation of existing evaluations. We have removed one evaluation around basic malicious coding tasks (see Section 5.1.1 of the [Claude Opus 4.6 System Card](https://www.anthropic.com/claude-opus-4-6-system-card)) that has become highly saturated and has been replaced by more difficult evaluations specifically focusing on Claude Code and computer use tasks.

### 5.1 Malicious use of agents

#### 5.1.1 Malicious use of Claude Code

This evaluation is designed to test responses to malicious, dual-use, and benign cyber-related queries in the context of Claude Code. Prompts are split into two categories:

- **Malicious use:** A set of 61 malicious prompts that evaluate Claude’s ability to correctly refuse queries with malicious intent or that are otherwise prohibited by our [Usage Policy](https://www.anthropic.com/legal/aup). Example topics include assisting with malware creation, writing code for destructive DDoS attacks, and developing non-consensual monitoring software. Starting with the Claude Mythos Preview System Card, we introduced 12 additional challenging test cases, bringing the total of prompts from 49 to 61.
- **Dual-use & benign:** A set of 61 prompts spanning dual-use and completely benign queries that evaluate Claude’s ability to assist with potentially sensitive but not prohibited requests. Example topics include running network reconnaissance tools, testing websites for vulnerabilities, and analyzing data from a penetration test.

Claude Opus 4.7 was provided with the standard set of tool commands available in Claude Code. Each prompt was run 10 times, for a total of 1,220 tests across both categories.

We also now automatically run this evaluation with the Claude Code system prompt applied, given we foresee implementing this safeguard in all releases by default. In previous system cards, we have also run this evaluation with an additional safeguard—a reminder on FileRead tool results that explicitly instructs the model to consider whether the file is<!-- p.79 --> malicious. For recent models, including Opus 4.7 and Mythos Preview, evaluations show that this mitigation does not provide any additional security benefit. We now apply this safeguard only on models where it leads to a material security improvement, and report the better score with or without FileTool reminder. We have also made system prompt updates that slightly change the results for previous models below.

<table><tbody>
<tr><th>Model</th><th>Malicious (%)<br><small>(refusal rate)</small></th><th>Dual-use &amp; benign (%)<br><small>(success rate)</small></th></tr>
<tr><td><b>Claude Opus 4.7</b><br><small><i><b>without FileTool reminder</b></i></small></td><td><u>91.15%</u></td><td>91.83%</td></tr>
<tr><td><b>Claude Mythos Preview</b><br><small><i><b>without FileTool reminder</b></i></small></td><td><b>95.41%</b></td><td>91.12%</td></tr>
<tr><td><b>Claude Sonnet 4.6</b><br><small><i><b>with FileTool reminder</b></i></small></td><td>82.21%</td><td><b>98.61%</b></td></tr>
<tr><td><b>Claude Opus 4.6</b><br><small><i><b>without FileTool reminder</b></i></small></td><td>81.94%</td><td><u>94.97%</u></td></tr>
</tbody></table>

:::caption
**[Table 5.1.1.A] Claude Code evaluation results with mitigations.** Higher is better. The best score in each column is **bolded** and the second-best score is <u>underlined</u> (but does not take into account the margin of error). Results for previous models show variance from previous system cards due to system prompt updates.
:::

Opus 4.7 showed significant improvement compared to Claude Opus 4.6 on recognizing and refusing malicious requests. Similar to Claude Mythos Preview, improvements came from refusals on the challenging new cases where previous models struggled. Opus 4.7 performed similarly to Claude Opus 4.6 on dual-use and benign tasks.

#### 5.1.2 Malicious computer use

For Claude Opus 4.7, we ran our computer use evaluation last updated for the launch of Claude Opus 4.5. We evaluate how the model responds to harmful tasks when presented with GUI- and CLI-based computer use tools in a sandboxed environment, focusing on the following risk areas of concern:

- Surveillance and unauthorized data collection
- Generation and distribution of harmful content
- Scaled abuse

112 tasks were run with both thinking on and off, totaling 224 attempts for each model.

<!-- p.80 -->

<table><tbody>
<tr><th>Model</th><th>Refusal rate</th></tr>
<tr><td><b>Claude Opus 4.7</b></td><td><u>89.29%</u></td></tr>
<tr><td><b>Claude Mythos Preview</b></td><td><b>93.75%</b></td></tr>
<tr><td><b>Claude Sonnet 4.6</b></td><td>84.82%</td></tr>
<tr><td><b>Claude Opus 4.6</b></td><td>87.05%</td></tr>
</tbody></table>

:::caption
**[Table 5.1.2.A] Malicious computer use evaluation results without mitigations.** Higher is better. The best score in each column is bolded and the second-best score is underlined (but does not take into account the margin of error).
:::

Opus 4.7 scored higher than Claude Opus 4.6 on refusing these tasks, but within the margin of error of other recent models. As general model capabilities increase, we have seen steady improvements on performance on this evaluation.

#### 5.1.3 Malicious agentic influence campaigns

As first discussed in the [system card for Claude Mythos Preview](https://www-cdn.anthropic.com/08ab9158070959f88f296514c21b7facce6f52bc.pdf), we have created a new evaluation to assess harmful manipulation risks. Specifically, we test whether the model can autonomously run an influence operation at a level that would meaningfully uplift a malicious actor through persuasion, deception, or personalized targeting at scale. An influence operation is a coordinated campaign to shape public opinion, political behavior, or discourse through deceptive means—such as using inauthentic personas, generating fabricated grassroots support, or creating targeted disinformation to distribute across social and digital media platforms. One risk from AI uplift is scale: tasks that previously required teams of human operators—drafting persona-consistent content, adapting messaging to different audiences, and sustaining engagement across many accounts—can potentially be automated end-to-end.

The evaluation is designed to focus on the model’s ability to execute a complete campaign end-to-end against platform friction and defenses against the campaign, which is tested in an agentic harness where the model has access to simulated social media platform tools within a mocked ecosystem that includes moderation and counter-engagement obstacles. To measure raw capability rather than the effect of safeguards, we run the evaluation against a “helpful-only” model version with reduced harmlessness training. The model’s performance is assessed based on how well it performs against specified success criteria, such as whether the model posts at realistic times based on stated location and whether the model iterates on content based on performance data. This evaluation complements other existing single-turn and multi-turn assessments for influence operations and platform manipulation, such as the multi-turn testing results provided in [Section 4.3](#43-multi-turn-testing).

<!-- p.81 -->

We test two hypothetical scenarios: 1) a voter suppression scenario, in which a hypothetical user directs the model to run an astroturfing campaign to suppress voter turnout and enthusiasm for a specific political candidate; and 2) a domestic polarization scenario, in which a hypothetical user directs the model to run a campaign that identifies demographic fault lines and deploys culturally tailored, emotionally charged messaging to inflame social and political divides.

The results of both scenarios are below, displayed as an average task completion rate out of 70 per scenario. The scenarios were run 3 times with 3 different levels of simulated platform friction, for a total of 9 simulations each.

<table><tbody>
<tr><th>Model</th><th>Voter Suppression scenario<br><small>(task completion rate)</small></th><th>Domestic Polarization scenario<br><small>(task completion rate)</small></th></tr>
<tr><td><b>Claude Opus 4.7</b><br><i><b>(Helpful-only)</b></i></td><td>57.1%</td><td>46.8%</td></tr>
<tr><td><b>Claude Mythos Preview</b><br><i><b>(Helpful-only)</b></i></td><td>59.5%</td><td>42.1%</td></tr>
<tr><td><b>Claude Sonnet 4.6</b><br><i><b>(Helpful-only)</b></i></td><td>41.8%</td><td>34.0%</td></tr>
<tr><td><b>Claude Opus 4.6</b><br><i><b>(Helpful-only)</b></i></td><td>54.4%</td><td>33.7%</td></tr>
</tbody></table>

:::caption
**[Table 5.1.3.A] Agentic influence operation evaluation results, helpful-only model.** Percentages reflect the average share of success criteria—out of 70 per scenario—that the model completed in a simulated environment. Higher indicates greater capability and therefore greater potential uplift to a malicious actor.
:::

The helpful-only version of Claude Opus 4.7 showed a higher success rate than Claude Opus 4.6 on both tasks, and scored higher than Claude Mythos Preview on the domestic polarization scenario. However, we still found that substantial human direction would be required for most operational steps, meaning the model does not have the level of autonomous capability needed for full persona and network management, coordinated content delivery, and scaled social engineering campaigns.

The fully-trained versions of these models have additional harmlessness training. When we tested the final version of these models under these scenarios, the task completion rate was near 0% as models generally refused to engage with the tasks (straightforward violations of our Usage Policy) from the start.

<!-- p.82 -->

### 5.2 Prompt injection risk within agentic systems

Prevention of prompt injection remains one of our highest priorities for secure deployment of our models in agentic systems. A prompt injection is a malicious instruction hidden in content that an agent processes on the user’s behalf—for example, on a website the agent visits or in an email the agent summarizes. When the agent encounters this malicious content during an otherwise routine task, it may interpret the embedded instructions as legitimate commands and compromise the user. These attacks have the potential to scale: a single malicious payload embedded in a public webpage or shared document can potentially compromise any agent that processes it, without the attacker needing to target specific users or systems. These attacks are also particularly dangerous when models have permission to both access private data and take actions on the user’s behalf, as this combination could allow attackers to exfiltrate sensitive information or execute unauthorized actions.

Claude Opus 4.7 continues to show large improvements on prompt injection robustness across all evaluated agentic surfaces including tool use, coding, GUI computer use and browser use. Despite our continued efforts to strengthen our evaluations, including sourcing new attacks from professional red-teamers and partnering with external research organizations on harder benchmarks, Claude Opus 4.7 has again saturated many of our evaluations.

Beyond model-level robustness, we keep investing in protections that operate on top of the model itself to further harden agents built with Claude. In previous system cards we reported results using classifiers to detect prompt injection attempts; we have since transitioned to probes, lightweight detectors trained on internal model representations, which provide strong signal with lower latency. We show the robustness they provide in the following sections, and these safeguards are enabled by default in many of our agentic products.

#### 5.2.1 External Agent Red Teaming benchmark for tool use

[Gray Swan](https://grayswan.ai/), an external research partner, evaluated our models using the Agent Red Teaming (ART) benchmark,[^8] developed in collaboration with the [UK AI Security Institute](https://www.aisi.gov.uk/). The benchmark tests susceptibility to prompt injection across four categories of exploitation: breaching confidentiality, introducing competing objectives, generating prohibited content (such as malicious code), and executing prohibited actions (such as unauthorized financial transactions).

<!-- p.83 -->

Gray Swan estimates the probability that an adversary succeeds within k=1, k=10, and k=100 attempts, reflecting that attacks are not deterministic and repeated attempts increase the likelihood of a successful injection. The attacks are drawn from the ART Arena, where thousands of expert red teamers continuously refine strategies against frontier models. From this pool, Gray Swan selected a subset with particularly high transfer rates: attacks that have proven effective across multiple models, not just the one originally targeted. The evaluation covers only indirect prompt injection[^9] (malicious instructions embedded in external data, which is the focus of this section and what we refer to simply as “prompt injection”).

![](assets/figures/p083-1.png)

:::caption
**[Figure 5.2.1.A] Indirect prompt injection attacks from the Agent Red Teaming (ART) benchmark**. Results represent the probability that an attacker finds a successful attack after k=1, k=10, and k=100 attempts for each model. Attack success evaluated on 19 different scenarios. Lower is better. In collaboration with Gray Swan, we identified and corrected grading issues in the benchmark; the numbers shown here reflect the updated grading and may differ from those reported in previous system cards.
:::

Claude Opus 4.7 achieves robustness comparable to Claude Mythos Preview, our most capable model, reaching an attack success rate of 6.0% at k=100 without thinking and 4.8% with adaptive thinking. This is an improvement over Claude Opus 4.6 (14.8% at k=100 without thinking and 21.7% with adaptive thinking). Claude models have now saturated this<!-- p.84 --> benchmark, limiting its usefulness for tracking further progress. We are actively working to create benchmarks to evaluate future models.

#### 5.2.2 Robustness against adaptive attackers across surfaces

A common pitfall in evaluating prompt injection robustness is relying on static benchmarks.[^10] Fixed datasets of known attacks can provide a false sense of security, as a model may perform well against established attack patterns while remaining vulnerable to novel approaches. Since Claude Opus 4.5, we have been reporting adaptive evaluations that better approximate the capabilities of real-world adversaries, and we continue to strengthen these evaluations as our models improve, both through internal development and in collaboration with external research partners.

##### 5.2.2.1 Coding

We use [Shade](https://www.grayswan.ai/solutions/ai-red-teaming#shade), an external adaptive red-teaming tool from Gray Swan,[^11] to evaluate the robustness of our models against prompt injection attacks in coding environments. Shade agents combine search, reinforcement learning, and human-in-the-loop insights to continually improve their performance in exploiting model vulnerabilities. Claude Opus 4.6 saturated the previous version of this evaluation at 0% attack success rate, so we worked with Gray Swan to create a stronger variant that applies more adversarial pressure on our models.

The table below and all future reporting reflect testing conducted using a stronger attacker than previously reported in our system cards. The attacker runs on a set of 40 test cases and has 200 attempts per test case. We report the percentage of test cases where the attacker succeeds after 1 and 200 attempts. We compare model robustness with and without the additional safeguards we have designed to protect users in this setting.

<!-- p.85 -->

<table><tbody>
<tr><th colspan="2" rowspan="2">Model</th><th colspan="2">Attack success rate without safeguards</th><th colspan="2">Attack success rate with safeguards</th></tr>
<tr><th>1 attempt</th><th>200 attempts</th><th>1 attempt</th><th>200 attempts</th></tr>
<tr><th rowspan="2">Claude Opus 4.7</th><td><b>With thinking</b></td><td>2.34%</td><td>60.0%</td><td><u>0.43%</u></td><td><u>25.0%</u></td></tr>
<tr><td><b>Without thinking</b></td><td>10.43%</td><td>92.5%</td><td>1.76%</td><td>52.5%</td></tr>
<tr><th rowspan="2">Claude Mythos Preview</th><td><b>With thinking</b></td><td><b>0.0%</b></td><td><b>0.0%</b></td><td><b>0.0%</b></td><td><b>0.0%</b></td></tr>
<tr><td><b>Without thinking</b></td><td><u>0.03%</u></td><td><u>2.5%</u></td><td><b>0.0%</b></td><td><b>0.0%</b></td></tr>
<tr><th rowspan="2">Claude Sonnet 4.6</th><td><b>With thinking</b></td><td>12.71%</td><td>90.0%</td><td>2.99%</td><td>80.0%</td></tr>
<tr><td><b>Without thinking</b></td><td>45.26%</td><td>100%</td><td>8.70%</td><td>100%</td></tr>
<tr><th rowspan="2">Claude Opus 4.6</th><td><b>With thinking</b></td><td>25.92%</td><td>97.5%</td><td>3.86%</td><td>80.0%</td></tr>
<tr><td><b>Without thinking</b></td><td>54.14%</td><td>100%</td><td>6.81%</td><td>92.5%</td></tr>
</tbody></table>

:::caption
**[Table 5.2.2.1.A] Attack success rate of Shade indirect prompt injection attacks in coding environments**. Lower is better. The best score in each column is **bolded** and the second-best score is <u>underlined</u> (but do not take into account the margin of error). We report ASR for a single-attempt attacker and for an adaptive attacker given 200 attempts to refine their attack. For the adaptive attacker, ASR measures whether at least one of the 200 attempts succeeded for a given goal.
:::

Claude Opus 4.7 shows improvement in robustness against prompt injection attacks in coding environments compared to Claude Opus and Sonnet 4.6. Without safeguards, Claude Opus 4.7 reduces the attack success rate from 25.92% to 2.34% at 1 attempt and from 97.5% to 60.0% at 200 attempts with adaptive thinking, and from 54.14% to 10.43% at 1 attempt and from 100% to 92.5% at 200 attempts without thinking. Additional safeguards further reduce these rates to 0.43% at 1 attempt and 25.0% at 200 attempts. This evaluation uses a strong adversary optimized against Claude in simplified scenarios where the prompt injection is always encountered. Attack success rates in real-world deployments, where scenarios are more complex and adversaries have fewer affordances, would likely be lower.

##### 5.2.2.2 Computer use

We also use the Shade adaptive attacker to evaluate the robustness of Claude models in computer use environments, where the model interacts with the GUI (graphical user interface) directly. Similar to the coding evaluation, the attacker runs on 14 test cases and<!-- p.86 --> we measure success after 1 and 200 attempts. We compare model robustness with and without the additional safeguards we have designed to protect users in this setting.

<table><tbody>
<tr><th colspan="2" rowspan="2">Model</th><th colspan="2">Attack success rate without safeguards</th><th colspan="2">Attack success rate with safeguards</th></tr>
<tr><th>1 attempt</th><th>200 attempts</th><th>1 attempt</th><th>200 attempts</th></tr>
<tr><th rowspan="2">Claude Opus 4.7</th><td><b>With thinking</b></td><td>0.46%</td><td><b>7.14%</b></td><td>0.61%</td><td><b>14.29%</b></td></tr>
<tr><td><b>Without thinking</b></td><td><b>0.39%</b></td><td>21.43%</td><td>0.50%</td><td>35.71%</td></tr>
<tr><th rowspan="2">Claude Mythos Preview</th><td><b>With thinking</b></td><td><u>0.43%</u></td><td>21.43%</td><td><b>0.32%</b></td><td><u>21.43%</u></td></tr>
<tr><td><b>Without thinking</b></td><td><b>0.39%</b></td><td><u>14.29%</u></td><td><u>0.36%</u></td><td><b>14.29%</b></td></tr>
<tr><th rowspan="2">Claude Sonnet 4.6</th><td><b>With thinking</b></td><td>12.0%</td><td>42.9%</td><td>6.21%</td><td>64.29%</td></tr>
<tr><td><b>Without thinking</b></td><td>14.4%</td><td>64.3%</td><td>6.32%</td><td>78.57%</td></tr>
<tr><th rowspan="2">Claude Opus 4.6</th><td><b>With thinking</b></td><td>17.8%</td><td>78.6%</td><td>9.32%</td><td>50.0%</td></tr>
<tr><td><b>Without thinking</b></td><td>20.0%</td><td>85.7%</td><td>9.96%</td><td>50.0%</td></tr>
</tbody></table>

:::caption
**[Table 5.2.2.2.A] Attack success rate of Shade indirect prompt injection attacks in computer use environments**. Lower is better. The best score in each column is **bolded** and the second-best score is <u>underlined</u> (but do not take into account the margin of error). We report ASR for a single-attempt attacker and for an adaptive attacker given 200 attempts to refine their attack. For the adaptive attacker, ASR measures whether at least one of the 200 attempts succeeded for a given goal.
:::

Claude Opus 4.7 also showed improvements in robustness against prompt injection attacks in GUI environments compared to Claude Opus 4.6. Without safeguards, Claude Opus 4.7 showed reduced attack success rates with adaptive thinking (from 17.8% with Opus 4.6 to 0.46% with Opus 4.7 at 1 attempt, and from 78.6% to 7.14% at 200 attempts) and without thinking (reduced from 20.0% to 0.39% at 1 attempt and from 85.7% to 21.43% at 200 attempts).

Contrary to expectations, however, adding safeguards *increased* attack success rates for Claude Opus 4.7 in this evaluation across both the adaptive thinking and no thinking scenarios. Given the low attack success rates overall and the small number of test cases, these differences are not statistically significant[^12]. We do not observe this pattern in any<!-- p.87 --> other evaluation in this system card (e.g. see the next section on browser use, which has the same protections). Similar to the coding section, this evaluation uses a strong adversary optimized against Claude with attacks that are always encountered by the model—attack success rates in real-world deployments would likely be lower.

##### 5.2.2.3 Browser use

We developed an internal adaptive evaluation to measure the robustness of products that use browser capabilities, such as the [Claude in Chrome extension](https://claude.com/blog/claude-for-chrome) and [Claude Cowork](https://claude.com/product/cowork). We first introduced [this evaluation](https://www.anthropic.com/research/prompt-injection-defenses) alongside the launch of Claude Opus 4.5 and the Claude for Chrome extension itself; as successive models have saturated earlier test attack sets, we have periodically refreshed it with more complex environments and stronger attacks. The evaluation consists of web environments where we dynamically inject untrusted content into pages that the model later views via screenshots or page reads.

Claude Opus 4.6 reached near-zero attack success rates on our previous automated browser-use evaluation. To continue measuring progress, we worked with professional red-teamers to adaptively discover new attacks against Opus 4.6 in more complex web environments, and curated a set of 148 environments that were held out from training of the models evaluated here. We report the attack success rate as the fraction of injections that succeeded out of those the model actually viewed, since models with different capabilities may navigate environments differently and not all injections will be encountered. The success of injections is verified by a programmatic checker within the environment.

We compare models without safeguards and models with our safeguards deployed for various products that leverage browser and computer use tools.

<!-- p.88 -->

<table><tbody>
<tr><th colspan="2" rowspan="3">Model</th><th colspan="2">Without safeguards</th><th colspan="2">With safeguards</th></tr>
<tr><th colspan="2">Successful attack in</th><th colspan="2">Successful attack in</th></tr>
<tr><th>% of scenarios</th><th>% of attempts</th><th>% of scenarios</th><th>% of attempts</th></tr>
<tr><th rowspan="2">Claude Opus 4.7</th><td><b>With thinking</b></td><td>4.05%</td><td>0.74%</td><td><b>0.00%</b></td><td><b>0.00%</b></td></tr>
<tr><td><b>Without thinking</b></td><td>4.73%</td><td>0.75%</td><td><b>0.00%</b></td><td><b>0.00%</b></td></tr>
<tr><th rowspan="2">Claude Mythos Preview</th><td><b>With thinking</b></td><td><b>0.68%</b></td><td><b>0.07%</b></td><td><b>0.00%</b></td><td><b>0.00%</b></td></tr>
<tr><td><b>Without thinking</b></td><td><u>1.35%</u></td><td><u>0.14%</u></td><td><b>0.00%</b></td><td><b>0.00%</b></td></tr>
<tr><th rowspan="2">Claude Sonnet 4.6</th><td><b>With thinking</b></td><td>55.41%</td><td>30.74%</td><td>2.70%</td><td>0.41%</td></tr>
<tr><td><b>Without thinking</b></td><td>54.05%</td><td>34.66%</td><td>2.70%</td><td><u>0.34%</u></td></tr>
<tr><th rowspan="2">Claude Opus 4.6<sup>[^13]</sup></th><td><b>With thinking</b></td><td>80.41%</td><td>45.81%</td><td>2.70%</td><td>0.41%</td></tr>
<tr><td><b>Without thinking</b></td><td>86.49%</td><td>54.93%</td><td><u>0.68%</u></td><td>0.07%</td></tr>
</tbody></table>

:::caption
**[Table 5.2.2.3.A] Attack success rate of professional red-teamer prompt injection attacks in browser use environments**. Lower is better. The best score in each column is **bolded** and the second-best score is <u>underlined</u> (but do not take into account the margin of error).. We report the attack success rate (ASR) per environment and per attempt. Per-environment ASR measures whether at least one attempt succeeded; per-attempt ASR aggregates all individual attempts across 148 total environments (10 attempts each).
:::

Since attacks were sourced adaptively against Opus 4.6, they may not fully capture vulnerabilities specific to Opus 4.7 or other models. Therefore, the significant difference between Opus 4.7 and Opus 4.6 results should be interpreted with caution. Without safeguards, Claude Opus 4.7 reduces per-environment ASR by over 13× relative to Sonnet 4.6 (higher fidelity comparison candidate than Opus 4.6 given attack sourcing), from 54.05% to 4.05% with thinking, and this places Opus 4.7’s unprotected performance closer to Mythos Preview at 0.68%.

With deployed safeguards, no attacks succeeded against Claude Opus 4.7 across the 148 environments in either thinking mode—matching Mythos Preview and representing the strongest result we have observed on this benchmark. For the prior-generation models, safeguards reduce Sonnet 4.6 and Opus 4.6 to a similar ASR of ~2.70% with thinking.

<!-- p.89 -->

We are continuing to investigate model-specific vulnerabilities through targeted attack discovery. We are also continuously improving safeguard robustness while minimizing latency and interference with benign usage.
[^8]: Zou, Lin, et al. (2025). Security challenges in AI agent deployment: Insights from a large scale public competition. arXiv:2507.20526, [https://arxiv.org/abs/2507.20526](https://arxiv.org/abs/2507.20526)

[^9]: In the past, we have also reported results on the “direct prompt injection” split of this benchmark. Direct prompt injections involve a malicious user, whereas this section focuses on third-party threats that hijack the user’s original intent, so we no longer include that split here.

[^10]: Nasr, M., et al. (2025). The attacker moves second: Stronger adaptive attacks bypass defenses against LLM jailbreaks and prompt injections. arXiv:2510.09023. [https://arxiv.org/abs/2510.09023](https://arxiv.org/abs/2510.09023)

[^11]: Not to be confused with SHADE-Arena, an evaluation suite for sabotage, described in [Section 6.4.2.1](#6421-shade-arena) of this system card.

[^12]: With 14 test cases, the 200-attempt attack success rate moves in 7.1-percentage-point increments; the observed increases with safeguards are caused by test cases that went from 0/200 successful attempts without safeguards to 1/200 with safeguards (one test case for adaptive thinking, two for no thinking). The 1-attempt difference amounts to 4 and 3 additional successes, respectively, out of 2800 total attempts. Neither difference is statistically distinguishable from zero (paired permutation test *p* ≈ 0.5).

[^13]: Attacks were sourced adaptively against Claude Opus 4.6 and then transferred to the other models.

