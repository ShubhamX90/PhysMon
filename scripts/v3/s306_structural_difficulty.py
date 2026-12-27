#!/usr/bin/env python3
"""Structural difficulty of every m500 structure (review F11, plan B3.7), from the physics graph alone.

Plan B3.7: "Measure difficulty from physical structure (minimum derivation steps, dependency nodes, applicable laws,
constraints, domain conditions)". Model accuracy is not used here (it needs model runs and is measured later, on
FIRST_USE only). The writer-assigned `level` label is reported beside the measures, never used to compute them.

Per structure:
* `steps`: computed nodes that are ancestors of the target, plus the target (derivation steps);
* `depth`: the longest input-to-target path, counted in computed nodes;
* `inputs_used`: input nodes that are ancestors of the target;
* `assumptions`: modelling assumptions and boundary conditions stated in the structure;
* `operators`: distinct function heads in the target's ancestor expressions (sqrt, exp, log, sin, ...);
* `band`: low (steps <= 2), mid (3-4), high (>= 5), fixed here before any use.

Usage:
    python scripts/v3/s306_structural_difficulty.py --out results/m500_v2/difficulty/structural_difficulty.json
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts/v3"))

import sympy as sp  # noqa: E402

from s305_relatedness_audit import READY, load_structures, parse  # noqa: E402


def measures(s) -> dict:
    nodes = {n.name: n for n in s.nodes}
    parents = {}
    for n in s.nodes:
        if n.kind == "computed":
            parents[n.name] = sorted(str(x) for x in parse(n.expr, nodes).free_symbols if str(x) in nodes)
        else:
            parents[n.name] = []

    @lru_cache(maxsize=None)
    def depth(name: str) -> int:
        if nodes[name].kind != "computed":
            return 0
        return 1 + max((depth(p) for p in parents[name]), default=0)

    anc, stack = set(), [s.target]
    while stack:
        x = stack.pop()
        if x in anc:
            continue
        anc.add(x)
        stack.extend(parents[x])
    computed = [a for a in anc if nodes[a].kind == "computed"]
    ops = set()
    for a in computed:
        for f in parse(nodes[a].expr, nodes).atoms(sp.Function):
            ops.add(type(f).__name__)
        if parse(nodes[a].expr, nodes).has(sp.Pow):
            ops.add("Pow")
    steps = len(computed)
    return {"steps": steps, "depth": depth(s.target), "inputs_used": sum(nodes[a].kind == "input" for a in anc),
            "assumptions": len(s.assumptions), "operators": sorted(ops),
            "band": "low" if steps <= 2 else ("mid" if steps <= 4 else "high")}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    ids = {line.strip() for line in READY.read_text().splitlines() if line.strip()}
    structures = load_structures(ids)
    if set(structures) != ids:
        raise SystemExit(f"missing structures: {sorted(ids - set(structures))[:10]}")
    rows = {sid: {"domain": s.domain, **measures(s)} for sid, s in sorted(structures.items())}
    summary = {"n": len(rows), "bands": dict(Counter(r["band"] for r in rows.values())),
               "steps": dict(sorted(Counter(r["steps"] for r in rows.values()).items())),
               "depth": dict(sorted(Counter(r["depth"] for r in rows.values()).items()))}
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps({"summary": summary, "structures": rows}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
