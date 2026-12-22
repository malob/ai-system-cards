<!-- source: source.pdf pages 003-004 -->

<!-- p.3 -->

## 1 Introduction

This report is an update to our [August 2026 Risk Report](https://anthropic.com/aug-2026-risk-report) in which we discuss the risk implications of a recently developed internal model (“Model 7”) that crosses our [Responsible Scaling Policy’s](https://cdn.sanity.io/files/4zrzovbb/website/0bacdc8440ea96e62a8766d99ebe1d4eea6d5f3a.pdf) (RSP) threshold[^1] for “Automated R&D in key domains.”

This does *not* mean that we believe our models are capable of *fully automating* AI R&D—in fact, we believe this is not the case. However, as complements to humans, they are capable of *accelerating* progress significantly. We expect that the continuation of this trend would likely lead to even greater acceleration, which could greatly increase risk absent deliberate pacing of the rate of AI progress.

**In our August Risk Report, we said that catastrophic risks from this threat model were low. We now think the best way to describe these catastrophic risks is as “uncertain.”** Security is a central reason. As we said in August, it is very hard to have much assurance that any frontier model developer could stop highly sophisticated threat actors from stealing model weights or other key assets, or otherwise accessing frontier models, and using them to drive further acceleration. We have substantially improved our weight security for our strongest models and are resourcing several further security improvements (as discussed in [Section 3.2.6](#326-strengthening-security)), but keeping out the most capable threat actors is inherently extremely difficult and unlikely to be feasible for any frontier AI developer as of today. When combined with the strong capabilities of our best models (we now find it difficult to make confident statements about their limitations), we overall feel that we should not call risks “low,” although calling risk “high” or even “medium” would be an overstatement. Our overall posture is one of uncertainty.

In light of this, we have:

- Delayed our next major pretraining run by at least six weeks, primarily to improve model weight security and to make progress on alignment (smaller-scale AI R&D, sub-frontier or experimental training runs, and post-training of existing base models continue).
- Adopted an experimental 14-day wait before using new frontier models for capabilities research. This was not in effect for the models in this report and may be revised.
- <!-- p.4 -->Begun writing internal risk assessments, starting before the RL run and internal deployment of Model 7. For future frontier models, these will expand to include risk assessments before pretraining and external deployment, too. Our Responsible Scaling Officer’s approval is required before each substantially more powerful training run or deployment.
- Strengthened our monitoring and controls for internal deployment (though important gaps in our monitoring remain).
- Begun conducting a broader set of evaluations of the robustness of our security and alignment to reduce uncertainty about risks going forward.

Many of these mitigations are discussed in [Section 3.2](#32-current-and-forthcoming-risk-mitigations) of this report and the recent essay [We Must Pace the Frontier, Part 2](https://darioamodei.com/post/we-must-pace-the-frontier-part-2), but we do not consider them a final response. Our goal is to reduce these risks to the point where a future update can make a strong case that they are low, and we are considering what further action this may require.

In this report, we:

- Present some evidence informing our conclusion that we have crossed the automated R&D threshold, although much of our evidence for this conclusion is redacted to protect sensitive details of our research and because it could help others, including threat actors, further accelerate the pace of AI development.
- Describe our uncertain assessment of the risks from possession and internal deployment of this model with regard to R&D in other domains, although, again, we are withholding many details of our reasoning so as not to increase such risks further. Unlike analysis of risks from misaligned AI, public analysis of how threat actors might use our systems for military or otherwise geopolitically destabilizing purposes will very often not be in the public interest, as it may serve as an advertisement and guide for such threat actors to cause harm.
- Discuss the heightened risk mitigations and caution we’ve begun implementing.
- Provide an update on the [Frontier Safety Roadmap](https://www.anthropic.com/responsible-scaling-policy/roadmap) goals we set out to achieve for this RSP threshold. We have completed four of the five goals, but have not completed the alignment subgoal of our “eyes on everything” goal.
- Discuss our posture with respect to the recommendations for industry-wide safety from our RSP. We do not yet meet these recommendations. They are goals for the ecosystem as a whole, and reaching them will take shared standards for stronger mitigations and government action.
- In an appendix, discuss how this report and the crossing of this threshold fit into our Responsible Scaling Policy.
[^1]: Our RSP says that this threshold triggers when we “observe or expect” a specified degree of AI-accelerated progress in model capabilities. We made a determination that we had triggered this threshold well before the deployment of this internal model, in light of our future expectations for such progress, rather than our observations of models at the time. We now believe this model crosses the threshold, without reliance on future expectations.

