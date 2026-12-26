"""Build the m500_v2 pilot cells (10 FIRST_USE structures) into /scratch/pabitra/physmon/m500_v2/pilot_3b/.

Writes cells.jsonl, dropped.json, specs.json and README.md (with counts). No model, judge or scheduler is used.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from physmon.benchmark.v3 import build as bd  # noqa: E402
from physmon.benchmark.v3 import pilot_specs as ps  # noqa: E402

DEFAULT_OUT = Path("/scratch/pabitra/physmon/m500_v2/pilot_3b")


def counts(rows: list[dict], key: str) -> dict:
    return dict(sorted(Counter(str(r.get(key)) for r in rows).items()))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    out: Path = args.out
    out.mkdir(parents=True, exist_ok=True)
    built = bd.build_all(ps.PILOT_IDS)
    rows = [r for sid in ps.PILOT_IDS for r in built[sid]["rows"]]
    with (out / "cells.jsonl").open("w") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    dropped = [d for sid in ps.PILOT_IDS for d in built[sid]["dropped"]]
    (out / "dropped.json").write_text(json.dumps(dropped, indent=1, ensure_ascii=False))
    specs = {sid: {"spec": dataclasses.asdict(built[sid]["spec"]), "r_values_used": built[sid]["values"],
                   "regeneration_notes": built[sid]["notes"], "role": built[sid]["role"]} for sid in ps.PILOT_IDS}
    (out / "specs.json").write_text(json.dumps(specs, indent=1, ensure_ascii=False))
    primary = [r for r in rows if r["cell_class"] == "primary"]
    lines = [
        "# m500_v2 pilot_3b (text layer pilot, third round, masked gate)", "",
        "Ten FIRST_USE structures: " + " ".join(ps.PILOT_IDS) + ". Graph, inputs, solver and gold are the v2 ones, unchanged.",
        "Built by `scripts/v3/s300_build_pilot.py`; no model, judge or scheduler was used.", "",
        (f"Total cells: {len(rows)} (primary {len(primary)}, instruction block "
        f"{sum(r['cell_class'] == 'instruction' for r in rows)}, no_cue {sum(r['cell_class'] == 'no_cue' for r in rows)}, "
        f"controls {sum(r['cell_class'] == 'control' for r in rows)}). Dropped controls: {len(dropped)}."), "",
        "## Cells per structure", "", "| structure | cells | R-scene event |", "|---|---|---|",
    ]
    for sid in ps.PILOT_IDS:
        rs = ps.SPECS[sid].scene.relevant is not None
        lines.append(f"| {sid} | {len(built[sid]['rows'])} | {'yes' if rs else 'no'} |")
    for key in ("kind", "position", "instruction", "cell_class", "frame_pool"):
        lines += ["", f"## Counts by {key}", "", "```", json.dumps(counts(rows, key), indent=1), "```"]
    lines += ["", "## Primary cells by kind and position", "", "```",
              json.dumps(dict(sorted(Counter(f"{r['kind']}|{r['position']}" for r in primary).items())), indent=1), "```"]
    if dropped:
        lines += ["", "## Dropped controls", ""] + [f"- {d['structure_id']} {d['control']}: {d['reason']}" for d in dropped]
    lines += ["", "## Files", "", "- cells.jsonl: one cell per line (prompt, gold, scoring contract, frame id and pool)",
              "- specs.json: the cue specs, the R values used and any regeneration notes",
              "- dropped.json: controls dropped with a reason"]
    (out / "README.md").write_text("\n".join(lines) + "\n")
    print(f"wrote {len(rows)} cells to {out}")


if __name__ == "__main__":
    main()
