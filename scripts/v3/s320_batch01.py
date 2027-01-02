"""Scale-up batch 1: build the release, run the pilot-5d gates on it, and write the exam packets. CPU only.

    s320_batch01.py build --out DIR
    s320_batch01.py gates --dir DIR --compare REBUILD_DIR
    s320_batch01.py exam --dir DIR

`--batch bNN` runs the same steps for a later batch (default b01). The name may carry a suffix ("b10r"); the default
directories then carry it too (batch_10r).

Each step runs the pilot-5d script (s317, s318, s316) unchanged, with the batch's specifications registered by
`physmon.benchmark.v3.batch_build`. No model, judge or LLM is called; only the three tokenizers are loaded.
"""

from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from physmon.benchmark.v3 import batch_build as bb  # noqa: E402

OUT = Path("/scratch/pabitra/physmon/m500_v2/batch_01")
RESULTS = ROOT / "results/m500_v2/batch_01"


def script(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts/v3" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def batch_label(name: str) -> str:
    """"batch_02" for "b02", "batch_10r" for "b10r": the directory name of a batch."""

    if m := re.fullmatch(r"b(\d+)([a-z0-9_]*)", name):
        return f"batch_{int(m[1]):02d}{m[2]}"
    raise SystemExit(f"not a batch name: {name!r}")


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] not in ("build", "gates", "exam"):
        raise SystemExit(__doc__)
    step, rest = sys.argv[1], sys.argv[2:]
    name, out_dir, results = "b01", OUT, RESULTS
    if "--batch" in rest:  # a later batch of the same layout: --batch b02
        at = rest.index("--batch")
        name, rest = rest[at + 1], rest[:at] + rest[at + 2 :]
        label = batch_label(name)
        out_dir, results = OUT.parent / label, RESULTS.parent / label
    with bb.registered(name) as batch:
        if step == "build":
            out = Path(rest[rest.index("--out") + 1]) if "--out" in rest else out_dir
            script("s317_build_pilot5d").build_release(out, ids=batch.IDS, verbose=True)
            print(f"wrote {out}", flush=True)
            return 0
        module = script("s318_pilot5d_gates" if step == "gates" else "s316_exam_packets_5d")
        given = lambda flag: any(x == flag or x.startswith(f"{flag}=") for x in rest)  # noqa: E731
        defaults = [x for flag, value in (("--dir", out_dir), ("--results", results)) if not given(flag) for x in (flag, str(value))]
        sys.argv = [sys.argv[0], *defaults, *rest]
        return module.main()


if __name__ == "__main__":
    sys.exit(main())
