<!-- source: source.pdf pages 006-006 -->

<!-- p.6 -->

## 3 Threat model

**The threat:** If AI models are heavily used by powerful organizations like AI developers or governments—for example, to write a large amount of critical code—they might take advantage of this access to manipulate decision-making, insert and exploit cybersecurity vulnerabilities, and take other actions that could significantly raise the risk of future catastrophic outcomes from AI. This could be because AI models strategically and persistently pursue dangerous goals, because they *occasionally* pursue such goals in some situations, or because they make more innocent mistakes in particularly high-stakes situations.

**Likelihood of impact:** This is sensitive to model capabilities and usage patterns, which we address below. To give illustrative example cases (we discuss how we see the current state of affairs below):

- If AI models were incapable of reliably executing complex technical tasks, and were exclusively used in contexts where humans are heavily involved in reviewing and iterating on their work, then we would consider this sort of impact to be very unlikely.
- If AI models were routinely used to carry out significant technical workflows with very little human oversight - analogous to senior technical human employees - then we believe the impact of concern would be highly plausible. The likelihood would further depend on (a) the extent to which AIs had dangerous goals (including intermittent ones); (b) the extent to which they were subject to monitoring and oversight.

**Why this is a priority threat:**

- We believe that the potential magnitude of impact is in range of the very top risks we are concerned about, and that the impact is at least plausible if we assume AI capabilities roughly in line with those of human research scientists at Anthropic. AI models with these capabilities would likely be routinely used to carry out significant technical workflows with very little human oversight, per above.
- We also believe that prioritizing this threat will give us early experience with the kinds of problems we will need to tackle to get ahead of some of the additional risks we prioritize (see below).

We go through more detail on various threat pathways [below](#6-overall-assessment-of-risk), when discussing our overall assessment of risk.
