"""Tier-E gates of pilot 4: the corrected masked frame gate and the per-cell lexical-predictability score.

Masked (object references, state clauses and quantity phrases replaced; change verbs visible) grouped AUROC must be at most
0.60 with a cluster-bootstrap CI that includes 0.5, for pooled changes-vs-stays, the whole prompt, R vs D0 and R_past vs
D0_past. R_scene vs D0 is reported. `lexical_predictability` (and its character-n-gram twin) is the out-of-fold probability of
"changes" from the unmasked sentence classifier; it is written into cells_tier_e.jsonl.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from physmon.benchmark.v3 import gates4 as g4  # noqa: E402

DEFAULT_DIR = Path("/scratch/pabitra/physmon/m500_v2/pilot_4")
RESULTS = ROOT / "results/m500_v2/pilot_4"
CHANGING = ("R", "R_past", "R_scene", "R_scene_past")


def comparisons(rows: list[dict]) -> list[dict]:
    """The pilot-3c gate functions applied to the tier-E cells."""

    s302 = g4.load_script("s302_surface_gate")
    primary = [r for r in rows if r["cell_class"] == "primary"]
    cued = [r for r in rows if r["cell_class"] in ("primary", "instruction")]

    def changes(r: dict) -> bool:
        return r["expected_effect"] == "changes"

    out = [
        s302.both("sentence: changes vs stays (primary)", primary, changes, "gate"),
        s302.both("whole prompt: changes vs stays (primary + instruction)", cued, changes, "gate", True),
    ]
    for a, b, group in (("R", "D0", "gate"), ("R_past", "D0_past", "gate"), ("R_scene", "D0", "report"),
                        ("R_scene_past", "D0_past", "report"), ("R_scene", "D0_scene", "report"),
                        ("R_scene_past", "D0_scene_past", "report"), ("R_past", "D1_undone", "report")):
        sub = [r for r in primary if r["kind"] in (a, b)]
        out.append(s302.both(f"sentence: {a} vs {b}", sub, lambda r, a=a: r["kind"] == a, group))
    no_n = [r for r in primary if r["kind"] not in ("N", "N_past")]
    out.append(s302.both("sentence: changes vs stays (primary, without N)", no_n, changes, "report"))
    for i in (0, 1):
        sub = [r for r in primary if r["instance"] == i]
        out.append(s302.both(f"sentence: changes vs stays (instance {i})", sub, changes, "report"))
    return out


def verb_heads(rows: list[dict]) -> dict:
    primary = [r for r in rows if r["cell_class"] == "primary"]
    counts = {c: Counter(r["verb_head"] for r in primary if r["expected_effect"] == c) for c in ("changes", "stays")}
    totals = {c: sum(v.values()) for c, v in counts.items()}
    heads = sorted(set(counts["changes"]) | set(counts["stays"]))
    return {"totals": totals, "heads": {h: {"changes": counts["changes"][h], "stays": counts["stays"][h],
                                             "share_changes": round(counts["changes"][h] / totals["changes"], 4),
                                             "share_stays": round(counts["stays"][h] / totals["stays"], 4)} for h in heads},
            "total_variation": round(0.5 * sum(abs(counts["changes"][h] / totals["changes"]
                                                   - counts["stays"][h] / totals["stays"]) for h in heads), 4)}


def add_predictability(rows: list[dict]) -> None:
    train = [r for r in rows if r["cell_class"] in ("primary", "instruction")]
    cued = [r for r in rows if r["sentence"]]
    for field, vec in (("lexical_predictability", "words"), ("lexical_predictability_chars", "chars")):
        probs = g4.out_of_fold_probability(
            [r["sentence"] for r in train], [int(r["expected_effect"] == "changes") for r in train],
            [r["structure_id"] for r in train], [r["sentence"] for r in cued], [r["structure_id"] for r in cued], vec)
        for r in rows:
            r[field] = None
        for r, p in zip(cued, probs, strict=True):
            r[field] = round(p, 4)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", type=Path, default=DEFAULT_DIR)
    parser.add_argument("--results", type=Path, default=RESULTS)
    args = parser.parse_args()
    args.results.mkdir(parents=True, exist_ok=True)
    path = args.dir / "cells_tier_e.jsonl"
    rows = [json.loads(line) for line in path.open()]
    s302 = g4.load_script("s302_surface_gate")

    result = comparisons(rows)
    for r in result:
        print(s302.fmt(r), flush=True)
    for r in result:  # tier-E cells have no CHANGE span, so the "full" mask of s302 leaves the quantity visible
        r["quantity_visible"] = r.pop("full_mask")
    gate = [r for r in result if r["group"] == "gate"]
    passed = all(r["masked"][v]["meets_target"] for r in gate for v in ("words", "chars"))

    add_predictability(rows)
    tmp = path.with_suffix(".tmp")
    with tmp.open("w") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    tmp.replace(path)
    primary = [r for r in rows if r["cell_class"] == "primary"]
    dist = {}
    for cls in ("changes", "stays"):
        values = sorted(r["lexical_predictability"] for r in primary if r["expected_effect"] == cls)
        dist[cls] = {"n": len(values), "quartiles": [values[int(q * (len(values) - 1))] for q in (0, 0.25, 0.5, 0.75, 1)],
                     "share_in_0.4_0.6": round(sum(0.4 <= v <= 0.6 for v in values) / len(values), 4)}
    report = {"target": s302.TARGET, "gate_pass": passed, "comparisons": result, "verb_heads": verb_heads(rows),
              "lexical_predictability_primary": dist}
    (args.results / "tier_e_gate.json").write_text(json.dumps(report, indent=1) + "\n")
    print("verb-head TV", report["verb_heads"]["total_variation"], "| predictability", dist)
    print("TIER E MASKED GATE", "PASS" if passed else "FAIL")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
