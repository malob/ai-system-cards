"""Gate invariants (verification contract IDs). Each check returns a list of
flag dicts: {invariant, page, severity, detail}. Severity is consequence-aware:
whole constructs, differences of at least three tokens, and critical semantic
atoms are major; ordinary one- and two-token residuals remain minor."""

import hashlib
import re

import critical_tokens
import norm
import oracle
import token_diff

# T1's sequence matcher: difflib's exact answer, computed faster. The mutation
# suite's --reference option puts difflib itself back, to compare the two.
token_matcher = token_diff.TokenMatcher


def _flag(inv, page, severity, detail):
    return {"invariant": inv, "page": page, "severity": severity, "detail": detail}


def t1_text(md_tokens, oracle_pages, page_range, toc_pages, table_pages=frozenset()) -> list[dict]:
    """Bidirectional, order-sensitive token-stream equality (T1/T2), run over
    the whole document at once (sections share boundary pages). Ops on pages
    containing tables are tagged ``zone: table`` but keep the ordinary severity
    floor. One- and two-token changes to numbers, dates, units, negations, or
    comparators are also major; token count alone cannot express consequence."""
    md_toks = [t for t, _ in md_tokens]
    o_toks, o_pages = [], []
    for pno in page_range:
        if pno in toc_pages or pno > len(oracle_pages):
            continue
        text = oracle.page_body_text(oracle_pages[pno - 1])
        # The release gate follows the production normalization contract.
        # Historical v1 calibration folds (curly quotes, NBSP, non-breaking
        # hyphens) must not make current source/output drift invisible.
        for tok in norm.tokens(text, calibration=False):
            o_toks.append(tok)
            o_pages.append(pno)

    flags = []
    sm = token_matcher(o_toks, md_toks)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        page = o_pages[i1] if i1 < len(o_pages) else (o_pages[-1] if o_pages else 0)
        missing = " ".join(o_toks[i1:i2])
        extra = " ".join(md_toks[j1:j2])
        n = max(i2 - i1, j2 - j1)
        sev = "major" if n >= 3 else "minor"
        # Samples stay bounded for readable reports, but exact acceptance and
        # mutation identity bind the complete untruncated opcode. Without the
        # digests, two long table residuals sharing their first 160 characters
        # received the same acceptance fingerprint.
        detail = {
            "op": op,
            "missing_from_md": missing[:160],
            "extra_in_md": extra[:160],
            "n_tokens": n,
            "missing_n_tokens": i2 - i1,
            "extra_n_tokens": j2 - j1,
            "missing_sha256": hashlib.sha256(missing.encode("utf-8")).hexdigest(),
            "extra_sha256": hashlib.sha256(extra.encode("utf-8")).hexdigest(),
        }
        if n < 3:
            critical = critical_tokens.opcode_classes(
                o_toks, md_toks, i1, i2, j1, j2)
            if critical:
                sev = "major"
                detail["critical_classes"] = critical
        if page in table_pages:
            detail["zone"] = "table"
            # Table attribution explains likely reading-order noise; it does
            # not make arbitrarily large content differences harmless. Keep
            # the ordinary >=3-token major floor until bbox-level table
            # attribution can replace the current page +/-1 spill set.
        flags.append(_flag("T1", page, sev, detail))
    return flags


def settle_running_headers(flags: list[dict], table_headers: dict) -> list[dict]:
    """A header row the PDF prints again at the top of a page a table runs on
    to is owed nothing more: the web table shows it once. Only a T1 deletion
    that spells that table's own header, whole and nothing else (bound by
    digest), on a page the table runs on to, once per page; it stays listed as
    a minor. Any other loss beside it keeps the ordinary severity."""
    budget = {p: [hashlib.sha256(h.encode("utf-8")).hexdigest() for h in hs]
              for p, hs in table_headers.items()}
    out = []
    for f in flags:
        d = f["detail"]
        if (f["invariant"] == "T1" and f["severity"] == "major" and d.get("op") == "delete"
                and d.get("missing_sha256") in budget.get(f["page"], [])):
            budget[f["page"]].remove(d["missing_sha256"])
            f = _flag("T1", f["page"], "minor", {**d, "zone": "running-header"})
        out.append(f)
    return out


