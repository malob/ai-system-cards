"""Extract a card's figure images from its PDF → assets/figures/ + figures-map.json.

Run ONCE when onboarding a card. The figure map it writes is committed and read by
`generate/run.py` and `verifier/calibrate.py`; it is not part of every regen.

The raw-image dump is not scripted here (it needs poppler's `pdfimages`) — produce it
first, then run this:

    cd cards/<vendor>/<slug>
    pdfimages -p -png source.pdf assets/figures/raw          # raw-PPP-NNN.png images
    pdfimages -list source.pdf > extracted/images-list.txt # the image inventory
    uv run --with pillow --with pymupdf==1.28.2 python ../../../pipeline/generate/extract_figures.py

This renames each image to pPPP-K.png (page, k-th figure on that page), composites any
soft-mask (smask) as alpha, and writes extracted/figures-map.json (page → [filenames]).

The colours are PyMuPDF's: poppler reads a few samples differently (every JPEG,
gemini-4-argon pp.177/204/217, and an ICC-profiled title strip, claude-sonnet-5
p.81), and F3 binds each asset to the source authority's PyMuPDF-decoded pixels.
An image drawn in a colour space of its own keeps those pixels and carries its
profile, or a browser shows it duller than the PDF does (claude-opus-4-6 p.28).
"""
import io
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageCms, ImageStat

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cardcfg  # noqa: E402

REPO = cardcfg.REPO
CARD = cardcfg.CARD
figdir = CARD / "assets/figures"

rows = []
for line in (CARD / "extracted/images-list.txt").read_text().splitlines()[2:]:
    parts = line.split()
    if len(parts) < 16:
        continue
    rows.append({"page": int(parts[0]), "num": int(parts[1]), "type": parts[2],
                 "enc": parts[8], "xref": int(parts[10]), "objid": parts[11]})

_doc = None


def _mupdf_rgb(xref: int) -> Image.Image:
    """The image's samples exactly as PyMuPDF decodes them (F3's authority)."""
    global _doc
    import pymupdf
    if _doc is None:
        _doc = pymupdf.open(CARD / "source.pdf")
    pix = pymupdf.Pixmap(_doc, xref)
    if pix.colorspace is None or pix.colorspace.n != pymupdf.csRGB.n:
        pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    if pix.alpha:
        pix = pymupdf.Pixmap(pix, 0)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


def _own_profile(img: Image.Image, xref: int) -> bytes | None:
    """The image's ICC profile, where it is not sRGB in all but name."""
    kind, value = _doc.xref_get_key(xref, "ColorSpace")
    if kind == "xref":
        value = _doc.xref_object(int(value.split()[0]))
    ref = re.search(r"ICCBased (\d+)", value)
    icc = _doc.xref_stream(int(ref[1])) if ref else None
    if not icc or icc[16:20] != b"RGB ":
        return None
    shown = ImageCms.profileToProfile(
        img, ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile("sRGB"))
    return icc if max(ImageStat.Stat(ImageChops.difference(img, shown)).mean) > 1 else None


# images shown as the PDF crops them: declared in the source inventory, whose
# gate reads the visible pixels from the PDF itself (D95)
inventory = CARD / "source-inventory.json"
crops = {c["filename"]: c["pixels"] for c in
         (json.loads(inventory.read_text()).get("figure_crops", []) if inventory.exists() else [])}

mapping = {}
counters = {}
i = 0
while i < len(rows):
    r = rows[i]
    if r["type"] != "image":
        i += 1
        continue
    page = r["page"]
    counters[page] = counters.get(page, 0) + 1
    k = counters[page]
    dst = figdir / "p{:03d}-{}.png".format(page, k)
    smask = None
    if i + 1 < len(rows) and rows[i + 1]["type"] == "smask" and rows[i + 1]["objid"] == r["objid"]:
        smask = figdir / "raw-{:03d}-{:03d}.png".format(rows[i + 1]["page"], rows[i + 1]["num"])
    img = _mupdf_rgb(r["xref"])
    icc = _own_profile(img, r["xref"])
    if smask and smask.exists():
        alpha = Image.open(smask).convert("L").resize(img.size)
        img = img.convert("RGBA")
        img.putalpha(alpha)
        i += 1
    if dst.name in crops:
        img = img.crop(crops[dst.name])
    img.save(dst, **({"icc_profile": icc} if icc else {}))
    mapping.setdefault(str(page), []).append(dst.name)
    i += 1

(CARD / "extracted/figures-map.json").write_text(json.dumps(mapping, indent=1))
print("{} figures on {} pages".format(sum(len(v) for v in mapping.values()), len(mapping)))
