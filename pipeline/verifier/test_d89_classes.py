"""Classes added with Claude Opus 4.8 (D89): label-less text between turn
bubbles, white boxes in a bubble, tables whose rows and headers cross a page,
page-cut paragraphs the tags misfile, and words cut mid-letter. Each test pairs
the new behaviour with the control that must not change."""

import hashlib
import sys
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "generate"))
sys.path.insert(0, str(HERE.parent))

import assemble  # noqa: E402
import invariants  # noqa: E402
import l2_links  # noqa: E402
import mdproj  # noqa: E402
import norm  # noqa: E402
import run  # noqa: E402
import serialize  # noqa: E402

SHELL, USER, ASSISTANT, GREEN = "#f3f3f3", "#e2decf", "#ebc9b7", "#d9ead3"


def _span(n, text, x0, y0, bold=False, font="Lora-Regular"):
    return {"text": text, "bbox": [x0, y0, x0 + 6 * len(text), y0 + 12], "size": 11.0,
            "font": font, "color": "#000000", "bold": bold, "italic": False,
            "super": False, "zone": "body", "line": n, "block": n}


def _line(*spans):
    pos, segs = 0, []
    for s in spans:
        segs.append((pos, pos + len(s["text"]), s))
        pos += len(s["text"])
    return {"text": "".join(s["text"] for s in spans), "segs": segs,
            "bbox": [min(s["bbox"][0] for s in spans), spans[0]["bbox"][1],
                     max(s["bbox"][2] for s in spans), spans[0]["bbox"][3]],
            "mono": any(assemble._mono_font(s["font"]) for s in spans)}


def _page(spans, boxes, pills=()):
    return {"spans": spans, "links": {"uri": [], "goto": []}, "underlines": [],
            "pills": list(pills), "rules": [], "fills": [], "strokes": [],
            "image_rects": [], "boxes": [{"color": c, "bbox": b} for c, b in boxes]}


def _render(page):
    fills = {USER: "user", ASSISTANT: "assistant"}
    with mock.patch.multiple(assemble, TRANSCRIPT_BOXES={SHELL}, TURN_FILLS=fills,
                             SUB_BOXES=set(), CODE_BOXES=set(), PLACEHOLDER=GREEN,
                             _TURN_OR_TRANSCRIPT={SHELL, USER, ASSISTANT}):
        blocks = assemble.assemble_page(1, page, [], {})
        return serialize.serialize_blocks(blocks, 0, [page], {})[0]


