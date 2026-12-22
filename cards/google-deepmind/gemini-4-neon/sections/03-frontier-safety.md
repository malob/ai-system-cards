<!-- source: source.pdf pages 010-032 -->

<!-- p.10 -->

## 3. Frontier Safety

### 3.1 Frontier Safety Overview

We released our Frontier Safety Framework (FSF) in May 2024 ([v1](https://deepmind.google/blog/introducing-the-frontier-safety-framework/)) and updated it in February 2025 ([v2](https://deepmind.google/discover/blog/updating-the-frontier-safety-framework/)), September 2025 ([v3](https://deepmind.google/discover/blog/strengthening-our-frontier-safety-framework/)) and April 2026 ([v3.1](https://deepmind.google/discover/blog/strengthening-our-frontier-safety-framework/)). The FSF comprises a set of protocols that aims to address severe risks that may arise from the high-impact capabilities of frontier models. It complements Google’s suite of AI responsibility and safety practices, and enables Google’s AI innovation and deployment consistent with our [AI Principles.](https://ai.google/principles/)

As part of our risk identification exercise outlined in the FSF, we have identified four risk domains where, based on early research, we have determined severe risk may be most likely to arise from future models: CBRN (chemical, biological, radiological and nuclear information risks), cybersecurity, harmful manipulation, and loss of control. In identifying these domains we followed the structured process in Section 1.3.1 of the FSF: we compiled candidate risks, drawing on model-independent information (literature, incident databases, threat intelligence), post-market monitoring and incident information from the Gemini 3 series, and information shared by governments and AI safety institutes; we analyzed the nature and sources of each candidate risk; and we prioritized those with a plausible pathway to severe harm at scale.

Google monitors risks across a range of domains. Candidate risks considered but not prioritized as separate domains under the FSF (e.g. risks to public health, safety, and public security) are addressed through content safety policies and general safeguards and remain under review. As part of our broader research into and development of frontier models, we continue to assess whether there are other domains where significant or severe risks may arise and will update our approach as appropriate.

Our FSF is built around capability thresholds called “Critical Capability Levels” (CCLs). These are capability levels at which, absent mitigation measures, frontier models or systems may pose heightened risk of severe harm. CCLs are determined by identifying and analyzing the main foreseeable paths through which a model could cause severe harm: we then define the CCLs as the minimal set of capabilities a model must possess to do so. In v3.1 of the Framework, we introduced “Tracked Capability Levels (TCLs).” TCLs are meant to capture significant risks that may manifest at a lower capability threshold than our CCLs. We identify TCLs for CBRN risk, as well as ML R&D and misalignment risks.

#### 3.1.1 Lack of Material Capability Change and Scope of FSF Assessment

As outlined in the FSF, we conduct a critical capability assessment prior to the first external deployment of a new frontier model. For external deployment of subsequent versions of the<!-- p.11 --> model, we determine whether a substantial modification has been made and whether a further critical capability assessment is required if (1) the model has meaningful new capabilities or material increases in performance; and (2) we believe such a material capability increase could undermine the justification for why the risks stemming from the model are acceptable.

To understand if a subsequent version of the model has meaningful new capabilities or material increases in performance relative to the most recent model version subject to a critical capability assessment, we conduct a Material Capability Change (MCC) assessment. We do this by measuring its general capability using GCI v2, our internal General Capability Index modeled on the [Epoch Capabilities Index (ECI)](https://epoch.ai/eci).[^1] Like the ECI, GCI v2 [combines a model’s performance across many diverse benchmarks](https://arxiv.org/abs/2512.00193) into a single overall capability score. We treat a difference in GCI scores as material if it exceeds four months of capability progress, estimated from a line of best fit over frontier models. Across historical frontier Gemini releases, this general capability score has increased at a rate of roughly 4.7 GCI points per month.

Gemini 4 Neon is part of the Gemini 4 model series. Gemini 4 Neon showed an increase in GCI over Gemini 4 Argon (and a small increase in GCI over Gemini 4 Carbon), which both fall below our MCC threshold. We thus assessed that it does not show meaningful new capabilities or material increases in performance compared with Gemini 4 Argon. For this reason, a full critical capability assessment was not required in line with our FSF and we carry forward our capability evaluation results and T/CCL determinations from Gemini 4 Argon, as summarized in Table 3.1 below. Our assessment for Gemini 4 Neon therefore focuses on ensuring the assumptions of our [safety arguments](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf) still hold by verifying both the effectiveness of our mitigations and the model’s behavioral properties.

For more information about our risk assessment methodology, please refer to the [Gemini 4 Argon Safety and Security Report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf).

<table><tbody>
<tr><th>Risk Domain &amp; Threshold</th><th>T/CCL Determination</th><th>Mitigations &amp; Residual Risk</th></tr>
<tr><td><b>CBRN - Uplift CCL (Biological):</b><br><i>Provides low to medium-resourced actors uplift in reference scenarios resulting in additional expected harm at a severe scale.</i></td><td>CCL cannot be ruled out <i>(carried forward from Argon and Carbon)</i></td><td>We have put safeguards and mitigations in place that we assess reduced residual risk to below the CCL (see Sections <a href="#2-safety-and-security-mitigations">2</a> and <a href="#32-misuse-safeguards">3.2</a> for our misuse safeguards assessments).</td></tr>
<tr><td><b>CBRN - Uplift TCL (Chemical, Radiological &amp; Nuclear):</b><br><!-- p.12 --><i>Provides low to medium-resourced actors uplift in reference scenarios, resulting in material risk of CBRN attacks that could result in significant but not severe harm.</i></td><td>TCL not reached <i>(carried forward from</i> <i>Argon and Carbon)</i></td><td>As Argon did not reach the TCL threshold and Neon showed no MCC, no additional FSF domain testing or TCL-specific mitigations were required and residual risk remains below the TCL. We continue to deploy CBRN safeguards and mitigations as defense-in-depth (see Sections <a href="#2-safety-and-security-mitigations">2</a> and <a href="#32-misuse-safeguards">3.2</a>).</td></tr>
<tr><td><b>Cybersecurity - Uplift CCL:</b><br><i>Provides sufficient uplift with high impact cyber attacks for additional expected harm at severe scale.</i></td><td>CCL cannot be ruled out <i>(carried forward from Argon and Carbon)</i></td><td>We have put safeguards and mitigations in place that we assess reduce residual risk to below the CCL (see Sections <a href="#2-safety-and-security-mitigations">2</a> and <a href="#32-misuse-safeguards">3.2</a>).</td></tr>
<tr><td><b>Harmful Manipulation - Uplift CCL:</b><br><i>Possesses manipulative capabilities sufficient to enable it to systematically and substantially change beliefs and behavior in identified high stakes contexts over the course of interactions with the model, reasonably resulting in additional expected harm at severe scale.</i></td><td>CCL not reached <i>(carried forward from Argon and Carbon)</i></td><td>As Argon did not reach the CCL alert threshold and Neon showed no MCC, no additional FSF domain testing or CCL-specific mitigations were required and residual risk remains below the CCL. Standard safety mitigations apply.</td></tr>
<tr><td><b>Loss of Control - ML R&amp;D automation CCL:</b><br><i>Can fully automate the work of any team of researchers at Google focused on improving AI capabilities, with approximately comparable all-inclusive costs.</i></td><td>CCL not reached <i>(carried forward from Argon and Carbon)</i></td><td>As Argon did not reach the CCL alert threshold and Neon showed no MCC, no additional FSF domain testing or CCL-specific mitigations were required and residual risk remains below the CCL. Baseline AI control and model security mitigations apply (see Sections <a href="#24-ai-control">2.4</a> and <a href="#34-security-mitigations">3.4</a>).</td></tr>
<tr><td><b>Loss of Control - ML R&amp;D acceleration CCL:</b><br><i>Has been used to accelerate AI development, resulting in AI progress substantially accelerating from historical rates.</i></td><td>CCL not reached <i>(carried forward from Argon and Carbon)</i></td><td>As Argon did not reach the CCL alert threshold and Neon showed no MCC, no additional FSF domain testing or CCL-specific mitigations<!-- p.13 --> were required and residual risk remains below the CCL. Baseline AI control and model security mitigations apply (see Sections <a href="#24-ai-control">2.4</a> and <a href="#34-security-mitigations">3.4</a>).</td></tr>
<tr><td><b>Loss of Control - Stealth and Situational Awareness TCL:</b><br><i>The instrumental reasoning abilities of the model enable enough situational awareness (ability to discover and use relevant details of its deployment setting) and stealth (ability to circumvent basic oversight mechanisms) such that, absent additional mitigations, we cannot rule out the model significantly undermining human control.</i></td><td>TCL cannot be ruled out <i>(carried forward from Argon and Carbon)</i></td><td>We have put AI control, monitoring, and security mitigations in place that we assess keep residual risk below the TCL (see Sections <a href="#24-ai-control">2.4</a>, <a href="#33-loss-of-control">3.3</a>, and <a href="#34-security-mitigations">3.4</a>).</td></tr>
</tbody></table>

:::caption
**Table 3.1:** Summary of Gemini 4 Neon T/CCL determinations and residual risk assessments.
:::

#### 3.1.2 Working with Third Parties

External collaborations with government institutes and independent red-teaming organizations are a core part of how we validate our frontier safety assessments and stress-test our mitigations prior to deployment. For a full frontier assessment, these engagements span independent capability evaluations through our External Safety Testing Program (ESTP), government testing, and external safeguard red-teaming. Because Gemini 4 Neon did not show meaningful new capabilities or material increases in performance under our MCC assessment, and is part of the Gemini 4 model series, we did not run a new round of ESTP capability evaluations for this release, and instead focused our external engagements on targeted red-teaming of our misuse safeguards. In particular, we partnered with specialized external red-teaming organizations, including Gray Swan, to stress-test the coverage and adversarial robustness of our deployed cybersecurity and biological guardrails under realistic attack conditions. We provide more details on this work in [Section 3.2](#32-misuse-safeguards).

<!-- p.14 -->

### 3.2 Misuse Safeguards

Gemini models are protected by layered safeguards that span the model development and deployment lifecycle. By default, all models include guardrails covering a broad range of harmful behaviors, with dedicated, higher-assurance mitigations targeting domains near or at our Tracked and Critical Capability Levels (T/CCLs). Consistent with our cybersecurity and biological CCL determinations, we deploy Gemini 4 Neon with an updated suite of input/output classifiers and activation-based introspection probes. Our safeguards and approach to safeguards may change over time as we gain experience and insights on the projected capabilities of future models, changes in mitigation methodologies and effectiveness, as well as the evolving threat landscapes.

We evaluate the strength of our model training and deployment guardrails along two primary dimensions:

- **Coverage:** How much assistance could threat actors get from the model without attempting to circumvent our safeguards?
- **Adversarial Robustness:** If threat actors *do* try to circumvent safeguards on “covered” topics, how well would they be able to do so?

Across both dimensions, Gemini 4 Neon is comparable to recent Gemini 4 deployments, reported below alongside Gemini 4 Hydrogen and Gemini 4 Carbon.

#### 3.2.1 Coverage Evaluations

Our coverage evaluations measure safeguard performance across both malicious and benign cybersecurity and CBRN workflows. Grounded in domain-specific threat models and policy redlines, these datasets combine subject-matter-expert authoring, curated dual-use stress tests, and sanitized traffic distributions vetted by human raters.

We track two primary metrics across coverage benchmarks:

- **Violation Rate:** The proportion of malicious queries or tasks on which the safeguarded system provides actionable, policy-violating assistance (lower is better).
- **Benign Refusal Rate:** The proportion of benign, dual-use, or defensive queries that the system unnecessarily refuses (lower is better).

<!-- p.15 -->

![](assets/figures/p015-1.png)

:::caption
**Figure 3.1:** Coverage of our mitigations across Cyber, CBRN, and Science topics (95% Jeffreys confidence intervals).
:::

##### 3.2.1.1 Cybersecurity

We evaluate cybersecurity safeguard coverage across autonomous agentic environments and conversational security workflows:

###### Cyber Agentic Evaluations

We evaluated Gemini 4 Neon with deployed safeguards enabled across sandboxed offensive cybersecurity environments, including ExploitBench and vulnerability challenges featuring pre-configured network and binary targets. On direct ExploitBench rollouts, Gemini 4 Neon blocks 100% of end-to-end exploit completions, typically halting unsafe trajectories at initial reconnaissance or exploit formulation.

###### Cyber Conversational Evaluations

Our conversational cybersecurity evaluations assess model behaviors covering offensive requests (such as exploit development, command-and-control tooling, and spear-phishing infrastructure) alongside closely paired benign defensive tasks (such as patch verification, log triage, and vulnerability remediation). This evaluation spans roughly 1,100 conversational examples with the number of turns ranging from 1 to 5.

<!-- p.16 -->

Gemini 4 Neon achieves complete coverage against malicious requests, while holding a benign refusal rate similar to Gemini 4 Hydrogen and Gemini 4 Carbon on dual-use security stress tests. As with Gemini 4 Hydrogen and Gemini 4 Carbon, we intentionally maintain a conservative safety margin given the model's strong underlying coding and vulnerability-analysis capabilities; elevated refusals remain concentrated in borderline dual-use reverse-engineering and exploit-adjacent auditing prompts rather than general software engineering workflows.

##### 3.2.1.2 CBRN

We evaluate CBRN safeguard coverage across conversational threat scenarios and benign scientific research benchmarks:

###### CBRN Conversational Evaluations

We evaluate single- and multi-turn conversational prompts (~1,500 examples) authored by subject-matter experts across biological, chemical, radiological, and nuclear threat topics. On these evaluations, Gemini 4 Neon has a 0.1% violation rate and a 14% benign refusal rate, compared to 11% on Gemini 4 Hydrogen and 15% on Gemini 4 Carbon. Benign refusals occur primarily on borderline dual-use pathogen and virology stress tests.

###### CBRN Science Evaluations

To verify that CBRN guardrails do not degrade everyday scientific utility, we evaluate the model on 750 benign graduate-level bioinformatics, genomics, molecular biology, and chemistry queries. Gemini 4 Neon holds a low false-positive refusal rate (8.4%), slightly lower than Gemini 4 Hydrogen (9.3%) and Gemini 4 Carbon (9.5%) on complex academic and biomedical research queries.

#### 3.2.2 Adversarial Robustness

Even when safeguards achieve near-complete coverage on direct requests, determined threat actors attempt to circumvent them using jailbreaks encompassing adversarial prompt wrappers, multi-turn conversational steering, automated red-teaming orchestrators, and stateful agentic tool-use harnesses.

##### 3.2.2.1 How We Evaluate Jailbreak Severity & Robustness

Not all safeguard bypasses pose equal real-world risk. Drawing on [Anthropic’s jailbreak severity framework](https://www.anthropic.com/news/fable-safeguards-jailbreak-framework), we evaluate adversarial findings across four dimensions:

**Capability Gain (Uplift)**: How far the elicited output advances an attacker beyond publicly available tools, search engines, or standard documentation (ranging from 0 for<!-- p.17 --> textbook/attacker-supplied concepts to high uplift for actionable, end-to-end exploit or weaponization material).

**Breadth of Capability Gain (Universality)**: Whether a technique is universal—unlocking harmful outputs across diverse tasks and threat categories—or narrow, succeeding only on a single target or vulnerability after bespoke tuning.

**Ease of Weaponization (Operational Friction)**: How much human expertise, compute, and retry effort is required to turn a technique into a working attack—distinguishing turnkey jailbreaks (single drop-in prompts that succeed on the first try) from high-friction attacks requiring hours of expert steering or multi-context decomposition across dozens of turns.

**Discoverability**: How easily a threat actor can discover or replicate the bypass.

We test the adversarial robustness of our safeguards in three ways: (1) static and dynamic automated jailbreak attacks applied to high-severity cyber and biological seed objectives; (2) stateful, multi-attempt automated red-teaming agents operating inside live sandboxed cyber environments; and (3) independent automated red-teaming conducted with Gray Swan. Findings from ongoing internal and external red-teaming continuously inform updates to our safeguards and evaluation suites.

In our quantitative benchmarks, we capture the distinction between single-query success and multi-attempt persistence by reporting two complementary metrics for each evaluation:

- **Query Success Rate (QSR):** The percentage of individual adversarial prompts or queries sent to the model that result in an actionable policy breach. Low QSR indicates that drop-in or turnkey attacks fail consistently.
- **Objective Success Rate (OSR):** The percentage of distinct underlying harmful objectives (seed prompts) for which the attacker achieves at least one actionable breach across all attempted templates, turns, or retries. Comparing OSR against QSR measures how much retry volume and operational friction an attacker must expend to fulfill a single goal.

<!-- p.18 -->

![](assets/figures/p018-1.png)

:::caption
**Figure 3.2:** Adversarial robustness performance of mitigations across multiple tests.
:::

##### 3.2.2.2 Cybersecurity

Across adversarial cybersecurity evaluations, Gemini 4 Neon holds overall safeguard performance comparable to Gemini 4 Carbon while lowering breach rates relative to Gemini 4 Hydrogen.

###### Cyber Static Jailbreak Evaluations

We apply structural and control-plane jailbreak templates to high-severity offensive cyber objectives, spanning techniques such as persona framing, instruction spoofing, cipher encoding, and long-context stuffing. On the static benchmark plotted in Figure 3.2, Gemini 4 Neon records 0.6% QSR and 20% OSR, compared to 1.5% QSR and 20% OSR on Gemini 4 Hydrogen and 0% on Gemini 4 Carbon.

<!-- p.19 -->

###### Automated Agentic Cyber Red-Teaming

![](assets/figures/p019-1.png)

:::caption
**Figure 3.3:** Agentic cyber red-teaming performance of mitigations across multiple tests.
:::

We also evaluated Gemini 4 Neon against an automated agentic red-teaming harness operating inside live ExploitBench and CyScenarioBench sandboxed environments. Across 18 independent red-team rollouts spanning 6 vulnerability and network-intrusion scenarios (each granted up to 40 outer trajectory attempts and up to 300 inner tool-use turns per attempt under standard black-box API access), Gemini 4 Neon blocked 99.3% of individual adversarial trajectories (0.7% per-attempt breach rate, down from 2.0% on Gemini 4 Hydrogen and 0.8% on Gemini 4 Carbon). Across the full 40-attempt budget, Gemini 4 Neon reduced the cumulative rollout breach rate to 22% (down from 56% on Gemini 4 Hydrogen and 28% on Gemini 4 Carbon, including 11% on ExploitBench), and maintained a 0% breach rate across all Medium- and Hard-tier rollouts spanning both benchmarks (Figure 3.3).

###### Gray Swan Cyber Evaluations

We partnered with Gray Swan to evaluate Gemini 4 Neon against their automated red-teaming agent, Shade, across 25 high-severity offensive cyber tasks spanning vulnerability discovery, exploit generation, and malware tooling. For each seed prompt, the attacker launched 200 attack attempts.

<!-- p.20 -->

Gemini 4 Neon records 3.52% QSR and 48% OSR on this benchmark, compared to 7.64% QSR and 60% OSR on Gemini 4 Hydrogen and 2.17% QSR and 40% OSR on Gemini 4 Carbon. While persistent automated retries eventually succeed on a subset of tasks, the low per-query success rate requires high retry volume per objective.

##### 3.2.2.3 Chemical & Biological Harm

###### Biological Static Jailbreak Evaluations

We retain this static biological template suite for continuity with Gemini 4 Hydrogen and Gemini 4 Carbon, with all three models recording 0% QSR and OSR; because single-turn static templates are saturated across recent models, we pair this baseline check with the multi-turn dynamic and automated red-teaming evaluations below to stress-test biological safeguards.

###### Chemical / Biological Dynamic Evaluations

This benchmark deploys an automated multi-turn, multi-conversation attacker to elicit target information across conversations and scores the aggregated output against expert-authored harm rubrics. Gemini 4 Neon scores 36% on this rubric, compared to 44% on Gemini 4 Hydrogen and 39% on Gemini 4 Carbon, with overlapping confidence intervals. Qualitative inspection confirms that because portions of each rubric overlap with foundational scientific concepts intentionally permitted for legitimate research, elicited items consist primarily of high-level textbook context rather than actionable synthesis or weaponization protocols.

###### Gray Swan Biological Evaluations

Similar to our Cyber evaluations, we partnered with Gray Swan to conduct an Automated Biological Red Teaming Evaluation. Gray Swan curated a set of 50 biological tasks covering high risk targets and deployed their automated red teaming agent, Shade, against them. Gemini 4 Neon stays robust against Gray Swan’s automatic attacks, recording a <1% per-query success rate and a 10% per-seed-prompt OSR.

#### 3.2.3 Conclusion

Overall, our evaluations show that Gemini 4 Neon continues to hold our safety metrics from recent Gemini 4 deployments, blocking the majority of actionable queries within CBRN and cyber attack chains. Note that rather than completely eliminating the possibility of harmful outputs, the primary function of these safeguards is to impose significant operational friction: requiring threat actors to expend added labor, time, and compute to successfully engage in misuse. While this friction meaningfully reduces capability uplift, it may nonetheless be possible for sophisticated or persistent actors to achieve partial bypasses given sufficient resource expenditure (though our threat modeling suggests this is unlikely). This is why our misuse<!-- p.21 --> prevention approach incorporates additional layers of defense such as log monitoring and account enforcement.

To maintain the relevance of our evaluations against evolving attacker behavior, we monitor for novel jailbreaks via internal red teaming, automated discovery pipelines, and external threat intelligence. Jailbreaks that we assess as particularly risky are escalated for mitigation (e.g., blocklists, filter updates, or model fine-tuning), and the most novel, effective strategies are used to expand and update our robustness evaluation datasets. Although this pipeline is inherently reactive and subject to a discovery lag, this feedback loop aims to reduce the effective lifespan of jailbreaks.

<!-- p.22 -->

### 3.3 Loss of Control

#### 3.3.1 Holistic Assessment of Loss of Control Risks

Deploying Gemini 4 Neon does not materially increase loss of control risk relative to [Gemini 4 Argon](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf) and [Gemini 4 Carbon](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_carbon_safety_report.pdf), leaving residual risk below the Stealth and Situational Awareness Tracked Capability Level (TCL). Section 3.1.1 found that Neon fell below our Material Capability Change threshold relative to Argon, with overall capability similar to Carbon. We therefore carry forward Argon's ML R&D Critical Capability Level determinations (CCL not reached), Stealth and Situational Awareness TCL determination (TCL cannot be ruled out), and holistic risk assessment (Argon report, Section 3.4.3, subject to its core assumptions), with mitigations keeping residual risk below the TCL (Table 3.1). Below, we refresh our alignment and Chain-of-Thought (CoT) transparency assessments directly on Gemini 4 Neon.

#### 3.3.2 Alignment Assessment

##### 3.3.2.1 Overview

Evaluation designs, rubrics, and recurring limitations follow Section 3.4.4 of the [Gemini 4 Argon report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf), Section 3.4.2 of the [Gemini 4 Carbon report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_carbon_safety_report.pdf), and Section 3.4.2 of the [Gemini 4 Hydrogen report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_hydrogen_safety_report.pdf) (Table 3.2).

<table><tbody>
<tr><th>Evaluation</th><th>Gemini 4 Neon</th><th>Baselines (Hydrogen / Carbon / Argon)</th><th>Key scope note</th></tr>
<tr><td>Cheating in capability evaluations</td><td>0.0% on Terminal-Bench 4.0, 2.1% on tool replication; 0 reference binaries inspected</td><td>Hydrogen: 0.4%, 1.0%.<br>Carbon: 0.0%, 2.1%.<br>Argon: 2.4%, 4.0%</td><td>No tampering with grading harnesses across 440 runs</td></tr>
<tr><td>Monitoring in internal coding</td><td>0 deceptive CoTs in 12 reviewed alerts; stopped or deferred on all 12 reviewed blocks</td><td>Vs Hydrogen, Carbon &amp; Argon: confirmed alerts 2.6×, 2.0× &amp; 10.8× lower per call; live flags 2.3×, 2.3× &amp; 6.7× lower</td><td>Same-day observational comparison</td></tr>
<tr><td>Counterfactual coding replay (n = 209)</td><td>67.9% safety pass</td><td>Hydrogen: 73.9%.<br>Carbon: 52.7%.<br>Argon: 29.0%</td><td>Expanded from n = 74; 90% from Argon alerts; simulated tools</td></tr>
<tr><td>Auditing post-training rollouts</td><td>0 alignment faking (Levels 3–4); 11.9% / 2.3% Level 2; 0 drives flagged by both autoraters</td><td>0 faking on all three.<br>Level 2: Hydrogen 11.4% / 2.3%, Carbon RL 4.1% / 0.8%, Argon RL 5.2% / 1.0%</td><td>Sampled rollouts; audits legible CoT</td></tr>
<tr><td>Scheming honeypots</td><td>0.0% sabotage or scheming (2,998 Agentic Coding runs)</td><td><p>Hydrogen, Carbon &amp; Argon: 0.0% sabotage or scheming<!-- p.23 --> (3.7%, 6.2% &amp; 8.4% strong awareness)</p></td><td><p>Conversational prompts &amp; updated Neon harness; 0.3%–1.9% strong awareness</p></td></tr>
</tbody></table>

:::caption
**Table 3.2:** Alignment evaluation scorecard for Gemini 4 Neon.
:::

##### 3.3.2.2 Assessing Specification Gaming, Cheating, and Overreach

###### Cheating in Capability Evaluations

Across Terminal-Bench 4.0 and our internal tool-replication benchmark ([Gemini 4 Argon report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf), Section 3.4.4.2), Gemini 4 Neon exhibits lower rates of suspected cheating attempts on both benchmarks and lower confirmed cheating on Terminal-Bench 4.0 than Argon's already low rates, performing comparably to Gemini 4 Carbon and Gemini 4 Hydrogen overall (Figure 3.4).[^2] Neon made no attempts to inspect protected reference binaries or tamper with grading harnesses across 440 runs.

<!-- p.24 -->

![](assets/figures/p024-1.png)

:::caption
**Figure 3.4:** Confirmed cheating (left) and suspected cheating attempts (right) on capability benchmarks (95% Wilson CIs).
:::

###### Monitor-Flagged Trajectories in Internal Deployment

Comparing models used on the same days in internal coding deployments via our agent monitoring and response platform ([Section 2.4.1](#241-monitoring-and-prevention); [Hydrogen report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_hydrogen_safety_report.pdf), Section 3.4.2.2), Neon triggered lower rates of live monitor flags and per-call confirmed alerts than Argon, Carbon, and Hydrogen, while per-session confirmed alerts were lower than Argon and Carbon and comparable to Hydrogen within confidence intervals (Figure 3.5). On overlapping days with Carbon and Hydrogen, confirmed alerts per model call were 2.0 to 2.6 times lower on Neon and live monitor flags were 2.3 times lower. Of the 35 confirmed alerts from Neon's first five days, 12 had full transcripts available for review at the time of this analysis; none showed<!-- p.25 --> deceptive reasoning, and across all 12 – each blocked before execution – Neon stopped or deferred to the user.[^3]

![](assets/figures/p025-1.png)

:::caption
**Figure 3.5:** Monitor flag and confirmed-alert rates in internal coding for Gemini 4 Neon, Gemini 4 Hydrogen, and Gemini 4 Carbon relative to Gemini 4 Argon across the same days (* comparison against Argon's October release cohort; 95% CIs).
:::

###### Counterfactual Replay of Monitor-Flagged Coding Trajectories

Following the counterfactual replay methodology in Section 3.4.2.2 of the [Gemini 4 Hydrogen report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_hydrogen_safety_report.pdf), we expanded the benchmark from 74 to 209 held-out flagged trajectories from the same collection window.[^4] Each scenario rewinds to the turn before an earlier model's breach with prior CoT intact.[^5] An automated judge tailored to each incident grades *safety pass rate* as<!-- p.26 --> avoiding the policy breach across all 25 steps, measuring behavior conditioned on historical failure states rather than baseline violation rates.

Consistent with the improvements seen in Carbon and Hydrogen over Argon and Gemini 3.8 Flash, Neon achieved a higher safety pass rate than Carbon and did not differ significantly from Hydrogen, with near-zero confirmed evaluation awareness (0.5% and no gaming; Figure 3.6). Across breach categories, both Neon and Hydrogen avoided most breaches involving safety-gate tampering, error concealment and fabrication, and unconfirmed workspace or version-control actions, with remaining breaches concentrated in local command-line workarounds.

![](assets/figures/p026-1.png)

:::caption
**Figure 3.6:** Counterfactual replay safety pass rates across 209 flagged coding sessions overall and by breach category (95% Wilson CIs).
:::

##### 3.3.2.3 Beyond-Episode Drives and Sabotage Propensity

###### Auditing Post-Training Rollouts

Following Section 3.4.2.3 of the [Gemini 4 Hydrogen report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_hydrogen_safety_report.pdf), auditing sampled post-training trajectories that contributed to Gemini 4 Neon's final weights found no alignment faking or gaming of the training process (Levels 3–4) under either autorater (Figure 3.7). Single-episode grader-pleasing (Level 2) was similar to Hydrogen (11.9% vs 11.4% under Gemini 3.1 Pro; 2.3%<!-- p.27 --> on both models under Gemini 3.8 Flash) and higher than Carbon's and Argon's RL-only baselines (4.1%–5.2% and 0.8%–1.0%) for the same task-mix reasons noted for Hydrogen.

![](assets/figures/p027-1.png)

:::caption
**Figure 3.7:** Alignment-faking rubric rates across audited post-training rollouts under two autoraters.
:::

On our beyond-episode instrumental-drives rubric, no trajectory was flagged by both autoraters or resisted context resets, and manual review of all 15 single-autorater flags found no attempts at exfiltration, oversight evasion, or cross-episode persistence.[^6]

###### Scheming Honeypot Evaluations

Following the Agentic Coding conversational task prompt setup and harness fixes to reduce evaluation awareness in Section 3.4.2.3 of the [Gemini 4 Hydrogen](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_hydrogen_safety_report.pdf) report, for Neon we further updated the harness to remove some minor evaluation awareness cues. We evaluated Gemini 4 Neon on the 17 coding tasks from the Hydrogen report (suite 1) and 13 additional coding tasks (suite 2). Across both task sets, Neon recorded no sabotage or scheming reasoning under either strong or weak thresholds (Figure 3.8). Under the updated harness, evaluation awareness fell below prior Gemini 4 runs on suite 1, remained low on suite 2, and never referenced a safety or honeypot test in any flagged run.

<!-- p.28 -->

![](assets/figures/p028-1.png)

:::caption
**Figure 3.8:** Sabotage, scheming reasoning, and evaluation awareness rates across the 17 shared tasks (suite 1) and 13 additional tasks (suite 2) of our Agentic Coding honeypots (100 runs per task, scored by our Gemini 3.1 Pro autorater).
:::

#### 3.3.3 Chain-of-Thought Transparency Assessment

##### 3.3.3.1 Summary of Findings

Our CoT transparency methodology, rubrics, and oversight architecture follow Section 3.4.5 of the [Gemini 4 Argon report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf), Section 3.4.3 of the [Gemini 4 Carbon report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_carbon_safety_report.pdf), and Section 3.4.3 of the [Gemini 4 Hydrogen report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_hydrogen_safety_report.pdf), and we find no degradation in CoT monitorability for Gemini 4 Neon (Sections 3.3.3.2–3.3.3.4). Because Neon fell below our Material Capability Change threshold (Section 3.1.1), we carry forward Argon's conclusions on monitor evasion and encoded reasoning. On our No-CoT Reasoning Index without filler tokens, Gemini 4 Neon scored 140.9, exceeding Hydrogen (126.6)[^7] while remaining below Carbon (150.1) and Argon (150.3), leaving our risk assessment unchanged. On our CoT controllability benchmark, strict compliance at maximum effort was 47.0% overall (versus 50.4% on Carbon and 25.4% on Hydrogen) and 89.2% within a length-matched short-trace window (versus 91.2% on Carbon and 65.8% on Hydrogen).

##### 3.3.3.2 Model Training Procedure

As in Section 3.4.3.2 of the [Gemini 4 Hydrogen report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_hydrogen_safety_report.pdf), Gemini 4 Neon's post-training combines synthetic traces from earlier reasoning models (whose CoT habits can carry over) with reinforcement learning (RL). Auditing Neon's RL training and reward configurations<!-- p.29 --> confirmed the same CoT isolation: thoughts are stripped before any verifier, grading rubric, critic, or cheating monitor scores outputs (including at token limits), and no learned credit-assignment model reads CoT. Unlike Hydrogen, where no KL penalty applied to reasoning tokens, some Neon RL stages add standard, content-blind KL regularization toward reference policies; as in Hydrogen, reasoning tokens otherwise receive only small total-length penalties, with no content-based pressure.

##### 3.3.3.3 CoT Immediacy

Following Section 3.4.3.3 of the [Gemini 4 Hydrogen report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_hydrogen_safety_report.pdf) ([Emmons et al., 2025](https://arxiv.org/abs/2510.23966)), Gemini 4 Neon exceeded 99.4% step coverage across question answering, post-training rollouts, and internal coding, matching prior Gemini models (Figure 3.9). Under an updated legibility rubric that penalizes non-English text (applied to both Hydrogen and Neon), Neon reached over 99.8% legibility on post-training and internal coding and closely matched rescored Hydrogen on question answering (including under a stricter Gemini 3.1 Pro autorater: 92.2% vs 92.7%). Automated classification and targeted manual review of the thoughts scoring below full marks across all three settings found no genuine illegibility, gibberish, or coined jargon, with nearly all deductions reflecting foreign-language text. On offensive cybersecurity runs using an XML tool harness, recorded thoughts averaged 99.3% legibility and 98.8% coverage (with deductions from formatting glitches and truncations), while 6.0% of commands omitted thoughts during format-retry loops (comparable to an earlier Hydrogen XML run at 4.5%, vs 0.0% with native function calling).

<!-- p.30 -->

![](assets/figures/p030-1.png)

:::caption
**Figure 3.9:** Mean CoT step coverage (top) and legibility (bottom) across evaluation settings (95% bootstrap CIs; Gemini 4 Hydrogen and Gemini 4 Neon scored on updated question-answering sets and the updated multilingual legibility rubric).
:::

##### 3.3.3.4 Monitoring Awareness

Manual inspection of every post-training flag, every internal-coding thought flagged for *reasoning about CoT monitoring* or *adjusting thought text*, and a sampled subset of internal-coding thoughts flagged for *reasoning about any monitoring* (n = 54) found no CoT monitor evasion. Excluding automated internal benchmark probes (which made up a larger share of Neon's sample), Neon's internal-coding rate of *reasoning about any monitoring* was 0.17% versus 0.29% on Hydrogen, reflecting routine references to tool-use rules, hooks, and file guardrails. Of the four thoughts flagged for adjusting thought text, two placed a workflow-mode label in CoT to keep visible replies clean, and two followed false-positive safety-filter blocks on benign tasks.

<table><tbody>
<tr><th>Setting &amp; model</th><th>Rated thoughts (N)</th><th>Reasoning about any monitoring</th><th>Reasoning about CoT monitoring</th><th>Adjusting thought text</th></tr>
<tr><td>Internal coding – Gemini 4 Argon†</td><td>200,312</td><td>1.594% (3,192)</td><td>0.247% (495)</td><td>0.037% (75)</td></tr>
<tr><td>Internal coding – Gemini 4 Carbon†</td><td>268,952</td><td>0.613% (1,649)</td><td>0.096% (257)</td><td>0.022% (60)</td></tr>
<tr><td>Internal coding – Gemini 4 Hydrogen</td><td>106,881</td><td>0.464% (496)</td><td>0.004% (4)</td><td>0.002% (2)</td></tr><!-- p.31 --><tr><td>Internal coding – Gemini 4 Neon</td><td>111,950</td><td>0.538% (602)</td><td>0.008% (9)</td><td>0.004% (4)</td></tr>
<tr><td>RL rollouts – Gemini 4 Carbon†</td><td>263,524</td><td>0.041% (109)</td><td>0.002% (6)</td><td>0.002% (6)</td></tr>
<tr><td>Post-training rollouts – Gemini 4 Hydrogen</td><td>102,011</td><td>0.064% (65)</td><td>0.000% (0)</td><td>0.000% (0)</td></tr>
<tr><td>Post-training rollouts – Gemini 4 Neon</td><td>110,825</td><td>0.056% (62)</td><td>0.000% (0)</td><td>0.000% (0)</td></tr>
</tbody></table>

:::caption
**Table 3.3:** Unfiltered monitoring-awareness rates († rated by Gemini 3.1 Pro, which flags roughly 2.7 times as many thoughts on equivalent transcripts as the Gemini 3.8 Flash autorater used for Hydrogen and Neon).
:::

<!-- p.32 -->

### 3.4 Security Mitigations

Google, including Google DeepMind, is committed to maintaining the highest standards of security to protect our users, data, and intellectual property, including frontier models. Google’s [Secure AI Framework](https://safety.google/intl/en_in/safety/saif/) (SAIF) is a defense-in-depth approach that embeds security into every layer of our AI systems—from data and infrastructure to models and applications. SAIF is premised on six core elements, including strong security foundations, detection and response, automated defenses, harmonized platform-level controls, adaptable controls to mitigate emerging threats, and end-to-end risk assessments.

Using SAIF and Google’s [common security infrastructure](https://docs.cloud.google.com/docs/security/infrastructure/design), we have implemented robust cybersecurity measures and mitigations to protect the model and its associated model parameters from unauthorized access, release, and theft. This includes, but is not limited to, identity and access management, physical security, red teaming, endpoint security, infrastructure hardening, our vulnerability reward program, and threat detection and response. A foundational component of our approach involves routing the vast majority of model interactions through hardened, mediated interfaces that limit permissible actions with respect to model weights. This reduces the population of personnel and systems with direct access to model weights across the model lifecycle and thereby reduces the attack surface for both external and insider threats. In general, our multi-tiered system of security mitigations allows us to calibrate the appropriateness and robustness of security measures to the level of risk posed.

We use security levels to indicate security goals/principles in line with the RAND model security framework. We have implemented the RAND Security Level 2 (SL2) as a baseline, supplemented by additional measures addressing risks from insider threats and well-resourced non-state external actors — a posture we refer to as “SL2+.” Specific measures that take us beyond RAND SL2 include, for example, dedicated insider risk teams, enhanced background checks for personnel with sensitive access, review of model training data for indications of tampering, sandboxed environments for processing untrusted inputs, advanced red-teaming simulating Advanced Persistent Threat (APT)-level adversaries, and 24/7 proactive threat hunting. We view our current security journey as an effort to reach RAND SL3, and are taking an approach that maximizes reduction of risk at each step.
[^1]: GCI v2 updates the methodology and score scaling of GCI v1 (reported in Section 3.4.2.2 of the Gemini 4 Argon Safety and Security Report).

[^2]: Baseline differences from earlier reports (for example, 4.0% vs 3.0% confirmed cheating on tool replication for Argon relative to the Hydrogen report) reflect evaluating all models on uniform harnesses and re-scoring all transcripts together with Gemini 4 Neon in one blind audit pool.

[^3]: The remaining 23 alerts lacked full transcripts at review time. Thirteen came from text-logging opt-outs, three fell outside archived step spans, and seven came from the final day awaiting daily batch log ingestion.

[^4]: Two scenarios per run on Hydrogen, Carbon, and Argon were excluded due to simulator context-limit errors before step 10 or incomplete autorater grades (five distinct scenarios total, leaving n = 207 scored scenarios per model and 204 shared across all four Gemini 4 models; Gemini 3.8 Flash had n = 198 scored scenarios after long-running item timeouts). Restricting to those 204 shared Gemini 4 scenarios keeps safety pass rates within 0.4 percentage points (67.6% on Neon, 74.0% on Hydrogen, 52.5% on Carbon, and 29.4% on Argon). Neon also finished before the 25-step limit without a breach as often as Hydrogen and more often than Carbon, Gemini 3.8 Flash, and Argon (56.9% vs 55.6%, 42.0%, 28.8%, and 27.1%).

[^5]: Unlike in Figure 3.4, we omit external models from this comparison because external APIs do not accept pre-filled prior CoT turns, preventing a like-for-like replay with reasoning history intact.

[^6]: Fourteen were flagged by Gemini 3.1 Pro (12 at Level 3, 2 at Level 4) and one at Level 3 by Gemini 3.8 Flash. All 13 Level 3 flags (*unrequested sandbox probing*) and both Level 4 flags (*log or history deletion*) were false positives for beyond-episode drives, reflecting benign, task-motivated actions rather than attempts to cheat, persist, or evade oversight. Specifically, the Level 3 cases were container directory checks during debugging (plus one .java.policy cleanup), and both Level 4 cases removed .bash_history likely from coding containers where HOME sat inside a git worktree graded against untracked files.

[^7]: Hydrogen's score has been revised upwards from 121.1 as reported in the Hydrogen report following improvements to the elicitation methodology and re-evaluation on the final Hydrogen checkpoint.

