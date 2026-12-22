"""The mutation suite's fast path must decide exactly what the plain path does.

The gates choose their card when they are imported, so these tests run them in
subprocesses on the smallest card.
"""

import json
import os
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))

import mutate  # noqa: E402

CARD = "anthropic/aird-risk-update-2026-12"
SITE_INSTALLED = (REPO / "site/node_modules").is_dir()

SHARED_FACTS_CHECK = """
import json, sys, tempfile
from pathlib import Path
sys.path.insert(0, "pipeline/verifier")
import calibrate, mutate

pdf = calibrate.CARD / "source.pdf"
def read_facts():
    calibrate.l2_links._load_source_cached.cache_clear()
    calibrate.raw_footnotes._observe_cached.cache_clear()
    return calibrate.SourceFacts(
        calibrate.oracle.extract(pdf, cache=calibrate.cardcfg.ORACLE_CACHE),
        calibrate.l2_links.load_source(pdf), calibrate.raw_footnotes.observe(pdf))

files = {p.name: p.read_text() for p in sorted(mutate.SECTIONS.glob("*.md"))}
facts = read_facts()
trials = [None] + [trial for kind in mutate.CLASSES
                   for trial in mutate.plan_trials(kind, files, per_class=1, seed=5) or []]
found = []
for trial in trials:
    with tempfile.TemporaryDirectory() as tmp:
        for name, text in {**files, **({trial.file: trial.text} if trial else {})}.items():
            (Path(tmp) / name).write_text(text)
        plain, shared = (calibrate.collect_flags(
            tmp, prevalidated_source_inventory_flags=(), source_facts=source)
            for source in (None, facts))
    assert plain == shared, trial
    found.append(len(plain))
assert facts == read_facts(), "a gate modified the shared source facts"
print(json.dumps(found))
"""


def run_python(*args, **env):
    return subprocess.run(
        [sys.executable, *args], cwd=REPO, text=True, capture_output=True,
        env={**os.environ, "CARD": CARD, **env})


class SharedSourceTests(unittest.TestCase):
    def test_shared_source_facts_change_no_finding(self):
        result = run_python("-c", SHARED_FACTS_CHECK)
        self.assertEqual(result.returncode, 0, result.stderr[-2000:])
        counts = json.loads(result.stdout.splitlines()[-1])
        self.assertGreater(len(counts), 20)
        self.assertGreater(len(set(counts)), 1)   # the mutations did reach the gates


class TrialPlanTests(unittest.TestCase):
    FILES = {
        "01.md": "Prose with 12 and 34 in it.\n\nMore than 56 of them, not 78.\n",
        "02.md": "Nothing to change here.\n",
        "03.md": "At least 9 of 10 did not.\n",
    }

    def test_plan_draws_what_the_serial_loop_drew(self):
        for kind in ("change-number", "drop-negation", "change-comparator"):
            rng = mutate.class_rng(5, kind)
            eligible = [name for name, text in self.FILES.items()
                        if mutate.mutations(kind, text, random.Random(0)) is not None]
            expected = []
            for index in range(8):
                name = rng.choice(eligible)
                expected.append((kind, index, name,
                                 *mutate.mutations(kind, self.FILES[name], rng)))
            with self.subTest(kind=kind):
                self.assertEqual(
                    mutate.plan_trials(kind, self.FILES, per_class=8, seed=5), expected)

    def test_a_class_with_no_site_is_not_applicable_rather_than_empty(self):
        self.assertIsNone(
            mutate.plan_trials("flatten-chip", self.FILES, per_class=8, seed=5))


@unittest.skipUnless(SITE_INSTALLED, "needs the site's packages (pnpm install)")
class WholeSuiteTests(unittest.TestCase):
    def suite(self, out: Path, *options, **env):
        return run_python(
            "pipeline/verifier/mutate.py", "--per-class", "2", "--json", str(out),
            "--classes", "swap-words", "repoint-link", "change-fn-value", "drop-marker",
            *options, **env)

    def test_worker_count_and_reference_path_write_identical_results(self):
        with tempfile.TemporaryDirectory() as tmp:
            written = []
            for index, options in enumerate((
                    ("--jobs", "1"), ("--jobs", "3"), ("--jobs", "3", "--reference"))):
                out = Path(tmp) / f"{index}.json"
                result = self.suite(out, *options)
                self.assertEqual(result.returncode, 0, result.stderr[-2000:])
                # PyMuPDF prints its import notice once per process
                report = [line for line in result.stdout.splitlines()
                          if not line.startswith(("warning: ", "wrote "))]
                written.append((out.read_bytes(), report))
            self.assertEqual(written[0], written[1])
            self.assertEqual(written[0], written[2])

    def test_a_renderer_that_cannot_start_stops_the_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out.json"
            result = self.suite(out, "--jobs", "2", PATH=tmp)
            self.assertEqual(result.returncode, 2, result.stderr[-2000:])
            self.assertIn("cannot start rendered-DOM authority", result.stderr)
            self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
