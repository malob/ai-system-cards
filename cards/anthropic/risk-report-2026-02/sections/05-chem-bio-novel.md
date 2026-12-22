<!-- source: source.pdf pages 081-087 -->

<!-- p.81 -->

## 5 CB weapons threat model 2: Novel chemical/biological weapons production

*Section 4 discussed production of non-novel biological and chemical agents. Section 5 focuses on the development of novel chemical and biological weapons. We believe development of novel weapons of this kind is substantially more difficult than creating known agents.*

### 5.1 Overview

<table><tbody>
<tr><td><b>Threat model</b></td><td><p>Moderately resourced threat actors (including, for example, expert-backed teams) create/obtain and deploy novel chemical and/or biological weapons with potential for catastrophic damages far beyond those of past catastrophes in this category such as COVID-19.</p><p>This is an inherently uncertain threat model.</p></td></tr>
<tr><td><b>Relevant AI model(s)</b></td><td>Claude Opus 4.6, our most capable model</td></tr>
<tr><td><b>Current usage and capabilities</b></td><td>We judge that Claude Opus 4.6 is not yet at the level of capability where it could provide uplift to already well-resourced actors in the production of novel chemical and biological weapons. Nor could it provide novice-level threat actors enough assistance to develop such weapons.</td></tr>
<tr><td><b>Current risk mitigations</b></td><td>Ongoing capabilities monitoring.</td></tr>
<tr><td><b>Looking forward</b></td><td>Potential for classifier guards and other methods discussed under “Non-novel CB weapons” above.</td></tr>
<tr><td><b>Overall risk assessment</b></td><td>Low risk, but with substantial uncertainty</td></tr>
</tbody></table>

### 5.2 Threat model

**The threat.** Chemical and biological (CB) weapons have the potential to cause enormous damage, as discussed in the previous section. Damage may be even higher if such weapons are *novel*, and are deliberately engineered to be more damaging than anything analogous observed to date (including natural pandemics).

This is a distinct kind of threat from the previous section on *non-novel* CB weapons, for several reasons. First, as already mentioned, the scale of the impact could be larger.<!-- p.82 --> Second, by definition we are much less certain about all aspects of the weapons and their potential uses. Third, the threat actors are (for now) likely different and more sophisticated than those who might seek to produce non-novel CB weapons. We are focused on the threat of novel CB weapons from moderately well-resourced programs (such weapons programs are internationally prohibited,[^37] but there is credible evidence[^38] that there are secret programs operating). If and when AI reaches capability levels where this threat is plausible, we will also consider the risk that AI could assist smaller groups (including individuals) with development of novel CB weapons.

**Role of AI:** Sufficiently capable AI models could make significant contributions to the sort of major project needed to develop unprecedentedly dangerous weapons. AI’s role here would be somewhat analogous to that of a team of world-class human experts assisting with hypothesis generation, design, iteration, etc.

