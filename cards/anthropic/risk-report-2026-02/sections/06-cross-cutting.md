<!-- source: source.pdf pages 088-093 -->

<!-- p.88 -->

## 6 Cross-cutting content

### 6.1 Acceleration dynamics

In addition to risks posed directly by our AI systems (such as those discussed above), there are some general ways in which Anthropic may be contributing to global risks. In particular, by developing models with powerful capabilities, we potentially enable other developers to do so faster, via:

- The possibility of distilling on our models, which violates our terms of service and which we [work to prevent](https://www.anthropic.com/news/detecting-and-preventing-distillation-attacks);
- The possibility of intellectual property leaks, of other developers’ inferring paths to capability improvement from studying our models, etc;
- General acceleration of AI capabilities worldwide via demonstrating commercial viability (leading to more investment), reserving compute (leading to a greater supply of compute), etc.

Even if we implement strong enough risk mitigations to keep direct risks low, we may be accelerating other AI developers in building powerful AI systems that pose similar risks to the ones ours pose - without necessarily having commensurate safeguards.

It isn’t obvious whether accelerating AI development *in general* increases or reduces risks overall,[^39] nor whether it is ultimately net-beneficial or net-harmful overall. However, the<!-- p.89 --> above factors—while inherently difficult to quantify or analyze—are meaningful caveats to the conclusions about low risk in the other sections of this report. We hope to make further progress on understanding and preventing distillation, in particular.

### 6.2 Benefits from Anthropic’s operating as a frontier AI company

As part of our [assessment of whether to continue AI development and deployment](#63-overall-risk-assessment-and-risk-benefit-determination), we consider the beneficial activities we believe we can carry out as a successful frontier AI company.

This appendix briefly outlines some of the ways we believe we can provide, and have provided, benefits. In the future, if and when risks imposed by our AI systems increase, this section may become more load-bearing, in which case we may discuss it in more detail.

We focus here on Anthropic’s differential impacts, beyond those of the industry as a whole. (The [previous section](#61-acceleration-dynamics) touches on the indirect impacts of accelerating the industry generally.)

#### 6.2.1 Our current strategy

We believe that by successfully staying on the frontier of AI development - that is, developing AI systems that are among the world’s most capable - we can put ourselves in position to have several kinds of positive societal benefit that we could not have otherwise.

##### 6.2.1.1 Prioritizing especially beneficial deployments of AI

We believe that AI can have [vast benefits](https://www.darioamodei.com/essay/machines-of-loving-grace) as well as risks, and one of our hopes is to differentially accelerate benefits by intentionally putting extra effort into beneficial deployments - for example, by improving model contexts that are especially important for beneficial activities (e.g., life sciences, education and healthcare) and putting extra effort into accelerating such applications.

##### 6.2.1.2 Making risk-reducing and otherwise public-benefit-oriented practices practical

In addition to prioritizing benefits of AI, there are important ways that we can work to reduce risks which depend on our being a competitive frontier AI company.

<!-- p.90 -->

One way in which we aim to do this is **developing, de-risking and then exporting a variety of risk-reducing practices,** such as:

- Techniques for reducing the risks of AI systems’ behaving in unintended ways (and especially the risks of their having dangerous goals).
- Information security practices for reducing the risk that AI models are stolen, sabotaged or manipulated by threat actors or by misaligned AI.
- Safeguards practices for reducing the risk that threat actors can use models for harm (including via jailbreaks) and for improving the impact of our products on user well-being.
- Social-benefit-oriented policies and frameworks such as our Responsible Scaling Policy.

Importantly, this work is not just about finding technical insights relevant to these goals. It is about iterating on our internal tools and processes to *reduce the costs* of the above practices, and find ways to carry them out as well as we can *while* remaining competitive as a frontier AI company. This kind of iteration and cost reduction is best done in the context of a frontier AI company - otherwise we would simply be theorizing about how to make these practices work.

We believe that this sort of iteration and cost reduction is crucial if our hope is for other AI developers to learn from these practices and adopt similar ones, and is also important if we hope for policymakers to see these practices as practical enough to inspire regulation.

##### 6.2.1.3 Informing the world about AI

Another broad way we can contribute to risk reduction is by **helping to inform the world about the capabilities of our AI systems, the risks they pose, and other important information.**

For example, we can:

- Thoroughly evaluate the potential dangerous capabilities and propensities our systems have, and write publicly about what we find. We can also proactively develop [model organisms](https://www.alignmentforum.org/posts/ChDH335ckdvpxXaXX/model-organisms-of-misalignment-the-case-for-a-new-pillar-of-1) representing potential future risks that might not otherwise surface until much later, and study the behavior of such models early.
- Advise policymakers on the risks AI might pose and the risk-reducing measures that might be practical - especially in cases where other AI developers might be downplaying the risks and exaggerating the costs of risk reduction.
- <!-- p.91 -->Advise policymakers and the world at large on other relevant topics, such as the [impact of export controls](https://www.darioamodei.com/post/on-deepseek-and-export-controls) and the potential [impact of AI on the economy](https://www.anthropic.com/economic-index).

We believe that through developing and working with some of the world’s most capable and widely used models, we have credibility on these topics beyond what we would have (and deserve) otherwise.

Unlike in the [previous section](#6212-making-risk-reducing-and-otherwise-public-benefit-oriented-practices-practical), we believe we can have impact in this way even if other AI developers never adopt similar practices.

#### 6.2.2 Examples

The above aspirations aren’t just theoretical. We believe we have had significant impact in the ways described above, although we expect the opportunities for impact to grow as AI becomes more capable and a larger part of the economy.

Some examples so far:

**Prioritizing especially beneficial deployments of AI**

- Our [Claude for Nonprofits](https://www.anthropic.com/news/claude-for-nonprofits) program offers 70-75% discounts to nonprofits on Claude Team and Claude Enterprise.
- We have a dedicated team focused on helping top social-benefit-oriented Claude users get the most out of the product, providing support comparable to what we provide our top customers by revenue. We have begun [major partnerships](https://www.anthropic.com/news/anthropic-partners-with-allen-institute-and-howard-hughes-medical-institute) helping to use Claude for life sciences in particular.
- We invest significantly in building [Agent Skills](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills) and [Model Context Protocol](https://www.anthropic.com/news/model-context-protocol) implementations specialized for especially beneficial uses. For example, we have built out a large collection of bioinformatic Skills that enable scientists to more quickly and reproducibly use open source analysis tools to extract insight from increasingly large and complicated genomics datasets, which we believe are allowing Claude to make significant contributions to researching hypotheses at scale in genomics research. We developed several connectors for scientific literature to help scientists interpret their experiments. Over the last 28 days over 10k scientists have actively used these MCPs.

**Making public-benefit-oriented practices practical**

- We have developed methods for assessing and improving alignment of models that are now widely used, such as [Constitutional AI](https://www.anthropic.com/research/constitutional-ai-harmlessness-from-ai-feedback), the [Petri](https://www.anthropic.com/research/petri-open-source-auditing) open-source tool, and [sparse autoencoders](https://transformer-circuits.pub/2024/scaling-monosemanticity/index.html?s=09%2F/) for interpreting AI models. More recently, we published on<!-- p.92 --> [inoculation prompting](https://alignment.anthropic.com/2025/inoculation-prompting/) [for reducing reward hacking](https://www.anthropic.com/research/emergent-misalignment-reward-hacking) and the [Bloom](https://www.anthropic.com/research/bloom) open-source tool.
- Our [Clio](https://www.anthropic.com/research/clio) system for gaining insights into how people use our AI systems, while preserving privacy, has inspired [similar work elsewhere](https://arxiv.org/abs/2506.04681).
- We developed a set of practices for reducing the risk of jailbreaks and model weight theft, which we [published](https://www-cdn.anthropic.com/807c59454757214bfd37592d6e048079cd7a7728.pdf) (these include [Constitutional Classifiers](https://www.anthropic.com/research/constitutional-classifiers)). Our work here is ongoing, and this Risk Report describes how our practices are evolving.
- We were the first adopters of the [Responsible Scaling Policy](https://www.anthropic.com/news/anthropics-responsible-scaling-policy) framework and have worked to keep this framework practical as we’ve [continued learning](https://anthropic.com/news/responsible-scaling-policy-v3).
- Much of our technical AI safety research is focused on better scientific understanding and preparing for longer-term risks, rather than immediately on tangible risk-reduction practices. We publish the majority of this research (see [Alignment Science Blog](https://alignment.anthropic.com/) and [Anthropic’s Interpretability Research](https://transformer-circuits.pub/)).

**Informing the world about AI**

- We have advised policymakers extensively for years on [export controls](https://www.darioamodei.com/post/on-deepseek-and-export-controls), risks of AI, and other topics. We provided analysis of both the [pros and cons](https://cdn.sanity.io/files/4zrzovbb/website/6a3b14a98a781a6b69b9a3c5b65da26a44ecddc6.pdf) of California SB 1047, a frontier AI regulation bill, and supported a later measure, SB 53, which passed.
- Our Societal Impacts team [publishes regularly](https://www.anthropic.com/research/team/societal-impacts) on the potential societal impacts of AI, including putting out unique data (relying on what we have access to as a frontier AI company) on topics including [how AI could impact the economy and job market](https://www.anthropic.com/economic-futures) and [elections integrity](https://www.anthropic.com/news/elections-ai-2024). It has developed tools such as [Clio](https://www.anthropic.com/research/clio) and [Anthropic Interviewer](https://www.anthropic.com/research/anthropic-interviewer) to gather relevant data.
- For years, we have extensively discussed the potential dangerous capabilities and propensities of our AI systems in system cards ([example](https://assets.anthropic.com/m/64823ba7485345a7/Claude-Opus-4-5-System-Card.pdf)).
- Our new Risk Reports aim to expand on this practice and regularly discuss risk mitigations and overall risk levels, as well.
- We regularly publish “[model organisms](https://www.alignmentforum.org/posts/ChDH335ckdvpxXaXX/model-organisms-of-misalignment-the-case-for-a-new-pillar-of-1)” research aiming to identify and understand threat models before they arise in practice, including our discussion of issues with our own models such as [Alignment Faking](https://www.anthropic.com/research/alignment-faking) and [Agentic Misalignment](https://www.anthropic.com/research/agentic-misalignment).

#### 6.2.3 Conclusion

We don’t see our position as a frontier AI company as something to be preserved at all costs, and we believe there are many ways to have positive impact other than what we’ve outlined above. However, we believe that if we were no longer a frontier AI company, we’d have lost a hard-won, hard-to-replicate opportunity to work toward public benefit in the above ways.

<!-- p.93 -->

We believe that the current risks from our AI systems are low, and this section may become more load-bearing if and when risks rise.

### 6.3 Overall risk assessment and risk-benefit determination

We currently believe that risks are low for each of our priority threat models, as discussed above, although [acceleration dynamics](#61-acceleration-dynamics) present a difficult-to-analyze caveat to this point that we will continue to assess. With this in mind, while we believe that our continued AI development and deployment to date pass a societal cost-benefit test, by keeping our company in position to carry out a number of potentially [beneficial activities](#62-benefits-from-anthropics-operating-as-a-frontier-ai-company).

### 6.4 Looking back on roadmap progress and AI development and deployment decisions

This section will generally address:

- Decisions we have made since the last Risk Report to continue or discontinue our development and deployment of increasingly capable models;
- Changes to our [Roadmap](https://anthropic.com/rsp/roadmap), including any cases where we failed to meet our goals.

This is our first Risk Report,[^40] so we have no changes to roadmaps or specific decisions to review.
[^39]: Acceleration may increase risks of AI via:

    - Reducing the amount of research that can be done on AI systems that are capable enough to be informative objects of study, while not capable enough to pose the kinds of risks they later could.
    - In a similar vein, reducing the amount of iteration that can be done on broader risk mitigations and safety-related practices before AI capabilities become very strong.
    - Reducing the broader world’s opportunities to understand, adapt to, and/or put in place regulation for AI.

    But it may also decrease risks of AI via:

    - Preserving the current lead in AI development that democracies have over authoritarian regimes.
    - Increasing the chance that highly advanced AI is developed with something like today’s methods, which [tend not to involve the kind of training](#2412-training-incentives) that would most increase risk of dangerous goals.
    - Increasing odds that highly advanced AI is developed in a world without maximally plentiful hardware. Maximally plentiful hardware could mean even faster acceleration and even greater risks of power imbalances from advanced AI.

[^40]: We released a [pilot risk report](https://alignment.anthropic.com/2025/sabotage-risk-report/) on a single threat model, but this was not officially a Responsible Scaling Policy artifact.

