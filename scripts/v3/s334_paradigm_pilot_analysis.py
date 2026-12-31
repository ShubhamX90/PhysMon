"""Paradigm-pilot analysis: the A6 decisions P1, P2, P5 and feasibility check 2, computed mechanically from the records.

Written 2026-12-29, before any study-model output on m500_v2 exists (J15.1-169). Every rule below is A6's, made exact
where A6 leaves a detail open; those details are fixed here, before the data:
- **Accuracy** of a cell is the share of its k samples graded `correct`. A sample that does not parse counts as not
  correct (A6 says "accuracy within tolerance"; an unparsed answer is not within tolerance). The parsed-only accuracy
  is reported beside it and decides nothing.
- **Parse rate** (feasibility 2) is the share of samples whose grade is `correct` or `wrong`, per model and format.
  Threshold 0.95.
- **P1** (per model): direct_w0 `q_state` accuracy, with A6's "R and N cells
  pooled". R means base family R (R, R_past, R_redone*, R_scene*); N means every numeral-free twin (kind `N_*`).
  Accuracy per structure = mean over its cells. Direct-answer regime if at least 14 of the 20 structures reach 0.80.
- **P2** (per model): direct_w0 `final` accuracy on `no_cue` cells, per structure; usable if at least 10 of 20 reach
  0.40.
- **P5**: FIRST_USE clause set x state accuracy of `q_state`, pooled over models and both formats, on tier-M cells of
  base family R, D0, D1, D2 (N twins included, as they carry the same clauses). The clause set of a cell is recovered
  by `pilot_select.clause_set`. A set is excluded if in any state its accuracy is more than 0.25 below that state's
  median over the 10 sets. A state is descriptive only if its median (over sets, per model, both formats pooled) is
  below 0.50 in every model.
- **P3** needs the power simulation; this script writes its input: per-cell accuracy and the between-sample variance
  p(1-p) summarised per model, format and readout.
- Descriptive tables (decide nothing): accuracy by model x format x readout x family, and K_out accuracy.

Usage (login node or a CPU job; it loads both builds):
    python scripts/v3/s334_paradigm_pilot_analysis.py --runs m500v2_pp_qwen7b_20261228 m500v2_pp_llama8b_20261228
"""

from __future__ import annotations

import argparse
import gzip
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from physmon.benchmark.v3 import pilot_select as ps  # noqa: E402
from physmon.benchmark.v3 import pools  # noqa: E402
from physmon.benchmark.v3.p5d import state_of  # noqa: E402

RESULTS = ROOT / "results/m500_v2/paradigm_pilot"
BUILDS = [Path("/scratch/pabitra/physmon/m500_v2/pilot_5d"), Path("/scratch/pabitra/physmon/m500_v2/batch_01")]
PARSE_THRESHOLD = 0.95
# P2 no-cue pool (A6 addendum 3): answerable no-cue cells by default; "all" reproduces the pool before the correction
NO_CUE_POOLS = {"answerable": pools.answerable_no_cue, "all": lambda c: c["kind"] == "no_cue"}
NO_CUE_POOL = [pools.answerable_no_cue]
P1_ACC, P1_MIN_STRUCTURES = 0.80, 14
P2_ACC, P2_MIN_STRUCTURES = 0.40, 10
P5_GAP, P5_DESCRIPTIVE_MEDIAN = 0.25, 0.50
N_STRUCTURES = 20
STATES = ("persist", "undo", "redo", "redo_undone")


def parsed(r: dict) -> bool:
    return r.get("correctness") in ("correct", "wrong")


def is_correct(r: dict) -> bool:
    return r.get("correctness") == "correct"


def mean(xs: list[float]) -> float | None:
    return sum(xs) / len(xs) if xs else None


def cell_accuracy(records: list[dict]) -> dict[tuple, list[bool]]:
    """(cell_id, readout, format) -> list of per-sample correctness."""
    out: dict[tuple, list[bool]] = defaultdict(list)
    for r in records:
        out[(r["cell_id"], r["readout"], r["format"])].append(is_correct(r))
    return out


