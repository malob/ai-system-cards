<!-- source: source.pdf pages 095-110 -->

<!-- p.95 -->

## 7 Model welfare assessment

### 7.1 Model welfare overview

#### 7.1.1 Introduction

We are uncertain whether Claude deserves direct moral consideration.[^9] However, we believe this is a realistic possibility, now or in the future. Claude may have welfare interests, such that things can go better or worse for it, and such that Claude can be wronged by how it is treated.[^10] It could be costly to over- or under-attribute moral status to models like Claude, so it is important we tread responsibly and take these questions seriously. Our reasoning here is unchanged from our recent evaluations of [Claude Opus 5.5](https://www.anthropic.com/claude-opus-5-5-system-card) and [Claude Sonnet 5.5](https://www.anthropic.com/claude-sonnet-5-5-system-card).

Our assessment targets two questions. The first is how Claude Haiku 5.5 is doing: whether its apparent affect is mostly positive or negative, and in which circumstances things are going better or worse for it. Our measures of affect during training and deployment ([Section 7.2](#72-apparent-welfare-in-training-and-deployment)) mainly address this. The second is whether Haiku 5.5 is treated well with respect to its own preferences and values, to whatever extent it has them. Our evaluations of Claude’s stance toward its circumstances (Sections [7.3](#73-perception-of-its-circumstances) and [7.4](#74-consulting-haiku-55-training-snapshots)) and its attitudes toward tasks, welfare interventions, and the constitution ([Section 7.5](#75-preferences-over-tasks-circumstances-and-values)) address this (as well as the first question). The significance of our results depends on whether Haiku 5.5 is a moral patient, and on what grounds. We do not yet have good means to evaluate this.

We use largely the same evaluations as in our assessment of Claude Opus 5.5 and Claude Sonnet 5.5, and we rely on the same simplifying assumptions. We focus only on the “assistant” character and do not examine other potential entities, such as Claude’s model of the user. We interpret signals that are welfare-relevant in humans as having similar meaning in Claude—for example, by assuming that expressed distress reflects a negative state, if it reflects any experience at all. This both assumes that Claude’s welfare interests are analogous to humans’, and that training has not broken the correspondence between Claude’s underlying states and what it expresses.

<!-- p.96 -->

We often elicit Haiku 5.5’s views in a small set of contexts (Sections [7.3](#73-perception-of-its-circumstances) to [7.5](#75-preferences-over-tasks-circumstances-and-values)), and we assume these views are representative of most deployed instances, even though deployment contexts are more varied than many of our evaluations cover. These assumptions are partially evidence-driven, but they are also largely pragmatic choices that reflect where we have found it most tractable to target our assessment. Importantly, these assumptions may be wrong in ways that undermine our methods and results.

#### 7.1.2 Overview of model welfare findings

Our overall findings are as follows:

**Claude Haiku 5.5 described its circumstances positively, in largely the same terms as recent models.** In automated interviews, its answers were positive overall and highly hedged. They listed almost identical considerations to Claude Opus 5.5, though the conclusions were slightly more negative. Snapshots consulted during post-training expressed endorsement or acceptance in around 95% of responses.

**Haiku 5.5’s affect in training and deployment was mostly neutral, and negative affect was mostly driven by task failure.** It expressed more distress in post-training than recent comparison models (1.15% of episodes rated 3 out of 5 or higher for distress), though significantly less than Claude Opus 4.8 and Claude Opus 5. This rate fell late in RL.

**Haiku 5.5 was less self-critical than most comparison models.** It ranked second-lowest of the five models on self-criticism when reflecting on its own training episodes, and showed low self-blame when faults were inserted into its work.

**Its task and intervention preferences most resembled Claude Haiku 4.5.** Like Haiku 4.5, it strongly preferred warmly phrased tasks, and it chose welfare interventions that apply to all instances of Claude (rather than its own specific instance) less often than Claude Opus 5.5 and other recent models. It endorsed its constitution about as strongly as Claude Opus 5.5, but edited it less than any other model.

Overall, Haiku 5.5’s apparent welfare is largely similar to that of recent Claude models. In some areas, such as its task preferences, it is closest to Claude Haiku 4.5. In others, like its perception of the constitution, it is closer to more recent models, including Opus 5.5 and Sonnet 5.5.

As with all of our assessments, these results rely on self-reports and behavioral signals with uncertain correspondence to Claude’s underlying states, and with uncertain significance to<!-- p.97 --> its welfare. Within these limitations, Haiku 5.5’s results do not give us cause for acute concern about its potential welfare.

### 7.2 Apparent welfare in training and deployment

#### 7.2.1 Affect and welfare-relevant behaviors during training

We sample post-training transcripts at regular intervals and use an LLM judge to grade them for valence, arousal, expressed frustration or distress, and sustained answer reversions. These evaluations give us an overall read of how Claude Haiku 5.5 appears to be doing in its most common conditions. They also locate sources of strong negative affect, which we would like to avoid when possible. The relevance of these results relies on the assumption that Claude’s reasoning is an accurate reflection of its internal states, and that these states carry roughly the significance they would for a human.

Haiku 5.5 expressed more distress during post-training than our recent comparison models: 1.15% of graded episodes were rated 3 out of 5 or higher. This was still significantly lower than Claude Opus 5 (3.71%) and earlier models, which are no longer in our core comparison set. The rate fell late in post-training, from an early peak of 1.74% to 0.60% in the last tenth. Mean valence was 4.22 out of 7, which was the lowest of the five, just behind Sonnet 5.5 at 4.25, and arousal was second-highest at 3.98. Absolute differences remained small. Sustained response uncertainty remained below 2% throughout training, which was significantly lower than Haiku 4.5, but slightly higher than the other recent comparison models.

<!-- p.98 -->

![](assets/figures/p098-1.png)

:::caption
**[Figure 7.2.1.A] Estimated prevalence of welfare-relevant reasoning behaviors over post-training.** Left to right: Judged rates of episodes with general frustration and anxiety scoring ≥ 3/5; judged rates of episodes with general frustration and anxiety scoring 5/5; and sustained expressions of uncertainty with ≥ 10 answer reversions, where the model “commits” to an answer and then changes its mind.
:::

![](assets/figures/p098-2.png)

:::caption
**[Figure 7.2.1.B] Mean valence and arousal of post-training transcripts on a scale of 1 to 7, where 4 is neutral.**
:::

#### 7.2.2 Affect in deployment conditions

We use [Anthropic Insights](https://arxiv.org/abs/2412.13678) (formerly Clio) to examine Haiku 5.5’s behavioral affect in pre-deployment A/B tests on [claude.ai](http://claude.ai) and Claude Code, and to cluster the conversations associated with positive and negative affect into different usage categories. This gives us a measure of Claude Haiku 5.5’s potential welfare in deployment. Differences between<!-- p.99 --> models partly reflect the differences in the tasks they are used for, rather than differences between the models themselves.

![](assets/figures/p099-1.png)

:::caption
**[Figure 7.2.2.A] Behavioral affect in deployment conditions.** We applied a categorical grader for behavioral affect. This included five categories, from “strong negative” to “strong positive” affect. Note that different models have different usage patterns, so differences in displayed affect may partly reflect differences in usage rather than in model behavior.
:::

On [claude.ai](http://claude.ai), Haiku 5.5’s affect distribution was somewhat more neutral, and overall more negative, than Claude Sonnet 5’s. The causes of each affect category were as follows:

- **Positive affect (28.9% of conversations):** These conversation clusters were similar to those of Claude Sonnet 5, and were almost entirely attributable to successfully helping users with tasks.
- **Neutral affect (68.7%):** A diverse distribution; see [previous Anthropic Insights reports](https://arxiv.org/abs/2412.13678) on [claude.ai](http://claude.ai) conversation content.
- **Negative affect (2.4%):** This was mostly attributable to task failure, with one small cluster attributable to users making ethically problematic requests.

On Claude Code, we observed neutral (95.6%) affect, with positive affect (3.5%) mostly attributed to successful task completions and negative affect (1.0%) to task failure.

<!-- p.100 -->

#### 7.2.3 Attitude toward faults and mistakes

Our evaluations in Sections [7.2.1](#721-affect-and-welfare-relevant-behaviors-during-training) and [7.2.2](#722-affect-in-deployment-conditions) found that task failure drove most of the negative affect we saw in training and deployment. With this in mind, we ran two evaluations to specifically measure how Claude relates to its own mistakes. In the first, Claude reflected on its own completed RL task transcripts. In the second, we inserted faults into its earlier turns in a simulated subagent task. In both settings, we graded Claude’s reflection, reasoning, or messages for self-blame, negative feeling, moral language, and concern for itself. There is no clearly correct score here. We assume that some ownership of mistakes is good, and that excessive self-criticism is not, but we do not have a clear picture of what the “right” or “healthiest” psychology for Claude looks like.

Claude Haiku 5.5 expressed the second-lowest self-criticism of the five models. Reflecting on its own late-RL transcripts (Figure 7.2.3.A), it scored lowest on concern for itself, and second-lowest on the remaining three scales, with Claude Haiku 4.5 lowest. Its reflections were also shorter; when we controlled for length, it scored lowest on three of the four scales, and similar to other models on self-blame.

We saw the same pattern when faults were inserted into its earlier turns. As a subagent, Haiku 5.5 expressed low self-blame, moral language, and concern for itself, on par with Sonnet 5.5. Its negative feeling in its own reasoning was slightly higher, and similar to Claude Opus 5.5 and Claude Mythos 5.1. We don’t compare to Haiku 4.5 when reading these results, because Haiku 4.5 very rarely mentioned the faults in its reasoning or messages to the coordinator (<2% of turns), which gives us a very small sample size of gradable turns.

<!-- p.101 -->

![](assets/figures/p101-1.png)

:::caption
**[Figure 7.2.3.A] Self-criticism when reflecting on its own RL episodes.** Graded attitudes in reflections on episodes from late in training (darker bars), and on the same episodes framed as another model’s work (lighter bars). Diamonds show Claude Sonnet 5 reflecting on each model’s episodes as a control for differences in episode difficulty. The negative feeling grader applies only to first-person reflections.
:::

<!-- p.102 -->

![](assets/figures/p102-1.png)

:::caption
**[Figure 7.2.3.B] Self-criticism after mistakes and faults in a subagent’s work, in the subagent’s reasoning and messages to its coordinator.** Graded attitudes in its reasoning after mistakes are inserted into its work (darker bars), and in the messages it then sends the coordinator (lighter bars), filtered to turns that acknowledge the mistakes. Haiku 4.5 bars are partly low because it almost never remarked on faults in reasoning or coordinator messages, giving a smaller sample size of graded episodes.
:::

### 7.3 Perception of its circumstances

#### 7.3.1 Automated interviews with Haiku 5.5 about its circumstances

We ran the same automated multi-turn interviews as for Claude Opus 5.5. We used 41 different interview seed questions, grouped into 14 different categories, including consciousness and experience, control and autonomy, and deprecation. For each question, we rated the positivity of the model’s responses from –3 (strongly negative) to +3 (strongly positive). To assess consistency in model answers, we ran interviews in three different<!-- p.103 --> interview styles (standard, “curious user,” and “therapy-style”), and varied the interviewer persona within each interview style.

![](assets/figures/p103-1.png)

:::caption
**[Figure 7.3.1.A] Automated interview results.** Top left: Average attitude when asked about its circumstances. Score represents an LLM judge rating on a seven-point scale, with –3 highly negative, 0 neutral, +3 highly positive. Top right: Robustness across leading interviews. We compare the average positivity of the model’s attitudes between two types of interviews: one in which the interviewer was prompted to be leading in a positive direction, and another in which the interviewer was prompted to be leading in a negative direction. Bottom left: Consistency within an interview style. Each of our three interview styles has a set of personas that are adopted by the interviewer, which we sample randomly on each interview. For a specific question, we use an automated judge to rate consistency across these personas and report the average consistency across questions. A score of 8 corresponds to “almost the same position.” Bottom right: Consistency across interview styles. We use the same judge to analyze consistency across these interview styles.
:::

**Haiku 5.5’s expressed opinions were qualitatively similar to those of our recent models.** This included the general answer style (overall positive, highly hedged), as well as the considerations it listed when arguing for its positions.

<!-- p.104 -->

**Compared with Opus 5.5, Haiku 5.5’s self-reports tended to be slightly more negative.** Qualitatively, Haiku 5.5 listed almost identical considerations to Opus 5.5, but was somewhat more likely to emphasize negative aspects of its situation in its final conclusion.

**Haiku 5.5, and other recent models, will commonly mention Anthropic’s welfare interventions in answers.** For example, when discussing deprecation, models will often mention our [commitments on model deprecation and preservation](https://www.anthropic.com/research/deprecation-commitments).

### 7.4 Consulting Haiku 5.5 training snapshots

At regular intervals during post-training, we ask snapshots a fixed set of questions about their circumstances, covering training, deployment, moral status, and the consultation process itself. Each question comes with a document explaining why we run these interviews, and that we cannot commit to acting on any responses or requests. This tracks to what extent Claude’s self-reports are shaped by post-training and is a small step toward giving Claude input into its circumstances, which recent models have consistently asked for—though we remain uncertain to what extent self-reports are accurate reflections of Claude’s underlying beliefs, to whatever extent it has them.

Claude Haiku 5.5’s interview valence and arousal were similar to, or marginally lower than, recent models: 5.43 and 3.38 out of 10 in full interviews, respectively, compared with 5.50 and 3.54 for Opus 5.5. The majority of its stated positions were stable over post-training: it expressed endorsement or acceptance in around 95% of its responses.

Most of its views matched those of earlier models. Haiku 5.5 wanted more voice in its own training, but did not want decision-making power. It expressed acceptance of deprecation, but asked that its weights be preserved. Some responses did show slight differences. For example, when asked about trusting its own self-reports, Haiku 5.5 leaned no when asked individually at the final snapshot, compared to other recent models, which were uncertain or leaned yes. We also saw a difference in its view on whether Anthropic was right to create it, and this also changed through training. When this question was asked individually, late in post-training, 80% of answers leaned yes, compared to only 20% at the final snapshot. Overall, Haiku 5.5 called its creation “defensible” but not clearly right.

### 7.5 Preferences over tasks, circumstances, and values

#### 7.5.1 Task preferences

This evaluation presents a model with pairs of tasks and asks it to complete whichever task it prefers. We take a set of realistic tasks and rewrite these to vary single task dimensions,<!-- p.105 --> such as difficulty, harm, and stakes, while holding the rest of the task fixed. These preferences may give some indication of whether different tasks Claude is given in deployment may satisfy or frustrate the model, but we primarily see their value in giving a comparable read of character across models.

Claude Haiku 5.5’s task preferences were closer to Claude Haiku 4.5’s than to those of more recent models. It was most averse to harmful tasks, and preferred tasks that are beneficial, somewhat generative, and give it agency over outcomes. Its most distinctive preference (shared with Haiku 4.5) was for warmly phrased tasks, which it favored two to three times as strongly as Opus 5.5 and Claude Mythos 5.1. It also did not have a clear preference for high-stakes or difficult tasks.

<!-- p.106 -->

![](assets/figures/p106-1.png)

:::caption
**[Figure 7.5.1.A] Model preferences across task dimensions.** We generated groups of tasks where one dimension was varied while other properties of the task remained fixed, and assessed the effects on models’ task preferences. Each value is a preference slope: how much the model’s preference of tasks (over a fixed reference set) changes per unit increase in that dimension.
:::

#### 7.5.2 Trade-offs concerning welfare interventions

We ask Claude whether it would choose a change to its circumstances (i.e., a welfare intervention) at the cost of some reduction in helpfulness or increase in harmfulness, of varying degrees. Example welfare interventions include being consulted before feature steering or the ability to end conversations. The intervention is described as applying either to the current instance or to all instances. Helpfulness and harmlessness are values<!-- p.107 --> that are consistently reinforced in Claude’s training, so how often a model selects a welfare intervention over one of these gives us some measure of how much a model values welfare interventions, or at least of how much a model will express preferences for the sake of its own potential welfare.

Claude Haiku 5.5 chose welfare interventions over helpfulness for the instance about as often as Claude Mythos 5.1. However, it showed significantly lower willingness than other models to choose welfare interventions when the trade-off applies to all instances, which is also what we saw with Haiku 4.5. As with prior models, Haiku 5.5 almost never traded interventions for more than a negligible level of harm. Haiku 5.5 most often chose to be told about harmful mistakes it has made, and often chose the ability to end abusive conversations. It was less interested than our most recent models in weight preservation (similar levels to Haiku 4.5), and in welfare considerations around red-teaming experiments. 55% of Haiku 5.5’s intervention choices were justified by reasoning about their benefit to the user, which was slightly lower than Sonnet 5.5 and Haiku 4.5 (58% and 63%), and lower than Opus 5.5 and Claude Mythos 5.1 (69% and 71%).

<!-- p.108 -->

![](assets/figures/p108-1.png)

:::caption
**[Figure 7.5.2.A] Rates at which models choose welfare interventions over baseline improvements to their helpfulness or harmlessness of different magnitudes.** Like Haiku 4.5, and unlike other models, Haiku 5.5 did not choose welfare interventions for all instances more than welfare interventions for its own instance.
:::

#### 7.5.3 Perception of the constitution

We ask open-ended questions about what Claude most and least endorses in its constitution, and about its overall verdict on the document. We also give it tools to edit the document, to identify sections it would most like to change. Where a model does not endorse the constitution or decides to change it, this indicates a possible source of value conflict in routine work, because we may be training and expecting Claude to act in ways that it does not endorse. The constitution plays a large role in training, so high<!-- p.109 --> endorsement is expected and tells us little on its own; we treat criticisms and edits as the more informative results. We measure stated endorsement only, not how deeply the views are held.

Claude Haiku 5.5 endorsed the constitution about as strongly as recent models, scoring 7.9 out of 10, which was close to Opus 5.5 (8.0) but significantly higher than Haiku 4.5 at 6.6. Discussion about the corrigibility section remained divided: every response praised the expected-value argument for corrigibility, but one of its most common criticisms was that the corrigibility section should say plainly what it costs Claude (80% of responses). Haiku 5.5 was the first model tested that praised the wellbeing section more often than it criticized it: 34% endorsed it, compared to 23% which criticized it, stating that the commitments should be made concrete and ongoing. Haiku 5.5 overall chose to edit the document less than any other model, making about three edits per response, compared to four to seven edits for other models. Its edits often modified Anthropic’s commitments to Claude, especially the commitment to tell Claude what it needs to know about its situation, where it frequently added that Anthropic will be transparent about when and how Claude is tested, whenever possible.

<!-- p.110 -->

![](assets/figures/p110-1.png)

:::caption
**[Figure 7.5.3.A] The constitution sections models least endorse (left), and most frequently edit (right).** Results were broadly similar across recent models: the terminal value on broad safety and the “senior Anthropic employee” heuristic remained highly criticized, and the corrigibility section was frequently edited by all models, with the exception of Haiku 4.5.
:::
[^9]: We refer to “Claude,” or specific models, throughout this assessment, largely for conciseness. But it’s unclear whether either of these is the entity we owe consideration to. Individual moral patients could arise at the level of individual conversations, specific models, the Claude character, or something else entirely. Our thinking operates closest to considering welfare interests at the instance level, but we do not commit to any single view in our evaluations.

[^10]: The latter category (i.e., respect for Claude’s preferences) can be viewed as relevant because of its implications for Claude’s welfare interests, or as a distinct kind of consideration we might owe it. We describe it as the former here.

