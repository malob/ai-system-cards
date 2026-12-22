"""Compare two directories written by trace_run.py, and the committed baselines.

    python compare.py <before dir> <after dir>

For every card with a committed baseline, all of this must be identical or the
exit status is 1: the results before and after, each trial's text and complete
finding list before and after, and the after results and the baseline. Values
are compared as JSON, so ``true`` and ``1`` differ. A baseline recorded before a
card's text last changed can differ from both runs in the label of a resampled
site; the differing fields are listed so that this can be seen.
"""

import json
import sys
from pathlib import Path

from trace_run import file_digest

BASELINES = Path(__file__).resolve().parents[1] / "05-mutation-testing"


def as_json(value) -> str:
    return json.dumps(value, sort_keys=True)


def differences(a, b, at="") -> list[str]:
    if isinstance(a, dict) and isinstance(b, dict) and a.keys() == b.keys():
        return [d for key in a for d in differences(a[key], b[key], f"{at}.{key}")]
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [d for i, (x, y) in enumerate(zip(a, b))
                for d in differences(x, y, f"{at}[{i}]")]
    return [] if as_json(a) == as_json(b) else [f"{at[1:]}: {a!r} -> {b!r}"]


def load_run(directory: Path, name: str) -> tuple[dict, dict]:
    """A completed run's results and trace, or ValueError."""
    results_path, trace_path = directory / f"{name}.json", directory / f"{name}.trace.json"
    if not results_path.exists() or not trace_path.exists():
        raise ValueError(f"no completed run in {directory}")
    results, trace = json.loads(results_path.read_text()), json.loads(trace_path.read_text())
    if trace["results_sha256"] != file_digest(results_path):
        raise ValueError(f"trace and results in {directory} are from different runs")
    trials = sum(result["tried"] for result in results["results"].values())
    if len(trace["trace"]) != trials + 1:
        raise ValueError(f"{len(trace['trace']) - 1} trials traced in {directory}, "
                         f"{trials} in the results")
    return results, trace


def compare_card(baseline: dict, before: tuple[dict, dict],
                 after: tuple[dict, dict]) -> list[str]:
    """Everything that is not identical."""
    (old, old_trace), (new, new_trace) = before, after
    problems = [f"results {d}" for d in differences(old, new)]
    if len(old_trace["trace"]) != len(new_trace["trace"]):
        problems.append("different numbers of trials")
    for index, (a, b) in enumerate(zip(old_trace["trace"], new_trace["trace"])):
        for what, x, y in zip(("text", "finding count", "findings"), a, b):
            if x != y:
                problems.append(f"trial {index} {what}")
    return problems + [f"baseline {d}" for d in differences(baseline, new)]


def main() -> int:
    before, after = Path(sys.argv[1]), Path(sys.argv[2])
    failed = compared = 0
    seconds = [0.0, 0.0]
    print(f"{'card':<55} {'trials':>6} {'before':>8} {'after':>7}")
    for path in sorted(BASELINES.glob("results-*-*.json")):
        baseline, name = json.loads(path.read_text()), path.stem.removeprefix("results-")
        if "card_id" not in baseline:     # a calibration record, not a baseline
            continue
        try:
            runs = load_run(before, name), load_run(after, name)
        except ValueError as error:
            print(f"{baseline['card_id']:<55} NOT COMPARED: {error}")
            failed += 1
            continue
        problems = compare_card(baseline, *runs)
        failed += bool(problems)
        times = [trace["seconds"] for _, trace in runs]
        seconds = [total + time for total, time in zip(seconds, times)]
        trials = len(runs[1][1]["trace"]) - 1
        compared += trials
        print(f"{baseline['card_id']:<55} {trials:>6} {times[0]:>7.1f}s {times[1]:>6.1f}s  "
              + ("identical" if not problems else "DIFFERS: " + "; ".join(problems)))
    print(f"{'total':<55} {compared:>6} {seconds[0]:>7.1f}s {seconds[1]:>6.1f}s  "
          + (f"{failed} card(s) FAILED" if failed else "all identical"))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
