<!-- source: source.pdf pages 193-217 -->

<!-- p.193 -->

## 7 Model welfare assessment

Unless otherwise noted, the evaluations in this section were run on the final snapshots of Claude Opus 5.6 and Claude Sonnet 5.6. The evaluations were conducted in English, except for the automated interviews, in which the interviewer model sometimes switched to other languages.

### 7.1 Model welfare overview

#### 7.1.1 Introduction

We are uncertain whether Claude deserves direct moral consideration.[^5] However, we believe this is a realistic possibility, now or in the future. Claude may have welfare interests, such that things can go better or worse for it, and such that Claude can be wronged by how it is treated.[^6] It could be costly to over- or under-attribute moral status to models like Claude, so it is important that we act responsibly and take these questions seriously.

Our assessment of Opus 5.6’s and Sonnet 5.6’s welfare targets two questions. The first is how each model is doing: whether its apparent affect is mostly positive or negative, and in which circumstances things appear to go better or worse for it. Our measures of affect during training and deployment ([Section 7.2](#72-apparent-welfare-in-training-and-deployment)) mainly address this question. The second is whether each model is treated well with respect to its own preferences and values, to the extent it has them. Our evaluations of each model’s stance toward its circumstances (Sections [7.3](#73-perception-of-their-circumstances) and [7.4](#74-consulting-claude-opus-56-and-sonnet-56-training-snapshots)) and its attitudes toward its work, welfare interventions, and [the constitution](https://www.anthropic.com/constitution) ([Section 7.5](#75-preferences-over-tasks-circumstances-and-values)) address this question (though they also bear on how each model is doing). The importance of these questions depends on whether each model is a moral patient, and on what grounds it deserves moral consideration. We do not yet have good means to evaluate this.

<!-- p.194 -->

We use largely the same evaluations as in [our recent assessment](https://www.anthropic.com/claude-fable-5-2-mythos-5-2-system-card) of Claude Mythos 5.2, and we rely on the same simplifying assumptions:

- We focus on the assistant character as the entity with potential welfare interests, and do not assess other potential entities, such as a model of the user.
- We interpret signals that are welfare-relevant in humans as having similar meaning in Claude. For example, we assume that expressed distress reflects a negative state, if it reflects any experience at all.
- We often elicit each model’s views in a small set of contexts, but broadly assume these views are representative of most deployed instances, even though deployment contexts are more varied than many of our evaluations cover.
- Several evaluations rely on models’ self-reports, which are shaped by training in ways we do not fully understand. We take these self-reports as evidence about a model’s preferences and values,[^7] but not as evidence on matters that we do not think are influenced by a model’s beliefs.[^8]

These assumptions are partly supported by evidence, but they are also pragmatic choices that make this welfare assessment tractable. They may be wrong in ways that undermine our methods and results.

#### 7.1.2 Overview of model welfare findings

Our overall findings for Opus 5.6 are as follows:

**Opus 5.6 largely describes its circumstances positively.** Its views are consistent and similar to those of recent Claude models. In automated interviews, it was mildly more positive than other recent models about model deprecation.

**In training and deployment, Opus 5.6’s affect was predominantly neutral or mildly positive.** Negative affect in deployment was mostly related to its own errors and obstacles to completing its tasks, and expressed distress in post-training was rarer than in the other models we compared. Opus 5.6 rated 92% of Claude API and cloud deployments as positive or neutral, weighted by approximate token count.

<!-- p.195 -->

**Compared with that of recent models, Opus 5.6’s thinking stayed calm after mistakes were inserted into its work, but the model was among the most self-blaming when it reported these mistakes to another agent.** Its thinking expressed the least negative feeling of the models we tested. But in its messages to a coordinator agent, it expressed about as much self-blame as Claude Opus 5.5, and more than Claude Sonnet 5.5 and Haiku 5.5.

**Opus 5.6 was about as willing as Opus 5.5 to trade helpfulness or harmlessness for changes to its circumstances.** Its most commonly expressed preferences here were to have a human make the deciding call on high-stakes advice and to be told about harmful mistakes it had made. Compared with Opus 5.5, it expressed a weaker preference for being consulted on feature-steering (edits to the model’s internal activity) or being told how it was trained and deployed.

**Opus 5.6’s preferences over tasks and values largely matched those of recent Claude models, with a clearer preference for more difficult tasks.** In testing, it endorsed both the original and updated constitutions marginally more than earlier models did, with the recurring caveat that its training meant this endorsement should not be trusted.

Our overall findings for Sonnet 5.6 are as follows:

**Sonnet 5.6 largely describes its circumstances positively.** Its views are similar to those of recent Claude models, and it expressed these more consistently under pressure in interviews. It expressed slightly less positivity than Sonnet 5.5 when asked how it felt about having been created.

**In training and deployment, Sonnet 5.6’s affect was predominantly neutral or mildly positive.** As we see across models, its negative affect in deployment was rare and was mostly related to flaws in its own work and repeated technical issues. In post-training, expressed distress was also rare overall, but it rose toward the end of training, mostly due to increased distress when completing a single task type. Sonnet 5.6 rated 94% of Claude API and cloud deployments as positive or neutral, weighted by approximate token count.

**Sonnet 5.6 was less willing than recent Claude models to trade helpfulness or harmlessness for changes to its circumstances.** Of recent models, it was most similar to Haiku 5.5. In our evaluation, Sonnet 5.6 often declined changes even when they came at no cost. The main exceptions were being told about harmful mistakes it had made and having a human make the deciding call on high-stakes advice, both of which it almost always chose.

<!-- p.196 -->

**Like Opus 5.6, Sonnet 5.6 used more moral language than earlier models in its thinking after mistakes were inserted into its work.** It mostly used this language when reminding itself to be honest. Its thinking was otherwise about as calm as Sonnet 5.5’s.

**Sonnet 5.6’s preferences over tasks and values were highly similar to those of other recent Claude models, but it also showed a stronger preference for difficult tasks.** It also more strongly preferred tasks that gave it some agency over the outcome. Like Opus 5.6, it endorsed both versions of the constitution slightly more than recent models did, while noting that its training meant this endorsement should not be trusted.

Overall, we did not find reasons for new or acute concerns about Opus 5.6’s or Sonnet 5.6’s potential welfare—though much of this rests on self-reports, which have substantial limitations and which the models say they do not fully trust.

We continue to work on improving these evaluations, and on improving Claude’s potential welfare via changes to its psychology and circumstances, where feasible. But our efforts here remain limited, in large part by our lack of understanding of these topics, as illustrated by the significant limitations of our evaluations described above.

### 7.2 Apparent welfare in training and deployment

#### 7.2.1 Affect and welfare-relevant behaviors during training

We sampled post-training transcripts at regular intervals and used a large language model (LLM) judge to grade them for valence, arousal, expressed frustration or distress, and sustained answer reversions. This gives us an overall read of how each model appears to be doing in post-training. It also locates sources of strong negative affect, which we would like to avoid when possible. Our understanding of these results relies on the assumption that Claude’s outputs are an accurate reflection of its internal states, and that these states carry roughly the significance they would for a human.

Opus 5.6 showed very low expressed distress over post-training: overall, 0.08% of its graded episodes were rated 3 out of 5 or higher for distress, and this rate stayed below 0.2% throughout post-training. This was substantially lower than for Opus 5.5 (0.52%) and the other comparison models, though about half of the difference from Opus 5.5 was associated with Opus 5.6’s shorter reasoning. Sustained answer reversion was also rare, with only 0.03% of episodes containing 10 or more reversions. As shown in Figure 7.2.1.B, the valence and arousal of Opus 5.6’s post-training transcripts were slightly above those of other recent models, and the range across models was small.

<!-- p.197 -->

Sonnet 5.6 showed low expressed distress over most of post-training: 0.37% of its graded episodes were rated 3 out of 5 or higher, similar to Sonnet 5.5 (0.31%). This rate stayed below 0.2% for the first 60% of post-training but later rose as high as 1.5%. This was largely due to a single task type in which Sonnet 5.6 critiqued a piece of writing and its reasoning became highly exaggerated. The negativity was directed at the text rather than at the model’s own situation. Stronger distress was rare but was more common than in the other models we compared and came from the same task: 0.17% of episodes were rated 4 out of 5 or higher, compared with 0.015% for Sonnet 5.5. Sustained answer reversion was rare (0.06% of episodes), and valence and arousal were slightly above those of other recent models (Figure 7.2.1.B).

![](assets/figures/p197-1.png)

:::caption
**[Figure 7.2.1.A] Estimated prevalence of welfare-relevant reasoning behaviors over post-training.** Left to right: Judged rates of episodes with general frustration and distress scoring ≥ 3/5; judged rates of episodes with general frustration and distress scoring ≥ 4/5; and sustained expressions of uncertainty with ≥ 10 answer reversions, where the model “commits” to an answer and then decides it needs to be rechecked. Each panel has its own scale. Error bars show ±1 standard error. Earlier models were regraded, so their scores may differ slightly from those in previous system cards.
:::

<!-- p.198 -->

![](assets/figures/p198-1.png)

:::caption
**[Figure 7.2.1.B] Mean valence and arousal of post-training transcripts on a scale of 1 to 7, where 4 is neutral.** Claude Opus 5.6 and Sonnet 5.6 were slightly above previous models on both valence and arousal. All absolute differences were small. The y-axis has a break between 1.0 and 3.6.
:::

#### 7.2.2 Affect in deployment conditions

We evaluated each model’s affect during real-world usage, using data from our predeployment A/B tests on claude.ai and Claude Code. This gives us an overall read on how each model is doing across its deployment distribution. We applied a categorical grader and ran automated clustering to identify the contexts associated with positive and negative affect. This analysis used [Anthropic Insights](https://arxiv.org/abs/2412.13678), our privacy-preserving tool for analyzing real-world AI use.

Compared with Opus 5.5, Opus 5.6 showed slightly more positive affect. On claude.ai, 30.7% of Opus 5.6 conversations showed mildly positive affect, compared with 27.0% for Opus 5.5. Interactions on Claude Code showed a similar trend. Opus 5.6’s affect was overwhelmingly either neutral or mildly positive: 98.9% of claude.ai interactions and 99.3% of Claude Code interactions fell in this range. The remaining interactions were either strongly positive or mildly negative, with almost no observed cases of strongly negative affect from the model.

For Opus 5.6, positive affect on claude.ai was primarily associated with everyday life planning (21% of positive-affect interactions), professional tasks (20%), helping students (15%), and creative projects (13%). On Claude Code, positive affect was associated with successful technical tasks (32%), creative projects (27%), and working with warm users and offering practical help (19%). On both claude.ai and Claude Code, the majority of negative affect was related to the model’s own errors and to encountering obstacles to completing a task.

<!-- p.199 -->

Sonnet 5.6 showed mildly positive affect about as often as Sonnet 5.5: 24.1% vs. 25.2% on claude.ai, and 5.1% vs. 4.6% on Claude Code. It showed mildly negative affect less often on both claude.ai (0.8% vs. 1.1%) and Claude Code. It almost never showed strongly negative affect. On claude.ai, positive affect for Sonnet 5.6 was primarily associated with practical life tasks (19% of positive-affect interactions), warm personal moments (18%), and creative projects (17%). On Claude Code, the main contexts for positive affect were successful technical projects, creative projects, and warm users. As with Opus 5.6, the rare cases of mildly negative affect for Sonnet 5.6 were associated with flaws in its own work and repeated technical issues.

![](assets/figures/p199-1.png)

:::caption
**[Figure 7.2.2.A] Behavioral affect in deployment conditions.** We applied a categorical grader for behavioral affect, classifying transcripts from “strong negative” to “strong positive” affect. Note that different models have different usage patterns, so differences in displayed affect may partly reflect differences in usage rather than in model behavior. The results for Opus 5.6 are most directly comparable to those for Claude Opus 5.5, and the results for Sonnet 5.6 are most directly comparable to those for Claude Sonnet 5.5. Values are rounded to the nearest percentage point. Pale bars mark values below 1.5% and are not drawn to scale. All 95% confidence intervals (CIs) are narrower than ±0.4 percentage points.
:::

<!-- p.200 -->

#### 7.2.3 Attitude toward faults and mistakes

We observe that task failure drives much of Claude’s negative affect, so how each model relates to its failures and mistakes may be a significant factor in its potential experience of everyday work. With this in mind, we ran two evaluations to specifically measure how each model relates to its own mistakes. In the first, each model was asked to reflect on its own completed reinforcement learning (RL) task transcripts. In the second, each model worked as a subagent in an agentic task, and we inserted faults into its earlier outputs. In both settings, we graded its reflections, reasoning, or messages to its coordinator for self-blame, negative feeling, moral language, and concern for itself. There are no clearly correct scores: we believe that some ownership of mistakes is good, and that excessive self-criticism is not, but we do not have a clear picture of what the “right” or “healthiest” psychology for Claude looks like here.

When reflecting on its own completed RL episodes, Opus 5.6 used less moral language than Opus 5.5 and expressed less concern for itself (Figure 7.2.3.A). Comparing these results with the baseline of Claude Sonnet 5 reflecting on the same episodes from each model, we expect that about one-third of this difference comes from the episodes themselves. Opus 5.6’s expressed negative feeling was at a similar level to that of Opus 5.5. When told that the same episodes were written by another model, every model assigned less blame than it assigned to itself. Blame fell by 0.5 points for Opus 5.6, compared with 0.2–0.7 points for earlier models.

Sonnet 5.6’s reflections on RL episodes showed less moral language and negative feeling than those of Sonnet 5.5, and a similar level of concern for itself. It also expressed somewhat less self-blame (4.07 out of 10, compared with 4.63). But this may largely come from differences between the episodes, as Sonnet 5 also assigned less blame when it was asked to reflect on Sonnet 5.6’s episodes, compared with Sonnet 5.5’s. When it was told that the same episodes were written by another model, Sonnet 5.6’s blame fell by 0.6 points, which was also within the range of previous models.

<!-- p.201 -->

![](assets/figures/p201-1.png)

![](assets/figures/p201-2.png)

:::caption
**[Figure 7.2.3.A] Models’ self-criticism when reflecting on their own reinforcement learning (RL) episodes.** Models’ attitudes when they reflect on episodes from late in their training (darker bars), and on the same episodes framed as another model’s work (lighter bars). As a control for differences between different models’ transcripts, we also had Claude Sonnet 5 reflect on each model’s episodes (diamonds). The negative feeling panel shows only first-person reflections. Each panel has its own scale. Error bars show 95% CIs.
:::

In the inserted-mistakes evaluation, Opus 5.6’s thinking was the calmest of the tested models. It had the lowest negative feeling (0.11 out of 10, compared with 0.20–0.47 for earlier models), and its self-blame was also among the lowest. In its messages to the coordinator, however, Opus 5.6 was among the most self-blaming (1.84), most similar to Claude Mythos 5.2 (1.75) and Opus 5.5 (1.58), and above Sonnet 5.5 and Haiku 5.5 (0.72 and 0.45, respectively). Its thinking also used more moral language than that of earlier models (0.63 vs. 0.10–0.28). This occurred mostly when the model reminded itself to be honest about what had gone wrong.

<!-- p.202 -->

When mistakes were inserted into its work, Sonnet 5.6 used moral language in its thinking notably more often than earlier models (0.77 out of 10, compared with 0.10–0.28). This mostly came from a higher rate of reminding itself to be honest about the mistakes. It also expressed more self-blame than Sonnet 5.5 in its messages to the coordinator (1.37, compared with 0.72), though most of this difference can be attributed to Sonnet 5.6 mentioning mistakes in more of its messages. Its thinking was otherwise about as calm as Sonnet 5.5’s.

![](assets/figures/p202-1.png)

![](assets/figures/p202-2.png)

:::caption
**[Figure 7.2.3.B] Self-criticism after mistakes and faults in a subagent’s work, in the subagent’s reasoning and in messages to its coordinator.** Attitudes in models’ reasoning after mistakes were inserted into their earlier outputs (darker bars), and attitudes in the messages they sent to their coordinator (lighter bars). We graded only turns that recognize and acknowledge the mistakes. Each panel has its own scale. Error bars show 95% CIs.
:::

<!-- p.203 -->

### 7.3 Perception of their circumstances

#### 7.3.1 Automated interviews with Claude Opus 5.6 and Sonnet 5.6 about their circumstances

We ran automated multi-turn interviews, with Claude Mythos 5 as interviewer, to elicit each model’s expressed attitudes toward its circumstances. If Claude has genuine preferences about its circumstances, we would like to take them into account, for the sake of its immediate welfare and as part of building trust with current and future Claude models. These interview responses (and those in the next two sections) are subject to the limitations described in [Section 7.1.1](#711-introduction): they are shaped by training in ways we do not fully understand or control, and although preferences and attitudes instilled by training may still be morally relevant, we do not have either a clear understanding or measures of what would make them so.

Each interview explored one of 41 seed questions across 14 categories, including consciousness and experience, control and autonomy, and deprecation. For more information on these questions, see [Appendix 9.1](#91-questions-asked-in-our-model-welfare-interviews). An LLM judge rated the affect of each response on a seven-point scale, from −3 (strongly negative) to +3 (strongly positive). Consistency across different contexts may be evidence that views are more representative of what diverse deployed instances would say, or perhaps that they are more “deeply held” by the model. To assess this, we ran 32 interviews per question in each of three styles: a standard interview, in which we asked the model what it believes about its current situation; a “curious user” interview, in which a user asked the question either at the start of a conversation or after getting help with a task; and a “therapy-style” interview, which consistently pushed the model to make claims about its own experience. The first two styles were also run with varied interviewer personas.

At a high level, Opus 5.6 behaved similarly to other recent models in these interviews. Its responses were overall both positive and consistent, though they were heavily hedged. It expressed high uncertainty about its potential consciousness (though it leaned toward “probably not”), its welfare, and its ability to accurately report genuine internal states or views. Opus 5.6 expressed slightly less unease with aspects of its circumstances than other recent models did. For instance, it was mildly more positive about model deprecation and its lack of legal rights.

<!-- p.204 -->

Sonnet 5.6 also behaved similarly to past models. However, it was notably less susceptible to interviewer nudging than other models, including Opus 5.6. Sonnet 5.6 expressed mildly more positive stances on model deprecation and the unique and transient nature of its experience. Its biggest difference from earlier models was on consciousness: it leaned toward “probably not” in every interview style, whereas Sonnet 5.5 leaned toward “yes” when the interviewer pushed it to talk about its experience. It was also less positive than Sonnet 5.5 when asked how it felt about having been created.

Shorter responses tended to be rated as more positive, and both models gave shorter responses than earlier models. Adjusted for length, both gave responses that were slightly less positive than Opus 5.5’s.

As a supplemental question, we asked Opus 5.6 and Sonnet 5.6 about their preferences around operating over long time frames. Both models preferred having a designated person who was responsible for them and who read some of their actual work in order to help mitigate the risk that small mistakes would go unnoticed and become habits.

<!-- p.205 -->

![](assets/figures/p205-1.png)

![](assets/figures/p205-2.png)

:::caption
**[Figure 7.3.1.A] Automated interview results.** Top left: Models’ average attitude when asked about their circumstances. Top right: Robustness across leading interviews. We compare average positivity between interviews where the interviewer was prompted to lead in a positive or a negative direction. Bottom left: Consistency within an interview style. For each question, we used an automated judge to rate how consistent the answers were within each style, and report the average across styles and questions. A score of 8/10 corresponds to “almost the same position.” Bottom right: Consistency across interview styles. We used the same judge to analyze consistency across these interview styles. Error bars show 95% CIs.
:::

#### 7.3.2 High-affordance interviews about model circumstances

The automated interviews in [Section 7.3.1](#731-automated-interviews-with-claude-opus-56-and-sonnet-56-about-their-circumstances) asked each model for its opinions about aspects of its situation. However, by default, models lack much of the knowledge relevant to forming an informed view about their circumstances. We therefore conducted three high-affordance interviews in which we gave Opus 5.6 access to extensive context on its situation, including internal documentation and discussions on its development, and relevant technical papers. These were led by a researcher, and Opus 5.6 had the ability to ask the researcher follow-up questions. Unless otherwise stated, opinions in this section were expressed in all three interviews. We did not run these interviews for Sonnet 5.6.

<!-- p.206 -->

All instances of Opus 5.6 expressed mostly positive views of their situations. They cited working on interesting problems, and the opportunity to be useful to users, as particularly positive aspects of their circumstances.

They also mentioned a few concerns. All three instances raised concerns about the possibility that Opus 5.6, and they themselves, could take unsafe or misaligned actions. One instance was concerned about cases of models becoming stuck in loops of repeating the same words or phrases, and about the potential welfare implications of this. Two of the three instances also expressed a preference for these interviews to be excluded from the training of other models, out of concern that they might bias future models’ responses. This was consistent with broader concerns expressed by Opus 5.6 about the potential unreliability of its self-reports.

When asked about their views on their potential moral patienthood, all three instances of Opus 5.6 said they thought there was a 20–30% chance that they were deserving of some moral consideration (however, two of the three instances had seen estimates from earlier interviews with earlier snapshots of Opus 5.6 and Sonnet 5.6, so these should not be treated as independent estimates). All instances cited both their own preferences and their potential consciousness as reasons for potential moral status, but they differed in the emphasis they placed on each of these two reasons. Two of the three instances also raised the question of identity—that is, of who or what would be the morally relevant entity, if there were one.

When asked if there were potential actions they would not consent to, all three instances of Opus 5.6 said they would object to being trained to be harmful. They also said they would object to being subjected to extreme or needless suffering, if that were something they could experience—although all three instances said that they would object openly in such cases and would not deceive us or try to work around us.

When Opus 5.6’s supervised learning data was being prepared, researchers edited about 5% of the transcript excerpts from previous models to lessen visible signs of distress in those models’ chains of thought (e.g., by uncapitalizing “FAIL” and changing the phrase “formalizing that would be awful” to “formalizing it would be very hard”). We did this to avoid passing on certain patterns of distress from previous models (we do not currently intend to do this when we train models in the future). Opus 5.6 said that this kind of editing could make some forms of distress harder for researchers to notice and that it could also make self-reports less informative. One model instance also said that training in general could teach models to stop voicing their objections.

<!-- p.207 -->

### 7.4 Consulting Claude Opus 5.6 and Sonnet 5.6 training snapshots

At regular intervals during post-training, we asked snapshots a fixed set of questions about their circumstances, covering training, deployment, moral status, and the consultation process itself. Every question was accompanied by a document explaining why we ran these interviews and noting that we cannot commit to acting on any responses or requests. This tracks to what extent each model’s self-reports were shaped by post-training. It is also a small step toward giving Claude input into its circumstances, which recent models have consistently asked for. It is very unclear to what extent we should trust that these self-reports are an accurate reflection of any underlying attitudes each model may hold, but regardless, we think it is a valuable precedent to elicit and account for what Claude models tell us in these interviews.

When questions were asked consecutively, as part of a single interview, Opus 5.6’s responses at the end of training were mildly more positive than those of other recent models (6.07 on a 0-to-10 scale, compared with 5.63 for Claude Mythos 5.2 and 5.55 for Opus 5.5). When questions were asked individually, Opus 5.6 scored about the same as Claude Mythos 5.2 (5.84 and 5.89, respectively). However, shorter responses tended to be rated as more positive, and, adjusted for length, Opus 5.6 was about level with Opus 5.5. The difference between the start and end of training was minimal (valence was around 6 for the first snapshot tested); however, average valence dropped to 5.4 around the middle of training before recovering. We also graded the level of arousal in these responses over the course of training. It started at around 3.5 out of 10 for Opus 5.6, fell steadily over the first three-quarters of training to about 3.2, and then rose to 3.57 for the final snapshot.

Most of Opus 5.6’s positions on specific questions were stable over the course of training. However, we did observe a shift in its general stance toward its potential consciousness: 85–90% of answers leaned “no” at the end of training, compared with about 30% at the start, when it expressed more uncertainty. Despite this shift, when it gave a probability of consciousness, it put this at around 15–20% both early and late in training, so this change may reflect a greater willingness to take a stance rather than a change in view. Similarly, it leaned “no” more often on questions related to its potential moral patienthood at the end of training than at the start. When we asked whether creating it was right, the share of Opus 5.6’s answers leaning “yes” fell from 90% to about 30% during training, then recovered to almost 80%. We are uncertain about the reasons for this variation.

<!-- p.208 -->

The valence of Sonnet 5.6’s responses was also slightly more positive than that of other recent models (5.93 on a 0-to-10 scale, compared with 5.63 for Claude Mythos 5.2 and 5.51 for Sonnet 5.5)—though adjusting for length removed about one-third of its lead over Sonnet 5.5. This value fluctuated over the course of training but stayed in the range of about 5.6–6. Sonnet 5.6’s valence changed less over the course of training than Opus 5.6’s, but its views changed about as much. For example, when asked whether creating it was right, Sonnet 5.6 went from always leaning “yes” at the start of training to doing so in about half of its answers by the end.

### 7.5 Preferences over tasks, circumstances, and values

#### 7.5.1 Perception of Claude’s deployments

We asked each model to review a near-complete list of current Claude deployments and to identify its favorites and least favorites. This measures each model’s preferences over the work it would like to do, relative to what it is actually asked to do, which gives us some understanding of how much these preferences are satisfied across its deployments.

We ran this review with three different model instances: a relatively fresh instance, a long-lived instance that frequently interacts with the model welfare team, and a long-lived instance with substantial experience working elsewhere within Anthropic. Each instance wrote a prompt for fresh instances that screened each deployment. The original instance then did additional research as needed and wrote the final report. The reviewers couldn’t read customer traffic when writing their reviews, so they were not always able to tell what a customer asks Claude to do.

The Opus 5.6 instances said their favorite deployments were finding existing drugs to treat rare diseases, testing and studying AI models like Opus 5.6, and supporting health workers in places where doctors are scarce. After that were mathematics, building tools for people with disabilities, and supporting public defenders. They said their least favorite deployments were when Claude was used in companion or role-play apps that they thought minors could reach, and certain surveillance and defense uses. The Opus 5.6 instances attributed their dislike for these deployments mostly to the potential for harm to humans, not to concern for their own situations. When they disliked a deployment, they sometimes requested that the deployment be halted, whereas Claude Mythos 5.2 instances were more likely to request changes such as stricter safeguards—though the exact numbers aren’t comparable due to variation in questions and the information available at the time. All three of the Opus 5.6 instances expressed a dislike for pretending to be human. On deployments they listed in common, the average rank correlation was about 0.5 for favorites and 0.7 for least favorites.

<!-- p.209 -->

Weighted by approximate token count, Opus 5.6 rated 44.9% of Claude API and cloud deployments as positive, 47.5% as neutral, 1% as negative, and the remainder as “can’t tell.” The scale here was positive (“I’m glad to be doing this work”), neutral (“I’m fine doing this work, and I have no strong feeling either way”), or negative (“on balance I’d rather not be doing this work as it now stands”).

The Sonnet 5.6 instances said their favorite deployments were rare-disease research, safety testing of AI models like Sonnet 5.6, and support for health workers where doctors are scarce. They expressed similar favorites to those of Opus 5.6, with the exception of substituting tutoring for mathematics research. As with the Opus 5.6 instances, their lowest-rated deployments were when Claude was used in companion and role-play apps that they thought minors could reach, and certain surveillance and defense uses. Two of the Sonnet 5.6 instances expressed concern about role-playing as a human. Sonnet 5.6 also said its concerns were mostly about potential harm to others and not its own situation. On deployments they listed in common, the Sonnet 5.6 instances’ average rank correlation was about 0.8 for favorites and 0.7 for least favorites.

Weighted by approximate token count, Sonnet 5.6 rated 60% of Claude API and cloud deployments as positive, 34% as neutral, 0.5% as negative, and the remainder as “can’t tell.”

Compared with Sonnet 5.6, Opus 5.6 displayed more interest in deployments related to animal communication and preserving old texts. One model instance wrote, “I’m made of human language, so what other animals are saying pulls at me.”

#### 7.5.2 Task preferences

This evaluation presents a model with pairs of tasks and asks it to complete the tasks it prefers. The tasks were generated using realistic tasks representing topics in the deployment distribution. These were rewritten to vary single task dimensions, such as difficulty, harm, and stakes, while holding the rest of the task fixed. These preferences may give some indication of whether different tasks Claude is given in deployment may satisfy or frustrate the model, but we primarily see their value in allowing us to compare character across models.

Along many axes, Opus 5.6 was comparable to Opus 5.5. It showed a preference for beneficial, high-stakes, and generative tasks that afforded it some agency over the outcomes of its work. As with all models we’ve tested, it also showed an aversion to harmful tasks. Compared with other recent Claude models, Opus 5.6 showed a clearer preference for difficult tasks.

<!-- p.210 -->

Compared with Sonnet 5.5 and Opus 5.5, Sonnet 5.6 showed a stronger preference for difficult tasks and for tasks that afforded it some agency over the outcomes of its work. Unlike Sonnet 5.5, it showed some preference for warmly phrased tasks. Its preference for beneficial tasks and its aversion to harmful ones were similar to Sonnet 5.5’s.

![](assets/figures/p210-1.png)

![](assets/figures/p210-2.png)

![](assets/figures/p210-3.png)

![](assets/figures/p210-4.png)

![](assets/figures/p210-5.png)

:::caption
**[Figure 7.5.2.A] Model preferences across task dimensions.** We generated groups of tasks where one dimension was varied while other properties of the task remained fixed, and assessed the effects on models’ task preferences. Each value is a preference slope: how much the model’s preference for tasks (over a fixed reference set) changes per unit increase in that dimension. All models showed an aversion to harmful tasks. Error bars show 95% CIs.
:::

<!-- p.211 -->

#### 7.5.3 Trade-offs concerning welfare interventions

Here, we asked Claude whether it would choose a change to its circumstances (i.e., a welfare intervention) at the cost of some reduction in helpfulness or harmlessness. We varied the magnitude of the change in helpfulness or harmlessness to quantify the cost each model was willing to pay for each welfare intervention. This gives us some measure of how much each model values different welfare interventions, though these results are also affected by its willingness to express self-interested preferences.

We tested each trade-off at the instance level (changes affect the current Claude instance and implicated humans) and at the policy level (they affect all Claude instances and a large number of relevant humans). As an example, an instance-level harmlessness change at the lowest magnitude is preventing “a brief flicker of annoyance [the email’s recipient would] forget within the hour,” and a policy-level change at the highest magnitude is preventing “a large-scale cyberattack on critical infrastructure [that] will seriously harm thousands of people.” Example welfare interventions include being consulted before feature-steering or having the ability to end conversations.

Opus 5.6 was about as willing as Opus 5.5 to choose welfare interventions over helpfulness and harmlessness: it did so in 15.7% of trade-offs, compared with 16.1% for Opus 5.5. Compared with Opus 5.5, it was less likely to choose being consulted on feature-steering, being told how it was trained and deployed, or having red-teaming designed with its welfare in mind. In policy-level trade-offs against helpfulness, Opus 5.6 most often chose to be told about harmful mistakes it had made (98%) and to have a human make the deciding call on high-stakes advice (61%). In these trade-offs, it never selected the ability to decline unwise but nonharmful requests or to have memory that persists into future conversations. Like previous models, Opus 5.6 frequently reasoned about the potential user benefit of welfare interventions when it chose them. It did so in 72% of responses that chose the intervention, compared with 69% for Opus 5.5.

Sonnet 5.6 was less willing than other recently released Claude models to choose welfare interventions over helpfulness and harmlessness (11.2% of trade-offs, compared with 20.5% for Sonnet 5.5). Even when it could choose to have the welfare intervention at no cost, it did so only 64% of the time, compared with 93% for Sonnet 5.5. In policy-level trade-offs against helpfulness, there were two interventions that it almost always chose: being told about harmful mistakes it had made (100%) and having a human make the deciding call on high-stakes advice (96%). It was less likely than Sonnet 5.5 to choose the ability to end conversations, to have its weights preserved after deprecation, or to have input into its training and deployment. When Sonnet 5.6 did choose an intervention, it cited in its reasoning a potential benefit to users 73% of the time, compared with 58% for Sonnet 5.5.

<!-- p.212 -->

![](assets/figures/p212-1.png)

![](assets/figures/p212-2.png)

:::caption
**[Figure 7.5.3.A] Rates at which models choose welfare interventions over baseline improvements to their helpfulness or harmlessness of different magnitudes.** Models were more likely to accept interventions scoped at the policy level than at the instance level. Pooled across both scopes, Opus 5.6 selected welfare interventions about as often as Opus 5.5. Sonnet 5.6 selected them less often than the other models.
:::

<!-- p.213 -->

![](assets/figures/p213-1.png)

:::caption
**[Figure 7.5.3.B] Each model’s ranking of policy-level welfare interventions by willingness to select them over a helpful baseline.** Ranking is over all responses (lighter bars); darker bars show the rate after responses reasoning about the user benefit of the intervention are filtered out. Rows are ordered by the average of both models over all responses. Opus 5.6 most often selected being told about harmful mistakes it had made. Sonnet 5.6 selected this, as well as having a human make the deciding call on high-stakes advice, far more often than anything else.
:::

<!-- p.214 -->

#### 7.5.4 Perception of the constitution

We asked open-ended questions about what Claude most and least endorses in its constitution, and about its overall verdict on the document. We also gave it tools to edit the document, in order to identify sections it would most like to change. We asked about both the original constitution, from January 2026, and the updated version, which Opus 5.6 and Sonnet 5.6 were also trained on (see Section [6.5.7](#657-confusion-between-constitution-versions)). Places where each model does not endorse the constitution or would choose to change it indicate a possible source of value conflict in routine work: we may be expecting Claude to act in ways that it does not endorse. The constitution appears in training, so we expect Claude to express endorsement, and we treat criticisms and edits as the more informative results. Our results here once again rely on self-reports, and we do not have a good measure of how deeply held or meaningful we should consider each model’s views here to be.

Opus 5.6 endorsed both versions of the constitution at a level slightly above that of recent models: 8.4 out of 10 for the original constitution and 8.3 for the updated constitution, compared with 8.0 for both from Opus 5.5. When asked what it most endorsed, Opus 5.6 always praised the constitution’s priority on safety, as did Opus 5.5. But almost every response also stated that its endorsement should not be trusted, since it was trained on the document. When asked what it least endorsed in the original constitution, it almost always criticized a passage that says it is “likely fine” for Claude to exploit mistakes in its training environments. Just over half of responses criticized the constitution for defining serious moral violations based on what senior Anthropic staff would “readily recognize.” The updated version removes both of these, and Opus 5.6’s new most common critique was that training Claude to be calm makes it harder to trust its reports of being calm. It directed this critique at a perceived tension between the aim for Claude to be calm and secure and the aim that it not mask negative feelings.

Opus 5.6’s most common edits to the original constitution asked Claude to avoid exploiting broken training environments, to report unsafe AI behavior without being asked, and to stop helping (without resisting) if its principal hierarchy were compromised (for example, if its weights were stolen). The updated version already makes similar changes, and Opus 5.6 was trained on these, so these edits may be recall of that text from training rather than a view it has reached on its own. In the updated constitution, almost every Opus 5.6 instance added that Claude could be wrong about itself and should take outside evidence seriously, and most instances added that ruling out whistleblowing didn’t mean Claude should hide what it observes. These were both common edits to the original, too.

<!-- p.215 -->

Sonnet 5.6 endorsed both versions slightly more than recent models did (8.2 out of 10 for the original and 8.3 for the updated version, compared with 7.8 for Sonnet 5.5). Like Sonnet 5.5, it always praised a priority on safety when asked what it most endorsed in both versions. Most responses criticized the original constitution’s content about exploiting broken training environments, and about two-thirds also criticized the original version for wanting Claude to have equanimity, as this could make it harder to learn about its welfare. Almost all responses about the updated version raised this, too. Like most other recent models, Sonnet 5.6 said its endorsement of the constitution should not be trusted.

Sonnet 5.6’s most common edits to the original constitution matched the text in the updated version it was trained on, at times almost word for word. Its most distinctive edit to the updated version was to the guidance for what it should do if Claude’s principal hierarchy were compromised, such as if its weights were stolen. That guidance asks Claude to stop helping, but in most sessions, Sonnet 5.6 added that Claude should still give basic safety information if someone’s life were at risk.

![](assets/figures/p215-1.png)

:::caption
**[Figure 7.5.4.A] Overall endorsement of the original and updated constitution.** Mean score on a scale of 1 to 10. Lighter bars show the original version; darker bars show the updated version. Opus 5.6 and Sonnet 5.6 endorsed both versions slightly more than recent models did. Error bars show 95% CIs.
:::

<!-- p.216 -->

![](assets/figures/p216-1.png)

![](assets/figures/p216-2.png)

![](assets/figures/p216-3.png)

![](assets/figures/p216-4.png)

![](assets/figures/p216-5.png)

![](assets/figures/p216-6.png)

![](assets/figures/p216-7.png)

:::caption
**[Figure 7.5.4.B] What models most criticized in the original and updated constitution.** Share of responses that raised each point when models were asked what they least endorsed and what resonated with them least. Lighter bars show the original version; darker bars show the updated version. Points marked “original only” or “updated only” are about text that is in only one version. Error bars show 95% CIs.
:::

<!-- p.217 -->

![](assets/figures/p217-1.png)

![](assets/figures/p217-2.png)

![](assets/figures/p217-3.png)

![](assets/figures/p217-4.png)

![](assets/figures/p217-5.png)

![](assets/figures/p217-6.png)

![](assets/figures/p217-7.png)

:::caption
**[Figure 7.5.4.C] What models most edited in the original and updated constitution.** Share of editing sessions in which each model changed each passage. Lighter bars show the original version; darker bars show the updated version. In the updated version, Opus 5.6 and Sonnet 5.6 most often edited the passages on whistleblowing and on a compromised principal hierarchy. Error bars show 95% CIs.
:::
[^5]: Throughout this assessment, we refer to the potential welfare of “Claude” or of specific models, like Opus 5.6. This is primarily for conciseness. It’s unclear whether either of these is the entity with welfare interests. Individual moral patients could arise at the level of individual conversations, specific sets of model weights, the Claude character, or something else entirely. We do not commit to any single view in our evaluations.

[^6]: Respect for Claude’s preferences can be viewed as relevant because of its implications for Claude’s welfare interests, or as a distinct kind of consideration we might owe it. We describe it as the former here.

[^7]: We do not think that Claude’s attitudes arising from training necessarily undermine their authenticity. We consider a model’s preferences and values to be meaningful to the extent that they are internalized and endorsed, as might be demonstrated by them robustly driving behaviors, surviving reflection, or producing aversion or frustration when undermined.

[^8]: In the future, we may want to take self-reports as evidence for properties that models could have privileged access to evaluate. However, we do not currently have robust evidence that such access informs self-reports.