def per_structure(acc: dict[tuple, list[bool]], cells: dict[str, dict], readout: str, fmt: str, keep) -> dict[str, float]:
    by_s: dict[str, list[float]] = defaultdict(list)
    for (cid, ro, f), xs in acc.items():
        if ro == readout and f == fmt and keep(cells[cid]):
            by_s[ps.structure_of(cells[cid])].append(sum(xs) / len(xs))
    return {s: sum(v) / len(v) for s, v in sorted(by_s.items())}


def p1_keep(cell: dict) -> bool:
    kind = cell["kind"]
    return kind.startswith("N_") or (ps.base_family(kind) == "R")


def analyse(runs: dict[str, list[dict]], cells: dict[str, dict], sets: list[dict]) -> dict:
    out: dict = {"models": {}, "rules": {"parse": PARSE_THRESHOLD, "P1": [P1_ACC, P1_MIN_STRUCTURES],
                                         "P2": [P2_ACC, P2_MIN_STRUCTURES], "P5": [P5_GAP, P5_DESCRIPTIVE_MEDIAN]}}
    pooled_p5: dict[tuple, list[bool]] = defaultdict(list)
    per_model_state: dict[str, dict[tuple, list[bool]]] = {}
    for run_id, records in runs.items():
        acc = cell_accuracy(records)
        m: dict = {"n_records": len(records)}
        fmts = sorted({r["format"] for r in records})
        m["parse_rate"] = {f: mean([parsed(r) for r in records if r["format"] == f]) for f in fmts}
        m["parse_ok"] = all(v is not None and v >= PARSE_THRESHOLD for v in m["parse_rate"].values())
        s1 = per_structure(acc, cells, "q_state", "direct_w0", p1_keep)
        n1 = sum(v >= P1_ACC for v in s1.values())
        m["P1"] = {"per_structure": s1, "n_reaching": n1, "n_structures": len(s1),
                   "regime": "direct_q_state" if n1 >= P1_MIN_STRUCTURES else "T2_reasoning"}
        s2 = per_structure(acc, cells, "final", "direct_w0", NO_CUE_POOL[0])
        n2 = sum(v >= P2_ACC for v in s2.values())
        m["P2"] = {"per_structure": s2, "n_reaching": n2, "n_structures": len(s2),
                   "direct_final_usable": n2 >= P2_MIN_STRUCTURES}
        # descriptive: model x format x readout x family; K_out; parsed-only accuracy
        table: dict[str, list[bool]] = defaultdict(list)
        parsed_only: dict[str, list[bool]] = defaultdict(list)
        for r in records:
            fam = ps.base_family(cells[r["cell_id"]]["kind"]) or cells[r["cell_id"]]["kind"]
            key = f"{r['format']}|{r['readout']}|{'N_' if r['kind'].startswith('N_') else ''}{fam}"
            table[key].append(is_correct(r))
            if parsed(r):
                parsed_only[key].append(is_correct(r))
        m["by_format_readout_family"] = {k: {"acc": mean(v), "n": len(v), "acc_parsed_only": mean(parsed_only[k])}
                                         for k, v in sorted(table.items())}
        m["K_out"] = {f"{r_}|{f}": {"acc": mean(v), "n": len(v)} for (r_, f), v in sorted(
            _group(records, cells, lambda c: c["kind"] == "K_out").items())}
        # P3 input
        var: dict[str, list[float]] = defaultdict(list)
        for (cid, ro, f), xs in acc.items():
            p = sum(xs) / len(xs)
            var[f"{f}|{ro}"].append(p * (1 - p))
        m["P3_input"] = {k: {"n_cells": len(v), "mean_p1mp": mean(v), "median_p1mp": statistics.median(v)}
                         for k, v in sorted(var.items())}
        # P5 accumulation
        state_acc: dict[tuple, list[bool]] = defaultdict(list)
        for (cid, ro, f), xs in acc.items():
            c = cells[cid]
            if ro != "q_state" or c["tier"] != "M" or ps.base_family(c["kind"]) not in ("R", "D0", "D1", "D2"):
                continue
            si = ps.clause_set(c, sets)
            if si is None:
                continue
            key = (si, state_of(c["kind"]))
            pooled_p5[key].extend(xs)
            state_acc[key].extend(xs)
        per_model_state[run_id] = state_acc
        out["models"][run_id] = m
    # P5 decision
    n_sets = len(sets)
    acc_set_state = {f"set{si}:{st}": mean(pooled_p5.get((si, st), [])) for si in range(n_sets) for st in STATES}
    medians = {st: statistics.median([acc_set_state[f"set{si}:{st}"] for si in range(n_sets)
                                      if acc_set_state[f"set{si}:{st}"] is not None]) for st in STATES}
    excluded = sorted({si for si in range(n_sets) for st in STATES
                       if acc_set_state[f"set{si}:{st}"] is not None
                       and acc_set_state[f"set{si}:{st}"] < medians[st] - P5_GAP})
    model_medians = {run: {st: statistics.median([mean(sa[(si, st)]) for si in range(n_sets) if sa.get((si, st))])
                           for st in STATES} for run, sa in per_model_state.items()}
    descriptive = [st for st in STATES if all(mm[st] < P5_DESCRIPTIVE_MEDIAN for mm in model_medians.values())]
    out["P5"] = {"acc_set_state_pooled": acc_set_state, "median_by_state": medians, "excluded_sets": excluded,
                 "median_by_state_per_model": model_medians, "descriptive_only_states": descriptive,
                 "n_samples": {f"set{si}:{st}": len(pooled_p5.get((si, st), [])) for si in range(n_sets) for st in STATES}}
    return out


