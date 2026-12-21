"""Classes added with the ninth card (D78, claude-opus-5-6): the minus-sign
fold, majority row anchoring for styling, a literal star inside emphasis, the
caption lead bracket, code spans that contain backticks, a cut row whose
first cell flows, ordered in-cell lists, and the projection rules that read
them. Each test pairs the new behaviour with the control that must not
change."""

import re
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "generate"))

import assemble  # noqa: E402
import mdproj  # noqa: E402
import serialize  # noqa: E402
import tables  # noqa: E402

HEAD = "<!-- source: source.pdf pages 005-005 -->\n\n<!-- p.5 -->\n\n"


def _tokens(text):
    return [t for t, _ in mdproj.project("x.md", HEAD + text).tokens]


class MinusFoldTests(unittest.TestCase):
    def test_minus_sign_compares_as_a_hyphen(self):
        self.assertEqual(tables._squash("-0.92%"), tables._squash("−0.92%"))

    def test_other_text_is_unchanged(self):
        self.assertNotEqual(tables._squash("0.92%"), tables._squash("−0.92%"))


class MajorityRowBandTests(unittest.TestCase):
    # the label sits at the row's top (y 100); four values are centred (y 117)
    CAND = {"CVERediscovery‡": [(77, 100.0)], "91.2": [(170, 117.0)],
            "85.6": [(212, 117.0)], "81.2": [(254, 117.0)], "82.5": [(296, 117.0)]}
    PLAIN = ["CVERediscovery‡", "91.2", "85.6", "81.2", "82.5"]

    def test_styling_anchors_on_the_agreeing_majority(self):
        band = tables._row_band(self.PLAIN, self.CAND, majority=True)
        self.assertEqual((110.0, 124.0), band)

    def test_rebuilding_callers_keep_the_strict_test(self):
        self.assertIsNone(tables._row_band(self.PLAIN, self.CAND))

    def test_no_majority_rejects(self):
        cand = {"a1": [(1, 100.0)], "b1": [(2, 130.0)]}
        self.assertIsNone(tables._row_band(["a1", "b1"], cand, majority=True))


class StarInsideEmphasisTests(unittest.TestCase):
    TEXT = "(a) the best public models* on the 10 tasks."

    def test_lone_star_inside_bold_is_escaped(self):
        out = serialize._apply_marks(self.TEXT, [("bold", 0, len(self.TEXT), None)])
        self.assertEqual("**(a) the best public models\\* on the 10 tasks.**", out)

    def test_lone_star_in_plain_prose_stays_bare(self):
        self.assertEqual(self.TEXT, serialize._apply_marks(self.TEXT, []))


class CaptionLeadTests(unittest.TestCase):
    def test_lead_bracket_takes_the_space(self):
        self.assertEqual("**[Figure 6.5.A] Stealth**",
                         serialize._space_caption_lead("**[Figure 6.5.A]Stealth**"))

    def test_a_bracket_inside_the_caption_is_kept(self):
        body = "**[Transcript 6.6.5.6.A] Title.** it must “[n]ot answer.”"
        self.assertEqual(body, serialize._space_caption_lead(body))


class BacktickCodeTests(unittest.TestCase):
    CODE = "await Bun.$`ln -sfn /usr/bin/env /dev/null`.nothrow()"

    def test_code_with_backticks_gets_a_longer_fence(self):
        text = "run " + self.CODE + " now"
        out = serialize._apply_marks(text, [("code", 4, 4 + len(self.CODE), None)])
        self.assertEqual("run `` " + self.CODE + " `` now", out)

    def test_plain_code_keeps_single_backticks(self):
        out = serialize._apply_marks("run ls -la now", [("code", 4, 10, None)])
        self.assertEqual("run `ls -la` now", out)

    def test_projection_keeps_the_inner_backticks(self):
        self.assertIn("Bun.$`ln", _tokens("run `` " + self.CODE + " `` now\n"))


class TableLiteralTests(unittest.TestCase):
    def test_stars_in_adjacent_cells_are_literal(self):
        toks = _tokens("<table><tbody>\n<tr><td>87.4*</td><td>78.0*</td></tr>\n"
                       "</tbody></table>\n")
        self.assertIn("87.4*", toks)
        self.assertIn("78.0*", toks)

    def test_prose_italics_still_strip(self):
        self.assertIn("word", _tokens("an *word* here\n"))
        self.assertNotIn("*word*", _tokens("an *word* here\n"))

    def test_ordered_cell_list_projects_its_numbers(self):
        toks = _tokens("<table><tbody>\n<tr><td><p>Pathways:</p><ol><li>Theft;</li>"
                       "<li>Jailbreaks.</li></ol><ul><li>Note</li></ul></td></tr>\n"
                       "</tbody></table>\n")
        self.assertEqual(["Pathways:", "1.", "Theft;", "2.", "Jailbreaks.", "Note"], toks)


