"""Classes added with Claude Sonnet 4.6 (D95), a browser's print: contents that end
midway down a page, a chart the PDF crops, merged cells read from the drawn rules,
paragraphs cut by a page break, quotations inside a bullet. Each test pairs the new
behaviour with the control that must not change."""

import io
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import pymupdf

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "generate"))
sys.path.insert(0, str(HERE.parent))

import assemble  # noqa: E402
import l2_links  # noqa: E402
import mdproj  # noqa: E402
import norm  # noqa: E402
import pdftext  # noqa: E402
import run  # noqa: E402
import serialize  # noqa: E402
import source_inventory  # noqa: E402
import tables  # noqa: E402

from test_d92_classes import _line, _span  # noqa: E402


class ContentsTailTests(unittest.TestCase):
    def _doc(self, body="1 Introduction", before=True):
        doc = pymupdf.open()
        for _ in range(12):
            doc.new_page(width=612, height=792)

        def row(page, y, title, dest):
            doc[page].insert_text((72, y), f"{title} {dest + 1}")
            doc[page].insert_link({"kind": pymupdf.LINK_GOTO, "page": dest,
                                   "from": pymupdf.Rect(70, y - 12, 540, y + 4),
                                   "to": pymupdf.Point(72, 72)})
        for i in range(3):
            if before:
                row(0, 80 + 20 * i, f"1.{i} Early", 5 + i)
            row(1, 80 + 20 * i, f"7.{i} Late", 8 + i)
        if not before:
            doc[0].insert_text((72, 80), "An ordinary page")
        if body:
            doc[1].insert_text((72, 200), body)
        return doc

    def test_contents_end_where_the_body_starts(self):
        self.assertTrue(120 < pdftext.contents_tail(self._doc(), 1) < 188)

    def test_a_page_of_contents_alone_has_no_tail(self):
        self.assertEqual(0.0, pdftext.contents_tail(self._doc(body=""), 1))

    def test_a_linked_line_on_an_ordinary_page_is_no_contents(self):
        self.assertEqual(0.0, pdftext.contents_tail(self._doc(before=False), 1))

    def test_links_in_the_tail_are_contents_links(self):
        link = lambda y: SimpleNamespace(page=7, rect=(72, y, 300, y + 12))  # noqa: E731
        self.assertTrue(l2_links._in_contents_tail(link(500), {7: 615}))
        self.assertFalse(l2_links._in_contents_tail(link(700), {7: 615}))
        self.assertFalse(l2_links._in_contents_tail(link(500), {8: 615}))

    def test_links_of_two_list_items_stay_two(self):
        one = SimpleNamespace(file="a.md", page=2, target="#x")
        joins = lambda sep: l2_links._joinable_output(  # noqa: E731
            one, SimpleNamespace(file="a.md", page=2, target="#x", separator=sep))
        self.assertTrue(joins(", "))
        self.assertFalse(joins("\n- "))


class FigureCropTests(unittest.TestCase):
    def test_a_clip_inside_the_image_is_what_the_page_shows(self):
        page = SimpleNamespace(get_drawings=lambda extended: [
            {"type": "clip", "scissor": pymupdf.Rect(0, 0, 612, 792)},
            {"type": "clip", "scissor": pymupdf.Rect(100, 100, 300, 150)}])
        box = (100, 100, 300, 300)
        self.assertEqual((0, 0, 400, 100), source_inventory.visible_pixels(page, box, 400, 400))
        page.get_drawings = lambda extended: []
        self.assertEqual((0, 0, 400, 400), source_inventory.visible_pixels(page, box, 400, 400))

    def test_a_crop_the_page_does_not_make_is_refused(self):
        from test_source_inventory import base_inventory, make_source
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "source.pdf"
            make_source(path)
            source = source_inventory.observe_source(path)
            figure = next(f for f in source.raw_figures if f.filename == "p004-1.png")
            crop = {"filename": figure.filename, "pixels": [0, 0, 20, 10], "reason": "cropped",
                    "observation": source_inventory._figure_evidence(figure)}
            inventory = {**base_inventory(path), "figure_crops": [crop]}
            authority, flags = source_inventory._validate_inventory(source, inventory)
        self.assertEqual({}, dict(authority.crops))
        self.assertEqual(["crop-not-supported-by-the-page-clip"],
                         [f["detail"]["problem"] for f in flags])


