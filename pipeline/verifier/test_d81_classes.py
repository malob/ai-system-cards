"""Classes added with the known-defects batch (D81): table cells structured by
the PDF's tags, page labels at the cut of a cut row, table links matched per
rect and occurrence, paragraphs belonging to a list item, italics inside a
heading, and indented paragraphs in the footnote verifier. Each test pairs the
new behaviour with the control that must not change."""

import re
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "generate"))

import assemble  # noqa: E402
import cellstruct as cs  # noqa: E402
import l2_links  # noqa: E402
import raw_footnotes as rf  # noqa: E402
import run  # noqa: E402
import serialize  # noqa: E402
import tables  # noqa: E402
import tagtree  # noqa: E402


def _line(text, x0, y0, x1, soft=False, page=1, italic=()):
    return {"bbox": [x0, y0, x1, y0 + 14], "soft": soft, "page": page,
            "chars": [(c, False, i in italic) for i, c in enumerate(text)]}


def _block(kind, ident, *lines, lv=0, marker=""):
    return {"k": kind, "id": ident, "lv": lv, "marker": marker, "lines": list(lines)}


def _layout(html, *blocks):
    """The cell `html` laid out on the first tag view of `blocks`."""
    view = cs._tag_views({"blocks": list(blocks)})[0]
    cell = cs.Cell(html)
    assert cs._fold(cell.chars) == cs._fold(view[0]), "fixture texts differ"
    return html if cs._same(cell.breaks, view[2]) else cs._rebuild(cell, view[2])


class SeparateStatementTests(unittest.TestCase):
    def test_values_labels_and_lead_ins_part(self):
        for a, b in (("Lower CI", "(global)"), ("94.4%", "±1.3%"), ("Inserts:", "“As part"),
                     ("Score: 0.603", "Significantly above"), ("baseline (0.623)", "Unable")):
            self.assertTrue(cs._separate(a, b, fits=False), (a, b))

    def test_a_phrase_broken_to_fit_its_column_does_not(self):
        # owner, 2026-12-21: no break for the sake of a narrow column
        for a, b in (("Claude", "Mythos 5"), ("within an", "organization could"),
                     ("Attack success rate", "without safeguards"), ("Humanity’s", "Last Exam")):
            self.assertFalse(cs._separate(a, b, fits=False), (a, b))

    def test_a_short_label_line_parts_when_the_next_word_fitted(self):
        self.assertTrue(cs._separate("Security team subgoal", "We will improve", fits=True))


class TagStructureTests(unittest.TestCase):
    def test_paragraphs_run_together_are_parted_and_wraps_are_not(self):
        # risk-report-2026-02 p.84: '0.732' wraps onto its own line
        out = _layout("Full evaluation: 0.737 Subset with human baseline: 0.732",
                      _block("p", 0, _line("Full evaluation: 0.737", 0, 0, 120)),
                      _block("p", 1, _line("Subset with human baseline: ", 0, 14, 150),
                             _line("0.732", 0, 28, 30)))
        self.assertEqual("Full evaluation: 0.737<br>Subset with human baseline: 0.732", out)

    def test_an_invented_break_is_removed_and_a_bold_lead_kept(self):
        # risk-report-2026-02 p.57
        out = _layout("<b>High-stakes sabotage.</b><br>AI systems that are",
                      _block("p", 0, _line("High-stakes sabotage. ", 0, 0, 150),
                             _line("AI systems that are", 0, 14, 120)))
        self.assertEqual("<b>High-stakes sabotage.</b> AI systems that are", out)

    def test_glyph_bullets_become_nested_lists(self):
        # aird-risk-update-2026-12 p.45
        out = _layout("Goal: ● Log coverage ○ A catalog exists We have confidence",
                      _block("p", 0, _line("Goal:", 0, 0, 30)),
                      _block("li", 1, _line("● Log coverage", 18, 14, 90), marker="●"),
                      _block("li", 2, _line("○ A catalog exists", 36, 28, 140), lv=1, marker="○"),
                      _block("blank", 3, _line(" ", 0, 42, 3)),
                      _block("p", 4, _line("We have confidence", 0, 56, 120)))
        self.assertEqual("Goal:<ul><li>Log coverage<ul><li>A catalog exists</li></ul></li></ul>"
                         "<br>We have confidence", out)

    def test_a_paragraph_inside_a_bullet_keeps_its_gap(self):
        # risk-report-2026-08 Table 3.10.A: one LI, two paragraphs
        out = _layout("● No user will. This requires more.",
                      _block("li", 0, _line("● No user will.", 0, 0, 90),
                             _line("This requires more.", 18, 28, 130), marker="●"))
        self.assertEqual("<ul><li>No user will.<br><br>This requires more.</li></ul>", out)

    def test_an_agreeing_cell_is_untouched(self):
        html = "<p>One.</p><p>Two.</p>"
        self.assertIs(html, _layout(html, _block("p", 0, _line("One.", 0, 0, 30)),
                                    _block("p", 1, _line("Two.", 0, 28, 30))))

    def test_a_block_boundary_never_straddles_an_inline_tag(self):
        out = _layout("<b>One. ● Two</b>", _block("p", 0, _line("One.", 0, 0, 30)),
                      _block("li", 1, _line("● Two", 0, 14, 40), marker="●"))
        self.assertEqual("<b>One.</b><ul><li><b>Two</b></li></ul>", out)

    def test_styles_are_re_emitted_from_the_tags(self):
        # gemini-4-carbon p.16 'CCL not reached (carried forward …)'
        toks = cs.Cell("CCL (from Argon)").toks
        want = [(False, False)] * 3 + [(False, True)] * 11
        self.assertEqual("CCL <i>(from Argon)</i>", "".join(cs._style_runs(toks, want, "i", 1)))


