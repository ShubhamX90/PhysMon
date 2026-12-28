"""A6: write the paradigm-pilot subsample (cell ids only) from the final builds of pilot 5d and batch 1.

Run after the rebuild is accepted and before the first GPU job; the output is committed with the build manifests'
sha256, so the GPU runner can refuse a build that differs from the one the subsample was drawn from.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from physmon.benchmark.v3 import pilot_select as ps

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results/m500_v2/paradigm_pilot/subsample.json"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--builds", nargs="+", type=Path,
                    default=[Path("/scratch/pabitra/physmon/m500_v2/pilot_5d"), Path("/scratch/pabitra/physmon/m500_v2/batch_01")])
    args = ap.parse_args()
    out = ps.select([ps.load_lean(b) for b in args.builds])
    out["builds"] = {str(b): hashlib.sha256((b / "manifest.json").read_bytes()).hexdigest() for b in args.builds}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1) + "\n")
    print({k: v for k, v in out.items() if k not in ("ids", "per_set_state")})


if __name__ == "__main__":
    main()
