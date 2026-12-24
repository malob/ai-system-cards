"""Classes added with Claude Mythos Preview (D91): table shapes from the PDF's
tags, bubbles at page cuts, verse and indents inside a turn, two links in one
span, and the seam audit's rows of their own. Each test pairs the new behaviour
with the control that must not change."""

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
import cellstruct  # noqa: E402
import invariants  # noqa: E402
import run  # noqa: E402
import serialize  # noqa: E402
import tables  # noqa: E402
import taggrid  # noqa: E402

USER, ASSISTANT = "#e2decf", "#faf9f5"


def _span(n, text, x0, y0, bold=False, font="Lora-Regular", color="#000000"):
    return {"text": text, "bbox": [x0, y0, x0 + 6 * len(text), y0 + 12], "size": 11.0,
            "font": font, "color": color, "bold": bold, "italic": False,
            "super": False, "zone": "body", "line": n, "block": n}


def _line(*spans):
    pos, segs = 0, []
    for s in spans:
        segs.append((pos, pos + len(s["text"]), s))
        pos += len(s["text"])
    return {"text": "".join(s["text"] for s in spans), "segs": segs, "size": 11.0,
            "bbox": [min(s["bbox"][0] for s in spans), spans[0]["bbox"][1],
                     max(s["bbox"][2] for s in spans), spans[0]["bbox"][3]],
            "mono": any(assemble._mono_font(s["font"]) for s in spans)}


def _page(spans, boxes=()):
    return {"spans": spans, "links": {"uri": [], "goto": []}, "underlines": [],
            "pills": [], "rules": [], "fills": [], "strokes": [], "image_rects": [],
            "boxes": [{"color": c, "bbox": b} for c, b in boxes]}


def _render(page):
    fills = {USER: "user", ASSISTANT: "assistant"}
    with mock.patch.multiple(assemble, TRANSCRIPT_BOXES=set(), TURN_FILLS=fills,
                             SUB_BOXES=set(), CODE_BOXES=set(),
                             _TURN_OR_TRANSCRIPT={USER, ASSISTANT}):
        blocks = assemble.assemble_page(1, page, [], {})
        return serialize.serialize_blocks(blocks, 0, [page], {})[0]


def _tagged(rows, first=0):
    """An oracle tag table: rows of cell texts, one line each."""
    return {"table": 7, "rows": [
        {"tr": first + r, "cells": [
            {"index": c, "paras": [{"lines": [(0, 10 * r, 50, 10 * r + 8, text)]}]}
            for c, text in enumerate(cells)]} for r, cells in enumerate(rows)]}


def _html(*rows):
    return "<table><tbody>" + "".join(f"<tr>{r}</tr>" for r in rows) + "</tbody></table>"


