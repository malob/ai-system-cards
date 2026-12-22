<!-- source: source.pdf pages 060-066 -->

<!-- p.60 -->

#### 5.6.1 Risk assessment for RL training

![](assets/figures/p060-1.png)

:::caption
**[Figure 5.6.1.A] Risk reviews and staged internal deployment of Model 7.** We assessed risks before RL training and again before deploying the model internally. Each later stage started only after another review, while earlier stages continued.
:::

Before starting RL for Model 7, we wrote a risk assessment for the RSO to review. It considered three questions: whether RL would produce misalignment that our evaluations failed to detect, whether the model would escape its sandbox during RL, and whether the model’s weights would be stolen. We do not describe the weight theft analysis here, because publishing such analysis could itself pose a security risk.

The risk assessment included four subclaims[^10] about alignment and control, each with a corresponding confidence level:

1. :chip[Confidence: High] Training run alignment risk factors have been identified and assessed, and we broadly feel that the picture is at least as favorable as it was for previous models (excluding monitorability and discontinuity concerns).
2. :chip[Confidence: Moderate] The model will not be substantially less monitorable than Model 4 (another internal model).
3. :chip[Confidence: Low] Capabilities will not be a huge jump compared with what we’re used to.
4. <!-- p.61 -->:chip[Confidence: Moderate] The model will be contained during training and evals. RL rollouts and evals cannot reach the internet or Anthropic systems outside their sandbox. If one does, monitoring would detect it, a human would respond within 1.5 hours, and the “kill switch” will stop the run.

The risk assessment also indicated that we expected this training run to improve on earlier ones in most respects relevant to alignment, for reasons including:

- We expected our RL environments to be of higher quality, because we had removed or fixed many that were broken or could be cheated.
- We expected our sourcing and filtering of supervised learning data to improve somewhat.
- We avoided some changes in RL that we believed might improve capabilities but could have posed more alignment risk.

The authors of the risk assessment generally agreed that conducting the proposed training process would likely pose risks comparable to those of previous models. However, they felt that more expansive internal deployments should involve further risk assessments (which we conducted, as described below).

#### 5.6.2 Risk assessment for staged internal deployments

**Risk assessment after RL and before internal deployment**

After RL was complete, we conducted another short alignment assessment to decide whether to proceed to the first stage of internal deployment. Subject-matter experts reviewed evidence in areas similar to those in the pre-RL risk assessment: continuity, behavior observed in training and alignment evaluations, monitorability evaluation results, sandbox penetration testing, and overall readiness of our safeguards and monitoring. Although some of the conclusions of this process are sensitive, high-level results included the following:

