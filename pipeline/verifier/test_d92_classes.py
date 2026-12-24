"""Classes added with Claude Sonnet 5 (D92), the first Anthropic card printed from
a browser: headings known by weight and number, contents entries without leaders,
rows taken from the drawn grid, score tiers in a cell, two-size captions. Each test
pairs the new behaviour with the control that must not change."""

import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import pymupdf

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "generate"))
sys.path.insert(0, str(HERE.parent))

import assemble  # noqa: E402
import l2_links  # noqa: E402
import tables  # noqa: E402

GRAY, BLACK = "#666666", "#000000"
MANIFEST = ("headings:\n"
            f'  - {{size: 13, color: "{GRAY}", level: number}}\n'
            f'  - {{size: 11, color: "{BLACK}", bold: true, numbered: true, level: 5}}\n')


def _span(text, x, y, size=11.0, bold=False, color=BLACK, line=0):
    return {"text": text, "bbox": [x, y, x + 5 * len(text), y + size + 1], "size": size,
            "font": "Lora-Bold" if bold else "Lora-Regular", "color": color, "bold": bold,
            "italic": False, "super": False, "zone": "body", "line": line, "block": line}


def _line(*spans):
    pos, segs = 0, []
    for s in spans:
        segs.append((pos, pos + len(s["text"]), s))
        pos += len(s["text"])
    return {"text": "".join(s["text"] for s in spans), "segs": segs, "size": spans[0]["size"],
            "bbox": [spans[0]["bbox"][0], spans[0]["bbox"][1], spans[-1]["bbox"][2],
                     spans[0]["bbox"][3]]}


class HeadingTierTests(unittest.TestCase):
    TIERS = [{"size": 13.0, "color": GRAY, "italic": False, "bold": False,
              "numbered": False, "level": None},
             {"size": 11.0, "color": BLACK, "italic": False, "bold": True,
              "numbered": True, "level": 5}]

    def _tier(self, text, **kw):
        with mock.patch.object(assemble, "HEADING_TIERS", self.TIERS):
            return assemble._heading_tier(_line(_span(text, 72, 100, **kw)), {})

    def test_a_body_size_heading_needs_its_weight_and_its_number(self):
        self.assertIs(self.TIERS[1], self._tier("2.3.1.1 How it affects us", bold=True))
        self.assertIsNone(self._tier("2.3.1.1 How it affects us"))
        self.assertIsNone(self._tier("Results. On the long form", bold=True))
        self.assertIsNone(self._tier("2.3 percent of runs", bold=True))

    def test_the_gate_reads_the_same_tiers(self):
        doc = pymupdf.open()
        doc.new_page()
        page = doc.new_page()
        gray = (0.4, 0.4, 0.4)
        page.insert_text((72, 100), "6.1 Overview", fontsize=13, color=gray)
        page.insert_text((72, 140), "6.4.4 Metrics of its own", fontsize=13, color=gray)
        page.insert_text((72, 156), "initiative", fontsize=13, color=gray)
        page.insert_text((72, 190), "2.3.1.1 A bold head", fontsize=11, fontname="hebo")
        page.insert_text((72, 220), "A bold lead", fontsize=11, fontname="hebo")
        page.insert_text((72, 250), "2.3.1.1 cited in a sentence", fontsize=11)
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / "style-manifest.yaml"
            manifest.write_text(MANIFEST)
            items = l2_links._printed_outline(doc, l2_links._heading_tiers(manifest))
        self.assertEqual([(3, "6.1 Overview"), (4, "6.4.4 Metrics of its own initiative"),
                          (5, "2.3.1.1 A bold head")],
                         [(i.level, i.title) for i in items])


class ContentsTests(unittest.TestCase):
    def test_an_entry_without_leaders_counts_on_a_contents_page_only(self):
        def ann(text, dest, page):
            return SimpleNamespace(anchor=text, dest_page=dest, page=page)
        entries = l2_links._contents(None, [
            ann("2.1 Model training 12", 12, 5),
            ann("Section 2.3 of 2026", 14, 5),      # the number is not its page
            ann("Table 12", 12, 40)], {5, 6})       # a link in the body
        self.assertEqual(((12, "2.1 Model training"),), entries)

    def test_the_contents_pages_come_from_the_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest = Path(tmp) / "style-manifest.yaml"
            self.assertEqual(set(), l2_links._toc_pages(manifest))
            manifest.write_text("document:\n  toc_pages: [5, 6]\n")
            self.assertEqual({5, 6}, l2_links._toc_pages(manifest))


class DrawnRowTests(unittest.TestCase):
    @staticmethod
    def _table(*rows):
        return "<table>" + "".join(
            "<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table>"

    def test_words_read_into_the_wrong_cells_take_the_drawn_ones(self):
        good, drawn = ("Opus", "89%", "96%"), ("Claude Mythos 5", "89% (± 5%)", "N/A")
        self.assertEqual(self._table(good, drawn), tables._rows_from_grid(
            self._table(good, ("5 89%", "(± 5%)", "Claude Mythos N/A")),
            self._table(good, drawn)))

    def test_a_drawn_row_that_empties_a_cell_or_changes_words_is_not_used(self):
        doc = self._table(("Internal models", "Internal-only", "Variety of uses"))
        for drawn in (("Internal models", "", "Internal-only Variety of uses"),
                      ("Internal models", "Internal-only", "Variety of use")):
            self.assertEqual(doc, tables._rows_from_grid(doc, self._table(drawn)))


class ScoreTierTests(unittest.TestCase):
    def _cell(self, spans, text):
        spans = [_span("BrowseComp", 72, 100, bold=True), *spans]
        page = {"spans": spans, "links": {"uri": [], "goto": []}, "underlines": [],
                "pills": [], "rules": [], "fills": [], "boxes": [], "hrules": [], "vrules": []}
        return tables._restyle_cells(
            f"<table><tr><td>BrowseComp</td><td>{text}</td></tr></table>",
            [70, 95, 400, 170], page)

    def test_full_size_after_small_type_is_a_new_entry(self):
        html = self._cell([_span("84.7", 250, 100, bold=True),
                           _span("(single agent)", 250, 113, size=8.0),
                           _span("86.6", 250, 123, bold=True)], "84.7 (single agent) 86.6")
        self.assertIn("<small>(single agent)</small><br><b>86.6</b>", html)

    def test_a_wrap_in_one_size_stays_a_wrap(self):
        html = self._cell([_span("Attack success rate", 250, 100),
                           _span("with safeguards", 250, 113)],
                          "Attack success rate with safeguards")
        self.assertNotIn("<br>", html)


class CaptionTests(unittest.TestCase):
    def _blocks(self, second):
        spans = [_span("[Figure 8.7.A] Accuracy scores. ", 72, 100, size=9.0, bold=True),
                 _span("Both models were", 240, 100, size=10.0),
                 _span("evaluated internally.", 72, 114, size=second, line=1)]
        page = {"spans": spans, "links": {"uri": [], "goto": []}, "underlines": [],
                "pills": [], "rules": [], "fills": [], "strokes": [], "image_rects": [],
                "boxes": []}
        return [b["type"] for b in assemble.assemble_page(1, page, [], {})]

    def test_a_small_bold_lead_with_a_larger_body_is_one_caption(self):
        self.assertEqual(["caption"], self._blocks(10.0))
        self.assertEqual(["caption", "paragraph"], self._blocks(11.0))


if __name__ == "__main__":
    unittest.main()
