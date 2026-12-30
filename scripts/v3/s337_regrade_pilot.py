"""Regrade paradigm-pilot records with the fixed answer-line scorer (A6 feasibility check 2, 2026-12-30).

The runner's completeness check read "Answer: 0.5 A." as complete, while `scoring.score` kept the closing period in the
unit ("A.") and so graded it wrong. A6 check 2 says that a parser defect is fixed on the pilot records and recorded, and
that the data is not changed. This script therefore leaves `raw_records.jsonl.gz` untouched. It writes
`graded_records.jsonl.gz` beside it, in which:
- `correct` and `correctness` come from the fixed scorer, using the job's planned contract;
- `correct_runner` and `correctness_runner` keep the values the runner wrote.
Completion status is unchanged: the completeness check was already right. Every other field is copied as it is.

Usage: python scripts/v3/s337_regrade_pilot.py --run-id <run>
"""

from __future__ import annotations

import argparse
import collections
import gzip
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from physmon.benchmark.v3 import scoring as sc  # noqa: E402

RESULTS = ROOT / "results/m500_v2/paradigm_pilot"
RUNS = ROOT / "data/v2/runs"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--run-id", required=True)
    args = ap.parse_args()
    contracts: dict[str, dict] = {}
    for shard in sorted((RUNS / args.run_id / "shards").glob("shard_*.jsonl")):
        for line in shard.read_text(encoding="utf-8").splitlines():
            if line.strip():
                job = json.loads(line)
                contracts[job["job_id"]] = job["contract"]
    src = RESULTS / args.run_id / "raw_records.jsonl.gz"
    dst = RESULTS / args.run_id / "graded_records.jsonl.gz"
    if dst.exists():
        raise SystemExit(f"refusing to overwrite {dst}")
    flips: collections.Counter = collections.Counter()
    by: dict = collections.defaultdict(collections.Counter)
    n = 0
    with gzip.open(src, "rt", encoding="utf-8") as fin, gzip.open(dst, "wt", encoding="utf-8") as fout:
        for line in fin:
            r = json.loads(line)
            n += 1
            old_c, old_g = r["correct"], r["correctness"]
            if r["completion_status"] == "COMPLETE":
                text = (r["generated_answer_raw"] or "").replace("\u00b5", "\u03bc")
                new_c = sc.score(text, contracts[r["job_id"].rsplit(":s", 1)[0]])  # record id = planned job id + ":s<sample>"
                new_g = "correct" if new_c else "wrong"
            else:
                new_c, new_g = old_c, old_g
            r["correct_runner"], r["correctness_runner"] = old_c, old_g
            r["correct"], r["correctness"] = new_c, new_g
            r["regrade"] = "s337: closing period not part of the unit (scoring.parse_answer_line, 2026-12-30)"
            flips[(old_g, new_g)] += 1
            key = f"{r['format']} {r['readout']}"
            by[key]["n"] += 1
            by[key]["correct_runner"] += bool(old_c)
            by[key]["correct"] += bool(new_c)
            fout.write(json.dumps(r, sort_keys=True) + "\n")
    report = {"run_id": args.run_id, "n_records": n, "transitions": {f"{a} -> {b}": c for (a, b), c in sorted(flips.items())},
              "accuracy_by_format_readout": {k: {"n": v["n"], "runner": round(v["correct_runner"] / v["n"], 4),
                                                  "regraded": round(v["correct"] / v["n"], 4)} for k, v in sorted(by.items())}}
    (RESULTS / args.run_id / "regrade_report.json").write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report, indent=1))
    if any(a == "correct" and b != "correct" for (a, b) in flips):
        print("WARNING: some records went from correct to not correct", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
