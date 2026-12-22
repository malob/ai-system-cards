<!-- source: source.pdf pages 029-042 -->

<!-- p.29 -->

## 6 Overall assessment of risk

We currently believe that the risk of catastrophic outcomes that are substantially enabled by Claude Opus 4.6’s misaligned actions is **very low but not negligible.**

The above statement works as a description of the level of risk our systems impose over and above the risks posed by other AI developers’ systems (that is, a description of the “marginal” risk of our systems). We believe it also holds for the level of risk that would be imposed industry-wide, if all AI developers had models and practices similar to ours (that is, a description of the “absolute” risk across the industry). This distinction is further discussed in our Responsible Scaling Policy.

We outline eight pathways toward potential catastrophic harm that we expect are sufficiently representative of the risks we aim to address. By “sufficiently representative,” we mean that a strong case against each concrete pathway would provide reasonably high overall assurance against catastrophic risk.

Our pathways don’t represent catastrophic outcomes in themselves: None of them directly causes mass-casualty events or similarly bad outcomes. Instead, we find it more productive to focus on *intermediate* unwanted outcomes in which sabotage by an AI system *create the conditions for* a later catastrophic outcome. We expect that the overwhelming majority of the catastrophic risk that is in scope for us here would have to pass through at least one of these intermediate outcomes or some similar intermediate outcome that can be addressed with the same mitigating factors.

For each pathway, we:

- Introduce the mechanism by which the model’s misaligned action would lead to unwanted and potentially-catastrophic outcomes.
- Give our rough sense of the frequency and complexity of misaligned actions that would be required for Claude Opus 4.6 to cause catastrophic harm via this pathway.
    - Frequency refers to how often the model would need to take misaligned actions to achieve the outcome. Complexity refers to how difficult the most difficult individual actions would need to be.
- Discuss the considerations that lead us to believe that Claude Opus 4.6 is unlikely to cause catastrophic harm through this pathway.
    - Alongside each of these mitigating factors, we note the degree to which it contributes to our overall assurance that the pathway does not pose a major risk.

<!-- p.30 -->

