"""Run a checkout's mutation suite and record what every trial gated and found.

    env CARD=vendor/slug python trace_run.py <checkout> <out dir> [mutate.py options]

The results JSON keeps five booleans and a count per trial. This records, for
the unmutated card and then each trial in order, a digest of the section text
the gates read, the number of findings, and a digest of the full ordered list
of findings. Two versions of the suite can then be compared trial by trial, and
two trials with the same findings cannot stand in for each other.

It works on the serial suite and the parallel one. Everything is recorded in the
process that ran the gates. Nothing is written unless the run succeeds, and the
trace names the results file it belongs to.
"""

import hashlib
import json
import os
import sys
import time
from contextlib import contextmanager
from pathlib import Path


def digest(value) -> str:
    return hashlib.sha256(json.dumps(
        value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def file_digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Findings(list):
    """A trial's findings, with the record of what produced them."""


def record_gate_runs(mutate) -> None:
    """Make ``collect_composite_flags`` return ``Findings``."""
    collect, read = mutate.collect_composite_flags, mutate.calibrate.mdproj.sections_at_ref
    seen = {}

    def sections_at_ref(*args):
        seen["sections"] = read(*args)
        return seen["sections"]

    def recorded(ref, section_texts, *args, **kwargs):
        flags = Findings(collect(ref, section_texts, *args, **kwargs))
        # the gates and the renderer must have been given the same text
        assert dict(seen["sections"]) == section_texts
        flags.record = [digest(seen["sections"]), len(flags), digest(flags)]
        return flags

    mutate.calibrate.mdproj.sections_at_ref = sections_at_ref
    mutate.collect_composite_flags = recorded


def recorded_lane_flags(trial):
    """``mutate._pool_lane_flags`` in a worker, with its gate runs recorded."""
    import mutate
    if not getattr(mutate, "recorded_here", False):
        record_gate_runs(mutate)
        mutate.recorded_here = True
    return mutate._pool_lane().flags(trial)


def trace_parallel(mutate, trace: list) -> None:
    runner = mutate.trial_runner

    @contextmanager
    def traced_runner(*args, **kwargs):
        with runner(*args, **kwargs) as (submit, inventory):
            def traced_submit(trial):
                wait = submit(trial)

                def findings():
                    flags = wait()
                    trace.append(flags.record)
                    return flags
                return findings
            yield traced_submit, inventory

    mutate._pool_lane_flags = recorded_lane_flags
    mutate.trial_runner = traced_runner


def trace_serial(mutate, trace: list) -> None:
    record_gate_runs(mutate)
    collect = mutate.collect_composite_flags

    def traced(*args, **kwargs):
        flags = collect(*args, **kwargs)
        trace.append(flags.record)
        return flags

    mutate.collect_composite_flags = traced


def main() -> None:
    checkout, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    name = os.environ["CARD"].replace("/", "-")
    results, trace_path = out / f"{name}.json", out / f"{name}.trace.json"
    out.mkdir(parents=True, exist_ok=True)
    for stale in (results, trace_path):
        stale.unlink(missing_ok=True)
    sys.path.insert(0, str(checkout / "pipeline/verifier"))
    import mutate

    trace = []
    (trace_parallel if hasattr(mutate, "trial_runner") else trace_serial)(mutate, trace)
    sys.argv = ["mutate.py", *sys.argv[3:], "--json", str(results)]
    started = time.time()
    try:
        mutate.main()
    except BaseException:
        results.unlink(missing_ok=True)
        raise
    trace_path.write_text(json.dumps({
        "seconds": round(time.time() - started, 1),
        "results_sha256": file_digest(results), "trace": trace}) + "\n")


if __name__ == "__main__":
    main()
