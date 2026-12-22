# Risk-document batch inspector rulebook (risk-sweep1)

You are inspecting a PDF→web conversion for FAITHFULNESS defects. Source of
truth: the PDF page render. Five Anthropic risk documents, all Google Docs
exports in the template the archive already publishes (D79). Each converts to
markdown in `cards/anthropic/<slug>/sections/` (raw-HTML tables, `:::caption`
directives, `<!-- p.N -->` page markers), rendered to one web page per
document. You surface findings; you NEVER edit or fix anything. The
orchestrator owns all fixes.

## Inputs (per card; your task names your card(s) and pages)

- PDF page renders: `cards/anthropic/<slug>/extracted/pages/p-NNN.png`
  (3-digit page number).
- Per-page md slices: `pipeline/.cache/risk-sweep1/<slug>/slices/p-NNN.md` —
  every md run attributed to page N. A missing slice = nothing attributed to
  that page (flag only if the PDF render clearly shows convertible prose).
- Section files (linters): the SNAPSHOT in
  `pipeline/.cache/risk-sweep1/<slug>/sections/`, never the live card folder.
- Served HTML snapshot: `pipeline/.cache/risk-sweep1/<slug>/served.html` (the
  whole document is ONE page, production build). Find your region by grepping
  distinctive phrases from the slice. It shows what the reader actually gets:
  check structure (tags, list types, table cells, `<b>`, `<u>`, `<sup>`,
  blockquote nesting, chip spans) — it is the arbiter when md syntax is
  ambiguous.
- HIGH-ZOOM CROPS for dense constructs. Full-page renders are vision-
  downscaled — do NOT judge glyph-level detail (bold extents, underlines,
  decimals, superscripts, quote glyphs, minus signs) from a full page. Render
  a crop first, from repo root:
  `env CARD=anthropic/<slug> uv run --with pymupdf python pipeline/render_region.py PAGE`
  (every docling table bbox on the page, zoom 5) or
  `env CARD=anthropic/<slug> uv run --with pymupdf python pipeline/render_region.py PAGE x0 y0 x1 y1 [ZOOM]`
  (PDF points, origin top-left, page ≈ 612×792). Crops land in
  `pipeline/.cache/crops/`; other inspectors share the folder — if a name
  could collide with another card's page, pass a distinct zoom value.

## Page → section map

| card (slug)                                   | file                                | pages   |
| --------------------------------------------- | ----------------------------------- | ------- |
| alignment-risk-update-2026-12 (81pp)          | 01-introduction.md                  | 3–6     |
|                                               | 02-updated-risk-assessment.md       | 7–13    |
|                                               | 03-limitations-counterarguments.md  | 14–16   |
|                                               | 04-looking-forward.md               | 17–18   |
|                                               | 05a-supporting-evidence-1.md        | 19–58   |
|                                               | 05b-supporting-evidence-2.md        | 59–65   |
|                                               | 06-appendix.md                      | 66–81   |
| aird-risk-update-2026-12 (49pp)               | 01-introduction.md                  | 3–4     |
|                                               | 02-crossed-threshold.md             | 5–16    |
|                                               | 03-risk-assessment-mitigations.md   | 17–23   |
|                                               | 04-frontier-safety-roadmap.md       | 24–29   |
|                                               | 05-industry-recommendations.md      | 30–32   |
|                                               | 06-appendix.md                      | 33–49   |
| alignment-risk-update-claude-mythos-preview   | 01-introduction.md … 11-appendix.md | 4–59    |
| sabotage-risk-report-claude-opus-4-6          | 01-introduction.md … 08-appendix.md | 4–53    |
| risk-report-2026-02 (106pp, July 8 revision)  | 00-changelog.md                     | 2       |
|                                               | 01-introduction.md                  | 7–13    |
|                                               | 02a-autonomy-sabotage-1.md          | 14–50   |
|                                               | 02b-autonomy-sabotage-2.md          | 51–58   |
|                                               | 03-automated-rd.md                  | 59–64   |
|                                               | 04-chem-bio-non-novel.md            | 64–80   |
|                                               | 05-chem-bio-novel.md                | 81–87   |
|                                               | 06-cross-cutting.md                 | 88–93   |
|                                               | 07-appendices.md                    | 93–106  |

Covers and tables of contents are NOT converted (pp.1–2 of the December
updates, pp.1–3 of Mythos and Sabotage, pp.1 and 3–6 of the February report).
The section file headers (`<!-- source: … pages A-B -->`) give exact ranges.

## DO NOT FLAG — adjudicated, by design

