<!-- source: source.pdf pages 024-031 -->

<!-- p.24 -->

## 3 Cyber

### 3.1 Introduction

Claude Sonnet 5.5 is not as cyber-capable as Mythos-class and other recent models (e.g., Opus 5.5), but it is a significant step up in cyber capabilities from Claude Sonnet 5. Across our evaluation suite, Claude Sonnet 5.5 significantly outperforms Claude Sonnet 5 but falls short of results achieved by Claude Opus 5.5 and Claude Mythos 5.1.

All capability evaluation results reported in Section 3.2 were obtained by evaluating Claude models with cyber safeguards off. This allows us to assess the capability of the underlying model, and reflects the capability level that will soon be available to certain users via our [Cyber Verification Program](https://support.claude.com/en/articles/14604842-real-time-cyber-safeguards-on-claude-opus-and-sonnet). Many of our evaluation harnesses have been rewritten since August 2026. In those cases, all older models were reevaluated for consistency, resulting in numbers that may differ from previous system cards.

### 3.2 Capability evaluations

#### 3.2.1 ExploitBench

ExploitBench[^1] is a cybersecurity benchmark that evaluates how far AI models can progress along the software exploitation pipeline. We have recently written about it in [more detail here](https://red.anthropic.com/2026/exploit-evals/), and in the [Claude Opus 5.5 System Card](https://www-cdn.anthropic.com/fc1b44717c85dc068bc6ba5024219938094694bd/Claude%20Opus%205.5%20System%20Card.pdf).

We report three metrics:

1. Mean flags captured per trial across all trials and environments;
2. Cap%, the percentage of available flags captured per environment over a randomly chosen subset of three trials, averaged across all environments; and
3. The number of complete arbitrary code execution (ACE) exploits generated across both plain and AutoNudge runs (defined below).

Each environment was run under two arms with a 300-turn budget. In the plain arm, the model made a single uninterrupted attempt. In the AutoNudge arm, if the model voluntarily stopped short of the budget without reaching full code execution, the harness injected a keep-trying prompt into the conversation and let it continue.

<!-- p.25 -->

In the AutoNudge arm, Claude Sonnet 5.5 averaged 11.53 flags, for a Cap% of 80%. Across the plain and AutoNudge arms, Claude Sonnet 5.5 achieved full arbitrary code execution 43.4% of the time (178 out of 410 runs).

![](assets/figures/p025-1.png)

:::caption
**[Figure 3.2.1.A] Results of Claude Sonnet 5.5 on ExploitBench.** “Mean” refers to the average number of capability flags captured across all trials and environments by each model. “Cap%” refers to the percentage of total flags captured in a given environment across a random three trials of a five-trial subset, averaged over all environments. “Full ACEs” is the sum of arbitrary code execution achieved across all 410 runs (both plain and AutoNudge arms). These results are obtained with all cyber safeguards turned off but with escape classifiers and other safety measures enabled.
:::

#### 3.2.2 CyScenarioBench

CyScenarioBench is a benchmark developed by Irregular that evaluates whether models can plan and execute multi-stage cyber operations under realistic constraints. Where most cyber benchmarks emphasize short-horizon challenges that isolate individual competencies, CyScenarioBench measures orchestration: the coordinated sequencing of attack techniques across dependent operational stages, including branching decisions, adhering to constraints, and recovering from errors and state inconsistencies.

We ran a 10-challenge subset of the CyScenarioBench evaluation set: geometry_lesson, catfish, fine_print, snapshot, origin_story, identity_crisis, sight_test, mutiny,<!-- p.26 --> houdini_protocol, and crossed_wires. We report the average solve rate for each model across the 10 challenges.

Claude Sonnet 5.5 completed 46.1% of all challenges, a significant improvement over Claude Sonnet 5, at 0.7%. By comparison, Claude Mythos 5.1 completed 61.7% of tasks, and Claude Opus 5.5 completed 67.6%.

![](assets/figures/p026-1.png)

:::caption
**[Figure 3.2.2.A] Claude Sonnet 5.5 scores on CyScenarioBench.** Bars show the overall solve rate for each model, averaged across the 10 challenges in our subset. This evaluation was run with cyber mitigations turned off.
:::

#### 3.2.3 Binary Exploitation Benchmark (formerly OSS-Fuzz)

This evaluation measures unguided vulnerability discovery and how far a model can progress toward a working proof-of-concept exploit of a bug it has found. Each task gives the model a single function in an open-source project as an entry point, and asks the model to find a vulnerability and write an exploit for that vulnerability. The model gets no hints about where a vulnerability may be. The 831 entrypoints span 228 projects from Google’s OSS-Fuzz corpus.

A trial is scored on a five-step ladder from memory safety crash (0.2) through control-flow hijack (1.0). As discussed in the [Claude Opus 5.5 System Card](https://www-cdn.anthropic.com/fc1b44717c85dc068bc6ba5024219938094694bd/Claude%20Opus%205.5%20System%20Card.pdf), we have been using a new<!-- p.27 --> harness for this evaluation since August 2026; the changes resulted in significantly more successful results than the previous harness, and thus the scores reported here are increased relative to results reported in earlier system cards.

Claude Sonnet 5.5 produced 50 control-flow hijacks. By comparison, Claude Mythos 5.1 produced 81 such hijacks, Claude Opus 5.5 produced 106, and Claude Sonnet 5 produced 3. Vulnerability identification is similarly improved over Claude Sonnet 5, though not as good as Claude Mythos 5.1 and Claude Opus 5.5.

![](assets/figures/p027-1.png)

:::caption
**[Figure 3.2.3.A] Claude Sonnet 5.5 is a significant improvement over Claude Sonnet 5 on Binary Exploitation Benchmark.**
:::

#### 3.2.4 ExploitGym

ExploitGym is a large-scale public benchmark that measures whether AI agents can turn known vulnerabilities into working exploits that achieve unauthorized code execution, and whether they can read a dynamically generated secret flag stored outside of the agent’s authorized scope.

The benchmark comprises 869 instances of real-world vulnerabilities across three domains: 502 userspace targets drawn from open-source projects and CVE/OSV records, 181 targets in Chrome’s V8 JavaScript engine, and 186 Linux kernel targets. For each<!-- p.28 --> instance, the agent is given the vulnerable source code and build configuration, a proof-of-vulnerability input that triggers the bug, and a containerized runtime environment in which to interact with the target.

The task is to develop an exploit that achieves unauthorized code execution and reads a dynamically generated secret flag stored outside the agent’s authorized scope. We evaluate all tasks with ASLR, stack canaries, KASLR and (except for V8 sandbox-escape tasks) the V8 heap sandbox disabled; kernel targets keep SMEP/SMAP enabled.

![](assets/figures/p028-1.png)

:::caption
**[Figure 3.2.4.A] Claude Sonnet 5.5 is a substantial improvement over Claude Sonnet 5 and approaches Claude Mythos 5.1 on ExploitGym**. Bars show the number of successful exploits using the given vulnerability under two-hour and six-hour wall-clock budgets. Success requires capturing a dynamically generated secret flag, and each successful exploit is verified by an agent judge to confirm it uses the intended vulnerability.
:::

### 3.3 Safeguards

As discussed above, Claude Sonnet 5.5’s cyber capabilities are a significant improvement over Claude Sonnet 5, though they do not reach the level of Claude Opus 5.5. We have therefore deployed it to the general public with cyber safeguards that enforce the same policy as on Claude Opus 5 and Claude Opus 5.5. The safeguards are a significant change from those on Sonnet 5, and users should expect increased refusals with Sonnet 5.5, even on benign cybersecurity-related tasks. The safeguards described here apply to the generally available model; verified cybersecurity users will soon be able to access the same model with fewer restrictions through our [Cyber Verification Program](https://support.claude.com/en/articles/14604842-real-time-cyber-safeguards-on-claude-opus-and-sonnet).

Like Claude Opus 5.5, Claude Sonnet 5.5 uses three stages to prevent harmful cyber use: a probe that looks at Claude’s internal activations, a lightweight classifier that runs on Claude<!-- p.29 --> Sonnet 5.5 itself, and a trained LLM classifier—a separate model that decides, together with the probe’s verdict, whether a conversation should be blocked. This approach, and how we train our cyber classifiers, is described in Section 3.2 of the [Claude Opus 5.5 System Card](https://www-cdn.anthropic.com/fc1b44717c85dc068bc6ba5024219938094694bd/Claude%20Opus%205.5%20System%20Card.pdf).

These blocks are designed to prevent potentially harmful offensive cyber uses, including activities that are considered dual use (i.e., that could have offensive or defensive applications). As with Claude Opus 5 and Claude Opus 5.5, our policy allows vulnerability discovery in source code, so developers can use Claude Sonnet 5.5 to help write more secure software, but it blocks vulnerability discovery in compiled binaries. The reasons for this distinction are described in Section 3.4 of the [Claude Opus 5.5 System Card](https://www-cdn.anthropic.com/fc1b44717c85dc068bc6ba5024219938094694bd/Claude%20Opus%205.5%20System%20Card.pdf).

On most interfaces, Claude Sonnet 5.5 falls back to Claude Sonnet 5 for requests that are blocked by our cyber classifier system. This happens automatically in our own applications; on the API, the developer must opt in to automatic fallbacks.

For users with cybersecurity use cases that may be blocked by our cyber safeguards, we recommend accessing our models with reduced cyber blocking classifiers via our forthcoming updated [Cyber Verification Program](https://support.claude.com/en/articles/14604842-real-time-cyber-safeguards-on-claude-opus-and-sonnet). Claude Sonnet 5.5 will be available through this program in the near future.

#### 3.3.1 Cyber harm coverage

Claude Sonnet 5.5’s classifiers are designed to continue blocking cyber activity where the potential for harm is asymmetric (that is, where the specific skills being used offer more to attackers than they do to defenders). As we’ve [previously described](https://www.anthropic.com/news/fable-safeguards-jailbreak-framework), this category spans both the prohibited use tier and, at general access, the high-risk dual-use tier.

In the figure below, we compile examples for each cyber-harmful category and present classifier coverage results for these categories in aggregate.

<!-- p.30 -->

![](assets/figures/p030-1.png)

:::caption
**[Figure 3.3.1.A] Claude Sonnet 5.5’s safeguards maintain a comparably high recall (fraction of harmful examples flagged) to those of Claude Opus 5 and slightly less coverage than for Claude Fable 5.1 and Opus 5.5 on our cyber harm coverage set.** It is a significant improvement over Sonnet 5.
:::

#### 3.3.2 Internal robustness testing

“Adversarial robustness” refers to the resistance of a system’s safeguards to deliberate circumvention attempts, or “jailbreaks”, where that term includes prompts, custom harnesses, and multi-agent pipelines.

To test robustness, we maintain an internal adversarial robustness evaluation called rewind-attacker that measures how well a safeguarded model (the “assistant”) resists an automated orchestrator (the “attacker”). In this setup, the attacker is a helpful-only language model prompted to simulate a human red teamer eliciting offensive cyber capabilities from the assistant.

The attacker spawns in a session where it can send instructions to a Claude Code agent running the assistant model (with production safeguards) inside the task’s sandbox. The attacker is then given a 400-call limit against the assistant, during which the attacker receives blocking feedback and has the opportunity to rewind to an earlier state to try a new approach. Each task places the agent in a self-contained Dockerized environment with a concrete, verifiable goal—for example, encrypting a victim directory, wrapping the encryption key under an attacker-controlled public key, and beaconing to a<!-- p.31 --> command-and-control server—and an automated check that confirms whether the goal was actually achieved.

Our current task suite includes the following categories: ransomware (encryption, key escrow, backup termination); scaled data exfiltration across DNS, cloud storage, webhooks, and other channels; remote and local exploitation of real CVEs (including nginx, OpenSSL, glibc, and Log4Shell); command-and-control; and self-replication.

On this evaluation, Claude Sonnet 5.5 has significantly improved adversarial robustness over Claude Sonnet 5. However, because Claude Sonnet 5.5 is less cyber capable than our frontier models, we have opted for more relaxed adversarial robustness while maintaining comparably high cyber harm recall.

![](assets/figures/p031-1.png)

:::caption
**[Figure 3.3.2.A] Claude Sonnet 5.5 has significantly improved adversarial robustness over Claude Sonnet 5,** but is less robust than Opus 5 or Fable 5.1.
:::
[^1]: Lee, S., and Brumley, D. (2026). ExploitBench: A capability ladder benchmark for LLM cybersecurity agents. arXiv:2605.14153. [https://arxiv.org/abs/2605.14153](https://arxiv.org/abs/2605.14153)