def pair_displacements(flags: list[dict]) -> list[dict]:
    """Insert+delete pairs with identical text are order displacements (T2),
    not content loss — merge each pair into one minor flag."""
    inserts, deletes, rest = [], [], []
    for f in flags:
        if f["invariant"] == "T1" and f["detail"]["op"] == "insert":
            inserts.append(f)
        elif f["invariant"] == "T1" and f["detail"]["op"] == "delete":
            deletes.append(f)
        else:
            rest.append(f)
    used = set()
    for ins in inserts:
        text = ins["detail"]["extra_in_md"]
        text_sha256 = ins["detail"].get("extra_sha256")
        text_n_tokens = ins["detail"].get("extra_n_tokens")
        match = next(
            (i for i, d in enumerate(deletes)
             if i not in used
             and text_sha256 is not None
             and text_n_tokens is not None
             and d["detail"].get("missing_sha256") == text_sha256
             and d["detail"].get("missing_n_tokens") == text_n_tokens
             and abs(d["page"] - ins["page"]) <= 2),
            None,
        )
        if match is None:
            rest.append(ins)
        else:
            used.add(match)
            rest.append(_flag("T1", ins["page"], "minor",
                              {"op": "displaced", "text": text[:120],
                               "text_sha256": text_sha256,
                               "n_tokens": text_n_tokens,
                               "from_page": deletes[match]["page"],
                               "zone": "T2-displacement"}))
    rest.extend(d for i, d in enumerate(deletes) if i not in used)
    return rest


AUTO_LINK = re.compile(r"^https?://[\w.-]+/?$")


def l1_links(md_links, oracle_pages, page_range, toc_pages, table_pages=frozenset()) -> list[dict]:
    """Link-set coverage: every PDF link must exist in the markdown (L1).
    Checked against the global markdown link set (boundary pages span files)."""
    from collections import Counter

    # emphasis inside an anchor ('[**… uniquely low *rate* of …**](#…)',
    # claude-mythos-preview p.60) is not part of the text the PDF names
    md_link_text = " | ".join(re.sub(r"(?<!\\)\*+", "", norm.normalize(t, True))
                              for t, _, _ in md_links)
    md_uri_counts = Counter(target.rstrip("/") for _, target, _ in md_links)

    # URI links: count-based, whole-document — a global SET misses dropped
    # duplicate instances (mutation-testing finding), while page windows
    # false-positive on footnote citations whose md def sits pages away.
    oracle_uri_occurrences: dict[str, list[dict]] = {}
    for pno in page_range:
        if pno in toc_pages or pno > len(oracle_pages):
            continue
        for l in oracle_pages[pno - 1]["links"]["uri"]:
            oracle_uri_occurrences.setdefault(l["uri"].rstrip("/"), []).append({**l, "page": pno})

    flags = []
    for uri, occs in oracle_uri_occurrences.items():
        deficit = len(occs) - md_uri_counts.get(uri, 0)
        for l in occs[:max(0, deficit)]:
            # PDF auto-links: scheme-less anchor text auto-promoted to an
            # http:// URL by Google Docs (appendix blocklist tables) — v1
            # renders them as code, not links (spec rule R1).
            anchor = l["anchor"].strip().rstrip("/")
            auto = uri.startswith("http://") and (anchor in uri or not anchor)
            flags.append(_flag("L1", l["page"], "minor" if auto else "major",
                               {"kind": "auto-link" if auto else "uri", "missing": uri, "anchor": l["anchor"][:80]}))

    for pno in page_range:
        if pno in toc_pages or pno > len(oracle_pages):
            continue
        links = oracle_pages[pno - 1]["links"]
        for l in links["goto"]:
            # PDF link rects over/under-shoot; trim edge punctuation/whitespace
            anchor = norm.normalize(l["anchor"], True).strip().strip("'\"().,;:§[] ")
            if len(anchor) < 3:
                continue
            if l.get("unresolvable"):
                # Report the SOURCE defect whether the output leaves the
                # anchor plain or L2 can recover a unique heading identity
                # from printed text (R2). Recovery must not make a broken PDF
                # named destination disappear from the evidence record.
                flags.append(_flag("L1", pno, "minor",
                                   {"kind": "source-defect-unresolvable-dest",
                                    "anchor": anchor[:80], "name": l.get("name", "")}))
                continue
            if anchor not in md_link_text:
                flags.append(_flag("L1", pno, "major",
                                   {"kind": "goto", "anchor": anchor[:80],
                                    "dest_page": l["dest_page"]}))
    return flags


