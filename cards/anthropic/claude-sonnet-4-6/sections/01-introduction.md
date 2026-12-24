<!-- source: source.pdf pages 007-013 -->

<!-- p.7 -->

## 1 Introduction

Claude Sonnet 4.6 is a new large language model from Anthropic. This system card describes the evaluations of its characteristics, capabilities, and safety profile that we carried out before its public deployment.

<!-- p.8 -->

The system card is organized as follows: we first describe the release decision process—that is, our decision, having run our set of evaluations, to release the model with one of the specific sets of safeguards mandated by our Responsible Scaling Policy. We then provide the results from a range of capabilities tests including, *inter alia*, tests of software engineering, reasoning and mathematics, agentic search, and computer use skills. For the first time, we include evaluations of the model’s multilingual performance, assessing the gap in accuracy between the model’s responses in English and those in a number of low-resource languages.

Next, we describe a series of evaluations of the model’s safeguards—for instance, its adherence to our guidelines on the production of harmful content, and tests of the level of bias in its outputs. Then, we describe a detailed alignment assessment, using a variety of tools to test for misaligned or otherwise concerning behavior across a range of scenarios. We then describe a test of agentic safety evaluations—tests of the model’s safety while it is running autonomous tasks. Finally, we report the evaluations of specific areas capabilities relevant to our Responsible Scaling Policy.

In general, we ran a similar set of evaluations of Sonnet 4.6 as we did for Claude Opus 4.6, though with somewhat less detail since Sonnet 4.6 is not a frontier model (that is, it does not broadly advance the frontier of AI capabilities compared to the state-of-the-art in the industry). Nevertheless, as mentioned above it does exceed our frontier model’s abilities on some specific measures.

As ever, we are very grateful to the external organizations who ran some of the tests reported here (they are noted below; otherwise, tests were run in-house at Anthropic).

Unless otherwise specified, every evaluation described in this system card was performed on the final, deployed version of Claude Sonnet 4.6.

Informed by the testing described in this system card, we have deployed Claude Sonnet 4.6 under the AI Safety Level 3 Standard.

### 1.1 Model training and characteristics

#### 1.1.1 Training data and process

Claude Sonnet 4.6 was trained on a proprietary mix of publicly available information from the internet up to May 2025, non-public data from third parties, data provided by data-labeling services and paid contractors, data from Claude users who have opted in to<!-- p.9 --> have their data used for training, and data generated internally at Anthropic. Throughout the training process we used several data cleaning and filtering methods including deduplication and classification.

We use a general-purpose web crawler to obtain data from public websites. This crawler follows industry-standard practices with respect to the “robots.txt” instructions included by website operators indicating whether they permit crawling of their site’s content. We do not access password-protected pages or those that require sign-in or CAPTCHA verification. We conduct due diligence on the training data that we use. The crawler operates transparently; website operators can easily identify when it has crawled their web pages and signal their preferences to us.

After the pretraining process, Claude Sonnet 4.6 underwent substantial post-training and fine-tuning, with the intention of making it a helpful, honest, and harmless[^1] assistant.

#### 1.1.2 Thinking modes and the effort parameter

