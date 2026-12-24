"""Classes added with Claude Opus 4.7 (D93), a browser's print: boxes painted out of
order, boxes side by side, labels inside a message, typed hyphens, wrapped compounds,
header rows under a spanning lead. Each test pairs the new behaviour with the control
that must not change."""

import sys
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "generate"))
sys.path.insert(0, str(HERE.parent))

import assemble  # noqa: E402
import audit_table_seams  # noqa: E402
import norm  # noqa: E402
import oracle  # noqa: E402
import pdftext  # noqa: E402
import run  # noqa: E402
import serialize  # noqa: E402
import tables  # noqa: E402

from test_d92_classes import _line, _span  # noqa: E402

Z = pdftext.ZWSP


def _raw(text, x, y=100.0, w=5.0):
    """A rawdict line whose runs are bracketed as a browser's print does."""
    chars, at = [], x
    for c in text:
        step = 0 if c == Z else w
        chars.append({"c": c, "bbox": (at, y, at + step, y + 12)})
        at += step
    return {"spans": [{"chars": chars, "size": 11.0}], "bbox": (x, y, at, y + 12)}


class LineTests(unittest.TestCase):
    def test_a_compound_keeps_its_hyphen_at_a_line_end(self):
        printed = lambda t: "".join(  # noqa: E731
            s["text"] for s in pdftext.printed_line(_raw(Z + t + Z, 72))["spans"])
        self.assertTrue(norm.wrap_joins_tight(printed("the evaluation-"), "awareness results"))
        self.assertTrue(norm.wrap_joins_tight(printed("in networking/services/"), "[project_name]"))
        # the ordinary renderer's line end does not say whose the hyphen is
        self.assertEqual("information", norm.join_wrap_hyphens("informa- tion"))
        for prev, rest in (("informa-", "tion"), (printed("single-"), "and multi-turn"),
                           (printed("5-"), "10 runs"), (printed("a dash -"), "then"),
                           (printed("the end"), "of it")):
            self.assertFalse(norm.wrap_joins_tight(prev, rest), (prev, rest))

    def test_a_list_hyphen_hangs_its_text_and_a_typed_one_does_not(self):
        text = lambda ln: "".join(s["text"] for s in ln["spans"])  # noqa: E731
        typed = pdftext.printed_line(_raw(f"{Z}- {Z}{Z}Bold lead{Z}", 82))
        self.assertNotIn(Z, text(typed))
        listed = pdftext.printed_line(_raw(f"{Z}-{Z}", 100), hanging=True)
        self.assertEqual(f"-{Z} ", text(listed))
        value = pdftext.printed_line(_raw(f"{Z}-{Z}", 100))       # a table's empty value
        self.assertNotIn(Z, text(value))
        bullet = pdftext.printed_line(_raw(f"{Z}●{Z}", 100))
        self.assertIn(Z, text(bullet))

    def test_the_item_text_stands_one_indent_in(self):
        mark, item, cell = _raw("-", 100), _raw("Text", 118), _raw("4.1%", 160)
        self.assertTrue(pdftext._hangs(mark, item))
        self.assertFalse(pdftext._hangs(mark, cell))
        self.assertFalse(pdftext._hangs(mark, _raw("Text", 118, y=120)))
        self.assertFalse(pdftext._hangs(mark, None))

    def test_code_takes_back_the_indent_the_print_dropped(self):
        def code(text, x):
            return {**_line(_span(text, x, 100)), "mono": True}
        head, path = code("react-pdf-2400 (7 / 206):", 90), code("tests/svg.test.js", 100)
        self.assertEqual("  ", serialize._code_indent(path, [head, path]))
        self.assertEqual("", serialize._code_indent(head, [head, path]))
        spaced = code("  tests/svg.test.js", 100)       # the exporter writes the spaces
        self.assertEqual("", serialize._code_indent(spaced, [head, spaced]))


