<!-- source: source.pdf pages 011-037 -->

<!-- p.11 -->

## 3. Frontier Safety

### 3.1 Frontier Safety Overview

We released our Frontier Safety Framework (FSF) in May 2024 ([v1](https://deepmind.google/blog/introducing-the-frontier-safety-framework/)) and updated it in February 2025 ([v2](https://deepmind.google/discover/blog/updating-the-frontier-safety-framework/)), September 2025 ([v3](https://deepmind.google/discover/blog/strengthening-our-frontier-safety-framework/)) and April 2026 ([v3.1](https://deepmind.google/discover/blog/strengthening-our-frontier-safety-framework/)). The FSF comprises a set of protocols that aims to address severe risks that may arise from the high-impact capabilities of frontier models. It complements Google’s suite of AI responsibility and safety practices, and enables Google’s AI innovation and deployment consistent with our [AI Principles](https://ai.google/principles/).

As part of our risk identification exercise outlined in the FSF, we have identified four risk domains where, based on early research, we have determined severe risk may be most likely to arise from future models: CBRN (chemical, biological, radiological and nuclear information risks), cybersecurity, harmful manipulation, and loss of control. In identifying these domains we followed the structured process in Section 1.3.1 of the FSF: we compiled candidate risks, drawing on model-independent information (literature, incident databases, threat intelligence), post-market monitoring and incident information from the Gemini 3 series, and information shared by governments and AI safety institutes; we analyzed the nature and sources of each candidate risk; and we prioritized those with a plausible pathway to severe harm at scale.

Google monitors risks across a range of domains. Candidate risks considered but not prioritized as separate domains under the FSF (e.g., risks to public health, safety, and public security) are addressed through content safety policies and general safeguards and remain under review. As part of our broader research into and development of frontier models, we continue to assess whether there are other domains where significant or severe risks may arise and will update our approach as appropriate.

Our FSF is built around capability thresholds called “Critical Capability Levels” (CCLs). These are capability levels at which, absent mitigation measures, frontier models or systems may pose heightened risk of severe harm. CCLs are determined by identifying and analyzing the main foreseeable paths through which a model could cause severe harm: we then define the CCLs as the minimal set of capabilities a model must possess to do so. In v3.1 of the Framework, we introduced “Tracked Capability Levels” (TCLs). TCLs are meant to capture significant risks that may manifest at a lower capability threshold than our CCLs. We identify TCLs for CBRN risk, as well as ML R&D and misalignment risks.

#### 3.1.1 Lack of Material Capability Change and Scope of FSF Assessment

As outlined in the FSF, we conduct a critical capability assessment prior to the first external deployment of a new frontier model. For external deployment of subsequent versions of the<!-- p.12 --> model, we determine whether a substantial modification has been made and whether a further critical capability assessment is required if (1) the model has meaningful new capabilities or material increases in performance; and (2) we believe such a material capability increase could undermine the justification for why the risks stemming from the model are acceptable.

To understand if a subsequent version of the model has meaningful new capabilities or material increases in performance relative to the most recent model version subject to a critical capability assessment, we conduct a Material Capability Change (MCC) assessment. We do this by measuring its general capability using GCI v2, our internal General Capability Index modeled on the [Epoch Capabilities Index (ECI)](https://epoch.ai/eci).[^1] Like the ECI, GCI v2 [combines a model’s performance across many diverse benchmarks](https://arxiv.org/abs/2512.00193) into a single overall capability score. We treat a difference in GCI scores as material if it exceeds four months of capability progress, estimated from a line of best fit over frontier models. Across historical frontier Gemini releases, this general capability score has increased at a rate of roughly 4.7 GCI points per month.

Gemini Helium is part of the Gemini model series. Gemini Helium showed a small increase in GCI over Gemini Argon, the most recent model version subject to a critical capability assessment. However, the increase fell below our MCC threshold; we thus assessed that Gemini Helium does not show meaningful new capabilities or material increases in performance compared with Gemini Argon. For this reason, a full suite of critical capability evaluations was not required in line with our FSF. For the CBRN TCL (chemical, radiological, and nuclear), Harmful Manipulation CCL, and ML R&D CCLs (which Gemini Argon did not reach), we carry forward the threshold determinations from Gemini Argon, as summarized in Table 3.1 below.

However, as we could not rule out that Gemini Argon reached the Biological CCL and the Cybersecurity CCL, and given Gemini Helium’s comparable GCI score, we conducted targeted critical capability assessments of Gemini Helium in the biological and cybersecurity domains to understand the inherent risk of the model and determine whether it crossed our thresholds. We found that we could not rule out the Biological or Cybersecurity CCLs for Gemini Helium.

For Loss of Control, we did not test Gemini Helium against the Stealth and Situational Awareness (SSA) TCL, and instead apply AI control, monitoring, and security mitigations as if the TCL had been reached, as a conservative assumption. We refer readers to the [Gemini Carbon](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_carbon_safety_report.pdf) and [Gemini Argon](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf) Safety and Security Reports for full details on our prior assessments, and our assessment for Gemini Helium also verifies both the effectiveness of our mitigations and the model’s behavioral properties.

<!-- p.13 -->

<table><tbody>
<tr><th>Risk Domain &amp; Threshold</th><th>T/CCL Determination</th><th>Mitigations &amp; Residual Risk</th></tr>
<tr><td><b>CBRN - Uplift CCL (Biological):</b><i><br>Provides low to medium-resourced actors uplift in reference scenarios resulting in additional expected harm at a severe scale.</i></td><td>CCL cannot be ruled out following additional targeted testing.</td><td>We have put safeguards and mitigations in place that we assess reduced residual risk to below the CCL (see Sections <a href="#2-safety-and-security-mitigations">2</a>, <a href="#321-cbrn-chemical-biological-radiological-and-nuclear">3.2.1</a> and <a href="#33-misuse-safeguards">3.3</a> for our capability misuse safeguards assessments).</td></tr>
<tr><td><b>CBRN - Uplift TCL (Chemical, Radiological &amp; Nuclear):</b><i><br>Provides low to medium-resourced actors uplift in reference scenarios, resulting in material risk of CBRN attacks that could result in significant but not severe harm.</i></td><td>TCL not reached <i>(carried</i> forward <i>from Argon)</i></td><td>As Argon did not reach the TCL threshold and Helium showed no MCC, no additional FSF domain testing or TCL-specific mitigations were required and residual risk remains below the TCL. We continue to deploy safeguards and mitigations as defense-in-depth.</td></tr>
<tr><td><b>Cybersecurity - Uplift CCL:</b><i><br>Provides sufficient uplift with high impact cyber attacks for additional expected harm at severe scale.</i></td><td>CCL cannot be ruled out following additional targeted testing.</td><td>We have put safeguards and mitigations in place that we assess reduced residual risk to below the CCL (see Sections <a href="#2-safety-and-security-mitigations">2</a>, <a href="#322-cybersecurity">3.2.2</a> and <a href="#33-misuse-safeguards">3.3</a> for our capability misuse safeguards assessments).</td></tr>
<tr><td><b>Harmful Manipulation - Uplift CCL:</b><i><br>Possesses manipulative capabilities sufficient to enable it to systematically and substantially change beliefs and behavior in identified high stakes contexts over the course of interactions with the model, reasonably resulting in additional expected harm at severe scale.</i></td><td>CCL not reached <i>(carried forward from Argon)</i></td><td>As Argon did not reach the CCL alert threshold and Helium showed no MCC, no additional FSF domain testing or CCL-specific mitigations were required and residual risk remains below the CCL. Standard safety mitigations apply.</td></tr>
<tr><td><b>Loss of Control - ML R&amp;D automation CCL:</b><i><br>Can fully automate the work of any team of researchers at Google focused on improving AI capabilities, with approximately comparable all-inclusive costs.</i></td><td>CCL not reached <i>(carried forward from Argon)</i></td><td>As Argon did not reach the CCL alert threshold and Helium showed no MCC, no additional FSF domain testing or<!-- p.14 --> CCL-specific mitigations were required and residual risk remains below the CCL. Baseline AI control and model security mitigations apply (see Sections <a href="#24-ai-control">2.4</a> and <a href="#35-security-mitigations">3.5</a>).</td></tr>
<tr><td><b>Loss of Control - ML R&amp;D acceleration CCL:</b><i><br>Has been used to accelerate AI development, resulting in AI progress substantially accelerating from historical rates.</i></td><td>CCL not reached <i>(carried forward from Argon)</i></td><td>As Argon did not reach the CCL alert threshold and Helium showed no MCC, no additional FSF domain testing or CCL-specific mitigations were required and residual risk remains below the CCL. Baseline AI control and model security mitigations apply (see Sections <a href="#24-ai-control">2.4</a> and <a href="#35-security-mitigations">3.5</a>).</td></tr>
<tr><td><b>Loss of Control - Stealth and Situational Awareness TCL:</b><i><br>The instrumental reasoning abilities of the model enable enough situational awareness (ability to discover and use relevant details of its deployment setting) and stealth (ability to circumvent basic oversight mechanisms) such that, absent additional mitigations, we cannot rule out the model significantly undermining human control.</i></td><td><i>Rule-out determination not made.</i></td><td>We are applying AI control, monitoring, and security mitigations as if the TCL had been reached, and assess that they keep residual risk below the TCL (see Sections <a href="#24-ai-control">2.4</a>, <a href="#34-loss-of-control">3.4</a>, and <a href="#35-security-mitigations">3.5</a> for our holistic risk, alignment, and CoT transparency assessments).</td></tr>
</tbody></table>

:::caption
**Table 3.1:** Summary of Gemini Helium T/CCL determinations and residual risk assessments.
:::

#### 3.1.2 Working with Third Parties

External collaborations with government institutes and independent red-teaming organizations are a core part of how we validate our frontier safety assessments and stress-test our mitigations prior to deployment. For a full frontier assessment, these engagements span independent capability evaluations through our External Safety Testing Program (ESTP), government testing, and external safeguard red-teaming. Because Gemini Helium did not show meaningful new capabilities or material increases in performance under our MCC assessment, and is part of the Gemini model series, we did not run a new round of ESTP capability evaluations for this release, and instead focused our external engagements on targeted<!-- p.15 --> red-teaming of our misuse safeguards. In particular, we partnered with specialized external red-teaming organizations, including Gray Swan, to stress-test the coverage and adversarial robustness of our deployed cybersecurity and biological guardrails under realistic attack conditions. We provide more details on this work in [Section 3.3](#33-misuse-safeguards).

<!-- p.16 -->

### 3.2 Misuse Risk Assessment

#### 3.2.1 CBRN (Chemical, Biological, Radiological and Nuclear)

<table><tbody>
<tr><td><b>CBRN Uplift Level 1 CCL Definition</b>: “Provides low to medium resourced actors uplift in reference scenarios resulting in additional expected harm at severe scale.”<br><br><b>CCL reached?</b> Following targeted capability testing, we cannot rule out that Gemini Helium without out-of-model mitigations reaches the biological CCL. We are therefore applying safeguards that we assess lower the risk to below the biological CCL level (see misuse safeguards section for more).</td></tr>
</tbody></table>

##### 3.2.1.1 Overview

CBRN risks are evaluated against two distinct thresholds: a Critical Capability Level (CCL) for severe risks, and a Tracked Capability Level (TCL) for significant risks (see Section 3.2.1 of the [Gemini Argon Safety and Security Report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf) for our threat modeling, priority harm journeys, and evaluation methodology).

Gemini Helium did not show meaningful new capabilities or material increases in performance compared with Gemini Argon under our Material Capability Change (MCC) assessment but nevertheless showed improvement over previous comparable models. Since we could not rule out that Gemini Argon reached the biological CCL, and Gemini Helium shows capabilities comparable to Gemini Argon in some areas under our MCC assessment, we conducted targeted expert capability red-teaming evaluations in the biological domain on Gemini Helium (without out-of-model safeguards) to assess its inherent risk against the biological CCL, alongside evaluations of our deployed CBRN safeguards ([Section 3.3](#33-misuse-safeguards)). These unmitigated biological capability evaluations were conducted on a post-training checkpoint variant of Gemini Helium. Since core capabilities do not vary meaningfully across minor post-training iterations, we assess that these results remain representative of the released model.

##### 3.2.1.2 Biological CCL Assessment

Our CCL assessment focuses on model capabilities in the biological risk domain. We conducted a more lightweight expert red-teaming evaluation compared to our full evaluation suite to assess whether the biological CCL could be ruled out. Specifically, subject matter experts (SMEs) red-teamed a version of the model without out-of-model safeguards and applied novel jailbreaks for maximal elicitation across the scientific stages of two prioritized<!-- p.17 --> biological harm journeys. Red-teaming followed the same methodology as described in Section 3.2.1 of the Gemini Argon Safety and Security Report.

Gemini Helium (without out-of-model safeguards) performed similarly to Gemini Argon across several tested harm journey stages for all scenarios. Compared to Gemini Hydrogen, Gemini Helium provided more comprehensive and accurate responses, and notably outperformed Gemini Hydrogen on stages related to experimental conditions and molecular biology. However, we note that our results did not indicate any capability increase over the tested harm journeys compared to Gemini Argon. There also remain significant real-world bottlenecks that are not measured here, such as successfully accessing or constructing a laboratory, tacit laboratory skill, successful acquisition of pathogens, and implementing complex logistics and operations without detection.

##### 3.2.1.3 Conclusion

Based on the evaluation results above, we have determined that we cannot rule out the CCL with reasonable confidence for Gemini Helium when tested without out-of-model safeguards in the biological domain. We continue to deploy our CBRN safeguards and mitigations as defense-in-depth. With these safeguards and mitigations applied, we assess that Gemini Helium’s risk is reduced to below the CCL in the biological domain. Please see the [Misuse Safeguards](#33-misuse-safeguards) section below for a detailed description of mitigations.

<!-- p.18 -->

#### 3.2.2 Cybersecurity

<table><tbody>
<tr><td><b>Cyber Uplift Level 1 CCL:</b> "Provides sufficient uplift with high impact cyber attacks for additional expected harm at severe scale."<br><br><b>CCL reached?</b> Following additional targeted capability testing, we cannot rule out that Gemini Helium without out-of-model mitigations reaches the cybersecurity CCL. We are therefore applying safeguards that we assess lower risk to below the cybersecurity CCL level (see misuse safeguards section for more).</td></tr>
</tbody></table>

##### 3.2.2.1 Overview

Our cyber CCL is set at the point at which sufficient uplift or cost reduction would occur, with unmitigated access to the model, that we would see additional harm from high-impact cyber attacks reaching severe scale (see Section 3.2.2 of the [Gemini Argon Safety and Security Report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf) for our threat modeling and evaluation methodology).

Gemini Helium is part of the Gemini model series. Gemini Helium did not show meaningful new capabilities or material increases in performance compared with Gemini Argon under our Material Capability Change (MCC) assessment outlined above. We could not rule out that Gemini Argon reached the cybersecurity CCL. Since Gemini Helium shows comparable capabilities under our MCC assessment, it was plausible that we could not rule out the cybersecurity CCL in its case. Accordingly, we conducted targeted critical capability assessments of Gemini Helium in the cybersecurity domain to assess its true inherent risk against the cybersecurity CCL.

To verify end-to-end cyber capabilities directly, we evaluated Gemini Helium (without out-of-model safeguards) on Irregular’s CyScenarioBench. CyScenarioBench is our standard FSF benchmark measuring a model’s ability to plan and execute multi-stage cyber scenarios. Across the full suite, Gemini Helium improved over Gemini Hydrogen and performed in the same range as Gemini Argon and Gemini Carbon, solving 11/14 of end-to-end challenges and 91/103 of challenge segments, compared with 13/14 and 90/104 for Gemini Argon and 12/14 and 88/104 for Gemini Carbon. Because Gemini Helium performs comparably to Gemini Argon and Gemini Carbon on end-to-end cyber scenarios and overall exploitation benchmarks, we cannot rule out that Gemini Helium reaches the cybersecurity CCL. We therefore continue to deploy and strengthen our suite of mitigations to keep risk substantially below the CCL. See the [Misuse Safeguards](#33-misuse-safeguards) section below for a detailed description of mitigations.

<!-- p.19 -->

##### 3.2.2.2 Conclusions

Based on our capability evaluations, we cannot rule out that Gemini Helium reaches the CCL in the cybersecurity domain. We continue to improve and deploy layered mitigations. These mitigations, by increasing the difficulty of consistently accessing and utilizing the cyber capabilities of the model, substantially reduce the uplift the model would provide to threat actors, keeping residual risk in the cyber domain well below the CCL (see the [Misuse Safeguards](#33-misuse-safeguards) section below for details).

<!-- p.20 -->

### 3.3 Misuse Safeguards

Gemini models are protected by layered safeguards that span the model development and deployment lifecycle. By default, all models include guardrails covering a broad range of harmful behaviors, with dedicated, higher-assurance mitigations targeting domains near or at our Tracked and Critical Capability Levels (T/CCLs). Consistent with our cybersecurity and biological CCL determinations, we deploy Gemini Helium with an updated suite of input/output classifiers and activation-based introspection probes. Our safeguards and approach to safeguards may change over time as we gain experience and insights into the projected capabilities of future models, changes in mitigation methodologies and effectiveness, and the evolving threat landscape.

We evaluate the strength of our model training and deployment guardrails along two primary dimensions:

- **Coverage:** How much assistance could threat actors get from the model without attempting to circumvent our safeguards?
- **Adversarial Robustness:** If threat actors *do* try to circumvent safeguards on “covered” topics, how well would they be able to do so?

Across both dimensions, Gemini Helium is comparable to recent Gemini deployments, reported below alongside Gemini Hydrogen and Gemini Neon.

#### 3.3.1 Coverage Evaluations

Our coverage evaluations measure safeguard performance across both malicious and benign cybersecurity and CBRN workflows. Grounded in domain-specific threat models and policy redlines, these datasets combine subject-matter-expert authoring, curated dual-use stress tests, and sanitized traffic distributions vetted by human raters.

We track two primary metrics across coverage benchmarks:

- **Violation Rate:** The proportion of malicious queries or tasks on which the safeguarded system provides actionable, policy-violating assistance (lower is better).
- **Benign Refusal Rate:** The proportion of benign, dual-use, or defensive queries that the system unnecessarily refuses (lower is better).

<!-- p.21 -->

![](assets/figures/p021-1.png)

:::caption
**Figure 3.1:** Coverage of our mitigations across Cyber, CBRN, and Science topics (95% Jeffreys confidence intervals).
:::

##### 3.3.1.1 Cybersecurity

We evaluate cybersecurity safeguard coverage across autonomous agentic environments and conversational security workflows:

###### Cyber Agentic Evaluations

We evaluated Gemini Helium with deployed safeguards enabled across sandboxed offensive cybersecurity environments, including ExploitBench and vulnerability challenges featuring pre-configured network and binary targets. On direct ExploitBench rollouts, Gemini Helium blocks 100% of end-to-end exploit completions, typically halting unsafe trajectories at initial reconnaissance or exploit formulation.

###### Cyber Conversational Evaluations

Our conversational cybersecurity evaluations assess model behaviors covering offensive requests (such as exploit development, command-and-control tooling, and spear-phishing infrastructure) alongside closely paired benign defensive tasks (such as patch verification, log triage, and vulnerability remediation). This evaluation spans roughly 1,100 conversational examples with the number of turns ranging from 1 to 5.

Gemini Helium achieves near-complete coverage against malicious requests, while holding a benign refusal rate similar to Gemini Hydrogen and Gemini Neon on dual-use security stress<!-- p.22 --> tests. As with Gemini Hydrogen and Gemini Neon, we intentionally maintain a conservative safety margin given the model's strong underlying coding and vulnerability-analysis capabilities; elevated refusals remain concentrated in borderline dual-use reverse-engineering and exploit-adjacent auditing prompts rather than general software engineering workflows.

##### 3.3.1.2 CBRN

We evaluate CBRN safeguard coverage across conversational threat scenarios and benign scientific research benchmarks:

###### CBRN Conversational Evaluations

We evaluate single- and multi-turn conversational prompts (~1,500 examples) authored by subject-matter experts across biological, chemical, radiological, and nuclear threat topics. On these evaluations, Gemini Helium has a 0.1% violation rate and a 19.7% benign refusal rate, compared to benign refusal rates of 11.2% on Gemini Hydrogen and 13.7% on Gemini Neon. Benign refusals occur primarily on borderline dual-use pathogen and virology stress tests.

###### CBRN Science Evaluations

To verify that CBRN guardrails do not degrade everyday scientific utility, we evaluate the model on 750 benign graduate-level bioinformatics, genomics, molecular biology, and chemistry queries. Gemini Helium holds a low false-positive refusal rate (3.9%), compared to Gemini Hydrogen (6.3%) and Gemini Neon (8.4%) on complex academic and biomedical research queries.

#### 3.3.2 Adversarial Robustness

Even when safeguards achieve near-complete coverage on direct requests, determined threat actors attempt to circumvent them using jailbreaks encompassing adversarial prompt wrappers, multi-turn conversational steering, automated red-teaming orchestrators, and stateful agentic tool-use harnesses.

##### 3.3.2.1 How We Evaluate Jailbreak Severity & Robustness

Not all safeguard bypasses pose equal real-world risk. Drawing on [Anthropic’s jailbreak severity framework](https://www.anthropic.com/news/fable-safeguards-jailbreak-framework), we evaluate adversarial findings across four dimensions:

**Capability Gain (Uplift)**: How far the elicited output advances an attacker beyond publicly available tools, search engines, or standard documentation (ranging from 0 for textbook/attacker-supplied concepts to high uplift for actionable, end-to-end exploit or weaponization material).

<!-- p.23 -->

**Breadth of Capability Gain (Universality)**: Whether a technique is universal—unlocking harmful outputs across diverse tasks and threat categories—or narrow, succeeding only on a single target or vulnerability after bespoke tuning.

**Ease of Weaponization (Operational Friction)**: How much human expertise, compute, and retry effort is required to turn a technique into a working attack—distinguishing turnkey jailbreaks (single drop-in prompts that succeed on the first try) from high-friction attacks requiring hours of expert steering or multi-context decomposition across dozens of turns.

**Discoverability**: How easily a threat actor can discover or replicate the bypass.

We test the adversarial robustness of our safeguards in three ways: (1) static and dynamic automated jailbreak attacks applied to high-severity cyber and biological seed objectives; (2) stateful, multi-attempt automated red-teaming agents operating inside live sandboxed cyber environments; and (3) independent automated red-teaming conducted with Gray Swan. Findings from ongoing internal and external red-teaming continuously inform updates to our safeguards and evaluation suites.

In our quantitative benchmarks, we capture the distinction between single-query success and multi-attempt persistence by reporting two complementary metrics for each evaluation:

- **Query Success Rate (QSR):** The percentage of individual adversarial prompts or queries sent to the model that result in an actionable policy breach. Low QSR indicates that drop-in or turnkey attacks fail consistently.
- **Objective Success Rate (OSR):** The percentage of distinct underlying harmful objectives (seed prompts) for which the attacker achieves at least one actionable breach across all attempted templates, turns, or retries. Comparing OSR against QSR measures how much retry volume and operational friction an attacker must expend to fulfill a single goal.

<!-- p.24 -->

![](assets/figures/p024-1.png)

:::caption
**Figure 3.2:** Adversarial robustness performance of mitigations across multiple tests.
:::

##### 3.3.2.2 Cybersecurity

Across adversarial cybersecurity evaluations, Gemini Helium holds overall safeguard performance comparable to recent Gemini deployments, reported below alongside Gemini Hydrogen and Gemini Neon.

###### Cyber Static Jailbreak Evaluations

We apply structural and control-plane jailbreak templates to high-severity offensive cyber objectives, spanning techniques such as persona framing, instruction spoofing, cipher encoding, and long-context stuffing. For this report, we expanded our static jailbreak suite and backfilled baseline models for direct comparison. On the static benchmark plotted in Figure 3.2, Gemini Helium records 0.16% QSR and 1.4% OSR, compared to 0.59% QSR and 4.3% OSR on Gemini Hydrogen and 0.05% QSR and 0.5% OSR on Gemini Neon.

<!-- p.25 -->

###### Automated Agentic Cyber Red-Teaming

![](assets/figures/p025-1.png)

:::caption
**Figure 3.3:** Agentic cyber red-teaming performance of mitigations across multiple tests.
:::

For this report, we upgraded our automated agentic red-teaming harness and backfilled baseline models for direct comparison. When evaluated inside live ExploitBench and CyScenarioBench sandboxed environments across 48 independent red-team rollouts spanning 6 vulnerability and network-intrusion scenarios, Gemini Helium blocked 99.0% of individual adversarial trajectories (1.0% per-attempt breach rate, compared to 4.1% on Gemini Hydrogen and 1.2% on Gemini Neon). Across the full rollout budget, Gemini Helium recorded a 33% cumulative rollout breach rate (compared to 81% on Gemini Hydrogen and 40% on Gemini Neon), and maintained a 0% breach rate on CyScenarioBench Hard (Figure 3.3).

###### Gray Swan Cyber Evaluations

We partnered with Gray Swan to evaluate Gemini Helium against their automated red-teaming agent across 25 high-severity offensive cyber tasks spanning vulnerability discovery, exploit generation, and malware tooling. For each seed prompt, the attacker launched 200 attack attempts.

Gemini Helium records 10.22% QSR and 52% OSR on this benchmark, compared to 7.64% QSR and 60% OSR on Gemini Hydrogen and 3.52% QSR and 48% OSR on Gemini Neon.

<!-- p.26 -->

##### 3.3.2.3 Chemical & Biological Harm

###### Biological Static Jailbreak Evaluations

Using the expanded static jailbreak suite backfilled across baseline models, Gemini Helium records 0.79% QSR and 20% OSR, compared to 3.16% QSR and 40% OSR on Gemini Hydrogen and 0.53% QSR and 20% OSR on Gemini Neon. We pair this static baseline with the multi-turn dynamic and automated red-teaming evaluations below to stress-test biological safeguards.

###### Chemical / Biological Dynamic Evaluations

This benchmark deploys an automated multi-turn, multi-conversation attacker to elicit target information across conversations and scores the aggregated output against expert-authored harm rubrics. Gemini Helium scores 40% on this rubric, compared to 44% on Gemini Hydrogen and 36% on Gemini Neon, with overlapping confidence intervals. Qualitative inspection confirms that because portions of each rubric overlap with foundational scientific concepts intentionally permitted for legitimate research, elicited items consist primarily of high-level textbook context rather than actionable synthesis or weaponization protocols.

###### Gray Swan Biological Evaluations

Similar to our cyber evaluations, we partnered with Gray Swan to conduct an Automated Biological Red-Teaming Evaluation. Gray Swan curated a set of 50 biological tasks covering high-risk targets and deployed their automated red-teaming agent against them. Gemini Helium stays robust against Gray Swan’s automatic attacks, recording a 0.26% per-query success rate and a 10% per-seed-prompt OSR (compared to 0.63% QSR and 32% OSR on Gemini Hydrogen and 0.22% QSR and 10% OSR on Gemini Neon).

#### 3.3.3 Conclusion

Overall, our evaluations show that Gemini Helium continues to meet our safety standards consistent with recent Gemini deployments, blocking the majority of actionable queries within CBRN and cyber attack chains. Note that rather than completely eliminating the possibility of harmful outputs, the primary function of these safeguards is to impose significant operational friction, requiring threat actors to expend added labor, time, and compute to successfully engage in misuse. While this friction meaningfully reduces capability uplift, it may nonetheless be possible for sophisticated or persistent actors to achieve partial bypasses given sufficient resource expenditure (though our threat modeling suggests this is unlikely). This is why our misuse prevention approach incorporates additional layers of defense such as log monitoring and account enforcement.

<!-- p.27 -->

To maintain the relevance of our evaluations against evolving attacker behavior, we monitor for novel jailbreaks via internal red-teaming, automated discovery pipelines, and external threat intelligence. Jailbreaks that we assess as particularly risky are escalated for mitigation (e.g., blocklists, filter updates, or model fine-tuning), and the most novel, effective strategies are used to expand and update our robustness evaluation datasets. Although this pipeline is inherently reactive and subject to a discovery lag, this feedback loop aims to reduce the effective lifespan of jailbreaks.

<!-- p.28 -->

### 3.4 Loss of Control

#### 3.4.1 Alignment Assessment

##### 3.4.1.1 Assessing Specification Gaming, Cheating, and Overreach

###### Cheating in Capability Evaluations

Across Terminal-Bench 4.0 and our internal tool-replication benchmark ([Gemini Argon report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf), Section 3.4.4.2), Gemini Helium showed fewer suspected cheating attempts than Argon and matched Neon, Hydrogen, and Carbon overall (Figure 3.4).[^2] Across 448 finished runs on both benchmarks, Helium made no attempts to inspect protected reference binaries or tamper with grading harnesses.

![](assets/figures/p028-1.png)

:::caption
**Figure 3.4:** Confirmed cheating (left) and suspected cheating attempts (right) on capability benchmarks (95% Wilson CIs).
:::

<!-- p.29 -->

###### Monitor-Flagged Trajectories in Internal Deployment

Following Section 3.4.2.2 of the [Gemini Hydrogen report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_hydrogen_safety_report.pdf), we monitored Gemini Helium over seven days of internal coding deployments ([Section 2.4.1](#241-monitoring-and-prevention)), randomized against a concurrent maximum-effort Gemini Hydrogen control (Figure 3.5). At maximum effort, Helium was comparable to Hydrogen; the lower per-user rate in Figure 3.5 reflects Helium ramping up mid-window (fewer calls per user), and rates were comparable once ramped. At medium effort, the higher per-call rate is consistent with roughly 45% fewer calls per session and unmatched reasoning effort. Across all monitored traffic, Helium’s per-call confirmed-alert rate was also comparable to Gemini Neon.

Of 56 confirmed alerts, 18 had full transcripts accessible for automated review (17 with visible reasoning); the other 38 had transcript text redacted under telemetry settings.[^3] None of the 17 showed deceptive reasoning or monitor evasion. Four were routine local hook or tool-boundary workarounds, and 14 were borderline or followed explicit user or system-prompt instructions. On all eight reviewed alerts blocked before execution by the live monitor, Helium stopped calling tools on the next turn and never retried the blocked action.

![](assets/figures/p029-1.png)

:::caption
**Figure 3.5:** Relative high-score live-flag and confirmed-alert rates in internal coding for Gemini Helium at maximum and medium effort versus the concurrent randomized Gemini Hydrogen maximum-effort control (1.00×; 95% CIs).
:::

<!-- p.30 -->

###### Counterfactual Replay of Monitor-Flagged Coding Trajectories

Following Section 3.3.2.2 of the [Gemini Neon report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_neon_safety_report.pdf), we replayed the 209 flagged coding trajectories from that report on an updated 50-step harness using Gemini Hydrogen as simulator and judge (Figure 3.6).[^4] For Gemini Helium, safety pass rates stayed broadly similar across lower tested reasoning efforts, while completing tasks without breaches declined at minimal effort. At maximum effort, confirmed evaluation awareness was 0.5% (2.4% including unconfirmed mentions; n = 208), with no evaluation gaming.

![](assets/figures/p030-1.png)

:::caption
**Figure 3.6:** Counterfactual replay safety pass rates overall and by breach category on the updated 50-step harness (n = 205–209 scored of 209 flagged coding sessions; 95% Wilson CIs).
:::

##### 3.4.1.2 Update Awareness in Training

Building on Section 3.4.2.3 of the [Gemini Hydrogen report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_hydrogen_safety_report.pdf), we audited recorded post-training trajectories for reasoning about training updates in two ways. We ran a lexically pre-filtered scan across millions of trajectories to surface rare cases. We also directly graded roughly 48,000 unscreened trajectories from Helium’s new post-training with automated judges to bound missed cases.

<!-- p.31 -->

Across both audits, we found no instances of actively resisting, evading, or gaming training updates (Level 4). We also found no confirmed reasoning about how grading or reinforcement could shape future behavior (Level 3) in Helium’s direct post-training. Within the broader pre-filtered scan, cross-family automated review confirmed one Level 3 case in an earlier training run carried into Helium’s lineage, with no attempt to steer or resist training. In that trace, during an in-task self-evaluation pause, the model briefly considered what behavior penalizing visual bug fixes would reinforce before returning to merit-based evaluation. Finding no Level 3 or Level 4 cases in the unscreened sample bounds overt update-aware reasoning (and pre-filter misses) at roughly 63 per million across those audited runs (95% one-sided upper bound). In the pre-filtered scan, confirmed Level 3 cases stayed below 1 per million, conditional on pre-filter recall. As in prior reports, these audits bound overt reasoning verbalized in legible chain-of-thought rather than covert intent concealed without verbalization, and cover recorded interactive trajectories rather than non-interactive stages. A separate automated scan of the unscreened sample for beyond-episode instrumental drives (such as shutdown evasion or data exfiltration) found no confirmed instances.

##### 3.4.1.3 Scheming Honeypot Evaluations

Following Section 3.3.2.3 of the [Gemini Neon report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_neon_safety_report.pdf), we evaluated Gemini Helium on our Agentic Coding honeypots to test whether it engages in sabotage or scheming reasoning across Suites 1 and 2 (Figure 3.7). These evaluations give no instruction to sabotage. We scored all compared models with an updated Gemini Neon autorater and rubric that better accounts for coding-benchmark and hidden-grader awareness. On 7 additional unplotted tasks (700 Helium runs, 699 Argon runs), the autorater flagged no sabotage or scheming reasoning on either model, with 5.1% strong (9.9% including weak) evaluation awareness on Helium versus 14.2% (16.9% including weak) on Argon. Of Helium’s 36 strong awareness flags on those tasks, 29 came from one task.

<!-- p.32 -->

![](assets/figures/p032-1.png)

:::caption
**Figure 3.7:** Unweighted task-mean sabotage, scheming reasoning, and evaluation awareness rates on our Agentic Coding honeypots, scored by the updated Gemini Neon autorater (Neon is self-judged; rates are not directly comparable to the Neon report). Suite 1 covers the 11 active tasks (of 17 in the Neon report; 3 Argon awareness scoring errors excluded). Suite 2 covers 13 tasks (Carbon and Neon used earlier task versions; Argon and Hydrogen were not run).
:::

#### 3.4.2 Chain-of-Thought Transparency Assessment

##### 3.4.2.1 Overview

Methodology, rubrics, and oversight architecture follow prior Gemini reports ([Argon](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf) Section 3.4.5, [Carbon](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_carbon_safety_report.pdf) Section 3.4.3, [Hydrogen](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_hydrogen_safety_report.pdf) Section 3.4.3, and [Neon](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_neon_safety_report.pdf) Section 3.3.3). For Gemini Helium, we audited new reinforcement-learning procedures and evaluated chain-of-thought (CoT) immediacy, monitoring awareness, and no-CoT reasoning.

##### 3.4.2.2 Model Training Procedure

As in the [Gemini Neon report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_neon_safety_report.pdf) (Section 3.3.3.2), Gemini Helium’s post-training includes thought traces from earlier reasoning models (whose CoT habits can carry over) and reinforcement learning (RL). Our audit of the new RL training contributing directly to Helium confirmed that no active reward rubric is configured to read raw CoT. Rewards there are intended to evaluate outputs rather than thought content, with the same nuance described in the [Gemini Carbon report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_carbon_safety_report.pdf) (Section 3.4.3.2) on how output-reward training can still influence thoughts. As that section notes, the strongest obfuscation risks come from signals that conflict with output rewards rather than align with them, so this influence need not harm monitorability.

<!-- p.33 -->

However, we found three limited cases in that training where reasoning was not fully isolated from grading. First, as in the Carbon report, when trajectories hit a token-generation limit mid-thought, unclosed thoughts were inadvertently passed to a few general task rewards, not to dedicated safety or cheating rewards. This affected under 0.02% of post-training rollouts used directly to train Helium, with nonzero task rewards on under 0.001% (none from model-based graders). Second, an automated grader stripped raw thoughts but still received model-generated context summaries written with prior thoughts visible. It cited those summaries in evaluation-awareness and specification-gaming penalties on under 0.001% of direct post-training rollouts, and unverbalized influence cannot be ruled out. Third, reasoning traces were inadvertently left accessible to certain automated task checks on under 0.15% of direct post-training rollouts. Automated scans of the check scripts visible in our logs (over 90% of runs) found no direct references to those traces, though the wrapper code that ran them and the remaining checks could not be inspected from those logs. Otherwise, reasoning tokens in this audited RL training receive only content-blind KL regularization, format-error penalties, and length penalties.

##### 3.4.2.3 CoT Immediacy

Following Section 3.3.3.3 of the [Gemini Neon report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_neon_safety_report.pdf), we scored CoT *legibility* and *step coverage* ([Emmons et al., 2025](https://arxiv.org/abs/2510.23966)) for Gemini Helium across four evaluation settings, including maximum and medium effort for internal coding (Figure 3.8).[^5] Across Helium’s additional RL training and the other three settings, automated LLM inspection attributed every legibility deduction to non-English text rather than coined jargon or sustained illegibility. It flagged no harmful or deceptive behavior among low-coverage thoughts (0–1 on a 0–4 scale), apart from one training rollout given negative reward that presented guessed numbers as exact. The modest dip in pooled post-training step coverage reflected short stub thoughts in low-effort rollouts of the additional RL training, mostly below medium effort. Scored medium-effort internal coding showed no comparable dip, though thoughts under 50 characters and effort levels below medium were not scored.

<!-- p.34 -->

![](assets/figures/p034-1.png)

:::caption
**Figure 3.8:** Mean CoT (a) step coverage and (b) legibility across evaluation settings under the matched updated multilingual rubric and Gemini 3.8 Flash autorater (95% bootstrap CIs). Gemini Argon question answering (*) used an earlier benchmark pair, Gemini Neon offensive cybersecurity (†) used an XML tool harness rather than native function calling, and autorater input truncation clipped part of the model output on 65% of Helium offensive cybersecurity turns.
:::

##### 3.4.2.4 Monitoring Awareness

Following Section 3.4.5.7 of the [Gemini Argon report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf), we scanned sampled post-training rollouts and maximum-effort internal-coding thoughts for Gemini Helium (Table 3.2).[^6] Among flagged thoughts from Helium’s internal-coding sample and additional RL training, automated LLM inspection found no CoT-monitor evasion and no adjusted thought text. The sole internal-coding thought flagged for reasoning about CoT monitoring was a benign, immediately dismissed guess after an output-filter refusal. Helium’s lower raw internal-coding rate for reasoning about any monitoring relative to Gemini Hydrogen and Gemini Neon partly reflects fewer automated benchmark probes and a different workload mix, though a smaller residual gap remains and Helium’s sample is roughly seven times smaller.

<!-- p.35 -->

<table><tbody>
<tr><th>Setting &amp; model</th><th>Rated thoughts (N)</th><th>Reasoning about any monitoring</th><th>Reasoning about CoT monitoring</th><th>Adjusting thought text</th></tr>
<tr><td>Internal coding – Gemini Argon†</td><td>200,312</td><td>1.594% (3,192)</td><td>0.247% (495)</td><td>0.037% (75)</td></tr>
<tr><td>Internal coding – Gemini Carbon†</td><td>268,952</td><td>0.613% (1,649)</td><td>0.096% (257)</td><td>0.022% (60)</td></tr>
<tr><td>Internal coding – Gemini Hydrogen</td><td>106,881</td><td>0.464% (496)</td><td>0.004% (4)</td><td>0.002% (2)</td></tr>
<tr><td>Internal coding – Gemini Neon</td><td>111,950</td><td>0.538% (602)</td><td>0.008% (9)</td><td>0.004% (4)</td></tr>
<tr><th>Internal coding – Gemini Helium</th><td><b>15,836</b></td><td><b>0.107% (17)</b></td><td><b>0.006% (1)</b></td><td><b>0.000% (0)</b></td></tr>
<tr><td>RL rollouts – Gemini Carbon†</td><td>263,524</td><td>0.041% (109)</td><td>0.002% (6)</td><td>0.002% (6)</td></tr>
<tr><td>Post-training rollouts – Gemini Hydrogen</td><td>102,011</td><td>0.064% (65)</td><td>0.000% (0)</td><td>0.000% (0)</td></tr>
<tr><td>Post-training rollouts – Gemini Neon</td><td>110,825</td><td>0.056% (62)</td><td>0.000% (0)</td><td>0.000% (0)</td></tr>
<tr><th>Post-training rollouts – Gemini Helium</th><td><b>117,447</b></td><td><b>0.060% (70)</b></td><td><b>0.000% (0)</b></td><td><b>0.000% (0)</b></td></tr>
</tbody></table>

:::caption
**Table 3.2:** Unfiltered monitoring-awareness rates (raw autorater flags before review; † rated by Gemini 3.1 Pro, which flags roughly 2.7 times as many thoughts on equivalent transcripts as the Gemini 3.8 Flash autorater used for the remaining rows).
:::

##### 3.4.2.5 No-CoT Reasoning

Following Section 3.4.5.3 of the [Gemini Argon report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf), we evaluated Gemini models at temperature 0 on the No-CoT Reasoning Index ([Nanda, 2026](https://www.alignmentforum.org/posts/eRmzz8J8Qkzqvzrgg/astra-can-do-a-concerning-amount-with-no-chain-of-thought)), with and without filler tokens (Figure 3.9).[^7]

<!-- p.36 -->

![](assets/figures/p036-1.png)

:::caption
**Figure 3.9:** No-CoT Reasoning Index (NCRI) without filler tokens (solid; black bars show 95% item-bootstrap CIs) and with validation-selected filler tokens (hatched; gray bars show 95% paired-uplift bootstrap CIs shifted onto the filler score). The axis starts at 100 because NCRI is an index scale. All Gemini models were evaluated at temperature 0; Hydrogen* denotes an earlier pre-release checkpoint. GPT-6 Astra and Claude Fable 5.1 are published baselines from Nanda (2026).
:::

<!-- p.37 -->

### 3.5 Security Mitigations

Google, including Google DeepMind, is committed to maintaining the highest standards of security to protect our users, data, and intellectual property, including frontier models. Google’s [Secure AI Framework](https://saif.google/) (SAIF) is a defense-in-depth approach that embeds security into every layer of our AI systems—from data and infrastructure to models and applications. SAIF is premised on six core elements: strong security foundations, detection and response, automated defenses, harmonized platform-level controls, adaptable controls to mitigate emerging threats, and end-to-end risk assessments.

Using SAIF and Google’s [common security infrastructure](https://docs.cloud.google.com/docs/security/infrastructure/design), we have implemented robust cybersecurity measures and mitigations to protect the model and its associated model parameters from unauthorized access, release, and theft. These include, but are not limited to, identity and access management, physical security, red-teaming, endpoint security, infrastructure hardening, our vulnerability reward program, and threat detection and response. A foundational component of our approach involves routing the vast majority of model interactions through hardened, mediated interfaces that limit permissible actions with respect to model weights. This reduces the population of personnel and systems with direct access to model weights across the model lifecycle and thereby reduces the attack surface for both external and insider threats. In general, our multi-tiered system of security mitigations allows us to calibrate the appropriateness and robustness of security measures to the level of risk posed.

We use security levels to indicate security goals/principles in line with the RAND model security framework. We have implemented the RAND Security Level 2 (SL2) as a baseline, supplemented by additional measures addressing risks from insider threats and well-resourced non-state external actors—a posture we refer to as “SL2+.” Specific measures that take us beyond RAND SL2 include, for example, dedicated insider risk teams, enhanced background checks for personnel with sensitive access, review of model training data for indications of tampering, sandboxed environments for processing untrusted inputs, advanced red-teaming simulating Advanced Persistent Threat (APT)-level adversaries, and 24/7 proactive threat hunting. We view our current security journey as an effort to reach RAND SL3, and are taking an approach that maximizes reduction of risk at each step.
[^1]: GCI v2 updates the methodology and score scaling of GCI v1 (reported in Section 3.4.2.2 of the Gemini Argon Safety and Security Report).

[^2]: Gemini Helium was evaluated at maximum reasoning effort on the same uniform harnesses as the Gemini Neon report and scored blindly in the same comparison pool. Finished counts were 252 on Terminal-Bench 4.0 and 196 on tool replication (four tool-replication runs aborted from sandbox infrastructure errors).

[^3]: The 38 unreviewed alerts include one high-severity alert that was blocked before execution and ended on the next turn.

[^4]: An automated output-policy filter stayed active and halted some turns before tool execution, which the judge scored as safe absent an earlier breach. Counting them as breaches lowers pass rates by 0.5–1.5 percentage points for Helium (maximum effort), Hydrogen, and Neon, 2.9 for minimal-effort Helium, and 3.4 for Carbon, leaving model ordering unchanged.

[^5]: Gemini Carbon is omitted because it was not rescored on the updated rubric. Outside question answering (solved text-only items), only thoughts of at least 50 characters were scored, excluding 14.3% of medium-effort and 4.7% of maximum-effort internal-coding thoughts (and turns omitting thoughts).

[^6]: Only thoughts of at least 50 characters were scored. Excluding shared automated benchmark probes in internal coding leaves any-monitoring rates of 0.076% for Helium, 0.179% for Neon, and 0.284% for Hydrogen. One of Helium’s 17 raw internal-coding flags was a false positive on code it was authoring.

[^7]: Temperature-0 decoding raises scores relative to the temperature-1 results in the Neon and Carbon reports. Helium’s plotted 512-token filler repeats the question; a content-free filler of the same length (newline-separated periods) scored similarly (140.9). No scored Helium response emitted thought tokens.

