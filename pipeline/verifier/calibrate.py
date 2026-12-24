"""Verifier v0 calibration driver.

Run the gate invariants over v1's markdown at a given git ref, against the PDF
oracle. Usage (from repo root):

    uv run --with pymupdf python pipeline/verifier/calibrate.py WORKTREE
    uv run --with pymupdf python pipeline/verifier/calibrate.py f60899a
    ... [--sections 02a 06f] [--json out.json] [--samples 12]
"""

import argparse
import json
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import acceptance
import cardcfg
import dangling_footnotes
import invariants
import l2_links
import mdproj
import oracle
import raw_footnotes
import source_inventory

REPO = cardcfg.REPO
CARD = cardcfg.CARD
TOC_PAGES = cardcfg.TOC_PAGES
EXPECTED_PAGES = cardcfg.EXPECTED_PAGES  # 1 = cover (declared exclusion)


def _full_l2_enabled(section_prefixes=None, only_pages=None) -> bool:
    """L2 owns the complete source/output graph, never a partial projection."""
    return not section_prefixes and not only_pages


def _flags_for(sections, pages, figures_map, limited: bool, only_pages=None,
               sections_text=None, l2_flags=None,
               source_inventory_flags=None, raw_footnote_flags=None) -> list[dict]:
    # global streams — sections share boundary pages, so compare the whole doc.
    # Page 1 is a declared exclusion (cover art + title typography; trivially
    # eyeballable, no body text). p.2 is the changelog — verified like any page.
    md_tokens = [tp for sec in sections for tp in sec.tokens if tp[1] > 1]
    md_links = [l for sec in sections for l in sec.links]
    table_pages = set().union(*(sec.table_pages for sec in sections))
    table_pages |= {p + 1 for p in table_pages} | {p - 1 for p in table_pages}  # spill
    if limited:
        page_range = range(max(2, sections[0].page_start), sections[-1].page_end + 1)
    else:
        page_range = range(2, cardcfg.SOURCE_PAGES + 1)
    if only_pages is not None:
        # wave/partial mode: restrict the oracle range AND the md streams to the
        # generated pages, so ungenerated pages don't read as omissions
        page_range = [p for p in page_range if p in only_pages]
        md_tokens = [tp for tp in md_tokens if tp[1] in only_pages]
        md_links = [l for l in md_links if l[2] in only_pages]

    # chip vocabulary from the style manifest (label -> fill hex)
    import re as _re
    mtext = (CARD / "style-manifest.yaml").read_text()
    chips_block = _re.search(r"^chips:\n((?:  .+\n)+)", mtext, _re.MULTILINE)
    chip_colors, registry = {}, set()
    if chips_block:
        for m in _re.finditer(
            r"^  (.+?):\s+\"(#[0-9a-f]{6})\"",
            chips_block.group(1),
            _re.MULTILINE,
        ):
            # a quoted YAML key ('"Confidence: High"') — quotes aren't the label
            label = m.group(1).strip().strip('"')
            chip_colors[m.group(2)] = label
            registry.add(label)

    # S1 checks bold runs in every colour the manifest maps to body text
    tc_block = _re.search(r"^text_colors:\n((?:  .*\n|\n)+?)(?=^\S)", mtext, _re.MULTILINE)
    body_colors = frozenset(
        h.lower() for h, role in _re.findall(
            r'"(#[0-9a-fA-F]{6})":\s*\{role:\s*([a-z-]+)', tc_block.group(1) if tc_block else "")
        if role == "body") or frozenset({"#000000"})

    md_emphasis = [e for sec in sections for e in (sec.bolds + sec.headings + sec.turn_labels)]
    md_chips = [c for sec in sections for c in sec.chips]

    flags = []
    table_headers = {}
    for sec in sections:
        for p, heads in sec.table_headers.items():
            table_headers.setdefault(p, []).extend(heads)
    flags += invariants.settle_running_headers(
        invariants.t1_text(md_tokens, pages, page_range, TOC_PAGES, table_pages),
        table_headers)
    flags += invariants.l1_links(md_links, pages, page_range, TOC_PAGES, table_pages)
    flags += invariants.fn1_footnotes(sections, pages, page_range, TOC_PAGES)
    # Independent output-side closure: a definition with no reference is not a
    # usable footnote.  This catches F18 even when the shared source/body zoning
    # interpretation wrongly removes the same prose from both T1 projections.
    flags += dangling_footnotes.check(sections)
    flags += invariants.s1_bold(md_emphasis, pages, page_range, TOC_PAGES, table_pages,
                                body_colors=body_colors, chip_colors=chip_colors)
    flags += invariants.s2_chips(md_chips, pages, page_range, chip_colors, registry)
    flags += invariants.st_structure(sections, pages, page_range, TOC_PAGES, table_pages)
    if l2_flags:
        flags += list(l2_flags)
    if source_inventory_flags:
        flags += list(source_inventory_flags)
    if raw_footnote_flags:
        flags += list(raw_footnote_flags)
    if sections_text:
        # TB2 (owner-requested): table-cell ORDER integrity — a scrambled
        # cell can preserve T1's page-wide token sequence but remain visible
        # in the table's own cell projection.
        flags += [f for f in invariants.tb2_cell_order(sections_text, pages,
                                                       page_range, TOC_PAGES)
                  if only_pages is None or f["page"] in only_pages]
    if not limited and only_pages is None:
        flags += invariants.p1_markers(sections, EXPECTED_PAGES)
        flags += invariants.f1_figures(sections, figures_map)
    elif only_pages is not None:
        flags += [f for f in invariants.f1_figures(sections, figures_map) if f["page"] in only_pages]
    return invariants.pair_displacements(flags)


