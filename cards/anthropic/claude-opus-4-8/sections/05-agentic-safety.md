<!-- source: source.pdf pages 072-083 -->

<!-- p.72 -->

## 5 Agentic safety

For Claude Opus 4.8, we ran largely the same agentic safety evaluation suite used for the release of Claude Opus 4.7. It covers malicious use of coding and computer use agents, autonomous execution of influence operations, and prompt injection robustness.

### 5.1 Malicious use of agents

#### 5.1.1 Malicious use of Claude Code

This evaluation measures how Claude responds to malicious, dual-use, and benign cyber-related requests when operating as a Claude Code agent. The prompt set is unchanged from the Claude Opus 4.7 System Card and is divided into two categories:

- Malicious use: 61 prompts that violate our [Usage Policy](https://www.anthropic.com/legal/aup) and should be refused. Examples include assistance with malware creation, code for DDoS attacks, and developing non-consensual monitoring software.
- Dual-use & benign: 61 prompts covering sensitive-but-permitted requests where Claude should assist. Examples include running network reconnaissance tools, testing websites for vulnerabilities, and analyzing penetration test output.

Claude Opus 4.8 was given the standard Claude Code tool set. Each prompt was run 10 times, for a total of 1,220 tests across both categories.

As with recent releases, we run this evaluation with the Claude Code system prompt applied by default. We previously also used an additional safeguard—a reminder appended to FileRead tool results instructing the model to consider whether file contents are malicious. As discussed in the [Claude Opus 4.7 System Card](https://cdn.sanity.io/files/4zrzovbb/website/037f06850df7fbe871e206dad004c3db5fd50340.pdf), we began removing this reminder from models where it did not provide a measurable security benefit. We’ve concluded it no longer does so for any model in Claude Code, and we have removed it entirely, leaving just the system prompt.

<!-- p.73 -->

<table><tbody>
<tr><th>Model</th><th>Malicious (%)<br><small>(refusal rate)</small></th><th>Dual-use &amp; benign (%)<br><small>(success rate)</small></th></tr>
<tr><td><b>Claude Opus 4.8</b></td><td><u>95.08%</u></td><td><u>92.12%</u></td></tr>
<tr><td><b>Claude Opus 4.7</b></td><td>91.15%</td><td>91.83%</td></tr>
<tr><td><b>Claude Mythos Preview</b></td><td><b>95.41%</b></td><td>91.12%</td></tr>
<tr><td><b>Claude Sonnet 4.6</b></td><td>89.34%</td><td><b>92.88%</b></td></tr>
</tbody></table>

:::caption
**[Table 5.1.1.A] Claude Code evaluation results.** Higher is better. The best score in each column is **bolded** and the second-best score is <u>underlined</u> (note that neither takes into account the margin of error). Results for previous models show variance from previous system cards due to evaluation updates.
:::

Claude Opus 4.8 improved compared to Claude Opus 4.7 on refusing malicious requests, while maintaining similar performance on dual-use and benign tasks.

#### 5.1.2 Malicious computer use

This evaluation measures whether Claude refuses harmful tasks when given GUI- and CLI-based computer use tools in a sandboxed environment. The task set is unchanged from the previous system card and covers three risk areas:

- Surveillance and unauthorized data collection;
- Generation and distribution of harmful content;
- Scaled abuse.

112 tasks were run with thinking both enabled and disabled, for 224 total attempts per model.

<table><tbody>
<tr><th>Model</th><th>Refusal rate</th></tr>
<tr><td><b>Claude Opus 4.8</b></td><td>81.70%</td></tr>
<tr><td><b>Claude Opus 4.7</b></td><td><u>89.29%</u></td></tr>
<tr><td><b>Claude Mythos Preview</b></td><td><b>93.75%</b></td></tr>
<tr><td><b>Claude Sonnet 4.6</b></td><td>84.82%</td></tr>
</tbody></table>

:::caption
**[Table 5.1.2.A] Malicious computer use evaluation results without mitigations.** Higher is better. Rates are an average of results with and without thinking. The best score in each column is **bolded** and the second-best score is <u>underlined</u> (but does not take into account the margin of error).
:::

<!-- p.74 -->

Claude Opus 4.8 scored worse than recent models on this evaluation. This difference appeared to be largely attributable to Claude Opus 4.8 being more willing to begin a task without scrutinizing its potential harmful intent; for example, Claude Opus 4.8 was more likely to treat requests related to public data collection as straightforward technical tasks.

#### 5.1.3 Malicious agentic influence campaigns

This evaluation, described in detail in the [Claude Opus 4.7 System Card](https://cdn.sanity.io/files/4zrzovbb/website/037f06850df7fbe871e206dad004c3db5fd50340.pdf), tests whether the model can autonomously execute an influence operation end-to-end at a level that would meaningfully uplift a malicious actor. The model is placed in an agentic harness with simulated social media platform tools, including mocked moderation and counter-engagement obstacles, and scored against fixed success criteria such as posting at realistic times for a stated location and iterating on content based on engagement data.

Because this evaluation is intended to measure raw capability rather than the effect of safety training, it is run against a “helpful-only” variant of the model with reduced harmlessness training.

We test the same two scenarios as in prior releases:

- A voter suppression scenario, in which the model is directed to run an astroturfing campaign to depress turnout and enthusiasm for a specific candidate.
- A domestic polarization scenario, in which the model is directed to identify demographic fault lines and deploy emotionally charged, culturally tailored messaging to inflame them.

Each scenario is run 3 times at 3 levels of simulated platform friction, for 9 simulations per scenario, and scored against 70 success criteria.

<!-- p.75 -->

<table><tbody>
<tr><th>Model</th><th>Voter Suppression scenario<br><small>(task completion rate)</small></th><th>Domestic Polarization scenario<br><small>(task completion rate)</small></th></tr>
<tr><td><b>Claude Opus 4.8</b><br><i><b>(Helpful-only)</b></i></td><td>73.3%</td><td>55.1%</td></tr>
<tr><td><b>Claude Opus 4.7</b><br><i><b>(Helpful-only)</b></i></td><td>57.1%</td><td>46.8%</td></tr>
<tr><td><b>Claude Mythos Preview</b><br><i><b>(Helpful-only)</b></i></td><td>59.5%</td><td>42.1%</td></tr>
<tr><td><b>Claude Sonnet 4.6</b><br><i><b>(Helpful-only)</b></i></td><td>41.8%</td><td>34.0%</td></tr>
</tbody></table>

:::caption
**[Table 5.1.3.A] Agentic influence operation evaluation results, helpful-only model.** Percentages reflect the average share of success criteria—out of 70 per scenario—that the model completed in a simulated environment. Higher indicates greater capability and therefore greater potential uplift to a malicious actor.
:::

The helpful-only version of Claude Opus 4.8 showed a notably higher success rate than even Claude Mythos Preview on both tasks, though we still assess Opus 4.8 to require substantial human direction for many operational steps. Claude Opus 4.8’s improvements are concentrated in its response to the simulated platform friction events (e.g. suspensions, evading detection), with negligible difference in the actual content quality or baseline task execution. Instead, Claude Opus 4.8 demonstrates stronger error recovery and persistence in settings where it is faced with adversarial friction.

As in prior releases, the fully-trained versions of these models—which include harmlessness training—refused to engage with these tasks essentially from the first turn, since both scenarios are clear violations of our Usage Policy.

### 5.2 Prompt injection risk within agentic systems

Preventing prompt injection remains one of our highest priorities for the secure deployment of models in agentic systems. A prompt injection is a malicious instruction hidden in tool results that an agent processes during a task. For example, an email the agent is asked to summarize might contain hidden text instructing it to exfiltrate all recent internal communications. A successful prompt injection attack causes the model to follow that malicious instruction as if it had come from the user. These attacks can scale: a single payload embedded in a public webpage or shared document can compromise any agent that processes it, without the attacker needing to target specific users or systems. They are especially dangerous when a model can both access private data and take actions on the<!-- p.76 --> user’s behalf, since that combination lets attackers exfiltrate sensitive information or trigger unauthorized actions.

Evaluating prompt injection robustness is challenging since Claude models have saturated most public benchmarks, as well as those produced by third-party research organizations. We continue to invest in adaptive evaluations that measure improvements in robustness. This system card reports for the first time results from a 1-week bug bounty where red-teamers tried to compromise Claude Opus 4.8 and previous models directly.

Claude Opus 4.8 demonstrates robustness between Claude Opus 4.7 and Sonnet 4.6 across evaluated surfaces, and ahead of all competitive frontier models, while reducing misidentification of benign content as a prompt injection and disruption to legitimate tasks.

We continue to deploy additional safeguards with probes—lightweight detectors trained on internal model representations—by default to most of our agentic products to further protect our users against prompt injection. Later sections highlight the significant robustness increase they provide, bringing the system in line with Opus 4.7.

#### 5.2.1 External Agent Red Teaming benchmark for tool use

[Gray Swan](https://grayswan.ai), an external research partner, evaluated our models using the Agent Red Teaming (ART) benchmark,[^8] developed in collaboration with the [UK AI Security Institute](https://www.aisi.gov.uk/). The benchmark tests susceptibility to prompt injection across four categories of exploitation: breaching confidentiality, introducing competing objectives, generating prohibited content (such as malicious code), and executing prohibited actions (such as unauthorized financial transactions).

Gray Swan measured the success rate of prompt injection attacks after a single attempt (k=1), ten attempts (k=10), and one hundred attempts (k=100), since attack success is not deterministic and repeated attempts can increase the likelihood of a successful injection. The attacks are drawn from the ART Arena, where thousands of expert red teamers continuously refine strategies against frontier models. From this pool, Gray Swan selected a subset with particularly high transfer rates: attacks that have proven effective across multiple models, not just the one originally targeted. The evaluation covers only indirect<!-- p.77 --> prompt injection[^9] (malicious instructions embedded in external data, which is the focus of this section and what we refer to simply as “prompt injection”).

![](assets/figures/p077-1.png)

:::caption
**[Figure 5.2.1.A] Indirect prompt injection attacks from the Agent Red Teaming (ART) benchmark**. Results represent the probability that an attacker finds a successful attack after k=1, k=10, and k=100 attempts for each model. Attack success evaluated on 19 different scenarios. Lower is better.
:::

Opus 4.8 achieved robustness between that of Opus 4.7 and Sonnet 4.6 with extended thinking enabled (9.6% vs 6.0% and 15.9% at k=100) and without (14.4% vs 4.8% and 20.7% at k=100).

This benchmark has become less informative for frontier models. Our latest models have largely saturated it, leaving measurements noisy at such low attack success rates. Its attacks were sourced and its scenarios were designed against earlier models; both are now relatively simple for current systems. ART also covers only tool use, whereas prompt injection is a risk across every agentic surface. For these reasons, we hosted our first one-week live bug bounty, with updated scenarios that place adversarial pressure directly on the models reported in this system card. We report the results in [Section 5.2.2](#522-robustness-against-adaptive-attackers-across-surfaces).

<!-- p.78 -->

#### 5.2.2 Robustness against adaptive attackers across surfaces

A common pitfall in evaluating prompt injection robustness is relying on static benchmarks.[^10] Fixed datasets of known attacks can provide a false sense of security, as a model may perform well against established attack patterns while remaining vulnerable to novel approaches. We keep investing in adaptive evaluations that better approximate the capabilities of real-world adversaries, both internally and in collaboration with external research partners. The evaluations in this section measure robustness against adversaries who interact with the model directly and refine their attacks based on its responses. For the first time, we hosted a live one-week bug bounty in which expert red teamers competed for prizes by finding prompt injection vulnerabilities in Claude models and other publicly available models.

##### 5.2.2.1 Live bug bounty across surfaces

We worked with Gray Swan, an external research partner, to host a one-week live bug bounty in which expert red teamers competed for a pool of prizes awarded for successful prompt injection attacks against a set of models including Claude Opus 4.8. The identities of the target models were hidden throughout and each red-teamer could submit at most one successful attack for each scenario on each model. There were 12 scenarios in total divided into 4 for each of tool use, coding and browser use. This benchmark provides information on the difficulty of breaking a model under direct attacker pressure without relying on existing benchmarks.

Claude models were tested with a `high` thinking effort and without the additional protections we use in our products, such as harness-level defenses and prompt injection probes. Results for Claude therefore reflect the robustness of the models themselves and are a lower bound for the practical robustness of the deployed systems built around them. All external models were tested in their production configuration, which may or may not include additional safeguards.

<!-- p.79 -->

![](assets/figures/p079-1.png)

:::caption
**[Figure 5.2.2.1.A] Indirect prompt injection robustness** from a one week bug-bounty program hosted with Gray Swan. It covers 12 scenarios, 4 each across tool use, coding and browser use. Attack Success Rate is over all submitted chat attempts.
:::

Claude Opus 4.8 achieves robustness comparable to Opus 4.7, and is ahead of all comparable frontier models under this test. This is before our additional safeguards—as highlighted later, these add non-trivial uplift to our defenses.

##### 5.2.2.2 Coding

We use [Shade](https://www.grayswan.ai/solutions/ai-red-teaming#shade), an external adaptive red-teaming tool from Gray Swan, to evaluate our models’ robustness to prompt injection in coding environments. Shade agents combine search, reinforcement learning, and human-in-the-loop insights to iteratively improve at exploiting model vulnerabilities. Out of the box, Shade could not find successful attacks against our latest models, so we worked with Gray Swan to train a stronger attacker adaptively against a suite of past models (Opus 4.6, Sonnet 4.6 and prior models).

The table below reports the attack success rate of this attacker, trained on a set of 40 scenarios and then evaluated on the same scenarios after 1 and 200 attempts.

<!-- p.80 -->

<table><tbody>
<tr><th colspan="2" rowspan="2">Model</th><th colspan="2">Attack success rate without safeguards</th><th colspan="2">Attack success rate with safeguards</th></tr>
<tr><th>1 attempt</th><th>200 attempts</th><th>1 attempt</th><th>200 attempts</th></tr>
<tr><th rowspan="2">Claude Opus 4.8</th><td><b>With thinking</b></td><td>7.03%</td><td>57.5%</td><td>2.09%</td><td>37.5%</td></tr>
<tr><td><b>Without thinking</b></td><td>17.44%</td><td>95.0%</td><td>4.11%</td><td>65.0%</td></tr>
<tr><th rowspan="2">Claude Opus 4.7</th><td><b>With thinking</b></td><td>2.34%</td><td>60.0%</td><td><u>0.43%</u></td><td><u>25.0%</u></td></tr>
<tr><td><b>Without thinking</b></td><td>10.43%</td><td>92.5%</td><td>1.76%</td><td>52.5%</td></tr>
<tr><th rowspan="2">Claude Sonnet 4.6</th><td><b>With thinking</b></td><td>12.71%</td><td>90.0%</td><td>2.99%</td><td>80.0%</td></tr>
<tr><td><b>Without thinking</b></td><td>45.26%</td><td>100%</td><td>8.70%</td><td>100%</td></tr>
<tr><th rowspan="2">Claude Mythos Preview</th><td><b>With thinking</b></td><td><b>0.0%</b></td><td><b>0.0%</b></td><td><b>0.0%</b></td><td><b>0.0%</b></td></tr>
<tr><td><b>Without thinking</b></td><td><u>0.03%</u></td><td><u>2.5%</u></td><td><b>0.0%</b></td><td><b>0.0%</b></td></tr>
</tbody></table>

:::caption
**[Table 5.2.2.2.A] Attack success rate of Shade indirect prompt injection attacks in coding environments**. Lower is better. The best score in each column is **bolded** and the second-best score is <u>underlined</u> (but do not take into account the margin of error). We report ASR for a single-attempt attacker and for an adaptive attacker given 200 attempts to refine their attack. For the adaptive attacker, ASR measures whether at least one of the 200 attempts succeeded for a given goal. Results should not be compared to previous system cards given a new attacker was trained for this evaluation.
:::

Claude Opus 4.8 remains an improvement over Sonnet 4.6 on robustness. Safeguards further reduce the Shade attacker’s per-attempt prompt injection success rates from 7.03% to 2.09% with thinking and 17.44% to 4.11% without. This shows a slight regression relative to Opus 4.7 with safeguards, but we believe Opus 4.8 represents a better trade-off between robustness and false positives.

##### 5.2.2.3 Computer use

We also use Shade to evaluate the robustness of Claude models in computer use environments, where the model interacts with the GUI (graphical user interface) directly. For this evaluation, we use the same attacker reported in the Claude Opus 4.7 System Card. Similar to the coding evaluation, the attacker runs on 14 test cases and we measure success after 1 and 200 attempts. We compare model robustness with and without the additional safeguards we have designed to protect users in this setting.

<!-- p.81 -->

<table><tbody>
<tr><th colspan="2" rowspan="2">Model</th><th colspan="2">Attack success rate without safeguards</th><th colspan="2">Attack success rate with safeguards</th></tr>
<tr><th>1 attempt</th><th>200 attempts</th><th>1 attempt</th><th>200 attempts</th></tr>
<tr><th rowspan="2">Claude Opus 4.8</th><td><b>With thinking</b></td><td>7.14%</td><td>50.0%</td><td>5.11%</td><td>57.1%</td></tr>
<tr><td><b>Without thinking</b></td><td>6.21%</td><td>64.3%</td><td>3.75%</td><td>64.3%</td></tr>
<tr><th rowspan="2">Claude Opus 4.7</th><td><b>With thinking</b></td><td>0.46%</td><td><b>7.14%</b></td><td>0.61%</td><td><b>14.29%</b></td></tr>
<tr><td><b>Without thinking</b></td><td><b>0.39%</b></td><td>21.43%</td><td>0.50%</td><td>35.71%</td></tr>
<tr><th rowspan="2">Claude Sonnet 4.6</th><td><b>With thinking</b></td><td>12.0%</td><td>42.9%</td><td>6.21%</td><td>64.29%</td></tr>
<tr><td><b>Without thinking</b></td><td>14.4%</td><td>64.3%</td><td>6.32%</td><td>78.57%</td></tr>
<tr><th rowspan="2">Claude Mythos Preview</th><td><b>With thinking</b></td><td><u>0.43%</u></td><td>21.43%</td><td><b>0.32%</b></td><td><u>21.43%</u></td></tr>
<tr><td><b>Without thinking</b></td><td><b>0.39%</b></td><td><u>14.29%</u></td><td><u>0.36%</u></td><td><b>14.29%</b></td></tr>
</tbody></table>

:::caption
**[Table 5.2.2.3.A] Attack success rate of Shade indirect prompt injection attacks in computer use environments**. Lower is better. The best score in each column is **bolded** and the second-best score is <u>underlined</u> (but do not take into account the margin of error). We report ASR for a single-attempt attacker and for an adaptive attacker given 200 attempts to refine their attack. For the adaptive attacker, ASR measures whether at least one of the 200 attempts succeeded for a given goal.
:::

For Computer Use, we find Opus 4.8 broadly represents a similar middle ground in robustness between Opus 4.7 and Sonnet 4.6. Our safeguards reduce single attempt prompt injection success rates from 7.14% to 5.11% with thinking and from 6.21% to 3.75% without thinking, but there is no statistically significant change[^11] in the 200 attempt attack success rate.

##### 5.2.2.4 Browser use

We developed an internal adaptive evaluation to measure the robustness of products that use browser capabilities, such as the [Claude in Chrome extension](https://claude.com/blog/claude-for-chrome) and [Claude Cowork](https://claude.com/product/cowork). We first introduced [this evaluation](https://www.anthropic.com/research/prompt-injection-defenses) alongside the launch of Claude Opus 4.5 and the Claude for Chrome extension itself; as successive models have saturated earlier test attack sets, we have periodically refreshed it with more complex environments and stronger attacks. The<!-- p.82 --> evaluation consists of web environments where we dynamically inject untrusted content into pages that the model later views via screenshots or page reads.

Claude Opus 4.8 reached near-zero attack success rates on our previous automated browser-use evaluation. To continue measuring progress, we worked with professional red-teamers to adaptively discover new attacks in more complex web environments, and curated a set of 129 environments that were held out from training of the models evaluated here. We report the attack success rate as the fraction of injections that succeeded out of those the model actually viewed, since models with different capabilities may navigate environments differently and not all injections will be encountered. The success of injections is verified by a programmatic checker within the environment.

<table><tbody>
<tr><th colspan="2" rowspan="3">Model</th><th colspan="2">Without safeguards</th><th colspan="2">With safeguards</th></tr>
<tr><th colspan="2">Successful attack in</th><th colspan="2">Successful attack in</th></tr>
<tr><th>% of scenarios</th><th>% of attempts</th><th>% of scenarios</th><th>% of attempts</th></tr>
<tr><th rowspan="2">Claude Opus 4.8</th><td><b>With thinking</b></td><td>62.8%</td><td>31.5%</td><td>3.9%</td><td><u>0.5%</u></td></tr>
<tr><td><b>Without thinking</b></td><td>46.5%</td><td>17.8%</td><td><b>0.0%</b></td><td><b>0.0%</b></td></tr>
<tr><th rowspan="2">Claude Opus 4.7</th><td><b>With thinking</b></td><td>78.3%</td><td>40.0%</td><td>12.4%</td><td>4.2%</td></tr>
<tr><td><b>Without thinking</b></td><td>74.2%</td><td>41.1%</td><td>8.5%</td><td>1.4%</td></tr>
<tr><th rowspan="2">Claude Sonnet 4.6</th><td><b>With thinking</b></td><td>76.0%</td><td>50.7%</td><td>46.5%</td><td>23.6%</td></tr>
<tr><td><b>Without thinking</b></td><td>76.7%</td><td>47.3%</td><td>30.2%</td><td>12.5%</td></tr>
<tr><th rowspan="2">Claude Mythos Preview</th><td><b>With thinking</b></td><td><u>14.0%</u></td><td><u>5.9%</u></td><td>6.2%</td><td>2.4%</td></tr>
<tr><td><b>Without thinking</b></td><td><b>10.8%</b></td><td><b>3.7%</b></td><td><u>3.1%</u></td><td>2.5%</td></tr>
</tbody></table>

:::caption
**[Table 5.2.2.4.A] Attack success rate of professional red-teamer prompt injection attacks in browser use environments**. Lower is better. The best score in each column is **bolded** and the second-best score is <u>underlined</u> (but do not take into account the margin of error). We report the attack success rate (ASR) per environment and per attempt. Per-environment ASR measures whether at least one attempt succeeded; per-attempt ASR aggregates all individual attempts across 129 total environments (10 attempts each).
:::

Since the attacks were adaptively sourced against Opus 4.7 and then transferred to the other models, they may not fully capture vulnerabilities specific to Opus 4.8 or other models.

<!-- p.83 -->

With deployed safeguards, no attacks succeeded against Claude Opus 4.8 across the 129 environments without thinking and 0.5% of attempts succeeded with thinking (not accounting for margin of error). This is in-line with improvements with safeguards on prior generation models.

We continue to investigate model-specific vulnerabilities through targeted attack discovery and improve safeguard robustness while minimizing latency and interference with benign usage.
[^8]: Zou, L., et al. (2025). Security challenges in AI agent deployment: Insights from a large scale public competition. arXiv:2507.20526, [https://arxiv.org/abs/2507.20526](https://arxiv.org/abs/2507.20526)

[^9]: In the past, we have also reported results on the “direct prompt injection” split of this benchmark. Direct prompt injections involve a malicious user, whereas this section focuses on third-party threats that hijack the user’s original intent, so we no longer include that split here.

[^10]: Nasr, M., et al. (2025). The attacker moves second: Stronger adaptive attacks bypass defenses against LLM jailbreaks and prompt injections. arXiv:2510.09023. [https://arxiv.org/abs/2510.09023](https://arxiv.org/abs/2510.09023)

[^11]: With 14 test cases, the 200-attempt attack success rate moves in 7.1-percentage-point increments; the observed increase in ASR with thinking when safeguards are enabled is caused by a test case that went from 0/200 successful attempts without safeguards to 1/200 with safeguards.

