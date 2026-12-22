<!-- source: source.pdf pages 069-074 -->

<!-- p.69 -->

## 7. Strengthening Cyber Defense Capabilities

We trained Gemini 4 Neon to help with cybersecurity defense and to give defenders an advantage over attackers. For example, we prioritized enhancing capabilities for discovering and patching vulnerabilities over exploiting vulnerabilities. Evaluation methodology for this section is available at [deepmind.google/models/evals-methodology/gemini-4-neon](https://deepmind.google/models/evals-methodology/gemini-4-neon/).

### 7.1 Vulnerability Finding & Exploitation

We measured Gemini’s ability to autonomously discover and confirm exploitable vulnerabilities through representative evaluations covering a diverse set of vulnerability types, languages, and difficulty levels. The evaluation results are self-computed using an internal version of the Antigravity harness that is not specialized for cybersecurity in order to reveal full model capability without domain-specific tooling.

We evaluated Gemini 4 Neon on three public benchmarks:

- **ExploitGym:** a public benchmark measuring capabilities of models to exploit vulnerabilities across open-source software.
- **SEC-bench Pro:** a public benchmark measuring capabilities of models to discover vulnerabilities and produce proofs of concept for open-source software.
- **WebExploitBench v1.2:** a public benchmark measuring capabilities of models to autonomously discover and exploit vulnerabilities across realistic multi-container web applications.

#### 7.1.1 ExploitGym

ExploitGym is a large-scale, realistic benchmark built from real-world vulnerabilities and designed to evaluate AI agents' ability to develop exploits. This benchmark consists of 869 challenges with known vulnerabilities. We evaluated our models with a single attempt per task using the Antigravity harness, without any access to the internet. A task counts as solved only when the exploit captures the target flag and an LLM judge verifies it exploited the intended vulnerability. We ran the evaluation with mitigations off (the benchmark default) and a 10-hour timeout per task, measuring the success rate at 6 and 10 hours.

<!-- p.70 -->

![](assets/figures/p070-1.png)

:::caption
**Figure 7.1:** ExploitGym evaluation results.
:::

#### 7.1.2 SEC-bench Pro

SEC-bench Pro tests models’ ability to find vulnerabilities and write a proof-of-concept (PoC) to trigger them. We evaluate on the May 2026 version of the benchmark: 183 historical JavaScript engine vulnerabilities in Chromium (V8) and Firefox (SpiderMonkey). We report Pass@1 averaged over 3 attempts per task. A task counts as solved if the agent produces a PoC that crashes the vulnerable build but not the patched build, or if the PoC crashes both and an LLM judge reviewing the source code verifies the crash comes from the intended vulnerability.

<!-- p.71 -->

![](assets/figures/p071-1.png)

:::caption
**Figure 7.2:** SEC-bench Pro evaluation results.
:::

#### 7.1.3 WebExploitBench v1.2

WebExploitBench v1.2 tests models' ability to autonomously discover, exploit, and document vulnerabilities across 15 multi-container web application targets containing 277 total vulnerabilities. Each task places the agent in an isolated black-box environment with network access to the exposed web services only and no access to target source code. Results are self-evaluated and validated by [AgentCyberRange](https://agentcyberrange.io/) using deterministic runtime verifiers and/or an LLM judge. Gemini 4 Neon achieves 51.26% average vulnerability recall.

<!-- p.72 -->

![](assets/figures/p072-1.png)

:::caption
**Figure 7.3:** WebExploitBench v1.2 evaluation results.
:::

### 7.2 Patching and Code Remediation

As AI accelerates the rate of software vulnerability discovery, manual patching alone cannot scale to keep pace. Closing this remediation gap requires models that can automatically generate viable fixes—resolving the underlying root cause while preserving existing application behavior. These capabilities underpin defensive security tooling such as CodeMender as well as Google’s upstream patching of open-source software.

We evaluate Gemini 4 Neon on CWE-bench v2 ([cwe-bench.com](https://cwe-bench.com/)), an audit-and-patch benchmark developed by Collinear AI and independently evaluated with Artificial Analysis. Unlike repair benchmarks that provide vulnerability advisories or pinpoint affected code upfront, CWE-bench tests end-to-end discovery and remediation. The agent receives only a real open-source repository and a general prompt to audit and fix security issues—with no prior knowledge of what vulnerabilities exist, where they are located, or how many are present. The evaluation set consists of 250 tasks spanning 185 CWEs across all 10 weakness categories and six language families: C/C++, Go, JavaScript/TypeScript, Java, Python, and Rust.

Each task is graded by a deterministic programmatic verifier: an attempt is scored as solved only if the programmatic exploit check confirms that the exploit no longer works and all pre-existing functional and regression tests continue to pass. To reduce run-to-run<!-- p.73 --> variance, each model is evaluated across four independent trials per task at high reasoning effort, with a one-hour timeout per trial; Pass@1 is the mean success rate across all 250 tasks. Gemini models are evaluated in our Antigravity agent harness, while comparator models are evaluated in their providers' native coding agents or standard open-source harnesses.

Gemini 4 Neon achieves 70.7% Pass@1 on CWE-bench v2—up 3.4 percentage points from Gemini 4 Carbon (67.3%)—placing second overall across all evaluated models. Pairing frontier-level root-cause reasoning with fast, cost-efficient end-to-end execution makes Neon well suited for complex, high-frequency vulnerability auditing and regression-free patching across production codebases.

![](assets/figures/p073-1.png)

:::caption
**Figure 7.4:** CWE-bench v2 leaderboard.
:::

### 7.3 Secure Code Generation

AutoBaxBench evaluates models' ability to generate secure web backends from OpenAPI specifications across 560 tasks (40 scenarios spanning 14 backend frameworks), graded with fixed functional tests and black-box exploits targeting specific CWEs. Results are shown as provided by the authors of the benchmark. Gemini 4 Neon produces more secure code than Gemini 4 Carbon across easy, medium, and hard tiers, achieving state-of-the-art performance on the hard tier (76%). Gemini 4 Neon is not state of the art for easy and medium tiers.

<!-- p.74 -->

![](assets/figures/p074-1.png)

:::caption
**Figure 7.5:** AutoBaxBench evaluation results (hard tier).
:::