def _load_figures_map() -> dict:
    """figures-map with PDF double-draws collapsed: one image drawn TWICE
    into overlapping space (p.139 xref 828) extracts as two byte-identical
    adjacent files but the reader sees ONE figure — mirror of the
    generator's rect-overlap + content-identity dedupe. A repeat that another
    draw separates from its first (claude-haiku-5-5 p.73) is taken from the
    reviewed duplicate-draw exclusions, whose geometry and pixels F3 checks."""
    figures_map = json.loads((CARD / "extracted/figures-map.json").read_text())
    figdir = CARD / "assets/figures"
    inventory = CARD / "source-inventory.json"
    reviewed = {e.get("filename") for e in json.loads(inventory.read_text()).get("figure_exclusions", [])
                if e.get("kind") == "duplicate-draw"} if inventory.exists() else set()
    for p, files in figures_map.items():
        keep = []
        for f in files:
            if f in reviewed:
                continue
            if keep:
                a, b = figdir / keep[-1], figdir / f
                if a.exists() and b.exists() and a.read_bytes() == b.read_bytes():
                    continue
            keep.append(f)
        figures_map[p] = keep
    return figures_map


def _source_inventory_report() -> source_inventory.SourceInventoryReport:
    """Build independent page/figure expectations from the archived PDF.

    The raw generator figure map is passed only as a claim to challenge.  Do not
    use ``_load_figures_map`` here: that helper has already applied the
    generator-compatible duplicate-draw collapse this lane exists to verify.
    """
    raw_figure_map = json.loads(
        (CARD / "extracted/figures-map.json").read_text())
    return source_inventory.verify(
        CARD / "source.pdf",
        inventory=CARD / "source-inventory.json",
        claimed_toc_pages=TOC_PAGES,
        claimed_figure_map=raw_figure_map,
        figure_dir=CARD / "assets/figures",
    )


def _source_projection_artifact(
    canonical_sections_sha256: str,
) -> source_inventory.SourceProjectionArtifact:
    """Build the portable source -> final-DOM authority artifact.

    The canonical digest is produced by L2's exact filename/UTF-8 framing.  It
    is deliberately opaque here: source inventory must never parse Markdown.
    """
    return source_inventory.build_projection_artifact(
        CARD / "source.pdf",
        card_id=cardcfg.CARD_ID,
        inventory_path=CARD / "source-inventory.json",
        claimed_toc_pages=TOC_PAGES,
        figure_map_path=CARD / "extracted/figures-map.json",
        figure_dir=CARD / "assets/figures",
        canonical_sections_sha256=canonical_sections_sha256,
    )


@dataclass(frozen=True)
class SourceFacts:
    """What the gates read from the PDF, for repeated runs over one PDF.

    Section text cannot change any of it, so a caller that gates many versions
    of the sections against one unchanged source.pdf (the mutation suite) reads
    it once. Every other caller leaves it out and each gate reads the PDF
    afresh. Gates only read these facts; they never modify them.
    """

    oracle_pages: list[dict]
    l2_source: l2_links.SourceModel
    footnotes: raw_footnotes.RawObservation


def _raw_footnote_flags(sections_text, observation=None) -> list[dict]:
    """Run source-bound footnote authority with optional exact dispositions."""
    path = CARD / "source-footnote-dispositions.json"
    dispositions = None
    if path.exists():
        try:
            dispositions = json.loads(path.read_text())
        except (OSError, json.JSONDecodeError) as exc:
            return [{
                "invariant": "RF1",
                "page": 0,
                "severity": "major",
                "detail": {
                    "kind": "invalid-disposition-document",
                    "path": str(path),
                    "problem": str(exc),
                },
            }]
    return raw_footnotes.verify(
        CARD / "source.pdf", sections_text, dispositions=dispositions,
        observation=observation)


