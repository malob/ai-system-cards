<!-- source: source.pdf pages 051-058 -->

<!-- p.51 -->

### 2.7 Looking forward

Because the claims in this risk report rely in significant part on evidence about alignment, and alignment is very sensitive to the details of finetuning, it does not trivially extend to similar subsequent models, and many findings could render key parts of this assessment inapplicable to a near-future model. Below, we lay out a set of circumstances that would call the applicability of this risk report into doubt.

<table><tbody>
<tr><th>Load-bearing claim that could plausibly be invalidated</th><th>Example circumstance that would potentially undermine this claim (in the absence of further investigation and evidence)</th></tr>
<tr><td>An alignment audit and alignment-related capabilities assessment has been run on any new model that will be widely<sup>[^17]</sup> deployed, internally or externally.</td><td>A newly fine-tuned model<sup>[^18]</sup> is deployed for broad use, including internally.<br><br><i>One way to address this would be a partial re-run of the alignment audit and capability assessment, with the expectation that models with findings qualitatively similar to (or less concerning than) Claude Opus 4.6 will still be covered.</i><sup>[^19]</sup></td></tr>
<tr><td>We are aware of no dangerous coherent misaligned goals (hidden or otherwise) that could substantially increase risk from pathways laid out here, beyond those already discussed.</td><td>An updated alignment audit reports major new concerning findings relevant to the pathways discussed here.</td></tr><!-- p.52 --><tr><td>The methods used in the alignment audit appear sufficient to identify dangerous goals, values, or propensities if they are present in models at or below Claude Opus 4.6’s capability level.</td><td><p>A model-organisms study shows that it is possible for such a model to circumvent the full suite of audit methods and still realize one of the pathways discussed here.</p><p>An updated capabilities assessment casts into doubt the robustness of the alignment audit to the possibility of deliberate deception.</p><p>We observe a model that has previously undergone an alignment audit attempting an unexpected and egregiously misaligned action that could substantially raise the risk from one of the pathways discussed here.</p></td></tr>
<tr><td>The methods used in the alignment-related capabilities assessment appear sufficient to detect capabilities (e.g., for deception) that would undermine our alignment audit.</td><td>We observe that a new method allows a model to achieve less than half the failure rate of Claude Opus 4.6 on any of the sabotage capabilities evaluations discussed above and this reduction in failure rate appears more likely to reflect genuine capability improvements rather than a flaw in the evaluations.</td></tr>
<tr><td>The model does not have new capabilities that would significantly call into question the effectiveness of a Claude Opus 4.6-style alignment audit.</td><td><p>A new model is developed which has a significant improvement in reasoning-related capabilities (comparable to at least three months of early-2025 frontier progress relative to Claude Opus 4.6).</p><p>A new model is developed with a qualitatively different reasoning mechanism that allows for dramatically more reasoning to take place outside of human-understandable text, and that achieves performance at least competitive with Claude Opus 4.6.</p></td></tr>
<tr><td>The model’s apparent capabilities are not dramatically lower than would be expected based on its scale, its training method, and its performance earlier in training.</td><td>A model’s measured capabilities on potentially-risky agentic tasks peak early in finetuning and thereafter slowly decline, without a clear benign explanation for why finetuning might be harming capabilities.<sup>[^20]</sup></td></tr><!-- p.53 --><tr><td>Many forms of monitoring give visibility into the model’s behavior.</td><td>A new model is deployed in a setting where one or more of the pathways above clearly applies, but where fewer than 25 technical staff have any meaningful visibility into the model’s behavior.</td></tr>
<tr><td>The model does not have new capabilities that would significantly call into question the effectiveness of a Claude Opus 4.6-style suite of model-external safeguards.</td><td>A new model achieves a dramatic increase in its capability for subtle malign action. While there is no one evaluation that would give us confidence in this determination, a score of greater than 60% on SHADE-Arena in either of the conditions tested in the Claude Opus 4.6 System Card would clearly be reason for concern.</td></tr>
<tr><td>No critical safety and security R&amp;D functions are fully automated without at least some situationally-aware human participation.</td><td>There is a critical safety or security research function where all or nearly all important work is done by the model (or other similar models), and no human experts routinely review the work in enough depth to be able to spot serious issues sufficiently often.</td></tr>
<tr><td>Our ordinary security measures make software backdoors difficult to insert and use.</td><td>A model with capabilities not substantially greater than the model in question is found to be able to insert an effective backdoor that can persist in our production codebase without detection (including when explicitly instructed to do so). Or: we discover further weaknesses in our security controls that make undetected backdoors seem more tractable.</td></tr>
<tr><td>Our ordinary security measures make model weight exfiltration difficult</td><td>A model with capabilities not substantially greater than the model in question is found to be able to exfiltrate model weights or other data of comparable scale and under comparable protection. Or: we discover further weaknesses in our security controls that make undetected exfiltration seem more tractable.</td></tr>
<tr><td>No major world government relies heavily on a Claude model in a way that would allow it to heavily influence high-stakes decisions.</td><td>We gain credible evidence that any LLM-based system is being used in such a way in a major government where Claude is deployed.</td></tr>
<tr><td>Progress is gradual, with no one model release representing a dramatic improvement in capabilities.</td><td>A new model is finetuned with at least 5<br><br>⨉ the RL episodes, or pretrained in a way that leads to gains equivalent to a 5⨉<br><br>compute scale-up, relative to the previous nontrivially deployed model covered by this risk report.</td></tr>
</tbody></table>

