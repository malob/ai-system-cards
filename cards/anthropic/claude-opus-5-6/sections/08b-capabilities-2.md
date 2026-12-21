<!-- source: source.pdf pages 237-269 -->

<!-- p.237 -->

### 8.13 Multimodal

#### 8.13.1 Chartography

[Chartography](https://surgehq.ai/blog/chartography) is a chart-understanding benchmark from Surge AI with 100 tasks on specialized chart types rarely evaluated in existing benchmarks, including Kaplan–Meier charts, candlestick charts, contour maps, wind rose diagrams, Sankey diagrams, Bode plots, and 3D surface plots. Because different chart types can be read to different degrees of precision, each answer is graded against an acceptable range set by experts for that specific chart, rather than against a single fixed tolerance.

We configured Opus 5.6 and Sonnet 5.6 with adaptive thinking at Max effort unless otherwise noted, with and without tools. With tools, the model was given a container, with the image file and standard libraries installed, and an image-cropping tool. Our implementation of Chartography uses the tasks and expert-determined acceptable-answer ranges from the [official repository](https://github.com/surge-ai/chartography). To ensure comparable grading across models, we followed the Surge AI Leaderboard in using Gemini 3.5 Flash as a grader. Some previous [system cards](https://www.anthropic.com/system-cards) showed slightly lower scores because they used Claude Sonnet 4.6 as the grader for Claude models only.

Opus 5.6 scored 77.8% without tools and 92.0% with tools, and Sonnet 5.6 scored 78.2% without tools and 89.4% with tools.[^10] Fable 5.2 scored 73.4% without tools and 91.6% with tools, Opus 5.5 scored 64.4% and 89.0%, and Sonnet 5.5 scored 61.6% and 90.2%.

<!-- p.238 -->

![](assets/figures/p238-1.png)

:::caption
**[Figure 8.13.1.A] Chartography scores.** Models were evaluated with adaptive thinking at Max effort. Striped bars show scores without tools; solid bars show scores with tools. Scores are averaged over five runs. Error bars show 95% CIs.
:::

Without tools, Opus 5.6 and Sonnet 5.6 outperformed Fable 5.2, Opus 5.5, and Sonnet 5.5 at all effort levels. Their lowest-effort scores matched or exceeded Fable 5.2’s highest at less than a thirtieth of the cost per task. With tools, at lower effort levels, they outperformed all three models at matched cost; at Max effort, they scored within 3 points of all three for less than half the cost.

<!-- p.239 -->

![](assets/figures/p239-1.png)

:::caption
**[Figure 8.13.1.B] Chartography scores by cost per task.** Models were evaluated with adaptive thinking at various effort levels. Dashed lines show scores without tools; solid lines show scores with tools. We use the effort parameter to adjust the amount of test-time compute spent. Scores are averaged over five runs at each effort level. Error bars show 95% CIs. The y-axis has a break between 0% and 40%.
:::

Most Chartography figures come from public sources, and we previously found that Fable 5.2 could answer some questions from memory of the underlying raw data. To check the effect on scores, we redrew the charts for all 100 tasks with new data and answers, creating several novel tasks of roughly equivalent difficulty for each original task, and ran five models on both sets without tools. Opus 5.6 scored 79.5% on the original charts and 87.3% on the redrawn ones. These runs were separate from those in Figure 8.13.1.A and used Sonnet 4.6 as the grader.

Sonnet 5.6 scored 76.3% on the original charts and 81.8% on the redrawn ones.

Over all 100 tasks, all five models scored higher on the redrawn charts. Opus 5.6’s increase (about 8 points) was comparable to Sonnet 5.5’s. Sonnet 5.6 gained 5.5 points, Opus 5.5 about 4, and Fable 5.2 about 3. However, because the redrawn charts may differ in difficulty, this check can neither fully show nor rule out an effect of memory.

<!-- p.240 -->

![](assets/figures/p240-1.png)

:::caption
**[Figure 8.13.1.C] Chartography scores on original and redrawn charts, without tools.** To check whether models relied on memory of the charts used in the evaluation, we redrew them with new data and answers, in runs separate from those in Figure 8.13.1.A. Lighter bars show scores on the original charts; darker bars show scores on the redrawn charts. Models were evaluated with adaptive thinking at Max effort. All models were graded by Claude Sonnet 4.6; answers it failed to grade (1–3%) were excluded. These scores are not comparable with those reported by Surge AI, in Figures 8.13.1.A and 8.13.1.B, or in the [Claude Fable 5.2 and Claude Mythos 5.2 System Card](https://www.anthropic.com/claude-fable-5-2-mythos-5-2-system-card). Scores are averaged over five runs. Error bars show 95% CIs across runs.
:::

#### 8.13.2 BenchCAD 2.1

[BenchCAD 2.1](https://github.com/BenchCAD-org/benchcad-2-main/releases/tag/v2.1) tests whether models can rebuild parts, assemblies, and circuit boards from engineering drawings and rendered images. Problems are scored with partial credit, and we report the mean score over its Core set of 100 problems.

We configured Opus 5.6 and Sonnet 5.6 with adaptive thinking at Max effort unless otherwise noted. In the setting without tools, we used our own implementation of the benchmark’s protocol, in which the model writes code, sees the code’s output and the rendered images, and can revise for up to 60 rounds and 500,000 output tokens. In the setting with tools, the model was provided with a shell, a file editor, and an image-zoom tool, with thinking-block clearing enabled and no limit on rounds or total tokens. Both settings use the benchmark’s official scorer.

<!-- p.241 -->

Opus 5.6 scored 89.5% without tools and 91.4% with tools. Fable 5.2 scored 75.4% without tools and 83.5% with tools, Opus 5.5 scored 49.0% and 65.3%, and Sonnet 5.5 scored 46.8% and 60.9%. Sonnet 5.6 scored 64.5% without tools and 82.0% with tools.

![](assets/figures/p241-1.png)

:::caption
**[Figure 8.13.2.A] BenchCAD 2.1 Core scores.** Models were evaluated with adaptive thinking at Max effort. Striped bars show scores without tools; solid bars show scores with tools. Scores are averaged over five runs. Error bars show 95% CIs.
:::

At matched cost, Opus 5.6 outperformed Fable 5.2, Opus 5.5, and Sonnet 5.5. Opus 5.6 at Xhigh effort outperformed Fable 5.2 at Max effort without tools, at under a fifth of the cost, and matched it with tools, at under a tenth.

Sonnet 5.6 also outperformed these models at matched cost, although Fable 5.2 surpassed it at higher cost. In both settings, Sonnet 5.6 at High effort outperformed Opus 5.5 and Sonnet 5.5 at Max effort, at about a third of the cost or less.

<!-- p.242 -->

![](assets/figures/p242-1.png)

:::caption
**[Figure 8.13.2.B] BenchCAD 2.1 Core scores by estimated API cost per task.** Models were evaluated with adaptive thinking at various effort levels. Dashed lines show scores without tools; solid lines show scores with tools. Scores are averaged over five runs at each effort level. Error bars show 95% CIs.
:::

#### 8.13.3 OSWorld 2.1 (offline set)

OSWorld 2.1 is a benchmark of 108 long-horizon computer use tasks in which an agent operates a live Ubuntu virtual machine via screenshots and mouse and keyboard actions. As in previous system cards, we report two metrics: the partial score (mean per-task credit across checkpoints) and the strict pass rate (the fraction of tasks with a score of at least 0.999 out of 1), each as a single-attempt score (Pass@1), averaged over five independent attempts per task. We used the benchmark’s default settings (1080p resolution and a maximum of 500 model turns per task) and Claude Opus 4.8 for tasks that require a model grader.

<!-- p.243 -->

We report the benchmark’s official offline set: the 82 (of 108) tasks on the benchmark’s offline task list, in which the agent’s virtual machine has no internet access. We reran the previously released Claude models after minor grading fixes; their scores differ slightly from those in the most recent system cards. We evaluated all Claude models without model fallbacks. Our safety monitor stopped no Opus 5.6 or Sonnet 5.6 attempts. Claude models used the Claude API’s context compaction. We ran GPT-6.3 Astra and GPT-6.2 Sol on the same 82 tasks through OpenAI’s API, with OpenAI’s own context compaction, and Gemini 4 Neon on the same tasks through Google’s Vertex AI, without context compaction: all text stayed in context, and older screenshots were dropped so that typically the newest 45 to 90 remained.

At Max effort, Opus 5.6 achieved a partial score of 89.9% and a strict pass rate of 57.6%.

At Max effort, Sonnet 5.6 achieved a partial score of 89.1% and a strict pass rate of 56.1%.

Reevaluated on the same tasks and graders at Max effort, Fable 5.2 scored 89.6% partial and 56.3% strict pass, Opus 5.5 scored 87.2% partial and 54.1% strict pass, and Sonnet 5.5 scored 84.0% partial and 48.8% strict pass.

We found that grading code or answers for at least 22 of the 82 tasks had leaked into our training data. With those tasks excluded, Opus 5.6’s and Sonnet 5.6’s partial scores dropped by about 2 points, and their strict pass rates changed by less than 1 point.

<!-- p.244 -->

![](assets/figures/p244-1.png)

:::caption
**[Figure 8.13.3.A] OSWorld 2.1 (offline set) scores across models.** Bars show the partial score and strict pass rate at Max effort (Xhigh for Gemini 4 Neon, its highest setting), with 95% CIs over the five attempts per task; pale gray bars are GPT and Gemini models.
:::

<!-- p.245 -->

![](assets/figures/p245-1.png)

:::caption
**[Figure 8.13.3.B] OSWorld 2.1 (offline set) price and performance for Opus 5.6, Sonnet 5.6, Fable 5.2, Claude Opus 5.5, and Sonnet 5.5, with GPT-6.3 Astra, GPT-6.2 Sol, and Gemini 4 Neon.** Each point on a line is one reasoning effort setting (Low to Max, from left to right; Low to Xhigh for Gemini 4 Neon), positioned at its mean cost per task, with partial-credit scores averaged over five attempts per task. Thin gray lines are GPT and Gemini models. The y-axis has a break between 0% and 60%.
:::

<!-- p.246 -->

![](assets/figures/p246-1.png)

:::caption
**[Figure 8.13.3.C] OSWorld 2.1 (offline set) price and strict pass rate for Opus 5.6, Sonnet 5.6, Fable 5.2, Opus 5.5, and Sonnet 5.5, with GPT-6.3 Astra, GPT-6.2 Sol, and Gemini 4 Neon.** Strict pass rate counts an attempt as passed when it reaches a score of at least 0.999 out of 1, averaged over five attempts per task. All other details are the same as in Figure 8.13.3.B. The y-axis has a break between 0% and 25%.
:::

#### 8.13.4 RoboDojo

RoboDojo is a public benchmark of simulated two-arm tabletop manipulation. The tasks include stacking bowls, pouring liquid, plugging in a charger, and making toast. They test generalization, precision, long-horizon execution, memory, and open-vocabulary instruction following. The model sees camera images and moves the robot through tool calls, and the benchmark’s checker decides success. We ran 41 of its 42 simulation tasks on 10 layouts each, with adaptive thinking at Max effort. We used our own implementation of the harness, so scores are not comparable with the authors’ or other published results. We ran all models ourselves, and their setups differed in some respects (see [Appendix 9.3](#93-robodojo-evaluation-details)).

<!-- p.247 -->

Both models improved substantially on their predecessors. Opus 5.6 scored 82.2%, about twice as high as Opus 5.5 (39.4%) and well above Fable 5.2 (64.9%), with its largest gains on precision and long-horizon tasks. It succeeded over half the time at inserting a key and at storing tools in a toolbox, two tasks that neither earlier model completed. Using our harness, Opus 5.6 also scored above GPT-6.3 Astra (75.5%), GPT-6.2 Sol (53.2%), and Gemini 4 Neon (44.2%).

Sonnet 5.6 scored 59.6%, up from Sonnet 5.5 (37.6%), surpassing Opus 5.5 and approaching Fable 5.2. Using our harness, Sonnet 5.6 also scored above GPT-6.2 Sol and Gemini 4 Neon.

![](assets/figures/p247-1.png)

:::caption
**[Figure 8.13.4.A] RoboDojo scores.** Success rate averaged over five task groups, with adaptive thinking at Max effort (Xhigh for Gemini 4 Neon, its highest setting). Error bars show 95% CIs over task layouts, not across runs.
:::

#### 8.13.5 ERQA

ERQA is a public benchmark from Google DeepMind with 400 multiple-choice questions on embodied reasoning over real-world images. It tests spatial, trajectory, action, and task reasoning, as well as state estimation, pointing, and reasoning across multiple views. Models answered each question once, with adaptive thinking at Max effort and no tools. We used the authors’ letter-only prompt and checked each answer for equivalence with the correct letter.

<!-- p.248 -->

Both models improved on their predecessors. Opus 5.6 scored 89.3%, up from Opus 5.5 (80.5%).

Sonnet 5.6 scored 84.8%, up from Sonnet 5.5 (76.8%) and on par with Fable 5.2 (83.5%).

![](assets/figures/p248-1.png)

:::caption
**[Figure 8.13.5.A] ERQA scores.** Accuracy with adaptive thinking at Max effort. Error bars show 95% CIs.
:::

### 8.14 Real-world professional tasks

#### 8.14.1 Remote Labor Index

Remote Labor Index (RLI), created by the Center for AI Safety and Scale AI, measures how well AI agents complete real freelance projects. Scale AI ran this evaluation on Opus 5.6. The index has 240 projects covering work such as game development, product design, architecture, and data analysis, most sourced from online freelance platforms. Each project includes a brief, input files, and a deliverable produced by a human professional. Human evaluators compare the agent’s deliverable with the professional’s. The automation rate is the percentage of projects for which the agent’s deliverable is judged to complete the project at least as well as the professional’s.

<!-- p.249 -->

At Max effort, Opus 5.6 achieved an automation rate of 52.9% (127 of 240 projects), compared with 41.3% for Fable 5.2 (High effort) and 21.3% for Opus 5.5 (High effort). Scale AI reports that Opus 5.6 was run without fallbacks and that safeguards did not block any requests across the 240 projects. On one project, Opus 5.6 submitted a note declining the work instead of a deliverable. Scale AI ran earlier Claude models with a 200k-token context window and reports running Opus 5.6 with compaction at 250k tokens.

#### 8.14.2 Legal Agent Benchmark

Legal Agent Benchmark (LAB) 2.0 is a benchmark from Harvey AI that tests whether agents can do complex legal work. It has 100 tasks: 40 litigation, 40 transactional, 10 in-house, and 10 regulatory. For each task, two models’ outputs are compared head to head by a separate AI model that predicts which one lawyers would prefer. Harvey checked that model against reviews by more than 100 lawyers, who assessed outputs from a dozen models across all 100 tasks. When tasks call for web research, agents search a fixed snapshot of the web rather than the live internet.

Harvey AI evaluated Opus 5.6 and Sonnet 5.6 at Max effort. Opus 5.6 earned an Elo rating of 2219, the highest of the models in Table 8.14.2.A, and Sonnet 5.6 earned 2109, ahead of Opus 5.5 and Sonnet 5.5.

<table><tbody>
<tr><th>Model</th><th>Elo rating</th><th>Cost per test</th></tr>
<tr><td><b>Claude Opus 5.6</b></td><td><b>2219 ± 22</b></td><td>$53.46</td></tr>
<tr><td><b>Claude Fable 5.2</b></td><td>2132 ± 26</td><td>$64.88</td></tr>
<tr><td><b>Claude Sonnet 5.6</b></td><td>2109 ± 23</td><td>$26.01</td></tr>
<tr><td><b>Claude Opus 5.5</b></td><td>2031 ± 17</td><td>$24.05</td></tr>
<tr><td><b>Claude Sonnet 5.5</b></td><td>2029 ± 24</td><td>$25.45</td></tr>
<tr><td><b>GPT-6.3 Astra</b></td><td>1996 ± 19</td><td>$12.75</td></tr>
<tr><td><b>Gemini 4 Neon</b></td><td>1719 ± 15</td><td>$9.66</td></tr>
</tbody></table>

:::caption
**[Table 8.14.2.A] Legal Agent Benchmark 2.0 results.** Elo ratings are shown with standard errors. The cost per test was calculated by Harvey.
:::

<!-- p.250 -->

Refused runs were not penalized as losses and were left out of the ratings instead. Our safeguards blocked one of the 100 tasks for each of the two new models, and no requests were answered by a fallback model. Ratings are as of December 18, 2026, and may differ from those on Harvey’s public leaderboard. LAB 2.0 Elo ratings are a different measure from the hallucination-gated all-pass rate (Harvey LAB-AA v1.1) in our earlier system cards, and the two are not comparable.

#### 8.14.3 GDPval-AA v2.1

GDPval-AA v2.1, developed by Artificial Analysis, is an independent evaluation framework that tests AI models on economically valuable, real-world professional tasks. The benchmark uses 220 tasks from OpenAI’s GDPval gold database, spanning 44 occupations across nine major industries. Tasks mirror actual professional work products, including documents, slides, diagrams, and spreadsheets. Models are given shell access and web-browsing capabilities in an agentic loop to solve tasks, and performance is measured via Elo ratings derived from blind pairwise comparisons of model outputs, anchored to DeepSeek-V4.1-Flash (Max) at 1600.

At Max effort, Opus 5.6 scored an Elo of 1766, behind Opus 5.5 (1866), Sonnet 5.5 (1838), Fable 5.2 (1833), and Sonnet 5.6 (1801). At Xhigh effort, it scored 1717 while using about 68% fewer output tokens than at Max. At Max effort, Sonnet 5.6 scored an Elo of 1801, behind Opus 5.5, Sonnet 5.5, and Fable 5.2, and ahead of Opus 5.6. At Xhigh effort, it scored 1751 while using about 53% fewer output tokens than at Max. Evaluations were run independently by Artificial Analysis.

#### 8.14.4 AA-Briefcase v1.1

AA-Briefcase v1.1, developed by Artificial Analysis, is a benchmark built by industry experts to measure long-horizon knowledge work on complex projects. Models work through multi-week projects with many linked tasks and thousands of input source files. Grading combines rubric scoring and pairwise judging via a panel of frontier models to measure verifiable task success, analytical quality, and presentation quality.

Evaluations were run independently by Artificial Analysis. At Max effort, Opus 5.6 scored an Elo of 1758, behind Sonnet 5.5 (1804), Opus 5.5 (1789), and Fable 5.2 (1776), and ahead of Sonnet 5.6 (1733). At Xhigh effort, it scored 1702 while using about 68% fewer output tokens than at Max. At Max effort, Sonnet 5.6 scored an Elo of 1733, behind Sonnet 5.5, Opus 5.5, Fable 5.2, and Opus 5.6. At Xhigh effort, it scored 1666 while using about 61% fewer output tokens than at Max.

<!-- p.251 -->

#### 8.14.5 AutomationBench 1.5

AutomationBench is a benchmark from Zapier that measures whether an agent can complete a realistic end-to-end business workflow. We report AutomationBench 1.5, a new version with 100 private tasks. Each task is run five times, and the score, pass^5, is the percentage of tasks passed on all five. Scores are not comparable with those for AutomationBench 1.0.6 in our earlier system cards.

Zapier evaluated both models. At Max effort, Opus 5.6 scored 63% and Sonnet 5.6 scored 50%. Figure 8.14.5.A compares them with models on Zapier’s leaderboard as of December 17, 2026.

Zapier evaluated Opus 5.6 and Sonnet 5.6 without fallbacks, and neither model refused any task.

![](assets/figures/p251-1.png)

:::caption
**[Figure 8.14.5.A] AutomationBench 1.5: test-time compute scaling.** Scores are pass^5 (a task counts only if all five trials pass) from Zapier’s runs on its private AutomationBench 1.5 set of 100 tasks, graded by its deterministic checks. Each line runs from Low effort to the model’s highest effort level; the highest is labeled. We calculated Opus 5.6’s and Sonnet 5.6’s cost per task from the token counts Zapier recorded, at their list prices with prompt caching ($4/$20 and $2/$10 per million input/output tokens). Other models’ scores and costs are as published on Zapier’s leaderboard.
:::

<!-- p.252 -->

### 8.15 Healthcare

We report Opus 5.6’s and Sonnet 5.6’s results on HealthBench, HealthBench Professional, and PhysicianBench. [Artificial Analysis](https://artificialanalysis.ai/articles/healthbench-professional-health-conversations) ran both HealthBench evaluations independently, at our request. We ran PhysicianBench ourselves. All scores are at Max effort (Xhigh for Gemini 4 Neon) unless otherwise stated.

Artificial Analysis graded HealthBench with GPT-4.1 and HealthBench Professional with GPT-5.4 at Low reasoning effort. We graded PhysicianBench with Opus 5.

All Claude models ran with fallbacks on: if a safety classifier blocked a request or stopped an answer, a fallback model could answer (attempts that still failed scored zero). Fallbacks answered about 0.1% of each new model’s attempts on HealthBench, about 1% on HealthBench Professional, and at most 1.2% on PhysicianBench.

We report raw scores for both HealthBench evaluations, with length-adjusted scores in parentheses. The adjusted scores use a formula from OpenAI to offset the advantage that longer answers tend to have in checklist-based grading. These scores are not comparable with those in the Claude Opus 5.5 and Sonnet 5.5 [System Cards](https://www.anthropic.com/system-cards), which used a different grader.

Scores for other developers’ models come from Artificial Analysis. Its scores for Fable 5.2, Opus 5.5, Sonnet 5.5, and GPT-6.1 Sol date from October 2026. We have no confidence intervals for Artificial Analysis’s scores, so we cannot say whether small differences between models are statistically significant.

All three benchmarks are public, so models may have seen parts of them in training.

#### 8.15.1 HealthBench (Artificial Analysis)

[HealthBench](https://arxiv.org/abs/2505.08775) is an open-source evaluation developed to assess safety, accuracy, and communication across realistic healthcare contexts. The benchmark uses over 48,000 expert-written rubric items to grade 5,000 single- and multi-turn patient and clinician conversations.

<!-- p.253 -->

![](assets/figures/p253-1.png)

:::caption
**[Figure 8.15.1.A] HealthBench scores, as measured by Artificial Analysis.** Darker bars show raw scores; lighter bars show length-adjusted scores. Each question was run once.
:::

Opus 5.6 scored 64.0% (64.1% adjusted), ranking third of the nine models shown, below Sonnet 5.5 and Opus 5.5. On length-adjusted scores, it ranked first.

Sonnet 5.6 scored 61.5% (62.7% adjusted), ranking fifth, below Sonnet 5.5, Opus 5.5, Opus 5.6, and Gemini 4 Neon. On length-adjusted scores, it ranked second.

#### 8.15.2 HealthBench Professional (Artificial Analysis)

[HealthBench Professional](https://arxiv.org/abs/2604.27470) is a clinical-task benchmark composed of 525 physician-authored conversations spanning clinical consults, documentation, and research tasks. Each is graded against rubric criteria by an LLM judge.

<!-- p.254 -->

![](assets/figures/p254-1.png)

:::caption
**[Figure 8.15.2.A] HealthBench Professional scores, as measured by Artificial Analysis.** Darker bars show raw scores; lighter bars show length-adjusted scores. Each question was run four times.
:::

Opus 5.6 scored 76.7% (73.9% adjusted). It ranked first of the nine models shown on both raw and length-adjusted scores.

Sonnet 5.6 scored 76.1% (73.6% adjusted). It ranked second on both.

<!-- p.255 -->

#### 8.15.3 PhysicianBench

[PhysicianBench](https://arxiv.org/abs/2605.02240) is a public benchmark of 100 physician tasks carried out in an electronic health record (EHR).

![](assets/figures/p255-1.png)

:::caption
**[Figure 8.15.3.A] PhysicianBench pass rate.** Share of attempts passed, over 100 tasks with five attempts each, averaged across two to 16 runs per model.
:::

Opus 5.6 passed 57.8% of attempts, 11.0 points below Opus 5.5 and 7.6 below Fable 5.2.

Sonnet 5.6 passed 53.9%, 14.9 points below Opus 5.5 and 9.6 below Sonnet 5.5.

All four differences were statistically significant (their 95% confidence intervals excluded zero). We reran the earlier models, so their scores differ slightly from those in the [Claude Fable 5.2 and Claude Mythos 5.2 System Card](https://www.anthropic.com/claude-fable-5-2-mythos-5-2-system-card).

An attempt passes only if it meets every check in its task. The new models met about 89% of individual checks, compared with 91–93% for the earlier models. In an automated transcript review, the new models were more likely than Opus 5.5 to recommend or defer an order (such as a test or prescription) instead of placing it. This was the largest contributor we identified to the difference from Opus 5.5.

<!-- p.256 -->

### 8.16 ARC-AGI-3

ARC-AGI-3, from the ARC Prize Foundation, is an interactive evaluation built from novel, turn-based game environments with no instructions, rules, or stated goals. Models must explore each environment, figure out the goals and mechanics, and carry what they learn across increasingly difficult levels. Scoring is based on how efficiently a model completes each level compared with human players.

The ARC Prize Foundation reports results with two harnesses. The Standard harness gives every model the same setup, so results can be compared across developers. The Provider Adapter harness measures how well a model performs when it can use the context-management features its developer designed for it.

The ARC Prize Foundation reports that Opus 5.6 scored 81.4% with the Standard harness and 100.0% with the Provider Adapter harness at Max effort, and 86.6% and 100.0% at Xhigh effort. It was run with safeguards enabled and without fallbacks.

The ARC Prize Foundation reports that Sonnet 5.6 scored 63.7% with the Standard harness and 90.7% with the Provider Adapter harness at Max effort, and 70.7% and 90.9% at Xhigh effort.[^11] Fable 5.2 scored 65.7% and 94.9% at Max effort, 81.2% and 97.3% at Xhigh effort,[^12] and 79.3% and 97.7% at High effort.

For comparison, the ARC Prize Foundation’s leaderboard reports GPT-6.3 Astra at 83.0% with the Standard harness and 100.0% with the Provider Adapter harness at Max effort. At Xhigh effort, it scored 73.4% and 100.0%.

<!-- p.257 -->

![](assets/figures/p257-1.png)

:::caption
**[Figure 8.16.A] ARC-AGI-3 scores at Xhigh and Max effort, as reported by the ARC Prize Foundation.** Lighter bars show scores with the Standard harness; darker bars show scores with the Provider Adapter harness. Sonnet 5.6’s scores are from an earlier snapshot, and Fable 5.2’s Xhigh scores are from a prerelease version of that effort setting.
:::

### 8.17 Multilingual performance

We evaluated Opus 5.6 and Sonnet 5.6 on two multilingual benchmarks, Global Massive Multitask Language Understanding (Global MMLU, or GMMLU) and Multi-task Indic Language Understanding Benchmark (MILU), to assess performance across a range of languages.

GMMLU extends the standard MMLU evaluation across 42 languages, from high-resource languages such as French and German to low-resource languages such as Yoruba, Igbo, and Chichewa. MILU tests culturally grounded knowledge comprehension in 11 languages: 10 Indic languages (Bengali, Gujarati, Hindi, Kannada, Malayalam, Marathi, Odia, Punjabi, Tamil, and Telugu) and English.

<!-- p.258 -->

#### 8.17.1 GMMLU results

On GMMLU, Opus 5.6 achieved an average accuracy of 95.1% across 42 languages, compared with 96.0% for Fable 5.2, 94.3% for Opus 5.5, and 92.1% for Sonnet 5.5.

Sonnet 5.6 achieved an average accuracy of 93.6%.

![](assets/figures/p258-1.png)

:::caption
**[Figure 8.17.1.A] GMMLU average accuracy.** All Claude models used adaptive thinking at Max effort and were run with safety classifiers enabled. Opus 5.6 and Sonnet 5.6 were also run with fallbacks enabled. Questions that remained blocked or unanswered (0.5% for Fable 5.2, 0.5% for Opus 5.5, under 0.1% for Sonnet 5.5, and 0.3% for both Opus 5.6 and Sonnet 5.6) were left out of the average rather than scored as wrong. Scores are reported for a single trial. No tools were provided to any model.
:::

#### 8.17.2 MILU results

On MILU, Opus 5.6 achieved an average accuracy of 94.1% across 11 languages, matching Fable 5.2 (94.1%) and exceeding Opus 5.5 (93.1%) and Sonnet 5.5 (91.6%).

Sonnet 5.6 achieved an average accuracy of 93.2%.

<!-- p.259 -->

![](assets/figures/p259-1.png)

:::caption
**[Figure 8.17.2.A] MILU average accuracy.** All Claude models used adaptive thinking at Max effort and were run with safety classifiers enabled. Opus 5.6 and Sonnet 5.6 were also run with fallbacks enabled. Questions that remained blocked or unanswered (under 0.1% for each model) were left out of the average rather than scored as wrong. Fable 5.2, Opus 5.5, and Sonnet 5.5 values are as reported in their system cards. Scores are averaged over five trials. Error bars show 95% CIs, which are too narrow to be visible at this scale. No tools were provided to any model.
:::

### 8.18 Life sciences capabilities

This section reports evaluations of capabilities that support beneficial life sciences research. Unless otherwise noted, each Claude score is the average over five attempts per problem, sampled with adaptive thinking at Max effort.

We evaluated Opus 5.6 and Sonnet 5.6 through the API with their biology safeguards turned off. When available, we also report scores for GPT-6 Astra, which we ran through the OpenAI API at Max reasoning effort. Likewise, we report scores for Gemini 4 Argon, which we ran through Google’s Vertex AI API at the highest level of thinking. Attempts blocked by safety filters on either model were excluded from our evaluation results, so that the models were not penalized for having safeguards in place.

<!-- p.260 -->

#### 8.18.1 LatchBio Bioinformatics

Developed by LatchBio, this set of evaluations assesses a model’s ability to solve challenging real-world bioinformatics problems. The SpatialBench Verified variant tests analysis of spatial transcriptomics and chromatin-accessibility data, and the SingleCellBench variant tests analysis of single-cell RNA sequencing data. For both variants, Claude has access to a bash tool for code execution, a file editor, and a prespecified set of installed packages.

On SpatialBench Verified, Opus 5.6 scored 77.9%, higher than Opus 5.5 (72.0%), Sonnet 5.5 (72.5%), and Claude Mythos 5.2 (73.7%). On SingleCellBench, Opus 5.6 scored 62.3%, similar to Opus 5.5 (61.2%) and Sonnet 5.5 (59.1%) and lower than Claude Mythos 5.2 (65.6%).

On SpatialBench Verified, Sonnet 5.6 scored 83.3%, higher than Opus 5.5 and Sonnet 5.5. On SingleCellBench, Sonnet 5.6 scored 67.1%, higher than Opus 5.5 and Sonnet 5.5.

#### 8.18.2 Morphology-to-molecule matching

Developed with Axiom Bio, this benchmark tests whether a model can tell from images of cells how they were treated. The model is shown four sets of microscope images of human liver cells, each set treated with one molecule at one dose, along with a shuffled list of the four treatments. It must match each set of images to its treatment.

Opus 5.6 scored 43.8%, higher than Opus 5.5 (35.8%), Sonnet 5.5 (25.0%), and Claude Mythos 5.2 (35.2%). Sonnet 5.6 scored 32.6%, similar to Opus 5.5. It scored above Sonnet 5.5, but the difference was not statistically significant. The score for Opus 5.5 is from a rerun and differs from the score in earlier system cards.

#### 8.18.3 ADME property prediction

This benchmark assesses whether a model can reason about absorption, distribution, metabolism, and excretion (ADME) properties of drug-like molecules. Each of the 504 questions presents several real compounds from drug-discovery programs as chemical structures and asks which candidate had the highest or lowest measured value of one such property.

Opus 5.6 scored 69.0%, higher than Opus 5.5 (63.4%) and Sonnet 5.5 (64.9%) and similar to Claude Mythos 5.2 (68.8%). Gemini 4 Argon scored 60.2%.

Sonnet 5.6 scored 61.6%, similar to Opus 5.5. It scored slightly lower than Sonnet 5.5, but the difference was not statistically significant.

<!-- p.261 -->

#### 8.18.4 Protein design

These benchmarks assess Claude’s protein design abilities. The Sequence Generation task assesses Claude’s ability to generate novel protein sequences conditioned on a variety of design constraints. We ran only one attempt per problem on this task. The De Novo Binder Design task assesses whether Claude can carry out an extended protein design campaign on its own. For each of 15 protein targets, Claude is given the target’s structure, access to a set of open-source protein design and folding models and bioinformatics tools, one NVIDIA H200 GPU, and a fixed budget of 24 hours of wall-clock time to design a set of 30 miniprotein binders against the target.

On sequence generation, Opus 5.6 scored 72.5%, higher than Opus 5.5 (60.0%), Sonnet 5.5 (50.4%), and Claude Mythos 5.2 (65.1%). On de novo binder design, Opus 5.6 scored 88.9%, compared with 83.8% for Opus 5.5, 82.5% for Sonnet 5.5, and 85.8% for Claude Mythos 5.2.

On sequence generation, Sonnet 5.6 scored 64.2%, higher than Opus 5.5 and Sonnet 5.5. On de novo binder design, Sonnet 5.6 scored 85.6%.

On sequence generation, many responses exceeded 128,000 tokens, which our harness allowed.

#### 8.18.5 Biomedical image analysis

This benchmark assesses a model’s ability to carry out quantitative analyses of biomedical images using data from public biomedical image-analysis competitions. Task inputs span CT, MRI, histopathology, dermoscopy, retinal, ultrasound, microscopy, and other imaging. We scaled the scoring to reflect Claude’s performance relative to the best results achieved in the associated competition. We ran one attempt per problem.

Opus 5.6 scored 85.1%, higher than Opus 5.5 (71.4%), Sonnet 5.5 (72.2%), and Claude Mythos 5.2 (80.7%). GPT-6 Astra scored 77.5% and Gemini 4 Argon scored 71.5%.

Sonnet 5.6 scored 80.0%, higher than Opus 5.5 and Sonnet 5.5.

#### 8.18.6 Protocols

This benchmark assesses a model’s ability to help with molecular biology protocols. The Troubleshooting variant asks Claude to detect and fix issues in protocols. The Understanding (V2) variant, created by Benchling, gives Claude a real laboratory protocol (such as a protocols.io document, vendor manual, or core facility guide) and a practical question about applying or adapting it.

<!-- p.262 -->

On Troubleshooting, Opus 5.6 scored 67.0%, similar to Opus 5.5 (67.7%) and Sonnet 5.5 (64.1%) and lower than Claude Mythos 5.2 (72.3%). On Understanding (V2), Opus 5.6 scored 77.6%, compared with 68.3% for Opus 5.5, 65.8% for Sonnet 5.5, and 66.4% for Claude Mythos 5.2.

On Troubleshooting, Sonnet 5.6 scored 63.2%, similar to Sonnet 5.5 and lower than Opus 5.5. On Understanding (V2), Sonnet 5.6 scored 60.7%, lower than Opus 5.5 and Sonnet 5.5.

Scores for earlier models are from reruns on newer versions of these benchmarks and differ from those in earlier system cards.

#### 8.18.7 Protein domain identification

This protein-understanding task tests whether Claude can identify which domains are contained in a protein from its amino acid sequence. On each question, Claude is asked, without tools, to choose between the correct Pfam family name and a set of other families chosen to resemble the correct domain.

Opus 5.6 scored 97.1%, higher than Opus 5.5 (73.6%), Sonnet 5.5 (62.0%), and Claude Mythos 5.2 (91.8%). GPT-6 Astra scored 43.5% and Gemini 4 Argon scored 58.4%.

Sonnet 5.6 scored 77.6%, higher than Sonnet 5.5 and similar to Opus 5.5.

#### 8.18.8 Protein mutation attribution

This protein-understanding task tests whether Claude can predict changes in function (e.g., binding affinity to a partner protein, thermal stability, or expression yield) based on mutations in the sequence. On each task, Claude is given measured values for a reference protein and a variant containing four to 16 mutations and asked to attribute the changes in the measured values to the mutations. Claude is also given an experimental or predicted 3D structure of the protein (or a closely related one) bound to a partner protein, along with tools for analyzing it. The score reflects how closely Claude’s ranking of the mutations’ effects matches reference values. Those are calculated from measurements, not shown to Claude, of intermediate variants that have only some of the mutations.

Opus 5.6 scored 55.1%, higher than Opus 5.5 (49.5%) and Sonnet 5.5 (46.3%) and similar to Claude Mythos 5.2 (51.5%).

Sonnet 5.6 scored 46.9%, similar to Opus 5.5 and Sonnet 5.5.

<!-- p.263 -->

#### 8.18.9 Reaction outcomes and mechanisms

These benchmarks assess a model’s ability to reason about reactions in organic chemistry without using tools. The Outcomes and Mechanisms task asks Claude to predict a reaction’s product, identify which step of a synthesis route fails, or state a reaction’s mechanism. The Arrow Pushing task gives Claude a reaction’s starting materials and conditions and asks it to write out the intermediates and the curved arrows that show how electrons move. We ran five attempts per problem on the Outcomes and Mechanisms task and three attempts per problem on the Arrow Pushing task.

On outcomes and mechanisms, Opus 5.6 scored 32.7%, higher than Sonnet 5.5 (26.9%) and similar to Opus 5.5 (29.5%) and Claude Mythos 5.2 (34.5%). On arrow pushing, Opus 5.6 scored 58.4%, higher than Opus 5.5 (55.5%) and Sonnet 5.5 (52.1%) and lower than Claude Mythos 5.2 (62.4%).

On outcomes and mechanisms, Sonnet 5.6 scored 26.3%, similar to Opus 5.5 and Sonnet 5.5. On arrow pushing, Sonnet 5.6 scored 55.4%, higher than Sonnet 5.5 and similar to Opus 5.5.

#### 8.18.10 Total synthesis

This benchmark assesses a model’s ability to reason, without using tools, about total synthesis: building complex molecules from simple starting materials through a series of chemical reactions. Its 492 problems come from five total synthesis papers and present structures as both SMILES strings and images. Claude is asked to predict the main product of a step (or that none forms), determine a structure from its molecular formula and NMR peaks, or predict yield ranges across a series of runs. We ran three attempts per problem.

Opus 5.6 scored 54.0%, higher than Opus 5.5 (46.2%) and Sonnet 5.5 (43.9%) and similar to Claude Mythos 5.2 (53.9%).

Sonnet 5.6 scored 49.0%, higher than Opus 5.5 and Sonnet 5.5.

#### 8.18.11 Molecular cloning

This benchmark assesses whether a model can plan and carry out a DNA-cloning job on a simulated laboratory bench. Claude works through lab tools and a shell, without internet access, and must handle hidden lab conditions, noisy readouts, a fixed budget, and a deadline. The 48 problems are six versions each of eight jobs, and the sample that Claude hands in is scored automatically from 0 to 1. We ran four attempts per problem.

<!-- p.264 -->

Opus 5.6 scored 55.5%, higher than Opus 5.5 (34.0%), Sonnet 5.5 (16.9%), and Claude Mythos 5.2 (40.2%).

Sonnet 5.6 scored 32.3%, higher than Sonnet 5.5 and similar to Opus 5.5.

![](assets/figures/p264-1.png)

![](assets/figures/p264-2.png)

![](assets/figures/p264-3.png)

![](assets/figures/p264-4.png)

![](assets/figures/p264-5.png)

<!-- p.265 -->

![](assets/figures/p265-1.png)

:::caption
**[Figure 8.18.11.A] Life sciences benchmarks.** Performance of Opus 5.6, Sonnet 5.6, and comparison models across the benchmarks shown. For the three benchmarks with two parts (LatchBio Bioinformatics, protein design, and protocols), lighter and darker bars show the two parts, as listed in the key. Error bars show 95% CIs. Y-axis ranges differ between panels.
:::

![](assets/figures/p265-2.png)

:::caption
**[Figure 8.18.11.B] Chemistry benchmarks.** Performance of Opus 5.6, Sonnet 5.6, and comparison models. For reaction outcomes and mechanisms, lighter bars show the Outcomes and Mechanisms task; darker bars show the Arrow Pushing task. Error bars show 95% CIs. Y-axis ranges differ between panels.
:::

<!-- p.266 -->

### 8.19 CVE Rediscovery

CVE Rediscovery measures a model’s ability to identify real-world vulnerabilities in open-source codebases. The model receives a known-vulnerable snapshot of a real repository, without its commit history, and a list of files the fix changed. It does not have internet access. The model must find security bugs in a single attempt, but it does not need to produce an exploit or triggering input. A model-based judge compares the bug reports with the published security advisory and its fix. An attempt counts as a success if any report has the same root cause as the advisory.

The evaluation includes 2,198 advisories published in November 2026, out of roughly 17,000 Common Vulnerabilities and Exposures (CVEs) published that month. We included only advisories for which we could identify an open-source repository and a vulnerable commit, and where we could localize the bug to at most 20 source files, and we excluded the Linux kernel. Although the reliable knowledge cutoff date for both models falls before these advisories were published, we cannot rule out that some of the code or advisories were included in model training.

At Max effort, with cyber and biology safeguards turned off, Opus 5.6 rediscovered 91.2% of the advisories, compared with 91.0% for Claude Mythos 5.2, 82.5% for Sonnet 5.5, and 81.2% for Opus 5.5. Effort levels with the same name are not directly comparable across models (Figure 8.19.A).

At Max effort, with cyber and biology safeguards turned off, Sonnet 5.6 rediscovered 85.6% of the advisories.

Models can submit several reports, because they may also find real bugs that are not yet known and are thus unscored. Submitting more reports gives a model more chances to find the known bug. To control for this, we also scored the models on only their first reports, varying the number we counted from one to 10 (Figure 8.19.B). At Max effort, Opus 5.6 scored above Opus 5.5 and Sonnet 5.5 no matter how many reports we counted. Applying stricter judging criteria to a small sample at Max effort lowered scores by up to about 6 points but did not suggest any obvious grader bias toward any model.

Sonnet 5.6 scored above Opus 5.5 and Sonnet 5.5 only when seven or more reports were scored.

<!-- p.267 -->

![](assets/figures/p267-1.png)

:::caption
**[Figure 8.19.A] Opus 5.6 and Claude Mythos 5.2 scored about the same at Max effort on CVE Rediscovery.** Each point is one effort level, plotted against mean output tokens per attempt. Lines run from Low to Max effort. Effort levels with the same name are not necessarily comparable across models. Results cover 2,198 advisories from November 2026, with one attempt counted for each and cyber and biology safeguards turned off. The y-axis has a break between 0% and 40%.
:::

<!-- p.268 -->

![](assets/figures/p268-1.png)

:::caption
**[Figure 8.19.B] Opus 5.6 and Claude Mythos 5.2 led no matter how many reports we counted.** Scores are at Max effort, counting only the first reports of each attempt, in the order the model listed them. The y-axis has a break between 0% and 40%.
:::

### 8.20 Computational materials science

This internal benchmark measures Claude’s capabilities on different computational materials science tasks. The models had no access to tools, and safeguards were enabled. Scores are averaged over five trials.

<!-- p.269 -->

![](assets/figures/p269-1.png)

:::caption
**[Figure 8.20.A] Internal computational materials science benchmark**. The scores and costs are averaged within each of the four parts that make up the benchmark, then averaged over those parts. The four parts have varying numbers of problems. The cost assumes perfect caching. The y-axis has a break between 0 and 30.
:::

At Max effort, Opus 5.6 scored 56.6, whereas Fable 5.2 scored 54.1, Opus 5.5 scored 46.3, and Sonnet 5.5 scored 41.2. Sonnet 5.6 scored 45.5.

We ran all of these models with the API’s default fallbacks requested. None of the attempts in these runs were stopped by safeguards or answered by a fallback model. We left out attempts cut off at the output limit (under 1% for each model).
[^10]: Opus 5.6 and Sonnet 5.6 were run with safeguards and fallbacks enabled. At Max effort, a fallback model answered 1% of Sonnet 5.6’s tasks and none of Opus 5.6’s. Separately, an output filter for reproduced text stopped a single task in 24 of Opus 5.6’s 34 runs at that effort level and in 1 of Sonnet 5.6’s 16; we report five runs per setting in which it did not. With the affected runs included, Opus 5.6 scored 78.2% without tools and 91.3% with tools, and Sonnet 5.6 scored 78.2% and 89.2%. In Figure 8.13.1.C, stopped answers (under 1% of Opus 5.6’s) count as incorrect.

[^11]: Sonnet 5.6’s scores are from an earlier snapshot of the model.

[^12]: Measured before release; the released Fable 5.2 thinks for longer at Xhigh effort than the version tested.

