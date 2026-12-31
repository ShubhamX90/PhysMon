"""Regrade paradigm-pilot records with parser v2 (`answer_line_v2`; amendment A6 addendum 2, 2026-12-31).

Reads `graded_records.jsonl.gz` (the s337 regrade) and writes `graded_records_v2.jsonl.gz` beside it; neither the raw records
nor the first regrade is touched. In each record `completion_status`, `correct` and `correctness` come from parser v2 and the
job's planned contract; the v1 values are kept as `completion_status_v1`, `correct_v1` and `correctness_v1`, the `*_runner`
fields stay, and `parsed_answer_v2` holds what v2 read. `regrade_v2_report.json` holds the transitions, the parse rate per
format (A6 check 2), accuracy by format and readout, and every record that was correct under v1 and is not under v2.

Usage: python scripts/v3/s338_regrade_v2.py --run-id <run>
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
NOTE = f"s338: parser {sc.PARSER_SPEC_V2} (amendment A6 addendum 2, 2026-12-31)"
PARSE_THRESHOLD = 0.95


def regrade(r: dict, contract: dict) -> dict:
    """The record with the v2 reading; the v1 values are kept beside it."""

    text = r["generated_answer_raw"] or ""
    status, value, unit, n_marked = sc.assess_v2(text, r["hit_token_limit"])
    correct = sc.score_v2(text, contract) if status == "COMPLETE" else None
    out = dict(r)
    for key in ("completion_status", "correct", "correctness"):
        out[f"{key}_v1"] = r[key]
    out["completion_status"] = status
    out["correct"] = correct
    out["correctness"] = status if correct is None else ("correct" if correct else "wrong")
    out["parsed_answer_v2"] = {"value": value, "unit": unit, "n_marked": n_marked} if status == "COMPLETE" else None
    out["regrade_v2"] = NOTE
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--run-id", required=True)
    args = ap.parse_args()
    run = RESULTS / args.run_id
    src, dst, report_path = run / "graded_records.jsonl.gz", run / "graded_records_v2.jsonl.gz", run / "regrade_v2_report.json"
    for path in (dst, report_path):
        if path.exists():
            raise SystemExit(f"refusing to overwrite {path}")
    contracts: dict[str, dict] = {}
    for shard in sorted((RUNS / args.run_id / "shards").glob("shard_*.jsonl")):
        for line in shard.read_text(encoding="utf-8").splitlines():
            if line.strip():
                job = json.loads(line)
                contracts[job["job_id"]] = job["contract"]

    grades: collections.Counter = collections.Counter()
    statuses: collections.Counter = collections.Counter()
    by_format: dict = collections.defaultdict(collections.Counter)
    by_both: dict = collections.defaultdict(collections.Counter)
    lost: list[dict] = []
    changed_complete: collections.Counter = collections.Counter()
    n = 0
    tmp = dst.with_name(dst.name + ".tmp")
    with gzip.open(src, "rt", encoding="utf-8") as fin, gzip.open(tmp, "wt", encoding="utf-8") as fout:
        for line in fin:
            r = json.loads(line)
            v2 = regrade(r, contracts[r["job_id"].rsplit(":s", 1)[0]])  # record id = planned job id + ":s<sample>"
            n += 1
            fmt, old, new = r["format"], r["correctness"], v2["correctness"]
            grades[f"{fmt}: {old} -> {new}"] += 1
            statuses[f"{fmt}: {r['completion_status']} -> {v2['completion_status']}"] += 1
            if r["completion_status"] == "COMPLETE" and (new != old or v2["completion_status"] != "COMPLETE"):
                changed_complete[fmt] += 1
            for counter in (by_format[fmt], by_both[f"{fmt} {r['readout']}"]):
                counter["n"] += 1
                counter["parsed_v1"] += old in ("correct", "wrong")
                counter["parsed_v2"] += new in ("correct", "wrong")
                counter["correct_v1"] += old == "correct"
                counter["correct_v2"] += new == "correct"
            if old == "correct" and new != "correct":
                lost.append({"cell_id": r["cell_id"], "job_id": r["job_id"], "v2": new,
                             "text_tail": (r["generated_answer_raw"] or "")[-300:]})
            fout.write(json.dumps(v2, sort_keys=True) + "\n")

    parse_rate = {f: {"n": v["n"], **{p: {"rate": v[f"parsed_{p}"] / v["n"],
                                          "passes_0_95": v[f"parsed_{p}"] / v["n"] >= PARSE_THRESHOLD} for p in ("v1", "v2")}}
                  for f, v in sorted(by_format.items())}
    accuracy = {k: {"n": v["n"], "v1": round(v["correct_v1"] / v["n"], 4), "v2": round(v["correct_v2"] / v["n"], 4)}
                for k, v in sorted(by_both.items())}
    report = {"run_id": args.run_id, "parser": sc.PARSER_SPEC_V2, "note": NOTE, "n_records": n,
              "grade_transitions": dict(sorted(grades.items())), "status_transitions": dict(sorted(statuses.items())),
              "records_complete_under_v1_that_changed": dict(changed_complete), "parse_rate_by_format": parse_rate,
              "accuracy_by_format_readout": accuracy, "n_correct_to_not_correct": len(lost), "correct_to_not_correct": lost}
    tmp.rename(dst)
    report_path.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "correct_to_not_correct"}, indent=1))
    if lost:
        print(f"WARNING: {len(lost)} records went from correct to not correct", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
