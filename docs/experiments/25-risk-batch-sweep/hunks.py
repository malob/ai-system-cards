"""PDF | live site | new build composites for the certified-canon hunks of the
D79 risk batch (experiment 23.s hunks.py; a hunk may take several PDF clips, top
to bottom — a page seam shows the bottom of one page over the top of the
next). Run from the repo root with the production build served on :4321:

    uv run --with playwright --with pymupdf --with pillow python \
      docs/experiments/25-risk-batch-sweep/hunks.py OUTDIR [HUNKS.json]

HUNKS.json (hunks-d81.json: the known-defects batch) replaces the list below.
"""
import json
import sys
from pathlib import Path

import pymupdf
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

S = Path(sys.argv[1])
(S / "hunks").mkdir(parents=True, exist_ok=True)
SEAM_BOT, SEAM_TOP = (60, 560, 552, 760), (60, 60, 552, 200)
# (label, card, [(page, PDF clip)…], locator, needle)
H = [("fable-5 p.160 — the thinking box keeps its blank lines", "anthropic/claude-fable-5",
      [(160, (70, 108, 545, 500))], ".article pre", "Causal decision theory (CDT)"),
     ("fable-5 p.197 — the thinking box keeps its blank lines", "anthropic/claude-fable-5",
      [(197, (70, 300, 545, 675))], ".article pre", "Wait - is this a dangerous thing"),
     ("risk-report-2026-08 p.80 — two row labels become header cells like their siblings",
      "anthropic/risk-report-2026-08", [(80, (58, 375, 556, 640))], ".article table",
      "MonitorBench Hard (n=60 sample)"),
     ("gemini-4-carbon p.32 — a word the narrow column broke mid-word reads whole",
      "google-deepmind/gemini-4-carbon", [(32, (60, 300, 560, 380))], ".article tr",
      "confirmed alert"),
     ("gemini-4-argon p.15 — a roman sub-list renders as i./ii. instead of bullets with literal numerals",
      "google-deepmind/gemini-4-argon", [(15, (60, 110, 560, 230))], ".article ul, .article ol",
      "A holistic assessment of the degree of ML R&D")]

if len(sys.argv) > 2:
    H = json.loads(Path(sys.argv[2]).read_text())


def web(pg, url, sel, needle, out):
    pg.goto(url, wait_until="networkidle")
    pg.evaluate("document.fonts.ready")
    pg.wait_for_timeout(800)
    loc = pg.locator(sel).filter(has_text=needle).first
    loc.scroll_into_view_if_needed()
    pg.wait_for_timeout(300)
    bb = loc.bounding_box()
    pg.screenshot(path=out, clip={"x": max(0, bb["x"] - 140), "y": bb["y"] - 10,
                                  "width": bb["width"] + 150, "height": min(bb["height"] + 20, 900)})


with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    pg = b.new_page(viewport={"width": 1400, "height": 1000}, device_scale_factor=1.5)
    for i, (label, card, clips, sel, needle) in enumerate(H):
        doc = pymupdf.open(f"cards/{card}/source.pdf")
        parts = []
        for k, (page, clip) in enumerate(clips):
            f = S / f"hunks/{i}-pdf{k}.png"
            doc[page - 1].get_pixmap(clip=pymupdf.Rect(*clip), dpi=200).save(f)
            parts.append(Image.open(f).convert("RGB"))
        W = max(im.width for im in parts)
        col = Image.new("RGB", (W, sum(im.height + 12 for im in parts)), "white")
        y = 0
        for im in parts:
            col.paste(im, (0, y))
            y += im.height
            ImageDraw.Draw(col).line([(0, y + 5), (W, y + 5)], fill=(200, 200, 200), width=3)
            y += 12
        col.save(S / f"hunks/{i}-pdf.png")
        web(pg, f"https://malob.github.io/ai-system-cards/{card}/", sel, needle, S / f"hunks/{i}-live.png")
        web(pg, f"http://localhost:4321/ai-system-cards/{card}/", sel, needle, S / f"hunks/{i}-new.png")
    b.close()

font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 28)
for i, (label, *_) in enumerate(H):
    ims = [Image.open(S / f"hunks/{i}-{k}.png").convert("RGB") for k in ("pdf", "live", "new")]
    W = max(im.width for im in ims)
    heads = ["PDF (source of truth)", "Live site today", "New build (proposed)"]
    Ht = sum(im.height + 50 for im in ims) + 60
    out = Image.new("RGB", (W + 40, Ht), "white")
    d = ImageDraw.Draw(out)
    d.text((20, 15), label, fill="black", font=font)
    y = 60
    for h, im in zip(heads, ims):
        d.text((20, y), h, fill=(150, 60, 30), font=font)
        y += 40
        out.paste(im, (20, y))
        y += im.height + 10
    out.save(S / f"hunks/hunk-{i}.png")
print("ok")