- The behavior observed in training and alignment evaluations was largely as described in [Section 5.2](#52-alignment-evaluations-for-model-7), except that we did not yet have any evidence from internal deployment.
- Sandbox penetration testing found one critical vulnerability. A fix was merged but not rolled out before deployment, as the team judged that the bug was unlikely to be found in the meantime and therefore should not block deployment. [Section 6.1.2.1](#6121-sandboxing-and-classifiers-in-training-and-evaluations) describes our sandboxing methods.
- The Safeguards team confirmed we were ready for internal deployment with respect to internet harms and sandbox escapes. However, our control mitigations were<!-- p.62 --> unlikely at that point to detect or block rogue internal deployments by high-permission agents, including on Stage 1 surfaces (defined below). Sections [5.7.2](#572-analysis-of-coverage-and-gaps) and [6.1.2.5](#6125-evaluation-of-sandboxing-and-monitoring-in-internal-deployments) describe these weaknesses.

Given this evidence, the RSO approved a plan to deploy Model 7 in multiple stages, described below.

**Deploying Model 7**

Our deployment of Model 7 took place in multiple stages, starting with the most secure and monitorable surfaces and moving toward higher-risk ones. Each stage lasted one or two days, and the RSO approved each further stage after a review of the findings from our monitoring of the model’s behavior so far. During the first two stages, we blocked certain high-risk actions, such as approving or deploying code.

Stage 1 included only our most secure and monitorable surfaces: our most-used internal agentic surface and our evaluation infrastructure, although both with limitations. The internal agentic surface is likely our most monitorable and heavily tested environment, and many of our monitoring tools were built specifically for it. Our evaluation infrastructure runs evaluations in hardened sandboxes without general internet access.

Stages 2 and 3 added additional surfaces. We based these additions on evidence derived from monitoring of Model 7’s behavior on each of the previous surfaces it had been deployed to.

After Stage 3, there was internal disagreement about whether to roll out Model 7 further. The RSO did not approve this, noting that we had not fully tested sandboxes against Model 7 for this next rollout and could not be certain that Model 7 would not attempt to escape its sandbox. Instead, the RSO set out four next steps: penetration-testing our sandboxes for the next rollout, finding a narrow security project on which to pilot Model 7, red-teaming a restricted version of [claude.ai](https://claude.ai), and writing a control improvement plan to close any gaps (chiefly those that could enable a rogue internal deployment; see Sections [5.7.2](#572-analysis-of-coverage-and-gaps) and [6.1.2.5](#6125-evaluation-of-sandboxing-and-monitoring-in-internal-deployments)).

The penetration test found sandbox vulnerabilities that would take time to patch. Our security team advised that these were unlikely to be exploited, so the RSO accepted the risk for two small, sandboxed pilots. We chose low-risk security projects so that we could start gaining experience with the model in an area where the benefit most justified the risk: improving our security.

We hardened our restricted claude.ai surface to the point that the security team judged it sufficiently low risk. This made it one of our most secure surfaces, and the best place to begin a wider deployment. We then also allowed Model 7 for security projects in our<!-- p.63 --> internal platform because the RSO judged that the security benefit outweighed the added misalignment risk.

We also worked on configuring highly restricted computing clusters for Model 7 before wide rollouts. Once we had those available, we made Model 7 available on most internal platforms and cloud-hosted Claude Code, and scheduled a review of the results of internal monitoring for four days later.

The review found continued cover-up behavior (see [Section 5.2.3](#523-observations-from-internal-use) for examples of this type of behavior). The RSO judged that we should therefore not expand the rollout further at that time, but that the behavior was not harmful enough to warrant rolling back the internal deployments. As of the publication of this update, we are still paused on further internal deployment, but may consider additional surfaces in the future, pending review. We continue to conduct internal reviews and make operational improvements as needed.

Some of METR’s work on control and monitorability through our embedded evaluation program was informative to us about potential risks from Model 7 and led to us holding a higher bar for some portions of the staged deployment process and delaying parts of the rollout.

### 5.7 Controls

#### 5.7.1 Description of our controls

Model 7 is deployed internally in agents with broad permissions, such as the ability to launch cluster jobs or create and modify training datasets. These deployments give models the opportunity to sabotage safety-critical work or to take hard-to-reverse actions, such as exfiltrating model weights. We attempt to mitigate these risks using the following controls:

- Offline monitoring systems, which cover most of this high-permission agentic usage. These are intended to flag potentially misaligned actions for human review. When the monitors detect actions that are much more misaligned than expected, we investigate further, try to limit any damage, and work to prevent similar actions in the future.
- Blocking controls, which include blocking monitors, some limits on agents’ permissions, and some security-based detection and response systems. These attempt to detect potentially irreversible harmful actions and prevent them from succeeding.

By volume, most of our agentic traffic (especially in RL training) comes from agents that lack broad permissions. For this low-permission traffic, we rely heavily on containment<!-- p.64 --> controls. Agents can only execute code within sandboxed environments, which are designed not to give them the opportunity to take catastrophic actions (such as sabotaging safety-critical work or exfiltrating model weights) unless the sandbox is breached. We try to protect against such breaches by red-teaming our sandboxes and by using forms of monitoring designed to block escape attempts before they fully succeed.

We describe these controls and our evaluations of them in more detail in [Section 6.1](#61-detailed-description-of-our-controls).

#### 5.7.2 Analysis of coverage and gaps

For risks from pathways other than rogue internal deployment, we believe that the controls described in the previous section ([Section 5.7.1](#571-description-of-our-controls)) provide some mitigation:

- For catastrophic actions that can be reverted if detected (such as attempts to poison the data used to train future models or to sabotage research and analysis informing safety-critical decision-making), we expect misaligned agents to be somewhat unstrategic, in part because we expect most misalignment to be context-dependent rather than pervasive, such that these agents would not reliably share their misaligned goals with other instances of the same model. We expect that misaligned agents would make many attempts rather than wait for the best opportunity, and that they would likely do much less to hide each attempt than a more strategic agent would, due to the covert capability limitations described in [Section 5.4](#54-covert-capabilities-and-monitorability). Therefore, we think it is somewhat likely that we would detect at least one attempt at a catastrophic action and raise the alarm. If agents were much more strategic and pervasively misaligned, we would be less likely to detect their attempts.
- For sandbagging of safety-critical work, we expect that mild sandbagging could go unnoticed, and that it would need to be severe to cause a catastrophe. At that level of severity, we think researchers would be somewhat likely to notice the poor AI assistance on safety-critical work. We expect they might either trace the problem to misalignment and address it directly, or they might train models to perform better on these tasks even if they could not attribute the poor performance to misalignment.
- For weight exfiltration, we expect that our security measures would be somewhat likely to detect and block a model’s attempt to exfiltrate model weights before it succeeded. This is lower confidence than we stated in our [August Risk Report](https://anthropic.com/aug-2026-risk-report), which said “our mitigations are likely to be effective against this pathway” (Section 2.15, Pathway 5, in the August Risk Report).

Other than rogue internal deployments, we do not expect there to be any meaningful pathways to catastrophe beyond the ones described above. We expect that attempts by<!-- p.65 --> Model 7 to start a rogue internal deployment are somewhat unlikely to result in catastrophe, because the model would have difficulty executing the other parts of such attempts (e.g., poisoning training data).

Our overall confidence that our controls would mitigate risk from context-dependent and pervasive misalignment is lower than it was in the August Risk Report, for the following reasons:

- Although we performed some monitor evaluations (see [Section 6.1.1.2](#6112-evaluations-of-updated-automated-offline-monitoring-pipelines)) and covert capabilities evaluations (see [Section 5.4](#54-covert-capabilities-and-monitorability)), we did not perform end-to-end evaluations of our automated offline monitoring pipeline, and we did not run adaptive red-teaming against our latest monitors. Such evaluations are still in progress. Additionally, as discussed in [Section 6.1](#61-detailed-description-of-our-controls), the differences between our evaluations and real attacks are probably larger than we estimated in the August Risk Report.
- Our offline monitoring would likely not detect diffuse research sabotage (such as sandbagging) and would not prevent a catastrophe the first time a model succeeded at an irreversible form of sabotage (such as self-exfiltration or a rogue internal deployment that tampers with the monitoring). This is because diffuse sabotage may require little complex reasoning (for example, occasionally adding bugs to code for safety research), so there may be little evidence in a model’s reasoning for our monitors to detect. Our ability to detect sandbagging via human monitoring has also become weaker since the August Risk Report, as the kinds of tasks human researchers give to AIs have become longer, more open-ended, and harder to check. We are investigating ways to detect this, including with interpretability-based techniques, but we are still in the early stages of this.
- Automated offline monitoring covers most, but not all, high-permission agentic usage. Coverage is highest for our most common agent scaffolds, whereas most other internal traffic is sampled at lower rates. Weaknesses in our offline monitoring are identifiable: when asked to guess, Model 7 was able to correctly identify some of the most important weaknesses. See more discussion, including ongoing work to address these weaknesses, in [Section 6.1.1.1](#6111-automated-offline-misalignment-monitoring-during-internal-deployment).
- Blocking controls have important weaknesses that limit their effectiveness against persistent attempts by a model to set up rogue internal deployments, and our offline monitoring has trouble detecting unsuccessful or partially successful attempts. We are actively working on improving these weaknesses (see [Section 6.1.2.5](#6125-evaluation-of-sandboxing-and-monitoring-in-internal-deployments)).
- Our controls could be somewhat less effective against misalignment caused by a human adversary poisoning the training data, if the adversary had enough access to identify weaknesses in our defenses and make the poisoned AIs exploit them. In this case, the poisoned data may contain detailed instructions about which actions to take and how to coordinate them. This could make a poisoned Model 7 more<!-- p.66 --> competent at bypassing controls than a model that is misaligned for other reasons. However, it is unclear how useful such detailed plans would be, since Model 7 would still need to adapt to circumstances the adversary did not anticipate.

Overall, we still believe that the capability limitations of Model 7 and our unsystematic forms of monitoring (such as dashboards that flag unusual compute usage and informal human review of model outputs) are somewhat likely to prevent catastrophic consequences from a rogue internal deployment, even if Model 7 were context-dependently misaligned. However, these factors are mostly independent of our misalignment monitoring measures. Even absent any monitoring, some catastrophic actions (such as sophisticated forms of sabotage of future models) are somewhat likely to fail simply because they are difficult and Model 7 is somewhat limited in its ability to perform complex, open-ended, fuzzy tasks.

For more detailed arguments and an analysis of how our controls, assumptions, and evaluation results fit together into an overall risk assessment, see the [August Risk Report](https://anthropic.com/aug-2026-risk-report).
[^10]: We include these subclaims approximately verbatim from our original internal risk assessment document in the interests of transparency; they use somewhat more informal language, are less clearly expository to a low-context reader, and incorporate model-generated text to a greater degree than our usual standards for public artifacts.

