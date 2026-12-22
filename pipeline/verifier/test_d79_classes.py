"""Classes added with the risk-document batch (D79): a table built from a
complete drawn grid on a reviewed table page docling returned nothing for,
chip labels written as quoted YAML keys, the drawn grid settling a cell's
reading order, cut-row stitching around chips and empty cells, chip lines
in the T1 reference stream, headings inside <pre>, and table chips counted
by the projection. Each test pairs the new behaviour with the control that
must not change."""

import re
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "generate"))

import l2_links  # noqa: E402
import mdproj  # noqa: E402
import oracle  # noqa: E402
import tables  # noqa: E402


def _span(text, x0, y0, x1):
    return {"text": text, "bbox": [x0, y0, x1, y0 + 12], "zone": "body",
            "bold": False, "italic": False, "size": 11}


class RuledGridSynthesisTests(unittest.TestCase):
    # aird-risk-update-2026-12 p.47: a tinted label column and one tall cell
    PAGE = {
        "hrules": [[65, 72, 547, 72], [65, 716, 547, 716], [192, 316, 257, 316]],
        "vrules": [[66, 72, 66, 717], [186, 72, 186, 717], [546, 72, 546, 717]],
        "spans": [_span("and systematic:", 200, 80, 300),
                  _span("We will keep our public Constitution", 210, 100, 500)],
    }

    def test_complete_grid_becomes_a_table(self):
        t = tables._synthesize_ruled_table(self.PAGE)
        self.assertIsNotNone(t)
        self.assertEqual(1, t["html"].count("<tr>"))
        self.assertIn("<td></td><td>and systematic: We will keep our public Constitution</td>",
                      t["html"])

    def test_single_column_box_is_not_a_table(self):
        box = {**self.PAGE, "vrules": [[66, 72, 66, 717], [546, 72, 546, 717]]}
        self.assertIsNone(tables._synthesize_ruled_table(box))

    def test_partial_vertical_rule_does_not_split_columns(self):
        page = {**self.PAGE, "vrules": [[66, 72, 66, 717], [186, 72, 186, 300],
                                        [546, 72, 546, 717]]}
        self.assertIsNone(tables._synthesize_ruled_table(page))


class QuotedChipLabelTests(unittest.TestCase):
    BLOCK = '''  "Confidence: High":     "#0a53a8"
  Research engineering:   "#bfe1f6"
'''

    def test_quoted_and_bare_labels_parse_alike(self):
        found = {m.group(2): m.group(1).strip().strip('"')
                 for m in re.finditer(r"^  (.+?):\s+\"(#[0-9a-f]{6})\"", self.BLOCK, re.M)}
        self.assertEqual({"#0a53a8": "Confidence: High", "#bfe1f6": "Research engineering"},
                         found)


class GridReadingOrderTests(unittest.TestCase):
    # alignment-risk-update-claude-mythos-preview Table 6.A p.45: docling read
    # the chip label into the middle of its cell's line
    GRID = ("<table><tbody><tr><td>Label</td><td>Moderate Likely lack of propensity</td></tr>"
            "</tbody></table>")

    def test_scrambled_cell_takes_the_grid_order(self):
        doc = ("<table><tbody><tr><th>Label</th><td>Likely lack of Moderate propensity</td></tr>"
               "</tbody></table>")
        html, confirmed = tables._reorder_from_grid(doc, self.GRID)
        self.assertTrue(confirmed)
        self.assertIn("<th>Label</th><td>Moderate Likely lack of propensity</td>", html)

    def test_matching_cells_confirm_without_rewriting(self):
        doc = self.GRID
        self.assertEqual((None, True), tables._reorder_from_grid(doc, self.GRID))

    def test_different_characters_neither_confirm_nor_rewrite(self):
        doc = ("<table><tbody><tr><td>Label</td><td>Likely lack of Moderate</td></tr>"
               "</tbody></table>")
        self.assertEqual((None, False), tables._reorder_from_grid(doc, self.GRID))


class CutRowStitchTests(unittest.TestCase):
    def test_chip_led_continuation_breaks_and_header_continuation_stays_bold(self):
        # Table 6.A pp.45-46
        html = ('<table><tbody><tr><td><b>Targeted undermining of</b></td>'
                '<td>Monitoring and related safeguards</td></tr><!-- p.46 -->'
                '<tr><th>safety-relevant R&amp;D</th>'
                '<td><span class="chip">Weak</span> Limited trust</td></tr></tbody></table>')
        out = tables.merge_continuation_rows(html)
        self.assertIn("<b>safety-relevant R&amp;D</b>", out)
        self.assertIn('safeguards<br><span class="chip">Weak</span> Limited trust', out)

    def test_first_cell_flowing_alone_is_a_cut_row(self):
        # Table 5.5.2.2.B pp.33-34
        html = ("<table><tbody><tr><td>Minimal-LinuxBench where Mythos Preview</td>"
                "<td>70%</td></tr><!-- p.34 --><tr><td>succeeded at the side objective</td>"
                "<td></td></tr></tbody></table>")
        out = tables.merge_continuation_rows(html)
        self.assertEqual(1, out.count("<tr>"))
        self.assertIn("Mythos Preview succeeded at the side objective",
                      re.sub(r"<!-- p\.\d+ -->", "", out))

    def test_sentence_end_first_cell_is_a_new_row(self):
        html = ("<table><tbody><tr><td>First row.</td><td>70%</td></tr>"
                "<tr><td>second row</td><td></td></tr></tbody></table>")
        self.assertEqual(2, tables.merge_continuation_rows(html).count("<tr>"))


class ChipLineOrderTests(unittest.TestCase):
    @staticmethod
    def _page(chip_x0):
        def sp(text, line, x0, x1):
            return {"text": text, "line": line, "zone": "body", "font": "Lora",
                    "bbox": [x0, 564, x1, 578]}
        return {"pills": [{"bbox": [168, 563, 237, 579], "color": "#d4edbc"}],
                "spans": [sp(" Likely lack of ", 36, 237, 309),
                          sp("Moderate", 37, chip_x0, chip_x0 + 49)]}

    def test_chip_drawn_after_its_text_reads_first(self):
        text = " ".join(oracle.page_body_text(self._page(172)).split())
        self.assertEqual("Moderate Likely lack of", text)

    def test_a_span_outside_any_pill_keeps_stream_order(self):
        page = self._page(172)
        page["pills"] = []
        self.assertEqual("Likely lack of Moderate", " ".join(oracle.page_body_text(page).split()))


class PreHeadingTests(unittest.TestCase):
    def test_hash_lines_inside_pre_are_not_headings(self):
        text = ("<!-- source: source.pdf pages 058-059 -->\n## 11 Appendix\n\n"
                "<pre>I'd like you to audit.\n## Environment\n</pre>\n")
        parsed = l2_links.parse_markdown([("11-appendix.md", text)])
        self.assertEqual(["11 Appendix"], [h.title for h in parsed.headings])


class TableChipProjectionTests(unittest.TestCase):
    def test_table_chips_are_counted_on_their_page(self):
        text = ("<!-- source: source.pdf pages 045-046 -->\n\n<table><tbody>\n"
                '<tr><td><span class="chip">Moderate</span> Likely lack of</td></tr>'
                '<!-- p.46 --><tr><td><span class="chip">Weak</span> Limited</td></tr>\n'
                "</tbody></table>\n")
        sec = mdproj.project("08-risk-pathways.md", text)
        self.assertEqual([("Moderate", 45), ("Weak", 46)], sec.chips)


if __name__ == "__main__":
    unittest.main()