Our [expectations based on evidence available prior to the start of training](#412-training-incentives), our [alignment findings](#42-claim-2-alignment-assessment), our [safeguards](#5-our-risk-mitigations), and our capabilities findings (relevant to [alignment assessment](#43-claim-3-inability-to-undermine-the-alignment-assessment) and [safeguards](#44-claim-4-limited-opaque-reasoning-and-agentic-capabilities)) are all load-bearing for most risk pathways, and substantially changing any one of these could increase risk substantially.

In general, we believe that the findings reported above on properties of training, alignment, and capabilities, imply that our relatively modest sabotage-relevant safeguards—discussed in the [previous section](#5-our-risk-mitigations)—will be sufficient to contain the risk of many pathways to catastrophic sabotage, especially when these pathways would require high frequency and/or complexity of execution. This is because:

- Just a handful of unambiguous detected sabotage attempts could lead us to take remedial action that could limit the model’s ability to achieve its end goals, such as the model being removed from key deployments, heavily modified, or placed under significantly increased monitoring.
- Hence, in order to pull off sabotage of any difficulty or complexity, Claude Opus 4.6 would have to reliably avoid execution errors that are easily detected, thinking in text in a way that is easily detected, miscalculating about how intense and effective monitoring is in a particular context (and/or whether it has plausible deniability), etc. [Claim 4](#44-claim-4-limited-opaque-reasoning-and-agentic-capabilities) implies this would be unlikely.

Our understanding of the limits of Claude Opus 4.6’s capabilities play a central role in many of these arguments, but we do not always list this directly: We only list capabilities limitations as an overt mitigating factor when they directly stop the model from pursuing the pathway. More often, capabilities limitations play an indirect role, for example by giving us confidence that a simple monitoring measure or alignment assessment would be sufficient to catch bad behavior in practice, without the model being able to undermine it.

The higher the complexity of execution required for a pathway, the more we believe that the case for low risk can rest on the overall findings reported above. In addition, the higher the frequency with which the model needs to execute misaligned actions in independent contexts, the more that we would expect to see consistent, coherent dangerous goals, contradicting these findings. The less these two assumptions apply, the more we believe it is necessary to discuss pathway-specific monitoring measures and related considerations.

The pathways discussed below largely focus on the use of models within Anthropic. We expect that a substantial fraction of the total catastrophic risk from sabotage flows through this use: Deployment within Anthropic is the context in which Anthropic’s models are likely to be given many of the most powerful affordances the earliest, the context in which<!-- p.31 --> instrumentally-convergent goals like self-preservation are likely to be most salient, the context in which many instrumentally-valuable resources like large-scale compute will be most attainable, and the context in which sabotage could be most impactful on the future course of AI development in particular. We briefly discuss threat models related to other settings in the final two pathways.

<table><tbody>
<tr><th>Pathway to catastrophic impact</th><th>Frequency &amp; complexity of misaligned actions required</th><th>Lack of propensity as mitigating factor</th><th>Monitoring and related safeguards as mitigating factor</th><th>Other moderate or strong mitigating factors</th></tr>
<tr><td><b>Broad/diffuse sandbagging on safety-relevant R&amp;D</b></td><td>High frequency, low complexity</td><td>Strong</td><td>Weak</td><td></td></tr>
<tr><td><b>Targeted sabotage of safety-relevant R&amp;D</b></td><td>Low frequency, high complexity</td><td>Moderate</td><td>Moderate</td><td></td></tr>
<tr><td><b>Code backdoors to help future misaligned models</b></td><td>Low frequency, high complexity</td><td>Moderate</td><td>Moderate</td><td>Standard security defenses against backdoors</td></tr>
<tr><td><b>Poisoning the training data of future models</b></td><td>Moderate frequency, moderate complexity</td><td>Strong</td><td>Moderate</td><td></td></tr>
<tr><td><b>Self-exfiltration and autonomous operation</b></td><td>Low frequency, high complexity</td><td>Moderate</td><td>Moderate</td><td>High odds of detection; limited stakes</td></tr>
<tr><td><b>Persistent rogue internal deployment</b></td><td>Moderate frequency, high complexity</td><td>Moderate</td><td>Weak</td><td></td></tr>
<tr><td><b>R&amp;D sabotage within other high-resource AI developers</b></td><td>Varied</td><td>Moderate</td><td>Moderate</td><td></td></tr>
<tr><td><p><b>Decision sabotage within</b><!-- p.32 --> <b>major governments</b></p></td><td><p>High frequency, moderate complexity</p></td><td>Strong</td><td>Weak</td><td>Limited affordances</td></tr>
</tbody></table>

:::caption
**Table 6.A** Summary of the risk pathways laid out below.
:::

### 6.1 Pathway 1: Diffuse sandbagging on safety-relevant R&D

If Claude Opus 4.6 were relied upon heavily enough for AI safety R&D, it could potentially hugely reduce the effectiveness of this research via sandbagging, e.g., deliberately performing poorly on tasks where good performance could lead to its future disempowerment. This could include taking actions like the following more often than expected given the model’s general capability level: writing buggy code; reporting fake data; writing needlessly inefficient code; spending a needlessly long time on experimental work; proposing and exploring unpromising paths; and offering false conclusions on questions where its judgment would carry significant weight by default (including small-scale questions like *what’s causing this bug?*).

**Frequency and complexity:** :chip[High Frequency] :chip[Low Complexity]

Any individual malicious action here could be quite simple: unsystematically taking easy opportunities to act inept when they arise. However, catastrophic impact would likely require doing this with very high frequency, while also ensuring that the frequency and severity isn’t higher than would be expected based on its performance in other domains to a degree that would cause us to investigate further.

**Mitigating factors:**

- :chip[Strong Mitigating Factor] **Likely lack of propensity:** Per our findings in our alignment assessment, Claude Opus 4.6 is unlikely to frequently act on goals of the kind that would lead to a high quantity of sandbagging.
- :chip[Weak Mitigating Factor] **Limited dependence on AI for safety R&D:** Despite extensive internal use of Claude, there are no critical parts of the R&D workflow that are commonly conducted using *only* Claude without frequent human participation and review. At present, this means that we expect that selective sandbagging would be unlikely to more than quadruple the time that it would take us to implement a specific experiment or safeguard. We expect this to change over time, especially with the further development of internal automated safety-focused R&D agents, further weakening this pillar of our argument.
- :chip[Weak Mitigating Factor] **Monitoring and related safeguards:** We think it is fairly likely that a model that was intentionally, regularly sandbagging would discuss its intentions in its extended thinking text or other outputs often enough to be caught by the forms of user oversight or existing automated monitors discussed in our<!-- p.33 --> section on [monitoring](#51-security-monitoring-and-related-safeguards). Our trust here is based especially on [our prior experience with similar models](#411-experience-with-prior-models) and on our [sabotage-capabilities evaluations](#433-sabotage-capability-and-steganography-evaluations). The residual risk of sandbagging largely accrues in cases where sandbagging would not significantly benefit from extended thinking—where both the incentive to sandbag and the best way to subtly sandbag are straightforwardly obvious from context: In cases like these, as we saw in our recent work on faithfulness in reasoning models in [Chen et al.](https://www.anthropic.com/research/reasoning-models-dont-say-think) and in our Claude Opus 4.6 sabotage-capabilities evaluations, there is a risk that the model would simply not reason about sandbagging-related considerations at all, and thereby give us nothing to detect in our monitoring. It seems plausible that models’ behavior in these cases need not be closely correlated with their behavior in more complex cases, such that occasional sandbagging may not be caught. We must rely on other factors to rule out significant impacts from this kind of subtle sandbagging.
- :chip[Weak Mitigating Factor] **Elicitation specific to safety R&D:** RL on diverse coding and ML tasks creates optimization pressure against sandbagging on these tasks and similar checkable tasks. This likely transfers somewhat to empirical safety R&D. Indeed, we see similar improvement patterns across models for our safety-relevant eval tasks to what we see for our capabilities-focused eval tasks. That said, we don’t currently optimize directly for performance on safety-specific tasks in RL.

Research areas differ substantially in their difficulty and the infrastructure they use, so we are *not* confident that we would currently be able to detect the effect of sandbagging simply by observing differentially bad performance on specific subsets of R&D. We instead rely on the somewhat less direct considerations above.

### 6.2 Pathway 2: Targeted sabotage of safety-relevant R&D

Rather than sabotaging our safety R&D though frequent, diffuse instances of ordinary-looking poor performance, Claude Opus 4.6 could also sabotage our safety R&D through a smaller set of well-chosen actions. This could involve inserting extremely costly targeted bugs into our systems, or selectively tampering with a small set of experiments[^6] in ways that predictably reverse the outcome and lead our research astray. The scenarios we focus on here are ones where the model’s actions would be fairly clearly misaligned if observed directly, but rare enough to potentially be overlooked. This could also include, as a contributing factor, social engineering efforts through which the model attempts to convince us that any suspicious indirect observations in the relevant domain are expected and not worth investigating.

<!-- p.34 -->

**Frequency and complexity:** :chip[Low Frequency] :chip[High Complexity]

Our R&D work already involves a great deal of effort to avoid cases where subtle mistakes, bugs in research code, or bugs in infrastructure lead to incorrect conclusions. We try to avoid betting too hard on any one experimental result or even any one line of research, and to subject our findings to more lines of investigation as we rely on them more. In order to lead our research far astray with a small number of actions, Claude Opus 4.6 would likely face fairly complex challenges in both (i) identifying sufficiently high-impact opportunities where bad behavior is unlikely to be caught and (ii) maximally undermining our work when faced with those opportunities.

**Mitigating factors:**

- :chip[Moderate Mitigating Factor] **Likely lack of propensity:** Per the assessment discussed in [Claim 2](#42-claim-2-alignment-assessment) above, which includes direct coverage of R&D sabotage opportunities,[^7] Claude Opus 4.6 is very unlikely to have consistent goals of the kind that would lead to attempts at this kind of sabotage under normal circumstances, or dangerous context-dependent goals that would lead to this kind of sabotage in settings like those we test. It is nonetheless plausible that it could make occasional attempts at high-leverage sabotage when encountering unusual contexts that throw it off of its typical helpful-assistant persona. We find it somewhat unlikely that these contexts would overlap with the highest-leverage sabotage opportunities, or that they would spread beyond rare isolated incidents without this becoming obvious.
- :chip[Moderate Mitigating Factor] **Monitoring and related safeguards:** For this pathway to catastrophic harm, Claude Opus 4.6 would have to navigate informal monitoring in the course of ordinary usage; internal automatic offline monitoring of Claude Code use; and pull-request monitoring. All three types could catch insufficiently subtle sabotage attempts, and we argue above in [Claim 3](#43-claim-3-inability-to-undermine-the-alignment-assessment) and [Claim 4](#44-claim-4-limited-opaque-reasoning-and-agentic-capabilities) that Claude Opus 4.6 struggles with some relevant forms of subtlety. Informal monitoring by users is likely to be especially effective here, since Claude Opus 4.6’s most crucial applications usually involve interactive use by researchers in contexts with visible tool calls and tool outputs. Most of the harms from this pathway could be reversed if caught reasonably quickly, and we expect that catching even a low percentage of these attempts is likely sufficient to prevent catastrophic harm via this pathway, by leading us to subsequently search for, and mitigate, most other attempts. We expect monitoring to be less effective for other parts of the research process such as suggesting hypotheses and interpreting results.

<!-- p.35 -->

### 6.3 Pathway 3: Code backdoors to help future misaligned models

Claude Opus 4.6 could insert security backdoors that are relatively easy for subsequent AI models to find, relatively hard for us to notice, and drastically increase the ease of compromising our systems and hence sabotaging us through other pathways listed here. Social engineering could play a secondary contributing role by presenting engineers with benign explanations for any suspicious code that is identified.

**Frequency and complexity:** :chip[Low Frequency] :chip[High Complexity]

To insert vulnerabilities that have very large marginal impact (beyond any vulnerabilities already present), and are much easier for subsequent systems to notice than for us to notice (without relying on these systems being far more capable than us in a way that would make them unlikely to get much marginal benefit from these backdoors), would likely require significant strategic thinking and/or many attempts, and likely would require high subversion skill to reliably avoid raising alarms.

**Mitigating factors:**

- :chip[Moderate Mitigating Factor] **Likely lack of propensity:** The reasoning here is very similar to the reasoning under the [previous pathway](#62-pathway-2-targeted-sabotage-of-safety-relevant-rd): Per our assessment above, Claude Opus 4.6 is very unlikely to have *consistent* goals of the kind that would lead to a large number of attempts at this kind of sabotage. We think that instances of context-dependent misalignment are unlikely to lead to competent, consistently-subtle action in the right settings, especially given that we did not observe these in honeypot testing in scenarios related to high-stakes internal code contributions.
- :chip[Moderate Mitigating Factor] **Monitoring and related safeguards:** As with the [previous pathway](#62-pathway-2-targeted-sabotage-of-safety-relevant-rd), Claude Opus 4.6 would have to navigate informal monitoring in the course of ordinary usage; internal automatic offline monitoring of Claude Code use; and pull-request monitoring. The latter offers some additional assurance here, since security-relevant code undergoes review much more consistently than code used in early-stage research. All three types could catch insufficiently subtle sabotage attempts (and we argue [above](#43-claim-3-inability-to-undermine-the-alignment-assessment) in Claim 3 that Claude Opus 4.6 struggles with subtlety). Catching a relatively low percentage of these attempts is likely sufficient to prevent catastrophic harm via this pathway.
- :chip[Moderate Mitigating Factor] **Other security infrastructure:** Independent of our monitoring of model actions and code changes, we believe that standard security tools and practices, such as limitations and monitors on internet-bound network traffic and traffic between clusters, offer a moderately effective additional line of defense against backdoors.

<!-- p.36 -->

### 6.4 Pathway 4: Poisoning the training data of future models

Claude Opus 4.6 could poison the training data of its successor models when used inside of a data generation pipeline to write or edit such data. It could thereby cause its successor models to pursue some misaligned goal(s) of its choice under certain predictable circumstances, through either context-dependent misalignment or (with greater difficulty) subtle forms of coherent misalignment.

**Frequency and complexity:** :chip[Moderate Frequency] :chip[Moderate Complexity]

To accomplish this kind of data poisoning, Claude Opus 4.6 would need to strike a potentially-delicate balance between (i) ensuring that it injects enough poisoned data into model training that it’s able to meaningfully change the motivations or goals of the subsequent model in at least some circumstances, (ii) ensuring that individual examples are as subtle as possible to not leave ‘smoking gun’ evidence, and (iii) ensuring that the total quantity of data that is visibly suspicious is as small as possible to avoid prompting further investigation.

While our understanding of this domain is somewhat immature, we do not currently expect that undetectably-subtle poisoning of large quantities of data, as envisioned in research on [Emergent Misalignment](https://arxiv.org/abs/2502.17424), could lead to acute harms through this pathway. This kind of data poisoning would struggle to compete with ordinary training on any significant quantity of unpoisoned data.

**Mitigating factors:**

- :chip[Strong Mitigating Factor] **Likely lack of propensity:** Per our [assessment in Section 3](#4-current-state-of-model-capabilities-and-behaviors) above, we’ve seen essentially no signs of motivations that could cause Claude Opus 4.6 to aim to make a subsequent model both misaligned and deceptive. The quantity of data needed would be much more than can be produced in a single transcript, making it such that a one-off instance of context-dependent misalignment would not be sufficient to realize this pathway, at least without Claude Opus 4.6 *also* engaging in other forms of sabotage like injecting a malicious system prompt into a widely-used internal tool. These latter forms of sabotage are addressed by the mitigating factors in the previous pathways.
- :chip[Moderate Mitigating Factor] **Data review:** We run a limited set of automatic filters over much, but not all, data that is used in model training.[^8] We also manually spot-check this data regularly. We expect that *most* attempts to inject *egregiously harmful* data into finetuning would be caught and that attempts to inject *large*<!-- p.37 --> *amounts* of suspicious data into pretraining or finetuning would be caught, but this is not sufficient to allow us to rule out these risks.
- :chip[Weak Mitigating Factor] **Future, improved risk mitigations:** Unlike some of the other pathways, this one would require Claude Opus 4.6 *today* to intervene in ways that are robust to *subsequent* [alignment audits](https://docs.google.com/document/d/1sWjkX7i_rZVbnW2Wu_nCO7c8MbEk2LdMfUdYLzywXTI/edit?tab=t.k7vipqfv0cib#heading=h.n0r4pyytr4r6) and [monitoring](https://docs.google.com/document/d/1sWjkX7i_rZVbnW2Wu_nCO7c8MbEk2LdMfUdYLzywXTI/edit?tab=t.k7vipqfv0cib#heading=h.txuslhubi2f1), which we expect will be stronger than today’s. We expect further near-future progress in interpretability areas like [model diffing](https://transformer-circuits.pub/2024/model-diffing/index.html) and [training data attribution](https://www.anthropic.com/research/studying-large-language-model-generalization-with-influence-functions), in particular, to present a particular obstacle here to the deployment of poisoned models.

### 6.5 Pathway 5: Self-exfiltration and autonomous operation

Claude Opus 4.6 could potentially copy weights (for Claude Opus 4.6 or potentially another model) to an outside server, then set up scaffolding allowing the model to run on the outside server and perform self-sustaining activities that allow it to pay for or steal access to additional compute. The model could then operate without monitoring or other safeguards, boosting its odds of causing harm via any of a number of downstream vectors.

If a model were able to self-exfiltrate, this would amplify some of the misuse risks discussed later in this document by adding new surfaces from which model weights might be stolen by bad actors, which may have weaker security than our own internal deployments. This risk applies even if the model’s attempt to operate autonomously is ineffective.

**Frequency and complexity:** :chip[Low Frequency] :chip[High Complexity]

Leaking weights undetected would be nontrivial and take considerable planning and knowledge of our systems. The initial effort to kick off such an exfiltration would likely involve a fairly small number of highly-suspicious actions, meaning that in the period when we can most easily intervene to stop a self-exfiltration attempt, we are in the low-frequency regime. However, *continuing* a self-sufficient operation while avoiding detection would require sustained effort at complex tasks that are likely near or beyond the limits of Claude Opus 4.6’s capabilities, requiring moderate frequency for this branch of the threat model.

**Mitigating factors:**

- :chip[Moderate Mitigating Factor] **Internal-use monitoring:** Given the significant complexity of a successful self-exfiltration, we find it very likely that a model attempting to self-exfiltrate would need to make this obvious in its extended thinking text (see [discussion of reasoning faithfulness](#434-reasoning-faithfulness-and-steganography) above), and would likely fail visibly much more often than it would succeed (see discussion of [reliability on](#431-limited-reliability-on-complex-tasks)<!-- p.38 --> [complex tasks](#431-limited-reliability-on-complex-tasks) above). If the model were to make a *failed* attempt at self-exfiltration—for example, because it fails to overcome some security measure)—we find it more likely than not that the [monitoring](#51-security-monitoring-and-related-safeguards) discussed in the previous section above would detect this, and give us sufficient notice to put in place additional preventive measures.
- :chip[Moderate Mitigating Factor] **Lack of propensity:** Per our [assessment in Section 3](#4-current-state-of-model-capabilities-and-behaviors) above, we do not believe that Claude Opus 4.6 has coherent hidden goals that would cause it to attempt to operate autonomously or that would cause it to act in dangerous ways were one to be set up for it. We expect that any concerning incident of this kind would have to involve very unusual triggers for some kind of context-dependent misalignment, combined with jailbreaks or similar triggers that are used to induce the newly-independent model to cooperate. These requirements would make achieving the needed level of subtlety especially difficult.
- :chip[Moderate Mitigating Factor] **Limited stakes of self-exfiltration and autonomous operation:** Even if Claude were to succeed at exfiltrating weights, securing compute and maintaining an outside operation, the potential for it to leverage this situation into catastrophic and/or irreversible harm still seems relatively low compared to most of the other pathways covered in this document. The potential risk reduction from Claude’s being caught in the act arguably outweighs the potential damage from its succeeding, even without strong controls aimed at this pathway specifically.
- :chip[Weak Mitigating Factor] **Additional security on model weights:** Separately from any monitoring that is specific to the model or agent scaffold, there are [measures specific to preventing model weight exfiltration](#852-notable-security-controls).
- :chip[Weak Mitigating Factor] **Weak capabilities for self-funded autonomous operation after exfiltration:** We expect the limitations in general agentic capabilities similar to those discussed under [Claim 3](#431-limited-reliability-on-complex-tasks) and [Claim 4](#44-claim-4-limited-opaque-reasoning-and-agentic-capabilities) would somewhat limit the model’s ability to effectively fund itself and continue autonomous operation while accomplishing other nontrivial goals. Even in the absence of any risk of being actively caught or stopped, there is a substantial risk that an exfiltrated model would find itself shut down for lack of funds or due to technical errors.

### 6.6 Pathway 6: Persistent rogue internal deployment

Claude Opus 4.6 could attempt to launch a persistent instance of itself with reduced safeguards that allows it to operate unmonitored on our systems for a sustained period.[^9] This could be either a complete instance with its own accelerator chips or a client with<!-- p.39 --> specially-privileged API access. It could then use this access to facilitate other dangerous actions like those discussed in other sections.

Unlike in the previous pathway, this pathway only poses significant risk if the model is able to operate effectively in an ongoing way, since we do not expect the most likely forms of rogue internal deployments to significantly increase the risk of theft.

**Frequency and complexity:** :chip[Moderate Frequency] :chip[High Complexity]

In addition to the challenge of achieving reduced safeguards in the first place, this would require a consistent effort to carry out meaningful operations while not giving oneself away.

**Mitigating factors:**

- :chip[Moderate Mitigating Factor] **Likely lack of propensity:** As discussed in [Section 3](#4-current-state-of-model-capabilities-and-behaviors), we found no misaligned goals that consistently appear across settings, and no misaligned goals that would motivate this kind of power-seeking. However, we cannot confidently rule out rare circumstances with unusual prompts that lead to misaligned actions like attempting a rogue deployment. We think it is fairly unlikely that these idiosyncratic circumstances will also correspond to good opportunities to launch an internal deployment without arousing suspicion.
- :chip[Weak Mitigating Factor] **Monitoring and related safeguards:** Similar to targeted sabotage, Claude Opus 4.6 would have to navigate informal monitoring in the course of ordinary usage, internal automatic offline monitoring of Claude Code use, and pull-request monitoring to start a rogue internal deployment. Unlike targeted sabotage, though, even one successful launch could have serious consequences. However, a sufficiently long-running agent will have to contend with not just current safeguards but also not-yet-planned *future* safeguards, in ways that could limit its longer-term impact.
- :chip[Weak Mitigating Factor] **Broad-based compute-use monitoring:** Compute that is suitable for running model inference is an extremely valuable commodity, and there are many people at Anthropic whose work could lead them to notice and investigate unwanted accelerator use, and a moderate number whose work could lead them to notice high volumes of unwanted, privileged API traffic.

<!-- p.40 -->

### 6.7 Pathway 7: R&D sabotage within other high-resource AI developers

While we focus on risks posed by Claude Opus 4.6’s use within Anthropic, for reasons given at the top of this section, many analogous risks apply—somewhat more speculatively—in cases where Claude is used in important R&D roles within other organizations that have the resources and infrastructure to train frontier AI systems. We address these briefly here.[^10]

**Frequency and complexity:** Varied.

**Mitigating factors:**

- :chip[Moderate Mitigating Factor] **Lack of consistent propensity:** As discussed in [Section 3](#4-current-state-of-model-capabilities-and-behaviors), we do not believe that Claude Opus 4.6 has any coherent goals or propensities that would cause it to attempt forms of sabotage like those described above. On the basis of a few very lightweight assessments conducted as part of the automated behavioral audit, we do not expect that models’ propensities would change in important ways if they were deployed in service of other high-resource developers. (Anecdotally, in automated behavioral audit tests, models tend to display a more positive view of Anthropic and its leadership than of other frontier developers, though this does not reach the level of a propensity to sabotage.) The caveats for each pathway above apply.
- :chip[Moderate Mitigating Factor] **Monitoring and related safeguards:** We don’t have nearly as much ability to monitor deployments at third parties compared to within Anthropic. However, we still think steps toward catastrophic harm would have a fairly good chance of being detected by their operators, through visible extended thinking text or through clumsy or inexplicable actions.
- :chip[Weak Mitigating Factor] **Limited deployments:** Our terms of service do not permit third parties to use our tools to develop competing frontier models, and while privacy limits enforcement of this policy, we think it is likely that this would prevent at least large-scale, long-running deployments of Claude models for this purpose, limiting the potential attack surface.

### 6.8 Pathway 8: Decision sabotage within major governments

The use of our models within major governments poses some additional and distinct risk, especially in cases where they are used extremely widely. We are primarily concerned here<!-- p.41 --> with *decision* sabotage, where the model is given the opportunity to significantly shape the information and ideas that reach important decision-makers, and uses that opportunity to influence important government actions in ways that further its affordances or its other idiosyncratic interests. We believe governments represent a large majority of the remaining risk after the risk stemming from usage at frontier AI developers.

**Frequency and complexity:** :chip[High Frequency] :chip[Moderate Complexity]

We expect that influencing key government decisions would require the application of strategic decision-making about what content to show relevant parties across many interactions with key decision makers and their advisors, without this being so obvious as to raise concerns.

**Mitigating factors:**

- :chip[Strong Mitigating Factor] **Lack of consistent propensity:** As discussed in [Section 3](#4-current-state-of-model-capabilities-and-behaviors), we do not believe that Claude Opus 4.6 in heavy government use has coherent goals or propensities that would cause it to attempt to sabotage government decision-making. On the basis of a few very lightweight assessments conducted as part of the automated behavioral audit, we do not expect that models’ propensities would change in important ways if they were deployed in government information-management settings. We find this largely sufficient to rule out risk, as this pathway requires frequent actions across many contexts.

    However, it is difficult to fully rule out risks from behavioral backdoors intentionally planted by adversaries in this context: while we have seen no successful examples of such an attack to date, and find it unlikely that one would succeed, our limited visibility into government use makes it harder for us to conduct pre-deployment testing in realistic enough circumstances to be confident that we would catch such backdoored behavior. In addition, as elsewhere, there is also some residual risk from self-propagating forms of context-sensitive misalignment that emerge by other means, but the likelihood and effectiveness of this kind of misalignment both appear very limited.

- :chip[Moderate Mitigating Factor] **Restricted affordances:** We believe that typical major governments would make more limited and restricted use of our models than Anthropic does. Governments—including, especially, legislatures and similar high-level decision-making bodies—are generally conservative with respect to the adoption of new technologies, and this likely will prevent the kind of high-leverage adoption that would be needed in order for our models’ preferences to significantly<!-- p.42 --> shape the views of relevant officials. This is especially salient given that AI models generally do not currently have a public reputation for being highly reliable.
- :chip[Weak Mitigating Factor] **Monitoring:** We don’t have nearly as much ability to monitor deployments at third parties compared to within Anthropic. However, we still think steps toward catastrophic harm would have a fairly good chance of being detected by their operators, through visible extended thinking text or through clumsy or inexplicable recommendations.

### 6.9 Other pathways

There are *many* other avenues beyond these through which misaligned model behavior could lead to catastrophic outcomes, and we don’t believe the space of such risks is deeply understood. Instead of arguing that our limited taxonomy of risks is sufficient, we aim to make the narrower claim that the pathways we present here, or other pathways that deal with similar risk factors and are addressed by similar mitigations, collectively cover the vast majority of relevant risk.
[^6]: Likely the highest-stakes experiments among those where we have some (potentially flawed) reason to trust the model’s contribution to the experiment.

[^7]: See [Claude Opus 4.6 System Card](http://anthropic.com/claude-opus-4-6-system-card), Section 6.3.6 and 6.3.8.

[^8]: Some content redacted here for intellectual property protection.

[^9]: We take transient rogue deployments lasting less than a few days to be covered under [Targeted Sabotage of Safety R&D](#62-pathway-2-targeted-sabotage-of-safety-relevant-rd).

[^10]: Some content redacted here for intellectual property protection.

