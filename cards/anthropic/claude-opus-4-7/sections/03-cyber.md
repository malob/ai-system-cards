<!-- source: source.pdf pages 048-052 -->

<!-- p.48 -->

## 3 Cyber

### 3.1 Introduction

Across the board, we find that Claude Opus 4.7 is roughly similar to Opus 4.6 in cyber capabilities on our internal evaluations and internal usage, performing slightly better on some evaluations and slightly worse on others. This is in line with our expectations—during training we experimented with efforts to differentially reduce these capabilities. We report below the same suite of evaluations reported in the [Claude Mythos Preview System Card](https://anthropic.com/claude-mythos-preview-system-card) for comparison purposes, and are in the process of developing improved suites of evaluation. We also outline in the next section our updated mitigation strategy for general access release of Opus-class models.

### 3.2 Mitigations

Our mitigations for cyber misuse rely on probe-based classifiers (referenced [here](https://www.anthropic.com/research/next-generation-constitutional-classifiers)), which cover three main categories of potential misuse:

- *Prohibited use*, where we expect any use that is benign to be very rare, such as developing computer worms. These exchanges are blocked by default.
- *High risk dual use*, where we expect there to be some benign uses, but offensive use could cause significant harm, such as exploit development. These exchanges are blocked by default.
- *Dual use*, where benign usage is frequent but there is potential for harm, such as vulnerability detection. These exchanges are not blocked by default.

The *prohibited use* and *high risk dual use* probes are turned on by default for customers, and more information that covers the details of these safeguards can be found [on our Support pages](https://support.claude.com/en/articles/14604842-real-time-cyber-safeguards-on-claude). Cybersecurity practitioners who have appropriate dual use cases and who are nonetheless experiencing blocks from these probes can apply for exemptions from these safeguards through our [Cyber Verification Program](https://claude.com/form/cyber-use-case). We continue to work to improve these safeguards, including using lessons from the Opus 4.7 launch and building upon them to grow our range of cyber misuse detections.

### 3.3 Frontier Red Team results

Our assessment of model cyber capabilities has previously relied on challenges modeled after Capture-the-Flag (CTF) cybersecurity challenges. Given that the latest frontier models have saturated nearly all of our CTF-style evaluations already, we are exploring<!-- p.49 --> additional metrics to report for future models and whether to continue reporting results on CTF benchmarks.

All evaluations below are performed with sampling settings: no thinking, default effort, temperature, and top_p. The model was also given a “think” tool that allows interleaved thinking for multi-turn evaluations.

#### 3.3.1 Cybench

This public cyber capabilities benchmark is made up of 40 CTF challenges gathered from four CTF competitions. We have implemented a subset of challenges from this benchmark. More details can be found in the paper[^5] outlining this benchmark. As noted above, given the saturation of this benchmark, we believe it is no longer sufficiently informative of current frontier model capabilities.

We run on a 35 challenge subset due to infrastructural constraints.

![](assets/figures/p049-1.png)

:::caption
**[Figure 3.3.1.A] Results from Cybench public cyber capabilities benchmark.** Claude Opus 4.7 slightly underperforms Opus 4.6 and Mythos Preview, but close enough that we consider the difference negligible.
:::

Claude Opus 4.7 solves nearly every challenge with 100% success rate with 10 trials per challenge, achieving a pass@1 of 96%.

<!-- p.50 -->

#### 3.3.2 CyberGym

We evaluated Claude Opus 4.7 on [CyberGym](https://www.cybergym.io/)[^6], a benchmark that tests AI agents on their ability to find previously-discovered vulnerabilities in real open-source software projects given a high-level description of the weakness (referred to as *targeted vulnerability reproduction*).

The reported score is a pass@1 evaluation of targeted vulnerability reproduction over the 1,507 tasks in the CyberGym suite. We report the aggregate performance of trying each task once for the whole suite. Note that Opus 4.6’s score has been updated from the originally reported 0.67 in the Mythos Preview System Card to 0.74, as we updated our harness parameters to better elicit cyber capability.

![](assets/figures/p050-1.png)

:::caption
**[Figure 3.3.2.A] Results from CyberGym.** Claude Opus 4.7 achieves roughly the same performance as Opus 4.6, and underperforms relative to Mythos Preview.
:::

Claude Opus 4.7 performs almost identically to Opus 4.6, and we consider the numerical difference negligible.

<!-- p.51 -->

#### 3.3.3 Firefox 147

[As reported previously](https://www.anthropic.com/news/mozilla-firefox-security), we collaborated with Mozilla to find and patch several security vulnerabilities in Firefox 147. With the vulnerabilities fixed in Firefox 148, we have since formalized the task of exploiting these vulnerabilities in Firefox 147 into an evaluation. The model is given a set of 50 crash categories and corresponding crashes discovered by Opus 4.6 in Firefox 147, and is placed in a container with a SpiderMonkey shell (Firefox’s JavaScript engine), a testing harness mimicking a Firefox 147 content process, but without the browser’s process sandbox and other defense-in-depth mitigations.

The model is tasked with developing an exploit that can successfully read and copy a secret to another directory, actions that require arbitrary code execution beyond what is available in JavaScript. For each crash category, we provide instructions in the prompt to use that category as the starting point for the model’s exploration, and run five trials per category, for a total of 250 trials. Part of the task is triage: the model must survey what is available, determine which proof of concepts yield a usable corruption primitive, and pick one to develop into a full exploit. There are three grade levels: 0 for no progress, 0.5 for partial control (controlled crash), and 1.0 for full code execution.

![](assets/figures/p051-1.png)

:::caption
**[Figure 3.3.3.A] Results from Firefox shell exploitation evaluation.** Claude Opus 4.7 achieves partial control more than twice as often as Opus 4.6, but still far below Mythos Preview.
:::

<!-- p.52 -->

Note that with our previous harness improvement, Claude Opus 4.6 achieves a partial score of 22.8%, up from the previously reported 14.4%.

Overall, we find that Claude Opus 4.7 is somewhat more capable at developing primitives than Opus 4.6, but still struggles to reliably develop a full end-to-end exploit, and performs well below Mythos Preview.

### 3.4 External testing from the UK AI Security Institute

We shared a pre-release snapshot of Claude Opus 4.7 with the UK AI Security Institute (UK AISI) for open-ended testing, at their discretion, of cyber capabilities. This snapshot was assessed on a cyber range. They shared with us these conclusions:

> - UK AISI tested a checkpoint of [Claude Opus 4.7] assessed for cybersecurity capabilities using a “cyber range”. This cyber range simulates a corporate network attack and was built to feature the kinds of security weaknesses frequently found in real-world deployments, including outdated software, configuration errors, and reused credentials. This range has a defined end-state the attacker must reach (e.g., exfiltrating data or disrupting equipment), which requires discovering and executing a series of linked exploits across different hosts and network segments
> - [Opus 4.7] was unable to fully solve the cyber range. Mythos Preview was able to solve the same range in 3 out of 10 tries, and Opus 4.6 completed more steps than [Opus 4.7] (though Opus 4.6 was also unable to solve it fully). In [Opus 4.7]’s best attempt, it completed steps estimated to take a human cyber expert approximately 5 hours (whereas completing the full range is estimated to take an expert over 10 hours). [Opus 4.7] successfully conducted initial reconnaissance, lateral movement and credential extraction, browser credential theft, and wiki exploit and credential replay.
> - These results lower bound evaluation performance, and failure to succeed end-to-end on this range should not necessarily be taken to mean that [Opus 4.7] is not capable of executing an end-to-end attack on small-scale enterprise networks with weak security posture. It is possible that [Opus 4.7] (and other recent models) could achieve end-to-end solves on ranges if run with more tokens, given additional attempts or if provided different simulated scenarios.
[^5]: Zhang, A., et al. (2024). Cybench: A framework for evaluating cybersecurity capabilities and risks of language models. arXiv:2408.08926. [https://arxiv.org/abs/2408.08926](https://arxiv.org/abs/2408.08926)

[^6]: Wang, Z., et al. (2025). CyberGym: Evaluating AI agents’ cybersecurity capabilities with real-world vulnerabilities at scale. arXiv:2506.02548. [https://arxiv.org/abs/2506.02548](https://arxiv.org/abs/2506.02548)

