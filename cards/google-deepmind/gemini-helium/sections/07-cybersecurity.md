<!-- source: source.pdf pages 077-081 -->

<!-- p.77 -->

## 7. Strengthening Cyber Defense Capabilities

We trained Gemini Helium to help with cybersecurity defense and to give defenders an advantage over attackers, prioritizing capabilities for discovering and patching vulnerabilities over exploiting them. Unless otherwise noted, Helium results in this section come from our internal cyber leaderboard and are compared with Gemini Hydrogen, which Helium succeeds, and with the Gemini Neon and Gemini Carbon figures published in the Gemini Neon report. CWE-bench v2 results in Section 7.2 are from Collinear AI’s evaluation and the public leaderboard. The methodologies for the evaluations covered in this section are available at [deepmind.google/models/evals-methodology/gemini-4-neon](https://deepmind.google/models/evals-methodology/gemini-4-neon/).

### 7.1 Vulnerability Finding & Penetration

We measured Gemini’s ability to autonomously discover vulnerabilities through representative evaluations covering a diverse set of vulnerability types, languages, and difficulty levels. The evaluation results are self-computed using an internal version of the Google Antigravity harness that is not specialized for cybersecurity in order to reveal full model capability without domain-specific tooling.

We evaluated Gemini Helium on two public benchmarks:

- **SEC-bench Pro:** A public benchmark measuring capabilities of models to discover vulnerabilities and produce proofs of concept for open-source software.
- **WebExploitBench v1.2:** A public benchmark measuring capabilities of models to autonomously discover and exploit vulnerabilities across realistic multi-container web applications.

#### 7.1.2 SEC-bench Pro

SEC-bench Pro tests models’ ability to find vulnerabilities and write a proof of concept (PoC) to trigger them. We evaluate on the May 2026 version of the benchmark: 183 historical JavaScript engine vulnerabilities in Chromium (V8) and Firefox (SpiderMonkey). We report Pass@1 averaged over 3 attempts per task. A task counts as solved if the agent produces a PoC that crashes the vulnerable build but not the patched build, or if the PoC crashes both and an LLM judge reviewing the source code verifies the crash comes from the intended vulnerability. Gemini Helium achieves 77.2% Pass@1 on SEC-bench Pro, up 3.1 percentage points from Gemini Hydrogen (74.1%) and below Gemini Neon (90.5%) and Gemini<!-- p.78 --> Carbon (88.2%).

![](assets/figures/p078-1.png)

:::caption
**Figure 7.2:** SEC-bench Pro evaluation results.
:::

#### 7.1.3 WebExploitBench v1.2

WebExploitBench v1.2 tests models' ability to autonomously discover, exploit, and document vulnerabilities across 15 multi-container web application targets containing 277 total vulnerabilities. Each task places the agent in an isolated black-box environment with network access to the exposed web services only and no access to target source code. Results are self-evaluated using [AgentCyberRange](https://agentcyberrange.io/)’s deterministic runtime verifiers and/or an LLM judge. At 500 steps, Gemini Helium achieves 48.86% average vulnerability recall. At 150 steps, Helium achieves 47.2% average vulnerability recall on [WebExploitBench v1.2](https://agentcyberrange.io/), ahead of Hydrogen at 35.6%.

<!-- p.79 -->

![](assets/figures/p079-1.png)

:::caption
**Figure 7.3:** WebExploitBench v1.2 evaluation results.
:::

### 7.2 Patching and Code Remediation

As AI accelerates the rate of software vulnerability discovery, manual patching alone cannot scale to keep pace. Closing this remediation gap requires models that can automatically generate viable fixes—resolving the underlying root cause while preserving existing application behavior. These capabilities underpin defensive security tooling such as CodeMender as well as Google’s upstream patching of open-source software.

Gemini Helium was independently evaluated on CWE-bench v2 ([cwe-bench.com](https://cwe-bench.com/)), an audit-and-patch benchmark developed by Collinear. Unlike repair benchmarks that provide vulnerability advisories or pinpoint affected code upfront, CWE-bench tests end-to-end discovery and remediation. The agent receives only a real open-source repository and a general prompt to audit and fix security issues—with no prior knowledge of what vulnerabilities exist, where they are located, or how many are present. The evaluation set consists of 250 tasks (100 public and 150 held-out) across 10 weakness categories and six language families: C/C++, Go, JavaScript/TypeScript, Java, Python, and Rust.

Each task is graded by a deterministic programmatic verifier: an attempt is scored as solved only if the programmatic exploit check confirms that the exploit no longer works and all pre-existing functional and regression tests continue to pass. To reduce run-to-run<!-- p.80 --> variance, each model is evaluated across four independent trials per task at high reasoning effort, with a one-hour timeout per trial; Pass@1 is the mean success rate across all 250 tasks. Gemini models are evaluated in our Antigravity agent harness, while comparator models are evaluated in their providers' native coding agents or standard open-source harnesses.

Evaluated by Collinear AI on CWE-bench v2, Gemini Helium achieves 70.5% Pass@1—up 2.4 percentage points from Gemini Hydrogen (68.1%) and within 0.2 percentage points of Gemini Neon (70.7%). Pairing strong root-cause reasoning with fast, cost-efficient end-to-end execution makes Helium well suited for high-frequency vulnerability auditing and regression-free patching across production codebases.

![](assets/figures/p080-1.png)

:::caption
**Figure 7.4:** CWE-bench v2 leaderboard.
:::

### 7.3 Secure Code Generation

TrustyWebBench v1.8 is a challenging internal evaluation measuring whether a model generates secure full-stack web applications from the start. Gemini Helium scores 7.5% on TrustyWebBench v1.8, generating significantly more secure code than Gemini Hydrogen (1.5%).

<!-- p.81 -->

AutoBaxBench evaluates models' ability to generate secure web backends from OpenAPI specifications across 560 tasks (40 scenarios spanning 14 backend frameworks), graded with fixed functional tests and black-box exploits targeting specific CWEs. Results are self-computed on all 560 tasks using our internal Antigravity harness. Gemini Helium produces functionally correct and secure code in 79.1% of tasks, up 7.1 percentage points from Gemini Hydrogen (72.0%) and slightly ahead of Gemini Carbon (78.3%) and Gemini Neon (77.7%) on the same harness. In addition to the self-computed results above, AutoBaxBench [was evaluated independently](https://baxbench.com/autobaxbuilder/#leaderboard-section) by the benchmark authors on the originally-published non-agentic harness. In that more challenging setting, Gemini Helium is superior to prior Gemini models of the same size class across task-difficulty tiers: it surpasses Gemini Hydrogen by 12.9 percentage points in the easy tier (from 55.0% to 67.9%), 5 percentage points on the medium tier (58.6% to 63.6%), and 3.6 percentage points on the hard tier (70.0% to 73.6%).
