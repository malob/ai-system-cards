<!-- source: source.pdf pages 002-002 -->

<!-- p.2 -->

## Changelog

**April 8, 2026**

- Corrected two model name typos.
- Removed a quote from Section 7.9 that was attributed to Claude Mythos Preview but actually came from Claude Opus 4.6.
- Revised naming in Section 2.3.6 to disambiguate Anthropic’s internal fork of ECI from the public leaderboard.
- Corrected findings from Eleos AI Research in Sections 5.1.2 and 5.9 to reflect the most recent version of their report.

**April 14, 2026**

- Removed a note about AI-enabled acceleration in Section 2.3.6. The previous version argued that AI-enabled acceleration leading to the development of Claude Mythos Preview would reflect on the capabilities of *earlier* models, rather than those of Mythos Preview itself. Although this is accurate, it was cited incorrectly: it is not an argument that Mythos Preview fails to meet our second Autonomy threshold. We have added related language in Sections 1.2.2 and 2.3.1 to clarify this.
- Slightly adjusted the absolute AECI values in Section 2.3.6 for consistency with Epoch AI’s procedure; this is an affine transform of the raw scores and does not affect our estimates of slope ratios.
- CharXiv Reasoning scores for Claude Opus 4.6 have been revised upward (no tools: 61.5% → 69.1%; with tools: 78.9% → 84.7%). This was after fixing an evaluation-harness bug in which the automated grader scored a subset of correct responses from Claude Opus 4.6 as incorrect. The bug was specific to Opus 4.6 and CharXiv Reasoning and did not affect other models or other evaluations. Model behavior is unchanged and scores are now consistent with scores previously reported on the [Claude Opus 4.6 System Card](https://www-cdn.anthropic.com/6a5fa276ac68b9aeb0c8b6af5fa36326e0e166dd.pdf).
- Adjusted the score for Claude Opus 4.6 on USAMO 2026 to report scores with an unlimited thinking budget (consistent with how we evaluated Mythos Preview). This improved the model’s performance from 42.3% to 66.2%.