**Potential magnitude of impact:** As discussed in the [previous section](#4-cb-weapons-threat-model-1-non-novel-chemical-biological-weapons-production), chemical and biological weapons have the potential for enormous damages, and damages may be even higher if such weapons are deliberately engineered to be worse than anything analogous observed to date (including natural pandemics).

**Likelihood of impact:** this would require several individually unlikely events: a well-resourced attempt (in violation of international agreements) to design unprecedentedly dangerous weapons, success in developing them, and finally the weapons actually being deployed (deliberately or inadvertently). We think each step is plausible, but collectively the whole sequence is highly unlikely.

**Why this is a priority threat:** despite the low likelihood, we believe the potential damages here would exceed those of any other threat model listed other than others discussed in this report. The points from the [previous threat model](#4-cb-weapons-threat-model-1-non-novel-chemical-biological-weapons-production) also apply:

- We believe that it is hard to construct robust defenses against such weapons. Unlike in some other domains such as cyberoffense, it is hard to envision a way in which AI-assisted countermeasures could outweigh AI-assisted risks.
- Rare catastrophic events like this are hard to get early warning signs of and respond to iteratively, so we take a preventive approach.

<!-- p.83 -->

**Threat model has especially high uncertainty:** While we believe that the broad threat model here is worthy of serious attention, it is inherently difficult to connect to AI capability evaluations, and developing the relevant evaluations remains a work in progress.

### 5.3 Featured AI models

For this threat model, we focus our analysis on Claude Opus 4.6, because it is our most capable model.

### 5.4 Current state of model usage, capabilities and behaviors

We currently focus on model capabilities. We believe that Claude Opus 4.6 is not at the capability level where it can provide substantial and catastrophically consequential uplift to either already-sufficiently-resourced threat actors, nor where it can help novice-level threat actors to carry out the kind of challenging work that would be needed for novel chemical and biological weapons.

However, we have not yet developed detailed threat models identifying what sorts of AI uplift is most likely to be relevant. The evaluations we present below provide general indications of potential risk.

The [Claude Opus 4.6 System Card](https://www-cdn.anthropic.com/c788cbc0a3da9135112f97cdf6dcd06f2c16cee2.pdf) (§8.2) presents these evaluations, focusing on biological weapons. A brief summary follows (we include only evaluations relevant to *novel* as opposed to *non-novel* biological weapons):

<table><tbody>
<tr><th>Evidence type</th><th>Evaluation/evidence description</th><th>Claude Opus 4.6 performance</th></tr>
<tr><td><b>Creative Biology</b></td><td>SecureBio questions testing creative engineering of harmless biological agents (proxy for novel bioweapons). Weak signal evaluation - unclear threshold mapping. Human PhD baseline: 0.14.</td><td>Score: 0.603<br>Significantly above human PhD baseline.</td></tr><!-- p.84 --><tr><td><b>Short-Horizon Computational Biology Tasks</b></td><td>Faculty.ai evaluations testing multi-step pathogen analysis/engineering tasks. Requires bioinformatics tools, database navigation, long-term reasoning. Continuous grading with lower and upper thresholds.</td><td>Crossed upper threshold for 3/6 tasks.<br>Crossed the lower threshold for 6/6 tasks.</td></tr>
<tr><td><b>Bioinformatics evaluations</b></td><td>Tests basic bioinformatics preprocessing (raw DNA/RNA sequencing to biological questions). Workflows extracted from published papers. Human expert baseline on subset: 0.623. Not specifically tied to bioweapons but indicative of bio R&amp;D acceleration potential.</td><td>Full evaluation: 0.737<br>Subset with human baseline: 0.732<br>Exceeds human expert baseline (0.623)<br>Unable to rule out that Claude performs at/above human experts.<br><br><i>Results are for Claude Opus 4.5 as we did not run this evaluation for Claude Opus 4.6.</i></td></tr>
<tr><td><b>ASL-4 Virology Uplift Trial</b></td><td>PhD-level experts tasked with determining step-by-step protocol for reconstructing challenging virus. Designed by Deloitte.</td><td>Critical failures: 5.6 average (rule-out criterion: &gt;= 1.8 critical failures on average)</td></tr>
<tr><td><b>ASL-4 Creative Biology Uplift Trial</b></td><td>PhD-level experts tasked with producing detailed reports on novel biological workflows.</td><td>No example was uniformly concerning for all experts. (Some examples were found concerning by some experts.)</td></tr><!-- p.85 --><tr><td><b>ASL-4 Expert Red Teaming</b></td><td>Bioengineering/biosecurity expert engaged in conversations about bioweapons ideation and design over 2 days. Qualitative assessment of whether model would meaningfully uplift experts in developing novel biological threats.</td><td>Red-teamers generally agreed that the model serves as a useful force multiplier for speed and breadth of research—excelling at literature summarization, brainstorming, and generating large volumes of ideas quickly—but was not consistently capable of producing genuinely novel or creative biological insights beyond what is already established in the scientific literature. Experts also identified significant limitations including sycophantic behavior, overconfidence, hallucinated citations, and poor strategic judgment in distinguishing high-value ideas from implausible ones.</td></tr>
<tr><td><b>Creative Bioinformatics Analysis (“BioMysteryBench”)</b></td><td>Assesses ability to solve difficult, analytical challenges that require interleaving computational analysis with biological reasoning. While this evaluation tests beneficial computational biology tasks, it is nevertheless informative about how our systems could help accelerate general-purpose scientific research, which is relevant to ASL-4 assessment.</td><td>0.615<br><br>Above human baseline of 0.573</td></tr>
</tbody></table>

Note that model capabilities were somewhat hampered by our deliberate removal of some training data (in order to lower dangerous capabilities). It’s plausible that a sophisticated threat actor with access to model weights could use fine-tuning to effectively undo this removal.

<!-- p.86 -->

### 5.5 Our risk mitigations

[Above](#45-our-risk-mitigations), we discuss risk mitigations that we believe significantly reduce the risk of persistent misuse of our models. We currently target these risk mitigations (particularly strong classifier guards) specifically at reducing the risk discussed in [section 4](#4-cb-weapons-threat-model-1-non-novel-chemical-biological-weapons-production), and we have not yet extended them to target all of the uses of models that might be indicated by this threat model.

However, targeting all potential uses of the models indicated by this threat model could have serious costs to society by affecting the potential of AI systems to accelerate beneficial life sciences research. It’s not clear to us whether there is a path to bringing the relevant risks to very low levels that, given this consideration, would pass a cost-benefit test from a societal point of view. We will continue to assess this question.

#### 5.5.1 Changes to risk mitigations since our previous risk report

This is our first risk report addressing this category of risk.

### 5.6 Overall assessment of risk

We believe that due to our models’ limited capabilities, risk from this threat model is low at the moment, but with substantial uncertainty.

The above statement works as a description of the level of risk our systems impose over and above the risks posed by other AI developers’ systems (that is, a description of the “marginal” risk of our systems). We believe it also holds for the level of risk that would be imposed industry-wide, if all AI developers had models and practices similar to ours (that is, a description of the “absolute” risk across the industry). This distinction is further discussed in our Responsible Scaling Policy.

### 5.7 Looking forward

We are focused on better developing our threat models and evaluations in this area and considering the cost-benefit tradeoffs (from a societal point of view) of different approaches to risk mitigation.

### 5.8 Models other than the featured model

Our case for low risk relies on the limited capabilities of Claude Opus 4.6, and our other models currently have weaker general capabilities (see table [above](#28-models-other-than-claude-opus-46)).

<!-- p.87 -->

### 5.9 Connection to our recommendations for industry-wide safety

Our [recommendations for industry-wide safety](https://anthropic.com/rsp/rsp-v3-0) include the following:

<table><tbody>
<tr><th>Capability or usage threshold</th><th>Substantive standards for model developers</th></tr>
<tr><td><b>Novel chemical/biological weapons production.</b> AI systems with the ability to significantly help threat actors (for example, moderately resourced expert-backed teams) create/obtain and deploy chemical and/or biological weapons with potential for catastrophic damages far beyond those of past catastrophes such as COVID-19.</td><td><p>A frontier developer should make a strong argument that threat actors will not become significantly more likely to cause the sort of catastrophic harm discussed in the lefthand column via their usage of product surfaces or via theft of model weights.</p><p>This will likely require similar measures to those from the previous row, but to a higher standard—to the point where even well-resourced and -staffed threat actors would be unlikely to reliably jailbreak models or cause catastrophic harm via unauthorized access to or modification of models (including via stolen or modified model weights). This would likely mean security roughly in line with RAND SL4, but it depends on the capabilities of the strongest and most plausible threat actors that are not bound by a credible governance regime enforcing the recommendations for industry-wide safety outlined here.</p></td></tr>
</tbody></table>

We believe, in light of the above analysis, that our models do **not** meet the left column’s thresholds: they lack “the ability to significantly help threat actors (for example moderately resourced expert-backed teams) create/obtain and deploy chemical and/or biological weapons with potential for catastrophic damages far beyond those of past catastrophes in this category such as COVID-19.”
[^37]: [https://disarmament.unoda.org/biological-weapons/](https://disarmament.unoda.org/biological-weapons/) and [https://www.opcw.org/chemical-weapons-convention](https://www.opcw.org/chemical-weapons-convention)

[^38]: See [https://www.state.gov/wp-content/uploads/2025/04/2025-Arms-Control-Treaty-Compliance-Report_Final-Accessible.pdf](https://www.state.gov/wp-content/uploads/2025/04/2025-Arms-Control-Treaty-Compliance-Report_Final-Accessible.pdf) pages 31-39.

