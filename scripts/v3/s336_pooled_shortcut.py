"""Pooled shortcut check over every accepted m500_v2 build (A12 addendum 4).

The per-batch gates A8.1 and A8.2 hold out one structure of ten at a time. This script runs the same two gates,
unchanged, on the rows of several builds together. With folds grouped by structure over all of them, a naming
pattern that recurs across batches is caught even where no single batch shows it. Words are gated as in A8.
Character n-grams are reported as in A8, and also checked against the same limits (0.60; oracle + 0.03) as a release-level check.

Usage: python scripts/v3/s336_pooled_shortcut.py --builds pilot=<dir> b01=<dir> ... --out results/m500_v2/pooled/<name>.json
("pilot" loads with the pilot bundle; bNN with `batch_build.registered(bNN)`.)
"""

from __future__ import annotations

import argparse
import contextlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from physmon.benchmark.v3 import batch_build as bb  # noqa: E402
from physmon.benchmark.v3 import p5d_checks as chk  # noqa: E402
from physmon.benchmark.v3 import p5d_release as rl  # noqa: E402

CHARS_MAX = 0.60


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--builds", nargs="+", required=True, help="name=dir, name being pilot or bNN")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    rows: list[dict] = []
    sources = {}
    for spec in args.builds:
        name, _, path = spec.partition("=")
        d = Path(path)
        with (contextlib.nullcontext() if name == "pilot" else bb.registered(name)):
            release = rl.load(d)
        sources[str(d)] = {"n_rows": len(release["rows"]),
                           "manifest_sha256_file": str(d / "manifest.json")}
        rows += release["rows"]
    ids = sorted({r["structure_id"] for r in rows})
    out = {"builds": sources, "n_structures": len(ids), "structures": ids,
           "shortcut_change_destination": chk.shortcut_gate(rows, below_chance_branch=False),
           "state_oracle": chk.state_oracle_gate(rows)}
    chars = {}
    limits = {"shortcut_change_destination": CHARS_MAX, "state_oracle": out["state_oracle"]["maximum_auroc"]}
    for gate, limit in limits.items():
        for name, e in out[gate]["results"].items():
            chars[f"{gate}: {name}"] = {"auroc_pooled": e["chars"]["auroc_pooled"], "ci95": e["chars"]["ci95"],
                                        "limit": limit, "within": e["chars"]["auroc_pooled"] <= limit}
    out["chars_release_check"] = chars
    out["words_gates_pass"] = bool(out["shortcut_change_destination"]["gate_pass"] and out["state_oracle"]["gate_pass"])
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"n_structures": len(ids), "words_gates_pass": out["words_gates_pass"],
                      "chars": {k: v["auroc_pooled"] for k, v in chars.items()}}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