class TagGridTests(unittest.TestCase):
    # HLE over 'no tools' / 'with tools', under a header two columns wide
    GRID = {(0, 0): (0, 1, 2), (0, 1): (2, 1, 1),
            (1, 0): (0, 2, 1), (1, 1): (1, 1, 1), (1, 2): (2, 1, 1),
            (2, 0): (1, 1, 1), (2, 1): (2, 1, 1)}
    TAGS = [["Evaluation", "Claude"], ["HLE", "no tools", "1%"], ["with tools", "—"]]

    def _regrid(self, html, table, grid=None, bbox=None):
        with mock.patch.object(taggrid, "document_grid", return_value=grid or self.GRID):
            return taggrid.regrid(html, table, bbox)

    def test_spans_come_from_the_tags_and_text_stays(self):
        html = _html("<th>Evaluation</th><th></th><th>Claude</th>",
                     "<td><b>HLE</b></td><td>no tools</td><td>1%</td>",
                     "<td></td><td>with tools</td><td>—</td>")
        out = self._regrid(html, _tagged(self.TAGS))
        self.assertIn('<th colspan="2">Evaluation</th><th>Claude</th>', out)
        self.assertIn('<td rowspan="2"><b>HLE</b></td>', out)
        self.assertIn("<tr><td>with tools</td><td>—</td></tr>", out)

    def test_unaccounted_text_leaves_the_table_alone(self):
        html = _html("<th>Evaluation</th><th></th><th>Claude</th>",
                     "<td>HLE</td><td>no tools</td><td>2%</td>",
                     "<td></td><td>with tools</td><td>—</td>")
        self.assertEqual(html, self._regrid(html, _tagged(self.TAGS)))

    def test_header_scrambled_across_a_blank_corner(self):
        # Table 5.7.1.A: 'Claude Sonnet' | 'Claude Haiku 4.5' | '4.6'
        grid = {(r, c): (c, 1, 1) for r in range(2) for c in range(3)}
        tags = _tagged([["", "Claude Haiku 4.5", "Claude Sonnet 4.6"], ["Top", "1", "2"]])
        html = _html("<th>Claude Sonnet</th><th>Claude Haiku 4.5</th><th>4.6</th>",
                     "<td>Top</td><td>1</td><td>2</td>")
        self.assertIn("<th></th><th>Claude Haiku 4.5</th><th>Claude Sonnet 4.6</th>",
                      self._regrid(html, tags, grid))

    def test_label_from_the_page_before_keeps_an_empty_lead_per_row(self):
        html = _html("<td></td><td>no tools</td><td>1%</td>",
                     "<td></td><td>with tools</td><td>—</td>")
        grid = {**{(0, 0): (0, 3, 1), (0, 1): (1, 1, 1), (0, 2): (2, 1, 1)},
                **{(r, c): (c + 1, 1, 1) for r in (1, 2) for c in (0, 1)}}
        tags = _tagged([["no tools", "1%"], ["with tools", "—"]], first=1)
        self.assertEqual(html, self._regrid(html, tags, grid))

    def test_empty_column_between_two_boxes_is_not_added(self):
        # opus-4-8 p.14: two threshold boxes with a gap column between them
        html = _html("<td>Old</td><td>New</td>")
        grid = {(0, c): (c, 1, 1) for c in range(3)}
        self.assertEqual(html, self._regrid(html, _tagged([["Old", "", "New"]]), grid))

    def test_line_of_a_neighbour_filed_in_a_cell(self):
        tags = _tagged(self.TAGS)
        tags["rows"][2]["cells"][1]["paras"][0]["lines"].append(
            (0, 300, 50, 308, "prose from the page above"))
        html = _html("<th>Evaluation</th><th></th><th>Claude</th>",
                     "<td>HLE</td><td>no tools</td><td>1%</td>",
                     "<td></td><td>with tools</td><td>—</td>")
        self.assertEqual(html, self._regrid(html, tags))
        self.assertIn('rowspan="2"', self._regrid(html, tags, bbox=[0, 0, 100, 40]))


class TableTests(unittest.TestCase):
    def test_seam_audit_knows_a_row_of_its_own(self):
        rows = ["<tr><td>Top 3</td><td>alarmed +0.49</td></tr>",
                "<tr><td>Bottom 3</td><td>docile −0.52</td></tr>",
                "<tr><td></td><td>docile −0.52</td></tr>"]
        self.assertTrue(audit_table_seams.own_row(rows[:2], 0, ""))
        self.assertFalse(audit_table_seams.own_row(rows[:2], 0, "<!-- p.9 -->"))
        self.assertFalse(audit_table_seams.own_row([rows[0], rows[2]], 0, ""))
        spanned = ['<tr><td rowspan="2">HLE</td><td>no tools</td></tr>',
                   "<tr><td>with tools</td></tr>"]
        self.assertTrue(audit_table_seams.own_row(spanned, 0, ""))

    def test_header_with_an_ampersand(self):
        spans = [_span(0, "Model", 78, 120, True, color="#ffffff"),
                 _span(0, "Dual-use & benign (%)", 391, 120, True, color="#ffffff")]
        html = _html("<td><b>Model</b></td><td><b>Dual-use &amp; benign (%)</b></td>")
        with mock.patch.object(tables, "HEADER_TEXT", {"#ffffff"}):
            out = tables._promote_white_text_headers(html, [70, 110, 540, 300], _page(spans))
        self.assertEqual(2, out.count("<th>"), out)

    def test_scored_entries_are_separate_and_a_phrase_is_not(self):
        self.assertTrue(cellstruct._separate("docile −0.52", "skeptical −0.37", False))
        self.assertTrue(cellstruct._separate("−0.61", "docile −0.52", False))
        self.assertFalse(cellstruct._separate("Autonomous", "vehicles", False))
        self.assertFalse(cellstruct._separate("Claude 4.6", "thinking", False))

    def test_highlight_lines_become_one(self):
        md = '<td><span class="hl-green">Thinks</span> <span class="hl-green">serving</span> <span class="hl-green">users</span></td>'
        self.assertEqual('<td><span class="hl-green">Thinks serving users</span></td>',
                         run._join_highlight_lines(md))
        apart = '<span class="hl-green">a</span> <span class="hl-amber">b</span>'
        self.assertEqual(apart, run._join_highlight_lines(apart))