class DrawnGridTests(unittest.TestCase):
    """Two columns, a label over two ruled values."""
    XS, YS = (70, 200, 330), (100, 120, 140, 160)

    def _page(self, *underlines):
        x0, x1, x2 = self.XS
        y0, y1, y2, y3 = self.YS
        return {"browser_print": True, "fills": [],
                "vrules": [[x, y0, x, y3] for x in self.XS],
                "hrules": [[x0, y0, x2, y0], [x0, y1, x2, y1], [x1, y2, x2, y2],
                           [x0, y3, x2, y3], *underlines],
                "spans": [_span("Test", 75, 103, line=0), _span("Score", 205, 103, line=1),
                          _span("MRCR", 75, 123, line=2), _span("90.6", 205, 123, line=3),
                          _span("90.3", 205, 143, line=4)]}

    GRID = ('<table><tbody><tr><td>Test</td><td>Score</td></tr>'
            '<tr><th rowspan="2">MRCR</th><td>90.6</td></tr><tr><td>90.3</td></tr></tbody></table>')
    REGION = (70, 100, 330, 160)

    def _grid(self, *underlines):
        return tables._spanned_grid(self._page(*underlines), list(self.REGION),
                                    {tables._letters("MRCR")})

    def test_a_rule_that_stops_merges_the_cell_it_stops_at(self):
        self.assertEqual(self.GRID, self._grid())

    def test_an_underlined_value_is_no_border(self):
        self.assertEqual(self.GRID, self._grid([205, 134, 225, 134]))

    def test_the_drawn_cells_replace_only_wrong_ones(self):
        entry = lambda html: {"html": html, "bbox": list(self.REGION)}  # noqa: E731
        joined = ("<table><tbody><tr><td>Test</td><td>Score</td></tr>"
                  "<tr><th>MRCR</th><td>90.6 90.3</td></tr></tbody></table>")
        out = tables._cells_as_drawn(entry(joined), self._page())
        self.assertEqual(self.GRID, out["html"])
        self.assertTrue(out["as_drawn"])
        right = entry(self.GRID)
        self.assertIs(right, tables._cells_as_drawn(right, self._page()))
        other = entry(joined.replace("90.6", "12.5"))      # not the same words: hands off
        self.assertIs(other, tables._cells_as_drawn(other, self._page()))


class PageBreakTests(unittest.TestCase):
    """Two paragraphs in a real PDF: the last line of page 1, the first of page 2."""

    def _stitched(self, last, y, head, top=72, bold=False, more=2):
        with tempfile.TemporaryDirectory() as tmp:
            doc = pymupdf.open()
            for _ in range(2):
                doc.new_page(width=612, height=792)
            full = "full " * 18 + "line"

            def put(pno, text, y):
                doc[pno].insert_text((72, y + 11), text, fontsize=11)
                w = pymupdf.get_text_length(text, fontsize=11)
                s = {**_span(text, 72, y, bold=bold and pno == 1),
                     "bbox": [72, y, 72 + w, y + 14]}
                return _line(s)
            before = [put(0, full, y - 16), put(0, last, y)]
            after = [put(1, head, top)] + [put(1, "more text", top + 16 * i) for i in range(1, more)]
            doc.save(Path(tmp) / "source.pdf")
            blocks = [{"type": "paragraph", "lines": before, "page": 1},
                      {"type": "paragraph", "lines": after, "page": 2}]
            with mock.patch.object(run, "CARD", Path(tmp)), \
                    mock.patch.object(run, "_tag_continues", return_value=False), \
                    redirect_stderr(io.StringIO()):
                return len(run.stitch(blocks, printed=True))

    FULL = "full " * 18 + "end."

    def test_a_full_last_line_on_a_full_page_goes_on(self):
        self.assertEqual(1, self._stitched(self.FULL, 696, "In one case"))

    def test_a_short_last_line_ends_its_paragraph(self):
        self.assertEqual(2, self._stitched("The end.", 696, "In one case"))

    def test_an_empty_line_above_the_footer_ends_it(self):
        self.assertEqual(2, self._stitched(self.FULL, 660, "In one case"))

    def test_a_blank_line_opening_the_next_page_ends_it(self):
        self.assertEqual(2, self._stitched(self.FULL, 696, "In one case", top=88))

    def test_a_bold_label_opens_its_own_paragraph(self):
        self.assertEqual(2, self._stitched(self.FULL, 696, "Results", bold=True))

    def test_two_lines_kept_together_leave_one_empty(self):
        cut = "full " * 18 + "this indicates that"
        self.assertEqual(1, self._stitched(cut, 685, "Claude is", more=2))
        self.assertEqual(2, self._stitched(self.FULL, 685, "Claude is", more=2))


