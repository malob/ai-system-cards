"""Class added when Gemini Helium's browser print was replaced by a Google Docs
export (D90): a return typed only to make a phrase fit its column."""

import sys
import unittest
from pathlib import Path

HERE = Path(__file__).parent
for p in (HERE, HERE.parent, HERE.parent / "generate"):
    sys.path.insert(0, str(p))

import tables  # noqa: E402

Z = "\u200b"


def _cell(*lines):
    """One tagged paragraph: (text, x0, x1) lines, 12pt apart."""
    return {"paras": [{"lines": [(x0, 100 + 12 * i, x1, 112 + 12 * i, text)
                                 for i, (text, x0, x1) in enumerate(lines)]}]}


class FittingReturnTests(unittest.TestCase):
    def test_a_return_that_only_fits_a_name_to_its_column_is_not_a_break(self):
        # Table 5.1 p.50: its siblings 'Gemini' / 'Helium' simply wrap
        self.assertEqual({}, tables._tag_cell_breaks(
            _cell(("Gemini" + Z, 462, 499), ("Neon ", 466, 494))))

    def test_a_return_between_statements_stays(self):
        for cell, at in (
                (_cell(("Lower CI" + Z, 80, 120), ("(global) ", 80, 118)), 7),
                (_cell(("Carbon: 0.0%." + Z, 80, 150), ("Argon: 4.1%. ", 80, 145)), 12),
                # the next word would have fitted: a deliberate return
                (_cell(("Security team subgoal" + Z, 80, 180),
                       ("We will improve our detection of it ", 80, 260)), 19)):
            self.assertEqual({at: "<br>"}, tables._tag_cell_breaks(cell))


if __name__ == "__main__":
    unittest.main()
