#!/usr/bin/env python3
"""Stage 15: FIRST_USE / CHECK_LATER role assignment under amendment A3 (docs/registry/v2/g1/freeze/amendments.md).

Rule (A3):
1. Clusters holding an M0 or UPGRADED_V1 structure are fixed to FIRST_USE (their lineage already has model outputs).
2. Every other cluster is randomized; it goes to CHECK_LATER with probability p = 250 / (500 - n_fixed).
3. The unit is the template cluster. Strata: domain, then C/K availability, then level (synonyms mapped). Strata are visited in
   sorted order; inside each, clusters are shuffled by a per-stratum RNG seeded from (seed, block, stratum), and the number sent to
   CHECK_LATER is round(p * cumulative clusters) minus those already sent, so ceil and floor alternate and the totals track p.
4. Seed 20261207, fixed before the pools existed.
5. Blocks: a later block passes --prior (earlier role files); structures already assigned keep their roles and are not redrawn.

Inputs: one or more built dataset directories (s198 output: admission/<sid>.json and cells.jsonl) and a file listing the ready
structure ids (panel-admitted, all sentences natural). Only ready structures are assigned; a ready id missing from the datasets is
an error. Output: a role file (JSON) with per-structure roles, per-stratum counts, the input hashes, and the CHECK_LATER seal list.

Usage: s208_assign_a3_roles.py --dataset DIR [--dataset DIR ...] --ready IDS.txt --block 1 --out roles.json [--prior roles.json ...]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

SEED = 20261207
TOTAL = 500
CHECK_LATER_TARGET = 250
FIXED_KINDS = {"M0", "UPGRADED_V1"}
LEVEL_SYNONYMS = {"upper-university": "upper_university", "introductory": "intro_university"}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_ids(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8").replace(",", " ")
    ids = [t.strip() for t in text.split() if t.strip()]
    if len(ids) != len(set(ids)):
        dup = sorted(k for k, v in Counter(ids).items() if v > 1)
        raise SystemExit(f"duplicate ids in {path}: {dup}")
    return ids


def load_structures(dirs: list[Path]) -> tuple[dict[str, dict], dict[str, str]]:
    """Return sid -> record (domain, level, has_c, has_k, kind, cluster, dataset) and input file hashes."""
    out: dict[str, dict] = {}
    hashes: dict[str, str] = {}
    for d in dirs:
        cells = d / "cells.jsonl"
        hashes[str(cells)] = sha256(cells)
        cluster: dict[str, str] = {}
        for line in cells.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row = json.loads(line)
                sid, cid = row["structure_id"], row["template_cluster_id"]
                if cluster.setdefault(sid, cid) != cid:
                    raise SystemExit(f"{sid}: two cluster ids in {cells}")
        for path in sorted((d / "admission").glob("*.json")):
            rec = json.loads(path.read_text(encoding="utf-8"))
            sid = rec["structure_id"]
            if rec.get("status") != "MACHINE_ADMITTED" and rec.get("status") != "ADMITTED":
                continue
            if sid not in cluster:
                raise SystemExit(f"{sid}: admitted in {d} but has no cells")
            s = rec["summary"]
            level = LEVEL_SYNONYMS.get(s["level"], s["level"])
            new = {"domain": s["domain"], "level": level, "has_c": bool(s["has_c"]), "has_k": bool(s["has_k"]),
                   "kind": rec["lineage"]["kind"], "cluster": cluster[sid], "dataset": d.name}
            old = out.get(sid)
            if old is not None and {k: v for k, v in old.items() if k != "dataset"} != {
                    k: v for k, v in new.items() if k != "dataset"}:
                raise SystemExit(f"{sid}: differing records in {old['dataset']} and {d.name}")
            out.setdefault(sid, new)
    return out, hashes


def stratum_of(rec: dict) -> str:
    ck = ("C" if rec["has_c"] else "-") + ("K" if rec["has_k"] else "-")
    return f"{rec['domain']}|{ck}|{rec['level']}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", type=Path, action="append", required=True)
    ap.add_argument("--ready", type=Path, required=True)
    ap.add_argument("--block", type=int, required=True)
    ap.add_argument("--prior", type=Path, action="append", default=[])
    ap.add_argument("--n-fixed", type=int, default=None,
                    help="number of fixed FIRST_USE structures used in p (default: counted over all inputs and prior blocks)")
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    structures, hashes = load_structures(args.dataset)
    ready = read_ids(args.ready)
    missing = [sid for sid in ready if sid not in structures]
    if missing:
        raise SystemExit(f"ready ids not admitted in the given datasets: {missing}")

    prior_roles: dict[str, str] = {}
    prior_fixed = 0
    for p in args.prior:
        doc = json.loads(p.read_text(encoding="utf-8"))
        hashes[str(p)] = sha256(p)
        prior_fixed += doc["counts"]["fixed_first_use"]
        for sid, r in doc["roles"].items():
            prior_roles[sid] = r["role"]

    pool = {sid: structures[sid] for sid in ready if sid not in prior_roles}
    clusters: dict[str, list[str]] = defaultdict(list)
    for sid, rec in pool.items():
        clusters[rec["cluster"]].append(sid)
    prior_cluster_role = {structures[s]["cluster"]: r for s, r in prior_roles.items() if s in structures}

    fixed_clusters = {c for c, sids in clusters.items() if any(pool[s]["kind"] in FIXED_KINDS for s in sids)}
    n_fixed_here = sum(1 for rec in pool.values() if rec["kind"] in FIXED_KINDS)
    n_fixed = args.n_fixed if args.n_fixed is not None else prior_fixed + n_fixed_here
    p = CHECK_LATER_TARGET / (TOTAL - n_fixed)

    role_of_cluster: dict[str, str] = {}
    reason: dict[str, str] = {}
    for c in clusters:
        if c in prior_cluster_role:
            role_of_cluster[c], reason[c] = prior_cluster_role[c], "cluster role from an earlier block"
        elif c in fixed_clusters:
            role_of_cluster[c], reason[c] = "FIRST_USE", "fixed: M0 or UPGRADED_V1 lineage"

    by_stratum: dict[str, list[str]] = defaultdict(list)
    for c, sids in clusters.items():
        if c not in role_of_cluster:
            by_stratum[stratum_of(pool[min(sids)])].append(c)

    cum_n = cum_check = 0
    strata_report = {}
    for st in sorted(by_stratum):
        cs = sorted(by_stratum[st])
        random.Random(f"{SEED}:{args.block}:{st}").shuffle(cs)
        cum_n += len(cs)
        k = round(p * cum_n) - cum_check
        k = max(0, min(k, len(cs)))
        cum_check += k
        for i, c in enumerate(cs):
            role_of_cluster[c] = "CHECK_LATER" if i < k else "FIRST_USE"
            reason[c] = f"randomized in stratum {st}"
        strata_report[st] = {"clusters": len(cs), "check_later": k, "first_use": len(cs) - k}

    roles = {}
    for sid in sorted(pool, key=lambda s: (len(s), s)):
        c = pool[sid]["cluster"]
        roles[sid] = {"role": role_of_cluster[c], "why": reason[c], "stratum": stratum_of(pool[sid]), **pool[sid]}
    counts = Counter(r["role"] for r in roles.values())
    seal = sorted((s for s, r in roles.items() if r["role"] == "CHECK_LATER"), key=lambda s: (len(s), s))
    doc = {
        "amendment": "A3 (2026-12-07)", "generator": "scripts/v2/s208_assign_a3_roles.py", "seed": SEED, "block": args.block,
        "p_check_later": round(p, 6), "n_fixed_used_for_p": n_fixed,
        "inputs": {"datasets": [str(d) for d in args.dataset], "ready_file": str(args.ready),
                   "ready_sha256": sha256(args.ready), "sha256": hashes},
        "counts": {"assigned": len(roles), "first_use": counts["FIRST_USE"], "check_later": counts["CHECK_LATER"],
                   "fixed_first_use": n_fixed_here, "randomized": sum(s["clusters"] for s in strata_report.values()),
                   "kept_from_prior_blocks": len(ready) - len(pool)},
        "strata": strata_report, "roles": roles, "check_later_seal_list": seal,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(doc, indent=1, sort_keys=False) + "\n", encoding="utf-8")
    print(json.dumps(doc["counts"]))


if __name__ == "__main__":
    main()
