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
   every alias over the network: each pointer (both forms) redirects to the
   archived SHA-1, each earlier print is still served, each storage object's
   MD5 matches the archived bytes. Output: [inventory.md](inventory.md) (every
   link, with its source page) and [inventory.json](inventory.json).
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
  The one page-anchored Argon link still lands on the cited §6.1.
- **150 further document links** name 32 prints or pointers the archive does
  not host (Mythos Preview, Opus 4.x, Sonnet 5/5.5, Haiku 5.5, the RSP, the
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
  - `site/src/lib/archive-links.test.js` (8 tests): URL keys, content hashes,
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
| a cited card re-onboarded to a new print: citations of the old print go external | `site/archive-links.json` records every archived SHA-1 and every re-pointed (card, URL) row; tests and the built audit require equality. `--update` refuses while a changed card's old SHA-1 is missing from `prior_revisions` | appended a byte to Opus 5.5 → tests fail "archived bytes changed"; `--update` exits 1 naming `fc1b4471…`; with it listed, Fable 5.2's 24 citations become prior-revision rows (card top) |
| a reviewed pointer/storage page anchor whose target is re-onboarded and the page moves | reviewed entries name the target's SHA-1 prefix (`gemini-4-argon@bc63c1f3da19#p-203`), so re-onboarding Argon (queued) forces a re-check | changed the recorded prefix → the reviewed-anchor assertion fails with the re-check instruction |

The expectation is base-independent and carries no link text or source page,
so pipeline fixes that keep every link target leave it unchanged; it moves
only when citations, archived bytes or page anchors do. Still not caught: a
mistyped (rather than missing) pointer, which only `--check-live` (network,
run at onboarding) detects; and a new publisher's URL scheme, which its
onboarding must inspect in `inventory.md` (new producers already get a full
owner scroll).

**Conclusion.** The rewrite is a presentation-layer projection with its own
closed audit: canonical Markdown and every source-bound gate are unchanged,
and new cards join automatically (bytes) or with one recorded fact (their
pointers). Decisions for the owner are in D80. To re-run:

```sh
cd site && node scripts/archive-link-inventory.mjs --check-live --update --out ../docs/experiments/24-cross-archive-links
node --test src/lib/archive-links.test.js
```