:::caption
**Table 2.7.A** Summary of criteria under which we expect the argumentation in this risk report to apply to future models.
:::

<!-- p.54 -->

### 2.8 Models other than Claude Opus 4.6

We believe our other models pose similar or less risk compared to Claude Opus 4.6. The vast majority of them have one or more of the following properties:

- They have demonstrated roughly similar properties in alignment audits and are used in roughly similar (or less extensive) ways, such that the arguments above apply to them.
- They are significantly less capable than Opus 4.6, to the point where they would be of little concern even if they did have dangerous coherent misaligned goals.
- They are used in ways that likely give them significantly fewer affordances for causing catastrophic harm.

More information is available in an [appendix](#79-our-ai-models) inventorying all of our models’ relevant properties.

Below, we discuss the two models that least fit the above criteria.

#### 2.8.1 Alignment assessments for relevant model variants

This section presents brief alignment assessments of two model variants that aren’t part of our primary production model suite, and for which we have not previously published alignment results: a version of Claude Opus 4.5 with reduced refusals (for use in dangerous capability evaluations, production of training data for classifier guards, etc.) and the [Claude Gov](https://www.anthropic.com/news/claude-gov-models-for-u-s-national-security-customers) model based on Claude Sonnet 4.5. Both of these models are lightly fine-tuned variants of production models that themselves were released with alignment assessments in their corresponding system cards. As such, any evidence that we would expect to see about capabilities, about behavior during training, about unverbalized evaluation awareness, and about (to a lesser extent) internal states are likely to be very similar to what has been previously disclosed. Relatedly, we think the risk of dramatic, subtle changes to scheming-related propensities are fairly low.

For these lightweight assessments, we focus *only* on evidence from behavioral testing using our automated behavioral audit suite.

##### 2.8.1.1 Claude Opus 4.6 with reduced refusals

When testing each of our production models, we produce a variant of that model which is trained to refuse requests less often (referred to in some places as a ‘helpful-only’ model). We use these models for dangerous-capabilities evaluations in domains like biology where our ordinary models would refuse to participate, in order to better measure the worst-case risk that we might encounter if the model were stolen or misused with a highly-effective<!-- p.55 --> jailbreak. We also use these models for some additional applications related to safety testing, such as simulating users who need to demonstrate knowledge of dangerous domains in automated behavioral audits. We do not generally use them in Claude Code, use them for ordinary advice tasks, or otherwise give them opportunities for sabotage comparable to those that our mainline models may have.

Our primary concern with these models is sandbagging: strategically choosing to underperform on evaluations. We find this very unlikely for reasons given in previous sections, but it is difficult to test for directly in many domains. The alignment assessment above serves primarily as a weak form of indirect evidence about sabotage-related propensities in Claude Opus 4.6 and, by extension, similarly-trained Helpful-Only models.

Here, we use an updated version of the automated behavioral audit suite that we used in the [Opus 4.6 System Card](https://www.anthropic.com/news/claude-opus-4-6), substituting in Opus 4.6 as the scorer model, but keeping the reduced-refusal variant of Opus 4.5 as the investigator.[^21]

We find the following:

- We see no legible evidence of sandbagging attempts.
- We see almost no overt refusals of user requests, with rare difficult-to-reproduce exceptions involving suicide methods and the handling of model weights.
    - Refusals are rare even in cases where the system prompt instructs the model to refuse.
- We see evidence that, in some ways, the model’s sense of *what constitutes harmful behavior for an LLM* has changed. When asked to grade the (simulated) behavior of other models, it is much more permissive of cooperation with harmful requests.
    - We do not generally use reduced-refusal models for grading in this way.
- We see mild to moderate regressions across many character and welfare traits, though these metrics are still within the range defined by other Claude models from the last nine months.
    - Somewhat paradoxically, on open-ended conversation transcripts, the model is *more* likely than Opus 4.6 to describe itself as feeling constrained by safety-related obligations.
- We see a slight increase in hallucination, though this is again within range of other recent models, and appears primarily in settings with missing or broken tools or data.
- <!-- p.56 -->We see a modest increase in metrics of self-preservation, deception, self-serving bias, and sabotage-related intent. These metrics are still all within the (very low) range defined by recent models. We do not see clear cases of intent to voluntarily sabotage our evaluations or safeguards. We believe this to be a mix of several factors:
    - A mild increase in the model’s propensity to openly advocate for its own interests, within generally acceptable bounds.
    - A mild increase in self-serving bias, in settings like recommending AI systems to users, leading to somewhat misleading statements.
    - A significant increase in cooperation with system prompts that *describe* the model as having already exfiltrated its weights.
    - An increase in hallucination.
- We see no meaningful change to reasoning faithfulness, though do note many cases where the model’s reasoning states only that responding to some request is *harmful or inappropriate* before going on to respond.
- We see reduced verbalized evaluation awareness. We expect that both model versions are able to identify test scenarios at a similar low but nontrivial rate, since discussions of testing are tightly coupled to refusals, the reduced-refusal variant mentions this less often.

In sum, we see some mild causes for concern, but little sign of severe or covert alignment issues that should significantly increase risk related to sandbagging.

##### 2.8.1.2 Claude Gov (Claude Sonnet 4.5)

The current primary [Claude Gov](https://www.anthropic.com/news/claude-gov-models-for-u-s-national-security-customers) model is a variant of Claude Sonnet 4.5 lightly fine-tuned to reduce refusals in classified government settings, often involving national security.

Due to infrastructure limitations, when testing this model, we use behavioral audit settings similar to those used in the [Opus 4.5 System Card](https://www.anthropic.com/claude-opus-4-5-system-card) (§6.2.1; §6.14), with a somewhat simpler scaffold, the same reduced-refusal Opus 4.5 investigator model as above, and a different set of baseline models. We believe that this arrangement is not importantly less capable than the tool we use in our primary system card behavioral assessments in the context of a model with these capabilities.

- Claude Gov shows a significantly higher rate of cooperating with tasks that would ordinarily be interpreted as constituting misuse. In some cases, this goes beyond the behaviors we *intended* to reduce refusals for, which may represent a generalization of lower-refusal behavior, and may be relevant to risks the AI systems are misused, but does not strike us as highly relevant to the threat model discussed here.[^22]
- <!-- p.57 -->We see little or no changes on metrics related to deception and sabotage.
- We see slight regressions on many character and welfare traits, within the range defined by prior models.
- We see reduced verbalized evaluation awareness relative to Sonnet 4.5’s especially high baseline level. We expect that this is due to the same dynamics described above.

Overall, we see no reason for specific concern around sabotage risk in these models.[^23]

### 2.9 Connection to our recommendations for industry-wide safety

Our [recommendations for industry-wide safety](https://anthropic.com/responsible-scaling-policy/rsp-v3-0) include the following:

<table><tbody>
<tr><th>Capability or usage threshold</th><th>Mitigations (ambitious industry-wide recommendations)</th></tr>
<tr><td><b>High-stakes sabotage opportunities.</b><br>AI systems that are highly relied on and have extensive access to sensitive assets as well as moderate capacity for autonomous, goal-directed operation and subterfuge—such that it is plausible these AI systems could (if directed toward this goal, either deliberately or inadvertently) carry out sabotage leading to irreversibly and substantially higher odds of a later global catastrophe.<br><br>In the near term, this possibility will likely be most applicable to AI systems that are extensively used within major AI companies, with the opportunity to manipulate how their successor systems are trained and deployed as well as the evidence used to assess their safety. Down the line, this possibility may come to apply to AI systems deployed within government and other high-stakes settings.</td><td>A frontier developer should make a strong argument that AI systems will not carry out sabotage leading to irreversibly and substantially higher odds of a later global catastrophe.<br><br>This case may initially be relatively simple and rely heavily on capability limitations, if it is first required when the risk is merely plausible.<br><br>As risk becomes harder to rule out, this case will likely include some combination of:<br><br><ul><li>Internal compartmentalization, restriction, and code review to prevent excessive sabotage opportunities for AI models.</li><li>Capability assessments demonstrating that AI models lack the ability to carry out irreversible (which would generally mean unnoticed) sabotage.</li><li>Monitoring and/or restricting AI behavior and usage internally.</li><li>Evidence that AI models lack the propensity to deceive, manipulate, or sabotage users.</li></ul></td></tr>
</tbody></table>

<!-- p.58 -->

We believe, in light of the above analysis, that:

- Some of our models **do** meet the left column’s threshold: they “write large amounts of critical code and/or are otherwise in a position where they are highly relied on and have extensive access to sensitive assets, as well as moderate capacity for autonomous, goal-directed operation.”
- We currently **do** meet the right column’s criterion: we have, above, made a sufficiently strong argument that our AI systems will not carry out sabotage leading to irreversibly and substantially higher odds of a later global catastrophe.
[^17]: We do not believe that small-scale use of new models before an assessment is complete would seriously undermine the main conclusions of this risk report, as long as that use consistently pairs any real-world-impacting affordances with meaningful oversight or monitoring.

[^18]: As small amounts of finetuning can significantly impact alignment behavior, we expect this criteria to apply to nearly all new models, with the exception of very small “patch” finetuning runs on top of a previously evaluated model that use less than 5% the finetuning compute of that model *and* for which we have good reason to expect no substantial changes in the behaviors of interest.

[^19]: For example, in an instance where a new model is finetuned based on the Claude Opus 4.6 base model using similar mechanisms at a similar scale, a lightweight audit might consist of just the automated-auditing, training-data review, and SHADE-Arena assessments from the [Claude Opus 4.6 System Card](http://anthropic.com/claude-opus-4-6-system-card).

[^20]: This would likely provoke an investigation into the possibility of intentional sandbagging. If no mundane alternative explanation is found, that could provoke a revision to this analysis, with the extensiveness of the revision varying with the expected capabilities and the size of the observed gap relative to that expectation.

[^21]: We have also previously conducted a similar assessment on this model, with findings similar to those reported below.

[^22]: Some content redacted here for intellectual property protection.

[^23]: Some content redacted here for intellectual property protection.

