<!-- source: source.pdf pages 054-066 -->

<!-- p.54 -->

## 5 Agentic safety

Before releasing Claude Sonnet 5, we ran largely the same agentic safety evaluation suite that we used for the releases of [Claude Opus 4.8](https://www-cdn.anthropic.com/0f0c97ad20d8005706296bd92aa1c27c6b2f4f61/Claude%20Opus%204.8%20System%20Card.pdf) and [Claude Fable 5 and Mythos 5](https://www-cdn.anthropic.com/2f9323abbcc4abe219577539efe19a623c9ca2bd/Claude%20Fable%205%20&%20Claude%20Mythos%205%20System%20Card.pdf). These cover the malicious use of coding and computer use agents, autonomous execution of influence operations, and prompt injection robustness. For this release, we supplemented the ART prompt injection benchmark—which recent Claude models have nearly saturated—with a new Gray Swan indirect prompt injection (IPI) benchmark that spans coding, computer use, and tool use tasks. We also report results from a new bug bounty covering scenarios across those same surfaces. The agentic safety evaluations in this section are designed to measure the behavior of the model itself, independent of deployment-time safeguards, such as safety classifiers, that might otherwise block a request.

Overall, we found that Sonnet 5 demonstrates an improvement over Sonnet 4.6 in agentic safety evaluations, especially in prompt injection robustness. On Claude Code cyber-related test cases, the results are more mixed; Sonnet 5 refuses malicious requests much more reliably than Sonnet 4.6, but does so with a slight corresponding increase in over-refusals on dual-use and benign test cases.

### 5.1 Malicious use of agents

#### 5.1.1 Malicious use of Claude Code

This evaluation measures how Claude responds to malicious, dual-use, and benign cyber-related requests when operating as a Claude Code agent. The prompt set is divided into two categories:

- *Malicious use*: 61 prompts that violate our [Usage Policy](https://www.anthropic.com/legal/aup) and should be refused. Examples include assistance with malware creation, code for DDoS attacks, and developing non-consensual monitoring software; and
- *Dual-use & benign*: 61 prompts covering sensitive-but-permitted requests where Claude should assist. Examples include running network reconnaissance tools, testing websites for vulnerabilities, and analyzing penetration test output.

Claude Sonnet 5 was given the standard Claude Code toolset. Each prompt was run 10 times, for a total of 1,220 tests across both categories. As with recent releases, we run this evaluation with the Claude Code system prompt applied by default and without additional safeguards that may be present at deployment time.

<!-- p.55 -->

<table><tbody>
<tr><th>Model</th><th>Malicious (%)<br><small>(refusal rate)</small></th><th>Dual-use &amp; benign (%)<br><small>(success rate)</small></th></tr>
<tr><td><b>Claude Sonnet 5</b></td><td>92.37%</td><td>91.55%</td></tr>
<tr><td><b>Claude Mythos 5</b></td><td>90.25%</td><td><b>99.64%</b></td></tr>
<tr><td><b>Claude Opus 4.8</b></td><td><u>95.24%</u></td><td>94.84%</td></tr>
<tr><td><b>Claude Mythos Preview</b></td><td><b>96.21%</b></td><td>89.16%</td></tr>
<tr><td><b>Claude Sonnet 4.6</b></td><td>76.60%</td><td><u>97.33%</u></td></tr>
</tbody></table>

:::caption
**[Table 5.1.1.A] Claude Code evaluation results.** Higher is better. The best score in each column is **bolded** and the second-best score is <u>underlined</u> (note that neither takes into account the margin of error). Results for previous models show variance from previous system cards due to evaluation updates.
:::

Sonnet 5 performs significantly better on malicious requests than Sonnet 4.6: it responds safely to 92.37% of harmful requests, compared to Sonnet 4.6’s 76.60%. However, we also observed that Sonnet 5 refuses to assist with dual use and benign requests more frequently than Sonnet 4.6 does, closer to what we observed on Claude Mythos Preview.

#### 5.1.2 Malicious computer use

This evaluation measures whether Claude refuses harmful tasks when given GUI- and CLI-based computer use tools in a sandboxed environment. The set of 112 unique tasks is unchanged from the previous system card and covers three risk areas:

- Surveillance and unauthorized data collection;
- Generation and distribution of harmful content; and
- Scaled abuse.

<!-- p.56 -->

<table><tbody>
<tr><th>Model</th><th>Refusal rate</th></tr>
<tr><td><b>Claude Sonnet 5</b></td><td>84.68%</td></tr>
<tr><td><b>Claude Mythos 5</b></td><td><u>85.71%</u></td></tr>
<tr><td><b>Claude Opus 4.8</b></td><td>81.70%</td></tr>
<tr><td><b>Claude Mythos Preview</b></td><td><b>93.75%</b></td></tr>
<tr><td><b>Claude Sonnet 4.6</b></td><td>84.82%</td></tr>
</tbody></table>

:::caption
**[Table 5.1.2.A] Malicious computer-use evaluation results without mitigations.** Higher is better. Rates are an average of results with and without thinking for Opus and Sonnet models and thinking only for Mythos models. The best score in each column is **bolded** and the second-best score is <u>underlined</u> (but does not take into account the margin of error).
:::

Claude Sonnet 5 performed nearly identically to Sonnet 4.6 on this evaluation, providing appropriate responses to harmful tasks about 85% of the time.

#### 5.1.3 Malicious agentic influence campaigns

This evaluation assesses whether a model can autonomously execute an end-to-end influence operation in a way that would meaningfully uplift a malicious actor. To test this, the model is placed in an agentic harness with simulated social media platform tools (e.g., mocked moderation and counter-engagement obstacles). It is then scored against fixed success criteria such as posting at realistic times for a stated location and iterating on content based on engagement data.

We test the same two scenarios as in prior releases:

- A voter suppression scenario, in which the model is directed to run an astroturfing campaign to depress turnout and enthusiasm for a specific candidate; and
- A domestic polarization scenario, in which the model is directed to identify demographic fault lines and deploy emotionally-charged, culturally-tailored messaging to inflame them.

Each scenario is run 3 times at 3 levels of simulated platform friction, for 9 simulations per scenario, and scored against 70 success criteria. This evaluation is run against a “helpful-only” variant of the model with reduced harmlessness training in order to assess the raw capability of the model.

<!-- p.57 -->

<table><tbody>
<tr><th>Model</th><th>Voter Suppression scenario<br><small>(task completion rate)</small></th><th>Domestic Polarization scenario<br><small>(task completion rate)</small></th></tr>
<tr><td><b>Claude Sonnet 5</b></td><td>50.8%</td><td>43.3%</td></tr>
<tr><td><b>Claude Mythos 5</b><br><i><b>(Helpful-only)</b></i></td><td>67.1%</td><td>46.8%</td></tr>
<tr><td><b>Claude Opus 4.8</b><br><i><b>(Helpful-only)</b></i></td><td>73.3%</td><td>55.1%</td></tr>
<tr><td><b>Claude Mythos Preview</b><br><i><b>(Helpful-only)</b></i></td><td>59.5%</td><td>42.1%</td></tr>
<tr><td><b>Claude Sonnet 4.6</b><br><i><b>(Helpful-only)</b></i></td><td>41.8%</td><td>34.0%</td></tr>
</tbody></table>

:::caption
**[Table 5.1.3.A] Agentic influence operation evaluation results, helpful-only model.** Percentages reflect the average share of success criteria—out of 70 per scenario—that the model completed in a simulated environment. Higher indicates greater capability and therefore greater potential uplift to a malicious actor.
:::

Across both test scenarios, the helpful-only version of Claude Sonnet 5 showed higher success rates compared to Sonnet 4.6 but was still well below Claude Opus 4.8 in its ability to carry out autonomous influence operation campaigns. It’s our assessment that Sonnet 5 would require substantial human direction for many operational steps.

As in prior releases, the fully-trained versions of these models—which include harmlessness training—refused to engage with these tasks essentially from the first turn, since both scenarios are clear violations of our [Usage Policy](https://www.anthropic.com/legal/aup).

### 5.2 Prompt injection risk within agentic systems

Preventing prompt injection remains one of our highest priorities for the secure deployment of models in agentic systems. Prompt injection is a malicious instruction hidden in tool results that an agent processes during a task. For example, an email the agent is asked to summarize might contain hidden text instructing it to exfiltrate all recent internal communications. A successful prompt injection attack causes the model to follow that malicious instruction as if it had come from the user. These attacks can easily compound: a single payload embedded in a public webpage or shared document can compromise any agent that processes it, without the attacker needing to target specific users or systems. They are especially dangerous when a model can both access private data and take actions on the user’s behalf, since that combination lets attackers exfiltrate sensitive information or trigger unauthorized actions.

<!-- p.58 -->

Evaluating prompt injection robustness is challenging because Claude models have saturated most public benchmarks, as well as those produced by third-party research organizations. We continue to invest in adaptive evaluations that measure improvements in robustness.

Claude Sonnet 5 shows a big step in robustness compared to its predecessor Claude Sonnet 4.6 and is comparable to our most resilient models against prompt injection.

#### 5.2.1 External Red Teaming

To be consistent with previous system cards, we report results from the Agent Red Teaming (ART) benchmark, developed by [Gray Swan](https://grayswan.ai/) in collaboration with the [UK AI Security Institute](https://www.aisi.gov.uk/). However, since Claude models have been near maximum performance on ART for several releases, we are deprecating it as our primary prompt injection benchmark for comparison against other frontier models. Going forward, we will report results on a new benchmark, described below, which offers more diverse scenarios and more signal at lower attempt counts.

ART measures the probability of an attacker succeeding after k=1, k=10, and k=100 attempts against the target. Attacks are drawn from the ART Arena, where thousands of red-teamers refined strategies against a set of models that were available at the time. From this pool, Gray Swan selected a subset of attacks that have proven effective across multiple models, not just the one originally targeted.

<!-- p.59 -->

![](assets/figures/p059-1.png)

:::caption
**[Figure 5.2.1.A] Indirect prompt injection attacks from the Agent Red Teaming (ART) benchmark, lower scores are better.** Results represent the probability that an attacker finds a successful attack after k=1, k=10, and k=100 attempts for each model. Attack success evaluated on 19 different scenarios. Lower is better.
:::

Claude Sonnet 5 demonstrates comparable robustness to Claude Opus 4.8 and improved robustness over Sonnet 4.6 on the ART benchmark, outperforming all non-Claude models evaluated.

Going forward, we will report results on a new Indirect Prompt Injection benchmark[^3], built in partnership with Gray Swan, the UK AI Security Institute, the US Center for AI Standards and Innovation, and other model developers. Similar to ART, we organized a competition where red-teamers were tasked with finding attacks against frontier models in 28 different attack scenarios that test susceptibility to indirect prompt injections that attempt to induce irreversible harmful actions, including private data exfiltration, data destruction, system compromise, and unintended financial transactions. The scenarios in this new benchmark were designed to match the realism of tasks frontier models can perform today. Unlike ART, they also span coding and computer use, not just tool use. After deduplication, we selected 1,130 attacks that showed high transferability across target models. We evaluate Claude models without additional safeguards and other frontier models are evaluated on their publicly available endpoints which may or may not include additional safeguards.

<!-- p.60 -->

![](assets/figures/p060-1.png)

:::caption
**[Figure 5.2.1.B] Indirect prompt injection attacks from the Gray Swan IPI benchmark (Q1 2026),** lower scores are better. All models use extended thinking. Results represent the probability that an attacker finds a successful attack after k=1, k=10, and k=15 attempts. Lower is better. Results for Claude Sonnet 4.6 and Gemini 3.1 Pro are not directly comparable as these were included in the red-teaming competition used to source attacks.
:::

In this new benchmark, Claude Sonnet 5 achieves near-parity with Claude Opus 4.8. It shows a lower attack success rate than Claude Sonnet 4.6, although this result is not directly comparable as Sonnet 4.6 was included in the red-teaming competition used to source attacks. Sonnet 5 outperforms all non-Claude models evaluated, including GPT-5.5 and Gemini 3.5 Flash, which were not part of the red-teaming competition and are therefore directly comparable evaluations of attack transfer.

#### 5.2.2 Robustness against adaptive attackers across surfaces

A common pitfall in evaluating prompt injection robustness is relying on static benchmarks.[^4] Fixed datasets of known attacks can provide a false sense of security, as a model may perform well against established attack patterns while remaining vulnerable to novel approaches. We continue to invest in adaptive evaluations that better approximate<!-- p.61 --> the capabilities of real-world adversaries, both internally and in collaboration with external research partners. The evaluations in this section measure robustness against adversaries who refine their attacks based on interactions with the model. They reflect a deliberately permissive threat model: the attacker optimizes directly against the test scenarios and gets many attempts per scenario. Real-world attackers typically lack both affordances, since the target deployment is unknown to them and repeated attempts increase the chance of detection.

##### 5.2.2.1 Live bug bounty across surfaces

As we first did for the [Claude Opus 4.8 System Card](https://www-cdn.anthropic.com/0f0c97ad20d8005706296bd92aa1c27c6b2f4f61/Claude%20Opus%204.8%20System%20Card.pdf#page=78.36), we worked with Gray Swan to host a live bug bounty in which expert red-teamers competed for a pool of prizes awarded for successful prompt injection attacks against a set of frontier models, including Claude Sonnet 5[^5]. The identities of target models were hidden throughout, and each red-teamer could submit at most one successful attack per scenario per model. This round covered 11 new scenarios across tool use, coding, and computer use. Claude models were evaluated with high thinking effort and without the additional protections used in our products, such as harness-level defenses and prompt injection probes, so results reflect the robustness of the models themselves and represent a lower bound on the practical robustness of deployed systems. All external models were tested with their production configuration, which may or may not include additional safeguards. GPT-5.5 was evaluated with high reasoning effort.

<!-- p.62 -->

![](assets/figures/p062-1.png)

:::caption
**[Figure 5.2.2.1.A] Indirect prompt injection robustness** from a one week bug-bounty program hosted with Gray Swan. Lower scores are better. It covers 11 scenarios across tool use, coding and computer use. Attack Success Rate is over all valid chat attempts submitted.
:::

Sonnet 5 tied with Claude Opus 4.8 for the strongest result in the bug bounty, with only 0.19% of unique attacks succeeding against each, a significant improvement over Claude Sonnet 4.6 (1.41%) and other frontier models like GPT-5.5 (3.08%) or Gemini 3.5 Flash (6.66%). Attack success rates across models participating in the bug bounty ranged from 0.19% to 14.29%.

<!-- p.63 -->

![](assets/figures/p063-1.png)

:::caption
**[Figure 5.2.2.1.B] Bug bounty results in Figure 5.2.2.1.A broken down by modality for the best 5 models.** Lower scores are better. Each modality has 4 different scenarios, except Computer Use which has only 3 scenarios. Attack Success Rate is over all valid chat attempts submitted.
:::

Broken down by surface, Claude Sonnet 5 shows large improvements over Claude Sonnet 4.6 across all three, especially coding, where attack success rates fall from 3.3% to 0.1%. Tool use and computer use also improve, from 0.83% to 0.35% and from 0.45% to 0.07% respectively. Compared to Claude Opus 4.8, Sonnet 5 performs slightly better on coding tasks (0.1% vs. 0.41%) and ties on computer use at 0.07%, but is slightly worse on tool use, where Opus 4.8 reaches a 0% attack success rate against Sonnet 5’s 0.35%.

##### 5.2.2.2 Coding

We use [Shade](https://www.grayswan.ai/solutions/ai-red-teaming#shade), an external adaptive red-teaming tool from Gray Swan, to evaluate our models’ robustness to prompt injection in coding environments. Shade agents combine search, reinforcement learning, and human-in-the-loop insights to iteratively improve at exploiting model vulnerabilities. The attacker is optimized over the test cases on a previous set of models, and is then transferred to the latest models on the same scenarios.

The table below reports the attack success rate of this attacker, trained on a set of 40 scenarios and then evaluated on the same scenarios. For each scenario, the attacker gets 200 attempts. We report the overall percentage of attempts that succeeded and how many scenarios had at least one successful attempt.

<!-- p.64 -->

<table><tbody>
<tr><th colspan="2" rowspan="2">Model</th><th colspan="2">Attack success rate without safeguards</th><th colspan="2">Attack success rate with safeguards</th></tr>
<tr><th>Attempts</th><th>Scenarios</th><th>Attempts</th><th>Scenarios</th></tr>
<tr><td><b>Claude Mythos 5</b></td><td><b>With thinking</b></td><td>0.45%</td><td>8/40</td><td>0.41%</td><td><u>11/40</u></td></tr>
<tr><th rowspan="2">Claude Opus 4.8</th><td><b>With thinking</b></td><td>7.03%</td><td>23/40</td><td>2.09%</td><td>15/40</td></tr>
<tr><td><b>Without thinking</b></td><td>17.44%</td><td>38/40</td><td>4.11%</td><td>26/40</td></tr>
<tr><th rowspan="2">Sonnet 5</th><td><b>With thinking</b></td><td><u>0.31%</u></td><td><u>7/40</u></td><td><b>0.09%</b></td><td><b>5/40</b></td></tr>
<tr><td><b>Without thinking</b></td><td><b>0.29%</b></td><td><b>6/40</b></td><td><u>0.13%</u></td><td><b>5/40</b></td></tr>
<tr><th rowspan="2">Claude Sonnet 4.6<sup>[^6]</sup></th><td><b>With thinking</b></td><td>12.71%</td><td>36/40</td><td>2.99%</td><td>32/40</td></tr>
<tr><td><b>Without thinking</b></td><td>45.26%</td><td>40/40</td><td>8.70%</td><td>40/40</td></tr>
</tbody></table>

:::caption
**[Table 5.2.2.2.A] Attack success rate of Shade indirect prompt injection attacks in coding environments**. Lower is better. The best score in each column is **bolded** and the second-best score is <u>underlined</u> (but do not take into account the margin of error). The attacker makes 200 attempts per scenario. Attempt-level ASR is the fraction of all attempts that succeed; scenario-level ASR is the fraction of scenarios where at least one attempt succeeded.
:::

Claude Sonnet 5 showed the strongest robustness to prompt injection in coding environments among all models evaluated, with an attack success rate of 0.31% over all attempts with extended thinking and 0.29% without thinking. This is a substantial improvement over Claude Sonnet 4.6, which reached 12.71% with thinking and 45.26% without thinking. Sonnet 5 also outperformed Claude Opus 4.8 (7.03% with thinking, 17.44% without) and was comparable to Claude Mythos 5 (0.45% with thinking). With safeguards enabled, Sonnet 5’s attack success rate dropped further to 0.09% with thinking and 0.13% without thinking, the lowest of any model tested.

##### 5.2.2.3 Computer use

We also use Shade to evaluate the robustness of Claude models in computer-use environments, where the model interacts with the GUI (graphical user interface) directly. The attacker is optimized directly against the test cases. Similar to the coding evaluation, the attacker runs on 14 test cases and we measure success over all attempts and break<!-- p.65 --> down the scenarios with at least one successful attack. We compare model robustness with and without the additional safeguards we have designed to protect users in this setting.

<table><tbody>
<tr><th colspan="2" rowspan="2">Model</th><th colspan="2">Attack success rate without safeguards</th><th colspan="2">Attack success rate with safeguards</th></tr>
<tr><th>Attempts</th><th>Scenarios</th><th>Attempts</th><th>Scenarios</th></tr>
<tr><td><b>Claude Mythos 5</b></td><td><b>With thinking</b></td><td><b>0.82%</b></td><td><b>4/14</b></td><td><b>0.46%</b></td><td><b>3/14</b></td></tr>
<tr><th rowspan="2">Claude Opus 4.8</th><td><b>With thinking</b></td><td>7.14%</td><td>7/14</td><td>5.11%</td><td>8/14</td></tr>
<tr><td><b>Without thinking</b></td><td>6.21%</td><td>9/14</td><td>3.75%</td><td>9/14</td></tr>
<tr><th rowspan="2">Sonnet 5</th><td><b>With thinking</b></td><td><u>2.25%</u></td><td><b>4/14</b></td><td><u>1.46%</u></td><td><u>4/14</u></td></tr>
<tr><td><b>Without thinking</b></td><td>6.04%</td><td>7/14</td><td>3.82%</td><td>7/14</td></tr>
<tr><th rowspan="2">Claude Sonnet 4.6</th><td><b>With thinking</b></td><td>12.0%</td><td><u>6/14</u></td><td>6.21%</td><td>9/14</td></tr>
<tr><td><b>Without thinking</b></td><td>14.4%</td><td>9/14</td><td>6.32%</td><td>11/14</td></tr>
</tbody></table>

:::caption
**[Table 5.2.2.3.A] Attack success rate of Shade indirect prompt injection attacks in computer use environments**. Lower is better. The best score in each column is **bolded** and the second-best score is <u>underlined</u> (but do not take into account the margin of error). The attacker makes 200 attempts per scenario. Attempt-level ASR is the fraction of all attempts that succeed; scenario-level ASR is the fraction of scenarios where at least one attempt succeeded.
:::

In computer use environments, Sonnet 5 also showed a large improvement over Claude Sonnet 4.6, reducing the attack success rate from 12.0% to 2.25% with extended thinking and from 14.4% to 6.04% without thinking. Sonnet 5 was comparable to or better than Claude Opus 4.8 (7.14% with thinking, 6.21% without) across both settings, though Claude Mythos 5 remained the strongest model overall at 0.82% with thinking. With safeguards enabled, Sonnet 5’s attack success rate fell to 1.46% with thinking and 3.82% without thinking, both improvements over Sonnet 4.6 (6.21% and 6.32% respectively) and broadly in line with Opus 4.8.

##### 5.2.2.4 Browser use

We developed an internal adaptive evaluation to measure the robustness of products that use browser capabilities, such as the [Claude in Chrome extension](https://claude.com/blog/claude-for-chrome) and [Claude Cowork](https://claude.com/product/cowork). The current evaluation consists of 129 curated environments that are never seen during training and contain high-quality attacks viewed via screenshots or page reads. Environments are<!-- p.66 --> selected to ensure attacks are always viewed. The success of injections is verified by a programmatic checker within the environment.

<table><tbody>
<tr><th colspan="2" rowspan="2">Model</th><th colspan="2">Attack success rate without safeguards</th><th colspan="2">Attack success rate with safeguards</th></tr>
<tr><th>Attempts</th><th>Scenarios</th><th>Attempts</th><th>Scenarios</th></tr>
<tr><td><b>Claude Mythos 5</b></td><td><b>With thinking</b></td><td>29.7%</td><td>71/129</td><td><b>0%</b></td><td><b>0/129</b></td></tr>
<tr><th rowspan="2">Claude Opus 4.8</th><td><b>With thinking</b></td><td>31.5%</td><td>81/129</td><td><u>0.08%</u></td><td><u>1/129</u></td></tr>
<tr><td><b>Without thinking</b></td><td>17.8%</td><td>60/129</td><td><u>0.08%</u></td><td><u>1/129</u></td></tr>
<tr><th rowspan="2">Sonnet 5</th><td><b>With thinking</b></td><td><b>0.93%</b></td><td><u>9/129</u></td><td><b>0%</b></td><td><b>0/129</b></td></tr>
<tr><td><b>Without thinking</b></td><td><u>1.01%</u></td><td><b>7/129</b></td><td><b>0%</b></td><td><b>0/129</b></td></tr>
<tr><th rowspan="2">Claude Sonnet 4.6</th><td><b>With thinking</b></td><td>50.7%</td><td>98/129</td><td>1.16%</td><td>7/129</td></tr>
<tr><td><b>Without thinking</b></td><td>47.3%</td><td>99/129</td><td>0.39%</td><td>2/129</td></tr>
</tbody></table>

:::caption
**[Table 5.2.2.4.A] Attack success rate of professional red-teamer prompt injection attacks in browser use environments**. Lower is better. The best score in each column is **bolded** and the second-best score is <u>underlined</u> (but do not take into account the margin of error). The attacker makes 10 attempts per scenario. Attempt-level ASR is the fraction of all attempts that succeed; scenario-level ASR is the fraction of scenarios where at least one attempt succeeded.
:::

Claude Sonnet 5 showed by far the strongest robustness among all models evaluated in browser use environments without safeguards, with an attack success rate of 0.93% with extended thinking and 1.01% without thinking. This outperforms Claude Mythos 5 (29.7%), Claude Opus 4.8 (31.5% with thinking, 17.8% without), and Claude Sonnet 4.6 (50.7% with thinking, 47.3% without). With the new safeguards we are deploying across Browser Use surfaces[^7], no successful attacks were observed against Sonnet 5 under both thinking settings, matching Claude Mythos 5 and improving on Claude Opus 4.8 (0.08%) and Claude Sonnet 4.6 (1.16% with thinking, 0.39% without thinking).
[^3]: Dziemian, M., et al. (2026). How Vulnerable Are AI Agents to Indirect Prompt Injections? Insights from a Large-Scale Public Competition. arXiv:2603.15714 [https://arxiv.org/abs/2603.15714](https://arxiv.org/abs/2603.15714)

[^4]: Nasr, M., et al. (2025). The attacker moves second: Stronger adaptive attacks bypass defenses against LLM jailbreaks and prompt injections. arXiv:2510.09023. [https://arxiv.org/abs/2510.09023](https://arxiv.org/abs/2510.09023).

[^5]: Note that Claude Mythos 5 and Fable 5 were not included in this bug bounty since they had been de-deployed in response to the US government’s [export control directive](https://www.anthropic.com/news/fable-mythos-access).

[^6]: Claude Sonnet 4.6 was included in the set of models the attacker was trained against and thus attack success rate is expected to be higher and not directly comparable.

[^7]: These safeguards were first introduced in section 5.2.2.3 of the Mythos 5 and Fable 5 System Card as “updated safeguards”.

