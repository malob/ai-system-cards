"""The mutation suite's fast path must decide exactly what the plain path does.

The gates choose their card when they are imported, so these tests run them in
subprocesses on the smallest card.
"""

import json
import os
import pickle
import random
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))

import mutate  # noqa: E402

CARD = "anthropic/aird-risk-update-2026-12"
SITE_INSTALLED = (REPO / "site/node_modules").is_dir()

# Starts with no oracle cache, as a fresh checkout does.
SHARED_FACTS_CHECK = """
import copy, json, sys, tempfile
from pathlib import Path
sys.path.insert(0, "pipeline/verifier")
import calibrate, mutate

files = {p.name: p.read_text() for p in sorted(mutate.SECTIONS.glob("*.md"))}
trials = [None] + [trial for kind in mutate.CLASSES
                   for trial in mutate.plan_trials(kind, files, per_class=1, seed=5) or []]
pdf = calibrate.CARD / "source.pdf"
with tempfile.TemporaryDirectory() as cache:
    calibrate.cardcfg.ORACLE_CACHE = Path(cache) / "oracle.json"
    pages = mutate.read_oracle_pages()
    assert pages == json.loads(calibrate.cardcfg.ORACLE_CACHE.read_text())
    facts = calibrate.SourceFacts(
        pages, calibrate.l2_links.load_source(pdf), calibrate.raw_footnotes.observe(pdf))
    before = copy.deepcopy(facts)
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
assert facts == before, "a gate modified the shared source facts"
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


class RunInputTests(unittest.TestCase):
    """Every process must read the same card (Codex review, experiment 26)."""

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.card = Path(directory.name) / "card"
        (self.card / "extracted/pages").mkdir(parents=True)
        (self.card / "style-manifest.yaml").write_text("toc_pages: [2]\n")
        cache = Path(directory.name) / "oracle.json"
        cache.write_text("[]")
        for target, name, value in (
                (mutate.calibrate, "CARD", self.card),
                (mutate.calibrate.cardcfg, "ORACLE_CACHE", cache)):
            patcher = mock.patch.object(target, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.cache = cache
        self.inputs = mutate.card_inputs_sha256()

    def test_an_edited_added_or_removed_file_is_a_different_card(self):
        manifest = self.card / "style-manifest.yaml"
        for change in (lambda: manifest.write_text("toc_pages: []\n"),
                       lambda: (self.card / "accepted.json").write_text("{}"),
                       manifest.unlink,
                       lambda: self.cache.write_text("[{}]")):
            before = mutate.card_inputs_sha256()
            mutate.require_same_inputs(before)
            change()
            with self.assertRaises(mutate.RunInputError):
                mutate.require_same_inputs(before)

    def test_page_renders_and_hidden_files_are_not_inputs(self):
        (self.card / "extracted/pages/p-001.png").write_bytes(b"render")
        (self.card / ".DS_Store").write_bytes(b"finder")
        mutate.require_same_inputs(self.inputs)

    def test_a_worker_that_starts_after_an_edit_runs_nothing(self):
        (self.card / "style-manifest.yaml").write_text("toc_pages: []\n")
        with mock.patch.object(mutate, "_exit_with_parent"), \
                mock.patch.object(mutate, "TrialLane") as lane:
            mutate._prepare_pool_lane({}, None, False, self.inputs)
            with self.assertRaises(mutate.RunInputError):
                mutate._pool_lane_flags(None)
            with self.assertRaises(mutate.RunInputError):
                mutate._source_inventory_flags(self.inputs)
        lane.assert_not_called()

    def test_the_oracle_cache_is_complete_before_any_worker_starts(self):
        self.cache.unlink()

        def extract(_pdf, *, cache):
            if cache.exists():
                return json.loads(cache.read_text())
            cache.write_text(json.dumps([{"footnotes": {7: "note"}}]))
            return [{"footnotes": {7: "note"}}]

        started = []

        def runner(_files, oracle_pages, inputs, *, jobs, reference):
            # what a cached gate run sees, not the first extraction's integers
            self.assertEqual(oracle_pages, [{"footnotes": {"7": "note"}}])
            self.assertEqual(json.loads(self.cache.read_text()), oracle_pages)
            mutate.require_same_inputs(inputs)
            started.append(reference)
            raise mutate.RunInputError("stop here")

        for options in ([], ["--reference"]):
            self.cache.unlink(missing_ok=True)
            with mock.patch.object(mutate.calibrate.oracle, "extract", extract), \
                    mock.patch.object(mutate, "trial_runner", runner), \
                    mock.patch.object(sys, "argv", [
                        "mutate.py", "--per-class", "1", "--classes", "drop-marker",
                        "--json", str(self.card / "out.json"), *options]), \
                    self.assertRaises(mutate.RunInputError):
                mutate.main()
        self.assertEqual(started, [False, True])

    def test_the_error_survives_the_trip_from_a_worker(self):
        error = pickle.loads(pickle.dumps(mutate.RunInputError("changed")))
        self.assertEqual(str(error), "changed")


NOTICE = ("warning: The `fitz` API is deprecated and will be removed in future. "
          "Use `import pymupdf` instead.")


@unittest.skipUnless(shutil.which("jq"), "the documented command uses jq")
class DocumentedCommandTests(unittest.TestCase):
    def test_the_all_card_loop_stops_and_fails_at_the_first_failing_card(self):
        guide = (REPO / "CLAUDE.md").read_text()
        loop = guide[guide.index("( for b in docs/experiments/05-mutation-testing/"):]
        loop = loop[:loop.index("\ndone )") + len("\ndone )")]
        for passing in (0, 2):
            with self.subTest(passing=passing), tempfile.TemporaryDirectory() as tmp:
                calls, fake = Path(tmp) / "calls", Path(tmp) / "uv"
                fake.write_text(
                    f'#!/usr/bin/env bash\necho "$CARD" >> "{calls}"\n'
                    f'[ "$(wc -l < "{calls}")" -le {passing} ]\n')
                fake.chmod(0o755)
                result = subprocess.run(
                    ["bash", "-c", loop], cwd=REPO, capture_output=True, text=True,
                    env={**os.environ, "PATH": f"{tmp}:{os.environ['PATH']}"})
                self.assertNotEqual(result.returncode, 0, result.stderr)
                self.assertEqual(len(calls.read_text().split()), passing + 1)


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
                # PyMuPDF prints its import notice once per process, the text and
                # its line end separately: two workers' notices can share a line
                printed = result.stdout.replace(NOTICE, "").splitlines()
                report = [line for line in printed
                          if line and not line.startswith("wrote ")]
                self.assertTrue(report)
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
