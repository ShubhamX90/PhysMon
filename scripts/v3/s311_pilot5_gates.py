"""All pilot-5b gates. Writes one JSON per gate under results/m500_v2/pilot_5b/ and exits 1 when any gate fails.

Gates: certificates and premises, value domains, twin diff, counterbalance, tier-E class share, control links, linter,
foil separation, wording pools, schema, lean size, round trip, byte identity of a second build (--compare), token alignment.
The tier-E masked gate runs only with --tier-e, once, on the final build.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from physmon.benchmark.v3 import release as rl  # noqa: E402
from physmon.benchmark.v3 import superset as sp  # noqa: E402
from physmon.benchmark.v3 import superset_checks as chk  # noqa: E402
from physmon.benchmark.v3 import superset_schema as sch  # noqa: E402

DEFAULT_DIR = Path("/scratch/pabitra/physmon/m500_v2/pilot_5b")
RESULTS = ROOT / "results/m500_v2/pilot_5b"
LEAN_TARGET = 2048


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", type=Path, default=DEFAULT_DIR)
    parser.add_argument("--results", type=Path, default=RESULTS)
    parser.add_argument("--compare", type=Path, help="a second build of the release, for the byte-identity gate")
    parser.add_argument("--tier-e", action="store_true", help="run the frozen tier-E masked gate (once, on the final build)")
    args = parser.parse_args()
    args.results.mkdir(parents=True, exist_ok=True)
    release = rl.load(args.dir)
    rows, pairs, certificates = release["rows"], release["pairs"], release["certificates"]
    cells = {r["cell_id"]: r for r in rows}
    gates: dict[str, bool] = {}
    previous = args.results / "gates.json"
    if previous.exists():
        gates.update(json.loads(previous.read_text())["gates"])

    def save(name: str, data: dict) -> None:
        (args.results / f"{name}.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
        if "gate_pass" in data:
            gates[name] = data["gate_pass"]
            print(f"GATE {name}: {'PASS' if data['gate_pass'] else 'FAIL'}", flush=True)

    def finish() -> int:
        save("gates", {"gates": gates, "n_pass": sum(gates.values()), "n": len(gates)})
        print(gates)
        return 0 if all(gates.values()) else 1

    if args.tier_e:
        save("tier_e_masked", chk.tier_e_gate(rows))
        return finish()
    save("premises_certificates", chk.premise_gate(rows, certificates))
    save("domain", chk.domain_gate(certificates))
    save("twin_diff", chk.twin_diff_gate(cells, pairs))
    save("counterbalance", chk.counterbalance_gate(rows, pairs))
    save("tier_e_share", chk.tier_e_share_gate(rows))
    save("controls_linked", chk.controls_gate(rows, pairs))
    save("linter", chk.linter_gate(rows, certificates))
    save("separation", chk.separation_gate(rows))
    toks = sp.load_tokenizers()
    save("wording_pools", chk.pool_gate(toks))
    save("counts", chk.cell_counts(rows))
    save("values", chk.values_report(rows, certificates, list(sp.MODELS)))
    save("structures", chk.structure_report(certificates, release["dropped"]))
    save("lexical_predictability", chk.predictability_report(rows))

    schema = release["schemas"]
    bad, errors, counts = {}, [], {}
    streams = [("cell", release["lean"]), ("pair", pairs)]
    for name, kind in (("offsets", "offsets"), ("lexical_predictability", "lexical_predictability")):
        streams.append((kind, rl.jsonl(args.dir / f"{name}.jsonl.gz")))
    for model in sp.MODELS:
        streams.append(("token_spans", rl.jsonl(args.dir / f"token_spans.{model}.jsonl.gz")))
        streams.append(("first_diff", rl.jsonl(args.dir / f"first_diff.{model}.jsonl.gz")))
    for kind, lines in streams:
        for line in lines:
            found = sch.validate(line, schema[kind])
            counts[kind] = counts.get(kind, 0) + 1
            bad[kind] = bad.get(kind, 0) + bool(found)
            errors += [f"{kind} {line.get('id', line.get('pair_id'))}: {e}" for e in found[:2]][: 40 - len(errors)]
    save("schema", {"n_lines": counts, "n_invalid": bad, "errors": errors,
                    "validator": "physmon.benchmark.v3.superset_schema.validate (jsonschema is not installed)",
                    "gate_pass": not any(bad.values()) and schema == json.loads(json.dumps(sch.schema()))})

    sizes = sorted(len(rl.dumps(c).encode()) + 1 for c in release["lean"])
    files = release["manifest"]["files"]
    save("sizes", {"lean_cell_bytes": {"mean": round(sum(sizes) / len(sizes), 1), "median": sizes[len(sizes) // 2],
                                       "p99": sizes[int(0.99 * len(sizes))], "max": sizes[-1],
                                       "share_at_most_target": round(sum(x <= LEAN_TARGET for x in sizes) / len(sizes), 4)},
                   "target_bytes": LEAN_TARGET, "files": files,
                   "total_bytes": sum(f["bytes"] for f in files.values()),
                   "gate_pass": sum(sizes) / len(sizes) <= LEAN_TARGET})
    save("roundtrip", {"n_cells": len(rows), "note": "every prompt is rebuilt from the lean cell and the structure file "
                       "and checked against its sha256 while loading; every file is checked against the manifest",
                       "gate_pass": True})
    if args.compare:
        other = json.loads((args.compare / "manifest.json").read_text())["files"]
        different = sorted(k for k in set(files) | set(other) if files.get(k, {}).get("sha256") != other.get(k, {}).get("sha256"))
        same_manifest = (args.compare / "manifest.json").read_bytes() == (args.dir / "manifest.json").read_bytes()
        save("byte_identity", {"n_files": len(files), "different": different, "manifest_identical": same_manifest,
                               "gate_pass": not different and same_manifest})
    save("alignment", chk.alignment_gate(cells, pairs, toks))
    save("lexical_baseline", chk.lexical_baseline(rows))
    return finish()


if __name__ == "__main__":
    sys.exit(main())
