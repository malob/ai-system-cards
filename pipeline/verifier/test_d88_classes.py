"""Classes added with Claude Sonnet 5.5 (D88): a prose sub-box inside a turn,
narration between the turns of one transcript, and a wide wrapped placeholder.
Each test pairs the new behaviour with the control that must not change."""

import sys
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "generate"))
sys.path.insert(0, str(HERE.parent))

import assemble  # noqa: E402
import serialize  # noqa: E402

BOX, SUB, GREEN = "#faf9f5", "#f0eee6", "#d9ead3"
OUTER, INNER = [72, 100, 540, 260], [82, 130, 530, 200]


def _span(n, text, x0, y0, bold=False, font="Lora-Regular"):
    return {"text": text, "bbox": [x0, y0, x0 + 6 * len(text), y0 + 12], "size": 11.0,
            "font": font, "color": "#000000", "bold": bold, "italic": False,
            "super": False, "zone": "body", "line": n, "block": n}


def _page(spans, fills=(), boxes=True):
    return {"spans": spans, "links": {"uri": [], "goto": []}, "underlines": [],
            "pills": [], "rules": [], "fills": [], "strokes": [], "image_rects": [],
            "boxes": ([{"color": BOX, "bbox": OUTER}, {"color": SUB, "bbox": INNER}]
                      if boxes else []) + [{"color": GREEN, "bbox": list(b)} for b in fills]}


def _render(page):
    with mock.patch.multiple(assemble, TRANSCRIPT_BOXES={BOX}, SUB_BOXES={SUB},
                             CODE_BOXES={SUB}, PLACEHOLDER=GREEN,
                             _TURN_OR_TRANSCRIPT={BOX} | set(assemble.TURN_FILLS)):
        blocks = assemble.assemble_page(1, page, [], {})
        return serialize.serialize_blocks(blocks, 0, [page], {})[0]


def _thinking(font):
    return [_span(0, "Assistant:", 82, 110, bold=True),
            _span(1, "Assistant (thinking):", 92, 140, bold=True, font=font),
            _span(1, " " + "The credentials are already here and it says so", 220, 140, font=font),
            _span(2, "leaked in the exposed file.", 92, 154, font=font),
            _span(4, "Authentication succeeded.", 82, 220)]


class ProseSubBoxTests(unittest.TestCase):
    def test_prose_sub_box_is_a_quote_inside_its_turn(self):
        md = _render(_page(_thinking("Lora-Regular")))
        self.assertEqual(1, md.count(":::turn{"), md)
        self.assertNotIn("<pre>", md)
        self.assertRegex(md, r'label="Assistant"\}\n> \*\*Assistant \(thinking\):\*\*')
        self.assertIn("says so leaked in", md)
        self.assertRegex(md, r"\n\nAuthentication succeeded\.\n:::")

    def test_monospace_sub_box_stays_code(self):
        md = _render(_page(_thinking("RobotoMono-Regular")))
        self.assertNotIn("\n> ", md)
        self.assertRegex(md, r"<pre>|```")


class NarrationTests(unittest.TestCase):
    @staticmethod
    def blocks(kind):
        def blk(t, text, y, **kw):
            line = {"text": text, "bbox": [72, y, 72 + 6 * len(text), y + 12], "size": 11.0,
                    "segs": [(0, len(text), _span(y, text, 72, y))], "pno": 1}
            return {"type": t, "page": 1, "lines": [line], **kw}
        return [blk("turn", "One.", 100, role="user"),
                blk("paragraph", "[The login succeeds.]", 140),
                blk(kind, "Two.", 180, **({"role": "assistant"} if kind == "turn" else {}))]

    def render(self, kind, tinted=True):
        page = _page([], fills=[(72, 139, 330, 153)] if tinted else [], boxes=False)
        with mock.patch.object(assemble, "PLACEHOLDER", GREEN):
            return serialize.serialize_blocks(self.blocks(kind), 0, [page], {})[0]

    def test_narration_between_turns_stays_in_the_transcript(self):
        self.assertEqual(1, self.render("turn").count("::::transcript"))

    def test_an_untinted_paragraph_closes_it(self):
        self.assertEqual(2, self.render("turn", tinted=False).count("::::transcript"))

    def test_narration_before_prose_closes_it(self):
        self.assertRegex(self.render("paragraph"), r"::::\n+<span class=\"ph\">")


class WrappedWidePlaceholderTests(unittest.TestCase):
    def marks(self, second):
        first = "[after looking up who hosts the company's website, email"
        spans = [_span(0, "Lead ", 72, 100), _span(0, first, 200, 100), _span(1, second, 72, 114)]
        page = _page(spans, fills=[tuple(spans[1]["bbox"]), tuple(spans[2]["bbox"])], boxes=False)
        lines = assemble._lines(page)
        with mock.patch.object(assemble, "PLACEHOLDER", GREEN):
            _, marks = assemble.block_text_and_marks(
                {"type": "paragraph", "page": 1, "lines": lines}, page, {})
        return [m for m in marks if m[0] == "placeholder"]

    def test_open_bracket_closed_on_the_next_line_is_one_pill(self):
        self.assertEqual(1, len(self.marks("servers]")))

    def test_two_whole_pills_stay_two(self):
        self.assertEqual(2, len(self.marks("[…]")))


if __name__ == "__main__":
    unittest.main()