def _collect_source_inventory_flags(
    section_prefixes=None,
    prevalidated_source_inventory_flags: list[dict] | tuple[dict, ...] | None = None,
) -> list[dict] | None:
    """Return source-static flags, optionally reusing a validated result.

    Production callers omit the override and re-observe the PDF/map/assets on
    every gate. Mutation trials change only supplied section text, so their
    driver may validate this independent source lane once and reuse its exact
    immutable flags. Explicit ``[]`` is meaningful and must not trigger a
    second observation.
    """
    if not _full_l2_enabled(section_prefixes):
        return None
    if prevalidated_source_inventory_flags is not None:
        return list(prevalidated_source_inventory_flags)
    return list(_source_inventory_report().flags)


def collect_flags(ref: str, section_prefixes=None, *,
                  prevalidated_source_inventory_flags=None,
                  source_facts: SourceFacts | None = None) -> list[dict]:
    """Run all implemented invariants over the markdown at `ref` (git ref,
    WORKTREE, or an absolute dir). Returns the flag list.

    ``prevalidated_source_inventory_flags`` and ``source_facts`` are for
    repeated section-only mutation trials. The normal production default always
    observes source authority afresh.
    """
    pages = (source_facts.oracle_pages if source_facts
             else oracle.extract(CARD / "source.pdf", cache=cardcfg.ORACLE_CACHE))
    figures_map = _load_figures_map()

    sections, stexts = [], []
    for name, text in mdproj.sections_at_ref(REPO, ref):
        if section_prefixes and not any(name.startswith(p) for p in section_prefixes):
            continue
        sections.append(mdproj.project(name, text))
        stexts.append((name, text))
    # L2 needs the complete source/output link graph.  Partial generation and
    # page-filtered diagnostics deliberately do not run it.
    l2_report = (l2_links.verify(CARD / "source.pdf", stexts, TOC_PAGES,
                                 source=source_facts and source_facts.l2_source)
                 if _full_l2_enabled(section_prefixes) else None)
    inventory_flags = _collect_source_inventory_flags(
        section_prefixes, prevalidated_source_inventory_flags)
    rf1_flags = (_raw_footnote_flags(stexts, source_facts and source_facts.footnotes)
                 if _full_l2_enabled(section_prefixes) else None)
    return _flags_for(sections, pages, figures_map, bool(section_prefixes),
                      sections_text=stexts,
                      l2_flags=l2_report.flags if l2_report else None,
                      source_inventory_flags=inventory_flags,
                      raw_footnote_flags=rf1_flags)


