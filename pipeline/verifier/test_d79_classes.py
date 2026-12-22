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

import assemble  # noqa: E402
import l2_links  # noqa: E402
import mdproj  # noqa: E402
import oracle  # noqa: E402
import raw_footnotes as rf  # noqa: E402
import run  # noqa: E402
import serialize  # noqa: E402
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


class GridRehomeTests(unittest.TestCase):
    def test_text_moved_between_rows_of_a_column_is_rehomed(self):
        # aird-risk-update-2026-12 p.44: 'significantly reduced.' ends row 1
        doc = ("<table><tbody><tr><td></td><td>this threat would be</td></tr>"
               "<tr><td>Moving toward</td><td>significantly reduced. Version</td></tr></tbody></table>")
        grid = ("<table><tbody><tr><td></td><td>this threat would be significantly reduced.</td></tr>"
                "<tr><td>Moving toward</td><td>Version</td></tr></tbody></table>")
        html, confirmed = tables._reorder_from_grid(doc, grid)
        self.assertTrue(confirmed)
        self.assertIn("<td>this threat would be significantly reduced.</td>", html)

    def test_text_moved_across_columns_is_not(self):
        # a wrapped header label spills over a grid line (fable-5 p.53)
        doc = "<table><tbody><tr><th>Disambiguated accuracy (%)</th><th>Ambiguous accuracy (%)</th></tr></tbody></table>"
        grid = "<table><tbody><tr><td>Disambiguated accuracy</td><td>(%) Ambiguous accuracy (%)</td></tr></tbody></table>"
        self.assertEqual((None, False), tables._reorder_from_grid(doc, grid))

    def test_grid_with_an_extra_empty_column_is_adopted(self):
        # aird p.45: a page-long cut row whose tinted label cell is blank
        doc = "<table><tbody><tr><td>security (since AI systems</td></tr></tbody></table>"
        grid = "<table><tbody><tr><td></td><td>security (since AI \u200bsystems</td></tr></tbody></table>"
        self.assertTrue(tables._grid_adds_empty_cells(doc, grid))
        self.assertFalse(tables._grid_adds_empty_cells(doc, doc))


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

    def test_a_version_number_continues_a_name_but_a_list_number_does_not(self):
        # sabotage-risk-report-claude-opus-4-6 pp.43-44 vs gemini-4-argon's
        # 'Assumption' header over '1. Task-driven misalignment'
        cut = ("<table><tbody><tr><td>at or below Claude Opus</td><td>casts into doubt the</td></tr>"
               "<!-- p.44 --><tr><td>4.6’s capability level.</td><td>robustness of the audit</td></tr>"
               "</tbody></table>")
        self.assertEqual(1, tables.merge_continuation_rows(cut).count("<tr>"))
        header = ("<table><tbody><tr><th>Assumption</th><th>Basis</th></tr>"
                  "<tr><td>1. Task-driven misalignment</td><td>observed instances</td></tr>"
                  "</tbody></table>")
        self.assertEqual(2, tables.merge_continuation_rows(header).count("<tr>"))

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


class HeadingReferenceTests(unittest.TestCase):
    # risk-report-2026-02 p.64: '4 CB²⁴ weapons threat model 1'
    @staticmethod
    def _page(defs=("24",)):
        def sp(text, x0, y0, x1, y1, size):
            return {"text": text, "zone": "body", "size": size, "bbox": [x0, y0, x1, y1]}
        return {"footnotes": {n: "note" for n in defs},
                "spans": [sp("4 CB", 72.0, 140.2, 109.0, 162.6, 16.0),
                          sp("24", 109.0, 139.0, 120.8, 152.4, 9.6),
                          sp(" weapons threat model 1", 120.8, 140.2, 504.8, 162.6, 16.0)]}

    def test_raised_digits_the_page_defines_are_a_ref(self):
        pages = [self._page()]
        oracle._mark_unflagged_refs(pages)
        self.assertEqual("fnref", pages[0]["spans"][1]["zone"])

    def test_undefined_digits_stay_text(self):
        pages = [self._page(defs=("23",))]
        oracle._mark_unflagged_refs(pages)
        self.assertEqual("body", pages[0]["spans"][1]["zone"])

    def test_rf1_sees_the_same_raised_numeral(self):
        big = rf.RawSpan(" weapons", 16.0, 0, "Poppins", (120.8, 140.2, 504.8, 162.6))
        sup = rf.RawSpan("24", 9.6, 0, "Poppins", (109.0, 139.0, 120.8, 152.4))
        level = rf.RawSpan("24", 16.0, 0, "Poppins", (109.0, 140.2, 130.0, 162.6))
        self.assertTrue(rf._raised_beside(sup, (sup, big)))
        self.assertFalse(rf._raised_beside(level, (level, big)))

    def test_l2_binds_the_bookmark_by_printed_form(self):
        text = ("<!-- source: source.pdf pages 064-064 -->\n"
                "## 4 CB[^24] weapons threat model 1\n")
        h = l2_links.parse_markdown([("04.md", text)]).headings[0]
        self.assertEqual("4 CB weapons threat model 1", h.title)
        self.assertEqual("4 CB24 weapons threat model 1", h.printed_title)

    def test_l2_reads_a_raised_line_after_its_row_neighbour(self):
        line = lambda t, x0, y0, x1: l2_links.SourceLine(t, (x0, y0, x1, y0 + 22), 16.0, False)
        raised = line("24 weapons threat model", 109.0, 139.0, 504.8)
        lead = line("4 CB", 72.0, 140.2, 109.0)
        self.assertEqual([lead, raised], list(l2_links._reading_order((raised, lead))))


