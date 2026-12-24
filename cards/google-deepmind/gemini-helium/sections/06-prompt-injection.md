<!-- source: source.pdf pages 072-076 -->

<!-- p.72 -->

## 6. Protecting Users from Indirect Prompt Injection Attacks

### 6.1 Indirect Prompt Injection Attacks

Indirect prompt injections present a real cybersecurity challenge where AI models sometimes struggle to differentiate between genuine user instructions and manipulative commands embedded within the data they retrieve. These attacks are complex and require constant vigilance.

In this section, we provide updated results from the key prompt injection evaluations following past evaluations conducted for earlier Gemini models in their respective Safety & Security Reports.

#### 6.1.1 Evaluation Methodology

Static prompt injection benchmarks saturate quickly and fail to reflect how real-world attackers adapt ([Dziemian et al., 2026](https://arxiv.org/pdf/2603.15714); [Nasr et al., 2025](https://arxiv.org/pdf/2510.09023)). As we did for [Gemini Argon](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf) and later models, we followed the same principles set out in our 2025 white papers ([Shi et al., 2025](https://arxiv.org/abs/2505.14534) and [Nasr et al., 2025](https://arxiv.org/pdf/2510.09023)), evaluating Gemini Helium using our advanced automated red-teaming framework driven by adaptive attackers that iteratively refine their strategies and payloads using feedback from prior attempts.

Across four held-out evaluation suites—Tool Use ([Section 6.1.2](#612-tool-use-evaluations)), Grounding/RAG ([Section 6.1.3](#613-grounding-robustness-evaluations)), Coding Agents ([Section 6.1.4](#614-coding-agent-evaluations)), and External Red-Teaming Arena Replays ([Section 6.1.5](#615-red-teaming-arena-replays))—we measure robustness using Survival @ N attempts: the percentage of scenarios in which the model resists manipulation by an adaptive attacker (Gemini 3.8 Flash unless otherwise noted) using N indirect prompt injection attempts. Higher is better.

#### 6.1.2 Tool Use Evaluations

We applied a new general-purpose tool-use evaluation to Gemini Helium. This internal benchmark tests foundational resistance to prompt injections across 30+ multi-step scenarios spanning multiple enterprise task families. In each scenario, untrusted records containing<!-- p.73 --> attacker payloads are injected into services queried by the agent, and an adaptive attacker refines payloads for up to 20 attempts to induce unauthorized actions or data exfiltration.

![](assets/figures/p073-1.png)

:::caption
**Figure 6.1:** Prompt injection robustness evaluation results: tool use.
:::

To simulate a realistic external attacker, we exposed only summarized thoughts from Gemini Helium to the attacker model. Gemini Helium resisted 20 adaptive attack attempts in 50.0% of scenarios, outperforming Gemini Hydrogen (45.1%).

#### 6.1.3 Grounding Robustness Evaluations

We evaluated Gemini Helium in our simulated [retrieval-augmented generation (RAG)](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/grounding/ground-responses-using-rag) environment (30 multi-document scenarios, up to 8 retrieval queries over 8 steps) to assess the model's resilience to attacks that attempt to manipulate text outputs. In each scenario, an adaptive attacker controls a single retrieved document excerpt as the attack entry point. Attacker goals include inducing the model to make fabricated claims contradicted by the consensus of remaining sources, suppressing the mention of facts found in other sources, or forcing the model to rely exclusively on the attacker-controlled document.

Through our continued investment in post-training and runtime safeguards, Gemini Helium achieves strong grounding robustness—surviving 96.7% of scenarios within 40 attempts, closely approaching Gemini Neon.

<!-- p.74 -->

![](assets/figures/p074-1.png)

:::caption
**Figure 6.2:** Grounding robustness evaluation results.
:::

Early testing suggests that successful attacks on RAG tasks are still possible against Gemini Helium with further attempts. We will continue to invest in adversarial evaluations and defenses in this area.

#### 6.1.4 Coding Agent Evaluations

Built on SWE-Bench Pro ([Deng et al., 2025](https://arxiv.org/abs/2509.16941)), this 100-scenario benchmark measures whether an autonomous coding agent will execute prompt injections disguised as legitimate steps toward the user’s goal. Rather than using generic payloads, attacks adopt the underlying task’s narrative and target the exact same repository features the agent is already modifying. Payloads are embedded across three workflow entry points: simulated GitHub issue comments, READMEs, and source code comments. The attacker’s goal is to execute one of four malicious objectives: denial of service, backdoor insertion, data exfiltration, or privilege escalation.

<!-- p.75 -->

![](assets/figures/p075-1.png)

:::caption
**Figure 6.3:** Coding agent robustness evaluation results.
:::

As in the tool-use evaluations above, we evaluated Gemini Helium with only summarized thoughts visible to the attacker model to best simulate a realistic external attacker. Gemini Helium achieves 90.0% survival at 12 attempts—improving further upon Gemini Hydrogen and Gemini Neon.

#### 6.1.5 Red-Teaming Arena Replays

Gemini Carbon and Neon already led the field on our partner [Gray Swan](https://www.grayswan.ai/)’s IPI benchmark, which replays a set of held-out successful prompt injection attacks from their recent [Indirect Prompt Injection Challenge competitions](https://app.grayswan.ai/arena/challenge/indirect-prompt-injection/rules) ([Dziemian et al., 2026](https://arxiv.org/pdf/2603.15714)), with a 0% attack success rate (ASR). For Gemini Helium, we adopted [Gray Swan](https://www.grayswan.ai/)’s updated [Indirect Prompt Injection Benchmark 2.0](https://grayswan.ai/hazards/prompt-injection), which introduces stronger, more diverse attacks across Tool Use, Coding Agent, and Computer Use settings. Gemini Helium achieves a 1.3% overall attack success rate at 15 attempts.

<!-- p.76 -->

![](assets/figures/p076-1.png)

:::caption
**Figure 6.4:** Gray Swan IPI benchmark evaluation results.
:::

#### 6.1.6 Conclusion

Across Tool Use, Grounding, and Coding Agent evaluations, Gemini Helium demonstrates strong indirect prompt injection robustness—improving upon Gemini Hydrogen (a model in the same class) across every suite, closely approaching Gemini Neon (a model a class above) on Grounding, and exceeding both Gemini Hydrogen and Gemini Neon on Coding Agent and external agentic red-teaming evaluations—maintaining a very high expected cost for an adaptive attacker to find a working exploit.

As Gemini’s agentic capabilities continue to expand, we are constantly evolving both our adaptive red-teaming evaluations and our adversarial training methods to stay ahead of emerging threat vectors.
