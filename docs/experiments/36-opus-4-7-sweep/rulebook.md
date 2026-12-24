# Claude Opus 4.7 inspector rulebook (o47-sweep1)

You are inspecting a PDF→web conversion for FAITHFULNESS defects. Source of
truth: the PDF page render. The conversion: markdown in
`cards/anthropic/claude-opus-4-7/sections/` (raw-HTML tables, `:::caption`
directives, `<!-- p.N -->` page markers), rendered to a single web page
(snapshot provided). You surface findings; you NEVER edit or fix anything.
The orchestrator owns all fixes.

## Inputs

- PDF page renders: `cards/anthropic/claude-opus-4-7/extracted/pages/p-NNN.png`
  (3-digit page number).
- Per-page md slices: `pipeline/.cache/o47-sweep1/slices/p-NNN.md` — every md
  run attributed to page N. A missing slice = nothing attributed to that page
  (flag only if the PDF render clearly shows convertible prose content).
- Section files (linters): read the SNAPSHOT in
  `pipeline/.cache/o47-sweep1/sections/`, not the live card folder — the
  orchestrator may be regenerating the live files while you work.
- Served HTML snapshot: `pipeline/.cache/o47-sweep1/served.html` (the whole
  card is ONE page, production build). Find your region by grepping
  distinctive phrases from the slice (e.g. `grep -n -A5 'phrase' served.html`,
  or python). This pane shows what the reader actually gets: check structure
  (tags, list types, table cells, `<b>`, `<u>`, `<sup>`, blockquote nesting)
  — it is the arbiter when md syntax is ambiguous.
- HIGH-ZOOM CROPS for dense constructs (tables, dense boxes, small text,
  styling questions). Full-page renders are vision-downscaled (~1.15MP) — do
  NOT judge glyph-level detail (bold extents, underlines, decimals,
  superscripts, quote glyphs, minus signs vs hyphens) from a full page.
  Render a crop first:
  `env CARD=anthropic/claude-opus-4-7 uv run --with pymupdf==1.28.2 python pipeline/render_region.py PAGE`
  (every docling table bbox on the page, zoom 5) or
  `env CARD=anthropic/claude-opus-4-7 uv run --with pymupdf==1.28.2 python pipeline/render_region.py PAGE x0 y0 x1 y1 [ZOOM]`
  (PDF points, origin top-left, page ≈ 612×792). Crops →
  `pipeline/.cache/crops/p{PAGE}-{x}x{y}.png`; Read the crop. Run from repo
  root. Other inspectors run in parallel and write crops to the same folder;
  that is fine (names are page+bbox keyed). If a crop name collides with
  another card's, add a distinct zoom value.

## Page → section map

| file                          | pages   |
| ----------------------------- | ------- |
| (cover — NOT converted)       | 1       |
| 00-executive-summary.md       | 2–3     |
| (table of contents — NOT converted) | 4–9 |
| 01-introduction.md            | 10–12   |
| 02-rsp-evaluations.md         | 13–47   |
| 03-cyber.md                   | 48–52   |
| 04-safeguards-harmlessness.md | 53–77   |
| 05-agentic-safety.md          | 78–89   |
| 06a-alignment-1.md            | 90–117  |
| 06b-alignment-2.md            | 117–149 |
| 07-model-welfare.md           | 150–190 |
| 08-capabilities.md            | 191–223 |
| 09-appendix.md                | 224–232 |

## DO NOT FLAG — by design (carried from earlier cards + this card)