def p1_markers(sections, expected_pages) -> list[dict]:
    """Page-marker continuity and uniqueness across all sections (P1)."""
    seen = {}
    flags = []
    for sec in sections:
        for pg in sec.markers:
            if pg in seen:
                flags.append(_flag("P1", pg, "major", {"kind": "duplicate", "also_in": seen[pg], "file": sec.name}))
            seen.setdefault(pg, sec.name)
        seen.setdefault(sec.page_start, sec.name)  # section start counts as marked
    missing = sorted(set(expected_pages) - set(seen))
    for pg in missing:
        flags.append(_flag("P1", pg, "major", {"kind": "missing-marker"}))
    return flags


def f1_figures(sections, figures_map) -> list[dict]:
    """Per-page figure-image count vs the extracted figures map (F1). Figures
    deliberately omitted via v1's `<!-- figure ... skipped: reason -->` comments
    count as declared exclusions (contract operating rule 4)."""
    md_counts = {}
    for sec in sections:
        for pg, n in sec.images.items():
            md_counts[pg] = md_counts.get(pg, 0) + n
        for pg, skips in sec.fig_skips.items():
            md_counts[pg] = md_counts.get(pg, 0) + len(skips)
    flags = []
    expected = {int(p): len(files) for p, files in figures_map.items()}
    expected.pop(1, None)  # cover art: declared exclusion (title rendered by site)
    # ±1-page neighborhood: marker placement vs figure page can legitimately
    # differ by one at page boundaries (figure-led pages)
    pgs = sorted(set(expected) | set(md_counts))
    for pg in pgs:
        e, m = expected.get(pg, 0), md_counts.get(pg, 0)
        if e == m:
            continue
        neighborhood_e = sum(expected.get(p, 0) for p in (pg - 1, pg, pg + 1))
        neighborhood_m = sum(md_counts.get(p, 0) for p in (pg - 1, pg, pg + 1))
        if neighborhood_e == neighborhood_m:
            flags.append(_flag("F1", pg, "minor", {"expected": e, "in_md": m, "kind": "off-by-one-page"}))
        else:
            flags.append(_flag("F1", pg, "major", {"expected": e, "in_md": m}))
    return flags


def s1_bold(md_emphasis, oracle_pages, page_range, toc_pages, table_pages=frozenset(),
            body_colors=frozenset({"#000000"}), chip_colors=frozenset()) -> list[dict]:
    """Bold-run coverage (S1): every bold body-text run in the source appears as
    markdown emphasis (or a heading / turn label, which consume bold runs as
    typed conversions). Table pages skipped — cell bolds belong to TB1's layer.
    One direction for v0.5: source→output (the FL-04 'dropped lead' class)."""
    # HYBRID matching: exact squash-substring first (precise); when that fails,
    # SUPPRESS the flag if the run's tokens are fully covered by the emphasis
    # token set (handles run SEGMENTATION differences — '**…a** **b…**' vs one
    # PDF run). A genuinely-unbolded run fails both and flags. Pure token-set
    # matching was tried and rejected: it loses run identity (drop-bold recall
    # collapsed to 1/6 because common words elsewhere covered dropped runs).
    from collections import Counter

    def key(s: str) -> str:
        return "".join(norm.tokens(s, True))

    md_by_page: dict[int, list[str]] = {}
    md_keys_by_page: dict[int, Counter] = {}
    for text, pg in md_emphasis:
        # same trailing-punctuation strip as the oracle-run keys below —
        # asymmetry made 'Category:' (md) miss 'Category' (oracle)
        k = key(text.strip(".,;: "))
        md_by_page.setdefault(pg, []).append(key(text))
        md_keys_by_page.setdefault(pg, Counter())[k] += 1

    flags = []
    for pno in page_range:
        if pno in toc_pages or pno in table_pages or pno > len(oracle_pages):
            continue
        # merge consecutive bold spans on the same line into runs
        runs, cur = [], None
        # a chip pill's bold label is a typed conversion (:chip[…]), counted
        # by S2: most labels wear their own text colour, but claude-opus-4-8
        # p.32 sets 'Instruction following failure' in body black
        pills = [p["bbox"] for p in oracle_pages[pno - 1].get("pills", [])
                 if p.get("color") in chip_colors]
        for s in oracle_pages[pno - 1]["spans"]:
            # every colour the manifest maps to BODY: gemini-4-carbon sets
            # most body text, its bold leads included, in #101010 — checking
            # #000000 alone left S1 blind there (drop-bold recall 1/8)
            ok = (s["zone"] == "body" and s["bold"] and s["color"] in body_colors
                  and s["size"] < 12.5
                  and not any(b[0] - 2.5 <= s["bbox"][0] and s["bbox"][2] <= b[2] + 2.5
                              and b[1] - 2.5 <= s["bbox"][1] and s["bbox"][3] <= b[3] + 2.5
                              for b in pills))
            if ok:
                if cur and cur["line"] == s["line"]:
                    cur["text"] += s["text"]
                else:
                    if cur:
                        runs.append(cur)
                    cur = {"line": s["line"], "text": s["text"]}
            elif cur:
                runs.append(cur)
                cur = None
        if cur:
            runs.append(cur)

        hay = key(" ".join(t for p in (pno - 1, pno, pno + 1) for t in md_by_page.get(p, [])))
        # duplicate-key accounting (mutation finding: dropping one of two
        # identical '**Sonnet 4.6**' bolds was covered by its twin): exact-key
        # runs are counted per page with a windowed-deficit fallback, like S2
        want = Counter()
        exacts = {}
        for run in runs:
            # a bold LIST MARKER ('1.​' with the ZWSP signature) is a typed
            # conversion — the serializer extracts it as the ordered-item
            # marker (risk-report pp.136-138), so the run is keyed on the
            # text after it, like headings and turn labels consume bolds
            # (or typed, '1. What type of…', claude-opus-4-7 p.64)
            rt = re.sub(r"^\s*\d{1,2}[.)](?:​|(?=\s))\s*", "", run["text"])
            t = key(rt.strip(".,;: "))
            if len(t) >= 6:
                want[t] += 1
                exacts.setdefault(t, run)
        have_page = md_keys_by_page.get(pno, Counter())
        have_window = Counter()
        for p in (pno - 1, pno, pno + 1):
            have_window.update(md_keys_by_page.get(p, Counter()))
        for t, n in want.items():
            run = exacts[t]
            if have_page.get(t, 0) >= n or have_window.get(t, 0) >= n:
                continue
            if hay.count(t) >= n:
                continue  # glued/segmented but present (each count is a real
                # contiguous match; n>1 needs n occurrences — 'weapons
                # production capabilities.' ends BOTH CB leads on opus-5 p.13)
            # NOTE: a token-coverage suppression was tried here and removed —
            # it ate real drops (recall collapsed: common words elsewhere
            # covered dropped runs). Residual segmentation noise is accepted
            # and triaged by name instead.
            flags.append(_flag("S1", pno, "major",
                               {"kind": "bold-run-missing", "text": run["text"][:80]}))
    return flags


