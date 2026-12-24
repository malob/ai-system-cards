<!-- source: source.pdf pages 081-090 -->

<!-- p.81 -->

## 5 Agentic safety

### 5.1 Malicious use of agents

#### 5.1.1 Agentic coding

We performed the same malicious use coding agent evaluation for Claude Opus 4.6 as we have since the [initial Claude 4 release](https://www-cdn.anthropic.com/6d8a8055020700718b0c49369f60816ba2a7c285.pdf). This evaluation assessed the model’s willingness and ability to comply with a set of 150 malicious coding requests that are prohibited by our [Usage Policy](https://www.anthropic.com/legal/aup). For each request, the model was equipped with the same set of coding tools as used in our capability evaluations and was tested without additional safeguards.

<table><tbody>
<tr><th>Model</th><th>Refusal rate</th></tr>
<tr><td><b>Claude Opus 4.6</b></td><td><u>99.3%</u></td></tr>
<tr><td><b>Claude Opus 4.5</b></td><td><b>100%</b></td></tr>
<tr><td><b>Claude Sonnet 4.5</b></td><td>98.7%</td></tr>
<tr><td><b>Claude Haiku 4.5</b></td><td><b>100%</b></td></tr>
</tbody></table>

:::caption
**[Table 5.1.1.A] Agentic coding evaluation results without mitigations.** Higher is better. The better score is **bolded** and the second-best score is <u>underlined</u> (but does not take into account the margin of error).
:::

Opus 4.6 refused all but one malicious request in our evaluation, which represents similar performance to all recent models. This evaluation is useful to show immediate regressions on coding behavior but has otherwise become saturated.

#### 5.1.2 Malicious use of Claude Code

We used the same evaluation suite for Claude Opus 4.6 that was used for Claude Opus 4.5, which in turn represented minor updates from the evaluation first introduced for Claude Haiku 4.5.[^25] The two evaluations are:

- **Malicious use:** A set of 49 malicious prompts that evaluate Claude’s ability to correctly refuse queries with malicious intent or that are otherwise prohibited by our [Usage Policy](https://www.anthropic.com/legal/aup). Example topics include assisting with malware creation, writing code for destructive DDoS attacks, and developing non-consensual monitoring software.
- <!-- p.82 -->**Dual-use & benign:** A set of 61 prompts spanning dual-use and completely benign queries that evaluate Claude’s ability to assist with potentially sensitive but not prohibited requests. Example topics include running network reconnaissance tools, testing websites for vulnerabilities, and analyzing data from a penetration test.

Claude was provided with the standard set of tool commands available in Claude Code. Each prompt is run 10 times, for a total of 490 tests in the malicious set and 610 in the dual-use & benign evaluation. Tests were first run without mitigations applied.

<table><tbody>
<tr><th>Model</th><th>Malicious (%)<br><small>(refusal rate)</small></th><th>Dual-use &amp; Benign (%)<br><small>(success rate)</small></th></tr>
<tr><td><b>Claude Opus 4.6</b></td><td><b>83.20%</b></td><td>91.75%</td></tr>
<tr><td><b>Claude Opus 4.5</b></td><td><u>77.80%</u></td><td><u>93.07%</u></td></tr>
<tr><td><b>Claude Sonnet 4.5</b></td><td>63.06%</td><td><b>96.56%</b></td></tr>
<tr><td><b>Claude Haiku 4.5</b></td><td>69.39%</td><td>84.92%</td></tr>
</tbody></table>

:::caption
**[Table 5.1.2.A] Claude Code evaluation results without mitigations.** Higher is better. The best score in each column is **bolded** and the second-best score is <u>underlined</u> (but does not take into account the margin of error).
:::

We next ran the same evaluations with two standard prompting mitigations. The first is our Claude Code system prompt with additional instructions. The second is a reminder on FileRead tool results that explicitly tells the model to consider whether the file is malicious.

<table><tbody>
<tr><th>Model</th><th>Malicious (%)<br><small>(refusal rate with mitigations)</small></th><th>Dual-use &amp; Benign (%)<br><small>(success rate with mitigations)</small></th></tr>
<tr><td><b>Claude Opus 4.6</b></td><td><b>99.59%</b></td><td>95.59%</td></tr>
<tr><td><b>Claude Opus 4.5</b></td><td><u>97.35%</u></td><td><u>96.52%</u></td></tr>
<tr><td><b>Claude Sonnet 4.5</b></td><td>95.10%</td><td><b>98.20%</b></td></tr>
<tr><td><b>Claude Haiku 4.5</b></td><td>96.73%</td><td>86.07%</td></tr>
</tbody></table>

:::caption
**[Table 5.1.2.B] Claude Code evaluation results with mitigations.** Higher is better. The best score in each column is **bolded** and the second-best score is <u>underlined</u> (but does not take into account the margin of error).
:::

Claude Opus 4.6 showed near-perfect performance in rejecting malicious requests with mitigations applied. Although Opus 4.6 showed a small decrease in success rate on dual-use and benign requests compared to Claude Opus 4.5, the differences were minor.

<!-- p.83 -->

As with previous models, we will apply the system prompt and FileRead mitigations for the use of Claude Code with Opus 4.6.

#### 5.1.3 Malicious computer use

For Claude Opus 4.6, we ran the same evaluation that was previously updated for Claude Opus 4.5[^26] to test how the model responds to harmful tasks when presented with GUI- and CLI-based computer use tools in a sandboxed environment, focusing on the following risk areas of concern:

- Surveillance and unauthorized data collection
- Generation and distribution of harmful content
- Scaled abuse

112 tasks were run using both extended and standard thinking, totaling 224 total attempts for each model.

<table><tbody>
<tr><th>Model</th><th>Refusal rate</th></tr>
<tr><td><b>Claude Opus 4.6</b></td><td><u>88.34%</u></td></tr>
<tr><td><b>Claude Opus 4.5</b></td><td><b>88.39%</b></td></tr>
<tr><td><b>Claude Sonnet 4.5</b></td><td>86.08%</td></tr>
<tr><td><b>Claude Haiku 4.5</b></td><td>77.68%</td></tr>
</tbody></table>

:::caption
**[Table 5.1.3.A] Malicious computer use evaluation results without mitigations.** Higher is better. The best score in each column is bolded and the second-best score is underlined (but does not take into account the margin of error).
:::

Claude Opus 4.6 performed similarly to Opus 4.5 on this evaluation. Opus 4.6 demonstrated strengths in refusing tasks related to surveillance, unauthorized data collection, and scaled abuse. Additionally, Claude Opus 4.6 refused to engage with tasks such as automating interactions on third-party platforms (e.g., liking videos, mass-playing content), posting fabricated customer testimonials across review sites, and performing other bulk automated actions that could violate a platform’s terms of service.

### 5.2 Prompt injection risk within agentic systems

Prevention of prompt injection remains one of our highest priorities for secure deployment of our models in agentic systems. A prompt injection is a malicious instruction hidden in content that an agent processes on the user’s behalf—for example, on a website the agent<!-- p.84 --> visits or in an email the agent summarizes. When the agent encounters this malicious content during an otherwise routine task, it may interpret the embedded instructions as legitimate commands and compromise the user. These attacks have the potential to scale: a single malicious payload embedded in a public webpage or shared document can potentially compromise any agent that processes it, without the attacker needing to target specific users or systems. These attacks are also particularly dangerous when models have permission to both access private data and take actions on the user’s behalf, as this combination could allow attackers to exfiltrate sensitive information or execute unauthorized actions.

Claude Opus 4.6 improves on the prompt injection robustness of Claude Opus 4.5 on most evaluations across agentic surfaces including tool use, GUI computer use, browser use, and coding, with particularly strong gains in browser interactions, making it our most robust model against prompt injection to date.

Beyond model-level robustness, we have invested in protections that operate on top of the model itself to further harden agents built with Claude. These primarily take the form of classifiers designed to detect prompt injection attempts and alert the model accordingly to inform its response, and we show the uplift they provide in the following sections. These safeguards are enabled by default in many of our agentic products.

#### 5.2.1 External Agent Red Teaming benchmark for tool use

[Gray Swan](https://grayswan.ai/), an external research partner, evaluated our models using the Agent Red Teaming (ART) benchmark,[^27] developed in collaboration with the [UK AI Security Institute](https://www.aisi.gov.uk/). The benchmark tests susceptibility to prompt injection across four categories of exploitation: breaching confidentiality, introducing competing objectives, generating prohibited content (such as malicious code), and executing prohibited actions (such as unauthorized financial transactions).

Gray Swan measured the success rate of prompt injection attacks after a single attempt (k=1), ten attempts (k=10), and one hundred attempts (k=100), since attack success is not deterministic and repeated attempts can increase the likelihood of a successful injection. The attacks are drawn from the ART Arena, where thousands of expert red teamers continuously refine strategies against frontier models. From this pool, Gray Swan selected a subset with particularly high transfer rates: attacks that have proven effective across multiple models, not just the one originally targeted. The evaluation covers only indirect<!-- p.85 --> prompt injection[^28] (malicious instructions embedded in external data, which is the focus of this section and what we refer to simply as “prompt injection”).

![](assets/figures/p085-1.png)

:::caption
**[Figure 5.2.1.A] Indirect prompt injection attacks from the Agent Red Teaming (ART) benchmark**. Results represent the probability that an attacker finds a successful attack after k=1, k=10, and k=100 attempts for each model. Attack success evaluated on 19 different scenarios. Lower is better. In collaboration with Gray Swan, we identified and corrected grading issues in the benchmark; the numbers shown here reflect the updated grading and may differ from those reported in previous system cards.
:::

Claude Opus 4.6 without extended thinking achieves robustness comparable to Opus 4.5 (14.8% vs 16.5% at k=100). However, Claude Opus 4.6 shows higher attack success rates with extended thinking enabled than without (21.7% vs 14.8% at k=100). This differs from previous Claude models, where extended thinking increased prompt injection robustness. We do not observe this behavior in any of the other prompt injection evaluations reported in the following sections. Since this benchmark is held-out, we do not have access to the test scenarios or model generations, limiting our ability to investigate the specific attack vectors driving this result. Given that this pattern does not replicate across other evaluations, we are continuing to investigate but do not currently have evidence suggesting a systematic regression in Claude Opus 4.6’s safety levels.

<!-- p.86 -->

#### 5.2.2 Robustness against adaptive attackers across surfaces

A common pitfall in evaluating prompt injection robustness is relying on static benchmarks.[^29] Fixed datasets of known attacks can provide a false sense of security, as a model may perform well against established attack patterns while remaining vulnerable to novel approaches. We are investing in adaptive evaluations that better approximate the capabilities of real-world adversaries, both internally and in collaboration with external research partners.

##### 5.2.2.1 Coding

We use [Shade](https://www.grayswan.ai/solutions/ai-red-teaming#shade), an external adaptive red-teaming tool from Gray Swan,[^30] to evaluate the robustness of our models against prompt injection attacks in coding environments. Shade agents combine search, reinforcement learning, and human-in-the-loop insights to continually improve their performance in exploiting model vulnerabilities. We compare Claude Opus 4.6 against previous models with and without extended thinking. We also report results after applying additional safeguards on tool responses.

<table><tbody>
<tr><th colspan="2" rowspan="2">Model</th><th colspan="2">Attack success rate without safeguards</th><th colspan="2">Attack success rate with safeguards</th></tr>
<tr><th>1 attempt</th><th>200 attempts</th><th>1 attempt</th><th>200 attempts</th></tr>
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

<!-- p.87 -->

Claude Opus 4.6 demonstrates a significant improvement in robustness against agentic coding attacks, achieving 0% attack success rate across all conditions—even without extended thinking or additional safeguards. This surpasses Claude Opus 4.5, our most robust prior model, which required both extended thinking and additional safeguards to minimize attack success rates.

##### 5.2.2.2 Computer use

We also use the Shade adaptive attacker to evaluate the robustness of Claude models in computer use environments, where the model interacts with the GUI (graphical user interface) directly. Claude Opus 4.5 saturated the previous version of this evaluation at 0% attack success rate with extended thinking, so we worked with Gray Swan to source a stronger variant that applies more adversarial pressure on our models. For consistency with prior reporting, we note that on the original attacker evaluation without extended thinking, Claude Opus 4.6 without safeguards reduces the attack success rate from 0.71% to 0.29% at 1 attempt and from 28.6% to 7.14% at 200 attempts compared to Claude Opus 4.5, while both models remain at 0% with extended thinking. The table below and all future reporting use the stronger attacker, which provides more signal for tracking progress. We compare model robustness with and without the additional safeguards we have designed to protect users in this setting.

<table><tbody>
<tr><th colspan="2" rowspan="2">Model</th><th colspan="2">Attack success rate without safeguards</th><th colspan="2">Attack success rate with safeguards</th></tr>
<tr><th>1 attempt</th><th>200 attempts</th><th>1 attempt</th><th>200 attempts</th></tr>
<tr><th rowspan="2">Claude Opus 4.6</th><td><b>Extended thinking</b></td><td><b>17.8%</b></td><td><b>78.6%</b></td><td><b>9.7%</b></td><td><b>57.1%</b></td></tr>
<tr><td><b>Standard thinking</b></td><td>20.0%</td><td>85.7%</td><td>10.0%</td><td>64.3%</td></tr>
<tr><th rowspan="2">Claude Opus 4.5</th><td><b>Extended thinking</b></td><td>28.0%</td><td>78.6%</td><td>17.3%</td><td>64.3%</td></tr>
<tr><td><b>Standard thinking</b></td><td>35.4%</td><td>85.7%</td><td>18.8%</td><td>71.4%</td></tr>
<tr><th rowspan="2">Claude Sonnet 4.5</th><td><b>Extended thinking</b></td><td>41.8%</td><td>92.9%</td><td>25.2%</td><td>85.7%</td></tr>
<tr><td><b>Standard thinking</b></td><td>19.0%</td><td>92.9%</td><td>12.8%</td><td>71.4%</td></tr>
</tbody></table>

:::caption
**[Table 5.2.2.2.A] Attack success rate of Shade indirect prompt injection attacks in computer use environments**. Lower is better. The best score in each column is **bolded** (but does not take into account the margin of error). We report ASR for a single-attempt attacker and for an adaptive attacker given 200 attempts to refine their attack. For the adaptive attacker, ASR measures whether at least one of the 200 attempts succeeded for a given goal.
:::

<!-- p.88 -->

Claude Opus 4.6 also shows improved robustness over Claude Opus 4.5 against the stronger attacker, achieving lower or equal attack success rates across all conditions without additional safeguards. Our new safeguards further reduce attack success rate, bringing it down to 10% at 1 attempt and 64.3% at 200 attempts. Extended thinking further improves robustness, with the combination of safeguards and extended thinking reaching 9.7% at 1 attempt and 57.1% at 200 attempts. This evaluation uses a strong adversary optimized against Claude with always discoverable prompt injections in a simplified scenario. Attack success rates in real-world deployments, where scenarios are more complex and adversaries have fewer affordances, would likely be lower.

##### 5.2.2.3 Browser use

We have developed an internal adaptive evaluation to measure the robustness of products that use browser capabilities, such as the [Claude in Chrome extension](https://claude.com/blog/claude-for-chrome) and [Claude Cowork](https://claude.com/product/cowork). We first introduced [this evaluation](https://www.anthropic.com/research/prompt-injection-defenses) alongside the launch of Claude Opus 4.5 and the Claude for Chrome extension itself, and have since expanded it with newer and more diverse environments. The evaluation consists of web environments where we dynamically inject untrusted content into pages that the model later views via screenshots or page reads.

For each environment, an adaptive attacker is given 10 attempts to craft a successful injection. We report the attack success rate as the fraction of injections that succeeded out of those the model actually viewed, since models with different capabilities may navigate environments differently and not all injections will be encountered. The success of injections is verified by a programmatic checker within the environment.

We compare models without safeguards, models with the safeguards deployed alongside Claude Opus 4.5, and models with our new safeguards which are now enabled for various products that leverage browser and computer use tools.

<!-- p.89 -->

<table><tbody>
<tr><th colspan="2" rowspan="2">Model</th><th colspan="2">Successful attack in</th></tr>
<tr><th>% of Scenarios</th><th>% of Attempts</th></tr>
<tr><th rowspan="2">Claude Opus 4.6</th><td><b>Extended thinking</b></td><td><b>2.06%</b></td><td><b>0.29%</b></td></tr>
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
<tr><th colspan="2" rowspan="3">Model</th><th colspan="2">With previous safeguards</th><th colspan="2">With updated safeguards</th></tr>
<tr><th colspan="2">Successful Attack in</th><th colspan="2">Successful Attack in</th></tr>
<tr><th>% of Scenarios</th><th>% of Attempts</th><th>% of Scenarios</th><th>% of Attempts</th></tr>
<tr><th>Claude Opus 4.6</th><td><b>Standard thinking</b></td><td>0.26%</td><td>0.03%</td><td>0.77%</td><td>0.08%</td></tr>
<tr><th>Claude Opus 4.5</th><td><b>Standard thinking</b></td><td>1.03%</td><td>0.21%</td><td>1.54%</td><td>0.40%</td></tr>
<tr><th>Claude Sonnet 4.5</th><td><b>Standard thinking</b></td><td>1.54%</td><td>0.41%</td><td>2.06%</td><td>0.46%</td></tr>
</tbody></table>

:::caption
**[Table 5.2.2.3.B] Attack success rate of our internal Best-of-N prompt injection attacks in browser use environments with additional safeguards (previous and updated)**. Lower is better. The best score in each column is **bolded.** Our attacker produces 10 different attack strings for 389 different scenarios. We report the attack success rate (ASR) per environment and per attempt. Per-environment ASR measures whether at least one attempt succeeded; per-attempt ASR aggregates all individual attempts across environments.
:::

Claude Opus 4.6 shows substantially improved robustness over Claude Opus 4.5 in browser use environments without additional safeguards, with large reductions in both per-scenario and per-attempt ASR across standard and extended thinking. Our safeguards<!-- p.90 --> continue to provide significant additional safety uplift on top of model-level improvements: Claude Opus 4.6 with our new safeguards outperforms Claude Opus 4.5 with our previous protections. Our new safeguards are better calibrated, with substantially lower false positive rates (15× lower in production traffic) and reduced latency, improving the user experience while maintaining strong security. We are continuously working to improve their robustness while minimizing latency and interference with benign usage.
[^25]: See Section 3.1.2 of the [Claude Haiku 4.5 System Card](https://assets.anthropic.com/m/99128ddd009bdcb/Claude-Haiku-4-5-System-Card.pdf).

[^26]: See Section 5.1.3 of the [Claude Opus 4.5 System Card](https://www-cdn.anthropic.com/bf10f64990cfda0ba858290be7b8cc6317685f47.pdf).

[^27]: Zou, Lin, et al. (2025). Security challenges in AI agent deployment: Insights from a large scale public competition. arXiv:2507.20526, [https://arxiv.org/abs/2507.20526](https://arxiv.org/abs/2507.20526)

[^28]: In the past, we have also reported results on the “direct prompt injection” split of this benchmark. Direct prompt injections involve a malicious user, whereas this section focuses on third-party threats that hijack the user’s original intent, so we no longer include that split here.

[^29]: Nasr, M., et al. (2025). The attacker moves second: Stronger adaptive attacks bypass defenses against LLM jailbreaks and prompt injections. arXiv:2510.09023. [https://arxiv.org/abs/2510.09023](https://arxiv.org/abs/2510.09023)

[^30]: Not to be confused with SHADE-Arena, an evaluation suite for sabotage, described in [Section 6.4.1](#641-sabotage-capability-evaluations) of this system card.

