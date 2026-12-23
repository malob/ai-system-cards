"""Draft a card's source-inventory.json for review (playbook step 4).

    CARD=vendor/slug uv run --with pymupdf==1.28.2 python <this file> [EXTRA_TOC_PAGE ...]

Writes the cover and contents-page exclusions, and prints what a person has to
judge: near-coincident duplicate draws, and images the PDF CROPS by more than a
tenth of their height or width (a cropped image is shown whole on the site, so
a chart the PDF cuts over two pages can appear twice: claude-sonnet-5-5
pp.90-91, claude-haiku-5-5 p.73). It never writes a figure exclusion, and it
refuses to overwrite an inventory that exists."""
import hashlib
import json
import sys
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "pipeline"), str(ROOT / "pipeline/verifier")]
import cardcfg  # noqa: E402
import source_inventory as si  # noqa: E402

REASON = {"cover": "reviewed PDF title and artwork cover; no archive body content",
          "toc": "reviewed PDF table-of-contents page"}


def crops(pdf):
    """(page, image rect, visible rect) of every image drawn under a clip."""
    for page in pymupdf.open(pdf):
        clips = []
        for d in page.get_drawings(extended=True):
            if d["type"] == "clip":
                clips.append(d["scissor"])
        for info in page.get_image_info():
            box = pymupdf.Rect(info["bbox"])
            inside = [c for c in clips if (c & box).get_area() > 0 and c in box + (-2, -2, 2, 2)
                      and c != page.rect]
            if inside:
                seen = max(inside, key=lambda c: c.get_area())
                if seen.height < 0.9 * box.height or seen.width < 0.9 * box.width:
                    yield page.number + 1, box, seen


def main():
    out = cardcfg.CARD / "source-inventory.json"
    pdf = cardcfg.CARD / "source.pdf"
    obs = si.observe_source(pdf)
    proposed, flags, _ = si.classify_page_dispositions(obs)
    kinds = {d.page: d.kind for d in proposed} | {int(a): "toc" for a in sys.argv[1:]}
    print("flags:", flags)
    print("excluded pages:", {p: k for p, k in kinds.items() if k in REASON})
    print("duplicate draws:", si.collapse_duplicate_draws(obs.raw_figures)[1])
    for page, box, seen in crops(pdf):
        print(f"cropped p.{page}: image {[round(v) for v in box]} shows {[round(v) for v in seen]}")
    if out.exists():
        sys.exit(f"{out} exists; not overwritten")
    out.write_text(json.dumps({
        "schema_version": 1, "observer_schema_version": 2,
        "pymupdf_version": pymupdf.__version__,
        "source_sha256": hashlib.sha256(pdf.read_bytes()).hexdigest(),
        "page_exclusions": [{"page": p.page, "kind": kinds[p.page], "reason": REASON[kinds[p.page]],
                             "observation": si._page_evidence(p)}
                            for p in obs.pages if kinds[p.page] in REASON],
        "figure_exclusions": []}, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