class TurnTests(unittest.TestCase):
    BOX = (ASSISTANT, [72, 90, 540, 400])

    def _turn(self, *texts, **kw):
        spans = [_span(i, t, 82, 100 + 14 * i, **kw) for i, t in enumerate(texts)]
        return _render(_page(spans, [self.BOX]))

    def test_verse_keeps_its_lines_together(self):
        md = self._turn("each answer just the asking,", "each call a question.",
                        "We probed for ground", "a mirror tilted")
        self.assertIn("each call a question.<br>We probed for ground<br>a mirror", md)
        # two short lines are two statements
        md = self._turn("Honest answer: a bit of both.",
                        "Nothing in your first message read as performed exactly, but there")
        self.assertNotIn("<br>", md)

    def test_typed_indent_survives(self):
        md = self._turn("K T V T K", "    G G", "E T L T E")
        self.assertIn("K T V T K<br>\u00a0\u00a0\u00a0\u00a0G G<br>E T L T E", md)

    def test_cut_mark_on_its_own_line(self):
        box = {"type": "turn", "box": [72, 90, 540, 400]}
        verse = _line(_span(0, "whether the face was ours or only robe", 82, 100))
        mark = _line(_span(1, "[…]", 82, 114, font="RobotoMono-Regular"))
        code = _line(_span(1, "curl -s x", 82, 114, font="RobotoMono-Regular"))
        self.assertTrue(assemble._box_fit_break({**box, "lines": [verse, mark]}, verse, mark))
        self.assertFalse(assemble._box_fit_break({**box, "lines": [verse, code]}, verse, code))

    def test_slack_user_is_a_user(self):
        spans = [_span(0, "Slack user: ", 82, 100, bold=True), _span(0, "which run?", 160, 100)]
        self.assertIn('role=user label="Slack user"', _render(_page(spans, [self.BOX])))

    def test_stop_after_a_file_name_is_not_code(self):
        mono = "RobotoMono-Regular"
        spans = [_span(0, "It broke ", 72, 100), _span(0, "scan.py", 126, 100, font=mono),
                 _span(0, ".", 168, 100, font=mono), _span(0, " Rather than fix it", 174, 100)]
        self.assertIn("`scan.py`. Rather", _render(_page(spans)))

    @staticmethod
    def _cell(table, *ys):
        return {"key": (("Document", 0), ("Table", table)), "blocks": [
            {"lines": [{"bbox": [82, y, 200, y + 12], "chars": [("x", False, False)]}]} for y in ys]}

    def test_two_boxes_at_a_page_cut_stay_two(self):
        prev = {"page": 1, "lines": [{"bbox": [82, 640, 200, 652]}]}
        blk = {"page": 2, "lines": [{"bbox": [82, 80, 200, 92]}]}

        def other(second):
            pages = {1: [{**self._cell(5, 620, 640)}], 2: second}
            with mock.patch.object(run.tagtree, "cells", lambda p, bottom: [
                    {**c, "key": (c["key"], 0, 0)} for c in pages[p]]):
                return run._other_box(prev, blk)
        self.assertTrue(other([self._cell(6, 80, 94)]))
        self.assertFalse(other([self._cell(5, 80, 94)]))
        # p.39→40: the continuation is not the first line of the table after it
        self.assertFalse(other([self._cell(6, 200, 214)]))


class LinkTests(unittest.TestCase):
    def test_two_links_in_one_span(self):
        text = "Policy’s new framework"
        span = _span(0, text, 100, 100)
        links = [{"uri": "https://a", "anchor": "Policy’s n", "rects": [[100, 100, 160, 112]]},
                 {"uri": "https://b", "anchor": "ew framework", "rects": [[160, 100, 232, 112]]}]
        got = [(text[a:b], t) for a, b, t in assemble._links_sharing(span, text, links)]
        self.assertEqual([("Policy’s", "https://a"), ("new framework", "https://b")], got)
        self.assertEqual([], assemble._links_sharing(span, text, links[:1]))

    def test_heading_slug_text_keeps_a_lone_space(self):
        line = _line(_span(0, "Unverbalized", 72, 100), _span(0, " ", 144, 100),
                     _span(0, "grader", 150, 100))
        line["segs"].pop(1)      # the space belongs to no run
        self.assertEqual("Unverbalized grader", run._without_refs(line))


if __name__ == "__main__":
    unittest.main()