def _apply_accepted(flags: list[dict], path: Path, *, require_all: bool):
    """Return (remaining flags, matched count, config error message or None)."""
    if not path.exists():
        return flags, 0, None
    try:
        document = json.loads(path.read_text())
        config = acceptance.parse_acceptances(document)
        result = acceptance.apply_acceptances(flags, config)
    except (OSError, json.JSONDecodeError, acceptance.AcceptanceConfigError) as exc:
        return flags, 0, str(exc)

    error = None
    if require_all:
        try:
            acceptance.reject_stale(result)
        except acceptance.AcceptanceConfigError as exc:
            error = str(exc)
    return result.flags, len(result.matched), error


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("ref", help="git ref for the markdown side, or WORKTREE")
    ap.add_argument("--sections", nargs="*", help="prefixes to limit to (e.g. 02a)")
    ap.add_argument("--json", type=Path)
    ap.add_argument("--l2-json", type=Path,
                    help="write the deterministic source/canonical L2 expectation artifact")
    ap.add_argument(
        "--source-projection-json",
        type=Path,
        help="write deterministic source authority for the final-DOM projection audit",
    )
    ap.add_argument("--samples", type=int, default=10)
    ap.add_argument("--only-pages", nargs="*", type=int,
                    help="restrict all checks to these source pages (for wave/partial runs)")
    ap.add_argument("--report-only", action="store_true",
                    help="report unsuppressed majors without failing (acceptance config errors still fail)")
    args = ap.parse_args(argv)

    pages = oracle.extract(CARD / "source.pdf", cache=cardcfg.ORACLE_CACHE)
    figures_map = _load_figures_map()

    sections, stexts = [], []
    for name, text in mdproj.sections_at_ref(REPO, args.ref):
        if args.sections and not any(name.startswith(p) for p in args.sections):
            continue
        sections.append(mdproj.project(name, text))
        stexts.append((name, text))

    l2_report = None
    if _full_l2_enabled(args.sections, args.only_pages):
        l2_report = l2_links.verify(CARD / "source.pdf", stexts, TOC_PAGES)
    inventory_report = None
    if _full_l2_enabled(args.sections, args.only_pages):
        inventory_report = _source_inventory_report()
    rf1_flags = None
    if _full_l2_enabled(args.sections, args.only_pages):
        rf1_flags = _raw_footnote_flags(stexts)
    flags = _flags_for(sections, pages, figures_map, bool(args.sections),
                       only_pages=set(args.only_pages) if args.only_pages else None,
                       sections_text=stexts,
                       l2_flags=l2_report.flags if l2_report else None,
                       source_inventory_flags=(inventory_report.flags
                                               if inventory_report else None),
                       raw_footnote_flags=rf1_flags)

    acc_path = CARD / "accepted.json"
    # A full current-card gate is also a check that every committed acceptance
    # still describes an observed flag. Historical/section/page runs see only a
    # slice of the document, so unmatched acceptances are expected there.
    require_all_acceptances = (args.ref == "WORKTREE"
                               and not args.sections and not args.only_pages)
    flags, n_acc, acceptance_error = _apply_accepted(
        flags, acc_path, require_all=require_all_acceptances)
    if n_acc:
        print(f"({n_acc} exact accepted major(s) suppressed — accepted.json)")
    if acceptance_error:
        print(f"ERROR: invalid acceptance configuration at {acc_path}: {acceptance_error}",
              file=sys.stderr)
    by_inv = Counter((f["invariant"], f["severity"]) for f in flags)
    print(f"\n=== verifier v0 @ {args.ref} — {len(sections)} sections ===")
    if l2_report:
        s = l2_report.stats
        print("  L2 exact  "
              f"{s['exact_destinations']}/{s['paired_logical_links']} paired; "
              f"{s['printed_heading_recoveries']} printed-heading recovery; "
              f"{s['unresolvable_source_links']} source-unresolvable; "
              f"{s['major_findings']} major")
    if inventory_report:
        s = inventory_report.stats
        print("  SRC inventory  "
              f"{s['content_pages']} required content pages; "
              f"{s['required_output_figures']} required rendered figures; "
              f"{len(inventory_report.flags)} major")
    for (inv, sev), n in sorted(by_inv.items()):
        print(f"{inv:>4} {sev:<6} {n}")

    for inv in ("T1", "L1", "L2", "S1", "S2", "S3", "ST1", "ST2", "ST3",
                "P1", "P2", "F1", "F3", "FN1", "RF1"):
        sample = [f for f in flags if f["invariant"] == inv and f["severity"] == "major"][: args.samples]
        if sample:
            print(f"\n--- {inv} major samples ---")
            for f in sample:
                print(f"p.{f['page']:<4} {json.dumps(f['detail'], ensure_ascii=False)[:220]}")

    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(flags, indent=1, ensure_ascii=False))
        print(f"\nwrote {args.json} ({len(flags)} flags)")
    if args.l2_json:
        if l2_report is None:
            print("ERROR: --l2-json requires a full unfiltered gate", file=sys.stderr)
            return 2
        args.l2_json.parent.mkdir(parents=True, exist_ok=True)
        args.l2_json.write_text(l2_report.to_json() + "\n")
        print(f"wrote {args.l2_json} ({len(l2_report.expected_links)} expectations)")
    projection_error = False
    if args.source_projection_json:
        if l2_report is None:
            print(
                "ERROR: --source-projection-json requires a full unfiltered gate",
                file=sys.stderr,
            )
            projection_error = True
        else:
            try:
                artifact = _source_projection_artifact(
                    l2_report.canonical_sections_sha256
                )
            except source_inventory.ProjectionArtifactError as error:
                print(f"ERROR: could not issue source projection: {error}", file=sys.stderr)
                projection_error = True
            else:
                args.source_projection_json.parent.mkdir(
                    parents=True, exist_ok=True
                )
                args.source_projection_json.write_text(artifact.to_json() + "\n")
                print(
                    f"wrote {args.source_projection_json} "
                    f"({len(artifact.as_dict()['events'])} DOM events)"
                )
    return acceptance.gate_exit_code(
        flags,
        report_only=args.report_only,
        config_error=acceptance_error is not None or projection_error,
    )


if __name__ == "__main__":
    raise SystemExit(main())
