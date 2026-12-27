"""Scale-up batch 1: build the release, run the pilot-5d gates on it, and write the exam packets. CPU only.

    s320_batch01.py build --out DIR
    s320_batch01.py gates --dir DIR --compare REBUILD_DIR
    s320_batch01.py exam --dir DIR

Each step runs the pilot-5d script (s317, s318, s316) unchanged, with the batch's specifications registered by
`physmon.benchmark.v3.batch_build`. No model, judge or LLM is called; only the three tokenizers are loaded.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from physmon.benchmark.v3 import batch_build as bb  # noqa: E402
from physmon.benchmark.v3 import p5d_checks as chk  # noqa: E402

OUT = Path("/scratch/pabitra/physmon/m500_v2/batch_01")
RESULTS = ROOT / "results/m500_v2/batch_01"


def script(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts/v3" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def values_report(original):
    """The pilot report names K values over the S425 surface field; here it is the value over each structure's boundary."""

    def report(rows: list[dict], certificates: list[dict], models: list[str]) -> dict:
        renamed = [{**r, "regime_checks": {**r["regime_checks"],
                                           "value_over_surface_field": r["regime_checks"]["value_over_boundary"]}}
                   if r.get("regime_checks") and "value_over_boundary" in r["regime_checks"] else r for r in rows]
        out = original(renamed, certificates, models)
        out["k_values_over_boundary"] = out.pop("k_values_over_surface_field")
        return out

    return report


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] not in ("build", "gates", "exam"):
        raise SystemExit(__doc__)
    step, rest = sys.argv[1], sys.argv[2:]
    with bb.registered("b01") as batch:
        if step == "build":
            out = Path(rest[rest.index("--out") + 1]) if "--out" in rest else OUT
            script("s317_build_pilot5d").build_release(out, ids=batch.IDS, verbose=True)
            print(f"wrote {out}", flush=True)
            return 0
        module = script("s318_pilot5d_gates" if step == "gates" else "s316_exam_packets_5d")
        module.DEFAULT_DIR, module.RESULTS = OUT, RESULTS
        sys.argv = [sys.argv[0], *rest]
        if step == "gates":
            original = chk.values_report
            chk.values_report = values_report(original)
            try:
                return module.main()
            finally:
                chk.values_report = original
        return module.main()


if __name__ == "__main__":
    sys.exit(main())
