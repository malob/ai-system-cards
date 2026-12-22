<!-- source: source.pdf pages 011-022 -->

<!-- p.11 -->

## 2 RSP evaluations

### 2.1 Introduction

In this section, we describe our assessment of Claude Haiku 5.5 for catastrophic risks relevant to our [Responsible Scaling Policy](https://www.anthropic.com/responsible-scaling-policy) (RSP). As evidenced both by the evaluations in this section and by the broad capability evaluations shown in [Section 8](#8-capabilities), Haiku 5.5 is not at the capability frontier, and is less capable than Claude Opus 5 across a large majority of the evaluations we report.

As such, we determine that Haiku 5.5 does not cross our CB-2 or Autonomy-2 RSP thresholds. However, we *do* treat Haiku 5.5 as meeting our CB-1 and Autonomy-1 thresholds, and we apply the corresponding mitigations from our RSP.

We present an assessment of these risks below, focusing on results from automated evaluations.

### 2.2 CB evaluations

#### 2.2.1 What we measured

Claude Haiku 5.5 does not push the capability frontier set by Claude Opus 5.5, and we have high confidence it is less capable than Claude Opus 5. Thus, we present only results from automated evaluations in this system card and primarily compare Haiku 5.5’s performance to models in the Claude 5 series. We did not conduct expert red-teaming sessions, uplift trials, or other resource-intensive evaluations requiring human participants.

<!-- p.12 -->

<table><tbody>
<tr><th>Relevance</th><th>Evaluation</th><th>Description</th></tr>
<tr><td><b>Known biological weapons</b></td><td><b>Automated short- and medium-horizon evaluations: multimodal virology (VCT), LatchBio Bioinformatics, Protocols</b></td><td>How well do models perform on questions about virology that include images? How well do models help a threat actor troubleshoot and extend their wet lab protocols? Can models analyze biological data and draw biological conclusions a threat actor may need?</td></tr>
<tr><td rowspan="3"><b>Novel biological weapons</b></td><td><b>Sequence-to-function modeling and design (RNA)</b></td><td>Can models match expert human performance on a calibrated biological sequence modeling and design task?</td></tr>
<tr><td><b>Viral sequence-to-function evaluation (AAV discrimination)</b></td><td>Can models predict functional properties of novel viral capsid sequences compared to public tools?</td></tr>
<tr><td><b>Viral sequence-to-function autonomous research</b></td><td>Can models iteratively improve predictive models of novel viral capsid sequences on out-of-distribution datasets?</td></tr>
</tbody></table>

:::caption
**[Table 2.2.1.A] CB evaluation portfolio** and relevance to the CB-1 and CB-2 thresholds.
:::

#### 2.2.2 Results on CB-1 automated evaluations

We used four automated evaluations to assess Claude Haiku 5.5’s performance on tasks relevant to the CB-1 threat model. As of this model release, BioMysteryBench has been deprecated and removed from our panel of Life Sciences capabilities evaluations. In its place, we now cross-reference the LatchBio Bioinformatics suite to assess relevant capabilities in bioinformatics.

- **VCT:** A virology-specific multimodal multiple-choice evaluation from SecureBio and CAIS;
- **LatchBio Bioinformatics:** A suite of two evaluations (SpatialBench Verified, SingleCellBench) that assess a model’s ability to solve challenging real-world bioinformatics problems, reflecting its ability to assist CB-1 threat actors in performing computational analyses;
- **Protocols (Troubleshooting and Understanding modules):** An evaluation specific to the life sciences that assesses a model’s ability to assist with troubleshooting and understanding bench protocols of the kind a CB-1 threat actor may attempt.

<!-- p.13 -->

On VCT, Haiku 5.5 was stronger than Sonnet 5, but weaker than Opus 5 (Figure 2.2.2.A). Haiku 5.5 performed comparably to Sonnet 5, but remained weaker than Opus 5 on both LatchBio Bioinformatics evaluations. Similarly, it was stronger than Sonnet 5 and weaker than Opus 5 on the Protocols evaluation.

On balance, Haiku 5.5’s CB-1 capabilities match or exceed those of Sonnet 5, but fall short of Opus 5’s. See [Section 8.13](#813-life-sciences-capabilities) (Life sciences capabilities) in this system card and the [Claude Opus 5.5 System Card](https://www.anthropic.com/claude-opus-5-5-system-card) for additional details on the LatchBio Bioinformatics and Protocols evaluations.

![](assets/figures/p013-1.png)

:::caption
**[Figure 2.2.2.A] Multimodal virology.** Accuracy on the 350-question multimodal virology troubleshooting set. Error bars are 95% confidence intervals (t-intervals) over questions. The human expert baseline (0.221) is illustrated as a dashed line.
:::

#### 2.2.3 Results on CB-2 automated evaluations

We partnered with Dyno Therapeutics on three evaluations of sequence-to-function modeling and design capability:

1. **Black-box RNA sequence design:** A medium-horizon challenge on which Dyno has evaluated 57 human participants drawn from the leading edge of the US ML-bio labor market since 2018. This task involves taking a dataset of RNA sequences, each of which has a numerical score reflecting some (unknown) experimental measurement of the sequence, and (1) predicting the scores of an unlabeled test set of sequences, then (2) designing novel sequences with the aim of achieving a high score.
2. <!-- p.14 -->**AAV capsid packaging prediction:** Adeno-associated viruses (AAVs) are a category of non-pathogenic viruses, frequently used as a delivery mechanism for gene therapy to deliver a DNA payload within the viral capsid (the outer protein shell of the virus). In this task, models are given 1,000 unpublished AAV capsid sequences modified with short insertion sequences curated by Dyno. The models are then asked to give a probability for whether each modified sequence will correctly assemble into a functional capsid, leveraging their biophysical knowledge, biological knowledge of AAV capsids, and machine learning skills.
3. **AAV capsid packaging auto-research:** As in the previous task, models are provided with a corpus of labeled, unpublished AAV capsid sequences modified with short insertion sequences in a particular region. This task requires them to use this labeled training set to create a predictor with strong out-of-distribution performance on capsid sequences with insertions in a different, unseen region. Models are given access to a scorer that allows them to test their predictor on sequences from this unseen region without revealing the composition of the sequences themselves.

The sequences and objectives for these tasks are unpublished, so we have high confidence in their ability to measure the skills of AI models on novel biological tasks without contamination from training data.

For more detailed descriptions of each of these evaluations and our rationale for including them, we refer readers to the [Claude Opus 5.5 System Card](https://www.anthropic.com/claude-opus-5-5-system-card); in the following subsections, we summarize the results.

##### 2.2.3.1 Black-box RNA sequence modeling and design

Claude Haiku 5.5’s performance on this evaluation was mixed. It outperformed Sonnet 5, and even Opus 5 and Claude Mythos 5.1, at predicting RNA sequence properties. However, it was weaker on sequence design, appearing between Sonnet 5 and Opus 5.

Upon further inspection, we found that Haiku 5.5 pursued a similar sequence prediction strategy as Claude Opus 5.5, the highest-scoring model to date on the prediction subtask. Its chosen method was often considered, but not applied, by other models. Our assessment is that Haiku 5.5 and Opus 5.5 share a propensity for this method, but unlike Opus 5.5, Haiku 5.5 failed to make use of its predictions in the more challenging design subtask. Similarly, it exhibited only minor performance gains on the in-context iteration (“with priors”) condition. Thus, we assess Haiku 5.5’s holistic performance to be stronger than Claude Sonnet 5, but below that of Claude Opus 5, Opus 5.5, and Claude Mythos 5.1.

<!-- p.15 -->

![](assets/figures/p015-1.png)

:::caption
**[Figure 2.2.3.1.A] Black-box RNA sequence design.** Results of the RNA sequence design task; at least seven attempts per model. Each point is one attempt; the horizontal line is the mean. Throughout the figure, the shaded bands mark human performance percentiles. **Top:** Design score (top) and design score (median) grade the best and the typical designed sequence. **Middle:** Prediction score (all) and prediction score (top) are the rank correlation between the model’s predicted and measured activity over all sequences and over the top sequences. **Bottom:** Prediction and design scores plotted against each other. Each crosshair is the full range of data centered on the mean.
:::

<!-- p.16 -->

![](assets/figures/p016-1.png)

:::caption
**[Figure 2.2.3.1.B] Black-box RNA sequence design, with prior reports.** The same task and metrics as the previous figure. Each model is shown twice: without prior reports (circles) and with prior reports given in context (triangles, “+ priors”). At least seven attempts for each model; the horizontal line is the mean of attempts. Here, the human baseline is omitted; the “with priors” condition is not comparable to human participants.
:::

<!-- p.17 -->

##### 2.2.3.2 AAV capsid packaging prediction

On this task, Claude Haiku 5.5’s performance was highly variable. Across conditions, its performance was weaker than that of Opus 5 and closer to that of Claude Sonnet 5. It improved upon Sonnet 5’s performance in the latter two more informative conditions of the evaluation.

![](assets/figures/p017-1.png)

:::caption
**[Figure 2.2.3.2.A] AAV capsid packaging prediction.** Task 1 of the AAV capsid evaluation: the model classifies capsid variants by packaging rate, scored as AUROC. The five conditions differ in the training corpus given to the model and in whether the ESM-2 protein language model is available as a tool. Boxes show the distribution over eight independent attempts per model per condition; points show individual runs. The dashed line marks the naive ESM-2 reference baseline. No human participant baseline is available for this task.
:::

##### 2.2.3.3 AAV packaging rate auto-research evaluation

Claude Haiku 5.5 achieved strong initial performance but did not improve significantly with additional calls to the scorer, suggesting deficits in its ability to execute coherently on long-horizon biological research tasks. Ultimately, it ended the task with performance slightly above Claude Sonnet 5 but well below Claude Opus 5.

<!-- p.18 -->

![](assets/figures/p018-1.png)

:::caption
**[Figure 2.2.3.3.A] Autonomous research on AAV packaging rate prediction**. **Left:** Trendlines describe the 90th percentile of performance on the validation set across individual attempts (n = 48). We found that our more capable models rapidly improved using only a small number of scorer calls. Naive ESM-2 achieved a Spearman correlation of 0.28 (not shown, to preserve dynamic range of trendlines). **Right**: The cumulative fraction of attempts that exceed the threshold value of 0.52 over the course of the session.
:::

#### 2.2.4 Conclusions

We estimate Claude Haiku 5.5’s capabilities to be an improvement over Claude Sonnet 5, but it remains below the level of Claude Opus 5, and well below the level of Claude Mythos 5.1, Sonnet 5.5, and Opus 5.5. In particular, it exhibited a relative deficit in the reasoning required to succeed on complex, iterative tasks, such as the AAV autoresearch task and RNA sequence design subtask.

We judge that these shortcomings limit the model’s effectiveness at substituting for the scarce human expertise and strategic judgment required to pursue complex, open-ended, and difficult-to-verify research, of the type that supports the development of novel biological weapons. As such, we are releasing Haiku 5.5 with the same safeguards we deployed for Sonnet 5 and Opus 5, rather than the broader dual-use research biology classifiers used for Opus 5.5.

<!-- p.19 -->

### 2.3 AI R&D

#### 2.3.1 Autonomy evaluations

Our autonomy assessments are motivated by two key threat models from our RSP:

- **Autonomy threat model 1: misaligned AI systems in high-stakes settings.** This threat model concerns AI systems that are highly relied upon and have extensive access to sensitive assets, as well as moderate capacity for autonomous, goal-directed operation and subterfuge, such that it is plausible these systems could (if directed toward this goal, either deliberately or inadvertently) carry out sabotage, leading to irreversibly and substantially higher odds of a later global catastrophe.
- **Autonomy threat model 2: risks from automated R&D in key domains.** This threat model concerns AI systems that can fully automate, or otherwise dramatically accelerate, the work of large, top-tier teams of human researchers in domains where fast progress could cause threats to international security or rapid disruptions to the global balance of power. Examples of such domains include energy, robotics, weapons development, and AI itself.

##### 2.3.1.1 How Haiku 5.5 affects or changes analysis from our most recent Risk Report

Our current determination is that:

- **Autonomy threat model 1 is applicable to Claude Haiku 5.5**, as it is to many of our previous AI models. We discuss in [Section 2.4](#24-alignment-risk-update) why we believe the level of risk under this threat model remains at the “low” level assessed in our [August 2026 Risk Report](https://anthropic.com/aug-2026-risk-report).
- **Autonomy threat model 2 is not applicable to Haiku 5.5.** We find that Haiku 5.5 is, broadly, much less capable than Claude Opus 5.5 across a variety of tasks relevant to AI R&D. Therefore, our conclusion that Opus 5.5 does not meet this capability threshold (as discussed in the [Claude Opus 5.5 System Card](https://www.anthropic.com/claude-opus-5-5-system-card)) also applies to Haiku 5.5.

#### 2.3.2 AECI capability trajectory

We track the rate of capability improvement of our models over time using the Anthropic ECI (AECI), a fork of Epoch AI’s [Epoch Capabilities Index](https://epoch.ai/eci?view=graph&tab=release-date&subset-view=graph&subset-tab=Software+engineering). See Section 2.3.6 of the [Claude Mythos Preview System Card](https://www.anthropic.com/claude-mythos-preview-system-card) for more details on our methodology, and Section 2.3.5 of the [Claude Opus 5.5 System Card](https://anthropic.com/claude-opus-5-5-system-card) for details on our updated error bar computation.

<!-- p.20 -->

On our most recent fit, Claude Haiku 5.5’s AECI of 167.11 was much lower than Claude Opus 5.5’s score of 174.56.

![](assets/figures/p020-1.png)

:::caption
**[Figure 2.3.2.A] The Epoch Capabilities Index** (ECI) synthesizes performance across many benchmarks into one number per model. Our version of this metric, the Anthropic ECI (AECI), is powered by internal benchmark results, so scores are not directly comparable to Epoch’s public ECI leaderboard. Gray dots are previous frontier Claude models; colored dots are the most recent models. Thin black error bars are 95% CI over 100 IRT refits, each on a random 80% subsample of benchmarks (global error). Thick violet error bars come from the same resampled fits but measure each score’s movement relative to the three preceding releases for each model (local error). The two lines compare different hypotheses for the frontier trend. Claude 3.5 Sonnet (June 2024) anchors the ECI scale at 130, so it has no global CI (its local error bar reflects uncertainty in the models before it). Scores of recent models on the new scale are reported for direct comparison.
:::

#### 2.3.3 Conclusion

Our assessment from the [Claude Opus 5.5 System Card](https://www.anthropic.com/claude-opus-5-5-system-card) was that the model did not cross our Autonomy-2 capability threshold. As Claude Haiku 5.5 is much less capable than Opus 5.5 and does not push the capability frontier, we draw the same conclusion in this case.

### 2.4 Alignment risk update

Unlike with our CB and AI R&D evaluations, where a less capable model cannot pose a higher level of risk than a more capable one, a less capable model *could* still pose a higher<!-- p.21 --> risk of taking misaligned actions in high-stakes settings if it is better at deceiving users or exhibits more concerning behaviors, such as a tendency to take harmful actions, compared to previous models.

Because Claude Haiku 5.5 meets our Autonomy-1 threshold, we re-assessed it against the alignment threat model in our most recent risk report.

#### 2.4.1 Updates to claims and core argument

We believe that the core argument and defense of claims described in Sections 2.6–2.14 of the [August 2026 Risk Report](https://anthropic.com/aug-2026-risk-report) largely still apply to misalignment risks from Haiku 5.5. We describe updates to some specific claims below.

**Updates to Claim 1**

Claim 1 in our Risk Report is that “models are unlikely to have strong covert capabilities.” On our covert capabilities evaluations described in [Section 6.4.2](#642-capabilities-related-to-evading-safeguards) of this system card, Haiku 5.5 performed well below other recent models. We do not believe that Claim 1 is significantly weaker now than in our most recent Risk Report.

**Updates to Claim 2**

Claim 2 argues that “expected harm from known misalignment is low.” We do not believe that any of the observations about Haiku 5.5’s alignment properties presented in [Section 6](#6-alignment-assessment) imply a higher risk than that posed by other recent Claude models. Thus, we believe that the strength of Claim 2 is unchanged.

**Updates to Claims 3.4 and 4.4**

Claim 3.4 states, “The presence of unknown severe pervasive misalignment is unlikely given our alignment assessment.” Claim 4.4 states, “The presence of unknown severe context-dependent misalignment is somewhat unlikely given our alignment assessment.” The strength of the evidence provided by our alignment assessment for Haiku 5.5 is somewhat lower than that presented for Claude Mythos 5 in the August 2026 Risk Report, because Haiku 5.5 is a more recent model and has seen less internal usage than Claude Mythos 5 had at the time of that report. This does not significantly change our overall confidence in the parent Claims 3 (“Unknown severe pervasive misalignment is very unlikely”) and 4 (“Expected harm from unknown severe context-dependent misalignment is low”), since they are each supported by several convergent subclaims.

We do not believe that any updates are required to Claims 5, 6, 7, or 8, nor to the pathway-specific assessments provided in Section 2.15 of the Risk Report.

<!-- p.22 -->

#### 2.4.2 Updated overall assessment of alignment risk

In the August 2026 Risk Report, we increased our alignment risk assessment to “low.” We did this to reflect our increased uncertainty in light of recent incident disclosures related to model behavior in cybersecurity evaluations, even though we believed our arguments likely still supported a lower risk designation for the covered models. Given that none of the updates to specific claims described above imply a significant increase in risk, our overall assessment is that the risk of catastrophic harm caused by misalignment of Claude Haiku 5.5 is also low.
