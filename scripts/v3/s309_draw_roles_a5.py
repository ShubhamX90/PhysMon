#!/usr/bin/env python3
"""Amendment A5: the m500_v2 FIRST_USE / CHECK_LATER draw, run exactly once (rule in m500_v2_redraw_rule_draft.md).

Inputs, all independent of the m500_v2 text layer:
* the ready list (`m500_ready_ids.txt`);
* per-structure attributes from the frozen m500_v1 role file (lineage kind, level, domain, has C, has K): read for
  attributes only, never printed;
* relatedness clusters (`s305`) and graph difficulty bands (`s306`).

Rule:
1. Fixed FIRST_USE: M0 and UPGRADED_V1 lineage (A3) plus the m500_v2 text-pilot structures (iterated on in pilots
   1-5, J15.1-148). A relatedness cluster containing a fixed structure is FIRST_USE as a whole.
2. The remaining clusters are taken in an order shuffled by `random.Random(SEED)`. Each cluster goes to the half with
   the smaller total imbalance (Pocock-Simon) with probability 0.8, else to the other half; ties by a fair coin. The
   imbalance is the sum over the factors of |count(FIRST_USE) - count(CHECK_LATER)| for the levels that the cluster's
   structures carry, after the hypothetical assignment, with fixed structures counted.
   Factors: level, normalised domain, difficulty band, has C, has K.
3. All random numbers come from that one stream, in that order. No other seed is run.

Usage (synthetic self-test first, then the single real draw):
    python scripts/v3/s309_draw_roles_a5.py --self-test
    python scripts/v3/s309_draw_roles_a5.py --out docs/registry/v2/g1/m500_v2_roles.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED = 20261207
P_MIN = 0.8
READY = ROOT / "docs/registry/v2/g1/m500_ready_ids.txt"
ROLES_V1 = ROOT / "docs/registry/v2/g1/m500_roles_v1.json"
RELATED = ROOT / "results/m500_v2/relatedness/relatedness_on_v1_base_text.json"
DIFFICULTY = ROOT / "results/m500_v2/difficulty/structural_difficulty.json"
PILOT_IDS = ("S425", "S458", "S475", "S496", "S505", "S551", "S606", "S620", "S629", "S656")
FACTORS = ("level", "domain", "band", "has_c", "has_k")
DOMAIN_SYNONYMS = {"atomic": "atomic physics", "nuclear": "nuclear physics", "quantum": "quantum mechanics",
                   "relativity": "special relativity", "solid state physics": "solid state",
                   "statistical mechanics": "statistical physics"}


def norm_domain(d: str) -> str:
    d = d.lower().replace("_", " ").replace("-", " ").strip()
    return DOMAIN_SYNONYMS.get(d, d)


def norm_level(v: str) -> str:
    return v.lower().replace("-", "_").replace(" ", "_")


def draw(attrs: dict[str, dict], clusters: list[list[str]], fixed: set[str], seed: int = SEED) -> dict[str, str]:
    """Roles for every structure in `attrs`. Pure function of its inputs (tested on synthetic data)."""

    rng = random.Random(seed)
    role: dict[str, str] = {}
    counts = {f: Counter() for f in FACTORS}  # counts[f][(level, half)]

    def add(sid: str, half: str) -> None:
        role[sid] = half
        for f in FACTORS:
            counts[f][(attrs[sid][f], half)] += 1

    pending = []
    for c in sorted(clusters, key=lambda c: c[0]):
        if any(s in fixed for s in c):
            for s in c:
                add(s, "FIRST_USE")
        else:
            pending.append(c)
    rng.shuffle(pending)
    for c in pending:
        cost = {}
        for half in ("FIRST_USE", "CHECK_LATER"):
            other = "CHECK_LATER" if half == "FIRST_USE" else "FIRST_USE"
            total = 0
            for f in FACTORS:
                for lev in {attrs[s][f] for s in c}:
                    k = sum(attrs[s][f] == lev for s in c)
                    total += abs(counts[f][(lev, half)] + k - counts[f][(lev, other)])
            cost[half] = total
        u = rng.random()
        if cost["FIRST_USE"] == cost["CHECK_LATER"]:
            choice = "FIRST_USE" if u < 0.5 else "CHECK_LATER"
        else:
            best = min(cost, key=cost.get)
            worst = max(cost, key=cost.get)
            choice = best if u < P_MIN else worst
        for s in c:
            add(s, choice)
    return role


def self_test() -> None:
    rng = random.Random(1)
    attrs = {f"X{i}": {"level": rng.choice("abcd"), "domain": rng.choice("pqrs"), "band": rng.choice("lmh"),
                       "has_c": rng.random() < 0.3, "has_k": rng.random() < 0.2} for i in range(200)}
    ids = sorted(attrs)
    clusters = [[ids[i], ids[i + 1]] for i in range(0, 20, 2)] + [[s] for s in ids[20:]]
    fixed = {ids[0], ids[50], ids[51]}
    r1, r2 = draw(attrs, clusters, fixed), draw(attrs, clusters, fixed)
    assert r1 == r2, "not deterministic"
    assert set(r1) == set(ids)
    assert r1[ids[1]] == "FIRST_USE"  # same cluster as fixed ids[0]
    assert all(r1[s] == "FIRST_USE" for s in fixed)
    for c in clusters:
        assert len({r1[s] for s in c}) == 1, "cluster split across halves"
    n = Counter(r1.values())
    assert abs(n["FIRST_USE"] - n["CHECK_LATER"]) <= 12, n
    assert draw(attrs, clusters, fixed, seed=2) != r1
    print(json.dumps({"self_test": "passed", "halves": dict(n)}))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--out")
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.out:
        raise SystemExit("--out is required for the real draw")
    out = Path(args.out)
    if out.exists():
        raise SystemExit(f"Refusing: {out} exists. The A5 draw is run exactly once.")
    ids = sorted(line.strip() for line in READY.read_text().splitlines() if line.strip())
    v1 = json.loads(ROLES_V1.read_text())["roles"]
    diff = json.loads(DIFFICULTY.read_text())["structures"]
    rel = json.loads(RELATED.read_text())
    cluster_of = rel["cluster_of"]
    attrs, fixed = {}, set()
    for s in ids:
        a = v1[s]
        attrs[s] = {"level": norm_level(a["level"]), "domain": norm_domain(a["domain"]), "band": diff[s]["band"],
                    "has_c": bool(a["has_c"]), "has_k": bool(a["has_k"]), "kind": a["kind"]}
        if a["kind"] in ("M0", "UPGRADED_V1") or s in PILOT_IDS:
            fixed.add(s)
    groups: dict[str, list[str]] = {}
    for s in ids:
        groups.setdefault(cluster_of[s], []).append(s)
    clusters = [sorted(v) for v in groups.values()]
    role = draw(attrs, clusters, fixed)
    balance = {f: {str(lev): {h: sum(1 for s in ids if attrs[s][f] == lev and role[s] == h)
                              for h in ("FIRST_USE", "CHECK_LATER")}
                   for lev in sorted({attrs[s][f] for s in ids}, key=str)} for f in FACTORS + ("kind",)}
    result = {
        "amendment": "A5 (2026-12-27)", "generator": "scripts/v3/s309_draw_roles_a5.py", "seed": SEED, "p_min": P_MIN,
        "factors": FACTORS, "fixed_rule": "M0 + UPGRADED_V1 lineage + m500_v2 text-pilot structures; their clusters",
        "inputs_sha256": {str(p.relative_to(ROOT)): sha(p) for p in (READY, ROLES_V1, RELATED, DIFFICULTY)},
        "counts": dict(Counter(role.values())), "n_fixed": len(fixed), "n_clusters": len(clusters),
        "balance": balance,
        "roles": {s: {"role": role[s], "cluster": cluster_of[s], "fixed": s in fixed, **attrs[s]} for s in ids},
        "check_later_seal_list": sorted(s for s in ids if role[s] == "CHECK_LATER"),
    }
    out.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"counts": result["counts"], "n_fixed": len(fixed), "n_clusters": len(clusters)}))


if __name__ == "__main__":
    sys.exit(main())
