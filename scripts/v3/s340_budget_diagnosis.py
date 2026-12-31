"""Why reasoning answers run out of budget in the paradigm pilot: long reasoning or a repetition loop (input to G2/G3).

Descriptive only; it changes no record and no decision. For each run and reasoning format it reports:
  - the length distribution of COMPLETE answers (n_generated_tokens) against the budget, i.e. how close finished answers
    come to the limit;
  - for BUDGET_EXHAUSTED answers, the share whose tail is a repetition loop (see `tail_loop`).
A loop is not cured by a larger budget; long but progressing reasoning may be.

Usage: python scripts/v3/s340_budget_diagnosis.py RUN_DIR [RUN_DIR ...] --out OUT.json
"""

from __future__ import annotations

import argparse
import gzip
import json
import statistics
from collections import Counter
from pathlib import Path

LOOP_TAIL = 1200
PROBE = 40
LOOP_REPEATS = 3


def tail_loop(text: str) -> int | None:
    """A repetition loop at the end: a PROBE-character piece taken just before the end recurs >= LOOP_REPEATS times in
    the last LOOP_TAIL characters. Returns the gap between its last two occurrences (the loop period), else None.
    Taking the probe a little before the end makes the test indifferent to where the budget cut the last repeat."""

    tail = text[-LOOP_TAIL:]
    if len(tail) < PROBE + 40:
        return None
    probe = tail[-PROBE - 40:-40]
    if not probe.strip() or tail.count(probe) < LOOP_REPEATS:
        return None
    last = tail.rfind(probe)
    prev = tail.rfind(probe, 0, last)
    return last - prev


def quantiles(xs: list[int]) -> dict[str, float]:
    if not xs:
        return {}
    xs = sorted(xs)
    q = statistics.quantiles(xs, n=100, method="inclusive") if len(xs) > 1 else [xs[0]] * 99
    return {"n": len(xs), "p50": q[49], "p90": q[89], "p99": q[98], "max": xs[-1]}


def diagnose(run_dir: Path) -> dict:
    out: dict = {}
    with gzip.open(run_dir / "graded_records_v2.jsonl.gz", "rt") as fh:
        for line in fh:
            r = json.loads(line)
            if not r["format"].startswith("reason"):
                continue
            key = r["format"]
            d = out.setdefault(key, {"budget": r["max_new_tokens"], "complete_len": [], "exhausted": 0, "loop": 0,
                                     "loop_unit_len": [], "by_readout": Counter(), "by_readout_loop": Counter(),
                                     "examples": []})
            status = r["completion_status"]
            if status == "BUDGET_EXHAUSTED":
                d["exhausted"] += 1
                d["by_readout"][r["readout"]] += 1
                size = tail_loop(r["generated_answer_raw"] or "")
                if size is not None:
                    d["loop"] += 1
                    d["loop_unit_len"].append(size)
                    d["by_readout_loop"][r["readout"]] += 1
                elif len(d["examples"]) < 5:
                    d["examples"].append({"job_id": r["job_id"], "tail": (r["generated_answer_raw"] or "")[-300:]})
            elif status == "COMPLETE":
                d["complete_len"].append(r["n_generated_tokens"])
    report = {}
    for key, d in out.items():
        budget = d["budget"]
        lens = d["complete_len"]
        report[key] = {
            "budget": budget,
            "complete_tokens": quantiles(lens),
            "complete_within_10pct_of_budget": sum(x >= 0.9 * budget for x in lens),
            "budget_exhausted": d["exhausted"],
            "exhausted_tail_loop": d["loop"],
            "exhausted_tail_loop_share": d["loop"] / d["exhausted"] if d["exhausted"] else None,
            "loop_unit_chars": quantiles(d["loop_unit_len"]),
            "exhausted_by_readout": dict(d["by_readout"]),
            "loop_by_readout": dict(d["by_readout_loop"]),
            "non_loop_examples": d["examples"],
        }
    return report


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("run_dirs", nargs="+", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    if args.out.exists():
        raise SystemExit(f"refusing to overwrite {args.out}")
    result = {"method": {"loop_tail_chars": LOOP_TAIL, "probe_chars": PROBE, "repeats": LOOP_REPEATS},
              "runs": {d.name: diagnose(d) for d in args.run_dirs}}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
    for run, rep in result["runs"].items():
        for fmt, r in rep.items():
            print(run, fmt, "budget", r["budget"], "complete", r["complete_tokens"], "near-limit",
                  r["complete_within_10pct_of_budget"], "exhausted", r["budget_exhausted"], "loop share",
                  r["exhausted_tail_loop_share"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