class FlowingFirstCellTests(unittest.TestCase):
    HTML = ("<table><tbody><tr><td>We will identify the pathways for early</td>"
            "<td>● How could a threat actor access our models?</td></tr>"
            "<!-- p.37 --><tr><td>detection and response.</td>"
            "<td>● What harms could they cause?</td></tr></tbody></table>")

    def test_flowing_first_cell_merges_the_cut_row(self):
        out = tables.merge_continuation_rows(self.HTML)
        self.assertEqual(1, out.count("<tr>"))
        self.assertIn("for early<!-- p.37 --> detection and response.", out)

    def test_terminated_first_cell_is_a_new_row(self):
        html = self.HTML.replace("for early", "for early detection.")
        html = html.replace("detection and response.", "Share with policymakers.")
        self.assertEqual(2, tables.merge_continuation_rows(html).count("<tr>"))


class SplitAtOrdinalTests(unittest.TestCase):
    def test_cuts_before_counted_characters(self):
        html = "1. Theft of <i>weights</i>; 2. Harm &amp; more"
        # ordinals count non-space chars: '1.Theftofweights;' is 17 chars
        self.assertEqual(["1. Theft of <i>weights</i>;", "2. Harm &amp; more"],
                         tables._split_html_at_ordinals(html, [17]))

    def test_no_cuts_is_identity(self):
        self.assertEqual(["a b"], tables._split_html_at_ordinals("a b", []))


class OrderedCellListTests(unittest.TestCase):
    """_cell_lists on a seam-merged two-<p> cell: bullets, an intro back at
    the cell edge, then a numbered run docling glued into one segment."""

    @staticmethod
    def _ctx(lines):
        # lines: (x0, y, [(text, x0)]) — every span gets its own dict
        spans = []
        for y, parts in lines:
            for text, x0 in parts:
                spans.append({"text": text, "bbox": [x0, y, x0 + 50, y + 12]})
        chars, srcs = [], []
        for s in spans:
            for ch in s["text"]:
                if not ch.isspace() and ch not in tables._INVIS and ch not in "●":
                    chars.append(ch)
                    srcs.append(s)
        raw = "".join(chars)
        low9 = str.maketrans({"‚": ","})
        fold = raw.translate(tables._QUOTE_FOLD).translate(low9).translate(tables._QALL)
        return {"col_folds": [fold], "col_spans": [srcs], "col_chars": [raw],
                "int_folds": [], "int_spans": [], "int_chars": [], "LOW9": low9}

    def test_order_is_kept_and_numbers_build_an_ol(self):
        ctx = self._ctx([
            (100, [("Threat pathways: two questions:", 251)]),
            (114, [("●\u200b", 269), ("How could they access?", 287)]),
            (128, [("●\u200b", 269), ("What harms could they cause?", 287)]),
            (142, [("We have identified these pathways:", 251)]),
            (156, [("1.", 269), ("\u200b", 276), ("Theft of weights;", 287)]),
            (170, [("2.", 269), ("\u200b", 278), ("New toxins.", 287)]),
            (184, [("Recommendations: brief policymakers.", 251)]),
        ])
        html = ("<table><tbody><tr><td><p>Threat pathways: two questions:<br><br>"
                "● How could they access?</p><p>● What harms could they cause?<br><br>"
                "We have identified these pathways:<br><br>1. Theft of weights; "
                "2. New toxins.<br><br>Recommendations: brief policymakers.</p>"
                "</td></tr></tbody></table>")
        out = tables._cell_lists(html, ctx)
        self.assertIn("<p>Threat pathways: two questions:</p><ul><li>How could they access?"
                      "</li><li>What harms could they cause?</li></ul>"
                      "<p>We have identified these pathways:</p>"
                      "<ol><li>Theft of weights;</li><li>New toxins.</li></ol>"
                      "<p>Recommendations: brief policymakers.</p>", out)

    def test_cell_without_glyphs_is_untouched(self):
        html = "<table><tbody><tr><td>Plain cell text here</td></tr></tbody></table>"
        self.assertEqual(html, tables._cell_lists(html, self._ctx([(100, [("Plain cell text here", 251)])])))


class BoxCodeLineTests(unittest.TestCase):
    @staticmethod
    def _line(*spans):
        return {"segs": [(0, len(t), {"text": t, "font": f, "color": c}) for t, f, c in spans]}

    def test_whole_green_mono_line_is_code(self):
        code = next(iter(assemble.CODE_TEXT))
        line = self._line(("globalThis.inT=setInterval(()=>intake(),5000);", "RobotoMono-Regular", code),
                          ("\u200b", "TimesNewRomanPSMT", "#000000"))
        self.assertTrue(assemble._code_text_line(line))

    def test_mono_placeholder_pill_or_mixed_line_is_not(self):
        pill = self._line(("[…]", "RobotoMono-Regular", "#000000"))
        mixed = self._line(("Write it: ", "Lora-Regular", "#000000"),
                           ("intake()", "RobotoMono-Regular", next(iter(assemble.CODE_TEXT))))
        self.assertFalse(assemble._code_text_line(pill))
        self.assertFalse(assemble._code_text_line(mixed))


