"""Run a checkout's mutation suite and record every trial's complete findings.

The results JSON keeps five booleans and a count per trial. This also records,
for the baseline and each trial in order, the SHA-256 of the full ordered list
of gate findings, so two versions of the suite can be compared finding by
finding rather than verdict by verdict.

    env CARD=vendor/slug python trace_run.py <checkout> <trace.json> [mutate.py options]
"""

import hashlib
import json
import sys
import time
from pathlib import Path


def digest(flags) -> str:
    return hashlib.sha256(json.dumps(
        flags, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def main() -> None:
    checkout, trace_path = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
    sys.path.insert(0, str(checkout / "pipeline/verifier"))
    import mutate

    trace = []
    evidence, clean = mutate.mutation_evidence, mutate.require_clean_release_baseline

    def traced_evidence(flags, *args, **kwargs):
        trace.append([len(flags), digest(flags)])
        return evidence(flags, *args, **kwargs)

    def traced_clean(flags, *args, **kwargs):
        trace.append([len(flags), digest(flags)])
        return clean(flags, *args, **kwargs)

    mutate.mutation_evidence = traced_evidence
    mutate.require_clean_release_baseline = traced_clean
    sys.argv = ["mutate.py", *sys.argv[3:]]
    started = time.time()
    try:
        mutate.main()
    finally:
        trace_path.write_text(json.dumps(
            {"seconds": round(time.time() - started, 1), "trace": trace}) + "\n")


if __name__ == "__main__":
    main()