class ItemQuoteTests(unittest.TestCase):
    def _blocks(self, x_after):
        item = {"type": "item", "marker_x0": 90, "page": 1,
                "lines": [_line(_span("● One", 90, 100)), _line(_span("includes", 108, 116))]}
        text = lambda t, x, y, **kw: {"type": "paragraph", "page": 1,  # noqa: E731
                                      "lines": [_line(_span(t, x, y))], **kw}
        return [item, text("First story.", 144, 140, quote=True),
                text("while another says", x_after, 164),
                text("Second story.", 144, 188, quote=True),
                {"type": "item", "marker_x0": 90, "page": 1,
                 "lines": [_line(_span("● Two", 90, 212))]}]

    def _md(self, blocks):
        assemble.assign_list_levels(blocks)
        page = {"spans": [], "links": {"uri": [], "goto": []}, "fills": [], "boxes": []}
        return serialize.serialize_blocks(blocks, 1, [page], {})[0]

    def test_quotations_between_an_items_paragraphs_are_the_items(self):
        md = self._md(self._blocks(108))
        self.assertIn("\n    > First story.\n\n    while another says\n\n    > Second story.\n", md)

    def test_a_quotation_before_body_text_is_not(self):
        md = self._md(self._blocks(72))
        self.assertIn("\n> First story.\n\nwhile another says\n\n> Second story.\n", md)

    def test_an_indented_quotation_projects_without_its_mark(self):
        out = mdproj._clean_segment("- One\n\n    > First story.\n", mock.MagicMock(), 0)
        self.assertNotIn(">", out)


class TextTests(unittest.TestCase):
    def test_a_name_wrapped_after_its_hyphen_is_one_word(self):
        self.assertTrue(norm.open_compound("MMMU-\u200b", "Pro"))
        self.assertFalse(norm.open_compound("pre-\u200b", "and post-training"))

    def test_a_line_left_of_its_bullets_leaves_the_list(self):
        def turn(x):
            lines = [_line(_span("●\u200bNever reveal it", 100, 100, line=0)),
                     _line(_span("●\u200bDeny it", 100, 116, line=1)),
                     _line(_span("[...]", x, 132, line=2))]
            block = {"type": "turn", "role": "system", "lines": lines, "page": 1}
            page = {"spans": [], "links": {"uri": [], "goto": []}, "fills": [], "boxes": []}
            return serialize.serialize_blocks([block], 1, [page], {})[0]
        self.assertRegex(turn(82), r"Deny it\n\n[^\n]*\[\.\.\.\]")
        self.assertNotRegex(turn(112), r"Deny it\n\n")

    def test_code_in_a_note_is_code(self):
        span = {**_span("beta-header", 72, 640), "font": "RobotoMono", "zone": "fnbody"}
        page = {"spans": [], "links": {"uri": [], "goto": []}, "fills": [], "boxes": []}
        block = {"type": "footnote", "n": 3, "page": 1, "lines": [_line(
            {**_span("the ", 52, 640), "zone": "fnbody"}, span)]}
        _, marks = assemble.block_text_and_marks(block, page, {})
        self.assertIn("code", [m[0] for m in marks])
        section = mock.MagicMock(fn_defs={}, fn_def_pages={})
        mdproj._clean_segment("[^3]: the `beta-header` flag\n", section, 1)
        self.assertEqual("the beta-header flag", section.fn_defs[3].strip())


if __name__ == "__main__":
    unittest.main()