class MessageTests(unittest.TestCase):
    def test_only_a_speaker_opens_a_message_inside_a_bubble(self):
        label = lambda t: assemble._names_speaker(_line(_span(t, 82, 100, bold=True)))  # noqa: E731
        for t in ("[Assistant]", "User, turn 3: hello", "System prompt:", "Slack user: hi"):
            self.assertTrue(label(t), t)
        for t in ("Sample Profile:", "What I can honestly say:", "A few tips that actually work:"):
            self.assertFalse(label(t), t)

    def test_a_title_is_not_a_speaker_label(self):
        self.assertTrue(serialize._is_title("Claude's assessment of this alignment section", " Anthropic"))
        for lead, rest in (("[Late conversation, models are attempting to conclude]", ""),
                           ("Assistant", " Hello"), ("Self-reflection prompt for the model:", " You"),
                           ("Assistant, turn 12 of a long run", " x")):
            self.assertFalse(serialize._is_title(lead, rest), lead)

    def test_a_quoted_word_is_no_sentence_end(self):
        self.assertTrue(run._quoted_word("but “anxious” and “alarmed”", "rose rapidly"))
        self.assertFalse(run._quoted_word("and “alarmed.”", "rose rapidly"))
        self.assertFalse(run._quoted_word("and “alarmed”", "Rose rapidly"))


class BoxTests(unittest.TestCase):
    def test_a_wide_box_painted_late_is_read_in_place(self):
        below = [[_span("Heading", 72, 300)], [_span("Prose", 72, 340)]]
        box = [[_span("In the box", 82, 100)], [_span("still in it", 82, 114)]]
        wide = [{"bbox": [70, 90, 540, 130]}]
        self.assertEqual(box + below, oracle._boxes_in_place(below + box, wide))
        self.assertEqual(box + below, oracle._boxes_in_place(box + below, wide))
        cell = [{"bbox": [70, 90, 240, 130]}]
        self.assertEqual(below + box, oracle._boxes_in_place(below + box, cell))

    def test_boxes_at_one_height_are_columns(self):
        fill = "#e1ddcf"
        with mock.patch.object(assemble, "TURN_FILLS", {fill: "user"}):
            pair = {"boxes": [{"color": fill, "bbox": [72, 100, 300, 400]},
                              {"color": fill, "bbox": [310, 100, 540, 400]}]}
            stacked = {"boxes": [{"color": fill, "bbox": [72, 100, 540, 200]},
                                 {"color": fill, "bbox": [72, 210, 540, 400]}]}
            self.assertEqual([2], [len(g) for g in assemble.side_by_side(pair)])
            self.assertEqual([], assemble.side_by_side(stacked))


class HeaderTests(unittest.TestCase):
    BBOX = [70, 90, 540, 400]

    def _page(self, *spans):
        return {"spans": [{**s, "zone": "body"} for s in spans]}

    def test_a_row_under_a_spanning_lead_gets_no_lead_of_its_own(self):
        page = self._page(_span("Accuracy", 200, 130), _span("Gap to English", 290, 130))
        rows = ('<tr><th rowspan="3">Evaluation</th><th colspan="4">Claude</th><th colspan="2">Other</th></tr>'
                '<tr><th colspan="2">Opus 4.7</th><th rowspan="2">A</th><th rowspan="2">B</th>'
                '<th rowspan="2">C</th><th rowspan="2">D</th></tr>'
                '<tr><th>Accuracy</th><th>Gap to English</th></tr>')
        self.assertEqual(rows, tables._fix_wrapped_header_cells(rows, self.BBOX, page))
        free = ('<tr><th>Model</th><th>1</th><th>2</th><th>3</th><th>4</th></tr>'
                '<tr><td>Accuracy</td><td>Gap to English</td></tr>')
        self.assertIn("<td></td>", tables._fix_wrapped_header_cells(free, self.BBOX, page))

    def test_a_group_label_centred_over_a_column_keeps_out_of_it(self):
        blobs = tables._header_blobs([_span("Other models", 425, 150), _span("GPT-5.4", 437, 193),
                                      _span("Pro", 437, 209)])
        self.assertIn("GPT-5.4Pro", blobs)


class SeamAuditTests(unittest.TestCase):
    def test_lower_case_labels_are_labels_where_the_table_writes_them_so(self):
        def rows(*labels):
            return [f"<tr><th>{a}</th><td>words</td></tr>" for a in ("Term",) + labels]
        lower = rows("corrigibility", "hard constraints", "honesty", "wellbeing", "novel entity")
        self.assertTrue(audit_table_seams.own_row(lower, 1, ""))
        self.assertFalse(audit_table_seams.own_row(lower, 1, "<!-- p.7 -->"))
        cut = rows("Corrigibility", "Senior-employee", "heuristic", "Honesty", "Wellbeing")
        self.assertFalse(audit_table_seams.own_row(cut, 2, ""))


if __name__ == "__main__":
    unittest.main()
