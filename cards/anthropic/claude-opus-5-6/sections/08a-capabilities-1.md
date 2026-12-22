<!-- source: source.pdf pages 218-236 -->

<!-- p.218 -->

## 8 Capabilities

### 8.1 Evaluation summary

<table><tbody>
<tr><th colspan="2" rowspan="2">Evaluation</th><th colspan="5">Claude family models</th><th colspan="4">Other models</th></tr>
<tr><th>Opus 5.6</th><th>Sonnet 5.6</th><th>Opus 5.5</th><th>Sonnet 5.5</th><th>Fable 5.2</th><th>GPT-6.3 Astra</th><th>GPT-6.2 Sol</th><th>Gemini 4 Neon</th><th>Gemini Helium</th></tr>
<tr><th colspan="2">AA Intelligence Index v5.1</th><td><b>65</b></td><td>59</td><td>55</td><td>52</td><td>62</td><td>61</td><td>54</td><td>59</td><td>55</td></tr>
<tr><th colspan="2">FrontierCode 2.0</th><td><b>57.6</b><br>(Xhigh)</td><td>52.1<br>(Xhigh)</td><td>47.3</td><td>42.2</td><td>50.2<br>(Xhigh)</td><td>44.1</td><td>43.8</td><td>46.2<br>(High)</td><td>37.0</td></tr>
<tr><th colspan="2">Terminal-Bench 4.1</th><td><b>73.0</b></td><td>67.9</td><td>69.2</td><td>68.8</td><td>68.0</td><td>67.3</td><td>61.5</td><td>65.2</td><td>60.0</td></tr>
<tr><th colspan="2">Terminal-Bench-<br>Science 0.1</th><td><b>79.3</b></td><td>74.9</td><td>58.7</td><td>59.9</td><td>74.6</td><td>78.9</td><td>68.0</td><td>70.5</td><td>61.0</td></tr>
<tr><th rowspan="2">ArXivMath§</th><td><i><b>No</b> <b>tools</b></i></td><td><b>92.9</b></td><td>86.7</td><td>74.0</td><td>64.8</td><td>81.1</td><td>–</td><td>–</td><td>–</td><td>–</td></tr>
<tr><td><i><b>With</b> <b>tools</b></i></td><td><b>96.4</b></td><td>93.9</td><td>81.6</td><td>70.9</td><td>84.2</td><td>–</td><td>–</td><td>–</td><td>–</td></tr>
<tr><th colspan="2">STEM Professor Bench</th><td><b>76.6</b>¶</td><td>65.5¶</td><td>38.9</td><td>24.8</td><td>44.4</td><td>–</td><td>–</td><td>–</td><td>–</td></tr>
<tr><th rowspan="2">Humanity’s Last Exam Diamond</th><td><i><b>No</b> <b>tools</b></i></td><td>78.5</td><td>69.3</td><td>66.5</td><td>51.7</td><td><b>79.3</b></td><td>73.9†</td><td>64.0†</td><td>71.3†</td><td>64.7†</td></tr>
<tr><td><i><b>With</b> <b>tools</b></i></td><td><b>90.2</b></td><td>84.3</td><td>83.4</td><td>77.9</td><td>88.3</td><td>–</td><td>–</td><td>–</td><td>–</td></tr>
<tr><th colspan="2">BenchCAD 2.1 (with tools)</th><td><b>91.4</b></td><td>82.0</td><td>65.3</td><td>60.9</td><td>83.5</td><td>–</td><td>73.1</td><td>–</td><td>–</td></tr>
<tr><th colspan="2">OSWorld 2.1 (offline set, partial)</th><td><b>89.9</b></td><td>89.1</td><td>87.2</td><td>84.0</td><td>89.6</td><td>87.4*</td><td>78.0*</td><td>87.8*</td><td>–</td></tr>
<tr><th colspan="2">RoboDojo Sim</th><td><b>82.2</b></td><td>59.6</td><td>39.4</td><td>37.6</td><td>64.9</td><td>75.5*</td><td>53.2*</td><td>44.2*</td><td>–</td></tr>
<tr><th colspan="2">Harvey LAB 2.0</th><td><b>2219</b></td><td>2109</td><td>2031</td><td>2029</td><td>2132</td><td>1996</td><td>–</td><td>1719</td><td>–</td></tr>
<tr><th colspan="2">GDPval-AA v2.1</th><td>1766</td><td>1801</td><td><b>1866</b></td><td>1838</td><td>1833</td><td>–</td><td>1549</td><td>–</td><td>–</td></tr>
<tr><th colspan="2">AA-Briefcase v1.1</th><td>1758</td><td>1733</td><td>1789</td><td><b>1804</b></td><td>1776</td><td>1751</td><td>1608</td><td>1692</td><td>1753</td></tr>
<tr><th colspan="2">AutomationBench 1.5</th><td>63</td><td>50</td><td>27</td><td>35</td><td>45</td><td>45</td><td>–</td><td><b>71</b></td><td>52</td></tr><!-- p.219 --><tr><th colspan="2">HealthBench Professional</th><td><b>76.7 (73.9)</b></td><td>76.1 (73.6)</td><td>71.4 (59.9)</td><td>70.8 (63.0)</td><td>71.1 (67.7)</td><td>72.0 (62.6)</td><td>65.3 (65.4)</td><td>75.1 (64.1)</td><td>–</td></tr>
<tr><th colspan="2">CVE Rediscovery‡</th><td><b>91.2</b></td><td>85.6</td><td>81.2</td><td>82.5</td><td>91.0 (Claude Mythos 5.2)</td><td>–</td><td>–</td><td>–</td><td>–</td></tr>
<tr><th colspan="2">Computational materials science</th><td><b>56.6</b></td><td>45.5</td><td>46.3</td><td>41.2</td><td>54.1</td><td>–</td><td>–</td><td>–</td><td>–</td></tr>
</tbody></table>

