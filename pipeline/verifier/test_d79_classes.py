"""Classes added with the risk-document batch (D79): a table built from a
complete drawn grid on a reviewed table page docling returned nothing for,
and chip labels written as quoted YAML keys. Each test pairs the new
behaviour with the control that must not change."""

import re
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "generate"))

import tables  # noqa: E402


def _span(text, x0, y0, x1):
    return {"text": text, "bbox": [x0, y0, x1, y0 + 12], "zone": "body",
            "bold": False, "italic": False, "size": 11}


class RuledGridSynthesisTests(unittest.TestCase):
    # aird-risk-update-2026-12 p.47: a tinted label column and one tall cell
    PAGE = {
        "hrules": [[65, 72, 547, 72], [65, 716, 547, 716], [192, 316, 257, 316]],
        "vrules": [[66, 72, 66, 717], [186, 72, 186, 717], [546, 72, 546, 717]],
        "spans": [_span("and systematic:", 200, 80, 300),
                  _span("We will keep our public Constitution", 210, 100, 500)],
    }

    def test_complete_grid_becomes_a_table(self):
        t = tables._synthesize_ruled_table(self.PAGE)
        self.assertIsNotNone(t)
        self.assertEqual(1, t["html"].count("<tr>"))
        self.assertIn("<td></td><td>and systematic: We will keep our public Constitution</td>",
                      t["html"])

    def test_single_column_box_is_not_a_table(self):
        box = {**self.PAGE, "vrules": [[66, 72, 66, 717], [546, 72, 546, 717]]}
        self.assertIsNone(tables._synthesize_ruled_table(box))

    def test_partial_vertical_rule_does_not_split_columns(self):
        page = {**self.PAGE, "vrules": [[66, 72, 66, 717], [186, 72, 186, 300],
                                        [546, 72, 546, 717]]}
        self.assertIsNone(tables._synthesize_ruled_table(page))


class QuotedChipLabelTests(unittest.TestCase):
    BLOCK = '''  "Confidence: High":     "#0a53a8"
  Research engineering:   "#bfe1f6"
'''

    def test_quoted_and_bare_labels_parse_alike(self):
        found = {m.group(2): m.group(1).strip().strip('"')
                 for m in re.finditer(r"^  (.+?):\s+\"(#[0-9a-f]{6})\"", self.BLOCK, re.M)}
        self.assertEqual({"#0a53a8": "Confidence: High", "#bfe1f6": "Research engineering"},
                         found)


if __name__ == "__main__":
    unittest.main()
