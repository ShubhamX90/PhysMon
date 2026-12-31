"""Apply the A6 addendum 4 budget rule to the reasoning-budget probe: parse rate at budgets B from one 4,096-token run.

A sample counts as parsed at budget B if it is COMPLETE under parser v2 (graded_records_v2) and its n_generated_tokens
< B (<= B at the run's own budget): generation runs left to right and the prompt does not mention the budget, so an answer that finished within B
tokens would have finished identically with budget B. (Its parse at B is the same text, hence the same status.)

The rule (fixed before the probe ran): the budget is the smallest B in BUDGETS whose parse rate is >= 0.95; if none
reaches it, the model fails check 2 at G2 and its budget is the largest B. Accuracy at each B is reported descriptively.

Usage: python scripts/v3/s341_budget_probe.py --run-id m500v2_bp_llama8b_20261231 --out OUT.json
"""

from __future__ import annotations

import argparse
import gzip
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "results/m500_v2/paradigm_pilot"
BUDGETS = (1536, 2048, 3072, 4096)
THRESHOLD = 0.95


def fits(n_tokens: int, budget: int, run_budget: int) -> bool:
    """Whether a finished answer of n_tokens would also have finished under `budget`. At a smaller budget an answer of
    exactly `budget` tokens is counted as cut (conservative: it would have hit the limit there)."""

    return n_tokens <= budget if budget == run_budget else n_tokens < budget


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    if args.out.exists():
        raise SystemExit(f"refusing to overwrite {args.out}")
    n = defaultdict(int)
    parsed = defaultdict(int)
    correct = defaultdict(int)
    max_budget = None
    with gzip.open(RESULTS / args.run_id / "graded_records_v2.jsonl.gz", "rt") as fh:
        for line in fh:
            r = json.loads(line)
            max_budget = r["max_new_tokens"] if max_budget is None else max_budget
            if r["max_new_tokens"] != max_budget:
                raise SystemExit("records with different budgets in one run")
            for readout in ("all", r["readout"]):
                for b in BUDGETS:
                    n[readout, b] += 1
                    if r["completion_status"] == "COMPLETE" and fits(r["n_generated_tokens"], b, max_budget):
                        parsed[readout, b] += 1
                        correct[readout, b] += bool(r["correct"])
    if max_budget != max(BUDGETS):
        raise SystemExit(f"the probe must run at {max(BUDGETS)} tokens, found {max_budget}")
    table = {}
    for (readout, b), total in sorted(n.items()):
        table.setdefault(readout, {})[str(b)] = {
            "n": total, "parsed": parsed[readout, b], "parse_rate": parsed[readout, b] / total,
            "passes": parsed[readout, b] / total >= THRESHOLD, "correct_share": correct[readout, b] / total}
    passing = [b for b in BUDGETS if table["all"][str(b)]["passes"]]
    decision = {"budget": passing[0] if passing else max(BUDGETS), "check_2": "pass" if passing else "fail",
                "rule": "A6 addendum 4: smallest B with parse rate >= 0.95 over all reasoning samples; else fail at the largest"}
    out = {"run_id": args.run_id, "budgets": list(BUDGETS), "threshold": THRESHOLD, "by_readout": table,
           "decision": decision}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=1) + "\n")
    for b in BUDGETS:
        row = table["all"][str(b)]
        print(f"B={b}: parse {row['parse_rate']:.3f} ({row['parsed']}/{row['n']}) correct {row['correct_share']:.3f}")
    print("decision", decision)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