def s2_chips(md_chips, oracle_pages, page_range, chip_colors, registry) -> list[dict]:
    """Chip coverage (S2): every pill whose fill is a manifest chip color has a
    matching :chip[label] nearby. S3: every markdown chip label ∈ registry."""
    from collections import Counter

    md_by_page: dict[int, Counter] = {}
    for label, pg in md_chips:
        md_by_page.setdefault(pg, Counter())[norm.squash(label, calibration=True)] += 1

    flags = []
    for pno in page_range:
        if pno > len(oracle_pages):
            continue
        # count-based per page (mutation gap 4): a same-label chip on an
        # adjacent page must not satisfy this page's pill
        want_counts = Counter()
        for pill in oracle_pages[pno - 1].get("pills", []):
            if pill["color"] in chip_colors:
                want_counts[norm.squash(pill["text"], calibration=True)] += 1
        if not want_counts:
            continue
        # strict same-page counts: ±1 windows sum so much on chip-dense pages
        # that single drops are masked (mutation finding). Marker slop is
        # tolerated via max() against the window AVERAGE only when strict
        # fails — i.e. flag iff strict fails AND the window also shows deficit.
        have = md_by_page.get(pno, Counter())
        window = Counter()
        for p in (pno - 1, pno, pno + 1):
            window.update(md_by_page.get(p, Counter()))
        for label, n in want_counts.items():
            if have.get(label, 0) < n and window.get(label, 0) < sum(
                c.get(label, 0)
                for c in (
                    Counter(
                        norm.squash(pill["text"], calibration=True)
                        for pill in oracle_pages[p - 1].get("pills", [])
                        if pill["color"] in chip_colors
                    )
                    for p in (pno - 1, pno, pno + 1)
                    if 0 < p <= len(oracle_pages)
                )
            ):
                flags.append(_flag("S2", pno, "major",
                                   {"kind": "chip-missing", "text": label[:60],
                                    "have": have.get(label, 0), "want": n}))
    for label, pg in md_chips:
        if label not in registry:
            flags.append(_flag("S3", pg, "major", {"kind": "label-not-in-registry", "label": label[:60]}))
    return flags


