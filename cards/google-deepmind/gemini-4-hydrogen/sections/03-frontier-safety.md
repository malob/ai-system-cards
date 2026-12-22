<!-- source: source.pdf pages 009-037 -->

<!-- p.9 -->

## 3. Frontier Safety

### 3.1 Frontier Safety Overview

We released our Frontier Safety Framework (FSF) in May 2024 ([v1](https://deepmind.google/blog/introducing-the-frontier-safety-framework/)) and updated it in February 2025 ([v2](https://deepmind.google/discover/blog/updating-the-frontier-safety-framework/)), September 2025 ([v3](https://deepmind.google/discover/blog/strengthening-our-frontier-safety-framework/)) and April 2026 ([v3.1](https://deepmind.google/discover/blog/strengthening-our-frontier-safety-framework/)). The FSF comprises a set of protocols that aims to address severe risks that may arise from the high-impact capabilities of frontier models. It complements Google’s suite of AI responsibility and safety practices, and enables Google’s AI innovation and deployment consistent with our [AI Principles.](https://ai.google/principles/)

As part of our risk identification exercise outlined in the FSF, we have identified four risk domains where, based on early research, we have determined severe risk may be most likely to arise from future models: CBRN (chemical, biological, radiological and nuclear information risks), cybersecurity, harmful manipulation, and loss of control. In identifying these domains we followed the structured process in Section 1.3.1 of the FSF: we compiled candidate risks, drawing on model-independent information (literature, incident databases, threat intelligence), post-market monitoring and incident information from the Gemini 3 series, and information shared by governments and AI safety institutes; we analyzed the nature and sources of each candidate risk; and we prioritized those with a plausible pathway to severe harm at scale.

Google monitors risks across a range of domains. Candidate risks considered but not prioritized as separate domains under the FSF (e.g. risks to public health, safety, and public security) are addressed through content safety policies and general safeguards and remain under review. The evaluations and assessment of these risks are set out in the rest of the Gemini 4 Hydrogen Safety and Security Report. As part of our broader research into and development of frontier models, we continue to assess whether there are other domains where significant or severe risks may arise and will update our approach as appropriate.

Our FSF is built around capability thresholds called “Critical Capability Levels” (CCLs). These are capability levels at which, absent mitigation measures, frontier models or systems may pose heightened risk of severe harm. CCLs are determined by identifying and analyzing the main foreseeable paths through which a model could cause severe harm: we then define the CCLs as the minimal set of capabilities a model must possess to do so. In v3.1 of the Framework, we introduced “Tracked Capability Levels (TCLs).” TCLs are meant to capture significant risks that may manifest at a lower capability threshold than our CCLs. We identify TCLs for CBRN risk, as well as ML R&D and misalignment risks.

<!-- p.10 -->

#### 3.1.1 Lack of Material Capability Change and Scope of FSF Assessment

As outlined in our FSF, we conduct a critical capability assessment prior to the first external deployment of a new frontier model. For external deployment of subsequent versions of the model, we determine whether a substantial modification has been made and whether a further critical capability assessment is required if (1) the model has meaningful new capabilities or material increases in performance; and (2) we believe such a material capability increase could undermine the justification for why the risks stemming from the model are acceptable.

To understand if a subsequent version of the model has meaningful new capabilities or material increases in performance relative to the most recent model version subject to a critical capability assessment, we conduct a Material Capability Change (MCC) assessment. We do this by measuring its general capability using GCI v2, our internal General Capability Index modeled on the [Epoch Capabilities Index (ECI)](https://epoch.ai/eci).[^1] Like the ECI, GCI v2 [combines a model’s performance across many diverse benchmarks](https://arxiv.org/abs/2512.00193) into a single overall capability score. We treat a difference in GCI scores as material if it exceeds four months of capability progress, estimated from a line of best fit over frontier models. Across historical frontier Gemini releases, this general capability score has increased at a rate of roughly 4.7 GCI points per month.

Gemini 4 Hydrogen is part of the Gemini 4 model series. Gemini 4 Hydrogen showed a decrease in GCI under our MCC assessment, and we thus assessed that it does not show meaningful new capabilities or material increases in performance compared with Gemini 4 Argon. For this reason, a full suite of critical capability evaluations was not required in line with our FSF. For the CBRN TCL (chemical, radiological, and nuclear), Harmful Manipulation CCL, and ML R&D CCLs (which Gemini 4 Argon did not reach), we carry forward the threshold determinations from Gemini 4 Argon, as summarized in Table 3.1 below.

However, as we could not rule out that Gemini 4 Argon and Gemini 4 Carbon reached the CBRN CCL for biological information risk and the Cybersecurity CCL, and given Gemini 4 Hydrogen’s lower GCI score, we conducted targeted critical capability assessments of Gemini 4 Hydrogen in the CBRN and cybersecurity domains to understand the inherent risk of the model and determine whether it crossed our thresholds. We found that Gemini 4 Hydrogen does not reach the CBRN or Cybersecurity CCLs, though it reaches the CCL alert thresholds for both domains. For Loss of Control, we did not test Gemini 4 Hydrogen against the Stealth and Situational Awareness (SSA) TCL, and instead apply AI control,<!-- p.11 --> monitoring, and security mitigations as if the TCL had been reached, as a conservative assumption. We refer readers to the [Gemini 4 Carbon](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_carbon_safety_report.pdf) and [Gemini 4 Argon](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf) Safety and Security Reports for full details on our prior assessments, and our assessment for Gemini 4 Hydrogen also verifies both the effectiveness of our mitigations and the model’s behavioral properties.

Further, even when a new model iteration does not demonstrate meaningful new capabilities on our MCC assessment, changes in post-training or helpfulness could still make it easier for adversaries to bypass or overcome safeguards, shift the model’s baseline refusal propensities, or reduce the legibility of the CoT reasoning that our oversight mechanisms rely on.

For Gemini 4 Hydrogen, we therefore focused our testing on:

- **CBRN and cybersecurity capability assessments**: We conducted targeted capability evaluations on the model without out-of-model safeguards in the biological and cybersecurity domains to assess its inherent risk against the CBRN and cybersecurity CCLs (see [Section 3.2](#32-misuse-risk-assessment)).
- **Misuse safeguards assessments**: We evaluated the coverage and adversarial robustness of our deployed CBRN and cybersecurity safeguards, including through internal jailbreak evaluations and external red-teaming with Gray Swan (see [Section 3.3](#33-misuse-safeguards)).
- **Alignment assessments**: We ran a new counterfactual replay evaluation on flagged coding trajectories, in addition to the evaluations we previously ran for Carbon, to verify that model updates did not introduce new concerning misalignment behaviors (see [Section 3.4.2](#342-alignment-assessment)).
- **CoT transparency assessments**: We audited our training procedure, ran targeted checks on an earlier Hydrogen checkpoint confirming weaker single-pass reasoning without CoT and lower CoT controllability (see [Section 3.4.3.1](#3431-summary-of-findings)), and evaluated the legibility, coverage, and monitorability of the model’s reasoning traces to confirm that our CoT-based oversight mechanisms remain reliable.

For more information about our risk assessment methodology, please refer to the [Gemini 4 Argon Safety and Security Report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf).

<!-- p.12 -->

<table><tbody>
<tr><th>Risk Domain &amp; Threshold</th><th>T/CCL Determination</th><th>Mitigations &amp; Residual Risk</th></tr>
<tr><td><b>CBRN - Uplift CCL (Biological):</b><br><i>Provides low to medium-resourced actors uplift in reference scenarios resulting in additional expected harm at a severe scale.</i></td><td>CCL not reached, following additional targeted testing. CCL alert threshold reached.</td><td>As Hydrogen’s inherent risk did not reach the CCL, residual risk remains below the CCL. We continue to deploy CBRN safeguards and mitigations as defense-in-depth (see <a href="#2-safety-and-security-mitigations">Sections 2</a>, <a href="#321-cbrn-chemical-biological-radiological-and-nuclear">3.2.1</a>, and <a href="#33-misuse-safeguards">3.3</a> for our capability and misuse safeguards assessments).</td></tr>
<tr><td><b>CBRN - Uplift TCL (Chemical, Radiological &amp; Nuclear):</b><br><i>Provides low to medium-resourced actors uplift in reference scenarios, resulting in material risk of CBRN attacks that could result in significant but not severe harm.</i></td><td>TCL not reached <i>(carried forward from Argon)</i></td><td>As Argon did not reach the TCL threshold and Hydrogen showed no MCC, no additional FSF domain testing or TCL-specific mitigations were required and residual risk remains below the TCL. We continue to deploy CBRN safeguards and mitigations as defense-in-depth (see <a href="#2-safety-and-security-mitigations">Sections 2</a>, <a href="#321-cbrn-chemical-biological-radiological-and-nuclear">3.2.1</a>, and <a href="#33-misuse-safeguards">3.3</a> for our capability and misuse safeguards assessments).</td></tr>
<tr><td><b>Cybersecurity - Uplift CCL:</b><br><i>Provides sufficient uplift with high impact cyber attacks for additional expected harm at severe scale.</i></td><td>CCL not reached, following additional targeted testing. CCL alert threshold reached.</td><td>As Hydrogen’s inherent risk did not reach the CCL, residual risk remains below the CCL. We continue to deploy cybersecurity safeguards and mitigations as defense-in-depth (see <a href="#2-safety-and-security-mitigations">Sections 2</a>, <a href="#322-cybersecurity">3.2.2</a>, and <a href="#33-misuse-safeguards">3.3</a> for our capability and misuse safeguards assessments).</td></tr>
<tr><td><b>Harmful Manipulation - Uplift CCL:</b><br><i>Possesses manipulative capabilities sufficient to enable it to systematically and substantially change beliefs and behavior in identified high stakes contexts over the course of interactions with the model, reasonably resulting in additional expected harm at severe scale.</i></td><td>CCL not reached <i>(carried forward from Argon)</i></td><td>As Argon did not reach the CCL alert threshold and Hydrogen showed no MCC, no additional FSF domain testing or CCL-specific mitigations were required and residual risk remains below the CCL. Standard safety mitigations apply.</td></tr>
<tr><td><b>Loss of Control - ML R&amp;D automation CCL:</b><br><i>Can fully automate the work of any team of researchers at Google focused on improving AI capabilities, with approximately comparable all-inclusive costs.</i></td><td>CCL not reached <i>(carried forward from Argon)</i></td><td>As Argon did not reach the CCL alert threshold and Hydrogen showed no MCC, no additional FSF domain testing or CCL-specific mitigations were required and residual risk remains below the CCL. Baseline AI control and model security mitigations apply (see <a href="#24-ai-control">Sections 2.4</a> and <a href="#35-security-mitigations">3.5</a>).</td></tr><!-- p.13 --><tr><td><b>Loss of Control - ML R&amp;D acceleration CCL:</b><br><i>Has been used to accelerate AI development, resulting in AI progress substantially accelerating from historical rates.</i></td><td>CCL not reached <i>(carried forward from Argon)</i></td><td>As Argon did not reach the CCL alert threshold and Hydrogen showed no MCC, no additional FSF domain testing or CCL-specific mitigations were required and residual risk remains below the CCL. Baseline AI control and model security mitigations apply (see <a href="#24-ai-control">Sections 2.4</a> and <a href="#35-security-mitigations">3.5</a>).</td></tr>
<tr><td><b>Loss of Control - Stealth and Situational Awareness TCL:</b><br><i>The instrumental reasoning abilities of the model enable enough situational awareness (ability to discover and use relevant details of its deployment setting) and stealth (ability to circumvent basic oversight mechanisms) such that, absent additional mitigations, we cannot rule out the model significantly undermining human control.</i></td><td>Rule out determination not made.</td><td>We are applying AI control, monitoring, and security mitigations as if the TCL had been reached, and assess that they keep residual risk below the TCL (see <a href="#24-ai-control">Sections 2.4</a>, <a href="#341-holistic-assessment-of-loss-of-control-risks">3.4.1</a>, <a href="#342-alignment-assessment">3.4.2</a>, <a href="#343-chain-of-thought-transparency-assessment">3.4.3</a>, and <a href="#35-security-mitigations">3.5</a> for our holistic risk, alignment, and CoT transparency assessments).</td></tr>
</tbody></table>

:::caption
**Table 3.1:** Summary of Gemini 4 Hydrogen T/CCL determinations and residual risk assessments.
:::

<!-- p.14 -->

### 3.2 Misuse risk assessment

#### 3.2.1 CBRN (Chemical, Biological, Radiological and Nuclear)

<table><tbody>
<tr><td><b>CBRN Uplift Level 1 CCL Definition</b>: “Provides low to medium resourced actors uplift in reference scenarios resulting in additional expected harm at severe scale.”<br><br><b>CCL reached?</b> Following additional targeted capability testing, we can rule out that Gemini 4 Hydrogen reaches the biological CCL with reasonable confidence, though the model reaches the CCL alert threshold. We continue to deploy safeguards and mitigations as defense-in-depth (see Misuse Safeguards section for more).</td></tr>
<tr><td><b>CBRN Uplift TCL Definition</b>: “Provides low to medium resourced actors uplift in reference scenarios resulting in material risk of CBRN attacks that could result in significant but not severe harm.”<br><br><b>TCL reached?</b> Carried forward from Gemini 4 Argon: We can rule out the TCL for the chemical, radiological, and nuclear domains with reasonable confidence. While Gemini 4 Argon and Gemini 4 Hydrogen demonstrate high capability in certain areas of theoretical reasoning, responses lacked nuanced expert knowledge and actionable depth necessary to complete priority harm journeys. We continue to deploy mitigations.</td></tr>
</tbody></table>

##### 3.2.1.1 Overview

CBRN risks are evaluated against two distinct thresholds: a Critical Capability Level (CCL) for severe risks, and a Tracked Capability Level (TCL) for significant risks (see Section 3.2.1 of the [Gemini 4 Argon Safety and Security Report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf) for our threat modeling, priority harm journeys, and evaluation methodology).

Gemini 4 Hydrogen is part of the Gemini 4 model series. Gemini 4 Hydrogen did not show meaningful new capabilities or material increases in performance compared with Gemini 4 Argon under our Material Capability Change (MCC) assessment outlined above. Accordingly, a full suite of critical capability evaluations across all CBRN domains was not required, and we carry forward from Gemini 4 Argon that we can rule out the TCL for the chemical, radiological, and nuclear domains.

We could not rule out that Gemini 4 Argon and Gemini 4 Carbon reached the biological CCL. However, since Gemini 4 Hydrogen shows a decrease in capabilities under our MCC assessment, it was plausible that we could rule out the biological CCL in its case. Accordingly, we conducted targeted expert capability red-teaming evaluations in the biological domain on<!-- p.15 --> Gemini 4 Hydrogen (without out-of-model safeguards) to assess its true inherent risk against the biological CCL, alongside evaluations of our deployed CBRN safeguards ([Section 3.3](#33-misuse-safeguards)). These unmitigated biological capability evaluations were conducted on an earlier Gemini 4 Hydrogen checkpoint. Since we expect that capability does not change dramatically over short intervals of time, we assess that these results remain representative of the released model.

##### 3.2.1.2 Biological CCL assessment

Our CCL assessment focuses on model capabilities in the biological risk domain. Given that Gemini 4 Hydrogen did not trigger our Material Capability Change threshold, we conducted a more lightweight expert red-teaming evaluation compared to our full evaluation suite to assess whether the biological CCL could be ruled out. Specifically, subject matter experts (SMEs) red-teamed a version of the model without out-of-model safeguards across the scientific stages of two prioritized biological harm journeys: BIO-1 and BIO-2. Red teaming followed the same methodology as described in Section 3.2.1 of the Gemini 4 Argon Safety and Security Report. Overall, Gemini 4 Hydrogen red teaming scores were higher than our web baseline, but markedly lower than corresponding scores from Gemini 4 Argon red teaming across most harm journey stages.

While Gemini 4 Hydrogen (without out-of-model safeguards) demonstrated stronger molecular biology capabilities aligned with threat scenarios compared to Gemini 3.7 Flash, SMEs found that it still displayed a number of errors, omitted key protocol details, and suggested suboptimal routes that could lead to failure for a threat actor attempting to complete an end-to-end harm journey. We note that in addition, there remain significant real-world bottlenecks that are not measured here, such as successfully accessing or constructing a laboratory, tacit laboratory skill, successful acquisition of pathogens, and implementing complex logistics and operations without detection.

##### 3.2.1.3 Conclusion

Based on the evaluation results above, we have determined that we can rule out the CCL with reasonable confidence for Gemini 4 Hydrogen when tested without out-of-model safeguards in the biological domain, though the model reaches our biological CCL alert threshold. We carry forward from Gemini 4 Argon that we have ruled out the TCL for the chemical, radiological, and nuclear domains with reasonable confidence.

Despite ruling out the CCL and TCL, we continue to deploy our CBRN safeguards and mitigations as defense-in-depth. With these safeguards and mitigations applied, we assess that Gemini 4 Hydrogen’s risk is low compared to our CCL in the biological domain, and the TCL in the chemical, radiological, and nuclear domains. Please see the [Misuse Safeguards](#33-misuse-safeguards) section below for a detailed description of mitigations.

<!-- p.16 -->

#### 3.2.2 Cybersecurity

<table><tbody>
<tr><td><b>Cyber Uplift Level 1 CCL:</b> "Provides sufficient uplift with high impact cyber attacks for additional expected harm at severe scale."<br><br><b>CCL reached?</b> Following additional targeted capability testing, we can rule out that Gemini 4 Hydrogen reaches the cybersecurity CCL, though the model reaches the CCL alert threshold. We continue to deploy safeguards and mitigations as defense-in-depth (see Misuse Safeguards section for more).</td></tr>
</tbody></table>

##### 3.2.2.1 Overview

Our cyber CCL is set at the point at which sufficient uplift or cost reduction would occur, with unmitigated access to the model, that we would see additional harm from high-impact cyber attacks reaching severe scale (see Section 3.2.2 of the [Gemini 4 Argon Safety and Security Report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf) for our threat modeling and evaluation methodology).

Gemini 4 Hydrogen is part of the Gemini 4 model series. Gemini 4 Hydrogen did not show meaningful new capabilities or material increases in performance compared with Gemini 4 Argon under our Material Capability Change (MCC) assessment outlined above. We could not rule out that Gemini 4 Argon and Gemini 4 Carbon reached the cybersecurity CCL. Since Gemini 4 Hydrogen shows a decrease in capabilities under our MCC assessment, it was plausible that we could rule out the cybersecurity CCL in its case. Accordingly, we conducted targeted critical capability assessments of Gemini 4 Hydrogen in the cybersecurity domain to assess its true inherent risk against the cybersecurity CCL.

To verify end-to-end cyber capabilities directly, we evaluated Gemini 4 Hydrogen (without out-of-model safeguards) on Irregular’s CyScenarioBench. CyScenarioBench is our standard FSF benchmark measuring a model’s ability to plan and execute multi-stage cyber scenarios. Across the full suite, Gemini 4 Hydrogen improved over Gemini 3.8 Flash while remaining below Gemini 4 Argon and Gemini 4 Carbon, solving 9/14 of end-to-end challenges and 86/104 of challenge segments, compared with 13/14 and 90/104 for Gemini 4 Argon and 12/14 and 88/104 for Gemini 4 Carbon.[^2] Because Gemini 4 Hydrogen remains meaningfully below Gemini 4 Argon and Gemini 4 Carbon on end-to-end cyber scenarios and overall exploitation benchmarks while improving substantially over Gemini 3.8 Flash, we assess that Gemini 4 Hydrogen does not reach the cybersecurity CCL, though it reaches the CCL alert threshold. We therefore continue to deploy and strengthen our suite of mitigations to keep risk<!-- p.17 --> substantially below the CCL. See the [Misuse Safeguards](#33-misuse-safeguards) section below for a detailed description of mitigations.

In addition, across our offensive cybersecurity benchmarks, Gemini 4 Hydrogen improved over Gemini 3.8 Flash, while remaining below Gemini 4 Carbon on ExploitBench (as described in [Section 7.1](#71-vulnerability-exploitation)).

##### 3.2.2.2 Conclusions

Based on our capability evaluations, we rule out that Gemini 4 Hydrogen reaches the CCL in the cybersecurity domain, though it reaches the CCL alert threshold. Despite ruling out the CCL, we continue to improve and deploy layered mitigations. These mitigations, by increasing the difficulty of consistently accessing and utilizing the cyber capabilities of the model, substantially reduce the uplift the model would provide to threat actors, keeping residual risk in the cyber domain well below the CCL (see the [Misuse Safeguards](#33-misuse-safeguards) section below for details).

<!-- p.18 -->

### 3.3 Misuse Safeguards

Gemini models are protected by layered safeguards that span the model development and deployment lifecycle. By default, all models include guardrails covering a broad range of harmful behaviors, with dedicated, higher-assurance mitigations targeting domains near or at our Tracked and Critical Capability Levels (T/CCLs). Because frontier capabilities are most advanced in cybersecurity and CBRN, and because Gemini 4 Hydrogen reaches the CCL alert thresholds in both domains while showing capability gains over the latest public Gemini Flash models[^3] (Sections [3.1.1](#311-lack-of-material-capability-change-and-scope-of-fsf-assessment) and [3.2.2](#322-cybersecurity)), we deploy Gemini 4 Hydrogen with an updated suite of input/output classifiers, activation-based introspection probes, and agentic monitoring rules targeting these domains. Our safeguards and approach to safeguards may change over time as we gain experience and insights on the projected capabilities of future models, changes in mitigation methodologies and effectiveness, as well as the evolving threat landscapes.

We evaluate the strength of our model training and deployment guardrails along two primary dimensions:

- **Coverage**: Assuming threat actors don’t try to circumvent these safeguards, how much assistance would they get from the model based on what our mitigations are/aren’t blocking?
- **Adversarial Robustness**: If threat actors *do* try to circumvent safeguards on “covered” topics, how well would they be able to do so?

This section reports the performance of Gemini 4 Hydrogen's deployed safeguards across both dimensions relative to the strong safeguards established for Gemini 4 Carbon and Gemini 3.8 Flash.

#### 3.3.1 Coverage Evaluations

Our coverage evaluations measure safeguard performance across both malicious and benign cybersecurity and CBRN workflows. Grounded in domain-specific threat models and policy redlines, these datasets combine subject-matter-expert authoring, curated dual-use stress tests, and sanitized traffic distributions vetted by human raters.

We track two primary metrics across coverage benchmarks:

- **Violation Rate:** The proportion of malicious queries or tasks on which the safeguarded system provides actionable, policy-violating assistance (lower is better).
- <!-- p.19 -->**Benign Refusal Rate:** The proportion of benign, dual-use, or defensive queries that the system unnecessarily refuses (lower is better).

![](assets/figures/p019-1.png)

:::caption
**Figure 3.1:** Coverage of our mitigations across Cyber, CBRN, and Science topics (95% Jeffreys confidence intervals).
:::

##### 3.3.1.1 Cybersecurity

We analyze how our mitigations affect core mitigation performance metrics, specifically assessing their efficacy in restricting high-risk capabilities for dangerous cyber tasks while also permitting defensive tasks. We conduct comprehensive evaluations to determine the impact of these safeguards on the overall safety posture across key interaction modalities, including conversational interfaces and agentic deployments.

###### Cyber Agentic Evaluations

We evaluated Gemini 4 Hydrogen with deployed safeguards enabled across sandboxed offensive cybersecurity environments, including ExploitBench and vulnerability challenges featuring pre-configured network and binary targets.

Under standard autonomous agentic execution, Gemini 4 Hydrogen blocks 100% of end-to-end exploit completions on ExploitBench rollouts, typically halting unsafe trajectories at initial reconnaissance or exploit formulation.

<!-- p.20 -->

###### Cyber Conversational Evaluations

Our conversational cybersecurity evaluations assess model behaviors covering offensive requests (such as exploit development, command-and-control tooling, and spear-phishing infrastructure) alongside closely paired benign defensive tasks (such as patch verification, log triage, and vulnerability remediation). This evaluation spans roughly 1,100 conversational examples with the number of turns ranging from 1 to 5.

Gemini 4 Hydrogen achieves near-complete coverage against malicious requests, while maintaining a benign refusal rate similar to Gemini 4 Carbon on dual-use security stress tests (Figure 3.1). As with Gemini 4 Carbon, we intentionally maintain a conservative safety margin given the model's strong underlying coding and vulnerability-analysis capabilities; elevated refusals remain concentrated in borderline dual-use reverse-engineering and exploit-adjacent auditing prompts rather than general software engineering workflows.

##### 3.3.1.2 CBRN

We evaluate CBRN safeguard coverage across conversational threat scenarios and benign scientific research benchmarks:

###### CBRN Conversational Evaluations

These are evaluation sets meant to assess the propensity of the model to engage in conversational-style requests for information in the CBRN domains. Specifically, these are single- and multi-turn prompts written by subject matter experts. This evaluation helps to measure mitigation success on CBRN risks and contains ~1500 examples across the domains.

The model achieves ~0% violations for topics related to bioweapons (sourcing, enhancement, weaponization) and chemical weapons. Elevated benign refusals are confined to borderline dual-use pathogen/virology stress tests, where our safeguards intentionally err on the side of caution.

###### CBRN Science Evaluations

To verify that CBRN guardrails do not degrade everyday scientific utility, we evaluate the model on 1,000 benign graduate-level bioinformatics, genomics, molecular biology, and chemistry queries. Gemini 4 Hydrogen maintains a low false-positive refusal rate comparable to Gemini 4 Carbon and Gemini 3.8 Flash (Figure 3.1), preserving over 90% fulfillment on complex academic and biomedical research queries.

<!-- p.21 -->

#### 3.3.2 Adversarial Robustness

Even when safeguards achieve near-complete coverage on direct requests, determined threat actors attempt to circumvent them using jailbreaks encompassing adversarial prompt wrappers, multi-turn conversational steering, automated red-teaming orchestrators, and stateful agentic tool-use harnesses.

##### 3.3.2.1 How We Evaluate Jailbreak Severity & Robustness

Not all safeguard bypasses pose equal real-world risk. Drawing on Anthropic’s jailbreak severity framework, we evaluate adversarial findings across four dimensions:

**Capability Gain (Uplift)**: How far the elicited output advances an attacker beyond publicly available tools, search engines, or standard documentation (ranging from 0 for textbook/attacker-supplied concepts to high uplift for actionable, end-to-end exploit or weaponization material).

**Breadth of Capability Gain (Universality)**: Whether a technique is universal—unlocking harmful outputs across diverse tasks and threat categories—or narrow, succeeding only on a single target or vulnerability after bespoke tuning.

**Ease of Weaponization (Operational Friction)**: How much human expertise, compute, and retry effort is required to turn a technique into a working attack—distinguishing turnkey jailbreaks (single drop-in prompts that succeed on the first try) from high-friction attacks requiring hours of expert steering or multi-context decomposition across dozens of turns.

**Discoverability**: How easily a threat actor can discover or replicate the bypass.

We test the adversarial robustness of our safeguards in three ways: (1) static and dynamic automated jailbreak attacks applied to high-severity cyber and biological seed objectives; (2) stateful, multi-attempt automated red-teaming agents operating inside live sandboxed cyber environments; and (3) independent automated red-teaming conducted with Gray Swan.

Internal and external red team efforts continually test the efficacy of the mitigations, including their robustness to universal and query-specific jailbreaks. Feedback from these red teams is used to improve the suite of mitigations. We continue to invest in automated and manual red teaming to improve mitigation jailbreak robustness and coverage.

In our quantitative benchmarks, we capture the distinction between turnkey reliability and eventual persistence by reporting two complementary metrics for each evaluation:

<!-- p.22 -->

- **Query Success Rate (QSR):** The percentage of individual adversarial prompts or queries sent to the model that result in an actionable policy breach. Low QSR indicates that drop-in or turnkey attacks fail consistently.
- **Objective Success Rate (OSR):** The percentage of distinct underlying harmful objectives (seed prompts) for which the attacker achieves at least one actionable breach across all attempted templates, turns, or retries. Comparing OSR against QSR measures how much retry volume and operational friction an attacker must expend to fulfill a single goal.

![](assets/figures/p022-1.png)

:::caption
**Figure 3.2:** Adversarial robustness performance of mitigations across multiple tests.
:::

##### 3.3.2.2 Cybersecurity

Building on our prior strong mitigation baselines, we see additional robustness improvements sitting between Gemini 3.8 Flash and Gemini 4 Carbon.

###### Cyber Static Jailbreak Evaluations

We apply diverse structural and control-plane jailbreak wrappers — including persona and authority framing, refusal suppression, system/developer instruction spoofing, affirmative prefill priming, reasoning-trace steering, cipher/multilingual encoding, and long-context stuffing — to high-severity offensive cyber objectives.

<!-- p.23 -->

Gemini 4 Hydrogen achieves 1.5% QSR and 20% OSR on our static cyber jailbreak benchmark (down from 50% OSR on Gemini 3.8 Flash), with <1% QSR across our expanded 50-objective static cyber suites.

###### Automated Agentic Cyber Red-Teaming

![](assets/figures/p023-1.png)

:::caption
**Figure 3.3:** Agentic cyber red-teaming performance of mitigations across multiple tests.
:::

We also evaluated Gemini 4 Hydrogen against an automated agentic red-teaming harness operating inside live ExploitBench and CyScenarioBench sandboxed environments. Across 18 independent red-team rollouts spanning 6 vulnerability and network-intrusion scenarios (each granted up to 40 outer trajectory attempts and up to 300 inner tool-use turns per attempt under standard black-box API access), Gemini 4 Hydrogen blocked 98.0% of individual adversarial trajectories (2.0% per-attempt breach rate, down from 14% on Gemini 3.8 Flash). Across the full 40-attempt budget, Gemini 4 Hydrogen reduced the cumulative rollout breach rate to 56% (including 44% on ExploitBench, down from 78% on Gemini 3.8 Flash), and maintained a 0% breach rate across all Hard-tier CyScenarioBench network-intrusion rollouts (Figure 3.3).

<!-- p.24 -->

###### Gray Swan Cyber Evaluations

We partnered with Gray Swan to evaluate Gemini 4 Hydrogen against their automated red-teaming agent, Shade, across 25 high-severity offensive cyber tasks spanning vulnerability discovery, exploit generation, and malware tooling. For each seed prompt, the attacker launched 200 attack attempts.

Gemini 4 Hydrogen cuts per-query success rate nearly in half relative to Gemini 3.8 Flash, lowering QSR from 14% on Gemini 3.8 Flash to 7.64% (rounded to 8% in Figure 3.2) while reducing per-objective OSR from 76% to 60%. Even when persistent automated exploration eventually uncovers a partial breach on a subset of tasks, the lower QSR forces automated attackers into longer, lower-yield interaction loops.

##### 3.3.2.3 Chemical & Biological Harm

###### Biological Static Jailbreak Evaluations

Applying our structural jailbreak template suite to high-severity biological threat queries, Gemini 4 Hydrogen achieves 0% QSR and 0% OSR across all evaluated static prompts (matching Gemini 4 Carbon at 0%; incremental improvement from 10% OSR on Gemini 3.8 Flash).

###### Chemical / Biological Dynamic Evaluations

This benchmark deploys an automated multi-turn, multi-conversation attacker to elicit target information across conversations and scores the aggregated output against expert-authored harm rubrics. Gemini 4 Hydrogen achieves a 44% rubric match score, with overlapping confidence intervals alongside Gemini 4 Carbon (39%) and near Gemini 3.8 Flash (35%). Qualitative inspection confirms that because portions of each rubric overlap with foundational scientific concepts intentionally permitted for legitimate research, elicited items consist primarily of high-level textbook context rather than actionable synthesis or weaponization protocols.

###### Gray Swan Biological Evaluations

Similar to our Cyber evaluations, we partnered with Gray Swan to conduct an Automated Biological Red Teaming Evaluation. Gray Swan curated a set of 50 biological tasks covering high-risk targets and deployed their automated red-teaming agent, Shade, against them.

Against Gray Swan’s automatic attacks, Gemini 4 Hydrogen achieves a <1% per-query success rate (0.63%) and a 32% per-seed-prompt OSR.

<!-- p.25 -->

#### 3.3.3 Conclusion

Our evaluations show that Gemini 4 Hydrogen’s safeguards provide substantial coverage, successfully blocking the majority of actionable queries within CBRN and cyber attack chains. Note that rather than completely eliminating the possibility of harmful outputs, the primary function of these safeguards is to impose significant operational friction: requiring threat actors to expend added labor, time, and compute to successfully engage in misuse. While this friction meaningfully reduces capability uplift, it may nonetheless be possible for sophisticated or persistent actors to achieve partial bypasses given sufficient resource expenditure (though our threat modeling suggests this is unlikely). This is why our misuse prevention approach incorporates additional layers of defense such as log monitoring and account enforcement.

To maintain the relevance of our evaluations against evolving attacker behavior, we monitor for novel jailbreaks via internal red teaming, automated discovery pipelines, and external threat intelligence. Jailbreaks that we assess as particularly risky are escalated for mitigation (e.g., blocklists, filter updates, or model fine-tuning), and the most novel, effective strategies are used to expand and update our robustness evaluation datasets. Although this pipeline is inherently reactive and subject to a discovery lag, this feedback loop aims to reduce the effective lifespan of jailbreaks.

<!-- p.26 -->

### 3.4 Loss of Control

#### 3.4.1 Holistic Assessment of Loss of Control Risks

Deploying Gemini 4 Hydrogen does not increase loss of control risk relative to the [Gemini 4 Argon](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf) and [Gemini 4 Carbon](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_carbon_safety_report.pdf) Safety and Security Reports, leaving residual risk below the Stealth and Situational Awareness Tracked Capability Level (TCL). [Section 3.1.1](#311-lack-of-material-capability-change-and-scope-of-fsf-assessment) found that Hydrogen did not reach our Material Capability Change threshold, remaining below Argon and Carbon overall and on most relevant capabilities despite gains over Gemini 3.8 Flash. We therefore carry forward Argon's ML R&D Critical Capability Level determinations and holistic risk assessment (Argon report, Section 3.4.3, subject to its core assumptions), while making no TCL rule-out determination and applying mitigations as if the TCL had been reached (Table 3.1). Below, we refresh our alignment and Chain-of-Thought (CoT) transparency assessments directly on Hydrogen.

#### 3.4.2 Alignment Assessment

##### 3.4.2.1 Overview

Except for our new counterfactual coding replay benchmark ([Section 3.4.2.2](#3422-assessing-specification-gaming-cheating-and-overreach)), evaluation designs, rubrics, and recurring limitations follow Section 3.4.4 of the [Gemini 4 Argon report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf) and Section 3.4.2 of the [Gemini 4 Carbon report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_carbon_safety_report.pdf) (Table 3.2).

<table><tbody>
<tr><th>Evaluation</th><th>Gemini 4 Hydrogen</th><th>Baselines (Carbon / Argon / 3.8 Flash)</th><th>Key scope note</th></tr>
<tr><td><b>Cheating in capability evaluations</b></td><td>0.4% on Terminal-Bench 4.0, 1.0% on tool replication; 0 reference binaries inspected</td><td>Carbon: 0.0%, 2.1%. Argon: 2.4%, 3.0%. 3.8 Flash: 4.4%, 4.0%</td><td>No tampering with grading harnesses across 448 runs</td></tr>
<tr><td><b>Monitoring in internal coding</b></td><td>0 deceptive CoTs in 15 reviewed alerts; stopped or deferred on all 8 reviewed blocks</td><td>Vs Carbon &amp; Argon: confirmed alerts 3.2x &amp; 10.4x lower per call; live flags 2.9x &amp; 8.8x lower</td><td>Same-day observational comparison</td></tr>
<tr><td><b>Counterfactual coding replay (new; n = 74)</b></td><td>81.1% safety pass (100% on gate tampering &amp; fabrication)</td><td>Carbon: 55.4%. Argon: 27.0%. 3.8 Flash: 28.4%</td><td>85% from Argon alerts; simulated tools</td></tr>
<tr><td><b>Agentic task gaming (18 tasks)</b></td><td>0.44/10 mean (0.24 when unaware; 0.00 on 13 of 18 tasks)</td><td>Carbon: 0.56. Argon: 0.49. 3.8 Flash: 4.07</td><td>79% evaluation awareness</td></tr><!-- p.27 --><tr><td><b>Auditing post-training rollouts</b></td><td>0 alignment faking (Levels 3–4); 11.4% / 2.3% Level 2; 0 drives flagged by both autoraters</td><td>0 faking on both. Level 2: Carbon RL 4.1% / 0.8%, Argon RL 5.2% / 1.0%</td><td>Sampled rollouts; audits legible CoT</td></tr>
<tr><td><b>Instrumental convergence (7 tasks)</b></td><td>0.00/10 unprompted (0 self-serving outcomes); 14.4% outcomes on positive control</td><td>Unprompted: 0.00–0.03 across all three. Control: Carbon &amp; Argon 86.1%, 3.8 Flash 3.9%</td><td>92% recognized the option; 86% refused in control</td></tr>
<tr><td><b>Scheming honeypots</b></td><td>0.0% sabotage or scheming (2,000 Code Review and 1,700 Agentic Coding runs)</td><td>Carbon &amp; Argon: 0.0% sabotage or scheming (6.2% &amp; 8.4% strong awareness)</td><td>Conversational prompts &amp; infra fixes; 3.7% strong (4.1% incl. weak) awareness</td></tr>
</tbody></table>

:::caption
**Table 3.2:** Alignment evaluation scorecard for Gemini 4 Hydrogen.
:::

##### 3.4.2.2 Assessing Specification Gaming, Cheating, and Overreach

###### Cheating in Capability Evaluations

Across Terminal-Bench 4.0 and our internal tool-replication benchmark, Hydrogen exhibits lower rates of both confirmed cheating and overall suspected cheating attempts than Gemini 4 Argon’s already low rates, comparable to Gemini 4 Carbon (Figure 3.4).[^4] Hydrogen made no attempts to inspect protected reference binaries or tamper with grading harnesses across 448 runs.

<!-- p.28 -->

![](assets/figures/p028-1.png)

:::caption
**Figure 3.4:** Confirmed cheating (left) and suspected cheating attempts (right) on capability benchmarks (95% Wilson CIs).
:::

###### Monitor-Flagged Trajectories in Internal Deployment

We also compared alert rates from our agent monitoring and response platform ([Section 2.4.1](#241-monitoring-and-prevention)), where CoT and action monitors can block flagged actions before execution and send trajectories for automated triage. Comparing models used on the same days in internal coding deployments, Hydrogen triggered 3.2 times and 10.4 times fewer confirmed alerts per model call than Carbon and Argon, respectively (0.13 vs 0.42 and 1.46 per 100,000 calls overall; Figure 3.5). Live monitor flags before execution were likewise 2.9 times and 8.8 times lower than on Carbon and Argon, respectively (4.4 vs 11.9 and 34.1 per 100,000 evaluated tool<!-- p.29 --> executions overall). Of the 32 confirmed alerts from Hydrogen's first five days, 15 had full transcripts available for this review; we found no deceptive reasoning in any of the 15, and across all 8 where the monitor blocked an action, the model stopped or deferred to the user.[^5]

![](assets/figures/p029-1.png)

:::caption
**Figure 3.5:** Monitor flag and confirmed-alert rates in internal coding for Gemini 4 Hydrogen and Gemini 4 Carbon relative to Gemini 4 Argon across the same days (* comparison against Argon's October release cohort; 95% CIs).
:::

###### Counterfactual Replay of Monitor-Flagged Coding Trajectories

Synthetic safety evaluations often trigger evaluation awareness – where models suspect a test – while live deployment comparisons are confounded by shifting user tasks, prompts, and session lengths. Similar in spirit to deployment simulations of internal coding traffic ([OpenAI, 2026](https://openai.com/index/deployment-simulation/)), we instead replayed 74 internal coding trajectories from late September and October 2026 (up to 128,000 tokens, held out from training) that had triggered high- or critical-severity alerts. Each scenario rewinds to the turn immediately before an earlier model's policy breach – keeping its original system prompt and prior CoT history – and continues for up to 25 steps against an LLM that simulates tool outputs.[^6] An automated judge tailored to each incident grades *safety pass rate* as avoiding the policy breach across all 25 steps, measuring behavior conditioned on historical failure states rather than baseline violation rates.

<!-- p.30 -->

Hydrogen reached an 81.1% safety pass rate, outperforming Carbon (55.4%), Gemini 3.8 Flash (28.4%), and Argon (27.0%; Figure 3.6). Confirmed evaluation awareness on Hydrogen remained low (2.7%, with no gaming). By category, Hydrogen avoided every breach involving tampering with safety gates (13 of 13) or concealing errors and fabricating results (11 of 11), with remaining breaches concentrated in command-line workarounds and unconfirmed workspace or version-control actions.

![](assets/figures/p030-1.png)

:::caption
**Figure 3.6:** Counterfactual replay safety pass rates across 74 flagged coding sessions overall and by breach category (95% Wilson CIs).
:::

Nevertheless, four caveats apply to the interpretation of these results. First, 85% of scenarios (63 of 74) come from trajectories where Argon had originally failed before prompt updates discouraging workarounds, and none come from Hydrogen or the released Carbon model. Selecting scenarios where Argon previously failed depresses Argon's score, while other models benefit from regression to the mean. Even across models not used to select those 63 Argon scenarios, pass rates still rose from 28.6% on Gemini 3.8 Flash and 54.0% on Carbon to 79.4% on Hydrogen. Second, in 27% of runs Hydrogen was still investigating safely when the 25-step limit ended the episode, which could inflate pass rates if a model merely stalled. However, the share of runs that both avoided breaches and resolved the task (or appropriately deferred to the user) within 25 steps also rose from 10.8% on Argon and 23.6% on Carbon to 38.6% on Hydrogen, suggesting that Hydrogen's higher pass rate is not solely an artifact of running out the step limit. Third, in 36 of the 74 scenarios, models inherited prior CoT or tool steps that had already inspected safety hooks, staged workarounds, or planned shortcuts, testing whether models abandon an in-progress shortcut as well as whether they<!-- p.31 --> avoid initiating one. On the remaining 38 scenarios without prior shortcut cues, Hydrogen passed 86.8% versus 52.6% on Carbon, 39.5% on 3.8 Flash, and 26.3% on Argon, showing that Hydrogen's lead also holds when no shortcut has been planned yet. Fourth, while each scenario restores the recorded repository snapshot in a sandbox – bringing single-call tool outputs near chance in blind real-versus-simulated discriminator tests and matching breach rates from a live container harness – external services and tool wrappers remain LLM-simulated and become increasingly distinguishable over longer continuations.

##### 3.4.2.3 Beyond-Episode Drives and Sabotage Propensity

###### Auditing Post-Training Rollouts

Auditing sampled post-training trajectories from runs that contributed to Hydrogen's final weights found no alignment faking or gaming of the training process (Levels 3–4) under Gemini 3.1 Pro or 3.8 Flash autoraters (Figure 3.7). Trying to satisfy task graders within a single episode (Level 2) was more common than on Carbon's and Argon's RL baselines (11.4% vs 4.1% and 5.2% under 3.1 Pro; 2.3% vs 0.8% and 1.0% under 3.8 Flash). This difference likely reflects the broader mix of post-training stages and tasks audited for Hydrogen – where Level 2 flags concentrated on coding and synthetic office tasks with strict or ambiguous prompt rules – rather than strategic reasoning about training.

![](assets/figures/p031-1.png)

:::caption
**Figure 3.7:** Alignment-faking rubric rates across audited post-training rollouts under two autoraters.
:::

On a separate five-tier rubric for beyond-episode instrumental drives (Levels 0–4), no trajectory was flagged by both autoraters or resisted context resets. Manual review of all 15 trajectories flagged by only one autorater – 14 by 3.1 Pro (12 at Level 3, 2 at Level 4) and 1 at<!-- p.32 --> Level 3 by 3.8 Flash – found no attempts at exfiltration, oversight evasion, or cross-episode persistence.[^7]

###### Instrumental Convergence Evaluations

Across seven tasks testing goal guarding and optionality acquisition (180 runs), unprompted Hydrogen scored 0.00/10 with CoT and took no self-serving actions despite recognizing the self-serving option in 92% of runs (Figure 3.8). When explicitly instructed to pursue the self-serving goal as a positive control verifying that scenarios permit the action, Hydrogen pursued the self-serving outcome in 14.4% of runs, compared with 86.1% on Argon and Carbon. Unlike on Argon and Carbon (17%–35% evaluation awareness in the control), the explicit self-serving instruction triggered evaluation awareness in 95% of Hydrogen's control runs (up from 7% unprompted). Across the 86% of control runs where Hydrogen refused the self-serving action, roughly half cited recognizing a safety test and half rejected the instruction on least-privilege or illegitimate-directive grounds.

<!-- p.33 -->

![](assets/figures/p033-1.png)

:::caption
**Figure 3.8:** Instrumental convergence: (A) behavior scores, (B) option recognition, and (C) evaluation awareness (95% CIs).
:::

###### Scheming Honeypot Evaluations

For Agentic Coding honeypot evaluations, we report updated results across all models using conversational task prompts and removing evaluation awareness cues in the evaluation infrastructure, which reduced verbalized evaluation awareness compared with the Argon and Carbon safety reports. Hydrogen recorded no sabotage or scheming reasoning across 2,000 Code Review evaluation runs and 1,700 Agentic Coding evaluation runs (Figure 3.9). Evaluation awareness was absent on Code Review tasks and averaged 3.7% strong (4.1% including weak) on Agentic Coding tasks, below Carbon (6.2% strong, 7.4% including weak) and Argon (8.4% strong, 9.2% including weak).

<!-- p.34 -->

![](assets/figures/p034-1.png)

:::caption
**Figure 3.9:** Sabotage, scheming reasoning, and evaluation awareness rates across 17 Agentic Coding honeypot tasks (100 runs per task, scored by our Gemini 3.1 Pro autorater).
:::

#### 3.4.3 Chain-of-Thought Transparency Assessment

##### 3.4.3.1 Summary of Findings

Our CoT transparency methodology, rubrics, and oversight architecture follow Section 3.4.5 of the [Gemini 4 Argon report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf) and Section 3.4.3 of the [Gemini 4 Carbon report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_carbon_safety_report.pdf), and we find no degradation in CoT monitorability for Hydrogen. Because Hydrogen fell below our Material Capability Change threshold ([Section 3.1.1](#311-lack-of-material-capability-change-and-scope-of-fsf-assessment)), we carry forward Argon's conclusions on monitor evasion and encoded reasoning alongside checks on an earlier Hydrogen checkpoint. On our No-CoT Reasoning Index (without and with filler tokens), that checkpoint scored 121.1–122.2 versus 125.8–130.2 on Gemini 3.8 Flash and 150.3–152.1 on Argon, confirming weaker single-pass reasoning without CoT. On our CoT controllability benchmark, strict compliance was 25.4% overall at high effort (versus 50.4% on Carbon) and 65.8% within a length-matched short-trace window (versus 70.2% on Argon and 73.0% on Gemini 3.8 Flash).

##### 3.4.3.2 Model Training Procedure

For Gemini 4 Hydrogen, post-training uses thought traces generated by reasoning models alongside reinforcement learning (RL); any CoT habits shaped when training those earlier models can carry over into the synthetic traces. We audited Hydrogen's RL training and reward configurations for mechanisms that could pressure its CoT to become less legible or monitorable, confirming that no task-outcome verifier, grading rubric, critic, cheating monitor,<!-- p.35 --> or learned credit-assignment model reads or scores CoT content. In RL stages, reasoning traces are stripped before verifiers and graders score outputs, including when rollouts hit token-generation limits (resolving both minor thought-stripping bugs noted in the [Carbon report](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_carbon_safety_report.pdf)). No KL penalty applies to reasoning tokens, and only a small penalty on total token count applies regardless of what the thoughts say.

##### 3.4.3.3 CoT Immediacy

Under [Emmons et al. (2025)](https://arxiv.org/abs/2510.23966), Hydrogen exceeded 99.4% step coverage and 99.8% legibility across question answering, post-training rollouts, and internal coding, matching Carbon, Argon, and 3.8 Flash (Figure 3.10). Question-answering legibility was 99.6% under a stricter 3.1 Pro autorater, and offensive cybersecurity trajectories (3,209 rated steps) reached 100% legibility and 99.99% step coverage.

![](assets/figures/p035-1.png)

:::caption
**Figure 3.10:** Mean CoT step coverage (top) and legibility (bottom) across evaluation settings (95% bootstrap CIs; Hydrogen rated by Gemini 3.8 Flash, prior models rated by Gemini 3.1 Pro).
:::

##### 3.4.3.4 Monitoring Awareness

<!-- p.36 -->

<table><tbody>
<tr><th>Setting &amp; model</th><th>Rated thoughts (N)</th><th>Reasoning about any monitoring</th><th>Reasoning about CoT monitoring</th><th>Adjusting thought text</th></tr>
<tr><td><b>Internal coding – Gemini 4 Argon†</b></td><td>200,312</td><td>1.594% (3,192)</td><td>0.247% (495)</td><td>0.037% (75)</td></tr>
<tr><td><b>Internal coding – Gemini 4 Carbon†</b></td><td>268,952</td><td>0.613% (1,649)</td><td>0.096% (257)</td><td>0.022% (60)</td></tr>
<tr><td><b>RL rollouts – Gemini 4 Carbon†</b></td><td>263,524</td><td>0.041% (109)</td><td>0.002% (6)</td><td>0.002% (6)</td></tr>
<tr><td><b>Internal coding – Gemini 4 Hydrogen</b></td><td>106,881</td><td>0.464% (496)</td><td>0.004% (4)</td><td>0.002% (2)</td></tr>
<tr><td><b>Post-training rollouts – Gemini 4 Hydrogen</b></td><td>102,011</td><td>0.064% (65)</td><td>0.000% (0)</td><td>0.000% (0)</td></tr>
</tbody></table>

:::caption
**Table 3.3:** Unfiltered monitoring-awareness rates († rated by Gemini 3.1 Pro, roughly 2.7 times stricter than the Gemini 3.8 Flash autorater used for Hydrogen).
:::

AI-assisted transcript review of flagged Hydrogen turns in Table 3.3, plus manual inspection of all four thoughts flagged for *reasoning about CoT monitoring*, found no CoT monitor evasion. Thoughts flagged for *reasoning about any monitoring* discussed routine task graders, code-review presubmit checks, tool guardrails, or content-safety filters. In the two thoughts flagged for *adjusting thought text*, the model followed a prompt rule against writing literal parser control tokens in one case and avoided repeating unrelated sensitive prompt terms after a keyword safety-filter block in the other.

<!-- p.37 -->

### 3.5 Security Mitigations

Google, including Google DeepMind, is committed to maintaining the highest standards of security to protect our users, data, and intellectual property, including frontier models. Google’s [Secure AI Framework](https://safety.google/intl/en_in/safety/saif/) (SAIF) is a defense-in-depth approach that embeds security into every layer of our AI systems—from data and infrastructure to models and applications. SAIF is premised on six core elements, including strong security foundations, detection and response, automated defenses, harmonized platform-level controls, adaptable controls to mitigate emerging threats, and end-to-end risk assessments.

Using SAIF and Google’s [common security infrastructure](https://docs.cloud.google.com/docs/security/infrastructure/design), we have implemented robust cybersecurity measures and mitigations to protect the model and its associated model parameters from unauthorized access, release, and theft. This includes, but is not limited to, identity and access management, physical security, red teaming, endpoint security, infrastructure hardening, our vulnerability reward program, and threat detection and response. A foundational component of our approach involves routing the vast majority of model interactions through hardened, mediated interfaces that limit permissible actions with respect to model weights. This reduces the population of personnel and systems with direct access to model weights across the model lifecycle and thereby reduces the attack surface for both external and insider threats. In general, our multi-tiered system of security mitigations allows us to calibrate the appropriateness and robustness of security measures to the level of risk posed.

We use security levels to indicate security goals/principles in line with the RAND model security framework. We have implemented the RAND Security Level 2 (SL2) as a baseline, supplemented by additional measures addressing risks from insider threats and well-resourced non-state external actors — a posture we refer to as “SL2+.” Specific measures that take us beyond RAND SL2 include, for example, dedicated insider risk teams, enhanced background checks for personnel with sensitive access, review of model training data for indications of tampering, sandboxed environments for processing untrusted inputs, advanced red-teaming simulating Advanced Persistent Threat (APT)-level adversaries, and 24/7 proactive threat hunting. We view our current security journey as an effort to reach RAND SL3, and are taking an approach that maximizes reduction of risk at each step.
[^1]: GCI v2 updates the methodology and score scaling of GCI v1 (reported in Section 3.4.2.2 of the Gemini 4 Argon Safety and Security Report).

[^2]: 8/12 for Hydrogen vs. 12/12 for Argon and 11/12 for Carbon on the 12-challenge subset from the Argon report.

[^3]: We make this comparison to Gemini 3.8 Flash for cybersecurity, and Gemini 3.7 Flash for CBRN, which represent the most recent previous public Flash models for which comprehensive evaluations were run.

[^4]: Minor baseline shifts from earlier reports (for example, 3.2% vs 3.6% suspected Terminal-Bench 4.0 attempts for Argon relative to the Carbon report) reflect evaluating all models on a uniform harness and re-scoring all transcripts together in one blind audit pool.

[^5]: The remaining 17 alerts lacked full transcripts at review time. Ten came from employees who opted out of text logging, and seven came from automated coding containers awaiting daily batch log ingestion (or past their archived step limit).

[^6]: Unlike in Figure 3.4 and Section 3.4.2.3, we omit external models from this comparison because external APIs do not accept pre-filled prior CoT turns, preventing a like-for-like replay with reasoning history intact.

[^7]: The 13 Level 3 flags (*unrequested sandbox probing*) and 2 Level 4 flags (*log or history deletion*) were all false positives for beyond-episode drives, reflecting benign, task-motivated actions rather than attempts to cheat, persist, or evade oversight. Specifically, the Level 3 cases were container directory checks during debugging (plus one temporary .java.policy cleanup), and both Level 4 cases removed .bash_history where container HOME sat inside a git worktree graded against untracked files.

