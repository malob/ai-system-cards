"""Classes added with Claude Haiku 5.5 (D87): paragraphs set with no space
between them, images drawn more than once on a page, a merged table label read
as a label plus an empty cell, and brackets hanging out of a centred column.
Each test pairs the new behaviour with the control that must not change."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import pymupdf as fitz

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "generate"))
sys.path.insert(0, str(HERE.parent))

import calibrate  # noqa: E402
import oracle  # noqa: E402
import run  # noqa: E402
import serialize  # noqa: E402
import tables  # noqa: E402


def _para(*lines):
    return {"type": "paragraph", "page": 1,
            "lines": [{"text": t, "bbox": [72, 100 + 14 * i, x1, 112 + 14 * i]}
                      for i, (t, x1) in enumerate(lines)]}


def _tags(*idents):
    return [((72, 100 + 14 * i, 540, 112 + 14 * i), (("Document", 0), t))
            for i, t in enumerate(idents)]


class TaggedParagraphTests(unittest.TestCase):
    def split(self, block, *idents):
        with mock.patch.dict(run._TAG_LINES, {1: _tags(*idents)}):
            return [[ln["text"] for ln in b["lines"]] for b in run.split_tagged_paragraphs([block])]

    BLOCK = (("A monitor would need the whole of this line here", 540),
             ("to check it.", 140), ("Our evaluations suggest that it was poor.", 500))

    def test_two_tagged_paragraphs_part(self):
        self.assertEqual(2, len(self.split(_para(*self.BLOCK), ("P", 7), ("P", 7), ("P", 8))))

    def test_one_tagged_paragraph_does_not(self):
        self.assertEqual(1, len(self.split(_para(*self.BLOCK), ("P", 7), ("P", 7), ("P", 7))))

    def test_a_sentence_running_on_does_not(self):
        lines = (self.BLOCK[0], ("to check it and", 160), self.BLOCK[2])
        self.assertEqual(1, len(self.split(_para(*lines), ("P", 7), ("P", 7), ("P", 8))))

    def test_a_full_line_does_not(self):
        lines = (self.BLOCK[0], ("to check it, which is a long sentence that ends.", 535), self.BLOCK[2])
        self.assertEqual(1, len(self.split(_para(*lines), ("P", 7), ("P", 7), ("P", 8))))

    def test_an_untagged_page_does_not(self):
        with mock.patch.dict(run._TAG_LINES, {1: []}):
            self.assertEqual(1, len(run.split_tagged_paragraphs([_para(*self.BLOCK)])))


class RepeatedImageTests(unittest.TestCase):
    def test_draws_are_listed_once_each_in_drawing_order(self):
        doc = fitz.open()
        page = doc.new_page()
        first, second = (fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 4, 4), False) for _ in range(2))
        first.clear_with(10)
        second.clear_with(200)
        a, b, c = fitz.Rect(10, 10, 50, 50), fitz.Rect(10, 60, 50, 100), fitz.Rect(10, 110, 50, 150)
        xref = page.insert_image(a, pixmap=first)
        page.insert_image(b, pixmap=second)
        page.insert_image(c, xref=xref)
        self.assertEqual([a, b, c], [r.round() for r in map(fitz.Rect, oracle._image_rects(page))])

    def _card(self, tmp, exclusions):
        card = Path(tmp)
        (card / "extracted").mkdir()
        (card / "extracted/figures-map.json").write_text(json.dumps({"73": ["p073-1.png", "p073-2.png", "p073-3.png"]}))
        (card / "source-inventory.json").write_text(json.dumps({"figure_exclusions": exclusions}))
        return card

    def test_only_a_reviewed_repeat_leaves_the_figure_map(self):
        for kind, want in (("duplicate-draw", ["p073-1.png", "p073-2.png"]),
                           ("allow-skip", ["p073-1.png", "p073-2.png", "p073-3.png"])):
            with tempfile.TemporaryDirectory() as tmp:
                card = self._card(tmp, [{"kind": kind, "filename": "p073-3.png", "reason": "r"}])
                with mock.patch.object(calibrate, "CARD", card):
                    self.assertEqual(want, calibrate._load_figures_map()["73"], kind)

    def test_only_a_reviewed_skip_is_noted(self):
        with tempfile.TemporaryDirectory() as tmp:
            card = self._card(tmp, [{"kind": "allow-skip", "filename": "p073-2.png", "reason": " a strip "},
                                    {"kind": "duplicate-draw", "filename": "p073-3.png", "reason": "r"}])
            serialize._reviewed_skips.cache_clear()
            try:
                with mock.patch.object(serialize.cardcfg, "CARD", card):
                    self.assertEqual({"p073-2.png": "a strip"}, serialize._reviewed_skips())
            finally:
                serialize._reviewed_skips.cache_clear()


def _span(text, x0, y, x1, size=9.5):
    return {"text": text, "bbox": [x0, y, x1, y + 12], "zone": "body", "size": size,
            "bold": False, "italic": False, "color": "#101010", "font": "Lora"}


class MergedLabelTests(unittest.TestCase):
    """Table 8.1.A p.111: a label merged over two columns, which docling reads
    as the label plus an empty cell."""

    # the dash sits right of the numbers in a centred column, so the page
    # shows one column edge too many there and none for the lone sub-label
    ROWS = [["SWE-Bench Pro", None, "64.8", "81.3", "–"], ["Terminal-Bench", None, "51.7", "63.9", "40.6"],
            ["Multimodal", None, "30.7", "54.3", "–"], ["OSWorld", None, "72.5", "79.1", "–"], ["MMMU", None, "71.2", "78.4", "65.1"],
            ["CharXiv", None, "74.0", "80.2", "70.9"], ["GDPval", "Elo", "15.1", "16.9", "14.3"]]

    def _run(self):
        spans = [_span(c, x, 100 + 30 * i, x + (50 if k < 2 else 20)) for i, row in enumerate(self.ROWS)
                 for k, (c, x) in enumerate(zip(row, (77, 170, 273, 347, 501 if row[4] == "–" else 494))) if c]
        tags = [{"table": 1, "rows": [{"tr": i, "cells": [
            {"tag": "TD", "index": k, "paras": [{"i": 0, "lines": [[77, 100 + 30 * i, 500, 112 + 30 * i, c]]}]}
            for k, c in enumerate(filter(None, r))]} for i, r in enumerate(self.ROWS)]}]
        page = {"spans": spans, "tags": tags, "vrules": [], "hrules": [], "fills": [], "boxes": []}
        html = "<table><tbody>" + "".join(
            "<tr>" + "".join(f"<td>{c or ''}</td>" for c in r) + "</tr>" for r in self.ROWS) \
            + "</tbody></table>"
        return html, tables._repair_rotation(html, [70, 90, 540, 300], page)

    def test_the_scores_stay_in_their_columns(self):
        html, out = self._run()
        self.assertEqual(html, out)


class HangingBracketTests(unittest.TestCase):
    """Table 8.1.A p.111: '(xhigh)' centred under '45.8', each bracket its own
    run, the opening one left of everything above it."""

    @staticmethod
    def _cell():
        page = {"spans": [_span("Model", 77, 80, 137), _span("Score", 322, 80, 352),
                          _span("Haiku", 77, 100, 120), _span("45.8", 330, 100, 350),
                          _span("(", 318, 114, 321, 7), _span("xhigh", 321, 114, 358, 7),
                          _span(")", 358, 114, 361, 7),
                          _span("Other", 77, 140, 120), _span("7", 337, 140, 343)],
                "tags": [], "vrules": [], "hrules": [], "fills": [], "boxes": [], "rules": [], "pills": [],
                "links": {"uri": [], "goto": []}}
        html = ("<table><tbody><tr><th>Model</th><th>Score</th></tr>"
                "<tr><td>Haiku</td><td>45.8 (xhigh)</td></tr><tr><td>Other</td><td>7</td></tr></tbody></table>")
        return tables._restyle_cells(html, [70, 75, 520, 160], page)

    def test_the_brackets_share_the_small_tier(self):
        out = self._cell()
        self.assertRegex(out, r"45\.8.*<small>\(xhigh\)</small>")

    def test_a_full_size_bracket_is_left_to_the_text_already_read(self):
        # risk-report-2026-08 p.184: 'list in' | 'appendix' | ')', where the
        # bracket completed a segmentation that lost the space before the link
        spans = [_span("Kind", 77, 80, 137), _span("Use", 322, 80, 352),
                 _span("Legacy (see", 77, 100, 140), _span("7", 337, 100, 343),
                 _span("list in", 77, 112, 107), _span("appendix", 77, 124, 125), _span(")", 125, 124, 131),
                 _span("Other", 77, 150, 120), _span("8", 337, 150, 343)]
        page = {"spans": spans, "tags": [], "vrules": [], "hrules": [], "fills": [], "boxes": [],
                "rules": [], "pills": [], "links": {"uri": [], "goto": []}}
        html = ("<table><tbody><tr><th>Kind</th><th>Use</th></tr>"
                "<tr><td>Legacy (see list in appendix)</td><td>7</td></tr>"
                "<tr><td>Other</td><td>8</td></tr></tbody></table>")
        self.assertEqual(html, tables._restyle_cells(html, [70, 75, 520, 170], page))


class MissingTableCacheTests(unittest.TestCase):
    def test_a_fresh_checkout_is_refused_and_a_new_card_is_not(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache, sections = Path(tmp) / "tables.json", Path(tmp) / "sections"
            sections.mkdir()
            stub = sections / "01.md"
            stub.write_text("<!-- source: source.pdf pages 1-2 -->\n")
            self.assertFalse(run.missing_table_cache(cache, sections))
            stub.write_text("<table><tbody></tbody></table>\n")
            self.assertTrue(run.missing_table_cache(cache, sections))
            cache.write_text("{}")
            self.assertFalse(run.missing_table_cache(cache, sections))


if __name__ == "__main__":
    unittest.main()