:::caption
**[Table 8.1.A] Capability evaluation summary.** Unless otherwise noted, scores are at each model’s highest effort setting (where reported). The best score in each row is bolded, and a dash means that we do not report a score in this table. Harvey LAB, GDPval-AA, and AA-Briefcase scores are Elo ratings. Unless otherwise marked, our runs of Claude Opus 5.6 and Sonnet 5.6 had safeguards enabled, though some runs did not include every production safeguard, such as those for AI research and development (R&D) and distillation. Scores for other developers’ models are as reported by the developer or the benchmark’s operator (unless otherwise marked), and evaluation setups may differ. HealthBench Professional was run by Artificial Analysis for all models; we report raw scores, with length-adjusted scores in parentheses. The CVE Rediscovery score in the Fable 5.2 column is for Claude Mythos 5.2. Some scores for earlier Claude models have been updated since those models’ system cards were published. We have retired SWE-bench and DeepSWE due to benchmark contamination and memorization issues. See Sections [8.2](#82-aeci)–[8.20](#820-computational-materials-science) for additional detail on methodology and for evaluations not shown here. See previous [system cards](https://www.anthropic.com/system-cards) for details on how earlier Claude models were evaluated. <br>* Our own runs of other developers’ models.<br>† Artificial Analysis’s runs, which are not directly comparable with our in-house runs.<br>‡ Runs with cyber and biology safeguards off.<br>§ Runs with all safeguard classifiers off, so scores can be higher than they would be in production.<br>¶ Runs without the cryptanalysis classifier deployed at launch. With this classifier, Opus 5.6 scored 65.2 and Sonnet 5.6 scored 59.8.
:::

### 8.2 AECI

The Anthropic ECI (AECI) is a fork of Epoch AI’s [Epoch Capabilities Index](https://epoch.ai/eci?view=graph&tab=release-date&subset-view=graph&subset-tab=Software+engineering). It combines results from many benchmarks into a single capability score. See Section 2.3.6 of the [Claude Mythos Preview System Card](https://www.anthropic.com/claude-mythos-preview-system-card) for details on our methodology, and see Section 2.3.5.2 of the [Claude Opus 5.5 System Card](https://www.anthropic.com/document/claude-opus-5-5-system-card) for how we calculate error bars. The error bars are now computed from 1,000 refits (up from 100). Each refit now resamples the benchmarks with replacement (holding each benchmark’s floor and ceiling fixed).

<!-- p.220 -->

![](assets/figures/p220-1.png)

:::caption
**[Figure 8.2.A] Anthropic Epoch Capabilities Index (AECI) scores of Claude models over time.** Models are shown at their internal release dates. For Opus 5.6, we show its first snapshot’s score but plot it at the date of the later snapshot used to fit the trend. The pink line is the fitted trend from our [December 2026 AI R&D Risk Update](https://www.anthropic.com/dec-2026-aird-risk-update); it is 2.17× as steep after October 2025 as before. Models 2, 4, 5, and 7 are internal models from that update, shown in a lighter gray because they have not been released. Hollow points are models that did not advance our internal frontier and are not included in the trend. Thin error bars show 95% confidence intervals (CIs) over 1,000 refits (894 for Sonnet 5.6), each resampling benchmarks with replacement. Thick error bars come from the same refits but show the uncertainty in each score relative to three earlier releases. The y-axis does not start at zero.
:::

Claude Opus 5.6 continues the trend of faster capability growth that began in October 2025 (Figure 8.2.A). Claude Sonnet 5.6 is very similar to Claude Opus 5.5 in capabilities but costs half as much per token.

<!-- p.221 -->

### 8.3 Artificial Analysis Intelligence Index v5.1

The [Artificial Analysis Intelligence Index](https://artificialanalysis.ai/methodology/intelligence-benchmarking) is an independent, composite measure of model capability. Version 5.1 of the index is a weighted average of scores on nine evaluations in four equally weighted categories: knowledge work (AA-Briefcase v1.1, AutomationBench-AA 1.5, and GDP.pdf v1.1), coding (FrontierCode-AA 2.0 and Terminal-Bench 4.1), science (Terminal-Bench-Science 0.1 and FrontierPhysics), and general knowledge (AA-Omniscience v1.1 and Humanity’s Last Exam Diamond).

At Max effort, Opus 5.6 scored 65, compared with 62 for Claude Fable 5.2, 55 for Opus 5.5, and 52 for Claude Sonnet 5.5 (Figure 8.3.A). At Xhigh effort, Opus 5.6 scored 62 while using about 66% fewer output tokens than it did at Max effort.

At Max effort, Sonnet 5.6 scored 59. At Xhigh effort, it scored 57 while using about 53% fewer output tokens than it did at Max effort.

Artificial Analysis ran these evaluations independently, so the individual benchmark results used in the index can differ from those reported elsewhere in this system card. Opus 5.6 and Sonnet 5.6 were run with safeguards and fallbacks enabled, meaning that some blocked requests were passed to an earlier Claude model (see [Section 1.5](#15-safeguards)). At Max effort, a fallback model was used in 0–12% of attempts, depending on the evaluation and the model being tested.

<!-- p.222 -->

![](assets/figures/p222-1.png)

:::caption
**[Figure 8.3.A] Artificial Analysis Intelligence Index v5.1 scores for Claude models.** All models were run at Max effort. Scores are those reported by Artificial Analysis as of December 18, 2026.
:::

### 8.4 FrontierCode 2.0

[FrontierCode](https://cognition.com/frontiercode) is an agentic coding benchmark created by [Cognition](https://cognition.com/). It consists of tasks derived from real pull requests in open-source repositories. The tasks were written by maintainers of those repositories and individually reviewed by Cognition researchers. A random subset of the tasks were solved manually to check that the instructions were clear and the grading was fair.

For each task, the agent is given a copy of the repository, a description of the issue to resolve, and the repository’s testing, linting, and style guidelines. The agent then works autonomously to produce a final patch. It does so in a containerized environment with internet access but without human intervention or information about time limits. (Attempts in which the agent consults sources containing the solution, such as the original pull request, receive a score of zero.) Patches are graded against functional criteria that they must meet to pass (primarily held-out unit tests, plus scope and performance requirements). They are also graded against weighted rubric criteria, including model-graded checks that the patch has the required test coverage and avoids prohibited implementation patterns.

<!-- p.223 -->

We report results on FrontierCode 2.0, a rebuilt suite of 132 tasks with updated grading of out-of-scope changes. Scores on this version are therefore not comparable with those on FrontierCode 1.1, which had 150 tasks. The overall score is a composite measure of performance on the functional and rubric criteria, averaged over five attempts per task (mean@5).

The evaluation assesses whether models can write code changes that are ready to merge without being edited by a human. FrontierCode 2.0 still penalizes out-of-scope changes, but its criteria have been loosened to accept a wider range of reasonable changes that go beyond the task. Scores for Opus 5.6 and Sonnet 5.6 come from the official, unmodified evaluation. Both models were run with safeguards enabled. No requests were blocked, so fallback models were not used.

Opus 5.6 scored 57.6% on FrontierCode 2.0 at Xhigh effort, compared with 50.2% for Fable 5.2 (Xhigh), 47.3% for Opus 5.5 (Max), 46.2% for Gemini 4 Neon (High), and 42.2% for Sonnet 5.5 (Max). These scores represent each model’s best result across effort levels.

Across the five effort levels, Opus 5.6 scored between 55.7% and 57.6% (Figure 8.4.A). Each score is from a single run of five attempts per task, so small differences like these may not be meaningful. Opus 5.6’s score and cost at Max effort are based on only 629 of its 660 attempts (covering 129 of the 132 tasks), because the other 31 attempts were not graded. Its average cost per task would likely be higher if those attempts were included. Cognition rescored all models in November 2026, so scores for earlier models differ from those reported in their system cards.

At Xhigh effort, Opus 5.6 cost about one-fifth as much per task as Fable 5.2 ($3.12, compared with $14.19). Opus 5.5 cost $12.87 per task and Gemini 4 Neon cost $4.38, each at its best-scoring effort level. Opus 5.6’s average cost per task ranged from $1.28 at Low effort to $12.68 at Max.

Across the five effort levels, Sonnet 5.6 scored between 42.1% (Low) and 52.1% (Xhigh). At Xhigh effort, it cost about one-ninth as much per task as Fable 5.2 ($1.61, compared with $14.19). Sonnet 5.6’s average cost per task ranged from $0.48 at Low effort to $3.79 at Max.

<!-- p.224 -->

![](assets/figures/p224-1.png)

:::caption
**[Figure 8.4.A] FrontierCode 2.0 score and average cost per task across reasoning effort levels (Low, Med, High, Xhigh, and Max).** Cognition ran the evaluation for every model shown and reported the results. We calculated costs for Claude models using Cognition’s token counts and our current list prices, so these costs can differ from those on Cognition’s leaderboard. Claude models were run in Claude Code, and Gemini 4 Neon was run in Antigravity CLI.
:::

### 8.5 Terminal-Bench 4.1

[Terminal-Bench](https://arxiv.org/abs/2601.11868) 4.1 tests models on real-world work in containerized terminal and command-line environments. It comprises 66 tasks, with an emphasis on science-adjacent and frontier engineering problems in areas like computational biology, physics simulation, computer-aided design (CAD), formal proofs, and GPU performance.

Opus 5.6 scored 73.0% on Terminal-Bench 4.1 with safeguards enabled. Requests flagged by the safeguards were passed to a fallback model, in line with our default server-side fallback policy (see [Section 1.5](#15-safeguards) for our safeguards). This applied to 15.2% of requests, affecting 13.5% of trials.

Sonnet 5.6 scored 67.9% on Terminal-Bench 4.1, also with safeguards and fallbacks enabled. A fallback model was used for 4.8% of requests, affecting 6.2% of trials. Ten of Sonnet 5.6’s trials (1.5%) were stopped by the safeguards and failed.

For comparison, Opus 5.5 scored 69.2% on this benchmark, Sonnet 5.5 scored 68.8%, and Fable 5.2 scored 68.0%. OpenAI reported a score of 67.3% for GPT-6.3 Astra at Max effort.

<!-- p.225 -->

We ran the evaluation for Opus 5.6 and Sonnet 5.6 with no internet access. We used logs from previous runs to identify the resources the models would need, then preloaded those resources into the task environments. On most tasks, the models also had tools for searching and retrieving web pages, but these tools could access only a fixed, offline collection of pages. In principle, blocking internet access could lower scores if a model would have benefited from online resources it could not reach. We have not measured the size of this effect for either model.

Scores are averaged over 10 trials per task (660 trials in total) for each model. When trials are treated as independent, the standard error is ±1.7 percentage points for Opus 5.6 and ±1.8 points for Sonnet 5.6. The numbers we report are from runs at Max effort using the Claude Code simple harness (--bare mode). If a conversation approached 1M tokens, it was summarized to free up space (“context compaction”).

Terminal-Bench 4.1 is based on tasks that have been public for several months. In our training data, we found full solutions to 12 of the 66 tasks and substantial hints for seven more. Most of these leaks were indirect, coming from people who ran the evaluation and published their solutions, logs, or writeups. After extensive analysis, we found no clear evidence that either Opus 5.6 or Sonnet 5.6 benefited from this data or that the final scores were affected by more than about 1 percentage point. Despite the leaks, we still attribute progress on this specific benchmark to skill rather than memorization.

### 8.6 Terminal-Bench-Science 0.1

[Terminal-Bench-Science](https://doi.org/10.5281/zenodo.22110253) is a Stanford-led community benchmark of 70 tasks drawn from scientific research workflows. The tasks were written and reviewed by researchers across the life, physical, earth, mathematical, and engineering sciences. Scientific advisors to the project include researchers from MIT, Princeton, the University of Washington, Genentech, and Stanford.

For each task, a command-line agent is given natural-language instructions and works in a self-contained environment. The agent’s outputs are then graded against hidden, task-specific tests.

Opus 5.6 scored 79.3% on Terminal-Bench-Science with safeguards enabled. Requests flagged by the safeguards were passed to a fallback model, in line with our default server-side fallback policy (see [Section 1.5](#15-safeguards) for our safeguards). This applied to 6.1% of requests, affecting 6.6% of trials.

<!-- p.226 -->

Sonnet 5.6 scored 74.9% on Terminal-Bench-Science, also with safeguards and fallbacks enabled. A fallback model was used for 5.4% of requests, affecting 7.3% of trials. Two of Sonnet 5.6’s trials were stopped by the safeguards at a time when the fallback model was unavailable. One of these trials passed based on the work completed up to that point, and the other was rerun.

Scores are averaged over 10 trials per task (700 trials in total) for each model. When trials are clustered by task, the standard error is ±4.0 percentage points for Opus 5.6 and ±4.4 points for Sonnet 5.6. We ran the evaluation for both models with no internet access, using the same setup as for Terminal-Bench 4.1 ([Section 8.5](#85-terminal-bench-41)). The numbers we report are from runs at Max effort using the Claude Code simple harness (--bare mode), with context compaction after 1M tokens.

For comparison, we previously reported Terminal-Bench-Science scores of 74.6% for Fable 5.2, 59.9% for Sonnet 5.5, and 58.7% for Opus 5.5. OpenAI reported a score of 78.9% for GPT-6.3 Astra.

### 8.7 CursorBench 4.1

CursorBench 4.1 is Cursor’s agentic coding benchmark. It comprises tasks drawn from real-world Cursor usage and was run end to end in Cursor’s production agent harness. All scores were measured and reported independently by Cursor. Per-task costs for Opus 5.6 and Sonnet 5.6 are our estimates, based on Cursor’s reported token counts and our list prices. Cursor provided the costs for all other models.

Opus 5.6 scored 63.9% on CursorBench at Max effort and between 58.6% and 61.0% at the other effort levels (Figure 8.7.A). At Max effort, Fable 5.2 scored 61.3%, and Opus 5.6 cost about one-third as much per task. Opus 5.5 scored 58.1% at Max. In about 5% of Opus 5.6’s runs at Max effort and about 3% of its runs at the other levels, another model stepped in to complete the task.

Sonnet 5.6 scored 58.9% on CursorBench at Max effort and between 48.5% and 57.0% at the other effort levels. At Med effort, Sonnet 5.6 scored 51.1%, compared with 50.0% for Opus 5.5 at the same level, at about one-third of the cost per task. In about 0.1% of Sonnet 5.6’s runs, another model stepped in to complete the task.

Cursor reported that it did not count the runs in which another model stepped in for either Opus 5.6 or Sonnet 5.6. Previous system cards used older versions of CursorBench, so the scores in those cards are not comparable with the scores in this section.

<!-- p.227 -->

![](assets/figures/p227-1.png)

:::caption
**[Figure 8.7.A] CursorBench 4.1 score and average cost per task across reasoning effort levels.** Cursor ran the evaluation end to end in its production agent harness and independently measured and reported the scores. We estimated costs for Opus 5.6 and Sonnet 5.6 using Cursor’s token counts and our list prices, so these costs can differ from those on Cursor’s leaderboard. Scores and costs for all other models are those reported by Cursor as of December 14, 2026. Each score is a single result (over six attempts per task for Opus 5.6 and Sonnet 5.6), so no error bars are shown. The x-axis is logarithmic. The y-axis has a break between 0% and 30%, so differences between points are visually magnified.
:::

### 8.8 ArXivMath

ArXivMath is a final-answer benchmark of research-level mathematics maintained by MathArena. Problems are extracted monthly from recent arXiv papers, then filtered through automated and manual checks to ensure they are self-contained, nontrivial, and verifiable. Because the problems are drawn from active research, the benchmark is more realistic and more closely connected to mathematicians’ work than benchmarks based on math contests or Olympiads.

We evaluated Opus 5.6 and Sonnet 5.6 on the latest ArXivMath release (November 2026), which comprises 49 problems. We ran all models without safeguards, so the scores we report can be higher than they would be with our production safeguards enabled.

<!-- p.228 -->

At Max effort, Opus 5.6 scored 92.9% without tools and 96.4% with tools. Sonnet 5.6 scored 86.7% without tools and 93.9% with tools (Figure 8.8.A). Scores are averaged over four attempts per problem. In the runs with tools, the models worked inside a code-execution sandbox with no internet access.

For comparison, under the same setup, Fable 5.2 scored 81.1% without tools and 84.2% with tools. Opus 5.5 scored 74.0% and 81.6%, respectively, and Sonnet 5.5 scored 64.8% and 70.9%.

MathArena’s own November leaderboard uses a different setup. On that leaderboard, GPT-6.3 Astra scored 95.9% and Fable 5.2 scored 79.6%, both at Max effort. MathArena’s setup is most similar to our runs with tools, but the scores are not directly comparable.

![](assets/figures/p228-1.png)

:::caption
**[Figure 8.8.A] ArXivMath accuracy scores (November 2026 release), with and without tools.** All models were evaluated internally, without safeguards, at Max effort. On each turn, a model could continue its reasoning across as many as eight requests of 128,000 output tokens each.
:::

<!-- p.229 -->

### 8.9 STEM Professor Bench

STEM Professor Bench is an internal set of unpublished research problems written by professional scientists. Each problem is meant to represent about a month of collaborative research. We report results for 97 problems, most of which are in theoretical physics. The rest are in computational physics, materials science, neuroscience, and mathematics. The problem set has changed since we published the [Claude Fable 5.2 and Claude Mythos 5.2 System Card](https://www.anthropic.com/claude-fable-5-2-mythos-5-2-system-card), so the scores we report here are not directly comparable with those in that card.

Each model worked as a single agent, with access to coding tools and arXiv search when the problem allowed them. On most problems, the model could spend up to 12 hours running tools. Attempts were graded either by an automated checker provided by the problem’s author or by Opus 5.5 using the author’s answer key or rubric. Scores are averaged over nine attempts per problem, all run at Max effort.

Opus 5.6 scored 76.6% on this evaluation, compared with 38.9% for Opus 5.5 and 44.4% for Fable 5.2 (Figure 8.9.A).

Sonnet 5.6 scored 65.5%, compared with 24.8% for Sonnet 5.5.

These scores are from runs with safeguards enabled, excluding the cryptanalysis classifier deployed at launch (see [Section 1.5](#15-safeguards)). With that classifier enabled, Opus 5.6’s score fell to 65.2% and Sonnet 5.6’s fell to 59.8%. The classifier flagged 19% of Opus 5.6’s attempts and 18% of Sonnet 5.6’s, and most of the flagged attempts were passed to a fallback model. In these runs, the fallback model for Opus 5.6 was Claude Opus 5.

<!-- p.230 -->

![](assets/figures/p230-1.png)

:::caption
**[Figure 8.9.A] Mean score on STEM Professor Bench at Max effort, without the cryptanalysis classifier deployed at launch.** Scores are averaged over nine attempts on each of the 97 problems. Error bars show ±1 standard error, based on the variation between attempts.
:::

### 8.10 Long context

#### 8.10.1 ProgramBench

ProgramBench is a long-context agentic coding benchmark of 200 program-reconstruction tasks. Given only a binary compiled from an open-source project and that project’s documentation, the agent must rebuild a codebase that reproduces the original program’s behavior without using the internet or decompilation tools. Tasks range from small terminal utilities (jq, ripgrep) to large systems (FFmpeg, SQLite, the PHP interpreter). Submissions are graded against over 247,000 execution-based behavioral tests generated via agent-driven fuzzing.

We excluded 34 tasks for which the reference binary scored below 0.9 on the hidden test suite (indicating test flakiness), leaving 166 tasks. Among those tasks, we scored only against tests the reference binary passed. We report the hidden-test pass rate using the same mini-swe-agent harness the upstream repo uses, without the six-hour time limit.

<!-- p.231 -->

On this set, Opus 5.6 scored 78.6%, compared with 91.2% for Opus 5.5, 85.6% for Fable 5.2, and 79.7% for Sonnet 5.5. The harness gives the model a single 1M-token context window with no indication of how much remains. Opus 5.6 ran out of context before submitting on 52% of tasks, compared with 39% for Opus 5.5 and 68% for Fable 5.2. When the harness also showed the number of context tokens remaining after each step, Opus 5.6 scored 95.4%, compared with 91.1% for Opus 5.5 and 91.6% for Fable 5.2.

Sonnet 5.6 scored 80.5% and ran out of context before submitting on 60% of tasks. When the harness also showed the number of context tokens remaining after each step, it scored 92.6%.

Safeguards were enabled. They affected 2.4% of tasks for Opus 5.6 and 1.2% for Sonnet 5.6, and a fallback model did nearly all the work on most of those.[^9]

We consider ProgramBench a strong measure of long-context coding performance: both models’ attempts covered a range of context lengths up to the full 1M-token window, and the tasks tested long-context capabilities that closely resemble practical coding work.

### 8.11 Agentic search

#### 8.11.1 HLE-Diamond

HLE-Diamond is a refined edition of Humanity’s Last Exam (HLE) with 1,000 questions. It is a multimodal benchmark spanning dozens of subjects. The questions were written and reviewed by subject-matter experts, kept only if frontier large language models (LLMs) could not answer them, and designed so that they cannot be answered quickly via internet search.

We tested both models in two configurations: first, reasoning only, without tools; and second, with web search, web fetch, programmatic tool calling, and code execution. In all runs, thinking was set to auto and each attempt had a 980k-token task budget. Context compaction was not used for these results. Opus 5.5 served as the model grader, using HLE’s published judge prompt. Without tools, output was capped at 512k tokens, across requests of up to 128k each. Both models ran with safeguards enabled. Blocked questions (5–8%) went to a fallback model or were scored as incorrect (under 1%).

<!-- p.232 -->

To guard against result contamination in the tools variant, we blocked sources known to discuss HLE for both web search and web fetch (see [Appendix 9.2](#92-blocklist-used-for-humanitys-last-exam-diamond)). We also screened every correctly answered transcript with text rules for signs of HLE-specific sources and used Opus 5 to review each flagged transcript. Confirmed cases of cheating were regraded as incorrect.

At Max effort, Opus 5.6 scored 90.2% with tools and 78.5% without, and Sonnet 5.6 scored 84.3% with tools and 69.3% without (Figures 8.11.1.A and 8.11.1.B).

![](assets/figures/p232-1.png)

:::caption
**[Figure 8.11.1.A] Humanity’s Last Exam Diamond (HLE-Diamond, with tools) test-time compute scaling.** Accuracy on HLE-Diamond as reasoning effort scales from Low to Max, plotted against average cost per task (log scale). Costs assume a perfect cache hit rate, with web search fees excluded. The y-axis has a break between 0% and 40%.
:::

<!-- p.233 -->

![](assets/figures/p233-1.png)

:::caption
**[Figure 8.11.1.B] Humanity’s Last Exam Diamond (HLE-Diamond, no tools) test-time compute scaling.** Accuracy on HLE-Diamond as reasoning effort scales from Low to Max, plotted against average cost per task (log scale). Costs assume a perfect cache hit rate. The y-axis has a break between 0% and 20%.
:::

#### 8.11.2 WANDR

WANDR (Wide ANd Deep Research) is a wide-search benchmark from Perplexity. It comprises 500 tasks in which a model must search for tens to hundreds of entities, find facts about each, and list these facts along with citations in structured records. We ran a modified version of this evaluation; we note the differences in methodology below.

We evaluated Claude models with web search, web fetch, programmatic tool calling, code execution, and a 980k-token task budget. Tasks are graded using a judge model. Our grading code refetches the cited URLs with the same web fetch tool that the model being tested uses; the judge model then determines whether the references support the solution.

The primary metric is “soft F1,” which balances precision (how much of the model’s solution is verified) against recall (how much of the requested fact collection it completed). Partial credit is awarded when only some of the required facts can be verified. Results are averaged over the 500 tasks; individual entity rows that fail format validation are dropped instead of failing the entire task.

<!-- p.234 -->

In our evaluations, the models were given offline web search and web fetch tools that could access only a frozen index; Perplexity’s version uses the live web. Claude models were judged using Opus 5.5, whereas Perplexity uses GPT-5.4. Our prompts differed slightly as well. Because the tools and grading logic differed from Perplexity’s harness, our results are not directly comparable with reported numbers for other developers’ models. Safeguards were enabled and blocked under 1% of tasks, which were passed to a fallback model or given a score of zero.

![](assets/figures/p234-1.png)

:::caption
**[Figure 8.11.2.A] WANDR soft F1 score versus average cost per task across reasoning effort levels at a 980k-token task budget (log scale).** Costs assume a perfect cache hit rate, with web search fees excluded.
:::

### 8.12 Multi-agent

We are no longer reporting the performance of small agent teams on DRACO and ProgramBench. The latency gains from small agent teams on standard tasks of minutes to hours are consistent with those reported in earlier system cards. We instead focus on large agent teams and on tasks where meaningful progress depends on effective multi-agent coordination.

<!-- p.235 -->

#### 8.12.1 Large agent teams

Many high-value tasks may exceed what a single agent can accomplish, instead requiring large teams of agents that decompose the work, coordinate, and communicate. We measure this with the evaluations of large agent teams introduced in the [Claude Opus 5.5 System Card](https://www.anthropic.com/document/claude-opus-5-5-system-card).

Here, we present results on three new tasks and report how the performance of Opus 5.6 and Sonnet 5.6 changes as the team grows from one to 100 agents, with each team working for 18 hours. The first is an optimization task: agents prove the exact optimum of mixed-integer programs from MIPLIB 2017; we score the result by the share of 202 instances with an accepted proof. The second is a math formalization task: agents use the proof assistant Lean to prove a fixed set of statements leading up to the classification of finite simple groups; we score the result by the weighted share of statements proved. The third is a machine learning classifier task: agents build a 100-class image classifier from only one labeled picture per class and no machine learning libraries; we score the result by accuracy on a held-out set of pictures in each category. We evaluated all four models (Opus 5.6, Sonnet 5.6, Fable 5.2, and Opus 5.5) without cyber, biology, and AI R&D safeguards and fallbacks. We expect the AI R&D safeguards would have had minimal impact on these tasks.

On average across the three tasks, Opus 5.6 outperformed Fable 5.2 and Opus 5.5 at every team size (Figure 8.12.1.A). A team of 10 Opus 5.6 agents outscored a team of 100 Fable 5.2 agents on the classifier task (0.63 vs. 0.52) and matched it on the optimization task (0.44 vs. 0.43). On the Lean task, 30 Opus 5.6 agents outscored 100 Fable 5.2 agents (0.44 vs. 0.38).

On average across the three tasks, Sonnet 5.6 matched or outperformed Fable 5.2, and outperformed Opus 5.5, at every team size (Figure 8.12.1.A). A team of 30 Sonnet 5.6 agents outscored a team of 100 Opus 5.5 agents on the classifier task (0.57 vs. 0.46) and on average across the three tasks.

<!-- p.236 -->

![](assets/figures/p236-1.png)

:::caption
**[Figure 8.12.1.A] Score by agent team size on the three tasks.** Each point is the best score a team reached within 18 hours, averaged over three runs (0–1 range). Smaller teams can catch up if given more time. In [earlier tests](https://www.anthropic.com/institute/scaling-agents) on Claude Fable 5.2, 10 agents working for 180 hours reached about the same average score as 100 agents working for 18 hours. We report 18-hour runs because giving smaller teams the same total work time would be impractical: a single agent would need to run 100 times as long as a team of 100.
:::

#### 8.12.2 Multi-agent harness

For the evaluations in [Section 8.12.1](#8121-large-agent-teams), we used the harness architecture described in [Safely scaling multi-agent teams with Fable 5.2](https://claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/). A fixed team of one lead and N−1 helpers works concurrently for up to 18 hours. All agents use the same model and see the full task description, and the lead is asked to divide the work. Each agent has its own sandbox with no internet access. Agents coordinate through a shared SQL database and share code through a Git repository, which is used for grading. Teams can also send jobs to a shared pool of CPUs that grows with team size, so larger teams have more compute as well as more agents.
[^9]: Sonnet 5.6’s runs began a few hours before one safeguard classifier was updated to its launch version.

