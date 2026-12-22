"""PDF-over-site composites for the known-defects walkthrough (2026-12-21).

Each item: a label, a card, PDF clips (page, rect in PDF points), and site
needles (text to find on the built page served at :4321; the screenshot is
cropped around the first occurrence, or the nth with 'nth'). Run from the
repo root with the production build served on :4321:

    uv run --with playwright --with pymupdf --with pillow python \\
      docs/experiments/25-risk-batch-sweep/walkthrough.py OUTDIR ID [ID…]
"""
import json
import os
import sys
from pathlib import Path

import pymupdf
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ITEMS = json.loads((Path(__file__).parent / "walkthrough.json").read_text())
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
WANT = sys.argv[2:]

FIND = r"""([needle, nth, above, below]) => {
  const w = document.createTreeWalker(document.querySelector('.article'), NodeFilter.SHOW_TEXT);
  let n, seen = 0;
  while ((n = w.nextNode())) {
    const i = n.data.indexOf(needle);
    if (i < 0) continue;
    if (seen++ < nth) continue;
    const r = document.createRange();
    r.setStart(n, i); r.setEnd(n, i + needle.length);
    n.parentElement.ownerDocument.documentElement.style.scrollBehavior = 'auto';
    window.scrollTo({top: r.getBoundingClientRect().top + window.scrollY - above - 60, behavior: 'instant'});
    const b = r.getBoundingClientRect();
    const col = document.querySelector('.article').getBoundingClientRect();
    return {x: Math.max(0, col.left - 120), y: Math.max(0, b.top - above),
            w: col.width + 240, h: above + below};
  }
  return null;
}"""


def shot(pg, url, needle, nth, above, below, out):
    pg.goto(url, wait_until="networkidle")
    pg.evaluate("document.fonts.ready")
    pg.add_style_tag(content=".masthead, header { position: static !important; } .progress { display: none !important; }")
    pg.wait_for_timeout(500)
    box = pg.evaluate(FIND, [needle, nth, above, below])
    if box is None:
        raise SystemExit(f"needle not found: {needle!r}")
    pg.wait_for_timeout(300)
    box = pg.evaluate(FIND, [needle, nth, above, below])
    w = min(box["w"], pg.viewport_size["width"] - box["x"])
    pg.screenshot(path=out,
                  clip={"x": box["x"], "y": box["y"], "width": w, "height": box["h"]})


font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 30)
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 1400, "height": 1100}, device_scale_factor=1.5)
    for it in ITEMS:
        if WANT and it["id"] not in WANT:
            continue
        doc = pymupdf.open(f"cards/{it['card']}/source.pdf")
        pdfs = []
        for page, rect in it["pdf"]:
            f = OUT / f"{it['id']}-pdf{len(pdfs)}.png"
            doc[page - 1].get_pixmap(clip=pymupdf.Rect(*rect), dpi=200).save(f)
            pdfs.append(Image.open(f).convert("RGB"))
        webs = []
        for k, (needle, nth, above, below) in enumerate(it.get("site_after" if os.environ.get("AFTER") else "site", it["site"])):
            f = OUT / f"{it['id']}-site{k}.png"
            shot(pg, f"http://localhost:4321/ai-system-cards/{it['card']}/", needle, nth, above, below, f)
            webs.append(Image.open(f).convert("RGB"))
        W = max(im.width for im in pdfs + webs) + 40
        H = 70 + sum(im.height + 20 for im in pdfs) + 50 + sum(im.height + 20 for im in webs) + 20
        out = Image.new("RGB", (W, H), "white")
        d = ImageDraw.Draw(out)
        d.text((20, 15), f"{it['id']} — {it['label']}", fill="black", font=font)
        y = 65
        d.text((20, y), "PDF", fill=(150, 60, 30), font=font)
        y += 40
        for im in pdfs:
            out.paste(im, (20, y))
            y += im.height + 20
        d.text((20, y), "Site", fill=(150, 60, 30), font=font)
        y += 40
        for im in webs:
            out.paste(im, (20, y))
            y += im.height + 20
        out.save(OUT / f"{it['id']}.png")
        print("wrote", OUT / f"{it['id']}.png")
    b.close()
