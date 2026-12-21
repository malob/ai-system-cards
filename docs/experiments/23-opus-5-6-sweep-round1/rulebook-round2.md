# Opus 5.6 inspector rulebook, round 2 (o56-sweep2)

ROUND 2 = fix verification. Round 1 (experiment 23 README) found these
classes; the orchestrator fixed each. On the fix pages, verify the fixed
construct in full AND inspect the rest of the page as in round 1; on the
seeded sample pages, inspect as in round 1 (they were clean before — a new
finding there is a regression from a shared fix).

- pp.41–42: METR's quote is ONE blockquote holding Figures 2.4.1.A and
  2.4.1.B with their captions; p.188 likewise holds its uncaptioned chart.
- p.81: Table 4.4.3.A's '100%' / '0%' cells are bold; Haiku 5.5's '0.33% (±
  0.46%)' stays underlined, not bold.
- pp.100–101, 102–103, 176–177 (and p.28–29): the paragraph cut by the page
  break is ONE paragraph with the page label inside it ('…(Section 6.6.4).
  p.101 However, UK AISI…'; '…no human will review it. The evaluation
  found…'; '…wasn’t supposed to. For example…'; '…Opus 5.5 in two. In this
  proof of concept…').
- pp.104–107: the review-prompt box and Claude Mythos 5.2's review box are
  one bubble each across their page turns.
- pp.190–191: '3) Sources of evidence' / 'Capabilities tasks' and '4) Scope,
  purpose, and limitations' / 'Disclaimer' are separate bold paragraphs.
- pp.218–219: Table 8.1.A's caption puts each symbol-key line ('* Our own
  runs…', '†', '‡', '§', '¶') on its own line; the cell soft returns of item 19.
- Also changed and worth a look: pp.36–37 Table 2.3.7.A (one stitched row,
  bullets, an intro sentence, a numbered list, two labelled paragraphs),
  p.39 '(a) … best public models* …' bold with a literal asterisk, p.80
  minus signs, p.114 box code block, p.116 `` Bun.$`ln …` `` code span, p.175
  '“[n]ot', p.164 boxes.

You are inspecting a PDF→web conversion for FAITHFULNESS defects. Source of
truth: the PDF page render. The conversion: markdown in
`cards/anthropic/claude-opus-5-6/sections/` (raw-HTML tables, `:::caption`
directives, `<!-- p.N -->` page markers), rendered to a single web page
(snapshot provided). You surface findings; you NEVER edit or fix anything.
The orchestrator owns all fixes.

## Inputs

- PDF page renders: `cards/anthropic/claude-opus-5-6/extracted/pages/p-NNN.png`
  (3-digit page number).
- Per-page md slices: `pipeline/.cache/o56-sweep2/slices/p-NNN.md` — every md
  run attributed to page N. A missing slice = nothing attributed to that page
  (flag only if the PDF render clearly shows convertible prose content).
- Section files (linters): read the SNAPSHOT in
  `pipeline/.cache/o56-sweep2/sections/`, not the live card folder — the
  orchestrator may be regenerating the live files while you work.
- Served HTML snapshot: `pipeline/.cache/o56-sweep2/served.html` (the whole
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
  `env CARD=anthropic/claude-opus-5-6 uv run --with pymupdf python pipeline/render_region.py PAGE`
  (every docling table bbox on the page, zoom 5) or
  `env CARD=anthropic/claude-opus-5-6 uv run --with pymupdf python pipeline/render_region.py PAGE x0 y0 x1 y1 [ZOOM]`
  (PDF points, origin top-left, page ≈ 612×792). Crops →
  `pipeline/.cache/crops/p{PAGE}-{x}x{y}.png`; Read the crop. Run from repo
  root. Other inspectors run in parallel and write crops to the same folder;
  that is fine (names are page+bbox keyed). If a crop name collides with
  another card's, add a distinct zoom value.

## Page → section map

| file                          | pages   |
| ----------------------------- | ------- |
| (cover — NOT converted)       | 1       |
| 00-executive-summary.md       | 2–4     |
| (table of contents — NOT converted) | 5–10 |
| 01-introduction.md            | 11–14   |
| 02-rsp-evaluations.md         | 15–46   |
| 03-cyber.md                   | 47–62   |
| 04-safeguards-harmlessness.md | 63–82   |
| 05-agentic-safety.md          | 83–97   |
| 06a-alignment-1.md            | 98–134  |
| 06b-alignment-2.md            | 135–161 |
| 06c-alignment-3.md            | 162–192 |
| 07-model-welfare.md           | 193–217 |
| 08a-capabilities-1.md         | 218–236 |
| 08b-capabilities-2.md         | 237–269 |
| 09-appendix.md                | 270–276 |

## DO NOT FLAG — adjudicated, by design (carried from earlier cards + this card)

1. **Literal markup characters**: `*`, `` ` ``, `<`, a leading `-` that the
   PDF shows as characters appear backslash-escaped in md (`\*`, `` \` ``,
   `\<`, `\-`) and render literally — correct. Inline code that itself
   contains backticks uses a double-backtick fence (`` `` … `` ``, p.116).
2. **`<td><b>…</b></td>` vs `<th>`**: bold data cells where the PDF has bold
   row labels — visually identical; don't flag th-vs-td when the rendered
   weight matches the PDF. Dark sub-header rows (`#4d4c48`) are `<th>` rows by
   design.
3. **There are NO placeholder pills and NO smart chips in this document.**
   Bracketed text like '[Opus 5.6]' or '[…]' is plain text here. DO flag any
   green pill or chip-like label in a PDF render that the md lacks.
4. **`:::caption` blocks** = figure/table/transcript captions, uniform gray
   render. By design.
5. **`<!-- p.N -->` / `<!-- source: … -->`** comments are infrastructure.
6. **Raw `<table>` HTML in md** is by design. Multi-page tables are stitched
   into ONE table — a "missing" page break inside a table is correct, and a
   header row REPEATED on the continuation page in the PDF (Table 8.1.A
   pp.218–219) appears ONCE in the stitched table. Table 2.3.7.A's row cut by
   the p.36/37 break ('…for early' / 'detection and response…', and its right
   cell's two '●' bullets) is ONE row, by design; the p.37 page marker sits at
   the seam in the left cell.
7. **Quote glyphs print exactly as the PDF prints them (D73)** — curly where
   the PDF is curly, straight where it is straight; the site does no
   typographic conversion. DO flag a glyph that differs from the PDF, but
   only from a high-zoom crop. Likewise the minus sign '−' (U+2212) in
   Table 4.4.2.B p.80.
8. **Merged header corners**: Table 8.1.A's dark 'Evaluation' corner spans
   two header rows and two label columns; 'Claude family models' spans five
   columns and 'Other models' four — `rowspan`/`colspan` by design. DO flag
   an empty cell where the PDF draws one merged cell, or a merge the PDF does
   not have.
9. **Transcript boxes**: the cream (`#faf9f5`) boxes — pp.104–107 (the
   review prompt and Claude Mythos 5.2's review), pp.114–115 (reasoning
   excerpts), p.164 (two black-bordered '[Assistant]' boxes) — render as
   bubbles inside a 'Transcript' box; the box label and accent colour are site
   styling, not attribution. A bold inline lead ('[Assistant]') becomes the
   bubble's label. DO flag invented speaker labels, a wrong speaker, or box
   content merged into surrounding prose.
10. **p.114's two green code lines** under 'Write it:' render as a two-line
    code block inside the box — by design. The cream boxes that continue
    across a page turn (pp.104–105, 105–107) are ONE bubble each, with the
    page label inside at the turn — by design.
11. **A bullet's continuation paragraph after a box** ('In this case, the
    model was incorrect…', p.114) renders as a plain paragraph after the box
    — by design (the Fable 5.2 p.102 precedent).
12. **§9.2 blocklist** (pp.270–276) is one visual code box across pages (one
    fence per PDF page in md, joined by the renderer with the page label
    inside at the true page turn); its info string is the PDF's gray code-box
    language label. URLs wrap exactly as the PDF wraps them (p.271
    '…bigger-future-' / 'for-ai'). DO flag missing, garbled, or re-ordered
    blocklist lines.
13. **Footnote defs render as sidenotes/footnotes** — the body position
    differs from the PDF's page-bottom placement by design.
14. **Internal section links** resolve to heading anchors (`#22-cb-evaluations`)
    instead of page numbers — by design. DO flag links pointing at the WRONG
    section, or PDF links missing entirely.
15. **Green monospace text** (`git diff`, the p.116 `Bun.$…` command) renders
    as inline code; the code colour is site styling. DO flag a code span
    covering the wrong words.
16. Section-heading gray (#666666) and page-number footers are layout; the
    site draws its own heading styles and TOC.
17. Charts and diagrams are raster images in this PDF; text inside them is not
    transcribed. A figure is correct when the right image sits with the
    right caption.
18. **Quoted external reports** (METR pp.38–45 and pp.184–192; 10a Labs
    pp.55–57) are set in the PDF as an indented run with a left rule; they
    render as blockquotes — by design. Their third-level sub-bullets use a
    Latin 'o' as the glyph (pp.185–186): rendered as nested list items, the
    'o' is the bullet, not text. DO flag lost underlines, lost bold leads, or
    text that escapes the quote.
19. **Table-cell soft returns**: a cell line the PDF ends with a typed return
    (U+200B) breaks there — Table 8.1.A's '57.6' / '52.1' over '(Xhigh)' and
    'Terminal-Bench-' over 'Science 0.1' — while naturally wrapped siblings
    ('50.2 (Xhigh)') flow. By design.
21. **Quoted reports keep their figures**: METR's Figures 2.4.1.A/B
    (pp.41–42) with their captions and the uncaptioned p.188 chart sit INSIDE
    the blockquote — by design. KNOWN minors, deferred: p.65's caption
    underlines 'is underlined' (the PDF only 'underlined'); p.189's
    further-indented excerpt renders at the quote's own level.
20. **Table 2.3.7.A's numbered pathways** (p.37) render as a numbered list
    (`<ol>`) inside the cell, with the intro sentence before it — by design.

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

Calibration: the automated gate converged at 0 majors and this is the
NINTH card through the pipeline; most pages will be clean. Do not
manufacture findings — "clean" is a perfectly good verdict, and false
positives cost orchestrator time. But DO look hard: on earlier cards this
layer found real majors the gates could not see (scrambled table rows, merged
header corners emitted as empty cells, split captions, literal `**`, stranded
seam rows, lost underlines, header rows emitted as data). Table-heavy pages
(18, 36–37, 64–65, 68–69, 71–72, 74, 79–82, 84–85, 88, 218–219, 249),
the boxed pages (104–107, 114–115, 164), the quoted METR / 10a Labs reports
(38–45, 55–57, 184–192), the blocklist (270–276), the figure-dense alignment
pages (98–192) and every footnote-bearing page (15, 34, 141, 186, 193–194,
231, 237, 256) deserve the closest look; verify footnote defs against the
page bottom.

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
    python3 -c "import json; open('pipeline/.cache/o56-sweep2/findings-XXX.jsonl','a').write(json.dumps({...})+'\n')"

Final message: a 3-line summary (pages/files covered, counts by severity,
anything you could not check and why). Details belong in the findings file,
not the final message.