class CutRowTests(unittest.TestCase):
    def test_the_label_sits_after_the_last_word_of_the_page(self):
        self.assertEqual("a catalog<!-- p.9 --> of sources", cs._place_marker("a catalog of sources", 9, 8))
        self.assertEqual("One.<br><!-- p.9 --><b>Two</b>", cs._place_marker("One.<br><b>Two</b>", 9, 4))

    def test_untagged_remainders_return_to_their_column(self):
        # aird-risk-update-2026-12 Table 5.A p.30→31: one column's remainder is
        # untagged, the other's is filed under the first column
        t = "T"
        cell = lambda ix, *b, page=1: {"key": (t, 1, ix), "tag": "TD", "page": page, "blocks": list(b)}
        prev = [cell(0, _block("p", "a", _line("we observe", 76, 700, 180))),
                cell(1, _block("li", "b", _line("● restrict the ability of", 271, 700, 500), marker="●"))]
        cur = [cell(0, _block("p", "c", _line("employees and contractors", 289, 78, 500, page=2)), page=2)]
        loose = [_line("or expect double", 76, 78, 200, page=2),
                 _line("Capability threshold", 76, 60, 200, page=2)]
        tagtree._return_cut_lines(prev, cur, loose, [60, 50, 560, 400],
                                  {"Capabilitythreshold"})
        text = {c["key"][2]: [(b["id"], tagtree._visible(b["lines"][0])) for b in c["blocks"]] for c in cur}
        self.assertEqual({0: [("a", "or expect double")], 1: [("b", "employees and contractors")]}, text)


class TableLinkTests(unittest.TestCase):
    @staticmethod
    def _page(uri_links, spans):
        return {"links": {"uri": uri_links, "goto": []}, "spans": spans}

    @staticmethod
    def _span(text, x0, y0, x1):
        return {"text": text, "bbox": [x0, y0, x1, y0 + 14], "zone": "body"}

    def test_a_uri_shared_with_the_prose_links_its_own_cell(self):
        # aird-risk-update-2026-12 p.25
        page = self._page([{"anchor": "hereUpdated", "uri": "https://x.test/u",
                            "rects": [[300, 40, 330, 54], [192, 204, 236, 218]]}],
                          [self._span("here", 300, 40, 330), self._span("Updated", 192, 204, 236),
                           self._span(": October 19", 236, 204, 330)])
        out = tables._inject_links("<tr><td>Updated: October 19</td></tr>", [64, 168, 547, 698], page)
        self.assertIn('<a href="https://x.test/u">Updated</a>: October 19', out)

    def test_each_instance_lands_on_its_own_occurrence(self):
        # p.49 'bug bounty' twice in a cell; p.47 a later mention is the link
        page = self._page([{"anchor": "bug bounty", "uri": "https://x.test/b",
                            "rects": [[262, 100, 320, 114]]}],
                          [self._span("than our ", 200, 100, 262), self._span("bug bounty", 262, 100, 320),
                           self._span(" participants", 320, 100, 400)])
        out = tables._inject_links("<tr><td>a bug bounty program; than our bug bounty participants</td></tr>",
                                   [64, 72, 547, 698], page)
        self.assertEqual('<tr><td>a bug bounty program; than our '
                         '<a href="https://x.test/b">bug bounty</a> participants</td></tr>', out)


