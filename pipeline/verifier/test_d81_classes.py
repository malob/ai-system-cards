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
sys.path.insert(0, str(HERE.parent))

import assemble  # noqa: E402
import audit_table_seams  # noqa: E402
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

    def test_a_listed_result_that_wraps_keeps_its_own_line(self):
        # gemini-4-neon Table 3.2 p.22: a return typed only before 'Argon'
        block = _block("p", 0, _line("Hydrogen: 0.4%, 1.0%. ", 0, 0, 110),
                       _line("Carbon: 0.0%, 2.1%.", 0, 14, 100, soft=True),
                       _line("Argon: 2.4%, 4.0%", 0, 28, 95))
        self.assertEqual("Hydrogen: 0.4%, 1.0%.<br>Carbon: 0.0%, 2.1%.<br>Argon: 2.4%, 4.0%",
                         _layout("Hydrogen: 0.4%, 1.0%. Carbon: 0.0%, 2.1%.<br>Argon: 2.4%, 4.0%", block))
        # one labelled lead whose sentence wraps is not a list
        lone = _block("p", 0, _line("Prompt: Can you query. ", 0, 0, 110), _line("Note: the rest", 0, 14, 90))
        self.assertEqual("Prompt: Can you query. Note: the rest",
                         _layout("Prompt: Can you query. Note: the rest", lone))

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


class TaggedRowTests(unittest.TestCase):
    """gemini-4-neon Table 5.1 p.45: a label drawn as two abutting spans."""

    @staticmethod
    def _page(tagged):
        rows, spans = [], []
        labels = ["HealthBench Hard", "High-risk health scenarios", "Language and locale"]
        for i, label in enumerate(labels):
            y = 100 + 30 * i
            cells = [label, f"9{i}.5", f"8{i}.3", f"7{i}.1"]
            parts = [("High-risk ", 77, 120), ("health scenarios ", 120, 200)] if i == 1 else [(label, 77, 200)]
            spans += [{"text": t, "bbox": [a, y, b, y + 12], "zone": "body", "size": 9.5,
                       "bold": False, "color": "#101010"} for t, a, b in parts]
            spans += [{"text": c, "bbox": [322 + 75 * k, y, 342 + 75 * k, y + 12], "zone": "body",
                       "size": 9.5, "bold": False, "color": "#101010"} for k, c in enumerate(cells[1:])]
            rows.append({"tr": i, "cells": [{"tag": "TD", "index": k, "paras": [
                {"i": 0, "lines": [[77, y, 200, y + 12, c]]}]} for k, c in enumerate(cells)]})
        return {"spans": spans, "tags": [{"table": 1, "rows": rows}] if tagged else [],
                "vrules": [], "hrules": [], "fills": [], "boxes": []}

    HTML = "<table><tbody>" + "".join(
        f"<tr><td>{l}</td><td>9{i}.5</td><td>8{i}.3</td><td>7{i}.1</td></tr>" for i, l in enumerate(
            ["HealthBench Hard", "High-risk health scenarios", "Language and locale"])) + "</tbody></table>"

    def test_a_row_the_tags_confirm_is_never_rebuilt(self):
        self.assertEqual(self.HTML, tables._repair_rotation(self.HTML, [70, 90, 520, 180], self._page(True)))

    def test_uneven_rows_are_flagged_and_spans_counted(self):
        even = ('<table><tr><th rowspan="2">A</th><th colspan="2">B</th></tr>'
                '<tr><td>1</td><td>2</td></tr></table>')
        self.assertEqual([3, 3], audit_table_seams.row_widths(even))
        self.assertEqual([2, 3], audit_table_seams.row_widths(
            "<table><tr><td>a</td><td>1</td></tr><tr><td>High-risk</td><td>health</td><td>2</td></tr></table>"))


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

    def test_a_one_character_anchor_needs_both_neighbours(self):
        # gemini-4-neon p.11 'see Sections 2 and 3.2'
        page = self._page([{"anchor": "2", "uri": "https://x.test/2", "rects": [[497, 100, 503, 114]]}],
                          [self._span("CCL (see Sections ", 413, 100, 497), self._span("2", 497, 100, 503),
                           self._span(" and 3.2 for", 503, 100, 560)])
        out = tables._inject_links("<tr><td>Level 2 risk: CCL (see Sections 2 and 3.2 for</td></tr>",
                                   [64, 72, 600, 698], page)
        self.assertIn('Level 2 risk: CCL (see Sections <a href="https://x.test/2">2</a> and 3.2', out)
        out = tables._inject_links("<tr><td>Level 2 risk only</td></tr>", [64, 72, 600, 698], page)
        self.assertNotIn("<a ", out)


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


