# Experiment 31 — Claude Sonnet 5.5 inspection sweep (2026-12-23)

**Question:** what does inspection find on an ordinary Anthropic card once the gate is clean?

**Method:** as experiment 30. A snapshot of the gated conversion
(`pipeline/.cache/s55-sweep1/`); four page comparators over all 142 content pages (A–D)
and one linter over the ten section files (E), against `rulebook.md`; findings in
`findings-round1/`. The layout audit at three widths (`dom-audit.json`). Browser shots of
all 24 tables and boxes, read by the orchestrator, who also compared the 17 tables value
by value with PDF crops before the sweep.

**Result:** 141 of 142 pages clean, no wrong, missing or invented words or numbers. One
major, found by two inspectors: the p.90 chart is shown whole although the PDF crops it, so
its third panel appeared again from p.91. Fixed with two reviewed skips (D88). The
prose-in-a-box, narration and wrapped-pill classes (D88) were fixed before the sweep, from
reading the generated transcripts.

Kept as printed: a bold full stop (p.118), two blocklist entries that wrap (p.146), and
three upright curly quotes the PDF sets in an italic font (p.30).

There was no second round: the fix removes two images and changes no text.

`propose_inventory.py` drafts `source-inventory.json` for a new card and lists duplicate
and cropped images for review.
