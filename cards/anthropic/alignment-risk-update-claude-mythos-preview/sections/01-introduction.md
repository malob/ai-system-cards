<!-- source: source.pdf pages 005-005 -->

<!-- p.5 -->

## 1 Introduction

This risk report examines whether Claude Mythos Preview poses a significant risk of autonomous actions that contribute significantly to later significantly harmful outcomes. Our core findings are:

1. Mythos Preview appears to be the best-aligned model that we have released to date. However, like Claude Opus 4.6, Mythos Preview can sometimes employ concerning actions to work around obstacles to task success.
2. Mythos Preview is significantly more capable, and is used more autonomously and agentically, than any prior model. In particular it is very capable at software engineering and cybersecurity tasks, which makes it more capable at working around restrictions.
3. Our monitoring and alignment assessment have improved since Claude Opus 4.6 was released.
4. During the development of Mythos Preview, we identified errors in our training, monitoring, evaluation, and security processes. We do not believe these errors pose significant safety risks for a model at this capability level, but they reflect a standard of rigor that would be insufficient for more capable future models.

We determine that the overall risk is very low, but higher than for previous models. We believe that we will need to accelerate our progress on risk mitigations if we are to keep risks low. For at least the alignment failure modes we have identified in Mythos Preview, we believe there is an achievable path to significant improvement.

This report is part of our implementation of [version 3 of our Responsible Scaling Policy](https://anthropic.com/responsible-scaling-policy/rsp-v3-0).

Some text has been redacted in this public version of the report, either because we expect the unredacted text reveals information that would increase misuse-related risk, or because it would reveal commercially sensitive or proprietary information to a degree not justified by any commensurate public benefit. Redacted text has been made available to Anthropic’s internal Stress-Testing Team—alongside technical employees of Anthropic more broadly—and will be made available to some external reviewers. All such reviewers, internal and external, will be asked to comment on the appropriateness of the redactions.
