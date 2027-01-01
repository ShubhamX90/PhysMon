"""Check the accepted m500_v2 builds against their registry (docs/registry/v2/g1/m500_v2_accepted_builds.json).

For every accepted build it checks that:
- the build directory's manifest.json hashes to the registered sha256, and every file it lists hashes to its entry;
- the committed results/m500_v2/<build>/structures.json lists exactly the registered structures;
- the batch's structures equal the committed batch order (pilot and b01 equal `built_before` together).
Across builds it checks that no structure appears twice.

Read only. It is a piece of the release checker; it builds nothing and runs no model.

    python scripts/v3/s343_accepted_builds_check.py [--no-disk]

`--no-disk` skips the manifest hashes (for machines without the scratch builds).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "docs/registry/v2/g1/m500_v2_accepted_builds.json"
ORDER = ROOT / "docs/registry/v2/g1/m500_v2_batch_order.json"


def check(no_disk: bool = False) -> list[str]:
    reg = json.loads(REGISTRY.read_text())
    order = json.loads(ORDER.read_text())
    root = Path(reg["build_root"])
    errors: list[str] = []
    seen: dict[str, str] = {}
    first_two: set[str] = set()
    for b in reg["builds"]:
        name, batch, structures = b["build"], b["batch"], sorted(b["structures"])
        if not no_disk:
            manifest = root / name / "manifest.json"
            if not manifest.exists():
                errors.append(f"{name}: {manifest} missing")
            else:
                sha = hashlib.sha256(manifest.read_bytes()).hexdigest()
                if sha != b["manifest_sha256"]:
                    errors.append(f"{name}: manifest {sha} != registered {b['manifest_sha256']}")
                for fname, meta in json.loads(manifest.read_text())["files"].items():
                    f = root / name / fname
                    if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest() != meta["sha256"]:
                        errors.append(f"{name}: {fname} missing or differs from its manifest entry")
        committed = sorted(json.loads((ROOT / "results/m500_v2" / name / "structures.json").read_text()))
        if committed != structures:
            errors.append(f"{name}: results structures.json differs from the registry")
        if batch in ("pilot", "b01"):
            first_two.update(structures)
        elif sorted(order["batches"].get(batch, [])) != structures:
            errors.append(f"{name}: structures differ from the committed order for {batch}")
        for s in structures:
            if s in seen:
                errors.append(f"{s} in both {seen[s]} and {name}")
            seen[s] = name
    if first_two != set(order["built_before"]):
        errors.append("pilot and b01 together differ from built_before")
    return errors


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-disk", action="store_true")
    args = ap.parse_args()
    errors = check(args.no_disk)
    n = len(json.loads(REGISTRY.read_text())["builds"])
    for e in errors:
        print("FAIL", e)
    print(f"{n} builds checked, {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
