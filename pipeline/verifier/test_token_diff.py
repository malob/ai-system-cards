"""token_diff.TokenMatcher must be difflib, only faster."""

import random
import re
import sys
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

import token_diff  # noqa: E402


def edited(tokens: list[str], rng: random.Random, edits: int) -> list[str]:
    """Mutation-suite-shaped local edits, plus moved and repeated runs."""
    out = list(tokens)
    for _ in range(edits):
        at, size = rng.randrange(len(out) + 1), rng.choice((1, 1, 2, 5, 40))
        run = out[at:at + size]
        shape = rng.choice(("delete", "replace", "duplicate", "move", "swap"))
        if shape == "duplicate":
            out[at:at] = run
            continue
        out[at:at + size] = {"replace": [f"new{rng.random()}"],
                             "swap": run[::-1]}.get(shape, [])
        if shape == "move":
            to = rng.randrange(len(out) + 1)
            out[to:to] = run
    return out


class TokenMatcherTests(unittest.TestCase):
    def assert_same(self, a, b, block):
        expected = token_diff.difflib_matcher(a, b)
        # short repetitive texts reach the cap; without it they test the runs
        for overlap in (token_diff.MAX_OVERLAP, float("inf")):
            with mock.patch.object(token_diff, "MAX_OVERLAP", overlap):
                actual = token_diff.TokenMatcher(a, b, block)
                self.assertEqual(actual.get_opcodes(), expected.get_opcodes())
                self.assertEqual(
                    actual.get_matching_blocks(), expected.get_matching_blocks())

    def test_small_alphabets_where_every_tie_break_matters(self):
        rng = random.Random(1)
        for case in range(3000):
            alphabet = "ab" if case % 2 else "abcd"
            a = [rng.choice(alphabet) for _ in range(rng.randrange(60))]
            b = ([rng.choice(alphabet) for _ in range(rng.randrange(60))]
                 if case % 3 else edited(a, rng, 2))
            with self.subTest(case=case):
                self.assert_same(a, b, rng.choice((1, 2, 3, 5)))

    def test_periodic_runs_align_on_the_earliest_copy(self):
        rng = random.Random(2)
        for case in range(400):
            period = [f"t{k}" for k in range(rng.randrange(1, 9))]
            a = period * rng.randrange(1, 25)
            b = edited(a, rng, rng.randrange(1, 4))
            with self.subTest(case=case):
                self.assert_same(a, b, rng.choice((2, 4, 16)))

    def test_every_window_returns_the_run_difflib_returns(self):
        rng = random.Random(3)
        for case in range(60):
            a = [rng.choice("abc") for _ in range(200)]
            b = edited(a, rng, 6)
            fast = token_diff.TokenMatcher(a, b, 3)
            with mock.patch.object(token_diff, "MAX_OVERLAP", float("inf")):
                fast.find_longest_match()     # finds and keeps the runs
            plain = token_diff.difflib_matcher(a, b)
            for _ in range(60):
                alo, ahi = sorted(rng.sample(range(len(a) + 1), 2))
                blo, bhi = sorted(rng.sample(range(len(b) + 1), 2))
                with self.subTest(case=case, window=(alo, ahi, blo, bhi)):
                    self.assertEqual(
                        fast.find_longest_match(alo, ahi, blo, bhi),
                        plain.find_longest_match(alo, ahi, blo, bhi))

    def test_real_prose_with_local_edits(self):
        prose = re.findall(r"\S+", (token_diff.__doc__ or "") + "".join(
            path.read_text() for path in sorted(HERE.glob("*.py"))[:12]))
        rng = random.Random(4)
        for case in range(60):
            start = rng.randrange(len(prose) - 3000)
            a = prose[start:start + 3000]
            with self.subTest(case=case):
                self.assert_same(a, edited(a, rng, rng.randrange(1, 5)), token_diff.BLOCK)

    def test_endlessly_repeating_text_keeps_no_index_and_stays_exact(self):
        # Codex review, experiment 26: one run per pair of repeats, 15n^2 of them
        for repeats in (8, 24):
            text = (["0"] * 31 + ["1"]) * repeats
            matcher = token_diff.TokenMatcher(text, list(text))
            self.assertEqual(matcher.get_opcodes(),
                             [("equal", 0, len(text), 0, len(text))])
            self.assertLessEqual(
                sum(length for length, _, _ in matcher._runs),
                token_diff.MAX_OVERLAP * 2 * len(text))
            self.assert_same(text, edited(text, random.Random(repeats), 3),
                             token_diff.BLOCK)

    def test_a_reused_matcher_forgets_the_old_sequences(self):
        fast = token_diff.TokenMatcher(["x"] * 40, ["x"] * 40)
        plain = token_diff.difflib_matcher(["x"] * 40, ["x"] * 40)
        self.assertEqual(fast.get_opcodes(), plain.get_opcodes())
        for name, sequences in (("set_seq2", (["y"] * 40,)), ("set_seq1", (["y"] * 50,)),
                                ("set_seqs", (["x"] * 33, ["z"] + ["x"] * 33))):
            with self.subTest(method=name):
                getattr(fast, name)(*sequences)
                getattr(plain, name)(*sequences)
                self.assertEqual(fast.get_opcodes(), plain.get_opcodes())

    def test_empty_and_disjoint_streams(self):
        for a, b in (([], []), (["x"], []), ([], ["x"]), (["x"] * 40, ["y"] * 40)):
            with self.subTest(a=a[:1], b=b[:1]):
                self.assert_same(a, b, 4)


if __name__ == "__main__":
    unittest.main()
