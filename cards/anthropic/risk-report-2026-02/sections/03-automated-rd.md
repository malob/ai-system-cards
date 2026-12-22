<!-- source: source.pdf pages 059-064 -->

<!-- p.59 -->

## 3 Autonomy threat model 2: Risks from automated R&D

### 3.1 Overview

<table><tbody>
<tr><td><b>Threat model</b></td><td>Highly capable AI models may be able to perform automated research and development (R&amp;D) that rapidly accelerates progress in technical fields. While there could be enormous benefits, they would come with corresponding risks. If under human control, this acceleration could disrupt the balance of power both within and between nations; if combined with dangerous autonomous goals from AI, this could lead to catastrophic harms initiated by AI systems themselves. Rapid automated R&amp;D in the field of AI research is of particular interest because of the potential to produce a variety of further AI-related risks.</td></tr>
<tr><td><b>Relevant AI model(s)</b></td><td>We focus our analysis on Claude Opus 4.6, our most capable model.</td></tr>
<tr><td><b>Current usage and capabilities</b></td><td>Evaluations show that Claude Opus 4.6 is able to perform long-running agentic software engineering tasks to a high standard. However, we think the model is far from being able to fully automate the activities needed for R&amp;D in key domains.</td></tr>
<tr><td><b>Current risk mitigations</b></td><td>Ongoing monitoring for R&amp;D capabilities; ongoing assessment for dangerous goals.</td></tr>
<tr><td><b>Looking forward</b></td><td>We hope to develop new R&amp;D assessment methods (especially as current methods saturate).</td></tr>
<tr><td><b>Overall risk assessment</b></td><td>Very low</td></tr>
</tbody></table>

### 3.2 Threat model

**The threat.** We believe that AI models could, in the next few years, have a broad range of capabilities that exceed human capabilities. In particular, most or all of the work needed to advance research and development in key domains - from robotics to energy to cyberwarfare to AI R&D itself - may become automatable.

If this is correct, there could be enormous benefits, but they would come with several distinct but related concerns:

<!-- p.60 -->