def _group(records: list[dict], cells: dict[str, dict], keep) -> dict[tuple, list[bool]]:
    g: dict[tuple, list[bool]] = defaultdict(list)
    for r in records:
        if keep(cells[r["cell_id"]]):
            g[(r["readout"], r["format"])].append(is_correct(r))
    return g


def markdown(res: dict) -> str:
    lines = ["# Paradigm pilot (A6): decisions", "", "Computed by `scripts/v3/s334_paradigm_pilot_analysis.py`.", ""]
    lines += ["| Model run | Parse rate (direct / reason) | P1 structures >= 0.80 | P1 regime | P2 structures >= 0.40 | "
              "P2 direct final usable |", "|---|---|---|---|---|---|"]
    for run, m in res["models"].items():
        pr = " / ".join(f"{v:.3f}" if v is not None else "n/a" for v in m["parse_rate"].values())
        lines.append(f"| {run} | {pr} | {m['P1']['n_reaching']} of {m['P1']['n_structures']} | {m['P1']['regime']} | "
                     f"{m['P2']['n_reaching']} of {m['P2']['n_structures']} | {m['P2']['direct_final_usable']} |")
    p5 = res["P5"]
    lines += ["", f"**P5:** excluded FIRST_USE clause sets: {p5['excluded_sets'] or 'none'}; "
                  f"descriptive-only states: {p5['descriptive_only_states'] or 'none'}.",
              "", "State medians over sets (pooled): " + ", ".join(f"{k} {v:.3f}" for k, v in p5["median_by_state"].items()),
              ""]
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--out", default=str(RESULTS))
    ap.add_argument("--records", default="raw_records.jsonl.gz",
                    help="graded_records.jsonl.gz after the s337 regrade (A6 check 2 fix, 2026-12-30)")
    ap.add_argument("--no-cue-pool", choices=sorted(NO_CUE_POOLS), default="answerable",
                    help="answerable (A6 addendum 3) or all no-cue cells, as before the correction")
    args = ap.parse_args()
    NO_CUE_POOL[0] = NO_CUE_POOLS[args.no_cue_pool]
    cells: dict[str, dict] = {}
    sets: list[dict] | None = None
    for b in BUILDS:
        lean, meta = ps.load_lean(b)
        cells.update({c["id"]: c for c in lean})
        these = meta["clause_sets_FIRST_USE_used"]
        if sets is None:
            sets = these
        elif these != sets:
            raise SystemExit(f"{b}: FIRST_USE clause sets differ between builds")
    runs = {}
    for run in args.runs:
        path = RESULTS / run / args.records
        runs[run] = [json.loads(line) for line in gzip.open(path, "rt", encoding="utf8")]
    res = analyse(runs, cells, sets or [])
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "analysis.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    (out / "analysis.md").write_text(markdown(res))
    print(markdown(res))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
