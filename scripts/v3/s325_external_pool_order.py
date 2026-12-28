"""A10: write the fixed order of external candidates, metadata only, before any candidate is read for content.

Output: results/m500_v2/external/pool_order.json (ids, mechanical flags, text sha256 and the fixed rank; no
problem text). Run once; the committed file is the draw order for block 2 and EPC.
"""

from __future__ import annotations

import collections
import json
from pathlib import Path

from physmon.benchmark.v3 import external_pools as ep

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results/m500_v2/external/pool_order.json"


def main() -> None:
    rows = ep.all_candidates()
    order = ep.fixed_order(rows)
    pools = ep.pool_orders(rows)
    keep = ("source", "source_id", "licence", "domain", "level", "source_level", "chapter", "has_solution", "text_sha256", "order")
    out = {
        "amendment": "A10", "seed": ep.SEED, "filters": ep.FILTERS,
        "manifest": "docs/registry/v2/g1/external_sources_manifest.json",
        "counts": {
            "candidates": len(rows), "eligible": len(order),
            "by_source": dict(collections.Counter(r["source"] for r in order)),
            "rejected_figure": sum(r["figure"] for r in rows),
            "rejected_not_single_numeric": sum((not r["figure"]) and not r["single_numeric"] for r in rows),
            "rejected_duplicate": sum(r["duplicate_of_earlier"] for r in rows),
        },
        "pools": {k: {"need": ep.POOLS[k][0], "available": len(v), "order": v} for k, v in pools.items()},
        "order": [{k: r[k] for k in keep} for r in order],
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    print({k: (v["need"], v["available"]) for k, v in out["pools"].items()})
    print(out["counts"])


if __name__ == "__main__":
    main()
