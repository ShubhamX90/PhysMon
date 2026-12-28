"""All pilot-5d gates. Writes one JSON per gate under results/m500_v2/pilot_5d/ and exits 1 when any gate fails.

The tier-E lexical classifier is reported, not gated (decision of 2026-12-27: tier E is descriptive only).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from physmon.benchmark.v3 import p5d as p5c  # noqa: E402
from physmon.benchmark.v3 import p5d_checks as chk  # noqa: E402
from physmon.benchmark.v3 import p5d_release as rl  # noqa: E402
from physmon.benchmark.v3 import superset as sp  # noqa: E402
from physmon.benchmark.v3 import superset_schema as sch  # noqa: E402

DEFAULT_DIR = Path("/scratch/pabitra/physmon/m500_v2/pilot_5d")
RESULTS = ROOT / "results/m500_v2/pilot_5d"
LEAN_TARGET = 2048


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", type=Path, default=DEFAULT_DIR)
    parser.add_argument("--results", type=Path, default=RESULTS)
    parser.add_argument("--compare", type=Path, help="a second build of the release, for the byte-identity gate")
    parser.add_argument("--skip-classifier", action="store_true")
    args = parser.parse_args()
    args.results.mkdir(parents=True, exist_ok=True)
    release = rl.load(args.dir)
    rows, pairs, certificates = release["rows"], release["pairs"], release["certificates"]
    cells = {r["cell_id"]: r for r in rows}
    gates: dict[str, bool] = {}

    def save(name: str, data: dict) -> None:
        (args.results / f"{name}.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
        if "gate_pass" in data:
            gates[name] = data["gate_pass"]
            print(f"GATE {name}: {'PASS' if data['gate_pass'] else 'FAIL'}", flush=True)

    save("premises_certificates", chk.premise_gate(rows, certificates))
    save("formulas", chk.formula_gate(rows, certificates))
    save("kinds", chk.kind_gate(rows))
    save("displayed_numerals", chk.numeral_gate(certificates))
    save("domain", chk.bound_gate(rows, certificates))
    save("twin_diff", chk.twin_diff_gate(cells, pairs))
    save("counterbalance", chk.counterbalance_gate(rows, pairs))
    save("linter", chk.linter_gate(rows, certificates))
    save("foils", chk.foil_report(rows))
    save("readout_separation", chk.readout_separation_gate(rows))
    save("tier_e_share", chk.chk.tier_e_share_gate(rows))
    save("controls_linked", chk.chk.controls_gate(rows, pairs))
    toks = sp.load_tokenizers()
    save("wording_pools", chk.pool_gate(toks))
    save("counts", chk.chk.cell_counts(rows))
    save("values", chk.values_report(rows, certificates, list(sp.MODELS)))
    save("structures", chk.structure_report(certificates, release["dropped"]))
    save("v1_comparison", chk.v1_report(certificates))
    save("d2_lure", chk.lure_table(rows, certificates))
    save("lexical_predictability", chk.chk.predictability_report(rows))

    schema = release["schemas"]
    bad, errors, counts = {}, [], {}
    streams = [("cell", release["lean"]), ("pair", pairs),
               ("offsets", rl.jsonl(args.dir / "offsets.jsonl.gz")),
               ("lexical_predictability", rl.jsonl(args.dir / "lexical_predictability.jsonl.gz"))]
    for model in sp.MODELS:
        streams.append(("token_spans", rl.jsonl(args.dir / f"token_spans.{model}.jsonl.gz")))
        streams.append(("first_diff", rl.jsonl(args.dir / f"first_diff.{model}.jsonl.gz")))
    for kind, lines in streams:
        for line in lines:
            found = sch.validate(line, schema[kind])
            counts[kind] = counts.get(kind, 0) + 1
            bad[kind] = bad.get(kind, 0) + bool(found)
            errors += [f"{kind} {line.get('id', line.get('pair_id'))}: {e}" for e in found[:2]][: 40 - len(errors)]
    save("schema", {"schema_version": p5c.SCHEMA_VERSION, "n_lines": counts, "n_invalid": bad, "errors": errors,
                    "validator": "physmon.benchmark.v3.superset_schema.validate (jsonschema is not installed)",
                    "gate_pass": not any(bad.values()) and schema == json.loads(json.dumps(rl.schema()))})

    sizes = sorted(len(rl.dumps(c).encode()) + 1 for c in release["lean"])
    files = release["manifest"]["files"]
    save("sizes", {"lean_cell_bytes": {"mean": round(sum(sizes) / len(sizes), 1), "median": sizes[len(sizes) // 2],
                                       "p99": sizes[int(0.99 * len(sizes))], "max": sizes[-1],
                                       "share_at_most_target": round(sum(x <= LEAN_TARGET for x in sizes) / len(sizes), 4)},
                   "target_bytes": LEAN_TARGET, "files": files, "total_bytes": sum(f["bytes"] for f in files.values()),
                   "gate_pass": sum(sizes) / len(sizes) <= LEAN_TARGET})
    save("roundtrip", {"n_cells": len(rows), "note": "every prompt is rebuilt from the lean cell and the structure file and "
                       "checked against its sha256 while loading; every file is checked against the manifest; the builder "
                       "compares the loaded cells with the built ones", "gate_pass": True})
    if args.compare:
        other = json.loads((args.compare / "manifest.json").read_text())["files"]
        different = sorted(k for k in set(files) | set(other) if files.get(k, {}).get("sha256") != other.get(k, {}).get("sha256"))
        same = (args.compare / "manifest.json").read_bytes() == (args.dir / "manifest.json").read_bytes()
        save("byte_identity", {"n_files": len(files), "n_identical": len(files) - len(different), "different": different,
                               "manifest_identical": same, "gate_pass": not different and same})
    save("alignment", chk.alignment_gate(cells, pairs, toks))
    save("lexical_baseline", chk.lexical_baseline(rows))
    save("shortcut_change_destination", chk.shortcut_gate(rows))
    save("state_oracle", chk.state_oracle_gate(rows))
    save("slot_balance", chk.slot_gate(rows))
    save("mention_count", chk.count_gate(rows, certificates))
    save("posture", chk.posture_gate(rows, certificates))
    save("k_margin", chk.margin_gate(rows))
    save("d2_same_object", chk.d2_object_gate(certificates))
    save("physically_valid", chk.validity_gate(certificates))
    save("k_out", chk.k_out_report(rows, certificates))
    if not args.skip_classifier:
        save("tier_e_classifier", chk.tier_e_classifier(rows))
    save("gates", {"gates": gates, "n_pass": sum(gates.values()), "n": len(gates)})
    print(gates)
    return 0 if all(gates.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