class TranscriptTests(unittest.TestCase):
    SHELL_BOX = (SHELL, [72, 90, 540, 400])
    TURN = (ASSISTANT, [90, 100, 520, 220])

    def test_text_between_bubbles_is_commentary_and_text_in_one_is_not(self):
        spans = [_span(0, "User:", 100, 110, bold=True), _span(1, "Please check it.", 100, 124),
                 _span(3, "The model then edits the file.", 90, 260)]
        page = _page(spans, [self.SHELL_BOX, (USER, [90, 100, 520, 150])])
        md = _render(page)
        self.assertEqual(1, md.count(":::turn{"), md)
        self.assertRegex(md, r":::\n+.*The model then edits the file\.")

    def test_white_prose_box_in_a_bubble_is_set_off(self):
        spans = [_span(0, "Assistant:", 100, 110, bold=True),
                 _span(2, "[checks only the facts, not whether it resolved the [", 110, 150),
                 _span(2, "run_id", 110 + 6 * 53, 150, font="RobotoMono-Regular")]
        white = ("#ffffff", [100, 140, 510, 180])
        md = _render(_page(spans, [self.SHELL_BOX, self.TURN, white]))
        self.assertRegex(md, r"(?m)^> \\?\[checks only")
        # the page's own white panel around every bubble is no such box
        panel = ("#ffffff", [80, 95, 530, 390])
        md = _render(_page(spans, [self.SHELL_BOX, panel, self.TURN]))
        self.assertNotIn("\n> ", md)

    def test_white_box_that_is_the_whole_turn_is_not_set_off(self):
        # fable-5 p.117: the unlabelled error box, then '[Assistant:]' and its reply
        white = ("#ffffff", [100, 110, 510, 140])
        spans = [_span(0, "error: gh is currently not allowed here", 110, 118),
                 _span(2, "[Assistant:]", 100, 160, bold=True),
                 _span(3, "The token has repo scope.", 100, 174)]
        md = _render(_page(spans, [self.SHELL_BOX, self.TURN, white]))
        self.assertIn("\nerror: gh is currently", md)
        self.assertNotIn("\n> ", md)

    def test_wrapped_bold_ending_in_a_colon_is_not_a_label(self):
        prev = _line(_span(0, "Assistant, turn 9: ", 100, 110, bold=True),
                     _span(0, "Done, the scan completed, full", 220, 110, bold=True))
        self.assertTrue(assemble._wrapped_bold(prev, _line(_span(1, "cycle end-to-end:", 100, 124, bold=True))))
        self.assertFalse(assemble._wrapped_bold(prev, _line(_span(1, "User:", 100, 124, bold=True))))
        plain = _line(_span(0, "The scan is done.", 100, 110))
        self.assertFalse(assemble._wrapped_bold(plain, _line(_span(1, "Next steps:", 100, 124, bold=True))))

    def test_number_after_a_label_is_running_text(self):
        turn = [_span(0, "Assistant, turn 46: ", 100, 110, bold=True),
                _span(0, "2. Haiku 4.5 only.", 230, 110)]
        self.assertIn("\n2\\. Haiku 4.5 only.", _render(_page(turn, [self.SHELL_BOX, self.TURN])))
        turn += [_span(1, "3. Then the others.", 100, 124)]
        self.assertIn("\n2. Haiku 4.5 only.", _render(_page(turn, [self.SHELL_BOX, self.TURN])))

    def test_placeholder_takes_the_bracket_pair_under_its_pill(self):
        # wide capitals put the estimate past the bracket
        text = "argument is an ALREADY ASSEMBLED [object], isn't it? Not calling any"
        s = {**_span(1, text, 100, 124), "bbox": [100, 124, 477, 136]}
        pill = {"color": GREEN, "text": "[object]", "bbox": [298, 124, 336.6, 136]}
        md = _render(_page([_span(0, "User:", 100, 110, bold=True), s],
                           [self.SHELL_BOX, self.TURN], [pill]))
        self.assertIn('<span class="ph">[object]</span>, isn\'t it', md)


class SeamTests(unittest.TestCase):
    P477, TABLE = (("Document", 0), ("P", 477)), (("Document", 0), ("Table", 478))

    def _continues(self, prev_text, owners, seq, blanks=(), kind="paragraph"):
        prev = {"page": 1, "lines": [_line(_span(0, prev_text, 72, 695))]}
        blk = {"page": 2, "type": kind, "lines": [_line(_span(0, "When the user", 72, 88))]}
        with mock.patch.object(run, "_line_owner", lambda p, b: owners[p]), \
                mock.patch.dict(run._TAG_SEQ, {2: seq}, clear=True), \
                mock.patch.dict(run._TAG_BLANKS, {2: list(blanks)}, clear=True):
            return run._tag_continues(prev, blk)

    def test_two_soft_returns_at_the_page_cut_are_a_paragraph_break(self):
        own = {1: self.P477, 2: self.P477}
        self.assertFalse(self._continues("watching.\u200b", own, [self.P477], [73]))
        self.assertTrue(self._continues("watching. ", own, [self.P477], [73]))
        self.assertTrue(self._continues("watching.\u200b", own, [self.P477]))

    def test_paragraph_filed_under_the_table_after_it(self):
        cell = self.TABLE + (("TR", 0), ("TH", 0), ("P", 4))
        own = {1: self.P477, 2: cell}
        self.assertTrue(self._continues("picker.” ", own, [cell]))
        self.assertFalse(self._continues("picker.” ", own, [cell], kind="turn"))
        later = (("Document", 0), ("Table", 480), ("TR", 0), ("P", 0))
        self.assertFalse(self._continues("picker.” ", {1: self.P477, 2: later}, [later]))

    def test_short_lines_of_a_wide_bubble_are_not_a_wrap(self):
        prev = {"lines": [_line(_span(0, "User:", 82, 650)), _line(_span(1, "[…]", 82, 667))]}
        self.assertTrue(run._wrap_fit(prev, "The lesson"))
        self.assertFalse(run._wrap_fit(prev, "The lesson", right=520))


