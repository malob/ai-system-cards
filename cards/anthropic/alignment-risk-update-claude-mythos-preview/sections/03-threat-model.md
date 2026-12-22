<!-- source: source.pdf pages 006-007 -->

<!-- p.6 -->

## 3 Threat model

**The threat:** If AI models are heavily used by powerful organizations—for example, to write a large amount of critical code—they might take advantage of this access to adversely influence decision-making, insert and exploit cybersecurity vulnerabilities, and take other actions that could significantly raise the risk of future harmful outcomes from AI. In this threat model, we consider risks from model actions that are contrary to Claude’s constitution, or otherwise expected to be self-evidently undesirable, whether or not the increase in risk is intended by the model or occurs as a side-effect of a misaligned action. This threat model does not cover risks from “honest mistakes” or intentional misuse.

**Role of AI:** This threat model revolves around AI autonomously causing harm.

**Potential magnitude of impact:** We are prioritizing the versions of this threat model that we believe could cause a very large increase[^1] in the likelihood of major harms initiated by future more powerful AI systems, which we believe could have a very large potential impact.

**Likelihood of impact:** This is sensitive to model capabilities and usage patterns. To give illustrative examples:

- If AI models were incapable of reliably executing complex technical tasks, and were exclusively used in contexts where humans are heavily involved in reviewing and iterating on their work, then we would consider this sort of impact to be very unlikely.
- If AI models were routinely used to carry out significant technical workflows with very little human oversight - analogous to senior technical human employees - then we believe the impact of concern would be higher. The likelihood would further depend on (a) the extent to which AIs are prone to engaging in the relevant concerning behaviors; (b) the extent to which they were subject to monitoring and oversight.

**Why this is a priority threat:**

- We believe that the potential magnitude of impact is in range of the very top risks we are concerned about, and that the impact is at least plausible if we assume AI capabilities roughly in line with those of human research scientists at Anthropic. AI<!-- p.7 --> models with these capabilities would likely be routinely used to carry out significant technical workflows with very little human oversight, per above.
- We also believe that prioritizing this threat will give us early experience with the kinds of problems we will need to tackle to get ahead of some of the additional risks we prioritize.

### 3.1 Specific pathways

Our risk assessment focuses on the following concrete pathways, which we believe are sufficiently representative of the risks we intend this report to cover:

1. Broad/diffuse sandbagging on safety-relevant R&D
2. Targeted undermining of safety-relevant R&D
3. Code backdoors to help future misaligned models
4. Poisoning the training data of future models
5. Self-exfiltration and autonomous operation
6. Persistent rogue internal deployment
[^1]: E.g., a 50%+ proportional increase in the likelihood of a transformative global catastrophe.

