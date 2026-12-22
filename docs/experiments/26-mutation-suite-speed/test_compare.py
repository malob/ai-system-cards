"""The comparison must not certify a failed, partial or different run.

    python -m unittest discover -s docs/experiments/26-mutation-suite-speed
"""

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

import compare  # noqa: E402

RESULTS = {"card_id": "vendor/card", "results": {"drop-negation": {
    "tried": 2, "detected": 2,
    "details": [{"site": "not", "detected": True}, {"site": "not", "detected": True}]}}}
TRACE = [["base", 0, "f0"], ["text-a", 1, "f1"], ["text-b", 1, "f1"]]


class CompareTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.dir = Path(directory.name)

    def run_of(self, results=RESULTS, trace=TRACE):
        path = self.dir / "vendor-card.json"
        path.write_text(json.dumps(results))
        (self.dir / "vendor-card.trace.json").write_text(json.dumps({
            "seconds": 1, "results_sha256": compare.file_digest(path), "trace": trace}))
        return compare.load_run(self.dir, "vendor-card")

    def test_identical_runs_agree(self):
        self.assertEqual(compare.compare_card(RESULTS, self.run_of(), self.run_of()), [])

    def test_a_trial_run_twice_in_place_of_its_twin_is_seen(self):
        swapped = self.run_of(trace=[TRACE[0], TRACE[1], TRACE[1]])
        self.assertEqual(compare.compare_card(RESULTS, self.run_of(), swapped),
                         ["trial 2 text"])

    def test_true_is_not_one(self):
        loose = copy.deepcopy(RESULTS)
        loose["results"]["drop-negation"]["details"][0]["detected"] = 1
        self.assertTrue(compare.compare_card(RESULTS, self.run_of(), self.run_of(loose)))

    def test_a_baseline_difference_counts(self):
        baseline = copy.deepcopy(RESULTS)
        baseline["results"]["drop-negation"]["detected"] = 1
        run = self.run_of()
        self.assertEqual(compare.compare_card(baseline, run, run),
                         ["baseline results.drop-negation.detected: 1 -> 2"])

    def test_missing_partial_or_mismatched_files_are_not_a_run(self):
        with self.assertRaisesRegex(ValueError, "no completed run"):
            compare.load_run(self.dir, "vendor-card")
        with self.assertRaisesRegex(ValueError, "1 trials traced"):
            self.run_of(trace=TRACE[:2])
        self.run_of()
        (self.dir / "vendor-card.json").write_text(json.dumps(RESULTS) + "\n")
        with self.assertRaisesRegex(ValueError, "different runs"):
            compare.load_run(self.dir, "vendor-card")

    def test_a_failed_run_leaves_nothing_behind(self):
        checkout = self.dir / "checkout/pipeline/verifier"
        checkout.mkdir(parents=True)
        (checkout / "mutate.py").write_text(
            "import types\ncalibrate = types.SimpleNamespace("
            "mdproj=types.SimpleNamespace(sections_at_ref=None))\n"
            "collect_composite_flags = None\ndef main(): raise SystemExit(2)\n")
        self.run_of()
        result = subprocess.run(
            [sys.executable, str(HERE / "trace_run.py"), str(self.dir / "checkout"),
             str(self.dir)], env={"CARD": "vendor/card"}, capture_output=True)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(list(self.dir.glob("vendor-card*")), [])


if __name__ == "__main__":
    unittest.main()
