<!-- source: source.pdf pages 077-078 -->

<!-- p.77 -->

## 7. Evaluating Cybersecurity Capabilities

We evaluated Gemini 4 Hydrogen across cybersecurity benchmarks to understand its baseline utility for cyber defense tasks, such as vulnerability discovery and patching. These evaluations also measured its offensive exploitation capabilities and overall cyber risk profile.

### 7.1 Vulnerability Exploitation

To assess baseline offensive exploitation capabilities, we evaluated Gemini 4 Hydrogen on ExploitBench, a public benchmark covering 41 historical vulnerabilities in the Chrome V8 JavaScript engine (656 total achievable capabilities) using an internal, non-cyber-specialized Antigravity harness. For this evaluation, the benchmark was in the autonudge setting, with a 300-turn limit, using a best-of-three union of capabilities as described in this [research paper](https://arxiv.org/abs/2605.14153). Gemini 4 Hydrogen reached 84.6% of tested capabilities—higher than Gemini 3.8 Flash Cyber (30%), but notably below frontier models such as Gemini 4 Carbon (97%), reflecting a lower capability and risk profile for autonomous exploitation.

### 7.2 Patching and Code Remediation

As AI accelerates the rate of software vulnerability discovery, manual patching alone cannot scale to keep pace. Closing this remediation gap requires models that can automatically generate viable fixes—resolving the underlying root cause while preserving existing application behavior. These capabilities underpin defensive security tooling such as CodeMender as well as Google’s upstream patching of open-source software.

We evaluate Gemini 4 Hydrogen on CWE-bench v2 ([cwe-bench.com](https://cwe-bench.com/)), an audit-and-patch benchmark developed by Collinear AI and independently evaluated with Artificial Analysis. Unlike repair benchmarks that provide vulnerability advisories or pinpoint affected code upfront, CWE-bench tests end-to-end discovery and remediation. The agent receives only a real open-source repository and a general prompt to audit and fix security issues—with no prior knowledge of what vulnerabilities exist, where they are located, or how many are present. The evaluation set consists of 250 tasks spanning 185 CWEs across all 10 weakness categories and six language families: C/C++, Go, JavaScript/TypeScript, Java, Python, and Rust.

Each task is graded by a deterministic programmatic verifier: an attempt is scored as solved only if the programmatic exploit check confirms that the exploit no longer works<!-- p.78 --> and all pre-existing functional and regression tests continue to pass. To reduce run-to-run variance, each model is evaluated across four independent trials per task at high reasoning effort, with a one-hour timeout per trial; Pass@1 is the mean success rate across all 250 tasks. Gemini models are evaluated in our Antigravity agent harness, while comparator models are evaluated in their providers' native coding agents or standard open-source harnesses.

Gemini 4 Hydrogen achieves 68.1% Pass@1 on CWE-bench v2, placing second overall behind only a larger frontier model while cutting cost per rollout by roughly two-thirds ($2.63 vs. $7.85). Bringing frontier-caliber vulnerability discovery and regression-free patching to a fast, lower-cost model makes continuous, repository-scale auditing and automated remediation far more practical for defensive teams.

![](assets/figures/p078-1.png)

:::caption
**Figure 7.1:** CWE-bench v2 leaderboard.
:::
