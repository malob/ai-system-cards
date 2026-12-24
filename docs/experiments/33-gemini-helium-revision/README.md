# Experiment 33 — Gemini Helium's December 23 edition (2026-12-23)

**Question:** Google replaced the PDF five days after release, and the new one
is a Google Docs export where the first was a browser's print (D86). What
changed, and does the card convert the ordinary way now?

**Method:** `compare_editions.py` compares two editions character by character
(text, weight, slant, size, colour, line position), link by link and image by
image. The card was then re-onboarded under D66 with gemini-4-neon's settings,
and the old and new sections compared word by word. Each page's characters were
compared in order with the PDF, and every changed page and all tables were read
against the PDF in the browser.

**Result:** text changes on p.2 (contents leaders) and p.78 only; one image, on
p.79; no type style changes; a few lines on pp.18, 22, 37 and 74 wrap
differently; three link changes (p.37's address without its slash, a link to a
section the PDF does not define on p.72, two new ones on p.78). Two converter
gaps showed, both fixed (D90). The first conversion from geometry alone and
this one from the PDF's own tags agree on every heading, paragraph and list,
which is independent evidence for D86's path.
