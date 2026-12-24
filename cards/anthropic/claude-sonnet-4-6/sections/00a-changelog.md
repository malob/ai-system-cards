<!-- source: source.pdf pages 002-002 -->

<!-- p.2 -->

## Changelog

**March 6, 2026**

- Sonnet 4.6’s BrowseComp scores updated due to running an improved cheating detection pipeline. Read more at our blog post [here](https://anthropic.com/engineering/eval-awareness-browsecomp).
    - Section 2.20.1.1 and fig. 2.20.1.1.A: Updated highest single-agent BrowseComp score (74.72% -> 74.01%). Improved pipeline flagged 9 additional instances of unintended solutions to the problems that our original pipeline had missed. Instead of re-running the evaluation, we marked those 9 solutions as incorrect. Only the best-scoring single-agent config was re-verified.
    - Section 2.20.1.3: Updated multi-agent BrowseComp (82.62% -> 82.07%). Improved pipeline flagged 11 instances of unintended solutions to the problems. After updating the blacklist and re-running the problems with the leaks removed, 5/11 problems remained correct.
- Formatting fix: moved “1.1.1 Training data and process” to the correct location.