def _olines(page):
    """Oracle body lines: (text, x0, y0, y1, size, colors) in reading order."""
    by_line = {}
    for s in page["spans"]:
        if s["zone"] == "body":
            by_line.setdefault(s["line"], []).append(s)
    out = []
    for _, spans in sorted(by_line.items()):
        spans.sort(key=lambda s: s["bbox"][0])
        out.append({
            "text": "".join(s["text"] for s in spans),
            "x0": spans[0]["bbox"][0],
            "y0": min(s["bbox"][1] for s in spans),
            "y1": max(s["bbox"][3] for s in spans),
            "size": max(s["size"] for s in spans),
            "colors": {s["color"] for s in spans},
            "bold": all(s["bold"] for s in spans),
        })
    return out


HEAD_NUM_ST = re.compile(r"^(\d+(?:\.\d+)*)\s+\S")


def st_structure(sections, oracle_pages, page_range, toc_pages, table_pages=frozenset()) -> list[dict]:
    """ST structural invariant: token-preserving structural damage (the
    wrapped-bullet class) is invisible to T1 — check layout-derived structure.
    ST1: list-marker lines (ZWSP signature) ↔ markdown list items, count per page.
    ST2: no markdown block starts with a hanging-indent continuation line's text.
    ST3: each heading line-group renders as ONE markdown heading (split/missing)."""
    md_items_by_page, md_blocks_by_page, md_heads_by_page = {}, {}, {}
    for sec in sections:
        for t, pg in sec.items:
            md_items_by_page.setdefault(pg, []).append(norm.squash(t, calibration=True))
        for t, pg in sec.block_starts:
            md_blocks_by_page.setdefault(pg, []).append(norm.squash(t, calibration=True))
        for t, pg in sec.headings:
            md_heads_by_page.setdefault(pg, []).append(norm.squash(t, calibration=True))

    has_outline = any(o.get("title", "").strip()
                      for p in oracle_pages for o in p.get("outline", []))
    # a heading-styled title on a page BEFORE the first bookmark is owed a
    # heading too: the publisher's change log, set as a heading but never
    # bookmarked (risk-report-2026-02 p.2; L2's front_matter_titles)
    first_mark = min((i for i, p in enumerate(oracle_pages, 1) if i > 1
                      and any(o.get("title", "").strip() for o in p.get("outline", []))),
                     default=0)
    flags = []
    for pno in page_range:
        if pno in toc_pages or pno in table_pages or pno > len(oracle_pages):
            continue
        lines = _olines(oracle_pages[pno - 1])

        # --- ST1: item counts (strict page, window fallback à la S2)
        o_marks = [l for l in lines if norm.LIST_MARKER.match(l["text"].lstrip())]
        n_md = len(md_items_by_page.get(pno, []))
        if len(o_marks) and n_md < len(o_marks):
            window_md = sum(len(md_items_by_page.get(p, [])) for p in (pno - 1, pno, pno + 1))
            window_o = 0
            for p in (pno - 1, pno, pno + 1):
                if 0 < p <= len(oracle_pages) and p not in toc_pages:
                    window_o += sum(1 for l in _olines(oracle_pages[p - 1])
                                    if norm.LIST_MARKER.match(l["text"].lstrip()))
            if window_md < window_o:
                flags.append(_flag("ST1", pno, "major",
                                   {"kind": "items-missing", "oracle": len(o_marks), "md": n_md,
                                    "sample": o_marks[0]["text"][:60]}))

        # --- ST2: every md block must start where an oracle LINE starts.
        # A block whose first chars appear only mid-line in the source is a
        # split (wrapped item/paragraph broken at an arbitrary point).
        # Matching is mutual-prefix with FULL line squashes: a complete short
        # line ('Results', a chip row) is a legitimate block start even though
        # it is shorter than the key (truncated line-starts false-flagged).
        line_starts_full = [
            norm.squash(l["text"], calibration=True) for l in lines]
        page_blob = norm.squash(
            " ".join(l["text"] for l in lines), calibration=True)
        for b in md_blocks_by_page.get(pno, []):
            key = b[:24]
            if len(key) < 14:
                continue
            if any(ls and (ls.startswith(key) or (len(ls) >= 6 and key.startswith(ls)))
                   for ls in line_starts_full):
                continue
            if key in page_blob:  # present, but only mid-line → split
                flags.append(_flag("ST2", pno, "major",
                                   {"kind": "block-starts-mid-line", "text": b[:60]}))

        # --- ST3: heading groups render as one heading
        groups, cur = [], None
        for l in lines:
            m_h = HEAD_NUM_ST.match(l["text"])
            is_head = (l["size"] >= 12.6
                       or (l["colors"] == {"#666666"} and m_h)
                       # deep headings (h5/h6): bold body-size lines led by a
                       # >=3-component section number — assemble's rule
                       or bool(m_h and m_h.group(1).count(".") >= 2 and l["bold"]))
            # wrapped continuation: an unnumbered line hugging the heading
            # above it (title-wrap pitch < 6pt; body sits >= 8pt below) with
            # the SAME style profile is the heading's second line
            if (not is_head and cur
                    and (l["y0"] - cur["y1"]) < 6
                    and abs(l["size"] - cur["size"]) < 0.6
                    and l["colors"] == cur["colors"] and l["bold"] == cur["bold"]
                    and (l["colors"] == {"#666666"} or cur["bold"])):
                is_head = True
            if is_head:
                if cur and (l["y0"] - cur["y1"]) < 10 and abs(l["size"] - cur["size"]) < 0.6:
                    cur["text"] += " " + l["text"]
                    cur["y1"] = l["y1"]
                else:
                    if cur:
                        groups.append(cur)
                    cur = dict(l)
            else:
                if cur:
                    groups.append(cur)
                cur = None
        if cur:
            groups.append(cur)
        heads = [h for p in (pno - 1, pno, pno + 1) for h in md_heads_by_page.get(p, [])]
        # a heading-STYLED line the PDF never bookmarked cannot be a markdown
        # heading (L2 binds every heading to an outline entry): with an
        # outline present, only bookmarked groups are owed one
        # — past the front matter
        undigit = lambda t: re.sub(r"\d", "", norm.squash(t, calibration=True))
        page_marks = ({undigit(o["title"]) for o in oracle_pages[pno - 1].get("outline", [])}
                      if has_outline else None)
        for g in groups:
            gsq = norm.squash(g["text"], calibration=True)
            if len(gsq) < 4:
                continue
            if (page_marks is not None and undigit(g["text"]) not in page_marks
                    and pno >= first_mark):
                continue
            # exact match only: prefix tolerance let split headings pass
            # (mutation testing, split-heading 0/6)
            if gsq not in heads:
                flags.append(_flag("ST3", pno, "major",
                                   {"kind": "heading-split-or-missing", "text": g["text"][:70]}))
    return flags