class ItemParagraphTests(unittest.TestCase):
    @staticmethod
    def _blk(kind, x0, page=1, marker=None, level=0):
        b = {"type": kind, "page": page, "level": level,
             "lines": [{"bbox": [x0, 100, 500, 114]}, {"bbox": [108 if kind == "item" else x0, 114, 500, 128]}]}
        return {**b, "marker_x0": marker} if marker is not None else b

    def test_a_paragraph_at_the_items_text_indent_joins_it(self):
        blocks = [self._blk("item", 90, marker=90), self._blk("paragraph", 108, page=2),
                  self._blk("item", 90, page=2, marker=90)]
        assemble.assign_list_levels(blocks)
        self.assertEqual(0, blocks[1]["in_item"])

    def test_body_text_ends_the_list(self):
        blocks = [self._blk("item", 90, marker=90), self._blk("paragraph", 72),
                  self._blk("paragraph", 108)]
        assemble.assign_list_levels(blocks)
        self.assertNotIn("in_item", blocks[1])
        self.assertNotIn("in_item", blocks[2])


class IndentedParagraphReferenceTests(unittest.TestCase):
    HEAD = "<!-- source: source.pdf pages 004-005 -->\n\n"

    def _refs(self, md):
        obs = rf.observe_canonical([("01.md", self.HEAD + md)])
        return [(r.number, r.page) for r in obs.references]

    def test_a_ref_in_an_items_paragraph_is_displayed(self):
        # alignment-risk-update-2026-12 p.5, ref 3
        self.assertEqual([(3, 5)], self._refs("3. Item text.\n\n    <!-- p.5 -->However,[^3] we\n"))
        self.assertEqual([(3, 4)], self._refs("- a\n    - b\n\n    The monitor[^3] also\n"))

    def test_indented_code_still_has_no_authority(self):
        self.assertEqual([], self._refs("Paragraph.\n\n    code[^3]\n"))
        self.assertEqual([], self._refs("- item\n\n          code[^3]\n"))
        self.assertEqual([], self._refs("- item\n\nParagraph.\n\n    code[^3]\n"))


class FrontMatterTitleTests(unittest.TestCase):
    """risk-report-2026-02 p.2 'Change log': the heading face, no bookmark."""

    @staticmethod
    def _source(pages, outline):
        line = lambda t, size, y: l2_links.SourceLine(t, (72.0, y, 200.0, y + size), size, False)
        class Item:
            def __init__(self, page, title):
                self.page, self.title = page, title
        class Source:
            pass
        src = Source()
        src.lines = [[line(*l) for l in p] for p in pages]
        src.outline = [Item(*o) for o in outline]
        return src

    def test_a_heading_sized_title_before_the_first_bookmark_counts(self):
        src = self._source([[("Report", 30.0, 100)], [("Change log", 14.0, 72), ("July 8", 11.0, 100)],
                            [("1 Introduction", 16.0, 72)]], [(1, "Report"), (2, " "), (3, "1 Introduction")])
        self.assertEqual({(2, l2_links.heading_key("Change log"))}, l2_links.front_matter_titles(src))

    def test_body_text_and_later_pages_do_not(self):
        body = self._source([[], [("Contents", 11.0, 72)], [("1 Introduction", 16.0, 72)]],
                            [(3, "1 Introduction")])
        self.assertEqual(set(), l2_links.front_matter_titles(body))
        later = self._source([[], [("Changelog", 16.0, 72)], [("Loose title", 16.0, 72)]],
                             [(2, "Changelog")])
        self.assertEqual(set(), l2_links.front_matter_titles(later))


class PageCutParagraphTests(unittest.TestCase):
    """run._tag_continues on hand-made tag facts (line owners per page)."""

    P = lambda self, i, role="P": (("Document", 0), (role, i))

    def _continues(self, prev_owner, top_owner, seq):
        box = [72, 72, 500, 86]
        old = dict(run._TAG_LINES), dict(run._TAG_SEQ)
        below = [72, 104, 500, 118]
        run._TAG_LINES.update({1: [(box, prev_owner)],
                               2: [(box, top_owner), (below, seq[0])]})
        run._TAG_SEQ.update({1: [prev_owner], 2: seq})
        try:
            return run._tag_continues({"page": 1, "lines": [{"bbox": box}]},
                                      {"page": 2, "lines": [{"bbox": box}]})
        finally:
            run._TAG_LINES.clear(), run._TAG_LINES.update(old[0])
            run._TAG_SEQ.clear(), run._TAG_SEQ.update(old[1])

    def test_a_paragraph_opening_the_next_page_continues(self):
        # alignment-risk-update-2026-12 p.11→12: untagged lines, then P 111;
        # alignment-risk-update-claude-mythos-preview p.32→33: filed under a
        # heading that follows
        a = self.P(111)
        self.assertTrue(self._continues(a, "UNTAGGED", [a, self.P(112)]))
        self.assertTrue(self._continues(a, self.P(302, "H4"), [a, self.P(302, "H4")]))

    def test_a_new_paragraph_does_not(self):
        self.assertFalse(self._continues(self.P(111), self.P(112), [self.P(112)]))
        self.assertFalse(self._continues(self.P(111), "UNTAGGED", [self.P(114)]))


if __name__ == "__main__":
    unittest.main()