class QuotedFigureProjectionTests(unittest.TestCase):
    def test_quoted_caption_directive_projects_like_a_plain_one(self):
        quoted = _tokens("> text\n>\n> ![](assets/figures/p041-1.png)\n>\n> :::caption\n"
                         "> **[Figure 2.4.1.A] Title.** Body.\n> :::\n")
        plain = _tokens("> text\n\n![](assets/figures/p041-1.png)\n\n:::caption\n"
                        "**[Figure 2.4.1.A] Title.** Body.\n:::\n")
        self.assertEqual(plain, quoted)
        self.assertNotIn(":::caption", " ".join(quoted))


class TagContinuationTests(unittest.TestCase):
    """run._tag_continues on stubbed structure facts (the real ones come
    from the PDF's tag tree)."""

    def setUp(self):
        sys.path.insert(0, str(HERE.parent / "generate"))
        import run
        self.run = run
        self.saved = (dict(run._TAG_LINES), dict(run._TAG_SEQ))
        doc = (("Document", 0),)
        self.P = lambda i: doc + (("P", i),)
        run._TAG_LINES.update({
            100: [([72, 687, 500, 701], self.P(925))],
            101: [([72, 72, 535, 86], self.P(925)), ([72, 104, 500, 118], self.P(926))],
            102: [([72, 703, 524, 717], self.P(949))],
            103: [([72, 72, 508, 86], "UNTAGGED"), ([72, 120, 537, 134], self.P(950))],
            176: [([72, 703, 526, 718], self.P(1486))],
            177: [([72, 72, 508, 86], "UNTAGGED"), ([72, 153, 537, 167], self.P(1488))],
        })
        run._TAG_SEQ.update({101: [self.P(925)], 103: [self.P(950)], 177: [self.P(1487)]})

    def tearDown(self):
        self.run._TAG_LINES.clear(); self.run._TAG_LINES.update(self.saved[0])
        self.run._TAG_SEQ.clear(); self.run._TAG_SEQ.update(self.saved[1])

    def _blk(self, page, bbox):
        return {"page": page, "lines": [{"bbox": bbox, "text": "x"}]}

    def test_same_paragraph_tag_across_the_seam(self):
        self.assertTrue(self.run._tag_continues(self._blk(100, [72, 687, 500, 701]),
                                                self._blk(101, [72, 72, 535, 86])))

    def test_untagged_top_followed_by_the_next_index(self):
        self.assertTrue(self.run._tag_continues(self._blk(102, [72, 703, 524, 717]),
                                                self._blk(103, [72, 72, 508, 86])))
        # an empty spacing paragraph (1487) is the next index too
        self.assertTrue(self.run._tag_continues(self._blk(176, [72, 703, 526, 718]),
                                                self._blk(177, [72, 72, 508, 86])))

    def test_a_new_paragraph_tag_is_not_a_continuation(self):
        self.assertFalse(self.run._tag_continues(self._blk(100, [72, 687, 500, 701]),
                                                 self._blk(101, [72, 104, 500, 118])))

    def test_a_skipped_index_is_not_a_continuation(self):
        self.run._TAG_SEQ[103] = [self.P(951)]
        self.assertFalse(self.run._tag_continues(self._blk(102, [72, 703, 524, 717]),
                                                 self._blk(103, [72, 72, 508, 86])))


class CaptionReturnTests(unittest.TestCase):
    @staticmethod
    def _line(x0, x1, y, text):
        return {"bbox": [x0, y, x1, y + 12], "text": text,
                "segs": [(0, len(text), {"text": text, "bbox": [x0, y, x1, y + 12]})]}

    def test_a_key_line_whose_first_word_would_have_fit_breaks(self):
        lines = [self._line(72, 530, 100, "a long caption line that fills the measure to the edge"),
                 self._line(72, 420, 112, "for details on how models were evaluated."),
                 self._line(72, 300, 124, "* Our own runs of other models.")]
        blk = {"type": "caption", "lines": lines}
        self.assertTrue(assemble._caption_fit_break(blk, lines[1], lines[2]))
        self.assertFalse(assemble._caption_fit_break(blk, lines[0], lines[1]))

    def test_two_line_captions_are_left_alone(self):
        lines = [self._line(72, 300, 100, "Short caption."), self._line(72, 200, 112, "Next")]
        self.assertFalse(assemble._caption_fit_break({"type": "caption", "lines": lines},
                                                     lines[0], lines[1]))


class NestedQuoteProjectionTests(unittest.TestCase):
    def test_nested_quote_projects_its_text_without_markers(self):
        toks = _tokens("> Its chain of thought said:\n>\n> > “*The combination*”\n>\n> We believe.\n")
        self.assertNotIn(">", toks)
        self.assertIn("combination”", toks)


if __name__ == "__main__":
    unittest.main()
