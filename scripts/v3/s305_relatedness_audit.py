#!/usr/bin/env python3
"""Relatedness audit of the m500 structures (review F15, D5): which structures must share one half of the split.

Rule (fixed 2026-12-27, before the m500_v2 role re-draw, without any model output). Two structures are linked when any
of these holds; linked structures form one cluster (connected components), and the re-draw assigns whole clusters:

1. *Same graph shape:* the same target quantity type and the same multiset of computed-node expressions after every
   symbol is renamed by order and every number other than 1 and -1 is replaced by one placeholder.
2. *Related law in one domain:* the same domain and a Jaccard overlap >= 0.25 between the words of their law-family
   names (stop words and words of two letters or fewer dropped). The threshold is deliberately loose: linking too much
   only makes the split stricter, linking too little lets related structures straddle the halves.
3. *Near-duplicate text:* Jaccard >= 0.25 between the 5-word shingle sets of the number-masked base problems.

The structures are read from the v2 libraries (the physics layer is unchanged in m500_v2). Base texts come from the
dataset given by --cells (no-cue rows). No role is read.

Usage:
    python scripts/v3/s305_relatedness_audit.py --cells <cells.jsonl> --out docs/registry/v2/g1/m500_v2_relatedness.json
"""

from __future__ import annotations

import argparse
import glob
import importlib
import itertools
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

import sympy as sp  # noqa: E402

from physmon.benchmark.v2 import graph as gr  # noqa: E402

READY = ROOT / "docs/registry/v2/g1/m500_ready_ids.txt"
STOP = {"of", "the", "a", "an", "and", "in", "on", "at", "to", "by", "with", "for", "from", "after", "before", "through",
        "between", "into", "over", "under", "its", "is"}
LAW_JACCARD = 0.25
TEXT_JACCARD = 0.25


def norm(s: str) -> str:
    return s.replace("M250-", "")


def load_structures(ids: set[str]) -> dict[str, gr.Structure]:
    found: dict[str, gr.Structure] = {}

    def visit(v):
        if isinstance(v, gr.Structure):
            sid = norm(v.structure_id)
            if sid in ids and sid not in found:
                found[sid] = v
        elif isinstance(v, (list, tuple)):
            for x in v:
                visit(x)
        elif isinstance(v, dict):
            for x in v.values():
                visit(x)

    for path in sorted(glob.glob(str(ROOT / "src/physmon/benchmark/v2/lib*.py"))):
        try:
            module = importlib.import_module("physmon.benchmark.v2." + os.path.basename(path)[:-3])
        except Exception:  # a broken optional module is reported by the count check below
            continue
        for name in dir(module):
            v = getattr(module, name)
            if callable(v) and name.startswith(("structures", "all_structures", "build")) and not isinstance(v, type):
                try:
                    visit(v())
                except Exception:
                    pass
            else:
                visit(v)
    return found


def parse(expr: str, names) -> sp.Expr:
    """Parse with every node name bound to a plain symbol (names such as S, E, I, N or gamma are sympy built-ins)."""

    return sp.sympify(expr, locals={n: sp.Symbol(n) for n in names})


def shape(expr: str, names=()) -> str:
    try:
        x = parse(expr, names)
    except Exception:
        return re.sub(r"[A-Za-z_]\w*", "s", re.sub(r"\d+\.?\d*", "N", expr))
    syms = sorted(x.free_symbols, key=str)
    x = x.xreplace({s: sp.Symbol(f"x{i}") for i, s in enumerate(syms)})
    x = x.replace(lambda t: t.is_Number and t not in (1, -1), lambda t: sp.Symbol("N"))
    return sp.srepr(x)


def shingles(text: str, k: int = 5) -> set[str]:
    words = re.findall(r"[a-z#]+", re.sub(r"\d+(\.\d+)?", "#", text.lower()))
    return {" ".join(words[i:i + k]) for i in range(max(1, len(words) - k + 1))}


def jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cells", required=True, help="cells.jsonl with no_cue rows (base problems)")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    ids = {line.strip() for line in READY.read_text().splitlines() if line.strip()}
    structures = load_structures(ids)
    missing = sorted(ids - set(structures))
    if missing:
        raise SystemExit(f"structures not found in the v2 libraries: {missing[:10]} ({len(missing)})")
    base = {}
    with open(args.cells, encoding="utf-8") as fh:
        for line in fh:
            if '"no_cue"' not in line:
                continue
            row = json.loads(line)
            sid = norm(row["structure_id"])
            if row.get("cell_id") == "no_cue" and sid in ids and row.get("instance", 0) in (0, "0"):
                base[sid] = row["prompt"]
    if set(base) != ids:
        raise SystemExit(f"base problems missing for {sorted(ids - set(base))[:10]}")

    sig, words, sh = {}, {}, {}
    for sid, s in structures.items():
        target_qt = next(n.quantity_type for n in s.nodes if n.name == s.target)
        sig[sid] = (target_qt, tuple(sorted(shape(n.expr, [m.name for m in s.nodes]) for n in s.nodes if n.kind == "computed")))
        words[sid] = {w for w in s.law_family.split("_") if w not in STOP and len(w) > 2}
        sh[sid] = shingles(base[sid])
    keys = sorted(ids)
    edges: dict[tuple[str, str], list[str]] = defaultdict(list)
    by_sig = defaultdict(list)
    for sid in keys:
        by_sig[sig[sid]].append(sid)
    for group in by_sig.values():
        for a, b in itertools.combinations(group, 2):
            edges[(a, b)].append("same_graph_shape")
    for a, b in itertools.combinations(keys, 2):
        if structures[a].domain == structures[b].domain and jaccard(words[a], words[b]) >= LAW_JACCARD:
            edges[(a, b)].append(f"law_name_jaccard={jaccard(words[a], words[b]):.2f}")
        j = jaccard(sh[a], sh[b])
        if j >= TEXT_JACCARD:
            edges[(a, b)].append(f"text_jaccard={j:.2f}")
    adj = defaultdict(set)
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    seen: set[str] = set()
    clusters = []
    for sid in keys:
        if sid in seen:
            continue
        stack, comp = [sid], set()
        while stack:
            x = stack.pop()
            if x not in comp:
                comp.add(x)
                stack.extend(adj[x] - comp)
        seen |= comp
        clusters.append(sorted(comp))
    clusters.sort(key=lambda c: (-len(c), c[0]))
    cluster_of = {sid: f"M5C-{i:03d}" for i, c in enumerate(clusters) for sid in c}
    out = {
        "rule": {"law_jaccard": LAW_JACCARD, "text_jaccard": TEXT_JACCARD, "text_source": args.cells,
                 "fixed": "2026-12-27, before the m500_v2 role re-draw and without model output"},
        "n_structures": len(keys), "n_clusters": len(clusters),
        "cluster_sizes": dict(sorted(Counter(len(c) for c in clusters).items())),
        "edge_reasons": dict(Counter(r.split("=")[0] for v in edges.values() for r in v)),
        "edges": [{"a": a, "b": b, "why": v, "law_a": structures[a].law_family, "law_b": structures[b].law_family}
                  for (a, b), v in sorted(edges.items())],
        "clusters": {cluster_of[c[0]]: c for c in clusters if len(c) > 1},
        "cluster_of": cluster_of,
    }
    Path(args.out).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("n_structures", "n_clusters", "cluster_sizes", "edge_reasons")}))


if __name__ == "__main__":
    main()
