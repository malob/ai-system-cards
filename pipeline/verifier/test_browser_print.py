"""A browser's print of a Google Doc (D86; gemini-helium): dropped spaces, no
outline, no structure tags."""

import re
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
for p in (HERE, HERE.parent, HERE.parent / "generate"):
    sys.path.insert(0, str(p))

import pymupdf  # noqa: E402

import l2_links  # noqa: E402
import norm  # noqa: E402
import pdftext  # noqa: E402
import run  # noqa: E402
import tables  # noqa: E402

Z = "\u200b"


def _line(*runs, size=10.0):
    """A rawdict line: (text, x0) runs, 5pt a character, brackets zero-size."""
    chars = []
    for text, x in runs:
        for ch in text:
            w = 0 if ch == Z else 5
            chars.append({"c": ch, "bbox": (x, 0, x + w, 12)})
            x += w
    return {"spans": [{"size": size, "chars": chars}], "bbox": (0, 0, 1, 1)}


def _text(line):
    return "".join(s["text"] for s in pdftext.printed_line(line)["spans"])


class PrintedTextTests(unittest.TestCase):
    def test_a_gap_between_runs_is_a_space(self):
        self.assertEqual("Gemini Helium ", _text(_line((f"{Z}Gemini{Z}", 0), (f"{Z}Helium{Z}", 32.4))))

    def test_abutting_runs_stay_one_word(self):
        # a style change inside a word; a footnote numeral after its full stop
        self.assertEqual("benign ", _text(_line((f"{Z}b{Z}", 0), (f"{Z}enign{Z}", 5))))
        self.assertEqual("settings.3 ", _text(_line((f"{Z}settings.{Z}", 0), (f"{Z}3{Z}", 45))))

    def test_a_real_space_is_not_doubled(self):
        self.assertEqual("Section 2 ", _text(_line((f"{Z}Section{Z}", 0), (f" {Z}2{Z}", 35))))

    def test_a_list_marker_keeps_its_signature(self):
        # without it the ST gate counts no items at all (0 of 8 planted
        # item-to-paragraph errors caught)
        for line, text in ((_line((f"{Z}●{Z}", 0), (f" {Z}We{Z}", 5)), f"●{Z} We "),
                           (_line((f"{Z}1.{Z}", 0), (f" {Z}Ask.{Z}", 10)), f"1.{Z} Ask. ")):
            self.assertEqual(text, _text(line))
            self.assertRegex(_text(line), norm.LIST_MARKER)
        # a bullet drawn on a line of its own (p.7) still is one
        self.assertRegex(_text(_line((f"{Z}●{Z}", 0))), norm.LIST_MARKER)
        # a heading's number, or a lone dash, is not a marker
        self.assertNotIn(Z, _text(_line((f"{Z}2. Safety{Z}", 0), (f"{Z}and{Z}", 60))))
        self.assertNotIn(Z, _text(_line((f"{Z}-{Z}", 0))))

    def test_a_gap_without_a_run_boundary_is_kerning(self):
        self.assertEqual("AV ", _text(_line(("A", 0), ("V", 7))))

    def test_a_line_ends_in_a_space_unless_the_wrap_is_inside_a_word(self):
        # the author's own hyphen or slash there is marked (D93)
        self.assertEqual("out-of-" + Z, _text(_line((f"{Z}out-of-{Z}", 0))))
        self.assertEqual("https://x.y/" + Z, _text(_line((f"{Z}https://x.y/{Z}", 0))))

    def test_a_line_of_brackets_alone_is_nothing(self):
        self.assertIsNone(pdftext.printed_line(_line((Z + Z, 0))))

    def test_only_a_browser_print_is_touched(self):
        def doc(creator, producer):
            return SimpleNamespace(metadata={"creator": creator, "producer": producer})
        chrome = "Mozilla/5.0 (Macintosh) AppleWebKit/537.36 Chrome/160.0.0.0 Safari/537.36"
        self.assertTrue(pdftext.browser_print(doc(chrome, "Skia/PDF m160")))
        self.assertFalse(pdftext.browser_print(doc("", "Skia/PDF m160 Google Docs Renderer")))
        self.assertFalse(pdftext.browser_print(SimpleNamespace(metadata=None)))