class EmptyPageTests(unittest.TestCase):
    """gemini-4-hydrogen p.47: a page with nothing but its number."""

    def test_an_empty_page_keeps_its_marker(self):
        line = {"bbox": [72, 100, 300, 112], "text": "Text.", "segs": [], "spans": []}
        page = {"spans": [], "links": {"uri": [], "goto": []}, "pills": [], "boxes": [], "fills": [], "rules": []}
        blocks = [{"type": "page", "page": 2, "lines": []}]
        md, last = serialize.serialize_blocks(blocks, 1, [page, page, page], {})
        self.assertEqual("<!-- p.2 -->\n\n", md)
        self.assertEqual(2, last)


class TintedBoxTests(unittest.TestCase):
    """gemini-4-hydrogen p.14: a one-column definition box tinted like the
    card's header bands."""

    def setUp(self):
        self.saved, tables.HEADER_FILLS = tables.HEADER_FILLS, {"#f1f3f4"}

    def tearDown(self):
        tables.HEADER_FILLS = self.saved

    @staticmethod
    def _page(*texts):
        return {"spans": [{"text": t, "bbox": [x, y, x + 60, y + 12], "zone": "body", "size": 10,
                           "bold": False, "color": "#000000"} for t, x, y in texts],
                "fills": [{"color": "#f1f3f4", "bbox": [70, 90, 540, 120]}], "tags": [],
                "vrules": [], "hrules": [], "boxes": []}

    def test_a_one_column_box_has_no_header(self):
        html = "<table><tbody><tr><td>Definition text</td></tr><tr><td>Second text</td></tr></tbody></table>"
        page = self._page(("Definition text", 80, 100), ("Second text", 80, 140))
        self.assertEqual(html, tables._promote_filled_header_rows(html, [70, 90, 540, 160], page))

    def test_a_real_header_band_still_is_one(self):
        html = ("<table><tbody><tr><td>Evaluation</td><td>Score</td></tr>"
                "<tr><td>Health</td><td>73.5</td></tr></tbody></table>")
        page = self._page(("Evaluation", 80, 100), ("Score", 300, 100), ("Health", 80, 140), ("73.5", 300, 140))
        out = tables._promote_filled_header_rows(html, [70, 90, 540, 160], page)
        self.assertIn("<tr><th>Evaluation</th><th>Score</th></tr>", out)
        self.assertIn("<tr><td>Health</td>", out)


class WrappedNumberTests(unittest.TestCase):
    """A line ending 'N.' over one opening with a digit: a split version
    number only when the first line has no closing space."""

    @staticmethod
    def _cell(first, second):
        page = {"spans": [
            {"text": t, "bbox": [x, y, x + w, y + 12], "zone": "body", "size": 9.5, "bold": b,
             "italic": False, "color": "#101010", "font": "Lora"}
            for t, x, y, w, b in (("Model", 77, 80, 60, True), ("Score", 322, 80, 60, True),
                                  ("Baseline", 77, 100, 60, False), (first, 322, 100, 185, False),
                                  (second, 322, 112, 70, False), ("Other", 77, 140, 60, False),
                                  ("7", 322, 140, 8, False))],
            "tags": [], "vrules": [], "hrules": [], "fills": [], "boxes": [], "rules": [], "pills": [],
            "links": {"uri": [], "goto": []}}
        html = ("<table><tbody><tr><th>Model</th><th>Score</th></tr>"
                f"<tr><td>Baseline</td><td>{first.strip()} {second.strip()}</td></tr>"
                "<tr><td>Other</td><td>7</td></tr></tbody></table>")
        out = tables._restyle_cells(html, [70, 75, 520, 160], page)
        return re.findall(r"<td>(.*?)</td>", out)[1]

    def test_two_results_keep_their_space(self):
        # gemini-4-hydrogen Table 3.2 p.26
        self.assertEqual("Argon: 0.49. 3.8 Flash: 4.07", self._cell("Argon: 0.49. ", "3.8 Flash: 4.07 "))

    def test_a_split_version_number_rejoins(self):
        # claude-fable-5 p.251 'GPT-5.' | '5'
        self.assertEqual("GPT-5.5", self._cell("GPT-5.", "5 "))


if __name__ == "__main__":
    unittest.main()