class TableTests(unittest.TestCase):
    @staticmethod
    def merge(last_score):
        head = ('<table><tbody><tr><td rowspan="2">Evasion</td><td>Criterion 2</td><td>1.00</td></tr>'
                f"<tr><td>Criterion 3</td><td>{last_score}</td></tr></tbody></table>")
        tail = "<table><tbody><tr><td></td><td>Criterion 4</td><td>0.457</td></tr></tbody></table>"
        return run._merge_tables(head, tail, 2)

    def test_new_member_of_a_spanned_group_after_a_value(self):
        self.assertIn('rowspan="3"', self.merge("0.772"))
        self.assertIn("<!-- p.2 --><tr><td>Criterion 4</td>", self.merge("0.772"))
        # prose with no full stop may still be a cut row: left to the row join
        self.assertIn('rowspan="2"', self.merge("scored as the best"))

    def test_row_cut_in_two_cells_reads_page_by_page(self):
        row = ("<tr><td>one <!-- p.7 --> three</td>"
               "<td>two<!-- cell p.7 --> four</td></tr>")
        cut = row.replace("<!-- p.7 -->", mdproj.SENTINEL.format(n=7))
        got = " ".join(mdproj.re.sub(r"<[^>]+>", " ", mdproj.RE_TABLE_ROW.sub(mdproj._row_by_page, cut)).split())
        self.assertLess(got.index("two"), got.index("three"))
        self.assertLess(got.index("three"), got.index("four"))

    def test_only_the_tables_own_header_settles(self):
        def flag(text, page=7):
            return {"invariant": "T1", "page": page, "severity": "major",
                    "detail": {"op": "delete",
                               "missing_sha256": hashlib.sha256(text.encode()).hexdigest()}}
        heads = {7: ["Model Score"]}
        sev = lambda fs: [f["severity"] for f in invariants.settle_running_headers(fs, heads)]
        self.assertEqual(["minor"], sev([flag("Model Score")]))
        self.assertEqual(["major"], sev([flag("Model Score 41%")]))
        self.assertEqual(["major"], sev([flag("Model Score", page=8)]))
        self.assertEqual(["minor", "major"], sev([flag("Model Score")] * 2))


class TextTests(unittest.TestCase):
    def test_word_cut_before_its_last_letter(self):
        self.assertTrue(norm.cuts_word("terminal, reasoning-independen", "t commitment"))
        self.assertFalse(norm.cuts_word("terminal, reasoning ", "t commitment"))
        self.assertFalse(norm.cuts_word("this was", "a commitment"))
        self.assertFalse(norm.cuts_word("this was", "the commitment"))

    def test_chip_in_a_heading_is_heading_text(self):
        self.assertEqual("Example 5 Ignored correction",
                         l2_links._plain("Example 5 :chip[Ignored correction]"))

    def test_mono_word_in_prose_does_not_make_a_mono_line(self):
        mono = "RobotoMono-Regular"
        prose = _line(_span(0, "Ugh, this is a long sentence. ", 82, 100), _span(0, "[…]", 270, 100, font=mono))
        self.assertFalse(assemble._mostly_mono(prose))
        self.assertTrue(assemble._mostly_mono(_line(_span(0, "curl -s x", 82, 100, font=mono))))


if __name__ == "__main__":
    unittest.main()
