"""A10 addendum: write the EPC-D feasibility sample (ids only) from the committed pool order."""

from __future__ import annotations

import json
from pathlib import Path

from physmon.benchmark.v3 import external_pools as ep

ROOT = Path(__file__).resolve().parents[2]
ORDER = ROOT / "results/m500_v2/external/pool_order.json"
OUT = ROOT / "results/m500_v2/external/epc_d_sample.json"


def main() -> None:
    order = json.loads(ORDER.read_text())
    sample = ep.epc_d(order["order"])
    front = {i for p in order["pools"].values() for i in p["order"][: 3 * p["need"]]}
    clash = sorted(i for ids in sample.values() for i in ids if i in front)
    if clash:
        raise SystemExit(f"EPC-D sample meets the front of a block-2 pool: {clash[:5]}")
    out = {"amendment": "A10 addendum", "rule": "EPC takes the committed order from the back; block 2 from the front",
           "per_source": ep.EPC_D_PER_SOURCE, "order_file": str(ORDER.relative_to(ROOT)), "sample": sample}
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    print({k: len(v) for k, v in sample.items()})


if __name__ == "__main__":
    main()