1. **Literal markup characters** the PDF shows (`*`, `` ` ``, `<`, a leading
   `-`) appear backslash-escaped in md and render literally — correct.
2. **`<td><b>…</b></td>` vs `<th>`**: bold cells where the PDF has bold row
   labels are visually identical; don't flag th-vs-td when the rendered
   weight matches the PDF.
3. **Smart chips** (Google Docs dropdown chips — 'Moderate', 'Weak', 'Strong
   Mitigating Factor', 'High Frequency', 'ASL-3', 'Confidence: High', …)
   render as coloured pills: `:chip[Label]` in prose,
   `<span class="chip chip-COLOR">Label</span>` in tables. The PDF's small
   dropdown arrow (▾) is not reproduced, and pill colours come from a per-card
   palette that approximates the PDF's — by design. DO flag a chip that is
   missing, has the wrong label, sits in the wrong place in its line or
   cell, or renders as plain text.
4. **`:::caption` blocks** = figure/table captions, uniform styling.
5. **`<!-- p.N -->` / `<!-- source: … -->`** comments are infrastructure.
6. **Raw `<table>` HTML** is by design. Multi-page tables are stitched into
   ONE table; a header row the PDF repeats on a continuation page appears
   ONCE; a row cut by a page break is ONE row with the page marker at the
   seam. Known stitched rows: Mythos Table 6.A pp.45–46 and Table 5.5.2.2.B
   pp.33–34; Sabotage Table 6.A pp.31–32; aird Table 5.A pp.30–31; the
   February report's summary table pp.10–12 (header repeated in the PDF).
7. **Quote glyphs print exactly as the PDF prints them (D73)**; DO flag a
   differing glyph, but only from a high-zoom crop.
8. **Merged cells**: `rowspan`/`colspan` where the PDF draws one merged cell.
   DO flag an empty cell where the PDF draws a merge, or an invented merge.
9. **Quoted excerpts** set in the PDF as an indented run beside a thin grey
   left rule (the system-card excerpts in the February report pp.21–24,
   32–33, 71 and Sabotage pp.12–13; quoted reviews in the December updates)
   render as blockquotes, lists inside them as quoted lists — by design. DO
   flag text that escapes a quote or a quote the PDF does not draw.
10. **`<pre>` boxes**: the Mythos appendix audit prompt (pp.58–59) is a grey
    monospace box with its blank lines and its green '[…]' placeholder pill;
    one box per PDF page.
11. **Footnote defs render as sidenotes/footnotes**; position differs from
    the page bottom by design. A footnote reference inside a HEADING
    (February report p.64 '4 CB²⁴…', p.102 '7.7 [Appendix redacted⁴⁵]')
    renders as a superscript ref in the heading — by design.
    KNOWN, OPEN (don't spend time): Sabotage footnote 1 (pp.10–11) and
    February footnote 26 (pp.65–66) lose their internal paragraph/list
    structure. Report any OTHER footnote defect.
12. **Internal links** resolve to heading anchors instead of page numbers.
    Links to OTHER Anthropic documents (the August Risk Report, system cards)
    stay external links to the publisher's PDFs — cross-document linking is a
    separate project. DO flag links pointing at the wrong section, or PDF
    links missing entirely.
13. **February report p.2 'Change log'** renders as a plain paragraph: the
    PDF sets it in the heading face but never bookmarks it (owner decision
    pending). Don't flag.
14. Section-heading grey and page-number footers are layout; the site draws
    its own heading styles and TOC.
15. Charts and diagrams are raster images; text inside them is not
    transcribed. A figure is correct when the right image sits with the right
    caption.

## Severity

- **major** — a reader is misled or loses content: text lost / garbled /
  duplicated / misplaced; structure wrong (split or merged paragraph, item,
  heading, table row; wrong list nesting or type; wrong quote nesting);
  meaning-bearing styling wrong (bold leads, underlines, table headers,
  superscripts, chips); broken table cell placement or merges;
  figure/caption missing or mis-associated; page-seam damage.
- **minor** — visible cosmetic nit that does not change meaning.

Calibration: every document gates at 0 unsuppressed majors and the template
is the archive's most-converted; most pages will be clean. Do not
manufacture findings — "clean" is a good verdict. But DO look hard: this
layer has found real majors the gates could not see on every card. Tables,
chip-dense pathway sections, quoted excerpts, boxes, page seams and every
footnote-bearing page deserve the closest look; verify footnote defs against
the page bottom.

## Output

Append to YOUR OWN findings file (path in your task) ONE JSON line per page
(comparators) or per section file (linters), AS YOU FINISH EACH UNIT — never
batch at the end. Schema:

    {"card": "risk-report-2026-02", "page": 42, "status": "clean"}
    {"card": "risk-report-2026-02", "page": 43, "status": "flagged",
     "findings": [{"severity": "major", "construct": "table",
     "desc": "row 3 values shifted one column left",
     "evidence": "crop p43-90x300.png vs <tr> in served.html",
     "verdict": "confirmed"}]}

(linters use "file" instead of "page", and include "page" inside each
finding.) `construct` ∈ table | list | turn | figure | caption | heading |
paragraph | footnote | link | chip | code | quote | seam | other. `verdict` ∈
confirmed | uncertain | source-faithful (looked suspicious, the PDF agrees).

Append safely from repo root, e.g.:
    python3 -c "import json; open('pipeline/.cache/risk-sweep1/findings-XXX.jsonl','a').write(json.dumps({...})+'\n')"

Final message: a 3-line summary (units covered, counts by severity, anything
you could not check and why). Details belong in the findings file.