class PrintedOutlineTests(unittest.TestCase):
    MANIFEST = ("headings:\n"
                '  - {size: 16, color: "#1a73e8", level: 3}   # \'2.1 …\'\n'
                '  - {size: 11, color: "#666666", italic: true, level: 6}\n')

    def _doc(self):
        doc = pymupdf.open()
        doc.new_page()
        page = doc.new_page()
        blue, gray = (26 / 255, 115 / 255, 232 / 255), (0.4, 0.4, 0.4)
        page.insert_text((72, 100), "2.1 Model Training", fontsize=16, color=blue)
        page.insert_text((72, 118), "and Evaluation", fontsize=16, color=blue)
        page.insert_text((72, 150), "Body text in blue", fontsize=11, color=blue)
        page.insert_text((72, 180), "Cyber Evaluations", fontsize=11, color=gray, fontname="heit")
        page.insert_text((72, 210), "Gray upright note", fontsize=11, color=gray)
        return doc

    def test_headings_are_read_from_their_styles(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / "style-manifest.yaml"
            manifest.write_text(self.MANIFEST)
            tiers = l2_links._heading_tiers(manifest)
        items = l2_links._printed_outline(self._doc(), tiers)
        self.assertEqual([(3, "2.1 Model Training and Evaluation", 2), (6, "Cyber Evaluations", 2)],
                         [(i.level, i.title, i.page) for i in items])

    def test_the_contents_page_must_agree(self):
        outline = (l2_links.OutlineItem(0, 3, (0,), "2.1 Model Training", 7, 72.0),)
        lines = ((),) * 7
        source = l2_links.SourceModel("/s.pdf", "a" * 64, (792.0,) * 7, lines, outline, (),
                                      ((7, "2.1 Model Training"), (7, "2.2 Safeguards")))
        _, flags = l2_links.accept_headings(source, SimpleNamespace(headings=[]))
        self.assertEqual(["2.2 Safeguards"], [f["detail"]["heading"] for f in flags
                                              if f["detail"]["kind"] == "contents-entry-unmatched"])

    def test_contents_entries_lose_their_leaders(self):
        def ann(text, page):
            return SimpleNamespace(anchor=text, dest_page=page, page=2)
        self.assertEqual(((7, "2.1 Model Training"),), l2_links._contents(None, [
            ann("2.1 Model Training" + "." * 40 + "6", 7), ann("Section 2", 7)]))


class DrawnTableTests(unittest.TestCase):
    @staticmethod
    def _span(text, x, y, w, **kw):
        return {"text": text, "bbox": [x, y, x + w, y + 12], "zone": "body", "size": 10.0,
                "bold": False, "italic": False, "color": "#101010", "font": "GoogleSans", **kw}

    def test_a_bordered_box_is_a_one_column_table(self):
        page = {"spans": [self._span("CCL Definition: harm", 80, 105, 200),
                          self._span("at scale.", 80, 118, 80),
                          self._span("CCL reached? No.", 80, 142, 150)],
                "vrules": [[72, 100, 72, 170], [540, 100, 540, 170]],
                "hrules": [[72, 100, 540, 100], [72, 170, 540, 170]]}
        out = tables._add_drawn_boxes([], page)
        self.assertEqual(["<table><tbody><tr><td>CCL Definition: harm at scale.<br><br>"
                          "CCL reached? No.</td></tr></tbody></table>"], [e["html"] for e in out])
        # a table already found there, or a third rule (columns), is not a box
        self.assertEqual(1, len(tables._add_drawn_boxes([{"bbox": [70, 98, 542, 172], "html": ""}], page)))
        page["vrules"].append([300, 100, 300, 170])
        self.assertEqual([], tables._add_drawn_boxes([], page))

    def test_a_cut_row_without_tags_is_rejoined_by_its_shape(self):
        def frag(page, *rows):
            html = "<table><tbody>" + "".join(
                "<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table>"
            return {"type": "table_html", "page": page, "html": html, "bbox": [72, 72, 540, 690],
                    "parts": [], "tag_rows": None, "browser_print": True}
        out = run.stitch([frag(13, ("Risk", "CCL", "Mitigations"), ("Loss of Control", "Not reached", "no testing or")),
                          frag(14, ("", "", "CCL-specific mitigations."), ("Stealth", "Not made", "We apply."))])
        self.assertEqual(1, len(out))
        rows = re.findall(r"<tr>.*?</tr>", out[0]["html"])
        self.assertEqual(3, len(rows))
        self.assertIn("no testing or<!-- p.14 --> CCL-specific mitigations.", rows[1])


if __name__ == "__main__":
    unittest.main()
