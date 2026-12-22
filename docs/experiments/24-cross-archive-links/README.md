# Experiment 24 — links between archived documents (2026-12-21)

**Question.** Archived documents cite each other constantly: the Opus 5.6 card
links the August 2026 Risk Report 8 times and the Fable 5.2 card 19 times. On
the site those links still open the publisher's PDF. Can the site send them to
the archive's own converted pages — at the cited page where the link names one
— automatically, without touching the canonical sections (which must keep the
PDF's own link targets) and without weakening any gate?

**Method.**

1. *Identity.* What can say that a URL names a document the archive hosts?
   - **Exact bytes.** Anthropic's CDNs address a file by the SHA-1 of its
     bytes: `www-cdn.anthropic.com/<sha1>/<name>.pdf`, `www-cdn.anthropic.com/
     <sha1>.pdf`, `assets.claude.com/<sha1>.pdf`, and — found in the canon —
     `cdn.sanity.io/files/4zrzovbb/website/<sha1>.pdf` (Anthropic's website
     CMS, whose file IDs are content hashes). Every archived Anthropic
     `source.pdf` hashes to its `source_url`'s path key, and Sanity serves the
     archived Fable 5 bytes under the same key (26,960,957 bytes). So the
     archive's own bytes identify every link to that exact print, with no
     per-card configuration.
   - **Canonical pointer.** `anthropic.com/<doc-slug>` redirects to the current
     print (D66). Each Anthropic document answers both `/<slug>` and
     `/document/<slug>`, with or without `www.` (verified by redirect for all
     seven), and one document can have more than one pointer: Fable 5's
     `claude-mythos-5-system-card` serves the same bytes as
     `claude-fable-5-mythos-5-system-card`. Pointers are recorded facts, not
     derivable from the PDF, so they become a `canonical_urls` list in
     `meta.yaml` (previously prose comments).
   - **Source URL.** Google DeepMind publishes a storage object, not a content
     address: `meta.yaml` `source_url` is the identity.
   - **Earlier prints.** Two archived documents were revised after other
     documents cited them; the citations name the earlier prints' hashes.
     `prior_revisions` in `meta.yaml` lists them, from git history (the bytes
     the archive itself held: Fable 5 `d00db56f…` June 9 and `2f9323ab…`
     June 11; Opus 5 `c5fbac3f…` July 24) and D66 (the Opus 5 reprint
     `b514064a…`, 194pp, never archived; filename and link text agree).
2. *Inventory.* `node site/scripts/archive-link-inventory.mjs --check-live
   --out docs/experiments/24-cross-archive-links` renders every card with the
   production renderer (no re-pointing), reads every http(s) link in the final
   article, classifies it against the same index the site uses, and lists the
   document-like links the archive does not host. `--check-live` re-verifies
   every identity over the network exactly as declared (the final behaviour,
   after two review rounds): each source URL, pointer (both anthropic.com
   forms) and earlier print must serve exactly the recorded bytes, and every
   cited anthropic.com pointer the archive does not resolve is probed as cited
   — serving an archived print makes it an undeclared identity, and a
   document-like one that cannot be checked is inconclusive; both fail. Output:
   [inventory.md](inventory.md) (every link, with its source page) and
   [inventory.json](inventory.json).
3. *Closure.* A separate pass listed every link left external whose text names
   an archived document; all 25 name pages the archive does not host (news
   posts, METR reports, model cards, the February 2026 Risk Report).

**Result (2026-12-21 corpus, nine cards).**

- **218 links** in 7 citing cards name a hosted document: 70 by exact bytes,
  93 by canonical pointer, 19 by source URL (Carbon → Argon), 36 by an earlier
  print (Opus 5's July reprint from Fable 5.1, Fable 5.2 and Opus 5.5; Fable 5's
  June 9 print from Fable 5.1, Opus 5 and the Risk Report). The citation graph
  is in [inventory.md](inventory.md#citing-card--cited-card).
- **4 carry a page** (`#page=N`): Carbon → Argon p.203 (§6.1, the cited
  section) and Fable 5.2 → Opus 5.5 `#page=83.26` three times. Opus 5.5 p.83
  is §5.2 prompt injection: right for the Fable 5.2 p.83 citation (Opus 4.8's
  prompt-injection robustness), but the same URL is reused on pp.225 and 241
  for agent teams and AutomationBench — a publisher copy-paste. The site
  follows the link, not the intent, exactly as the PDF viewer would.
- **Live check:** every pointer and earlier print verifies. One drift: the
  Argon storage object was re-uploaded 2026-10-20 (generation
  1792503303995793); the archive holds the 2026-10-15 upload (state.md queue).
  Its `meta.yaml` `known_upstream_drift` excuses exactly that (200 at that
  generation) until re-onboarding. The one page-anchored Argon link still
  lands on the cited §6.1.
- **161 further document links** (every unresolved PDF, publisher-CDN file
  and document-like pointer; 150 under the first, narrower filter) name prints
  or pointers the archive does not host (Mythos Preview, Opus 4.x, Sonnet 5/5.5, Haiku 5.5, the RSP, the
  February 2026 Risk Report, the December updates…). Content-addressed ones
  start resolving the moment a card with those bytes is added; pointer ones
  once the new card's `meta.yaml` declares them.

**Design (implemented on this branch).**

- **Where.** A rehype plugin in the site renderer
  (`site/src/lib/archive-links.js`, used by `markdown.js` when the card page
  passes `archiveLinks`). The index comes from the card inventory
  (`cards.js archiveDocuments()`): SHA-1 of each `source.pdf`, `source_url`,
  `canonical_urls`, `prior_revisions`, and the pages each card anchors. The
  canonical sections, the verifier, L2/P2/F3/RF1 and every hash-bound artifact
  are untouched; card gates are byte-identical. Exports (`card.md`, section
  `.md`, `llms.txt`) keep the PDF's targets — they are the faithful text.
- **What a link becomes.** `href` = `/ai-system-cards/<vendor>/<slug>/`, plus
  `#p-N` when the link names a page that card anchors; `class="xdoc"`,
  `data-archive-match` (exact-bytes / canonical-url / source-url /
  prior-revision) and a `title` naming the archived document, the page, and
  the original URL. Hrefs are path-absolute, never bare fragments, so the L2
  lane's authored-fragment order cannot shift (even for a self-citation). CSS
  draws these links dashed — between the dotted in-page cross-references and
  the solid external citations.
- **Reaching the original.** An empty companion link right after each
  re-pointed link (`class="xdoc-src"`, `href` = the PDF's own URL, fragment
  and all) shows a small ↗ drawn by CSS, the way heading anchors draw their
  "#": no text enters the article, selection, copy, or search. The cited
  card's masthead still offers "Original PDF". Sidenotes (wide screens) carry
  both, styled the same.
- **Revisions.** A page anchor is kept only when the archive can stand behind
  the page:
  - *exact bytes* — always (the archive holds that print);
  - *pointer / source URL* — yes, because the archive tracks the current
    revision (D66). This is the one trust assumption; the test suite pins the
    reviewed set of such anchors (today one: Carbon → Argon p.203), so a new
    one fails until someone checks it against the page;
  - *earlier print* — never: the link opens the card's top and the tooltip says
    the archive holds the current revision. The reader can still open the
    exact print they were pointed at through ↗;
  - *a print the archive does not know* (a newer revision than ours, or any
    other document) — stays external. So an archived copy older than a
    content-addressed link's target can never be passed off as it. For a
    pointer or storage object served by a newer revision than ours (Argon
    today), the site links our older copy until re-onboarding, which D66's
    revision checks and `--check-live` surface.
  - A page with no marker on the target (an excluded cover, out of range)
    opens the card top.
- **Checks.**
  - `site/src/lib/archive-links.test.js` (14 tests at the end; 8 in the first
    cut): URL keys, content hashes,
    page fragments, resolution of every identity kind, fail-closed index
    claims (two cards or two roles claiming one URL or print), renderer output
    on a fixture (raw-HTML table links and footnotes included; visible text,
    fragment links and TOC identical with and without the rewrite), every
    broken shape the audit must reject, and the whole corpus: each card's
    rewritten set equals its hosted-document links in order, every target
    route and page marker exists exactly once on the target's rendered page,
    the L2 projection stays clean with the rewrite on, and the reviewed list of
    mutable-URL page anchors holds.
  - `site/scripts/audit-built-links.mjs` now also runs `auditArchiveLinks` on
    every built page: each re-pointed link's route exists in `dist`, its
    `#p-N` exists exactly once in that built page, it agrees with its
    companion's original URL, no hosted-document link was left external, and
    no other link enters a card route. Build: 218 links to archived documents
    (4 at a page), 0 findings; every pre-existing count unchanged (4,382 ids,
    3,601 fragment links, 1,938 markers, 917 figures, 927 assets).
  - Browser pane (production build): Fable 5.2 p.83's link renders dashed with
    its ↗ and opens Opus 5.5 at §5.2 (`#p-83`); the Risk Report's fn 87
    sidenote (1680px) keeps the earlier-print tooltip and glyph; at 375px no
    horizontal scroll and no companion outside the column.

**Safeguards: a break must show up in the commit that causes it (owner
standard, 2026-12-21).** The first cut failed loudly on broken links but
silently on links that quietly *stop* being re-pointed. Three such paths, each
now closed and each demonstrated by simulating it on a scratch copy:

| silent path | now | demonstrated |
| --- | --- | --- |
| a new card without its pointers (93 of 218 links are pointer links) | `canonical_urls` is required for a CDN-hosted source (`[]` states "none"); the build and tests fail naming the card | removed Opus 5.5's field → `declare canonical_urls in meta.yaml` |
| a cited card re-onboarded to a new print: citations of the old print go external | `site/archive-links.json` records every archived identity and every re-pointed (card, URL) row; tests and the built audit require equality. `--update` refuses while a replaced CDN print is missing from `prior_revisions` | re-onboarding Opus 5.5 in simulation (new bytes, `source_url` at the new hash): tests fail (identities changed); `--update` refuses naming `fc1b4471…` and lists the 24 Fable 5.2 citations as LOST; with the old print recorded they become "changed" prior-revision rows and the file is written without any override |
| a reviewed pointer/storage page anchor whose target is re-onboarded and the page moves | reviewed entries name the target's SHA-1 prefix (`gemini-4-argon@bc63c1f3da19#p-203`), so re-onboarding Argon (queued) forces a re-check | changed the recorded prefix → the reviewed-anchor assertion fails with the re-check instruction |
| a citation bound to the wrong destination, or a removed identity no current citation uses | see the review table below (#2, #4) | |

The expectation is base-independent and carries no link text or source page,
so pipeline fixes that keep every link target leave it unchanged; it moves
only when citations, identities or page anchors do. Still outside CI: a
mistyped (rather than missing) pointer, which `--check-live` catches (network,
run at onboarding step 6, and failing if skipped only when someone also skips
reading its output); and a new publisher's URL scheme, which its onboarding
must inspect in `inventory.md` (new producers already get a full owner scroll).

**Independent review (Codex CLI, `gpt-6.3-astra` at xhigh, read-only, on
`fcf4d11..9e34ba2`).** It found eight issues plus four low-priority ones, each
with a reproduction; all were confirmed and fixed:

| # | finding | fix | evidence |
| --- | --- | --- | --- |
| 1 | page deep links fail on phones: below 920px `.pagemark` was `display:none`, which cannot be scrolled to | narrow tier keeps a zero-width, `visibility:hidden` anchor (still out of tab order and accessibility tree); markers get the headings' `scroll-margin-top`; the client label-alignment script and `dom_audit.py` skip hidden markers | browser at 375px: Argon `#p-203` lands at 65px with §6/§6.1 on screen; Opus 5.5 `#p-83` at 94px; static test fails on the old CSS |
| 2 | a destination moved to another citation passed every check (Codex swapped Opus 5.6's "August 2026 Risk Report" and "December 2026 AI R&D Risk Update") | `originalLinkProjection`: every link's text, classes and original href, in order, must equal a render without re-pointing — in the tests and in the built audit | that exact swap is a regression test: per-link audit and row counts still pass, the projection fails at the August citation |
| 3 | `--check-live` checked a reconstructed URL, not the declared one; wrote before checking; never failed | checks each declared pointer exactly (plus its `/document` twin), requires 200 and the archived SHA-1, probes earlier prints only for CDN cards, fails on any undeclared anthropic.com pointer serving an archived print, writes only after passing, exits 1; `known_upstream_drift` in `meta.yaml` excuses Argon's documented drift | typo'd `anthopic.com` pointer → live failure + undeclared-pointer failure, `--update` refuses; removing Fable 5's Mythos pointer → undeclared-pointer failure |
| 4 | `--update` guarded only the last SHA-1; removing an uncited pointer or earlier print changed nothing tracked | the expectation records each card's full identity set (bytes, source URL, pointers, earlier prints); `--update` refuses any removed identity or citation row without `--accept-removals`, needs `--init` to create the file | dropping `b514064a…` lists the 21 lost citations and refuses; dropping uncited `c5fbac3f…` refuses too |
| 5 | CDN identity claims could contradict the bytes (another card's CDN `source_url`, CDN files under `canonical_urls`, no `source_url`) | `source_url` required; a CDN `source_url` must name the archived SHA-1; `canonical_urls` may not list CDN files | unit tests |
| 6 | URL matching too loose or strict: ports ignored, `<sha>.pdf/x.html` and Sanity `.jpg` accepted, percent-encoded hash/page missed, `www.`/slash folded on every host | per-host established PDF forms on the default port; percent-normalized paths and page parameters; only anthropic.com's verified equivalences fold | unit tests |
| 7 | onboarding said to run the inventory at step 1, before sections exist | moved to step 6 (final canon), with `--out` and an explicit review of unresolved document links | CLAUDE.md |
| 8 | a hidden or relabelled companion passed; the arrow was 2.8:1 | exact attribute shapes for both links (a `hidden`, `style`, `aria-hidden`, text or blank label is a finding); arrow uses `--ink-soft` (5.3:1 light, 6.6:1 dark); static test requires the CSS arrow and colour | unit tests |
| low | target pages re-parsed per citation; card routes in absolute/unslashed/query form missed; footnote links attributed to the last page; a `>` inside an attribute could leak into Pagefind's regex text | cached ID maps; `cardRoute` recognises every same-site form; footnote links report "fn"; Pagefind strips tags with a quote-aware pattern | Pagefind text identical on all nine built pages |

Codex confirmed what holds: canonical fidelity (no canon or hash-bound
artifact changed; all 218 companions match the Markdown targets), byte-identical
article renders, the L2/P2/F3/V1 lanes, search and export text, and the
mutation worker (the rewrite is opt-in and never runs there).

**Second review round (Codex, verifying `9e34ba2..dcf60d2`).** It confirmed
the first round's fixes held (the swap now fails, all reported identity
losses fail, URL edge cases behave, onboarding order fixed, Pagefind fixed)
and found the safeguards could still certify some wrong results; all fixed:

| finding | fix |
| --- | --- |
| the swap regression test assumed the December update stays external — it would break the day that approved card is onboarded | frozen as a Markdown fixture with a synthetic index |
| a fault in the site's own Markdown preparation feeds both renders, so the ordered projection cannot see URLs exchanged before rendering | a third, independent lane: the canonical sections' (text, URL) multiset, read with remark and parse5 (comments removed first), must equal the rendered page's — exact on all nine cards, in the tests and the built audit; a fixture exchanges two URLs before rendering and fails |
| the undeclared-pointer probe used a reconstructed URL, ignored failed lookups and query-bearing pointers; Argon's excuse covered any failure | probes each cited form; a document-like pointer that cannot be checked is "inconclusive" and fails; query forms included; `known_upstream_drift: { generation, reason }` excuses only a 200 at that generation |
| CDN source URLs were never fetched; earlier prints were checked for status only; non-storage sources could not pass | source URL must land on the archived SHA-1; earlier prints and their pointers must serve their own SHA-1; other hosts need `--fetch-sources` (SHA-1 of the downloaded bytes) |
| a pointer still serving an earlier print could not be represented | `prior_revisions[].pointers`: those URLs open the card top like that print, and the live check requires them to serve it |
| `--update` called routine re-onboarding "removals" (a changed `source_url`, citations becoming prior-revision links, a count change), making `--accept-removals` routine; it skipped `--out` when refusing | changes are reported by kind; only an identity or citation that no longer opens the same card is LOST and needs `--accept-removals`; a citation removed from the canon is reported (the canon diff is reviewed under D25); `--out` is always written |
| companions with wrong but non-empty labels passed; static CSS checks missed hiding rules | tooltip and accessible name must equal the strings derived from the resolved target; every CSS rule that can select a marker anchor or a companion is checked; `dom_audit.py` (the rendered visual pass) checks in a browser that each shown companion draws its arrow and takes focus, and that following a page-anchored citation lands below the masthead at 1338/1680/375 px |
| relative card routes (`../claude-opus-5-5/`) escaped classification; one more CDN form (`www-cdn.anthropic.com/files/<project>/<dataset>/<sha1>.pdf`) | routes resolve against the citing page; the form is recognised (it redirects to `assets.claude.com/<sha1>.pdf`) |

Running the new browser checks found that a page opened at a fragment
scrolls smoothly (the site sets `scroll-behavior: smooth`), settling about
two seconds after load at 64–68px below the top. It does not land wrong, and
the audit now waits for the scroll to settle. Fable 5.2, Carbon and the Risk
Report pass at all three widths.

**Third review round (Codex, verifying `dcf60d2..7aae4c2`, with the five
risk documents on `main` simulated in).** Two remaining silent paths, both
fixed:

| finding | fix | evidence |
| --- | --- | --- |
| the live check probed only declared pointers and their twins; 82 of 218 cited occurrences used other forms (all 36 earlier-print companions among them), and an undeclared pointer serving a PDF directly passed | every distinct cited URL form is probed against the print it should open (41 checks today, 12 of them cited forms beyond the declared ones); a PDF without CDN key or storage MD5 is inconclusive unless `--fetch-sources` compares its bytes | mocked fetch: a cited `www.anthropic.com/aug-2026-risk-report` serving another print → failure; an undeclared Opus 4.7 pointer answering 200 with a PDF → inconclusive failure; `--update` refuses |
| the canonical lane compared a multiset, so two links both labelled "here" exchanged before rendering passed (December AI R&D update on `main`) | ordered comparison: body links in document order, each referenced footnote's links under its label (references inside raw-HTML tables count) | exact on all 14 cards; fixtures for a same-text exchange, a different-text exchange and a footnote-link change |

Also fixed from the same report: inline-HTML anchors, reference links and
non-ASCII destinations no longer raise false failures (fixture); HEAD falls
back to GET; earlier prints are probed whatever the card's current host;
Argon's excuse also requires the archived SHA-1 it was recorded with;
`--accept-inconclusive` for a known dead link to an unarchived document; the
update summary reports identity changes and both count and representation
changes; the expectation keeps each earlier print's pointers with it;
`dom_audit.py` exits 1 on problems and CLAUDE.md step 9 says to run it on the
card under review and on each card citing it with a page anchor.

The live check also surfaced a real upstream change: the December 2026
Alignment Risk Update's pointer now serves `b0793686…` in every form, while
the risk-document batch on `main` archived `3199356b…` earlier the same day.
Declaring that pointer would fail the live check until the card follows the
pointer (D66), which is the intended outcome.

Accepted residuals: a URL form nobody cites yet is unverified until a citation
appears (then the next live check probes it); the browser checks run in the
rendered visual pass, not CI; a Markdown link serialization the canonical
lane does not read fails visibly until it gets a fixture.

**Fourth review round (Codex, verifying `7aae4c2..aa03449`).** Both round-3
must-fixes confirmed resolved (all 82 previously unverified cited occurrences
covered; the real "here" exchange on `main` caught at body index 30; 1,717
links and 190 footnotes across 14 cards match). Three regressions in that
round's code, fixed and replayed with mocked fetch:

| regression | fix | replay |
| --- | --- | --- |
| `--accept-inconclusive` also excused a hosted citation serving a PDF of unknown identity | it excuses only a dead unresolved pointer (error or 4xx/5xx) | dead Haiku pointer excused; `www.anthropic.com/aug-2026-risk-report` serving an unidentified PDF still fails; no write |
| a failed download (429) was hashed as if it were the PDF | identity only from a successful download; otherwise "download failed", not excusable | HEAD 405 / GET 200 / download 429 on the February pointer fails; no write |
| the lane's `encodeURI(decodeURI(…))` folded `%2C` and `%252C` | exact comparison; Markdown destinations get CommonMark's href normalization (re-implemented), raw-HTML hrefs none | fixture: `%252C` fails; 14 cards still exact |

**Owner decisions and the last changes.** The owner adopted the dashed
link + ↗ companion, earlier prints opening the card's beginning, and trusted
pointer/storage anchors. Two changes followed:

- **The arrow** was too small (0.72em, raised), and the "↗" character is not
  in the reading font, so it fell back to a thin system-symbol arrow. It is now
  the standard external-link icon (a box with an arrow leaving it), an SVG mask
  in the link's colour at 0.8em on the baseline, with padding that makes a tap
  area of about 17 × 21 px and up, a negative right margin so following text keeps its place, and
  `position: relative` so the arrow wins hit-testing over that text. Vertical
  padding stays at 0.1em: at 0.3em two arrows on adjacent lines overlapped at
  390 px. Hit-tested at 390, 768 and 1100 px (every arrow, four points each);
  `dom_audit.py` measures the glyph, not its invisible tap padding, for column
  overflow. A static test keeps it text-sized and padded.
- **The Markdown exports** keep the publisher's URLs in the text and gain a
  "Linked documents also in this archive" block after the header: only the
  archived documents that document (or that section, in a section file) links
  to, each with the archive's `card.md`, the URL forms it is linked by, and —
  for a page-specific link — the section file holding that page; earlier
  prints are labelled. A test requires each block to name exactly the
  documents in the committed expectation for that card, to point only at real
  exports, and to leave the export's own text byte-identical.

**Conclusion.** The rewrite is a presentation-layer projection with its own
closed audit: canonical Markdown and every source-bound gate are unchanged,
and new cards join automatically (bytes) or with one recorded fact (their
pointers). Decisions for the owner are in D80. To re-run:

```sh
cd site && node scripts/archive-link-inventory.mjs --check-live --update --out ../docs/experiments/24-cross-archive-links
node --test src/lib/archive-links.test.js
```