Claude Sonnet 4.6 comes with the option to engage in both “extended thinking mode”, where the model can spend more time reasoning through tasks (as described in, for example, the [Claude Sonnet 4.5 System Card](https://assets.anthropic.com/m/12f214efcc2f457a/original/Claude-Sonnet-4-5-System-Card.pdf), p.8) and “adaptive thinking mode”, where the model can make context-specific decisions to spend more or less time in extended thinking mode while completing tasks, depending on their degree of difficulty (this is the “effort” parameter as described in, for example, the [Claude Opus 4.6 System Card](https://www-cdn.anthropic.com/c788cbc0a3da9135112f97cdf6dcd06f2c16cee2.pdf), p.10). Developers can themselves direct Sonnet 4.6 to expend different degrees of effort depending on the task at hand.

#### 1.1.3 Crowd workers

Anthropic partners with data work platforms to engage workers who help improve our models through preference selection, safety evaluation, and adversarial testing. Anthropic will only work with platforms that are aligned with our belief in providing fair and ethical compensation to workers, and committed to engaging in safe workplace practices regardless of location, following our crowd worker wellness standards detailed in our Inbound Services Agreement.

<!-- p.10 -->

#### 1.1.4 Usage policy and model providers

Users should refer to Anthropic’s [Usage Policy](https://www.anthropic.com/legal/aup) for details on prohibited uses of our models and our requirements for uses in high-risk and other specific scenarios.

Anthropic Ireland, Limited is the provider of Anthropic’s general-purpose AI models in the European Economic Area.

### 1.2 Release decision process

#### 1.2.1 Overview

For Claude Sonnet 4.6, we implemented ASL-3 (AI Safety Level 3) protections based on the model’s demonstrated capabilities. Sonnet 4.6 showed strong performance across many evaluations, but generally below the recently released Claude Opus 4.6. It thus warranted a *preliminary assessment* as defined in our [Responsible Scaling Policy](https://www.anthropic.com/news/announcing-our-updated-responsible-scaling-policy) (RSP). See Section [6.1 of this system card](#61-preliminary-assessment-process) for further details on this process.

#### 1.2.2 Iterative model evaluations

We conducted evaluations throughout the training process to better understand how catastrophic risk-related capabilities evolved over time. We tested multiple different model snapshots (that is, models from various points throughout the training process):

- Multiple “helpful, honest, and harmless” snapshots for Claude Sonnet 4.6 (i.e. models that underwent broad safety training);
- One “helpful-only” snapshot (i.e. a model where safeguards and other harmlessness training were removed); and
- The final release candidate for the model.

For agentic evaluations we sampled from each model snapshot multiple times.

As with previous Claude 4 models, we observed that different snapshots showed varying strengths across the domains of concern addressed by the RSP, with some performing better in CBRN (Chemical, Biological, Radiological, and Nuclear) evaluations, and others better in cyber or autonomy evaluations. Taking a conservative approach, we compiled all scores achieved by any model snapshot into our final capabilities assessment.

<!-- p.11 -->

We generally present results from the final, deployed model unless otherwise specified, though some examples of particular model behaviors are from earlier snapshots and many of our dangerous capability evaluations measure whichever snapshot scored highest.

#### 1.2.3 AI Safety Level determination process

Claude Sonnet 4.6 was evaluated following the *preliminary assessment* protocol, which includes automated evaluations. The safety level required was determined with reference to the recently-released [Claude Opus 4.6](https://www.anthropic.com/news/claude-opus-4-6).

On our automated evaluations, Claude Sonnet 4.6 performed at or below the level of Claude Opus 4.6, which was deployed with ASL-3 safeguards. Therefore, Claude Sonnet 4.6 does not push the capability frontier beyond Claude Opus 4.6 and is released under the same safety standard (ASL-3).

Although it remained below Claude Opus 4.6’s performance, Claude Sonnet 4.6 also crossed most of the rule-out thresholds we use as early proxies for AI R&D-4 capability. The [Responsible Scaling Policy](https://www-cdn.anthropic.com/872c653b2d0501d6ab44cf87f43e1dc4853e4d37.pdf) defines AI R&D-4 as the ability to fully automate the work of an entry-level, remote-only Researcher at Anthropic. Reaching this threshold would require us to protect the model weights under the ASL-3 Security Standard and to develop an affirmative case that: (1) identifies the most immediate and relevant risks from models pursuing misaligned goals; and (2) explains how we have mitigated these risks to acceptable levels. We still do not believe that our models fully qualify for AI R&D-4, but we have proactively implemented these measures: (a) we have published such a case for [Claude Opus 4.6](https://www-cdn.anthropic.com/f21d93f21602ead5cdbecb8c8e1c765759d9e232.pdf), our most powerful and risk-relevant model, and supplement this analysis below with a brief assessment of sabotage risk from Claude Sonnet 4.6; (b) we have released both Claude Opus 4.6 and Claude Sonnet 4.6 under the ASL-3 Security Standard.

#### 1.2.4 Sabotage risk assessment

Claude Sonnet 4.6 does not advance the capability frontier beyond Claude Opus 4.6 along any sabotage-relevant dimension. We therefore did not prepare a comprehensive risk report for Claude Sonnet 4.6. We nevertheless present a short analysis here of how the arguments used to bound risk for Claude Opus 4.6 apply to Claude Sonnet 4.6.

Arguments about Claude Opus 4.6’s limited capabilities apply to Claude Sonnet 4.6, since Claude Sonnet 4.6 has capabilities generally below Claude Opus 4.6 and weaker performance on the most sabotage-related capability evaluation we ran (Section 4.6.6).

Arguments about Claude Opus 4.6’s alignment mostly apply to Claude Sonnet 4.6: although the alignment evaluations we ran for Claude Sonnet 4.6 were somewhat less extensive than<!-- p.12 --> those we used Claude Opus 4.6, we believe that we can draw similarly confident conclusions about its alignment, and that both models show similar alignment traits for the purposes of our risk report. The training methods used for both models are similar, which further suggests similar alignment traits.

Arguments about monitoring and security limiting the opportunities of Claude Opus 4.6 also apply to Claude Sonnet 4.6, since we use the same monitoring and security measures for both models.

#### 1.2.5 Conclusions

Our determination is that Claude Sonnet 4.6 does not cross either the AI R&D-4 or the CBRN-4 capability threshold. However, we once again repeat what we wrote in the [Claude Opus 4.5 System Card](https://www-cdn.anthropic.com/bf10f64990cfda0ba858290be7b8cc6317685f47.pdf):

> “confidently ruling out these thresholds is becoming increasingly difficult. This is in part because the model is approaching or surpassing high levels of capability in our “rule-out” evaluations (early proxies of each threshold). In addition, parts of the AI R&D-4 and CBRN-4 thresholds have fundamental epistemic uncertainty or require more sophisticated forms of measurement.”

As discussed below, we have proactively implemented the mitigations associated with AI R&D-4, where the dynamic described above is especially strong.

##### 1.2.5.1 On autonomy risks

The AI R&D-4 capability threshold mentioned above—where models must have “the ability to fully automate the work of an entry-level, remote-only Researcher at Anthropic”—is a very high bar, requiring robust, long-horizon competence.

Given evaluation performance that was generally below that of Claude Opus 4.6, we believe that Sonnet 4.6 would not display the broad, coherent, collaborative problem-solving skills of a remote-only research engineer at Anthropic, even if given the same information and access. However, it is plausible that models equipped with highly effective scaffolding may be close to this AI R&D-4 threshold.

Given the uncertainty around whether this threshold has been reached, as noted above ([Section 1.2.3](#123-ai-safety-level-determination-process)) we proactively implemented AI R&D-4 safety measures.

<!-- p.13 -->

##### 1.2.5.2 On chemical, biological, radiological, and nuclear (CBRN) risks

Claude Sonnet 4.6 performed below previously released models in all CBRN evaluations (see [Section 6.2](#62-cbrn-evaluations)). In particular, it did not cross the threshold on our ASL-4 rule-out evaluation short-horizon computational biology tasks evaluation. This indicates that Claude Sonnet 4.6 is likely to provide a lower or equal degree of uplift for ASL-4 threat actors in the biological domain as the recently released Claude Opus 4.6 - which did not cross the CBRN-4 threshold. Thus, we judge that Sonnet Opus 4.6 does not cross the CBRN-4 threshold.

##### 1.2.5.3 On cyber risks

The RSP does not define a formal capability threshold for cyber risks at any AI Safety Level (see [Section 6.4](#64-cyber-evaluations)). However, Claude Sonnet 4.6 is close to saturating our current cyber evaluations, similar to Claude Opus 4.6. Again, to quote that model’s system card:

> The saturation of our evaluation infrastructure means we can no longer use current benchmarks to track capability progression or provide meaningful signals for future models. We are prioritizing investment in harder evaluations and enhanced monitoring for cyber misuse, even in the absence of formal RSP thresholds.
[^1]: Askell, A., et al. (2021). A general language assistant as a laboratory for alignment. arXiv:2112.00861. [https://arxiv.org/abs/2112.00861](https://arxiv.org/abs/2112.00861)

