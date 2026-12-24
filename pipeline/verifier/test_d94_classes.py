"""Classes added with Claude Opus 4.6 (D94), a browser's print: tables painted as
filled cells, a power that looks like a footnote mark, a letter from a fallback font,
code boxes and tables inside a message. Each test pairs the new behaviour with the
control that must not change."""

import sys
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "generate"))
sys.path.insert(0, str(HERE.parent))

import assemble  # noqa: E402
import columns  # noqa: E402
import mdproj  # noqa: E402
import norm  # noqa: E402
import oracle  # noqa: E402
import run  # noqa: E402
import serialize  # noqa: E402
import tables  # noqa: E402

from test_d92_classes import _line, _span  # noqa: E402

DARK, TINT = "#434343", "#e2decf"


class PowerTests(unittest.TestCase):
    def _page(self, base):
        return {"spans": [_span(base, 72, 100),
                          {**_span("2", 72 + 5 * len(base), 98, size=6.0), "zone": "fnref"}]}

    def test_a_digit_raised_on_a_lone_greek_letter_is_a_power(self):
        for base, power in (("2.7 τ ", True), ("τ", True), ("Claude Opus 4.6", False),
                            ("λόγος", False)):
            page = self._page(base)
            page["spans"][1]["bbox"][0] = page["spans"][0]["bbox"][2]
            oracle._mark_powers([page])
            self.assertEqual(power, bool(page["spans"][1].get("power")), base)

    def test_a_fallback_letter_belongs_to_the_word_it_opens(self):
        page = {"spans": [
            {**_span("τ", 77, 102, size=9), "font": "Times-Roman"},
            {**_span("²-bench (Retail)", 82, 100, size=12)},
            {**_span("a", 200, 100)}, {**_span("bc", 205, 100)}]}      # one font: two spans
        self.assertEqual(["τ²-bench (Retail)", "a", "bc"],
                         [s["text"] for s in tables._table_spans(page, [70, 90, 540, 130])])


class TableTests(unittest.TestCase):
    def test_a_drawn_rule_ends_a_wrapped_cell(self):
        chain = [_span("Row one", 72, 100), _span("Row two", 72, 114)]
        rule = [60, 112.5, 540, 113.5]
        self.assertEqual(2, len(tables._cut_at_rules(chain, [rule])))
        self.assertEqual(1, len(tables._cut_at_rules(chain, [])))
        self.assertEqual(1, len(tables._cut_at_rules(chain, [[200, 112.5, 540, 113.5]])))

    def test_each_cell_with_the_same_words_takes_its_own_note(self):
        ref = lambda y: {**_span("16", 132, y, size=6.0), "zone": "fnref"}  # noqa: E731
        page = {"spans": [_span("subset of 1M", 72, 100), ref(99),
                          _span("subset of 1M", 72, 160), ref(159)]}
        cell = "<tr><td>subset of 1M 16</td></tr>"
        noted = "<tr><td>subset of 1M<sup>[^16]</sup></td></tr>"
        self.assertEqual(noted * 2, tables._inject_fnrefs(cell * 2, [70, 90, 540, 200], page))

    def test_a_grouped_header_goes_on_over_the_page(self):
        head = ('<table><tbody><tr><td></td><th colspan="2">Ours</th><th colspan="2">Others</th></tr>'
                '<tr><th rowspan="2">A</th><td>1</td><td rowspan="2">2</td><td rowspan="2">3</td>'
                '<td rowspan="2">4</td></tr><tr><td>5</td></tr></tbody></table>')
        row = '<tr><th rowspan="2">B</th><td>1</td>{}</tr><tr><td>6</td></tr>'
        wrap = "<table><tbody>{}</tbody></table>".format
        same = wrap(row.format('<td rowspan="2">2</td>' * 3))
        wider = wrap(row.format('<td rowspan="2">2</td>' * 5))
        self.assertIn("<!-- p.31 -->", run._merge_tables(head, same, 31))
        self.assertIsNone(run._merge_tables(head, wider, 31))

    def test_a_header_with_a_note_is_still_on_its_band(self):
        page = {"spans": [_span("Evaluation", 72, 100), _span("Other models", 200, 100),
                          {**_span("10", 260, 99, size=6.0), "zone": "fnref"},
                          _span("Accuracy", 72, 140), _span("91%", 200, 140)],
                "fills": [{"color": DARK, "bbox": [70, 95, 540, 120]}]}
        row = "<tr><td>{}</td><td>{}</td></tr>".format
        html = row("Evaluation", "Other models<sup>[^10]</sup>") + row("Accuracy", "91%")
        with mock.patch.object(tables, "HEADER_FILLS", {DARK}):
            out = tables._promote_filled_header_rows(html, [70, 90, 540, 160], page)
        self.assertEqual("<tr><th>Evaluation</th><th>Other models<sup>[^10]</sup></th></tr>"
                         + row("Accuracy", "91%"), out)

    def test_touching_filled_cells_are_a_table(self):
        def page(gap):
            cells = [(DARK, 100, 120), (TINT, 120, 160), (TINT, 160 + gap, 200)]
            return {"fills": [{"color": c, "bbox": [x, y0, x + 200, y1]}
                              for c, y0, y1 in cells for x in (72, 272)]}
        self.assertEqual([[2, 2, 2]], [[len(r) for r in t] for t in columns._filled_rows(page(0))])
        self.assertEqual([2], [len(t) for t in columns._filled_rows(page(12))])
        lone = {"fills": [{"color": TINT, "bbox": [72, 100, 540, 200]},
                          {"color": TINT, "bbox": [72, 200, 540, 300]}]}
        self.assertEqual([], columns._filled_rows(lone))       # a message box, not cells


