<!-- source: source.pdf pages 002-002 -->

<!-- p.2 -->

## Changelog

**February 6, 2026**

- Updated all instances of “OSWorld” to specify “OSWorld-Verified”.
- Changed “model card” -> “system card” on p.13.
- Standardized footnote capitalization.

**February 10, 2026**

- Added hyperlinks to point to our Sabotage Risk Report for Claude Opus 4.6, published Feb. 10.
- Fixed reported score in section 2.19.2 for MMMU-Pro (“70.7%” -> “70.6%”).
- Updated language in section 1.2.3 to accurately mirror the language of our commitment in the Opus 4.5 model card (“all future models exceeding Opus 4.5’s capabilities” -> “all future frontier models exceeding Opus 4.5’s capabilities”).

**February 17, 2026**

- Updated reported score for Opus 4.6 in section 2.21.2 for HLE with tools (53.1% -> 53.0%). The update was caused by running an improved cheating detection pipeline which flagged 3 additional instances of cheating that our original pipeline had missed.

**March 6, 2026**

- Opus 4.6’s BrowseComp scores updated due to running an improved cheating detection pipeline. Read more at our blog post [here](https://anthropic.com/engineering/eval-awareness-browsecomp).
    - Fig. 2.21.1.A and fig. 2.21.1.1.A: Updated highest single-agent BrowseComp score (83.97% -> 83.73%). Improved pipeline flagged 3 additional instances of unintended solutions to the problems that our original pipeline had missed. Instead of re-running the evaluation, we marked those 3 solutions as incorrect. Only the best-scoring single-agent config was re-verified.
    - Section 2.21.1.2: Updated multi-agent BrowseComp (86.81% -> 86.57%). Improved pipeline flagged 11 instances of unintended solutions to the problems. After updating the blacklist and re-running the problems with the leaks removed, 8/11 problems remained correct.