1. Sufficiently rapid progress in some areas of technology could change power structures both within and between nations. For example, if an authoritarian regime takes a self-reinforcing lead on the rest of the world in AI, this could translate to a major lead in key areas of science and technology, which could in turn translate to very disruptive, unexpected gains in the power to wage war, surveil citizens, and/or wield extremely powerful technology over the long run.
2. If AI models develop [dangerous goals](https://www.anthropic.com/research/agentic-misalignment) while heavily automating R&D in key domains, they may cause unbounded harm - up to and including humanity losing control over civilization entirely - by leveraging novel technology and their access to it.
3. If AI can be used to automate AI R&D itself, this may cause extreme acceleration in AI progress that puts a very broad set of risks on the table, including but not limited to those discussed in this report.

**Role of AI:** Automation of R&D could, under certain circumstances, cause dramatic and disruptive acceleration in the rate of progress, contributing to unexpected power imbalances (between different humans or groups of humans, or between humans and AIs).

**Potential magnitude of impact:** We are most concerned with major, enduring changes in the global balance of power. The value at stake could be a multiple of what’s at stake in any of the other threat models discussed here.

**Likelihood of impact:** The probabilities related to this threat model are difficult to assess, and we do not have consensus on a specific likelihood. We think impacts of the size alluded to above are at least plausible if and when AI becomes capable of automating nearly everything humans do to advance R&D in key domains, including AI itself.

**Why this is a priority threat:** While there is a large number of possible threats from AI, our best working guess is that the automation of R&D will be the one most likely to lead to globally transformative impacts such as those sketched out above.

### 3.3 Relevant AI models

For this threat model, we focus our analysis on Claude Opus 4.6, because it is our most capable model.

### 3.4 Current state of model usage, capabilities and behaviors

We currently focus on model capabilities. We believe that Claude Opus 4.6 is not at (or very close to) the point of being able to fully automate the activities needed for R&D in key<!-- p.61 --> domains, with AI R&D as the domain we understand best and use as our early proxy for this capability. We believe this is sufficient to consider the risks from this threat model low for the time being, so we focus this section on capabilities without separate discussion of usage and behaviors (though these are discussed [elsewhere in this report](#2-autonomy-threat-model-1-sabotage)). The [Claude Opus 4.6 System Card](https://anthropic.com/claude-opus-4-6-system-card) (section 8.3.1) presents a number of evaluations on this point, focusing on the comparison between Opus 4.6 and an *entry-level* Research Engineer or Research Scientist and concluding that it cannot yet perform at that level (although this is not as straightforward to rule out as it was for past models). We believe that Opus 4.6 may be approaching parity with entry-level Research Scientists and Research Engineers when it comes to well-scoped tasks with clear success criteria. We believe this is still far from full parity to the point of being able to automate all of Anthropic’s AI R&D work, though it is getting harder to demonstrate using this using concrete evaluations.

<table><tbody>
<tr><th>Evidence source</th><th>Claude Opus 4.6 performance</th></tr>
<tr><td><b>SWE-Bench Verified:</b> Software engineering problems that have been verified by human engineers to be solvable</td><td>On average Claude Opus 4.6 solved 21.24 out of 45 problems in the hard subset.</td></tr>
<tr><td><b>Internal AI research evaluation suite 1:</b> An internal suite of environments where the agent is tasked to improve the performance of some machine-learning code and train smaller models to solve machine learning problems.</td><td>Claude Opus 4.6 reached saturation or close to saturation on most tasks.</td></tr>
<tr><td><b>Internal AI research evaluation suite 2:</b><br>Automated evaluations of a model’s ability to autonomously perform ML and alignment research across a handful of subareas that are particularly relevant or similar to the work that Anthropic researchers do. Research tasks are based on alignment research training materials and scaled-down versions of research tasks and projects that Anthropic researchers have worked on in the past</td><td>Claude Opus 4.6 scored 0.613, surpassing our rule-out threshold (for equivalence to an entry-level research scientist or research engineer, set based on the evaluation suite designer’s judgment) of 0.6.</td></tr><!-- p.62 --><tr><td><b>Internal model use survey:</b> We surveyed a group of 16 members of Anthropic technical staff asking whether the model could be made into a drop-in replacement for an entry-level (L4) researcher at Anthropic with modest scaffolding and tooling improvements within three months with over 50% probability. The sample deliberately included participants from general research channels and infrastructure/maintenance roles to have a more representative set. Not all of the usage covered was from the final checkpoint.</td><td>None of the participants believed Claude Opus 4.6 meets the threshold as defined, although one did not directly answer the question. Key gaps identified were the model's inability to self-manage week-long ambiguous tasks and its lack of organizational context for making prioritization tradeoffs. Productivity uplift estimates ranged from 30–700% (median 100%), which is more modest than previous superuser-focused surveys, and no one rated the Opus 4.5→4.6 jump as larger than the prior Sonnet 4.5→Opus 4.5 leap. Qualitatively, staff noted the model has strong "raw power" but lacks taste, contextual awareness across large codebases, and the ability to revise plans under new information.</td></tr>
<tr><td><b>Monitoring the pace of model improvements for signs of acceleration:</b> We maintain plots of our models’ improving performance over time, converted into like terms using questions like “How much of a raw compute scaleup would our previous model require in order to match the performance of our new one?” This work remains early-stage at the moment.</td><td>Our best estimate is that exponential progress has been relatively steady over the last year or so, but we have low confidence in this.</td></tr>
</tbody></table>

### 3.5 Our risk mitigations

Our current mitigations are calibrated to current capability levels. As models approach the capability thresholds described in 3.4, we hope to strengthen these mitigations substantially. Two areas are particularly important:

- While our [security posture](#78-model-weight-security) is improving, defending against well-resourced adversaries will become increasingly important as model capabilities increase. Successful attacks in the future could lead to model theft or manipulation, potentially resulting in models that are deliberately misused, given malign goals, or handled in ways that undermine other safety measures.
- As stated [above](#21-overview), our current methods for assessing whether models have dangerous goals are designed for models at today's capability levels. More capable models may<!-- p.63 --> be better able to subvert evaluation and monitoring measures, requiring us to develop more robust detection and assurance techniques.

#### 3.5.1 Changes to risk mitigations since our previous risk report

This is our first risk report addressing this category of risk.

### 3.6 Overall assessment of risk

We believe that risk of a catastrophe under this threat model is very low, due to the capability limitations noted above.

The above statement works as a description of the level of risk our systems impose over and above the risks posed by other AI developers’ systems (that is, a description of the “marginal” risk of our systems). We believe it also holds for the level of risk that would be imposed industry-wide, if all AI developers had models and practices similar to ours (that is, a description of the “absolute” risk across the industry). This distinction is further discussed in our Responsible Scaling Policy.

### 3.7 Looking forward

We will continue working to improve our methods for assessing model capabilities, and using the methods we have available to assess and report on the capabilities of all frontier models. If for any reason we become less confident about Claude Opus 4.6’s (lack of) capacity in this regard (that is, in fully automating the tasks needed to advance R&D in AI or other key domains), our Risk Reports will need to be made more comprehensive.

### 3.8 Models other than the featured model

Our case for low risk relies on the limited capabilities of Claude Opus 4.6, and our other models currently have weaker general capabilities (see table [above](#28-models-other-than-claude-opus-46)).

### 3.9 Connection to our recommendations for industry-wide safety

Our [recommendations for industry-wide safety](https://anthropic.com/responsible-scaling-policy/rsp-v3-0) include a section on “Automated R&D in key domains.” We describe the capability to “fully automate, or otherwise dramatically accelerate, the work of large, top-tier teams of human researchers in domains where fast progress could cause threats to international security and/or rapid disruptions to the global balance of power—for example, energy, robotics, weapons development and AI itself.”
