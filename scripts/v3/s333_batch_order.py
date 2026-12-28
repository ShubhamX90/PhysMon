"""Fix the build order of the remaining 482 m500_v2 structures (scale-up after the 20; A12 addendum).

Rule (written 2026-12-28, before any batch after batch 1 is authored and before any study-model output on m500_v2):
- Candidates: every structure in m500_v2_roles.json except the 20 already built (pilot 5d and batch 1).
- Clusters stay together: structures of one cluster are consecutive in the order, sorted by id within the cluster.
- Within each role (FIRST_USE, CHECK_LATER), clusters are sorted by id and shuffled with random.Random(SEED).
- The two roles are interleaved cluster by cluster: the next cluster comes from the role whose share of the order so
  far is furthest below its share of the 482. So every batch of 10 holds both halves in about their overall ratio, and
  any drift in authoring across batches falls on both halves alike, which protects the CHECK_LATER confirmation.
- Batches are consecutive runs of 10 in this order (the last one may be shorter), named b02, b03, ...
- The script refuses to overwrite its output.
"""

from __future__ import annotations

import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ROLES = ROOT / "docs/registry/v2/g1/m500_v2_roles.json"
BATCH1 = ROOT / "docs/registry/v2/g1/m500_v2_batch1.json"
OUT = ROOT / "docs/registry/v2/g1/m500_v2_batch_order.json"
PILOT = ["S425", "S458", "S475", "S496", "S505", "S551", "S606", "S620", "S629", "S656"]
SEED = 20261228
N = 10


def order(roles: dict[str, dict], built: set[str], seed: int = SEED) -> list[str]:
    clusters: dict[str, dict[str, list[str]]] = {"FIRST_USE": defaultdict(list), "CHECK_LATER": defaultdict(list)}
    for s, v in roles.items():
        if s not in built:
            clusters[v["role"]][v["cluster"]].append(s)
    rng = random.Random(seed)
    queues = {}
    for role in ("FIRST_USE", "CHECK_LATER"):
        keys = sorted(clusters[role])
        rng.shuffle(keys)
        queues[role] = [sorted(clusters[role][k]) for k in keys]
    total = {r: sum(len(c) for c in q) for r, q in queues.items()}
    n_all = sum(total.values())
    out: list[str] = []
    done = {r: 0 for r in queues}
    while any(queues.values()):
        live = [r for r in ("FIRST_USE", "CHECK_LATER") if queues[r]]
        # deficit = target share of what is placed so far minus what this role already has
        role = max(live, key=lambda r: (total[r] / n_all) * (len(out) + 1) - done[r])
        group = queues[role].pop(0)
        out.extend(group)
        done[role] += len(group)
    return out


def main() -> int:
    if OUT.exists():
        print(f"refusing to overwrite {OUT}", file=sys.stderr)
        return 2
    roles = json.loads(ROLES.read_text())["roles"]
    built = set(PILOT) | set(json.loads(BATCH1.read_text())["batch"])
    seq = order(roles, built)
    assert len(seq) == len(roles) - len(built) == len(set(seq))
    batches = {f"b{i // N + 2:02d}": seq[i:i + N] for i in range(0, len(seq), N)}
    mix = {b: sum(roles[s]["role"] == "FIRST_USE" for s in ids) for b, ids in batches.items()}
    rec = {
        "rule": __doc__.strip(),
        "seed": SEED,
        "roles_file": str(ROLES.relative_to(ROOT)),
        "built_before": sorted(built),
        "n": len(seq),
        "order": seq,
        "batches": batches,
        "first_use_per_batch": mix,
    }
    OUT.write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps({"n": len(seq), "n_batches": len(batches), "first_use_per_batch": mix}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
