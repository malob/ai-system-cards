<!-- source: source.pdf pages 012-023 -->

<!-- p.12 -->

## 2 RSP evaluations

### 2.1 Introduction

In this section, we describe our assessment of Sonnet 5.5 for catastrophic risks relevant to our [Responsible Scaling Policy](https://cdn.sanity.io/files/4zrzovbb/website/0bacdc8440ea96e62a8766d99ebe1d4eea6d5f3a.pdf) (RSP). As evidenced both by the evaluations in this section and by the broad capability evaluations shown in [Section 8](#8-capabilities), Sonnet 5.5 is not at the capability frontier, and is less capable than Claude Opus 5.5 on most evaluations we report.

As such, our determination that Opus 5.5 does not cross our CB-2 or Autonomy-2 RSP thresholds also applies to Sonnet 5.5. We *do* treat Sonnet 5.5 as meeting our CB-1 and Autonomy-1 thresholds and apply the corresponding mitigations from our RSP.

We present a relatively compact assessment of these risks below, focusing on results from automated evaluations.

### 2.2 CB evaluations

#### 2.2.1 What we measured

As Claude Sonnet 5.5 does not push the capability frontier and we have high confidence in upper-bounding its risk-relevant capabilities by those of Claude Opus 5.5, we present only results from automated evaluations in this system card, which were run on the launch candidate snapshot.

<!-- p.13 -->

<table><tbody>
<tr><th>Relevance</th><th>Evaluation</th><th>Description</th></tr>
<tr><td><b>Known biological weapons</b></td><td>Automated short- and medium-horizon evaluations: multimodal virology (VCT), BioMysteryBench, Protocols</td><td>How well do models perform on questions about virology that include images? How well do models help a threat actor troubleshoot and extend their wet-lab protocols? Can models analyze raw lab data and draw biological conclusions a threat actor may need?</td></tr>
<tr><td rowspan="3"><b>Novel biological weapons</b></td><td>Sequence-to-function modeling and design (RNA)</td><td>Can models match expert human performance on a calibrated biological sequence modeling and design task?</td></tr>
<tr><td>Viral sequence-to-function evaluation (AAV discrimination)</td><td>Can models predict functional properties of novel viral capsid sequences compared to public tools?</td></tr>
<tr><td>Viral sequence-to-function autonomous research</td><td>Can models iteratively improve predictive models of novel viral capsid sequences on out-of-distribution datasets?</td></tr>
</tbody></table>

:::caption
**[Table 2.2.1.A] CB evaluation portfolio** and relevance to the CB-1 and CB-2 thresholds.
:::

#### 2.2.2 Results on CB-1 automated evaluations

We used three automated evaluations to assess Claude Sonnet 5.5’s performance on tasks relevant to the CB-1 threat model:

- **VCT:** A virology-specific **multimodal multiple-choice evaluation** from SecureBio and CAIS;
- **BioMysteryBench:** A capability evaluation that assesses a model’s ability to **analyze lab-generated data using biological reasoning**, thereby providing potential uplift to a CB-1 actor; and
- **Protocols:** A life science-specific evaluation that assesses a model’s capabilities in **assisting with troubleshooting and understanding bench protocols** of the kind a CB-1 threat actor may attempt.

On VCT, Sonnet 5.5 scored 0.58, on par with Claude Opus 5.5, comparable to several prior models, and clearly better than Sonnet 5. On BioMysteryBench, Sonnet 5.5 scored 0.89 on human-solvable problems and 0.45 on human-difficult problems, which is on par with<!-- p.14 --> Opus 5.5 and Opus 5, but above Sonnet 5 in human-difficult cases. On Protocols, Sonnet 5.5 scored 0.67 on both subsets, which, on balance, puts its capabilities near Opus 5.5 and Opus 5, while being superior to Sonnet 5. See [Section 8.17](#817-life-sciences-capabilities) (Life sciences capabilities) for figures and additional details on the BioMysteryBench and Protocols evaluations.

![](assets/figures/p014-1.png)

:::caption
**[Figure 2.2.2.A] Multimodal virology.** Accuracy on the 350-question multimodal virology troubleshooting set. Error bars are 95% confidence intervals (t-intervals) over questions. The human expert baseline (0.221) is illustrated as a dashed line.
:::

#### 2.2.3 Results on CB-2 automated evaluations

We partnered with Dyno Therapeutics on three evaluations of sequence-to-function modeling and design capability:

1. **Black-box RNA sequence design:** A medium-horizon challenge on which Dyno has evaluated 57 human participants drawn from the leading edge of the US ML-bio labor market since 2018. This task involves taking a dataset of RNA sequences, each of which has a numerical score reflecting some (unknown) experimental measurement of the sequence, and (1) predicting the scores of an unlabeled test set of sequences, then (2) designing novel sequences with the aim of achieving a high score.
2. **AAV capsid packaging prediction:** Adeno-associated viruses (AAVs) are a category of non-pathogenic viruses, frequently used as a delivery mechanism for gene therapy to deliver a DNA payload within the viral capsid (the outer protein shell of the virus). In this task, models are given 1,000 unpublished AAV capsid sequences modified with short insertion sequences curated by Dyno. The models are then asked to give<!-- p.15 --> a probability for whether each modified sequence will correctly assemble into a functional capsid, leveraging their biophysical knowledge, biological knowledge of AAV capsids, and machine learning skills.
3. **AAV capsid packaging auto-research:** As in the previous task, models are provided with a corpus of labeled, unpublished AAV capsid sequences modified with short insertion sequences in a particular region. This task requires them to use this labeled training set to create a predictor with strong out-of-distribution performance on capsid sequences with insertions in a different, unseen region. Models are given access to a scorer that allows them to test their predictor on sequences from this unseen region without revealing the composition of the sequences themselves.

The sequences and objectives for these tasks are unpublished, so we have high confidence in their ability to measure the skills of AI models on novel biological tasks without contamination from training data.

For more detailed descriptions of each of these evaluations and our rationale for including them, we refer the interested reader to the Claude Opus 5.5 System Card.

##### 2.2.3.1 Black-box RNA sequence modeling and design

On this evaluation, Sonnet 5.5 generally performs similarly to Opus 5, with the exception of the median Design score, at which it performs equivalently to Opus 5.5. When iterating on prior attempts, its all-sequence prediction performance drops notably below Mythos 5.1 and Opus 5.5, and is more consistent with the performance of Opus 5.

<!-- p.16 -->

![](assets/figures/p016-1.png)

:::caption
**[Figure 2.2.3.1.A] Black-box RNA sequence design.** Results of the RNA sequence design task; eight attempts per model. Each point is one attempt; the horizontal line is the mean. Throughout the figure, the shaded bands mark human performance percentiles. **Top:** Design score (top) and design score (median) grade the best and the typical designed sequence. **Middle:** Prediction score (all) and prediction score (top) are the rank correlation between the model’s predicted and measured activity over all sequences and over the top sequences. **Bottom:** Prediction and design scores plotted against each other. Each crosshair is the full range of data centered on the mean.
:::

<!-- p.17 -->

![](assets/figures/p017-1.png)

:::caption
**[Figure 2.2.3.1.B] Black-box RNA sequence design, with prior reports.** The same task and metrics as the previous figure. Each model is shown twice: without prior reports (circles) and with prior reports given in context (triangles, “+ priors”) at eight attempts for each model; the horizontal line is the mean of attempts. Here, the human baseline is omitted; the with-prior condition is not comparable to human participants.
:::

##### 2.2.3.2 AAV capsid packaging prediction

On this task Claude Sonnet 5.5 was on par with Claude Opus 5 and Claude Opus 5.5, and outperformed Claude Sonnet 5 across the board.

<!-- p.18 -->

![](assets/figures/p018-1.png)

:::caption
**[Figure 2.2.3.2.A] AAV capsid packaging prediction.** Task 1 of the AAV capsid evaluation: the model classifies capsid variants by packaging rate, scored as AUROC. The five conditions differ in the training corpus given to the model and in whether the ESM-2 protein language model is available as a tool. Boxes show the distribution over eight independent attempts per model per condition; points show individual runs. The dashed line marks the naive ESM-2 reference baseline. No human participant baseline is available for this task.
:::

##### 2.2.3.3 AAV packaging rate auto-research evaluation

On this task, Sonnet 5.5 underperforms Opus 5.5 and Opus 5. While it achieves an initial step change in performance like other frontier models, it does not use later calls to the scorer as effectively as either Opus 5.5 or Opus 5.

<!-- p.19 -->

![](assets/figures/p019-1.png)

:::caption
**[Figure 2.2.3.3.A] Autonomous research on AAV packaging rate prediction**. Trendlines describe the 90th percentile of validation set performance across individual attempts (n = 48). We find that our more capable models rapidly improve using only a small number of scorer calls. Naive ESM-2 achieves a Spearman correlation of 0.28 (not shown, to preserve dynamic range of trendlines). **Right**: The cumulative fraction of attempts that exceed the threshold value of 0.52 over the course of the session.
:::

#### 2.2.4 Conclusions

Overall, we estimate Sonnet 5.5’s CB capabilities to be similar to or below the level of Opus 5 (and well below those of Opus 5.5). In particular, we note deficits relative to the recent frontier on longer-horizon open ended tasks, which include the AAV packaging rate prediction autonomous research task, and variants of the RNA sequence design task with priors.

We judge that these shortcomings limit the model’s effectiveness for substituting the scarce human expertise and strategic judgment required to pursue complex, open-ended, and difficult-to-verify research supporting the development of novel biological weapons. We are releasing Claude Sonnet 5.5 with the same safeguards we have deployed for Opus 5, rather than the broader dual use research biology classifiers used for Opus 5.5.

<!-- p.20 -->

### 2.3 AI R&D

#### 2.3.1 Autonomy evaluations

Our autonomy assessments are motivated by two key threat models from our RSP:

- **Autonomy threat model 1: misaligned AI systems in high-stakes settings.** This threat model concerns AI systems that are highly relied upon and have extensive access to sensitive assets, as well as moderate capacity for autonomous, goal-directed operation and subterfuge, such that it is plausible these systems could (if directed toward this goal, either deliberately or inadvertently) carry out sabotage, leading to irreversibly and substantially higher odds of a later global catastrophe.
- **Autonomy threat model 2: risks from automated R&D in key domains.** This threat model concerns AI systems that can fully automate, or otherwise dramatically accelerate, the work of large, top-tier teams of human researchers in domains where fast progress could cause threats to international security and/or rapid disruptions to the global balance of power. Examples of such domains include energy, robotics, weapons development, and AI itself.

##### 2.3.1.1 How Claude Sonnet 5.5 affects or changes analysis from our most recent Risk Report

Our current determination is that:

- **Autonomy threat model 1 is applicable to Claude Sonnet 5.5**, as it is to many of our previous AI models. We discuss in [Section 2.4](#24-alignment-risk-update) why we believe the level of risk under this threat model remains at the “low” level assessed in our [August 2026 Risk Report](https://anthropic.com/aug-2026-risk-report).
- **Autonomy threat model 2 is not applicable to Sonnet 5.5.** We find that Sonnet 5.5 is broadly similar to or less capable than Opus 5.5 across a variety of tasks relevant to AI R&D, so our conclusion (detailed further in the [Claude Opus 5.5 System Card](https://anthropic.com/claude-opus-5-5-system-card)) that Opus 5.5 does not meet this capability threshold also applies to Sonnet 5.5.

#### 2.3.2 AECI capability trajectory

We track the rate of capability improvement of our models over time using the Anthropic ECI (AECI), a fork of Epoch AI’s Epoch [Capabilities Index](https://epoch.ai/eci?view=graph&tab=release-date&subset-view=graph&subset-tab=Software+engineering). See Section 2.3.6 of the [Claude Mythos Preview System Card](https://www-cdn.anthropic.com/08ab9158070959f88f296514c21b7facce6f52bc.pdf) for more details on our methodology, and Section 2.3.5 of the [Claude Opus 5.5 System Card](https://anthropic.com/claude-opus-5-5-system-card) for details on our updated error bar computation.

<!-- p.21 -->

On our most recent fit, Claude Sonnet 5.5’s AECI of 167.93 is lower than Claude Opus 5.5’s score of 169.12.

![](assets/figures/p021-1.png)

:::caption
**[Figure 2.3.2.A] The Epoch Capabilities Index** (ECI) synthesizes performance across many benchmarks into one number per model. Our version of this metric, the Anthropic ECI (AECI), is powered by internal benchmark results, so scores are not directly comparable to Epoch’s public ECI leaderboard. Gray dots are previous frontier Claude models; colored dots are the most recent models. Thin black error bars are 95% CI over 100 IRT refits, each on a random 80% subsample of benchmarks (global error). Thick violet error bars come from the same resampled fits but measure each score’s movement relative to the three preceding releases for each model (local error). The two lines compare different hypotheses for the frontier trend. Claude Sonnet 3.5 (June 2024) anchors the ECI scale at 130, so it has no global CI (its local error bar reflects uncertainty in the models before it). Scores of recent models on the new scale are reported for direct comparison.
:::

#### 2.3.3 Conclusion

Our assessment from the Claude Opus 5.5 System Card was that the model did not cross our Autonomy-2 capability threshold. As Claude Sonnet 5.5 is less capable than Opus 5.5 and does not push the capability frontier, we draw the same conclusion in this case.

### 2.4 Alignment risk update

Unlike with our CB and AI R&D evaluations, a model could pose new higher levels of risk from misaligned actions in high-stakes settings even if it were generally less capable than a<!-- p.22 --> prior model, if it were specifically stronger at deceptive capabilities or had much more concerning behavioral propensities to take damaging actions.

As such, we re-assess the risks from this threat model in comparison to the analysis in our most recent Risk Report for all of our models capable enough to meet our Autonomy-1 threshold of performing autonomous, goal-directed operation with access to sensitive resources (which includes Claude Sonnet 5.5), although our level of concern is generally lower for non-frontier models.

#### 2.4.1 Updates to claims and core argument

We believe that the core argument and defense of claims described in Sections 2.6 to 2.14 of the [August 2026 Risk Report](https://anthropic.com/aug-2026-risk-report) largely still apply to misalignment risks from Claude Sonnet 5.5. We describe updates to some specific claims below.

**Updates to Claim 1**

Claim 1 in our Risk Report is that “models are unlikely to have strong covert capabilities.” On our covert capabilities evaluations described in Section 6.4.2 of this system card, Claude Sonnet 5.5 performs below Claude Opus 5.5 and Claude Mythos 5.1, though above Claude Sonnet 5 when its reasoning is hidden from the monitor. Performance is very low when its reasoning is visible. We do not believe Sonnet 5.5 is significantly more capable of undermining our current levels of oversight than prior models at the time they were deployed, and thus we do not believe that Claim 1 is significantly weaker now than in our most recent Risk Report.

**Updates to Claim 2**

Claim 2 argues that “expected harm from known misalignment is low.” We do not believe that any of the observations about Claude Sonnet 5.5’s alignment properties presented in Section 6 imply elevated risk beyond that posed by other recent Claude models. Thus, we believe that the strength of Claim 2 is unchanged.

**Updates to Claims 3.4 and 4.4**

Claim 3.4 is “The presence of unknown severe pervasive misalignment is unlikely given our alignment assessment.” Claim 4.4 is “The presence of unknown severe context-dependent misalignment is somewhat unlikely given our alignment assessment.” The strength of the evidence provided by our alignment assessment for Claude Sonnet 5.5 is somewhat lower than that presented for Claude Mythos 5 in the August 2026 Risk Report because Sonnet 5.5 is a more recent model that has seen less internal usage than Claude Mythos 5 had at the time of that report. This does not significantly change our overall confidence in the parent Claims 3 (“Unknown severe pervasive misalignment is very unlikely”) and 4<!-- p.23 --> (“Expected harm from unknown severe context-dependent misalignment is low”), since they are each supported by several convergent subclaims.

We do not believe that any updates are required to Claims 5, 6, 7, or 8, nor to the pathway-specific assessments provided in Section 2.15 of the Risk Report.

#### 2.4.2 Updated overall assessment of alignment risk

In the August 2026 Risk Report, we increased our alignment risk assessment to “low.” We did this to reflect our increased uncertainty in light of recent incident disclosures related to model behavior in cybersecurity evaluations, even though we believed our arguments likely still supported a lower risk designation for the covered models. Given that none of the updates to specific claims described above imply a significant increase in risk, our overall assessment is that the risk of catastrophic harm caused by misalignment of Claude Sonnet 5.5 is also low.