class BoxTests(unittest.TestCase):
    def test_an_arrow_from_another_font_does_not_end_the_code(self):
        green = "#188038"
        code = lambda t, x, font: {**_span(t, x, 100, color=green), "font": font}  # noqa: E731
        with mock.patch.object(assemble, "CODE_TEXT", {green}):
            arrow = _line(code("# empty ", 72, "RobotoMono"), code("→", 112, "Type3 (1 0 R)"),
                          code(" match", 117, "RobotoMono"))
            prose = _line(code("# empty ", 72, "RobotoMono"), code("so", 112, "Lora-Regular"))
            self.assertTrue(assemble._code_text_line(arrow))
            self.assertFalse(assemble._code_text_line(prose))

    def _code(self, **kw):
        line = {**_line({**_span("x = 1", 82, 100), "font": "RobotoMono"}), "mono": True}
        return {"type": "code", "lines": [line], "page": 1, "in_transcript": True, **kw}

    def test_a_code_box_alone_is_no_transcript(self):
        page = {"spans": [], "links": {"uri": [], "goto": []}, "fills": [], "boxes": []}
        para = {"type": "paragraph", "lines": [_line(_span("Original:", 72, 80))], "page": 1}
        turn = {"type": "turn", "role": "user", "lines": [_line(_span("Hello", 82, 60))], "page": 1}
        md = lambda blocks: serialize.serialize_blocks(blocks, 1, [page], {})[0]  # noqa: E731
        self.assertNotIn("::::transcript", md([para, self._code()]))
        self.assertIn("::::transcript", md([turn, self._code()]))
        caption = {"type": "caption", "lines": [_line(_span("[Transcript 1]", 72, 120))], "page": 1}
        self.assertIn("::::transcript", md([para, self._code(), caption]))


    def test_a_label_on_top_of_its_own_box_opens_a_message(self):
        box = "#efefef"
        page = {"boxes": [{"color": box, "bbox": [77, 114, 534, 200]}]}
        with mock.patch.object(assemble, "QUOTE_BOXES", {box}):
            label = lambda t, y, bold=True: _line(_span(t, 78, y, size=13, bold=bold))  # noqa: E731
            self.assertTrue(assemble._titles_box(label("Oracle explanation:", 100), page))
            self.assertFalse(assemble._titles_box(label("Oracle explanation:", 60), page))
            self.assertFalse(assemble._titles_box(label("Oracle explanation:", 120), page))
            self.assertFalse(assemble._titles_box(label("Oracle explanation:", 100, False), page))

    def test_an_item_cut_after_a_sentence_goes_on_where_the_line_was_full(self):
        def blocks(end):
            lines = [{**_line(_span("x" * 88, 108, 640))}, _line(_span("y" * end + ".", 108, 655))]
            return [{"type": "item", "lines": lines, "page": 1, "marker_x0": 90},
                    {"type": "paragraph", "lines": [_line(_span("Our graphs", 108, 72))], "page": 2}]
        self.assertEqual(1, len(run.stitch(blocks(86), printed=True)))
        self.assertEqual(2, len(run.stitch(blocks(86))))             # tags decide there
        self.assertEqual(2, len(run.stitch(blocks(40), printed=True)))


class ProjectionTests(unittest.TestCase):
    def test_a_fence_holds_no_emphasis(self):
        text = "```\nf1 = 2 * (recall * precision)\n```\n\nand *this* is"
        out = mdproj._clean_segment(text, mock.MagicMock(), 0)
        self.assertIn("2 * (recall * precision)", out)
        self.assertIn("and this is", out)


if __name__ == "__main__":
    unittest.main()
