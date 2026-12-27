"""Tier-M gates of pilot 4: exact twin diff, counterbalance, token alignment, span-only baseline and linter.

Reads the cells and pairs written by s307; writes twin_diff.json, counterbalance.json, alignment.json, span_baseline.json and
linter.json under results/m500_v2/pilot_4/. Exit status 1 when a hard gate fails (twin diff, counterbalance, linter, or
token equality of T-undo, T-time, T-value and T-N).
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from physmon.benchmark.v3 import gates4 as g4  # noqa: E402
from physmon.benchmark.v3 import pilot4 as p4  # noqa: E402
from physmon.benchmark.v3 import twins as tw  # noqa: E402

DEFAULT_DIR = Path("/scratch/pabitra/physmon/m500_v2/pilot_4")
RESULTS = ROOT / "results/m500_v2/pilot_4"
MUST_ALIGN = ("T-undo", "T-time", "T-value", "T-N")


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.open()]


def twin_diff(cells: dict, pairs: list[dict]) -> dict:
    by_type: dict = defaultdict(lambda: {"n": 0, "ok": 0, "gold_relation_ok": 0})
    failures = []
    for pair in pairs:
        a, b = cells[pair["a"]], cells[pair["b"]]
        result = tw.word_diff_ok(a, b, pair["slot"])
        same_gold = a["gold_value"] == b["gold_value"]
        expect_same = pair["pair_type"] in ("T-time", "T-N")
        row = by_type[pair["pair_type"]]
        row["n"] += 1
        row["ok"] += result["ok"]
        row["gold_relation_ok"] += same_gold == expect_same
        if not result["ok"] or same_gold != expect_same:
            failures.append({"pair_id": pair["pair_id"], **result, "same_gold": same_gold})
    return {"n_pairs": len(pairs), "n_ok": sum(v["ok"] for v in by_type.values()), "by_pair_type": dict(by_type),
            "gate_pass": not failures, "failures": failures[:50], "n_failures": len(failures)}


def alignment(cells: dict, pairs: list[dict]) -> dict:
    from physmon.benchmark.v3 import twins

    build = g4.load_script("s307_build_pilot4")
    tokenizers = build.load_tokenizers()
    cache: dict = {}

    def encoder(name: str):
        def encode(text: str) -> list[int]:
            key = (name, text)
            if key not in cache:
                cache[key] = tokenizers[name](text, add_special_tokens=False)["input_ids"]
            return cache[key]

        return encode

    for name, tok in tokenizers.items():
        prompts = [c["prompt"] for c in cells.values()]
        for text, ids in zip(prompts, tok(prompts, add_special_tokens=False)["input_ids"], strict=True):
            cache[(name, text)] = ids

    report: dict = {}
    records = []
    for name in tokenizers:
        by_type: dict = defaultdict(lambda: {"n": 0, "equal": 0})
        by_structure: dict = defaultdict(lambda: {"n": 0, "equal": 0})
        for pair in pairs:
            res = twins.token_alignment(cells[pair["a"]]["prompt"], cells[pair["b"]]["prompt"], encoder(name))
            for row in (by_type[pair["pair_type"]], by_structure[f"{pair['structure_id']} {pair['pair_type']}"]):
                row["n"] += 1
                row["equal"] += res["equal_length"]
            records.append({"tokenizer": name, "pair_id": pair["pair_id"], **res})
        for table in (by_type, by_structure):
            for row in table.values():
                row["share"] = round(row["equal"] / row["n"], 4)
        report[name] = {"by_pair_type": dict(by_type), "by_structure_and_pair_type": dict(by_structure)}
    report["required_types"] = list(MUST_ALIGN)
    report["gate_pass"] = all(report[n]["by_pair_type"][t]["share"] == 1.0 for n in tokenizers for t in MUST_ALIGN)
    return {"summary": report, "records": records}


def span_baseline(rows: list[dict]) -> dict:
    s302 = g4.load_script("s302_surface_gate")

    def text(r: dict, slots: tuple[str, ...]) -> str:
        return " ".join(r["sentence"][slice(*r["slot_spans"][s])] for s in slots)

    subsets = {
        "all cells: destination and state clause": (rows, ("dest", "clause")),
        "T-obj cells (R, R_past, D0, D0_past): destination": (
            [r for r in rows if r["kind"] in ("R", "R_past", "D0", "D0_past")], ("dest",)),
        "T-undo cells (R, R_past, D1_undone, D1_undone_now): state clause": (
            [r for r in rows if r["kind"] in ("R", "R_past", "D1_undone", "D1_undone_now")], ("clause",)),
        "T-scene cells: destination": ([r for r in rows if r["kind"] in tw.SCENE_KINDS], ("dest",)),
    }
    out = {}
    for name, (sub, slots) in subsets.items():
        y = [int(r["expected_effect"] == "changes") for r in sub]
        out[name] = s302.evaluate(name, [text(r, slots) for r in sub], y, [r["structure_id"] for r in sub],
                                  target_applies=False)
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", type=Path, default=DEFAULT_DIR)
    parser.add_argument("--results", type=Path, default=RESULTS)
    args = parser.parse_args()
    args.results.mkdir(parents=True, exist_ok=True)
    rows = read_jsonl(args.dir / "cells_tier_m.jsonl")
    tier_e = read_jsonl(args.dir / "cells_tier_e.jsonl")
    pairs = read_jsonl(args.dir / "pairs_tier_m.jsonl")
    cells = {r["cell_id"]: r for r in rows}

    def save(name: str, data: object) -> None:
        (args.results / name).write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")

    diff = twin_diff(cells, pairs)
    save("twin_diff.json", diff)
    print(f"twin diff: {diff['n_ok']}/{diff['n_pairs']} ok; failures {diff['n_failures']}", flush=True)

    balance = g4.counterbalance(rows)
    save("counterbalance.json", balance)
    for key in ("declared_features", "declared_features_without_N_cells", "all_ngrams_of_the_whole_sentence",
                "ngrams_outside_dest_and_clause"):
        table = balance[key]
        print(f"counterbalance {key}: pooled {table['pooled_rate_changes']}, flagged {table['n_flagged']}/"
              f"{len(table['features'])} (cross-structure {table['n_flagged_cross_structure']}): "
              + ", ".join(f"{x['feature']} {x['rate_changes']} (n={x['n']}, s={x['n_structures']})"
                          for x in table["features"] if x["flag"] and x["n_structures"] > 1)[:900])

    specs = {sid: p4.spec_of(sid) for sid in p4.PILOT_IDS}
    lint = {tier: g4.lint_rows(data, specs) for tier, data in (("M", rows), ("E", tier_e))}
    dup = {tier: len(data) - len({(r["structure_id"], r["prompt_sha256"]) for r in data})
           for tier, data in (("M", rows), ("E", tier_e))}
    save("linter.json", {"n_cells": {"M": len(rows), "E": len(tier_e)}, "errors": lint,
                         "duplicate_prompt_hashes_within_structure": dup})
    print(f"linter errors: {dict((k, len(v)) for k, v in lint.items())}; duplicate prompts {dup}")
    for error in (lint["M"] + lint["E"])[:30]:
        print("  ", error)

    base = span_baseline(rows)
    save("span_baseline.json", base)
    for name, res in base.items():
        print(f"span-only | {name} | words {res['words']['auroc_pooled']} {res['words']['ci95']} | chars "
              f"{res['chars']['auroc_pooled']} {res['chars']['ci95']} | n {res['n']}")

    align = alignment(cells, pairs)
    save("alignment.json", align["summary"])
    with (args.dir / "alignment_records.jsonl").open("w") as fh:
        for record in align["records"]:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    for name, table in align["summary"].items():
        if isinstance(table, dict):
            print(name, {k: f"{v['equal']}/{v['n']}" for k, v in table["by_pair_type"].items()})

    gates = {"twin_diff": diff["gate_pass"], "counterbalance_declared_features":
             balance["declared_features"]["n_flagged"] == 0,
             "linter": not any(lint.values()) and not any(dup.values()), "alignment_required_types":
             align["summary"]["gate_pass"]}
    save("tier_m_gates.json", gates)
    print(Counter(gates.values()), gates)
    return 0 if all(gates.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
