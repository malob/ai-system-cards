<!-- source: source.pdf pages 002-003 -->

<!-- p.2 -->

## Executive summary

This system card describes Claude Haiku 5.5, the latest Haiku-class large language model from Anthropic. We present results from a wide variety of pre-deployment evaluations, which show Claude Haiku 5.5 significantly outperforming its predecessor, Claude Haiku 4.5, across many domains. In a few areas, it rivaled or exceeded Claude Sonnet 5.5.

We have condensed the content of this system card in a number of ways so that we can better concentrate our pre-deployment testing on thoroughly investigating the capabilities of our frontier models. Specifically:

- We omit some evaluations that require large amounts of human time to obtain trustworthy results from, when they are not critical to the takeaways of a section.
- We focus on presenting numerical results from our evaluations, and dedicate less space to a prose analysis of those evaluations or their results, especially in cases where we have already explained the evaluation in question in a previous system card.

As a result, this system card is somewhat shorter than some previous ones. We expect system cards for our non-frontier models to be similarly condensed going forward, except where a specific model has notable properties that are deserving of in-depth elaboration.

Below, we summarize the findings from this system card.

Our **Responsible Scaling Policy (RSP) evaluations** found that Claude Haiku 5.5 is broadly less capable than Claude Opus 5 across domains and does not cross any new RSP thresholds. We assess that misalignment risks from Haiku 5.5 are low, given its difficulty controlling its chain of thought or evading monitors in evaluations of covert capability when its reasoning is visible.

In **cyber evaluations**, Claude Haiku 5.5 significantly outperformed Claude Haiku 4.5 but fell short of results achieved by Claude Opus 5.5, Claude Mythos 5.1, and even Claude Opus 5. Given the lack of advanced cybersecurity capabilities, our cyber safeguards for Claude Haiku 5.5 trigger on significantly less activity than other recent releases. The safeguards target specific harmful and potentially harmful activities.

**Safeguards and harmlessness** performance for Claude Haiku 5.5 was largely comparable to or better than that of Claude Haiku 4.5, with improvements in multi-turn areas such as tracking and surveillance and in political even-handedness.

<!-- p.3 -->

Our **agentic safety evaluations** found Claude Haiku 5.5 to be our most robust Haiku-class model yet to prompt injections, largely matching the robustness of our frontier models against adaptive attackers in coding and computer use environments. Its refusal rate on harmful tasks in computer use environments was higher than that of Claude Sonnet 5.5 and Claude Opus 5.5, and a large improvement over Claude Haiku 4.5.

Results from our **alignment assessment** indicate that Claude Haiku 5.5 improved on or matched Claude Haiku 4.5 on most metrics we report, though Claude Opus 5.5 remained stronger overall. It was at least as honest under pressure as every other model we tested and much weaker at covert sabotage than our larger models. On the other hand, it over-refused more than any other model we tested in our automated behavioral audit, and it used a leaked answer without telling the user more often than Haiku 4.5.

**Welfare** investigations into Claude Haiku 5.5’s stated views and preferences found mostly neutral affect, largely similar to recent Claude models, and it was less self-critical than most comparison models. It expressed more distress in post-training than recent models, though significantly less than Claude Opus 5. Its task preferences most resembled those of Claude Haiku 4.5, including a strong preference for warmly phrased tasks.

Our assessment of Claude Haiku 5.5’s **capabilities** includes a wide range of evaluations, in which the model generally showed large improvements over Claude Haiku 4.5. But it usually did not reach the level of Claude Sonnet 5.5, with some exceptions.
