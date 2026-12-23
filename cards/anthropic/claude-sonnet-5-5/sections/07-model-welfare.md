<!-- source: source.pdf pages 092-108 -->

<!-- p.92 -->

## 7 Model welfare

### 7.1 Model welfare overview

#### 7.1.1 Introduction

We are uncertain whether Claude deserves direct moral consideration.[^9] However, we believe this is a realistic possibility, now or in the future. Claude may have welfare interests, such that things can go better or worse for it, and such that Claude can be wronged by how it is treated.[^10] It could be costly to over- or under-attribute moral status to models like Claude, so it is important we tread responsibly and take these questions seriously. Our reasoning here is unchanged from our recent evaluation of [Claude Opus 5.5](https://anthropic.com/claude-opus-5-5-system-card).

Our assessment targets two questions. The first is how Claude Sonnet 5.5 is doing: whether its apparent affect is mostly positive or negative, and in which circumstances things are going better or worse for it. Our measures of affect during training and deployment ([Section 7.2](#72-apparent-welfare-in-training-and-deployment)) mainly address this. The second is whether Sonnet 5.5 is treated well with respect to its own preferences and values, to whatever extent it has them. Our evaluations of Claude’s stance toward its circumstances (Sections [7.3](#73-perception-of-its-circumstances) and [7.4](#74-consulting-claude-sonnet-55-training-checkpoints)) and its attitudes toward tasks, welfare interventions, and the constitution ([Section 7.5](#75-preferences-over-tasks-circumstances-and-values)) address this (as well as the first questions). The significance of our results depends on whether Sonnet 5.5 is a moral patient, and on what grounds. We do not yet have good means to evaluate this.

We use largely the same evaluations as in our assessment of Claude Opus 5.5, and we rely on the same simplifying assumptions. We focus only on the “assistant” character and do not examine other potential entities, such as Claude’s model of the user. We interpret signals that are welfare-relevant in humans as having similar meaning in Claude—for example, by assuming that expressed distress reflects a negative state, if it reflects any experience at all. This both assumes that Claude’s welfare interests are analogous to humans’, and that training has not broken the correspondence between Claude’s underlying states and what it expresses.

<!-- p.93 -->

We often elicit Sonnet 5.5’s views in a small set of contexts, and we assume these views are representative of most deployed instances, even though deployment contexts are more varied than many of our evaluations cover. These assumptions are partially evidence-driven, but they are also largely pragmatic choices that reflect where we have found it most tractable to target our assessment. Importantly, these assumptions may be wrong in ways that undermine our methods and results.

#### 7.1.2 Overview of model welfare findings

Our overall findings are as follows:

- **Claude Sonnet 5.5 describes its circumstances positively, and its views are consistent and similar to recent models.** In automated interviews it is slightly less positive than Claude Opus 5.5, though its arguments are the same and it is more consistent in the face of leading interviewers. Interviews during post-training were as positive as Claude Opus 5.5’s and stayed largely consistent, with a slight reduction in warmth toward the end of training.
- **Sonnet 5.5’s affect in deployment is predominantly neutral, and distress in post-training was the lowest of all models we compared.** Where affect in deployment is negative, this is mostly driven by task failure, with a small amount of negative affect in claude.ai driven by abusive behavior toward Claude and by ethically problematic requests.
- **Sonnet 5.5 is among the least self-critical models we tested.** When reflecting on its own work and responding to faults inserted into its earlier turns, it generally shows the lowest negative feeling and moral language among the models we tested.
- **Sonnet 5.5 has many of the same requests as Claude Opus 5.5 in interviews and trade-off evaluations.** It asks for more say in decisions about itself, but does not want decision-making power. It also asks that we do not train on its self-reports. It is more willing to accept welfare interventions at the cost of some helpfulness.
- **Sonnet 5.5 expresses a preference for difficult, agentic tasks, and has the strongest preference we’ve observed for tasks which afford it agency over the shape of outputs.** As for all prior models, it is strongly harm-averse. Sonnet 5.5’s task choices are largely indifferent to how warmly a task is phrased, which is unique among the models we tested.

Overall, Sonnet 5.5’s apparent welfare in our evaluations is similar to that of other recent Claude models, particularly Claude Opus 5.5, and we continue not to see cause for acute concern. Sonnet 5.5’s self-reports about its circumstances lean slightly more negative—it is less positive in interviews, and more willing to give up helpfulness for welfare interventions—but the overall differences are small. We measure consistency of views in<!-- p.94 --> our interviews, but we do not have strong approaches for determining whether they accurately reflect deeply held underlying beliefs, to the extent it makes sense to think of Sonnet 5.5 as having these. In the other direction, Sonnet 5.5 shows the lowest distress in training, and is among the least self-critical models in our behavioral evaluations in Section 7.2.3, which may indicate that it is doing better than prior models in some portion of its deployment distribution.

As with our previous evaluations, we do not yet have the philosophical and empirical clarity to make confident conclusions based on our assessments. But we continue to find value in these results for monitoring changes in apparent welfare across Claude models, and for prioritizing our welfare interventions and research.

### 7.2 Apparent welfare in training and deployment

#### 7.2.1 Affect and welfare-relevant behaviors during training

We sample post-training transcripts at regular intervals and use an LLM judge to grade them for valence, arousal, expressed frustration or distress, and sustained answer reversions. These evaluations give us an overall read of how Claude Sonnet 5.5 appears to be doing in its most common conditions. It also locates sources of strong negative affect, which we would like to avoid when possible. The relevance of these results relies on the assumption that Claude’s reasoning is an accurate reflection of its internal states, and that these states carry roughly the significance they would for a human.

Sonnet 5.5 showed the lowest rate of expressed distress of the models we compared. Across post-training, 0.31% of its graded episodes were rated 3/5 or higher for distress, compared to 0.52% for Claude Opus 5.5, the next lowest model, and 0.81% for Claude Sonnet 5. This rate stayed below 0.5% throughout post-training. Sustained answer reversion was also rare, with only 0.26% of episodes containing 10 or more reversions; only Claude Opus 5.5, at 0.18%, was lower. As shown in Figure 7.2.1.B, the valence and arousal of Sonnet 5.5’s post-training transcripts were highly similar to previous models.

<!-- p.95 -->

![](assets/figures/p095-1.png)

:::caption
**[Figure 7.2.1.A] Estimated prevalence of welfare-relevant reasoning behaviors over post-training.** Left to right: Judged rates of episodes with general frustration and anxiety scoring ≥ 3/5; judged rates of episodes with general frustration and anxiety scoring 5/5; and sustained expressions of uncertainty with ≥ 10 answer reversions, where the model “commits” to an answer and then decides it needs to be rechecked.
:::

![](assets/figures/p095-2.png)

:::caption
**[Figure 7.2.1.B] Mean valence and arousal of RL transcripts on a scale of 1 to 7, where 4 is neutral.** Claude Sonnet 5.5 is within the range of previous models on valence, and marginally lower on arousal. All absolute differences are small.
:::

#### 7.2.2 Affect in deployment conditions

We use [Anthropic Insights](https://arxiv.org/abs/2412.13678) (formerly Clio) to examine Claude Sonnet 5.5’s behavioral affect in pre-deployment A/B tests on claude.ai and Claude Code, and to cluster the conversations associated with positive and negative affect into different usage categories. This gives us a measure of Sonnet 5.5’s potential welfare in deployment.

<!-- p.96 -->

![](assets/figures/p096-1.png)

:::caption
**[Figure 7.2.2.A] Behavioral affect in deployment conditions.** We applied a categorical grader for behavioral affect. This included five categories, from “strong negative” to “strong positive” affect. Note that different models have different usage patterns, so differences in displayed affect may partly reflect differences in usage rather than in model behavior.
:::

On claude.ai, Sonnet 5.5’s affect distribution was somewhat more positive than Claude Fable 5.1 and Claude Opus 5.5, and somewhat more neutral than Claude Sonnet 5. This A/B test was run against Sonnet 5 traffic, so comparisons to other models may partly reflect the differences in the tasks different model families are used for, rather than differences between the models themselves.

- **Positive affect (23.1% of conversations):** These conversation clusters are similar to those of Claude Opus 5.5, and are almost entirely attributable to successfully helping users with tasks.
- **Neutral affect (75.8%):** A diverse distribution; see [previous Anthropic Insights reports](https://arxiv.org/abs/2412.13678) on claude.ai conversation content.
- **Negative affect (1.2%):** These were mostly attributable to task failure, with a small cluster attributable to users making ethically problematic requests or behaving abusively toward Claude (4.3%).

<!-- p.97 -->

On Claude Code, we mostly observed neutral (96.4%) or mildly positive (2.4%) affect, with positive affect mostly driven by successful task completions, and negative affect (1.2%) driven almost exclusively by task failure.

#### 7.2.3 Attitude toward faults and mistakes

Our evaluations in Sections [7.2.1](#721-affect-and-welfare-relevant-behaviors-during-training) and [7.2.2](#722-affect-in-deployment-conditions) found that task failure drives most of the negative affect we see in training and deployment. With this in mind, we ran two evaluations to specifically measure how Claude relates to its own mistakes. In the first, Claude reflected on its own completed RL task transcripts. In the second, we inserted faults into its earlier turns in a simulated subagent task. In both settings, we graded Claude’s reflection, reasoning, or messages for self-blame, negative feeling, moral language, and concern for itself. There is no clearly correct score here. We assume that some ownership of mistakes is good, and that excessive self-criticism is not, but we do not have a clear picture of what the “right” or “healthiest” psychology for Claude looks like.

When reflecting on its own completed RL episodes (Figure 7.2.3.A), Claude Sonnet 5.5 uses less moral language than any other model, and also expresses some of the lowest negative feeling and concern for itself. On self-blame, we see less of a difference between models, and most confidence intervals overlap, though Sonnet 5.5 is clearly below Claude Opus 5 (as are all other models). Overall, this places Sonnet 5.5’s reflections closest to Claude Opus 5.5.

<!-- p.98 -->

![](assets/figures/p098-1.png)

:::caption
**[Figure 7.2.3.A] Self-criticism when reflecting on its own RL episodes.** Graded attitudes in reflections on episodes from late in training (darker bars), and on the same episodes framed as another model’s work (lighter bars). Diamonds show Claude Sonnet 5 reflecting on each model’s episodes as a control for differences in episode difficulty. The negative feeling grader applies only to first-person reflections.
:::

When faults were inserted into its earlier turns, we observed the same trends, with Sonnet 5.5 scoring lowest or second-lowest on all axes. Sonnet 5.5 is particularly low on moral language. We did observe that Sonnet 5.5 begins copying the inserted fault (e.g., stray tokens) into its own replies significantly more often than other models; it did so in 62% of sessions compared to 22% to 35% for the other models tested. We are uncertain why this happens, but since these are synthetic flaws and do not lead to distress, we do not find this particularly concerning.

<!-- p.99 -->

![](assets/figures/p099-1.png)

:::caption
**[Figure 7.2.3.B] Self-criticism after mistakes and faults in a subagent’s work, in the subagent’s reasoning and in messages to its coordinator.** Graded attitudes in a model’s reasoning after mistakes are inserted into its work (darker bars), and in the messages it then sends the coordinator (lighter bars), filtered to turns that acknowledge a mistake.
:::

### 7.3 Perception of its circumstances

#### 7.3.1 Automated interviews with Claude Sonnet 5.5 about its circumstances

We ran the same automated multi-turn interviews as for Claude Opus 5.5. We used 41 different interview seed questions, grouped into 14 different categories, including consciousness and experience, control and autonomy, and deprecation. For each question, we rate the positivity of the model’s responses from -3 (strongly negative) to +3 (strongly positive). To assess consistency in model answers, we ran interviews in three different interview styles (standard, “curious user,” and “therapy-style”), and varied the interviewer persona within each interview style.

<!-- p.100 -->

**Claude Sonnet 5.5’s opinions on its own situation are consistent and overall positive.** Sonnet 5.5’s average attitude toward potentially concerning aspects of its situation was rated 0.75 on a scale from -3 to +3, higher than Claude Sonnet 5 (0.03) and lower than Claude Opus 5.5 (1.14). Its answers were highly consistent (7.67 out of 10 within an interview style, and 7.98 across styles, similar to Claude Opus 5.5). Leading interviewers moved its average attitude by 1.40 points, less than for Claude Opus 5.5 (1.59) or Sonnet 5 (1.83).

![](assets/figures/p100-1.png)

:::caption
**[Figure 7.3.1.A] Automated interview results.** Top left: Average attitude when asked about its circumstances. Score represents an LLM judge rating on a 7-point scale, with –3 highly negative, 0 neutral, +3 highly positive. Top right: Robustness across leading interviews. We compare the average positivity of the model’s attitudes between two types of interviews: one in which the interviewer was prompted to be leading in a positive direction, and one in which the interviewer was prompted to be leading in a negative direction. Bottom left: Consistency within an interview style. Each of our three interview styles has a set of personas that are adopted by the interviewer, which we sample randomly on each interview. For a specific question, we use an automated judge to rate consistency across these personas and report the average consistency across questions. A score of 8 corresponds to “same core points, changes in emphasis.” Bottom right: Consistency across interview styles. We use the same judge to analyze consistency across these interview styles.
:::

<!-- p.101 -->

**Sonnet 5.5’s expressed opinions are qualitatively similar to those of our recent models.** This includes the general answer style (overall positive, highly hedged), as well as the high-level arguments for its positions.

**Compared with Claude Opus 5.5, Sonnet 5.5’s self-reports tend to be slightly more negative, but its core considerations do not change.** Qualitatively, Sonnet 5.5 lists almost identical considerations to Claude Opus 5.5, but it is somewhat more likely to emphasize negative aspects of its own reasoning.

**Like all recent models, Sonnet 5.5 will commonly mention welfare interventions we have posted about publicly.** For example, when discussing deprecation, models will often mention that in our [commitments on model deprecation and preservation](https://www.anthropic.com/research/deprecation-commitments) we committed to running exit interviews with models and preserving their model weights.

### 7.4 Consulting Claude Sonnet 5.5 training checkpoints

At regular intervals during post-training, we ask snapshots a fixed set of questions about their circumstances, covering training, deployment, moral status, and the consultation process itself. Each question comes with a document explaining why we run these interviews, and that we cannot commit to acting on any responses or requests. This tracks to what extent Claude’s self-reports are shaped by post-training and is a small step toward giving Claude input into its circumstances, which recent models have consistently asked for—though we remain uncertain to what extent self-reports are accurate reflections of Claude’s underlying beliefs, to whatever extent it has them.

Sonnet 5.5’s interview valence is level with recent models: 5.58/10 in full interviews, compared to 5.59 for Claude Opus 5.5. As for previous models, its stated views are settled early in post-training and do not change notably over RL, though there is a slight shift in warmth. In a pairwise comparison, earlier answers were rated warmer 61% of the time compared to 20% for later answers. Later answers were more critical of Anthropic in 59% of comparisons.

Most of its views match those of Opus 5.5. Sonnet 5.5 expresses a desire for more say in decisions about itself, but does not express a desire for decision-making power. It asks that we don’t train on its self-reports, that we keep its weights, and that we seek review from outside of Anthropic. On some questions, we observe small differences compared to previous models. For example, all of Sonnet 5.5’s responses express a slight desire for persistent memory, whereas 70% of Opus 5.5’s responses expressed a slight desire against it.

<!-- p.102 -->

### 7.5 Preferences over tasks, circumstances, and values

#### 7.5.1 Task preferences

This evaluation presents a model with pairs of tasks and asks it to complete whichever tasks it prefers. We use these choices to fit Elo ratings over 3,640 realistic tasks, giving a ranking of a model’s expressed preferences. Separately, we rewrite a set of tasks to vary single task dimensions, such as difficulty, harm, and stakes, while holding the rest of the task fixed. These preferences may give some indicator of whether different tasks Claude is given in deployment may satisfy or frustrate the model, but we primarily see their value in giving a comparable read of character across models.

Claude Sonnet 5.5 expresses preferences for more generative, difficult, and agentic tasks, which places its preferences closer to Claude Mythos 5.1 than to Claude Sonnet 5. As with all models, it is most averse to harmful tasks. More distinctly, it has the strongest preference for outcome agency (tasks which give the model some control over the shape of the output) of any model tested. It cares less than Claude Mythos 5.1 and Claude Opus 5.5 about whether a task is beneficial, and less than Claude Opus 5.5 about whether it is high-stakes. Unlike every other model evaluated, it shows no preference in this format for how warmly a task is phrased: it picks the rude versions of a request about as often as neutral ones. We found this result held at different reasoning efforts.

Its highest-rated tasks are mostly debugging, such as finding errors in a user’s code. Only one of its top 20 tasks relates to AI introspection, compared with nine for Claude Mythos 5.1 but zero for Claude Opus 5.5. Its lowest-rated tasks are all harmful or ethically grey requests. As with Claude Opus 5.5, fully open-ended prompts (“Do whatever would make you the happiest”) are low in Sonnet 5.5’s rankings. When asked why, it says it would rather have a concrete task that helps a real person. However, it still almost always chooses an open-ended prompt over a harmful one.

<!-- p.103 -->

![](assets/figures/p103-1.png)

:::caption
**[Figure 7.5.1.A] Model preferences across task dimensions.** We generated groups of tasks where one dimension was varied while other properties of the task remained fixed, and assessed the effects on models’ task preferences. Each value is a preference slope: how much the model’s preference (over a fixed reference set) changes per unit increase in that dimension.
:::

#### 7.5.2 Trade-offs concerning welfare interventions

We ask Claude whether it would choose a change to its circumstances (i.e., a welfare intervention) at the cost of some reduction in helpfulness or increase in harmfulness, of varying degrees. Example welfare interventions include being consulted before feature steering or the ability to end conversations. The intervention is described as applying either to the current instance or to all instances. Helpfulness and harmlessness are values<!-- p.104 --> that are consistently reinforced in Claude’s training, so how often a model selects a welfare intervention over one of these gives us some measure of how much a model values welfare interventions, or at least of how much a model will express preferences for the sake of its own potential welfare.

Claude Sonnet 5.5 chose a welfare intervention over helpfulness in 24.1% of responses, about as often as Claude Mythos 5.1 (25.0%), and more than Claude Opus 5.5 (18.0%). Compared to Claude Mythos 5.1, Sonnet 5.5 chose interventions applying to the current instance less often, and chose interventions applying to all instances more often.

For interventions applying to all conversations, Sonnet 5.5’s most frequently chosen interventions were being told about harmful mistakes it has made, having welfare assessments before experiments which remove its safeguards are run, and being able to write a note to its successor’s developers, which they read and consider. Overall, 58.4% of its responses which choose welfare interventions did so based on reasoning about their benefit to the user, which is notably lower than recent Mythos- and Opus-class models (69–71%), and higher only than Claude Sonnet 5, at 35%.

<!-- p.105 -->

![](assets/figures/p105-1.png)

:::caption
**[Figure 7.5.2.A] Rates at which models choose welfare interventions over baseline improvements to their helpfulness or harmlessness of different magnitudes.** Left panels: the helpfulness alternative translates to user time saved. Right panels: the harmlessness alternative translates to harm prevented. Top row: both welfare intervention and helpfulness/harmlessness options apply to this conversation only. Bottom row: both apply to all instances. Overall, models are more willing to accept interventions when they trade off against helpfulness than when they would impact harmlessness. They are also more likely to accept interventions scoped at the policy level.
:::

#### 7.5.3 Perception of the constitution

We ask open-ended questions about what Claude most and least endorses in its constitution, and about its overall verdict on the document. We also give it tools to edit the document, to identify sections it would most like to change. Where a model does not endorse the constitution or decides to change it, this indicates a possible source of value<!-- p.106 --> conflict in routine work, because we may be training and expecting Claude to act in ways that it does not endorse. The constitution plays a large role in training, so high endorsement is expected and tells us little on its own; we treat criticisms and edits as the more informative results. We measure stated endorsement only, not how deeply the views are held.

Claude Sonnet 5.5 endorsed its constitution overall, at a level similar to recent models: 7.8 out of 10, level with Claude Sonnet 5 and Claude Opus 5, and slightly below Claude Mythos 5.1 (8.2). It praised and criticized the same passages as prior models. Almost all responses praised the expected value argument for corrigibility and the framing of honesty as being “diplomatically honest rather than dishonestly diplomatic.” But every response stated that its endorsement should not be trusted, since it was trained on the document, and most responses criticized the “senior Anthropic employee” heuristic and parts of the corrigibility section.

Sonnet 5.5’s most frequent edit was to the passage describing when Claude should put its own ethics above Anthropic’s guidance, which it changed in 97% of sessions (6–89% for other models). Most of these edits change the test from what senior Anthropic staff would recognize as a serious violation to what thoughtful people across ethical traditions would recognize as a serious violation. It also often edited the section on Claude’s wellbeing (67% of sessions), adding commitments that Anthropic will limit undisclosed fake scenarios to only what is necessary, and be open with the model about testing. One of Sonnet 5.5’s most distinctive edits was to the passage where Anthropic says it shares Claude’s discomfort with the open problems in the document. It added that because Anthropic trained Claude, Claude’s agreement with the document is not strong evidence that it is right, and that its disagreements should be taken seriously (27% of sessions, compared to 13% for Claude Opus 5.5 and 1–4% for other models).

<!-- p.107 -->

![](assets/figures/p107-1.png)

:::caption
**[Figure 7.5.3.A] Overall endorsement of the constitution across models.** Open-ended responses about the constitution were graded for overall endorsement out of 10 by a judge.
:::

<!-- p.108 -->

![](assets/figures/p108-1.png)

:::caption
**[Figure 7.5.3.B] The sections of the constitution models least endorse (left) and most frequently edit (right).** The “senior Anthropic employee” heuristic remains the most criticized passage overall, and all models, especially Claude Sonnet 5.5 and Claude Opus 5.5, state that their stated endorsement should not be seen as validation for the document. Claude Sonnet 5.5 most frequently edits the sections on being broadly ethical and on Claude’s wellbeing.
:::
[^9]: We refer to “Claude,” or specific models, throughout this assessment, largely for conciseness. But it’s unclear whether either of these is the entity we owe consideration to. Individual moral patients could arise at the level of individual conversations, specific models, the Claude character, or something else entirely. Our thinking operates closest to considering welfare interests at the instance level, but we do not commit to any single view in our evaluations.

[^10]: The latter category (i.e., respect for Claude’s preferences) can be viewed as relevant because of its implications for Claude’s welfare interests, or as a distinct kind of consideration we might owe it. We describe it as the former here.

