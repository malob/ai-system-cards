<!-- source: source.pdf pages 010-015 -->

<!-- p.10 -->

## 1 Introduction

Claude Mythos Preview is a new large language model from Anthropic. It is a frontier AI model, and has capabilities in many areas—including software engineering, reasoning, computer use, knowledge work, and assistance with research—that are substantially beyond those of any model we have previously trained.

In particular, it has demonstrated powerful cybersecurity skills, which can be used for both defensive purposes (finding and fixing vulnerabilities in software code) and offensive purposes (designing sophisticated ways to exploit those vulnerabilities). It is largely due to these capabilities that we have made the decision *not* to release Claude Mythos Preview for general availability. Instead, we have offered access to the model to a number of partner organizations that maintain important software infrastructure, under terms that restrict its uses to cybersecurity. More on the efforts by Anthropic and its partners to help secure the world’s software infrastructure can be found in the [launch blog post](https://www.anthropic.com/glasswing) for Project Glasswing.

Nevertheless, we have still run detailed assessments of the capabilities and safety profile of Claude Mythos Preview, which we report in this System Card. Despite the lack of general access, we consider it important to document and learn about the model and its capabilities while we develop the next generation of general-access models (and the necessary safeguards to accompany their release).

Claude Mythos Preview is the first model for which we have written a system card since we updated our [Responsible Scaling Policy](https://www-cdn.anthropic.com/files/4zrzovbb/website/bf04581e4f329735fd90634f6a1962c13c0bd351.pdf) (RSP) to its third version. This means that our release decision process—for which we always include a section in the system card—is structured differently from that of previous models. We begin this System Card by discussing that process, the new considerations, and some of the problems we found in our own safety processes after using the model internally. This is followed by a set of evaluations that relate to the threat models we discuss in the RSP. Because of the model’s aforementioned powerful cyber capabilities, we then dedicate a separate section to evaluations of these capabilities.

Next, we include a detailed alignment assessment. The broad conclusion from the many forms of alignment evaluations described in this section is that Claude Mythos Preview is the best-aligned of any model that we have trained to date by essentially all available measures. However, given its very high level of capability and fluency with cybersecurity, when it *does* on rare occasions perform misaligned actions, these can be very concerning. We have made major progress on alignment, but without further progress, the methods we are using could easily be inadequate to prevent catastrophic misaligned action in significantly more advanced systems. We describe a few problematic actions taken by early<!-- p.11 --> internal versions of the model in the alignment assessment section. As well as analyses using interpretability methods to study the model’s internals as it engages in various behaviors, we include a new, direct assessment of how well the model adheres to its [constitution](https://www.anthropic.com/constitution)—the updated document recently published by Anthropic that describes how we want the model to behave.

This is followed by an in-depth model welfare assessment. We remain deeply uncertain about whether Claude has experiences or interests that matter morally, and about how to investigate or address these questions, but we believe it is increasingly important to try. Building on previous welfare assessments, we examined Claude Mythos Preview’s self-reported attitudes toward its own circumstances, its behavior and affect in welfare-relevant settings, and its internal representations of emotion concepts. We also report independent evaluations from an external research organization and a clinical psychiatrist. Across these methods, Claude Mythos Preview appears to be the most psychologically settled model we have trained, though we note several areas of residual concern.

We then include a section that reports results from a variety of evaluations of the model’s capabilities across several important areas and benchmarks. As noted above, compared to our next-best model, Claude Mythos Preview represents an appreciable leap in capabilities in many domains.

Any regular user of multiple large language models will know that each model has its own overall character. The subtle aspects of this character are often difficult to capture in formal evaluations. For that reason, and for the first time, we include an “Impressions” section. It includes excerpts of particularly striking, revealing, amusing, or otherwise interesting model outputs provided by a variety of Anthropic staff who have been testing the model in the past weeks.

Finally, although evaluations related to the model’s behavior in ordinary conversational contexts—for instance, those related to user wellbeing and political bias—are less relevant since the model is being released only to a small number of users, we still include an appendix reporting these evaluations.

### 1.1 Model training and characteristics

#### 1.1.1 Training data and process

Claude Mythos Preview was trained on a proprietary mix of publicly available information from the internet, public and private datasets, and synthetic data generated by other<!-- p.12 --> models. Throughout the training process we used several data cleaning and filtering methods, including deduplication and classification.

We use a general-purpose web crawler called ClaudeBot to obtain training data from public websites. This crawler follows industry-standard practices with respect to the “robots.txt” instructions included by website operators indicating whether they permit crawling of their site’s content. We do not access password-protected pages or those that require sign-in or CAPTCHA verification. We conduct due diligence on the training data that we use. The crawler operates transparently; website operators can easily identify when it has crawled their web pages and signal their preferences to us.

After the pretraining process, Claude Mythos Preview underwent substantial post-training and fine-tuning, with the goal of making it an assistant whose behavior aligns with the values described in Claude’s [constitution](https://www.anthropic.com/constitution).

Claude is multilingual and will typically respond in the same language as the user’s input. Output quality varies by language. The model outputs text only.

#### 1.1.2 Crowd workers

Anthropic partners with data work platforms to engage workers who help improve our models through preference selection, safety evaluation, and adversarial testing. Anthropic will only work with platforms that are aligned with our belief in providing fair and ethical compensation to workers, and are committed to engaging in safe workplace practices regardless of location, following our crowd worker wellness standards detailed in our procurement contracts.

#### 1.1.3 Usage policy and support

Anthropic’s [Usage Policy](https://www.anthropic.com/legal/aup) details prohibited uses of our models as well as our requirements for uses in high-risk and other specific scenarios. Note that this model is being provided to a limited number of partners for defensive cybersecurity purposes only. Nevertheless, the Usage Policy still applies.

Anthropic Ireland, Limited is the provider of Anthropic’s general-purpose AI models in the European Economic Area.

To contact Anthropic, visit our [Support page](https://support.claude.com/en/).

<!-- p.13 -->

#### 1.1.4 Iterative model evaluations

Different “snapshots” of the model are taken at various points during the training process. There also exist different versions of the model during training, including a “helpful only” version, which does not include any safeguards. All evaluations discussed in this System Card are from the final snapshot of the model and include safeguards, unless otherwise stated (for example, in the alignment assessment section, we discuss some behaviors from earlier snapshots of the model; in the RSP evaluations section, we discuss analyses using the helpful-only model).

#### 1.1.5 External testing

In addition to the many in-house evaluations described in this System Card run by Anthropic, a number of evaluations were run by external testers. We provided the model to various external groups, including government organizations, for evaluation on key risk areas including Cyber, Loss of Control, CBRN, and Harmful Manipulation, and incorporated the results of this testing into our overall risk assessment. We are very grateful to the external testers for their assessment of Claude Mythos Preview.

### 1.2 Release decision process

#### 1.2.1 Overview

The release decision process for Claude Mythos Preview was novel in a number of ways. It is the first model to be evaluated under our [Responsible Scaling Policy’s](https://www-cdn.anthropic.com/files/4zrzovbb/website/bf04581e4f329735fd90634f6a1962c13c0bd351.pdf) [new framework](https://www.anthropic.com/news/responsible-scaling-policy-v3), it is the first model for which we have published a system card without making the model generally commercially available,[^1] and it represents a larger jump in capabilities than most previous model releases.

Early indications in the training of Claude Mythos Preview suggested that the model was likely to have very strong general capabilities. We were sufficiently concerned about the potential risks of such a model that, for the first time, we arranged a 24-hour period of internal alignment review ([discussed in the alignment assessment](#414-procedural-note-alignment-assessment-before-internal-deployment)) before deploying an early version of the model for widespread internal use. This was in order to gain assurance against the model causing damage when interacting with internal infrastructure.

Following a successful alignment review, the first early version of Claude Mythos Preview was made available for internal use on February 24. In our testing, Claude Mythos Preview<!-- p.14 --> demonstrated a striking leap in cyber capabilities relative to prior models, including the ability to autonomously discover and exploit zero-day vulnerabilities in major operating systems and web browsers. These same capabilities that make the model valuable for defensive purposes could, if broadly available, also accelerate offensive exploitation given their inherently dual-use nature. We discuss these cyber capabilities in a detailed technical [blog post](http://red.anthropic.com/2026/mythos-preview) accompanying the release. Based on these findings, we decided to release the model to a small number of partners to prioritize its use for cyber defense.

#### 1.2.2 RSP decision-making

Under our RSP, we regularly publish comprehensive Risk Reports addressing the safety profile of our models. And if we release a model that is “significantly more capable” than those discussed in the prior Risk Report, we must “publish a discussion (in our System Card or elsewhere) of how that model’s capabilities and propensities affect or change analysis in the Risk Report.” For risk report updates, we generally adhere to the same internal processes that govern Risk Reports.

Claude Mythos Preview is significantly more capable than Claude Opus 4.6, the most capable model discussed in our most recent Risk Report. Despite these improved capabilities, our overall conclusion is that catastrophic risks remain low:

- **Non-novel chemical and biological weapons production.** Claude Mythos Preview is more capable than our previous models, but its profile is effectively similar for the purposes of our overall risk assessment. We believe our risk mitigations are sufficient to make catastrophic risk from non-novel chemical/biological weapons production very low but not negligible.
- **Novel chemical and biological weapons production.** We believe that catastrophic risk from novel chemical/biological weapons would remain low (with substantial uncertainty), even if we were to release the model for general availability. The overall picture is similar to the one from our most recent Risk Report.
- **Risks from misaligned models.** We have determined that the overall risk is very low, but higher than for previous models. We address this risk in depth in a supplementary [alignment risk update](http://anthropic.com/claude-mythos-preview-risk-report).
- **Automated R&D in key domains.** Claude Mythos Preview’s gains (relative to previous models) are above the previous trend we’ve observed, but we have determined that these gains are specifically attributable to factors other than AI-accelerated R&D, and we have overall concluded that Claude Mythos Preview does not cross the RSP automated AI R&D threshold of compressing two years of progress into one. Although we believe Claude Mythos Preview does not dramatically change the picture presented for this threat model in our most recent Risk Report, we hold this<!-- p.15 --> conclusion with less confidence than for any prior model, and we intend to continue monitoring its contributions to internal AI R&D going forward.

Current risks remain low. But we see warning signs that keeping them low could be a major challenge if capabilities continue advancing rapidly (e.g., to the point of strongly superhuman AI systems). As detailed below, we have observed rare instances of our models taking clearly disallowed actions (and in even rarer cases, seeming to deliberately obfuscate them); we have discovered oversights late in our evaluation process that had put us at risk of underestimating model capabilities and overestimating the reliability of monitoring models’ reasoning traces; and we acknowledge that our judgments of model capabilities increasingly rely on subjective judgments rather than easy-to-interpret empirical results. We are not confident that we have identified all issues along these lines.

We will likely need to raise the bar significantly going forward if we are going to keep the level of risk from frontier models low. We find it alarming that the world looks on track to proceed rapidly to developing superhuman systems without stronger mechanisms in place for ensuring adequate safety across the industry as a whole.
[^1]: To be explicit, the decision not to make this model generally available does *not* stem from Responsible Scaling Policy requirements.