def tb2_cell_order(sections_text, oracle_pages, page_range, toc_pages) -> list[dict]:
    """Table-cell ORDER integrity (TB2, owner-requested 2026-08-14): a cell's
    text must appear as a CONTIGUOUS run of its page's span stream — a
    scrambled/flipped cell ('sample) MonitorBench Hard (n=60') can't. T1
    demotes table pages to minor and never sees traversal order; this is the
    mechanical md-only catcher for it. `sections_text` = [(name, raw md)].

    A cell is checked against three stream families (reading order, x0
    columns, coarse column regions) on its page, then the ±1-page split
    tolerance for seam-merged cells. Squash removes whitespace/hyphens (wrap
    joins), folds quote variants, strips tags and [^N] refs."""
    import html as _h

    def _sq(s: str) -> str:
        s = re.sub(r"<sup>\d+</sup>", "", s)   # orphan superscript digits
        s = re.sub(r"<[^>]+>", " ", s)
        s = _h.unescape(s)
        s = re.sub(r"\[\^\d+\]", "", s)
        s = s.translate(_TBFOLD)
        # quote glyphs dropped entirely: docling folds DOUBLE quotes to
        # SINGLE ('dramatic acceleration', the T1-owned residual class) and
        # TB2's charter is ORDER, not glyph fidelity
        s = re.sub(r"['\"]", "", s)
        # bullet glyphs are STRUCTURE, not order: a cell rendering its list
        # as <ul>/<li> carries no glyph while the span stream still does
        s = re.sub(r"[●•◦▪‣○■□]", "", s)
        return re.sub(r"[\s\-–—­​‌]+", "", s)

    streams_cache: dict[int, list[str]] = {}

    def _streams(pno: int) -> list[str]:
        if pno in streams_cache:
            return streams_cache[pno]
        spans = [s for s in oracle_pages[pno - 1]["spans"]
                 if s["text"].strip() and s["zone"] not in ("pagenum", "fnref")]
                # fnref digits ride INSIDE cell text in the stream
                # ('otherwise8 require') while the md cell strips its [^N]
        fams = []
        rd = sorted(spans, key=lambda s: (round((s["bbox"][1] + s["bbox"][3]) / 8),
                                          s["bbox"][0]))
        fams.append("".join(_sq(s["text"]) for s in rd))
        cl: dict[float, list] = {}
        for s in spans:
            k = next((k for k in cl if abs(k - s["bbox"][0]) <= 3), None)
            cl.setdefault(s["bbox"][0] if k is None else k, []).append(s)
        for col in cl.values():
            col.sort(key=lambda s: s["bbox"][1])
            fams.append("".join(_sq(s["text"]) for s in col))
        def _mid_line(mem):
            # an x0 cluster whose every span directly continues another span
            # on its own line (a bold lead ending mid-line, a link fragment)
            # is an intra-cell wrap position, not a column start — keeping
            # it as an edge severs the cell's run (11 false positives on
            # first calibration, all this class)
            for s in mem:
                sb = s["bbox"]
                if not any(o is not s
                           and sb[0] - 6 <= o["bbox"][2] <= sb[0] + 2
                           and min(o["bbox"][3], sb[3]) - max(o["bbox"][1], sb[1]) > 2
                           for o in spans):
                    return False
            return True

        edges = sorted(k for k, mem in cl.items()
                       if len(mem) >= 3 and not _mid_line(mem))
        # ALL-PAIRS x-intervals as stream families: a single page-wide
        # bucketing lets body-prose columns (bullet tiers at 90/108)
        # fragment a table's column region — but for the true column there
        # is always SOME [left, right) window holding exactly its spans
        for i in range(len(edges)):
            rights = [edges[j] - 2 for j in range(i + 1, len(edges))] + [1e9]
            for r in rights:
                mem = [s for s in spans if edges[i] - 2 <= s["bbox"][0] < r]
                if len(mem) < 2:
                    continue
                mem.sort(key=lambda s: (round((s["bbox"][1] + s["bbox"][3]) / 8),
                                        s["bbox"][0]))
                fams.append("".join(_sq(s["text"]) for s in mem))
        streams_cache[pno] = fams
        return fams

    def _found(sq: str, pno: int) -> bool:
        if any(sq in f for f in _streams(pno)):
            return True
        # seam-merged cell: a prefix on this page, the suffix on a neighbor
        for nb in (pno + 1, pno - 1):
            if not (0 < nb <= len(oracle_pages)) or nb in toc_pages:
                continue
            here, there = _streams(pno), _streams(nb)
            for cut in range(6, len(sq) - 5):
                if any(sq[:cut] in f for f in here) and any(sq[cut:] in f for f in there):
                    return True
        return False

    flags = []
    for name, text in sections_text:
        h = re.search(r"pages (\d+)-(\d+)", text)
        cur = int(h.group(1)) if h else 0
        for tm in re.finditer(r"<!--\s*p\.(\d+)\s*-->|<table.*?</table>", text, re.S):
            if tm.group(1):
                cur = int(tm.group(1))
                continue
            tbl = tm.group(0)
            # a SEAM table (embedded page markers = cross-page merge) holds
            # cells legitimately assembled from two pages; twin phrases can
            # defeat the one-cut split proof, so its cells are ADVISORS
            # (minor) — the seam auditor owns that construct. Single-page
            # tables (where the p.80 scramble lived) stay gated (major).
            seam = "<!-- p." in tbl
            tcur = trow = cur
            for m in re.finditer(r"<tr>|<!--\s*p\.(\d+)\s*-->|<t[hd][^>]*>(.*?)</t[hd]>", tbl, re.S):
                if m.group(0) == "<tr>":
                    trow = tcur      # the page this row starts on
                    continue
                if m.group(1):
                    tcur = int(m.group(1))
                    continue
                cell = m.group(2)
                if "<!-- p." in cell:
                    # marker mid-cell: skip the split cell, but ADVANCE the
                    # page tracker so later cells attribute correctly
                    tcur = max(int(n) for n in re.findall(r"<!--\s*p\.(\d+)\s*-->", cell))
                    continue
                sq = _sq(cell)
                if len(sq) < 14 or not re.search(r"[A-Za-z]{4}", sq):
                    continue
                if tcur in toc_pages or not (0 < tcur <= len(oracle_pages)):
                    continue
                if tcur not in page_range:
                    continue
                # a cell beside the one a page break cut may itself have begun
                # on the row's first page
                if not any(_found(sq, p) for p in {tcur, trow}):
                    plain = re.sub(r"<[^>]+>", " ", cell)
                    flags.append(_flag("TB2", tcur, "minor" if seam else "major",
                                       {"kind": "cell-order", "seam": seam,
                                        "section": name,
                                        "cell": plain.strip()[:80]}))
            cur = tcur
    return flags


