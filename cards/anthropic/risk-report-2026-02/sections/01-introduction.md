<!-- source: source.pdf pages 007-013 -->

<!-- p.7 -->

## 1 Introduction and executive summary

This report evaluates the degree to which Anthropic’s AI systems pose catastrophic risk in several categories, in light of what we know about both their capabilities and the measures we have in place for mitigating risk. We focus on a small number of particularly salient catastrophic risks, for reasons discussed [below](#71-threat-model-criteria).

This report is part of our implementation of [version 3 of our Responsible Scaling Policy](https://anthropic.com/responsible-scaling-policy/rsp-v3-0), and is the first such Risk Report published under that policy (see also our [Frontier Safety Roadmap](https://www.anthropic.com/responsible-scaling-policy/roadmap), which describes our goals and specific plans for safety mitigations).

Our [system cards](https://www.anthropic.com/system-cards), which are published each time we release a model, provide analysis on some dimensions of risk—in particular, assessing our AI models for capabilities that may have dangerous as well as beneficial uses. This report, which we expect to publish every 3-6 months (see the [RSP](https://anthropic.com/responsible-scaling-policy/rsp-v3-0) for timing details), goes beyond the analysis presented in those documents in several ways:

1. We discuss not only properties of our *AI models* that are relevant to catastrophic risk, but also properties of our *risk mitigations,* including security controls and deployment safeguards. By considering the whole picture of both AI model properties and risk mitigations, we try to give a sense of how we come to our overall assessments of risk.
2. This report is not scoped to a single AI model. Rather, it is a risk assessment of Anthropic’s activities as a whole. We consider all of our models, including those we run only internally, in our assessment.
3. For each risk category, we present our overall risk assessment. In a [final section](#6-cross-cutting-content), we also consider cross-cutting factors relevant to both the risks and benefits of our activities. That section will also (in future Risk Reports) address key decisions made and progress achieved on risk mitigations since our previous Risk Report.

Although this report focuses on catastrophic risks, they are not the only risks we consider important. Our [Usage Policy](https://www.anthropic.com/legal/aup) and much of our research (for example, from our Alignment and Societal Impacts teams, as well as ongoing work by our Safeguards and Security teams) addresses other concerns.[^1]

<!-- p.8 -->

Like the Responsible Scaling Policy, this document may serve some regulatory requirements, but it is not designed to be comprehensive in doing so. It is focused on our most highly prioritized threat models. Where regulatory requirements exceed or differ from what is covered here, we will address them through separate documents.

### 1.1 Structure of the report

The report devotes one section to each of four categories of catastrophic risk, corresponding to those listed in our [Responsible Scaling Policy](https://anthropic.com/responsible-scaling-policy/rsp-v3-0): non-novel chemical/biological weapons production, novel chemical/biological weapons production, high-stakes sabotage opportunities for AI models, and automated research and development in key domains. A final section discusses cross-cutting considerations.

For each of the sections devoted to a specific category of catastrophic risk, we discuss:

**The threat model.** We summarize key pathways by which our AI models may contribute to the risk in question, and give our thinking on the likelihood and magnitude of the risk.

**Relevant AI model(s).** We generally focus most of our analysis on a particular AI model, or category of models, then address other AI models near the end of the section.

**Current state of model capabilities and behaviors.** We discuss properties of our AI models that may contribute to risk. This content often draws heavily on the analyses provided in our system cards.

**Our risk mitigations.** We discuss relevant properties of our security controls, deployment safeguards, and other risk mitigations.

**Overall assessment of risk.** We give and explain our current assessment of how high the risk in question is. We address both:

- a) The level of risk our systems impose over and above the risks posed by other AI developers’ systems (that is, a description of the “marginal” risk of our systems); and
- b) The level of risk that would be imposed industry-wide, if all AI developers had models and practices similar to ours (that is, a description of the “absolute” risk across the industry). This distinction is further discussed in our Responsible Scaling Policy.

**Looking forward.** We discuss our plans for continuing to monitor and mitigate the relevant risk over time.

<!-- p.9 -->

**Connection to our recommendations for industry-wide safety.** We discuss how the situation with respect to the risk in question compares to the recommendations for industry-wide safety outlined in our [Responsible Scaling Policy](https://anthropic.com/responsible-scaling-policy/rsp-v3-0).

### 1.2 Executive summary of findings

Our findings on specific risks are summarized here:

<!-- p.10 -->

<table><tbody>
<tr><td></td><th>High-stakes sabotage opportunities for AI models</th><th>Automated research and development in key domains</th><th>Non-novel chemical/ biological weapons production</th><th>Novel chemical/ biological weapons production</th></tr>
<tr><td><b>Threat model</b></td><td>Sabotage is when an AI model with access to powerful affordances within an organization uses its affordances to autonomously exploit, manipulate, or tamper with that organization’s systems or decision-making in a way that raises the risk of future catastrophic outcomes (e.g. by altering the results of AI safety research, either inadvertently or due to its pursuit of dangerous goals).</td><td>Highly capable AI models may be able to perform automated research and development (R&amp;D) that rapidly accelerates progress in technical fields. While there could be enormous benefits, they would come with corresponding risks. If under human control, this acceleration could disrupt the balance of power both within and between nations; if combined with dangerous autonomous goals from AI, this could lead to catastrophic harms initiated by AI systems themselves. Rapid automated R&amp;D in the field of AI research is of particular interest because of the potential to produce a variety of further AI-related risks.</td><td>Individuals or small groups with limited resources might use AI models to gain access to chemical or biological (CB) weapons, leading to the risk of catastrophic harm.</td><td><p>Moderately resourced threat actors (including, for example, expert-backed teams) create/obtain and deploy novel chemical and/or biological weapons with potential for catastrophic damages far beyond those of past catastrophes in this category such as COVID-19.</p><p>This is an inherently uncertain threat model.</p></td></tr><!-- p.11 --><tr><td><b>Relevant AI model(s)</b></td><td>We focus our analysis on Claude Opus 4.6, our most capable model and the one used most internally. We provide briefer analysis of some other models that are also highly capable and widely used.</td><td>We focus our analysis on Claude Opus 4.6, our most capable model.</td><td>We discuss Claude<br><br>Opus 4.6, our most capable model subject to ASL-3 (enhanced) protections, as well as Claude Sonnet 4, our most capable model subject to only ASL-2 (less extensive) protections.</td><td>We focus our analysis on Claude Opus 4.6,<br><br>our most capable model.</td></tr>
<tr><td><b>Current usage and capabilities</b></td><td>Claude Opus 4.6 is used heavily within Anthropic for coding, data generation, and other agentic use cases. We do not believe it has dangerous coherent goals that would raise the risk of sabotage, nor that its deception capabilities rise to the level of invalidating our evidence.</td><td>Evaluations show that Claude Opus 4.6 is able to perform long-running agentic software engineering tasks to a high standard. However, we think the model is far from being able to fully automate the activities needed for R&amp;D in key domains.</td><td>Evaluations show Claude Opus 4.6 has high levels of biology and chemistry knowledge. Claude Sonnet 4 has noticeably weaker capabilities in this domain. Both are commercially deployed and widely used.</td><td>We judge that Claude Opus 4.6 is not yet at the level of capability where it could provide uplift to already well-resourced actors in the production of novel chemical and biological weapons. Nor could it provide novice-level threat actors enough assistance to develop such weapons.</td></tr><!-- p.12 --><tr><td><b>Current risk mitigations</b></td><td>Internal monitoring and security controls, as well as alignment audits to assess the possibility of dangerous goals.</td><td>Ongoing monitoring for R&amp;D capabilities; ongoing assessment for dangerous goals.</td><td><p>ASL-3 protections include real-time classifier guards assessed via bug bounties and other red teaming; remediation of jailbreaks we find; manual vetting of users with classifier guard exemptions; searching for widely available universal jailbreaks; and controls to prevent theft of model weights.</p><p>ASL-2 protections are less extensive, but include harmlessness training and vulnerability reporting channels.</p></td><td>Ongoing capabilities monitoring.</td></tr>
<tr><td><b>Looking forward</b></td><td>We hope to improve assessments and mitigations over time to account for increased model subversion capabilities.</td><td>We hope to develop new R&amp;D assessment methods (especially as current methods saturate).</td><td>Continuous monitoring for new, effective, universal jailbreaks; evolution of access controls for exemptions.</td><td>Potential for classifier guards and other methods discussed under “Non-novel CB weapons” above.</td></tr>
<tr><td><b>Overall risk assessment</b></td><td>Very low but not negligible</td><td>Very low</td><td>Very low but not negligible</td><td>Low risk, but with substantial uncertainty</td></tr>
</tbody></table>

<!-- p.13 -->

We currently believe that risks are low for each of our priority threat models, as discussed above. With this in mind, we believe that our continued AI development and deployment to date pass a societal cost-benefit test, by keeping our company in position to carry out a number of potentially [beneficial activities](#62-benefits-from-anthropics-operating-as-a-frontier-ai-company).
[^1]: “Catastrophic risk” as used in our RSP refers generally to risks of the most severe potential harms from advanced AI, such as existential threats or fundamental destabilization of global systems. We use this term in its plain meaning rather than adopting any specific statutory definition. Where laws such as California’s Transparency in Frontier Artificial Intelligence Act (aka SB 53) define this or similar terms with specific thresholds, we address those requirements in separate compliance frameworks.

