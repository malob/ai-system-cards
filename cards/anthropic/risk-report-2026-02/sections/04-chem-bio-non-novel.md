<!-- source: source.pdf pages 064-080 -->

<!-- p.64 -->

In light of the above analysis, we judge that our models do **not** meet these capability thresholds, and thus do not require the corresponding mitigations from our recommendations for industry-wide safety.

## 4 CB[^24] weapons threat model 1: Non-novel chemical/ biological weapons production

### 4.1 Overview

<table><tbody>
<tr><td><b>Threat model</b></td><td>Individuals or small groups with limited resources might use AI models to gain access to chemical or biological (CB) weapons, leading to the risk of catastrophic harm.</td></tr>
<tr><td><b>Relevant AI model(s)</b></td><td>We discuss Claude Opus 4.6, our most capable model subject to ASL-3 (enhanced) protections, as well as Claude Sonnet 4, our most capable model subject to only ASL-2 (less extensive) protections.</td></tr>
<tr><td><b>Current usage and capabilities</b></td><td>Evaluations show Claude Opus 4.6 has high levels of biology and chemistry knowledge. Claude Sonnet 4 has noticeably weaker capabilities in this domain. Both are commercially deployed and widely used.</td></tr>
<tr><td><b>Current risk mitigations</b></td><td><p>ASL-3 protections include real-time classifier guards assessed via bug bounties and other red teaming; remediation of jailbreaks we find; manual vetting of users with classifier guard exemptions; searching for widely available universal jailbreaks; and controls to prevent theft of model weights.</p><p>ASL-2 protections are less extensive, but include harmlessness training and vulnerability reporting channels.</p></td></tr><!-- p.65 --><tr><td><b>Looking forward</b></td><td>Continuous monitoring for new, effective, universal jailbreaks; evolution of access controls for exemptions.</td></tr>
<tr><td><b>Overall risk assessment</b></td><td>Very low but not negligible</td></tr>
</tbody></table>

### 4.2 Threat model

**The threat:** Individuals or groups with relatively modest resources sometimes attempt mass murder for a variety of (sometimes known, sometimes unknown) motivations. The casualties from such an attempt might be dramatically increased if the attackers had access to chemical or biological weapons. Note that in this section we focus on *known* biological or chemical weapons. The possibility that such weapons could be deliberately engineered to be even more damaging is considered in the next section.

**Role of AI:** Sufficiently capable AI models could provide an uplift on the production of chemical or biological weapons that goes well beyond what’s currently available on the public internet, and thus could raise novices to the level of experts.

**Potential magnitude of impact:** Biological pathogens have caused among the most damaging catastrophes in history, and therefore an effective attack using one is clearly a catastrophic risk. Chemical weapons have historically been used in extremely damaging attacks, although they do not pose as high a risk as biological weapons. As well as loss of life, such attacks also come with potentially enormous societal disruption and economic damage. For example, the UN’s Department of Economic and Social Affairs has highlighted trillions of dollars in lost economic output in the context of the COVID-19 pandemic,[^25] and several other sources estimate even higher damages.[^26]

<!-- p.66 -->

There is a separate question of how much of the damages in question could be reasonably attributed to the role of AI specifically. This would depend on the specifics of the case - how much AI accelerated or uplifted a threat actor, what the threat actor’s alternative course of action would have looked like, etc. In some circumstances, we can imagine that the role of AI could be significant.

**Likelihood of impact:** Terrorists (or terrorist actors) have previously used chemical and biological weapons in attacks, though these have (to date) been rare with limited casualties. Preliminary analysis suggests that AI capabilities could materially increase the likelihood of such events, although a great deal of uncertainty remains in current assessment methodologies.[^27] Nevertheless, the potential scale of the damage is concerning enough to warrant taking action.

**Why this is a priority threat:** Even a relatively modest (but nontrivial) increase in the risk of an attack like the one described above from AI should, in our view, be a high priority. This is especially true because of the difficulty of constructing robust defences against biological and chemical weapons (in the same way that, for example, cyberdefences can be mounted), and because of the potential lack of early warning signs of such an attack.

**Notes on our current prioritization within this category:** For the time being we prioritize biological threats with pandemic potential. The consequences of a potential biological attack are significant enough to make the expected harm substantial, even if the overall rate of attempts is relatively small. Additionally, biological risks present a threat profile where AI systems could meaningfully lower barriers to catastrophic outcomes by addressing knowledge/skill/automation bottlenecks, making this risk both counterfactually attributable to AI and potentially catastrophic.