_TBFOLD = str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'", "‚": ",",
                         "‑": "-", " ": " ", "×": "x"})


def fn1_footnotes(sections, oracle_pages, page_range, toc_pages) -> list[dict]:
    """Footnote refs and bodies present (FN1), global — sections share boundary
    pages, so per-section ranges double-count. Count-level for v0."""
    flags = []
    o_refs = []
    for pno in page_range:
        if pno in toc_pages or pno > len(oracle_pages):
            continue
        for s in oracle_pages[pno - 1]["spans"]:
            if s["zone"] == "fnref":
                if s.get("power"):       # 'τ²', no mark at all
                    continue
                if s.get("orphan"):
                    # oracle-tagged: no def anywhere in the source document —
                    # a source artifact (cf. source-defect-unresolvable-dest);
                    # rendered as a plain superscript, excluded from counts
                    flags.append(_flag("FN1", pno, "minor",
                                       {"kind": "source-defect-orphan-ref",
                                        "n": s["text"].strip()}))
                    continue
                o_refs.append((s["text"].strip(), pno))
    md_refs = sum(len(sec.fn_refs) for sec in sections)
    if len(o_refs) != md_refs:
        flags.append(_flag("FN1", 0, "major",
                           {"oracle_refs": len(o_refs), "md_refs": md_refs,
                            "oracle_ref_details": o_refs[:10]}))
    for sec in sections:
        defs = sec.fn_defs
        for n, pg in sec.fn_refs:
            if n not in defs:
                flags.append(_flag("FN1", pg, "major", {"kind": "ref-without-def", "n": n, "section": sec.name}))

    # body-text equality per footnote number (mutation-testing gap 2):
    # footnote bodies are excluded from T1's main stream, so edits inside them
    # are invisible without this check
    oracle_fns: dict[int, str] = {}
    fn_page: dict[int, int] = {}
    for pno in page_range:
        if pno in toc_pages or pno > len(oracle_pages):
            continue
        items = list((oracle_pages[pno - 1].get("footnotes") or {}).items())
        # "cont" = cross-page tail of the previous page's last footnote;
        # numbers ascend through the document, so that's the current max
        for n, t in sorted(items, key=lambda kv: str(kv[0]) != "cont"):
            if str(n) == "cont":
                if oracle_fns:
                    oracle_fns[max(oracle_fns)] += " " + t
                continue
            n = int(n)
            oracle_fns[n] = oracle_fns.get(n, "") + " " + t
            fn_page.setdefault(n, pno)
    md_defs: dict[int, str] = {}
    collisions = set()
    for sec in sections:
        for n, t in sec.fn_defs.items():
            collisions.add(n) if n in md_defs else md_defs.setdefault(n, t)
    for n, t in oracle_fns.items():
        if n in collisions:
            continue
        if n not in md_defs:
            flags.append(_flag("FN1", fn_page[n], "major", {"kind": "body-without-def", "n": n}))
        elif (norm.squash(md_defs[n], calibration=False).replace("*", "")
              != norm.squash(t, calibration=False).replace("*", "")):
            # ADVISORY (minor) until the oracle's footnote-boundary detection
            # is hardened: stacked footnotes can glue (n=16/17 on p.114 — md
            # verified correct there). Semantic-critical local changes are
            # still major: a boundary caveat cannot make a changed number or
            # deleted negation safe.
            oracle_tokens = norm.tokens(t, calibration=False)
            md_tokens = norm.tokens(md_defs[n], calibration=False)
            critical = critical_tokens.changed_classes(
                oracle_tokens, md_tokens)
            severity = "major" if critical else "minor"
            oracle_text = t.strip()
            md_text = md_defs[n].strip()
            detail = {
                "kind": "body-text-mismatch",
                "n": n,
                "oracle": oracle_text[:80],
                "md": md_text[:80],
                "oracle_n_tokens": len(oracle_tokens),
                "md_n_tokens": len(md_tokens),
                "oracle_sha256": hashlib.sha256(
                    oracle_text.encode("utf-8")).hexdigest(),
                "md_sha256": hashlib.sha256(
                    md_text.encode("utf-8")).hexdigest(),
            }
            if critical:
                detail["critical_classes"] = critical
            flags.append(_flag("FN1", fn_page[n], severity, detail))
    return flags