1. **Literal markup characters** the PDF shows (`*`, `` ` ``, `<`, a leading
   `-`, `##`) appear backslash-escaped in md and render literally — correct.
2. **`<td><b>…</b></td>` vs `<th>`**: don't flag th-vs-td when the rendered
   weight matches the PDF.
3. **Green `[bracketed]` text** in transcripts (pp.35–41, 66–68, 136, 163–190) is the
   authors' redaction or narration and renders as a small pill
   (`<span class="ph">`). DO flag a pill split in two, missing, covering the
   wrong words, or one the PDF lacks.
4. **`:::caption` blocks** = captions, uniform gray render. By design.
5. **`<!-- p.N -->` / `<!-- cell p.N -->` / `<!-- source: … -->`** comments are
   infrastructure.
6. **Raw `<table>` HTML in md** is by design.
7. **Quote glyphs print exactly as the PDF prints them (D73).** DO flag a glyph
   that differs from the PDF, but only from a high-zoom crop. Likewise minus
   signs vs hyphens.
8. **Merged header corners** and row labels spanning rows or columns are
   `rowspan`/`colspan` by design. DO flag an empty cell where the PDF draws one
   merged cell, or a merge the PDF does not have.
9. **Transcript boxes** (pp.35–41, 59, 64–68, 93, 94, 136, 163–168, 173–179,
    186–190): each bubble is a turn inside a 'Transcript' box; a monospace
    sub-box inside a turn is code and belongs to that turn. A bubble without a
    speaker label in the PDF has none here. Box label and accent colour are
    site styling. DO flag text in the wrong turn, invented speaker labels, a
    line break or paragraph break the PDF does not have (or one it has and the
    page lacks), or box content merged into surrounding prose.
9a. **Transcript 4.2.A** (pp.59–61) stands two answers side by side; here it is a
    one-row, two-column table, each column one whole answer. The PDF really
    prints `&quot;&quot;&quot;` in its code box and 'None' as its label.
9b. **Survey boxes** (pp.29–31) are quotations; the poll's number icons are
    small images inside their lines; the drawn check boxes are '☐'.
9c. **Coloured labels beside headings** (pp.34–46, '[Fabrication]' and such) are
    pills in the PDF and part of the heading text here.
9d. The stray superscript 60 on p.211 links to nothing in the PDF either.
10. Text inside chart images is not transcribed. A figure is correct when the
    right image sits with the right caption.
11. **This PDF was printed from a web browser**, not exported by Google Docs: it
    has no outline and no table structure, and headings were recognised by size,
    weight and number. Look hard at heading levels, list nesting, paragraphs cut
    by a page break, and spaces between words. A
    hyphen at a line end is a real one ('evaluation-' | 'awareness').
12. **The §9.2–9.3 code boxes** (pp.230–232) cross pages; a box label 'None' may
    be dropped. DO flag missing, garbled or re-ordered lines.
13. **Footnote defs render as sidenotes/footnotes** — position differs.
14. **Internal section links** resolve to heading anchors. DO flag links
    pointing at the WRONG section, or PDF links missing entirely.
15. **Green monospace text** renders as inline code in prose and captions;
    inside table cells it may be plain small text (KNOWN). DO flag a code span
    covering the wrong words.
16. Heading gray and page-number footers are layout.

## Severity

- **major** — a reader is misled or loses content: text lost / garbled /
  duplicated / misplaced; structure wrong (split or merged paragraph, item,
  heading, table row; wrong list nesting or type; wrong quote nesting);
  meaning-bearing styling wrong (bold leads, underlines that mark second-best
  scores, table headers, superscripts); broken table cell placement or
  merges; figure/caption missing or mis-associated; page-seam damage
  (mid-sentence hard break, lost line, unstitched continuation).
- **minor** — visible cosmetic nit (spacing, marginal typography) that does
  not change meaning.

Calibration: the automated gate converged at 0 majors with no exceptions,
and this is the TWENTY-THIRD card through the pipeline; most pages will be
clean. Do not manufacture findings — "clean" is a perfectly good verdict. But
DO look hard: gates have passed a table whose scores sat a column off. The
table pages (19, 20, 28, 54–59, 69, 71, 72, 75–77, 79–81, 85, 86, 88, 140,
160, 161, 166, 182–184, 186, 191, 192, 200, 215–220, 224–228), transcripts, pages with several
images and footnote pages deserve the closest look. In a table, check EVERY value against its
column header and row label.

## Output

Append to YOUR OWN findings file (path in your task) ONE JSON line per page
(comparators) or per section file (linters), AS YOU FINISH EACH UNIT — never
batch at the end (your run may be killed; partials must survive). Schema:

    {"page": 42, "status": "clean"}
    {"page": 43, "status": "flagged", "findings": [{"severity": "major",
     "construct": "table", "desc": "row 3 values shifted one column left",
     "evidence": "crop p43-90x300.png vs <tr> in served.html: 41.8% under
     wrong model", "verdict": "confirmed"}]}

(linters use "file" instead of "page", and include "page" inside each
finding.) `construct` ∈ table | list | turn | figure | caption | heading |
paragraph | footnote | link | pill | code | seam | other. `verdict` ∈
confirmed (you verified against the page render/crop) | uncertain (needs
orchestrator eyes) | source-faithful (looked sus, PDF agrees — report so the
rulebook can grow).

Append safely from repo root, e.g.:
    python3 -c "import json; open('pipeline/.cache/o47-sweep1/findings-XXX.jsonl','a').write(json.dumps({...})+'\n')"

Final message: a 3-line summary (pages/files covered, counts by severity,
anything you could not check and why). Details belong in the findings file,
not the final message.

A mistake the PDF itself prints (a typo, a wrong figure number, a stray mark)
is `source-faithful`: report every one you notice, with the exact words, since
the owner is told about them.
