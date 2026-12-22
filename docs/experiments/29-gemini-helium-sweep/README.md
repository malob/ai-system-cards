# Experiment 29 — Gemini Helium inspection sweep (2026-12-22)

**Question:** without an outline, structure tags or the spaces between runs,
does a browser's print of a Google Doc still convert faithfully?

**Method:** as experiments 27 and 28: a snapshot of the gated conversion
(`pipeline/.cache/ghe-sweep1/`), three page comparators (pp.3–29, 30–55,
56–81) and one linter on `rulebook.md`, which sent them first to word spacing,
paragraph and list boundaries, and type styles, the things now inferred rather
than read. Also the layout audit at three widths and browser shots of all six
tables and boxes against the page renders. Because the export path is new, the
orchestrator also scrolled the whole rendered page (83 screens at 1340px, D69).

**Result:** 79 pages, no defects. Every page's words were compared by script as
well as read: with the PDF's own characters throughout, and on pp.56–81 also
with an OCR of the renders. None were run together or split. What they noted matches the PDF (D86).

**Conclusion:** geometry is enough for this template. The table defects
appeared, and were fixed, before the sweep, by reading each table against the
page: a cut row left in two, a header row set as data, a wrap turned into a
break, and two definition boxes printed as plain paragraphs. The gates saw none
of them.
