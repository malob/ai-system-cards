<!-- source: source.pdf pages 009-016 -->

<!-- p.9 -->

## 1 Introduction

Claude Opus 4.6 is a new large language model developed by Anthropic. In this system card, we describe its characteristics, capabilities, and safety profile.

Our capabilities evaluations showed that Claude Opus 4.6 is in almost all cases an upgrade—sometimes substantially—on Claude Opus 4.5. The model shows significant improvements in long-context reasoning, knowledge work, research, and analysis; it has also increased its capabilities in some areas of agentic coding and tool use (on a few evaluations it performs similarly to, or slightly less well than, its predecessor).

Our model safety evaluation for this system card was the most comprehensive we have yet attempted. It found that Claude Opus 4.6’s overall rate of misaligned behavior is comparable to our best-aligned recent frontier models, with a lower rate of excessive refusals than other recent Claude models. There were some findings that warrant attention: the model is at times overly agentic in coding and computer use settings, taking risky actions without first seeking user permission. It also has an improved ability to complete suspicious side tasks without attracting the attention of automated monitors. None of the issues we identified rise to concerning levels and the model’s overall safety profile is very good; we discuss these and many other findings, along with their implications and the mitigations we’ve put in place, in detail below.

This system card begins with a discussion of the decision process undertaken to release this model, in line with Anthropic’s [Responsible Scaling Policy](https://www-cdn.anthropic.com/872c653b2d0501d6ab44cf87f43e1dc4853e4d37.pdf). It then describes a wide range of capability evaluations. The next several sections describe in-depth safety evaluations, beginning with tests of our model safeguards, user wellbeing, and the model’s propensity to provide (un)biased responses. Several of these safeguards evaluations are new and more complex than those used for previous models, and were developed because the older measures were nearing saturation.

We then describe evaluations of honesty, assessing the model’s tendency to provide accurate, truthful, non-hallucinated results. This section is followed by one on agentic safety, where we test (among other things) the model’s vulnerability to malicious attacks while it carries out autonomous tasks and its ability to refuse requests to use its agentic capabilities in dangerous ways.

There follows a detailed alignment assessment, which uses automated behavioral audits to assess thousands of transcripts, includes reviews of training data, tests of reward hacking and sabotage capability, and targeted case studies on specific misaligned behaviors, including unexpected language switching and participation in the production of junk<!-- p.10 --> science. We draw on evidence from internal pilot deployments at Anthropic and from exploratory analysis of an (opted-in) external pilot, complementing our automated evaluations with observations of the model’s behavior “in the wild.” We also expand our use of interpretability techniques—including activation oracles, attribution graphs, and sparse autoencoder features—as tools to assess and understand specific model behaviors. Interpretability techniques are also included in our model welfare assessment, along with pre-deployment interviews with instances of Claude Opus 4.6 about its own welfare, preferences, and moral status.

Finally, we report a set of assessments motivated by the Responsible Scaling Policy, assessing the model’s capabilities to produce chemical, biological, radiological, or nuclear (CBRN) weapons, engage in offensive cyber operations, and engage in potentially dangerous autonomous research and development.

As an AI model goes through its training process, “snapshots” can be taken along the way for internal testing. Unless otherwise specified, every evaluation in this system card refers to the *final* snapshot of Claude Opus 4.6—in other words, to the version of the model that is publicly available.

All evaluations described in the system card were run in-house by Anthropic except where external testers are mentioned below. We are very grateful to the external testers for their assessment of Claude Opus 4.6.

Informed by the testing described in this system card, we have deployed Claude Opus 4.6 under the AI Safety Level 3 Standard.

### 1.1 Model training and characteristics

#### 1.1.1 Training data and process

Claude Opus 4.6 was trained on a proprietary mix of publicly available information from the internet up to May 2025, non-public data from third parties, data provided by data-labeling services and paid contractors, data from Claude users who have opted in to have their data used for training, and data generated internally at Anthropic. Throughout the training process we used several data cleaning and filtering methods including deduplication and classification.

We use a general-purpose web crawler to obtain data from public websites. This crawler follows industry-standard practices with respect to the “robots.txt” instructions included by website operators indicating whether they permit crawling of their site’s content. We do<!-- p.11 --> not access password-protected pages or those that require sign-in or CAPTCHA verification. We conduct due diligence on the training data that we use. The crawler operates transparently; website operators can easily identify when it has crawled their web pages and signal their preferences to us.

After the pretraining process, Claude Opus 4.6 underwent substantial post-training and fine-tuning, with the intention of making it a helpful, honest, and harmless[^1] assistant. This involved a variety of techniques including reinforcement learning from human feedback (RLHF) and reinforcement learning from AI feedback.

#### 1.1.2 Extended and adaptive thinking modes

Claude Opus 4.6 retains “extended thinking mode”—the ability to spend more time reasoning through a request compared to its default thinking mode, where it provides an answer more rapidly. The details of extended thinking mode and the “thought process” text it produces are provided in [system cards](https://www.anthropic.com/system-cards) *passim*.

In a new “adaptive thinking” mode, available for API customers, Claude can now calibrate its own depth of reasoning depending on the specifics of the task at hand. This interacts with the model’s “effort” parameter: at default (high) levels of effort, the model will use extended thinking on most queries, but adjusting effort levels can make the model more or less selective as to when extended thinking mode is engaged. The effort parameter itself has now been updated to have four settings: low, medium, high, and max. Developers can experiment with these modes to find the appropriate level of cost, speed, and intelligence for a given task or project.

#### 1.1.3 Crowd workers

Anthropic partners with data work platforms to engage workers who help improve our models through preference selection, safety evaluation, and adversarial testing. Anthropic will only work with platforms that are aligned with our belief in providing fair and ethical compensation to workers, and committed to engaging in safe workplace practices regardless of location, following our crowd worker wellness standards detailed in our Inbound Services Agreement.

#### 1.1.4 Usage policy

Anthropic’s [Usage Policy](https://www.anthropic.com/legal/aup) details prohibited uses of our models as well as our requirements<!-- p.12 --> for uses in high-risk and other specific scenarios.

### 1.2 Release decision process

#### 1.2.1 Overview

For Claude Opus 4.6, we implemented ASL-3 (AI Safety Level 3) protections based on the model’s demonstrated capabilities. Opus 4.6 showed strong performance across many evaluations, as discussed in [Section 2](#2-capabilities) (among other sections) below, and thus warranted a comprehensive assessment as defined in our [Responsible Scaling Policy](https://www.anthropic.com/news/announcing-our-updated-responsible-scaling-policy) (RSP).

#### 1.2.2 Iterative model evaluations

We conducted evaluations throughout the training process to better understand how catastrophic risk-related capabilities evolved over time. We tested multiple different model snapshots (that is, models from various points throughout the training process):

- Multiple “helpful, honest, and harmless” snapshots for Claude Opus 4.6 (i.e. models that underwent broad safety training);
- Multiple “helpful-only” snapshots for Claude Opus 4.6 (i.e. models where safeguards and other harmlessness training were removed); and
- The final release candidate for the model.

For agentic evaluations we sampled from each model snapshot multiple times.

As with previous Claude 4 models, we observed that different snapshots showed varying strengths across the domains of concern addressed by the RSP, with some performing better in CBRN (Chemical, Biological, Radiological, and Nuclear) evaluations, and others better in cyber or autonomy evaluations. Taking a conservative approach, we compiled all scores achieved by any model snapshot into our final capabilities assessment.

We generally present results from the final, deployed model unless otherwise specified, though some examples of particular model behaviors are from earlier snapshots and many of our dangerous capability evaluations measure whichever snapshot scored highest.

#### 1.2.3 AI Safety Level determination process

As outlined in our RSP framework, our standard capability assessment involves multiple distinct stages. First the Bio, Cyber, and newly-formed Takeoff Intel (TI) teams evaluate the<!-- p.13 --> model for specific capabilities and summarize their findings in a report; this is then independently reviewed and critiqued by our Alignment Stress Testing team.

The Capabilities Report and the feedback from the Alignment Stress Testing team were submitted to the Responsible Scaling Officer and CEO, who made the ASL determination. For this assessment, we evaluated multiple model snapshots and made our final determination based on both the capabilities of the production release candidates and trends observed during training. Throughout this process, we continued to gather evidence from multiple sources, including automated evaluations, uplift trials, third-party expert red teaming, and third-party assessments. We then consulted on the final evaluation results with external experts. At the end of the process, Takeoff Intel issued a final version of the Capability Report and Alignment Stress Testing provided its feedback on that report. Consistent with our RSP, the Responsible Scaling Officer and CEO made the ultimate determination on the required ASL Standards.

Based on these assessments, we have decided to release Claude Opus 4.6 under the ASL-3 Standard. For more information on the requirements for these ASL Standards, please see the [Responsible Scaling Policy](https://www-cdn.anthropic.com/872c653b2d0501d6ab44cf87f43e1dc4853e4d37.pdf) and our report on [activating ASL-3 protections](https://www.anthropic.com/activating-asl3-report).

Similarly to Claude Opus 4.5, the ASL determination for autonomous AI R&D risks required careful judgment. Opus 4.6 has roughly reached the pre-defined thresholds we set for straightforward ASL-4 rule-out based on benchmark tasks. Thus the rule-out in this case is primarily informed by qualitative impressions of model capabilities for complex, long-horizon tasks and the results of a survey of Anthropic employees (described in [Section 8.3.1](#831-internal-model-use-survey) below). We may build more tasks to test capabilities in the long-horizon regime, but evaluations of model capabilities may also need to depend more on expert judgments, as they already do for other risks via expert red-teaming and uplift trials.

In the system card for Claude Opus 4.5, we committed to writing sabotage risk reports that meet the AI R&D-4 RSP standard for all future frontier models exceeding Opus 4.5’s capabilities, so as not to rely on difficult and subjective assessments of model capabilities like the one above for compliance with the RSP. As such, we have prepared a Sabotage Risk Report assessing sabotage-related risks posed by Claude Opus 4.6 and the safeguards we have in place to address them, which will be published shortly after the launch of Opus 4.6. (Update 2/10/26: Read the Sabotage Risk Report [here](https://anthropic.com/claude-opus-4-6-risk-report).)

#### 1.2.4 Conclusions

Our determination is that Claude Opus 4.6 does not cross either the AI R&D-4 or the CBRN-4 capability threshold. However, we repeat what we wrote in the [Claude Opus 4.5 System Card](https://www-cdn.anthropic.com/bf10f64990cfda0ba858290be7b8cc6317685f47.pdf):

<!-- p.14 -->

> “confidently ruling out these thresholds is becoming increasingly difficult. This is in part because the model is approaching or surpassing high levels of capability in our “rule-out” evaluations (early proxies of each threshold). In addition, parts of the AI R&D-4 and CBRN-4 thresholds have fundamental epistemic uncertainty or require more sophisticated forms of measurement.”

##### 1.2.4.1 On autonomy risks

Models that cross the AI R&D-4 capability threshold, must have “the ability to fully automate the work of an entry-level, remote-only Researcher at Anthropic.” This is a very high threshold—it is not merely a stand-in for “a model that can do most of the short-horizon tasks that an entry-level researcher can do”, and requires robust, long-horizon competence. None of the 16 internal survey participants believed Opus 4.6 could fully automate entry-level remote-only research or engineering roles at Anthropic given current or near-future elicitation and scaffolding (despite the model exceeding most of the thresholds for short-horizon tasks on which it was tested).

As we explained for Claude Opus 4.5, we believe that Opus 4.6 would not display the broad, coherent, collaborative problem-solving skills of a remote-only research engineer at Anthropic, even if given the same information and access. However, it is plausible that models equipped with highly effective scaffolding may be close to this AI R&D-4 threshold. Indeed, some survey respondents felt this would already be true of Opus 4.6 given sufficiently powerful scaffolding and tooling. One data point to support this is the exceptional score in one of our automated evaluations (described further in [Section 8.3.3.1](#8331-kernels-task)), where Opus 4.6 equipped with an experimental scaffold achieved over twice the performance of our standard scaffold.

Once models cross the AI R&D-4 threshold, our RSP commits us to developing an affirmative case that identifies the most immediate and relevant risks from models pursuing misaligned goals and explains how we have mitigated those risks to acceptable levels. This is one of the two safeguards AI R&D-4 requires, the other being ASL-3 security, under which Claude Opus 4.6 is deployed. Given the uncertainty around whether this threshold has been reached, and consistent with our commitment during the launch of Claude Opus 4.5, we have prepared and will shortly publish a Sabotage Risk Report for Claude Opus 4.6. (Update 2/10/26: Read the Sabotage Risk Report [here](https://anthropic.com/claude-opus-4-6-risk-report).)

##### 1.2.4.2 On chemical, biological, radiological, and nuclear (CBRN) risks

Claude Opus 4.6 performed better than Claude Opus 4.5 and Claude Sonnet 4.5 across a suite of biology tasks designed to test factual knowledge, reasoning, applied skillsets, and creativity. In an expert uplift trial, Opus 4.6 was slightly less helpful to participants than<!-- p.15 --> Opus 4.5, leading to slightly lower uplift scores and slightly more critical errors. It still produced critical errors that yielded non-viable protocols. Thus, we judge that Claude Opus 4.6 does not cross the CBRN-4 threshold.

As we noted for the previous model, this is an indicator of general model progress where, like in the case of autonomy, a clear rule-out of the next capability threshold may soon be difficult or impossible under the current regime. Also as with the previous model, the CBRN-4 rule-out is less clear for Opus 4.6 than we would like. Given our limited understanding of the necessary components of the threat model, we still have a substantial degree of uncertainty about the rule-out. Partly because of information access restrictions, we have a limited understanding of the threat actors, the relevant capabilities, and how to map those capabilities to the risk they may create in the real world.

For this reason, we continue to prioritize further investment into threat models, evaluations, tests, and safeguards that will help us make more informed judgments about the CBRN-4 threshold.

##### 1.2.4.3 On cyber risks

The RSP does not define a formal capability threshold for cyber risks at any AI Safety Level. However, Claude Opus 4.6 has saturated all of our current cyber evaluations, achieving ~100% on Cybench (pass@30) and 66% on CyberGym (pass@1). Internal testing demonstrated qualitative capabilities beyond what these evaluations capture, including signs of capabilities we expected to appear further in the future and that previous models have been unable to demonstrate.

The saturation of our evaluation infrastructure means we can no longer use current benchmarks to track capability progression or provide meaningful signals for future models. We are prioritizing investment in harder evaluations and enhanced monitoring for cyber misuse, even in the absence of formal RSP thresholds.

##### 1.2.4.4 On evaluation integrity under time pressure

We also want to be transparent about a structural challenge in evaluating increasingly capable models: the evaluation process itself increasingly relies on our models. For Claude Opus 4.6, we used the model extensively via Claude Code to debug its own evaluation infrastructure, analyze results, and fix issues under time pressure. This creates a potential risk where a misaligned model could influence the very infrastructure designed to measure its capabilities. We do not believe this presented a significant risk with Opus 4.6, since we believe models trained under our current standard practices are unlikely to have dangerous coherent misaligned goals, and since we found no evidence of dangerous coherent<!-- p.16 --> misaligned goals in Opus 4.6, Nevertheless, we find it important to acknowledge the dynamic. As models become more capable and development timelines remain compressed, teams may accept code changes they don’t fully understand, or rely on model assistance for tasks that affect evaluation integrity. This is a risk we are actively monitoring and for which we are developing mitigations.
[^1]: Askell, A., et al. (2021). A general language assistant as a laboratory for alignment. arXiv:2112.00861. [https://arxiv.org/abs/2112.00861](https://arxiv.org/abs/2112.00861)

