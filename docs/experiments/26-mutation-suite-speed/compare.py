"""Compare two directories written by trace_run.py, and the committed baselines.

    python compare.py <before dir> <after dir>

For every committed baseline: the results file and each trial's complete finding
list, before against after (these must be identical), and the after results
against the committed baseline (key-sorted JSON). A baseline recorded before a
card's text last changed can differ from both runs in the label of a resampled
site; the differing fields are listed.
"""

import json
import sys
from pathlib import Path

BASELINES = Path(__file__).resolve().parents[1] / "05-mutation-testing"


def load(path: Path):
    return json.loads(path.read_text()) if path.exists() else None


def differences(a, b, at="") -> list[str]:
    if isinstance(a, dict) and isinstance(b, dict) and a.keys() == b.keys():
        return [d for key in a for d in differences(a[key], b[key], f"{at}.{key}")]
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [d for i, (x, y) in enumerate(zip(a, b))
                for d in differences(x, y, f"{at}[{i}]")]
    return [] if a == b else [f"{at[1:]}: {a!r} -> {b!r}"]


def main() -> int:
    before, after = Path(sys.argv[1]), Path(sys.argv[2])
    failed = 0
    seconds = [0.0, 0.0]
    print(f"{'card':<55} {'trials':>6} {'before':>8} {'after':>7}  results    findings   baseline")
    for path in sorted(BASELINES.glob("results-*-*.json")):
        baseline, name = load(path), path.stem.removeprefix("results-")
        if "card_id" not in baseline:     # a calibration record, not a baseline
            continue
        results, earlier = load(after / f"{name}.json"), load(before / f"{name}.json")
        old, new = load(before / f"{name}.trace.json"), load(after / f"{name}.trace.json")
        if not (results and earlier and old and new):
            print(f"{baseline['card_id']:<55} not run")
            failed += 1
            continue
        same, traced = results == earlier, old["trace"] == new["trace"]
        failed += not (same and traced)
        seconds = [seconds[0] + old["seconds"], seconds[1] + new["seconds"]]
        stale = differences(baseline, results)
        print(f"{baseline['card_id']:<55} {len(new['trace']) - 1:>6} "
              f"{old['seconds']:>7.1f}s {new['seconds']:>6.1f}s  "
              f"{'identical' if same else 'DIFFER   '}  "
              f"{'identical' if traced else 'DIFFER   '}  "
              f"{'identical' if not stale else '; '.join(stale)}")
    print(f"{'total':<62} {seconds[0]:>7.1f}s {seconds[1]:>6.1f}s")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