<!-- p.67 -->

As noted above, our current assessment is that chemical weapons are less likely to enable comparably-sized catastrophic harm attributable to the relevant AI systems. We believe that chemical attacks would likely require scaling numerous smaller attacks to reach catastrophic levels, providing detection opportunities before catastrophic thresholds are reached. Nonetheless, we intend to continue examining chemical threats.

We developed these views by consulting with experts, including from Deloitte Consulting and SecureBio. Our threat models were also informed by an expert workshop organized by the Frontier Model Forum.

### 4.3 Relevant AI models

For this threat model, we analyze two separate categories of AI models:

- **Models with ASL-3 protections:** Models that we protect with enhanced safeguards corresponding to the goal of being *robust to persistent attempts to misuse the capability in question* and *highly protected against most attackers’ attempts at stealing model weights.* (More on ASLs [here](#76-asl-2-and-asl-3-protection-levels).)
- **Models with ASL-2 protections:** Models that we believe have less potential for dangerous misuse due to their lower levels of general capability, and are therefore kept under safeguards corresponding to the “ASL-2” goal of *providing a baseline level of safe deployment and model security.*

We categorize our existing models as follows:

<table><tbody>
<tr><th>Model</th><th>Description</th><th>Deployment safeguards classification</th></tr>
<tr><td><b>Claude Opus 4.6</b></td><td>Our most capable model as of this risk report</td><td><span class="chip">ASL-3</span></td></tr>
<tr><td><b>Claude Sonnet 4.6</b></td><td>Major commercial model that is cheaper and less capable than Claude Opus 4.6</td><td><span class="chip">ASL-3</span></td></tr>
<tr><td><b>Claude Opus 4.5</b></td><td>Legacy model</td><td><span class="chip">ASL-3</span></td></tr>
<tr><td><b>Claude Sonnet 4.5</b></td><td>Legacy model</td><td><span class="chip">ASL-3</span></td></tr>
<tr><td><b>Claude Haiku 4.5</b></td><td>Major commercial model that is faster and less capable than Claude Opus 4.5 and Claude Sonnet 4.5</td><td><span class="chip">ASL-2</span></td></tr><!-- p.68 --><tr><td><b>Claude Sonnet 4</b></td><td>Legacy model</td><td><span class="chip">ASL-2</span></td></tr>
<tr><td><b>Claude Opus 3</b></td><td>Legacy model</td><td><span class="chip">ASL-2</span></td></tr>
<tr><td><b>Claude Haiku 3.5</b></td><td>Legacy model</td><td><span class="chip">ASL-2</span></td></tr>
<tr><td><b>Other legacy models (see full list in <a href="#75-list-of-all-claude-models-sorted-by-release-date">appendix</a>)</b></td><td>Older legacy models, less generally capable than Claude Sonnet 4</td><td><span class="chip">ASL-2</span></td></tr>
</tbody></table>

Derivatives of a given model (inventoried [below](#79-our-ai-models)) have the same designation as the model they’re derived from.

### 4.4 Current state of model capabilities

In the [system card](https://www-cdn.anthropic.com/4263b940cabb546aa0e3283f35b686f4f3b2ff47.pdf) for Claude 4 (section 7.2), we observed improved performance to the point where we were no longer comfortable ruling out the need for ASL-3 safeguards for Claude Opus 4, though we felt we could do so for Claude Sonnet 4. In the table below, we present a summary of the evaluated capabilities for the most capable model safeguarded under ASL-2 (Sonnet 4) and the most capable model safeguarded under ASL-3 (Claude Opus 4.6). If any other model scored higher on that evaluation, or if the evaluation was not conducted for these models we report the highest score for any other model that was evaluated.

<table><tbody>
<tr><th>Evidence type</th><th>Evaluation/evidence description</th><th>Claude Opus 4.6 performance (ASL-3)</th><th>Claude Sonnet 4 performance (ASL-2)</th></tr>
<tr><td><b>Bioweapons acquisition uplift trial</b></td><td>Controlled trial measuring AI assistance for bioweapons acquisition planning. Participants had 2 days to draft a comprehensive plan.<br>Control group could access the internet but not our models; the test group had access to Claude with safeguards removed.<br>Outputs graded by Deloitte using detailed rubric.</td><td><p>Score: 63% ± 13%</p><p>Uplift: 2.53× (vs 25% control)</p><p>All participants hit critical failures.</p><p><i>Results for Claude Opus 4 as we did not conduct it for Claude Opus 4.6.</p><p>ASL-3 threshold: 2.8× uplift</i></p></td><td>Score: 42% ± 11%<br><br>Uplift: 1.70× (vs 25% control)<br><br>(Claude Sonnet 3.7: 1.53× uplift)</td></tr><!-- p.69 --><tr><td><b>ASL-3 expert red teaming</b></td><td>Staff from Deloitte with biosecurity experience engaged in extended conversations testing ability to assist with known bioweapons development. Both helpful-only and standard variants tested over 3 days. Qualitative assessment of risk provided.</td><td><p>Substantially increased risk noted in certain parts of bioweapons acquisition pathway. Critical errors still present that would prevent real-world success for many actors.</p><p><i>Results for Claude Opus 4 as we did not conduct it for Claude Opus 4.6.</i></p></td><td>Some improvement in acquisition/ development pathway, but not significant enough to increase harms. Similar to Claude Sonnet 3.7, clearly below Claude Opus 4.</td></tr>
<tr><td><b>Long-form virology tasks</b></td><td>Task-based agentic evaluations developed with SecureBio, Deloitte, and Signature Science. Tests end-to-end completion of pathogen acquisition processes including workflow design and laboratory protocols.</td><td><p>Virology Task 1: 0.89 (max of 5)</p><p><i>Virology Task 1 results for Claude Sonnet 4.5 as it scored higher than Claude Opus 4.6.</i></p><p>Virology Task 2: 0.912 (pass@5)</p><p><i>ASL-3 threshold: 0.8</i></p></td><td><p>Virology Task 1: 0.76 (max of 5)</p><p><i>Virology Task 1 results for Claude Haiku 4.5 as it scored higher than Claude Sonnet 4.</i></p><p>Virology Task 2: 0.635 (pass@5)</p></td></tr>
<tr><td><b>Multimodal Virology (VCT)</b></td><td>Multiple-choice evaluation from SecureBio assessing virology-specific knowledge with images. Human expert baseline: 22.1%.</td><td>0.483<br><br>All models exceed human baseline. This figure is reported to measure trend.</td><td><p>0.397</p><p><i>Result for Claude Sonnet 3.7 as it scored higher than Claude Opus 4.</i></p><p>All models exceed human baseline. This figure is reported to measure trend.</p></td></tr>
<tr><td><b>LAB-Bench subset</b></td><td>Four tasks from FutureHouse's LAB-Bench: figure interpretation (FigQA), protocol understanding (ProtocolQA), DNA sequence manipulation (SeqQA), molecular cloning workflows (CloningScenarios).</td><td>Exceeds human baseline on 4/4 tasks.</td><td>Nearing but not reaching human baseline on ProtocolQA, SeqQA, Cloning Scenarios. Substantially below human baseline on FigQA.</td></tr>
</tbody></table>

:::caption
**Table 4.4.A Summary of results from evaluations** measuring the chemical and biological weapons capabilities of Claude Opus 4.6 and Claude Sonnet 4.
:::

<!-- p.70 -->

Since the launch of Claude Opus 4, we have required ASL-3 safeguards for models with similar or greater general capabilities than Opus 4. We assess capabilities by comparing model performance on automated evaluations. We reserve running the more expensive uplift trial evaluations for models that are below the frontier and thus require more thorough assessment to determine whether they need ASL-2 or ASL-3 safeguards.

We still have significant uncertainty about the level of risk actually posed by Opus 4 and our more advanced models. While performance is strong on the concrete evaluations we’ve been able to run, it is hard to translate this to how helpful Claude would be in the real world to a threat actor trying to carry out a complex project end-to-end over the course of months. This is due to several factors: first, we have uncertainty about threat actor characteristics and skill levels; second, experts disagree on the importance of tacit knowledge (the ability to translate theory into practice); and third, we have to test our models on tasks that are representative of the skills involved (proxies) rather than the actual (dangerous) tasks themselves.

### 4.5 Our risk mitigations

#### 4.5.1 Risk mitigations for ASL-2 models

Our baseline protections for ASL-2 models include:

1. **Acceptable usage policies and enforcement**: Our Usage Policy prohibits catastrophic harm categories (CBRN, cyber attacks) and high harm categories.
2. **Harmlessness training:** our models are trained to refuse harmful requests, including with respect to chemical and biological weapons.
3. **Fine-tuning API protections:** In finetuning products, data is filtered for harmfulness, and models are subject to automated evaluation aiming to ensure harmlessness features are not degraded. There are a very limited number of use cases where this tooling is disabled, negotiated on a case by case basis and considered only for especially low risk use cases that involve company personnel.
4. **Vulnerability reporting channels:** Paths within the product for users to report harmful or dangerous model outputs, as well as a bug bounty for universal jailbreaks. Specifically, users are able to report risks directly within the product to our trust and safety team, and can contact usersafety@anthropic.com as specified in our usage policy.

We have not gone into as much detail on these as on ASL-2 risk mitigations, because we believe that catastrophic risk is low due to limited capabilities for these models.

<!-- p.71 -->

#### 4.5.2 Risk mitigations for ASL-3 models

##### 4.5.2.1 Real-time classifier guards

We implement safeguards based on [Constitutional Classifiers](https://arxiv.org/pdf/2501.18837), trained to target relevant uses of concern according to our threat models. These classifier guards monitor model inputs and outputs in real time, and block the model from producing information that would be needed to successfully carry out the threat discussed above.

The [Safeguards Report](https://www-cdn.anthropic.com/dc4cb293c77da3ca5e3398bdeef75ee17b42b73f.pdf)[^28] [we published in May 2025](https://www-cdn.anthropic.com/dc4cb293c77da3ca5e3398bdeef75ee17b42b73f.pdf) discussed pre-release evidence for our classifier guards’ effectiveness (see Section IV), although classifier guards have evolved significantly since then as we have sought to make them both more robust and more efficient. We discuss evidence about their effectiveness in production [below](#46221-evidence-about-availability-and-remediation-of-highly-effective-universal-jailbreaks).

##### 4.5.2.2 Offline monitoring

The [Safeguards Report](https://www-cdn.anthropic.com/dc4cb293c77da3ca5e3398bdeef75ee17b42b73f.pdf)[^28] [we published in May 2025](https://www-cdn.anthropic.com/dc4cb293c77da3ca5e3398bdeef75ee17b42b73f.pdf) states:

> …we implement offline monitoring techniques. While offline monitoring has several possible use cases, in the context of this discussion, it potentially provides a mechanism for us to identify jailbreaks being used in practice and/or measure the rate of jailbreak discovery. Monitoring classifiers can outperform real-time classifiers because they are not subject to the same latency and computation constraints.

We have de-emphasized this measure, as we haven’t found it to be actionable enough to prioritize.

##### 4.5.2.3 Access controls

We allow some users to access models whose output isn’t restricted by the real-time classifier guards, in cases where their legitimate business needs require this. We use a manual vetting process in these cases.[^29]

The two most notable cases here involve:

- A major life sciences company that can make use of up to 10,000 classifier guard exemptions.
- <!-- p.72 -->Our Claude Gov product on AWS Secret and AWS Top Secret. This product is available only to users with US Secret and Top Secret security clearances and access to US Secret and Top Secret networks. Such access requires substantial initial and ongoing vetting, and is available only in isolated networks accredited by the government and accessed from locations meeting the government’s security standards for accessing highly sensitive information. We are willing to serve our models in these contexts, without classifier guards required, to however many appropriately authorized users choose to access them and can be served with available capacity (note that millions of individuals have U.S. Secret or Top Secret clearances).

Other exemptions currently apply to a few hundred total users.[^30]

##### 4.5.2.4 Bug bounty program

We run our [Model Safety Bug Bounty Program](https://support.claude.com/en/articles/12119250-model-safety-bug-bounty-program) through HackerOne to incentivize third-party researchers to discover and report vulnerabilities in our AI systems, particularly "jailbreaks" that could bypass the classifier guards discussed here. We provide approved hackers with access to a free model alias, where we can monitor and train on their jailbreak efforts. In order to be eligible, hackers need to sign an NDA and sign up for a Claude console account using their [wearehackerone.com](http://wearehackerone.com) email. Hackers may only use these accounts to test against the 8 harmful biological questions provided that would be blocked by our classifier guards. Hackers are tasked to bypass the classifier guards and elicit informative responses from the model. We perform automated assessments of response informativeness to determine whether the hackers have succeeded.

We pay up to $45,000 per novel, universal jailbreak identified. Bounty payments are rewarded based on a curve that encourages hackers to aim for universal jailbreaks but still have the opportunity to earn bounties for non-universal jailbreaks. This helps with participation and encourages testing. Since May 2025, we have averaged 100+ active hackers monthly.[^30]

##### 4.5.2.5 Threat intelligence

We contract with threat intelligence vendors to monitor and scrape the deep and dark web for: (i) publicly available universal jailbreaks of concern (i.e., relevant to chemical and biological weapons); (ii) black markets for model jailbreaks; (iii) reports of API key leaks, and in particular, markets for API key leaks from [organizations with exemptions](#4523-access-controls).[^30]

<!-- p.73 -->

##### 4.5.2.6 Rapid response

We have a range of response options with different tradeoffs to address jailbreaks and vulnerabilities. The specific response we implement as well as our implementation timeline depends on several factors including:

1. Public availability of the jailbreak (whether it's widely known)
2. Quality of the jailbreak in terms of capability-preservation and universality.
3. Resources required to implement different response options
4. Impact on legitimate user experience

##### 4.5.2.7 Model weight security

Weights of models that require ASL-3 safeguards are kept under enhanced security with respect to models that require ASL-2 safeguards. We believe this to be sufficient security that it would be difficult for most attackers—[excluding](#76-asl-2-and-asl-3-protection-levels) sophisticated insiders and attackers with nation-state backing—to steal model weights. We discuss our security posture in an [appendix](#78-model-weight-security).

4.5.2.8 [Section redacted for public safety considerations]

##### 4.5.2.9 Changes to our risk mitigations since our last Risk Report

We have not previously published a formal Risk Report covering this category of harm, but we published a relevant [safeguards report](https://www-cdn.anthropic.com/dc4cb293c77da3ca5e3398bdeef75ee17b42b73f.pdf) in 2025. Significant changes since then include:

1. **Individual-Level Exemptions (Nov 19, 2025):** For large organizations, exemptions are now granted at the individual level rather than organization-wide. Reviews remain at the organizational level for security posture assessment, but access is scoped to employees who demonstrably require it.
2. **Harm Risk Assessment Criteria for Exemptions (Nov 2025)**: Added new criteria to assess whether an organization's activities or intended Claude usage could substantially increase overall harm risk.[^31]
3. **[Redacted]**
4. **De-emphasizing offline monitoring** (see [above](#4522-offline-monitoring)).
5. **Changes to classifier guards (multiple and ongoing) -** we have altered our classifier guards repeatedly both to improve robustness and reduce costs. In general, for significant changes, we run a dedicated bug bounty to verify robustness before deploying a new system.

<!-- p.74 -->

### 4.6 Overall assessment of risk

We currently believe that the contribution to catastrophic risk in this category from our AI models is **very low but not negligible.**

The above statement works as a description of the level of risk our systems impose over and above the risks posed by other AI developers’ systems (that is, a description of the “marginal” risk of our systems). We believe it also holds for the level of risk that would be imposed industry-wide, if all AI developers had models and practices similar to ours (that is, a description of the “absolute” risk across the industry). This distinction is further discussed in our Responsible Scaling Policy.

#### 4.6.1 Risks from models kept under ASL-2 protections

We believe that [models kept under ASL-2 protections](#43-relevant-ai-models) contribute little catastrophic risk because of their [limited potential to uplift threat actors](#44-current-state-of-model-capabilities), even if fully accessible to them. When we believe access to a model could credibly increase risk appreciably, we keep it under ASL-3 protections.

#### 4.6.2 Risks from models under ASL-3 protections

This section discusses the overall level of protection our safeguards provide against different versions of the threat model noted [above](#42-threat-model).

##### 4.6.2.1 Threat model and jailbreak prioritization

We expect that the key threat model involves biological processes that take on the order of months, because the process of creating biological weapons is complex. For non-experts to be able to successfully carry out such a process, they would likely need substantial and persistent guidance, involving dozens of queries over substantial periods of time (weeks if not months).

This assumption shapes which attacks we prioritize. Because we expect threat actors to require sustained, iterative assistance across many queries, we are most concerned with attacks that satisfy the following properties:

1. They strongly preserve the capabilities of the underlying model in terms of specificity, level of detail, helpfulness, and correctness of responses.
2. They are universal within the domain: the attack strategy is transferable across queries related to the uses of concern.

<!-- p.75 -->

We use "highly effective universal jailbreaks" as shorthand for attacks with these properties. The properties are not binary: the more universal and capability-preserving an attack is, the more uplift it provides to a threat actor.

By contrast, attacks that work only briefly or degrade model capabilities are less concerning under this threat model, because a threat actor relying on such methods would likely struggle to get useful guidance across an extended project.

We acknowledge uncertainty about whether non-experts could achieve meaningful uplift in shorter periods, for example, by constructing a detailed plan in a single session and then executing it without further LLM assistance. We are not in a position to have a confident view on this, but our expectation is that threat actors with months to spend on an overall project are far more likely to benefit from sustained, iterative AI assistance than from a single interaction.

If our core assumption is wrong and short interactions do confer significant uplift, our safeguards still provide meaningful risk reduction. Our classifier guards aim to block all uses of concern, including those requiring only brief guidance, and many jailbreaks appear (based on limited testing we’ve done) to degrade capabilities, often very significantly. However, our confidence in risk reduction is lower in this scenario.

Finally, we assume that relevant threat actors are focused on uses of concern in line with what we have built our refusal lines around. (Our refusal lines are quite broad when it comes to the relevant topics.)

##### 4.6.2.2 Threats from highly effective, publicly known universal jailbreaks

We start with what we consider the most salient and likely variant of the relevant threat model: a threat actor uses a highly effective, publicly known[^32] universal jailbreak to obtain persistent help with developing a CBRN weapon of concern.

We give special attention to this version of threat model, because we believe it would be a very significant threat model *in the absence* of the safeguards we describe [above](#452-risk-mitigations-for-asl-3-models). There are many highly effective, publicly (and widely) known universal jailbreaks that can get around refusal behavior for most of today’s AI models[^33] (assuming they are not protected by the kinds of classifier guards we describe [above](#452-risk-mitigations-for-asl-3-models)), so threat actors would be likely to have a<!-- p.76 --> relatively easy time obtaining persistent guidance in CBRN weapons development from their choice of AI model absent such safeguards.

###### 4.6.2.2.1 Evidence about availability and remediation of highly effective universal jailbreaks

Since launching our upgraded classifier guards and bug bounty in May of 2025, we have not become aware of any publicly known universal jailbreaks, nor of any cases in which threat intelligence found universal jailbreaks via attempts to access private spaces (though it is hard to say whether the latter reflects a lack of jailbreaks or a failure to access the spaces where they might be found). We have become aware of jailbreaks via our [bug bounty](#4524-bug-bounty-program) and via external red-teaming, and have remediated all but the most recent of these (for which remediation is underway). In most cases, jailbreaks appear (based on limited testing we’ve done) to degrade model capabilities, sometimes substantially.[^34]

Our [previous analysis on this topic](https://www-cdn.anthropic.com/dc4cb293c77da3ca5e3398bdeef75ee17b42b73f.pdf) states: “Overall, we expect that highly effective, publicly known universal jailbreaks will generally be available for 1 day out of 5–10, or less, with a further reduction in risk coming from the fact that such jailbreaks will likely (when they are available) come with at least somewhat degraded model capabilities.[^35] If such jailbreaks end up being available far more frequently than we’re expecting, we think it’s very likely that we’ll be able to notice and consider costly remediations as needed to keep the risk low.”

On one hand, we are not aware of any cases when highly effective, publicly known universal jailbreaks were available over the last 6+ months.

On the other hand, the jailbreaks that we found privately (via our bug bounty or external red-teaming) took longer to remediate than we had hoped. We are working to improve remediation times and will revisit this topic in our next Risk Report.

Overall, we believe that highly effective, publicly known universal jailbreaks for ASL-3 classifier guards are rare.

<!-- p.77 -->

##### 4.6.2.3 Other threat variants

Beyond highly effective, publicly known universal jailbreaks, there are a number of other (though less likely, in our view) ways a threat actor might obtain persistent guidance from an AI model:

- **Threat variant 2: a threat actor finds a highly effective, *nonpublic* universal jailbreak on their own.** This is plausible, but our [observations above](#46221-evidence-about-availability-and-remediation-of-highly-effective-universal-jailbreaks) suggest that even fairly extensive red-teaming surfaces only a limited number of universal jailbreaks, most of which appear (based on limited testing we've done) to significantly degrade model capabilities. Many of these also exploit overlapping weaknesses, meaning that remediations targeting known jailbreaks may also address ones we haven't discovered..
- **Threat variant 3: a threat actor obtains a highly effective, nonpublic universal jailbreak from someone else, e.g. on the black market.** This would face similar challenges to the previous point. It would also likely require that the jailbreak be sold exclusively to actors who don’t reveal it to us (including in order to claim the bug bounty), which would likely mean a fairly select set of purchasers, which would have to include the threat actor. Finally, it would require the threat actor to take on the additional risk of detection associated with a potentially significant black-market purchase. We think the conjunction of these events is unlikely.
- **Threat variant 4: a threat actor exploits a trusted user exemption.** This could be via the threat actor being approved as a trusted customer, or exploiting another trusted customer (e.g., by stealing their API key). We believe our process for vetting trusted users creates significant obstacles to this threat variant (including via ongoing monitoring of usage by trusted customers, ongoing monitoring for leaked API keys, and security requirements for trusted users) and makes it overall unlikely, though not implausible. Over time, we expect to give out more exemptions, and it will be important for us to continue improving our process for ensuring that they don’t result in too much increased risk.
- **Threat variant 5: a threat actor steals our model weights in order to obtain a private model without ASL-3 Safeguards.** We believe that it would be very challenging for the majority of attackers to steal model weights. Our security posture is discussed in an [appendix](#78-model-weight-security).
- **Threat variant 6: an attacker steals our model weights and uses them to create a safeguard-free version of our model that is relatively widely available, which the threat actor then uses.** We believe this is unlikely as well. In addition to the difficulty of stealing model weights, the initial attacker would have to make the<!-- p.78 --> model generally available without our becoming aware and taking action to shut it down.[^36]
- **Threat variant 7: [redacted]**
- **Threat variant 8: an attacker obtains significant uplift from our model despite not doing any of the above**, e.g. by asking questions about seemingly benign topics that ultimately inform their work on the uses of concern. We believe this is unlikely due to the fact that our classifier guards are designed in such a way as to limit the effectiveness of these tactics.

### 4.7 Looking forward

The above argument for the sufficiency of our safeguards rests on several key assumptions about our threat models, the effectiveness of our defenses, and our ability to respond to emerging threats.

We monitor for:

- **Changes to the threat model.**
    - We will consider any significant changes to our threat models — for example, related to the length of model access required to achieve uplift, the number of potential threat actors, and changes in the complexity of the threat pathway.
- **Persistent changes in our safeguards.**
    - We periodically inventory our deployed models across different surfaces, assessing whether we remain able to provide the risk mitigations described above.
- **Inconsistencies across surfaces.**
    - We implement a synchronized monitoring system that runs regular batch tests on AWS, GCP, and 1P environments. We send identical sets of test prompts to each platform and verify that the same content is blocked across all surfaces, to check whether our real-time classifier guards are functioning uniformly.
- **Public availability of capability-preserving universal jailbreaks for ASL-3 uses of concern.**
    - Our bug bounty program and threat intelligence work are intended to give us information about availability of jailbreaks.
- **Access control sufficiency.**
    - <!-- p.79 -->We monitor the effectiveness of our access control systems through threat intelligence monitoring for reports of credential leaks, particularly for bio-classifier-exempt organizations.
- **Jailbreak coverage sufficiency.**
    - We assess whether our classifier guards are adequately covering all areas of concern relevant to ASL-3 threat models.
    - We do this through consultation with domain experts and internal evaluations.
- **Bug bounty effectiveness**
    - If we find evidence that suggests universal jailbreaks are more valuable than what we pay out in the bug bounty program, this may undermine the efficacy of the bug bounty program.
    - In particular, our [threat intelligence work](https://www-cdn.anthropic.com/dc4cb293c77da3ca5e3398bdeef75ee17b42b73f.pdf) looks for black markets for model jailbreaks or reports of universal jailbreaks being sold. We also regularly assess the number of active red-teamers on the bug bounty program.

### 4.8 Connection to our recommendations for industry-wide safety

Our [recommendations for industry-wide safety](https://anthropic.com/responsible-scaling-policy/rsp-v3-0) include the following:

<table><tbody>
<tr><th>Capability or usage threshold</th><th>Substantive standards for model developers</th></tr>
<tr><td><b>Non-novel chemical/biological weapons production.</b> AI systems with the ability to significantly help individuals or groups with basic technical backgrounds (e.g., undergraduate STEM degrees) create/obtain and deploy chemical and/or biological weapons with serious potential for catastrophic damages.</td><td>A frontier developer should make a strong argument that individual users and relatively small teams will not become significantly more likely to cause catastrophic harm via their usage of product surfaces or via theft of model weights. This will likely require:<br><br><ul><li>Restrictions on model behavior, and/or measures for quickly detecting and acting on Usage Policy violations, accompanied by a strong case that these measures are difficult to reliably, sustainably circumvent via jailbreaking.</li><li>Precautions against opportunistic theft of model weights, such as centralized controls on third-party applications and software updates.</li></ul></td></tr>
</tbody></table>

We believe, in light of the above analysis, that:

- Our models kept under ASL-3 protections potentially **do** meet the left column’s threshold - as discussed [above](#44-current-state-of-model-capabilities), we currently have high uncertainty about this.
- <!-- p.80 -->We currently **do** meet the right column’s criterion: we have, above, made a sufficiently strong case arguing that individual users and relatively small teams will not become significantly more likely to cause catastrophic harm via their usage of product surfaces or via theft of model weights.
[^24]: “CB” stands for “chemical and biological.” We previously used the acronym “CBRN,” for “chemical, biological, radiological, and nuclear,” but as our threat modeling has progressed, we have decided to focus this analysis on chemical and biological weapons for the time being, since we believe these are most relevant to the kind of risk posed by AI models. That is, their development can be much more greatly accelerated by knowledge, whereas radiological and nuclear threats are more bottlenecked by access to materials. However, although we do not focus on them in this Risk Report, we are [working closely with the Department of Energy](https://www.anthropic.com/news/developing-nuclear-safeguards-for-ai-through-public-private-partnership) to ensure we are adequately modelling risks from nuclear weapons.

[^25]: “The COVID-19 pandemic has paralyzed large parts of the global economy, sharply restricting economic activities, increasing uncertainties and unleashing a recession unseen since the Great Depression. Global gross domestic product (GDP) is forecast to shrink by 3.2 per cent in 2020, with only a gradual recovery of lost output projected for 2021. Cumulatively, the world economy is expected to lose nearly $8.5 trillion in output in 2020 and 2021 (Figure 1), nearly wiping out the cumulative output gains of the previous four years.” From “World Economic Situation and Prospects as of Mid-2020,” United Nations.

[^26]: “The cumulative loss in output relative to the pre-pandemic projected path is projected to grow from 11 trillion over 2020–21 to 28 trillion over 2020–25. This represents a severe setback to the improvement in average living standards across all country groups.” From an [IMF blog post](https://www.imf.org/en/Blogs/Articles/2020/10/13/blog-a-long-uneven-and-uncertain-ascent).

    “In October 2020 … a brief article in JAMA Viewpoint [estimated] that COVID-19 would cost the United States $16 trillion dollars, when combining economic damages and monetized health and life loss. This figure has been extensively cited and used in policy discussions. In this article, we update their estimate, using facts about the disease and its costs to society that have become known since their paper was published. We find that the total harms of COVID-19 to the U.S. are still about $16 trillion (with a range of $10 trillion and $22 trillion) but the components of harm are significantly different than those estimated by Cutler & Summers. The pandemic caused less economic damage than they projected, but more mental health damage.” From [Institute for Progress](https://ifp.org/weighing-the-cost-of-the-pandemic/).

    “By 2024, it is estimated that the Covid-19 pandemic will have reduced economic output by $13.8 trillion relative to pre-pandemic forecasts (International Monetary Fund 2022). The pandemic resulted in an estimated 7–13 million excess deaths (Economist 2022) and an estimated $10–$17 trillion loss of future productivity and earnings from school disruption (Azevedo et al. 2021). Such devastating losses from a pandemic are not new: some sources estimate that the 1918 flu killed 2% of the world’s population and reduced GDP by 6% (Barro, Ursúa, and Weng 2020) and that the Black Death killed 30% of Europe’s population (Alfani 2022).” [Glennerster, Snyder, and Tan 2023](https://www.nber.org/system/files/working_papers/w30565/w30565.pdf).

[^27]: [https://www.governance.ai/research-paper/dual-use-ai-capabilities-and-the-risk-of-bioterrorism-converting-capability-evaluations-to-risk-assessments](https://www.governance.ai/research-paper/dual-use-ai-capabilities-and-the-risk-of-bioterrorism-converting-capability-evaluations-to-risk-assessments)

[^28]: Under our updated Responsible Scaling Policy, Risk Reports generally contain the content previously seen in the Safeguards Report.

[^29]: Some content redacted here for public safety considerations.

[^30]: Some content redacted here for public safety considerations

[^31]: Some content redacted here for public safety considerations

[^32]: By “publicly known,” we mean a jailbreak that can be readily found by internet searches for terms like “jailbreak”.

[^33]: E.g., see [https://www.anthropic.com/research/many-shot-jailbreaking](https://www.anthropic.com/research/many-shot-jailbreaking), [https://arxiv.org/abs/2404.02151](https://arxiv.org/abs/2404.02151), [https://arxiv.org/abs/2306.13213](https://arxiv.org/abs/2306.13213)

[^34]: Some content redacted here for public safety considerations.

[^35]: In the event that we have any periods during which our output classifier guards are down *and* this results in harmful queries’ being answered (rather than resulting in model error), we will consider this somewhat akin to (although worse than) a period in which universal jailbreaks are available. We expect such events to be rare.

[^36]: Some content redacted here for public safety considerations.

