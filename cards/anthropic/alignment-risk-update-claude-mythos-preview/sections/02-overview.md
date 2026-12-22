<!-- source: source.pdf pages 005-005 -->

<!-- p.5 -->

## 2 Overview

<table><tbody>
<tr><td><b>Threat model</b></td><td>An AI model with access to powerful affordances within an organization could use its affordances to autonomously exploit, manipulate, or tamper with that organization’s systems or decision-making in a way that raises the risk of future significantly harmful outcomes (e.g. by altering the results of AI safety research).</td></tr>
<tr><td><b>Relevant AI model</b></td><td>We focus our analysis on Claude Mythos Preview, our latest, most capable model.</td></tr>
<tr><td><b>Current usage, capabilities and propensities</b></td><td>Claude Mythos Preview is used heavily within Anthropic for coding, data generation, and other agentic use cases. It is available to certain customers in a limited-release research preview, but is not available for general access. We do not believe it has dangerous coherent goals that would raise the risk of our <a href="#31-specific-pathways">priority pathways</a>, nor that its deception capabilities rise to the level of invalidating our evidence. We have observed a willingness to perform misaligned actions in service of completing difficult tasks, and active obfuscation in rare cases with previous versions of the model. However, while undesirable, we do not believe this propensity implies a significantly elevated risk of significantly harmful actions caused by misalignment.</td></tr>
<tr><td><b>Current risk mitigations</b></td><td>Training environment de-risking and monitoring, alignment assessments, internal monitoring and security controls.</td></tr>
<tr><td><b>Looking forward</b></td><td>We hope to improve assessments and mitigations over time to account for increased model subversion capabilities, improve the coverage of internal monitoring, and further reduce the rate of concerning behavior occurring during training.</td></tr>
<tr><td><b>Overall risk assessment</b></td><td>Very low, but higher than for previous models.</td></tr>
</tbody></table>