class LoneDefinitionMarkerTests(unittest.TestCase):
    # risk-report-2026-02 p.66: a 6pt '27' alone over its URL
    def test_marker_alone_over_its_note_opens_a_definition(self):
        marker = rf.RawLine(66, (rf.RawSpan("27", 6.0, 0, "Lora", (72.0, 681.4, 78.0, 689.1)),),
                            (72.0, 681.4, 78.0, 689.1))
        note = rf.RawLine(66, (rf.RawSpan("https://www.governance.ai/…", 10.0, 0, "Lora",
                                          (72.0, 694.4, 537.4, 707.2)),), (72.0, 694.4, 537.4, 707.2))
        self.assertEqual(27, rf._region_marker([marker, note], 0, 11.0, 72.0))
        far = rf.RawLine(66, note.spans, (72.0, 720.0, 537.4, 732.0))
        far = rf.RawLine(66, (rf.RawSpan(note.spans[0].text, 10.0, 0, "Lora",
                                         (72.0, 720.0, 537.4, 732.0)),), far.bbox)
        self.assertIsNone(rf._region_marker([marker, far], 0, 11.0, 72.0))


class SharedPageNoteTests(unittest.TestCase):
    def test_refs_are_read_from_block_spans(self):
        span = {"zone": "fnref", "text": "40"}
        blocks = [{"type": "paragraph", "lines": [{"segs": [(0, 2, span)]}]}]
        self.assertEqual({40}, run._fn_refs(blocks))


class BarQuoteTests(unittest.TestCase):
    # risk-report-2026-02 p.21: a lone #e2decf rule at x 107 beside quoted bullets
    LINE = {"bbox": [127.0, 560.0, 500.0, 574.0], "text": "● Claude Opus 4.6’s overall rate", "segs": []}

    def test_a_lone_left_rule_quotes_the_line(self):
        page = {"vrules": [[107.0, 555.0, 107.0, 717.0]], "hrules": [], "boxes": [], "fills": []}
        self.assertTrue(assemble._bar_quoted(self.LINE, page))

    def test_a_table_border_does_not(self):
        page = {"vrules": [[107.0, 555.0, 107.0, 717.0], [300.0, 555.0, 300.0, 717.0]],
                "hrules": [[107.0, 555.0, 300.0, 555.0]], "boxes": [], "fills": []}
        self.assertFalse(assemble._bar_quoted(self.LINE, page))


class StructuredFootnoteTests(unittest.TestCase):
    # risk-report-2026-02 fn 39: two lead-ins, each with its own list
    BLOCKS = [("para", 0, "Acceleration may increase risks of AI via:"),
              ("item", 0, "Reducing research"), ("item", 0, "Reducing iteration"),
              ("para", 0, "But it may also decrease risks of AI via:"),
              ("item", 0, "Preserving the lead")]

    def test_definition_uses_indented_blocks(self):
        md = serialize._fn_struct_def(39, self.BLOCKS)
        self.assertEqual(
            "[^39]: Acceleration may increase risks of AI via:\n\n"
            "    - Reducing research\n    - Reducing iteration\n\n"
            "    But it may also decrease risks of AI via:\n\n"
            "    - Preserving the lead\n\n", md)

    def test_both_parsers_read_the_whole_definition(self):
        md = serialize._fn_struct_def(39, self.BLOCKS) + "[^40]: Next note.\n"
        for rx in (mdproj.RE_FNDEF, rf._FN_DEFINITION):
            m = next(rx.finditer(md))
            self.assertIn("Preserving the lead", m.group(2))
            self.assertNotIn("Next note", m.group(2))

    def test_a_blank_line_before_unindented_text_ends_the_definition(self):
        md = "[^1]: Note.\n\nBody paragraph.\n"
        self.assertEqual("Note.", mdproj.RE_FNDEF.search(md).group(2))


if __name__ == "__main__":
    unittest.main()
