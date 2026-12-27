"""Draw the first m500_v2 scale-up batch: 10 further fixed-FIRST_USE structures.

Rule (paradigm_pilot_rules_draft.md, "Population"; made concrete here before any m500_v2 model output exists):
- Candidates: structures with role FIRST_USE and fixed = true in m500_v2_roles.json, excluding the 10 text-pilot
  structures. CHECK_LATER structures are never candidates.
- Target over the 20 paradigm-pilot structures: band shares as in all 502 structures, with low >= 5. Every
  high-band candidate is taken, because high is the rarest band. The 10 pilot structures are all mid.
- So the batch takes every high candidate, then low candidates up to 5 low in the 20, then mid for the rest.
- Within a band, candidates are sorted by id and sampled with random.Random(20261207).
- The script refuses to overwrite its output.
"""

from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ROLES = ROOT / "docs/registry/v2/g1/m500_v2_roles.json"
OUT = ROOT / "docs/registry/v2/g1/m500_v2_batch1.json"
PILOT = ["S425", "S458", "S475", "S496", "S505", "S551", "S606", "S620", "S629", "S656"]
SEED = 20261207
N = 10
LOW_TARGET = 5


def main() -> int:
    if OUT.exists():
        print(f"refusing to overwrite {OUT}", file=sys.stderr)
        return 2
    roles = json.loads(ROLES.read_text())["roles"]
    cand = sorted(s for s, v in roles.items() if v["role"] == "FIRST_USE" and v["fixed"] and s not in PILOT)
    by_band = {b: [s for s in cand if roles[s]["band"] == b] for b in ("high", "low", "mid")}
    rng = random.Random(SEED)
    pilot_low = sum(roles[s]["band"] == "low" for s in PILOT)
    take_high = by_band["high"][:N]
    n_low = min(max(LOW_TARGET - pilot_low, 0), N - len(take_high), len(by_band["low"]))
    take_low = rng.sample(by_band["low"], n_low)
    take_mid = rng.sample(by_band["mid"], N - len(take_high) - n_low)
    batch = sorted(take_high + take_low + take_mid)
    rec = {
        "rule": __doc__.strip(),
        "seed": SEED,
        "roles_file": str(ROLES.relative_to(ROOT)),
        "candidates": len(cand),
        "candidates_by_band": {b: len(v) for b, v in by_band.items()},
        "batch": batch,
        "detail": {s: {k: roles[s][k] for k in ("band", "domain", "level", "kind", "has_c", "has_k", "cluster")} for s in batch},
        "limit": "only one high-band fixed structure exists, so the paradigm pilot cannot certify high-band behaviour",
    }
    OUT.write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps({"batch": batch, "bands": {s: roles[s]["band"] for s in batch}}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
