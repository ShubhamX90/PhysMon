"""Build the pilot-5b release (tiers M and E, ten FIRST_USE structures, two number sets). CPU only; tokenizers only.

Writes the release described in `physmon.benchmark.v3.release` and reads it back: the loaded cells must equal the built ones.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from physmon.benchmark.v3 import release as rl  # noqa: E402
from physmon.benchmark.v3 import superset as sp  # noqa: E402
from physmon.benchmark.v3 import superset_checks as chk  # noqa: E402
from physmon.benchmark.v3 import superset_schema as sch  # noqa: E402
from physmon.benchmark.v3 import superset_spec as ss  # noqa: E402

DEFAULT_OUT = Path("/scratch/pabitra/physmon/m500_v2/pilot_5b")


def build_release(out: Path, ids: tuple[str, ...] = sp.PILOT_IDS, verbose: bool = False) -> dict:
    toks = sp.load_tokenizers()
    built = sp.build_all(toks, ids=ids, verbose=verbose)
    rows = built["rows"]
    print(f"built {len(rows)} cells, {len(built['pairs'])} pairs", flush=True)
    sp.add_token_spans(rows, toks)
    sp.add_first_diff(rows, toks)
    chk.compute_predictability(rows)
    meta = {"system_prompt": sp.SYSTEM_PROMPT, "answer_formats": sp.FORMATS, "primary_format": sp.PRIMARY_FORMAT,
            "format_rule": "replace the last line of the prompt; drop ' <unit>' when the gold unit is '1'",
            "models": sp.MODELS, "chat_templates": "the official template of each model, unmodified",
            "clause_triples_FIRST_USE": built["triples"], "clause_triples_per_pool": built["clause_triples_per_pool"],
            "lead_prefixes": ss.LEAD_PREFIXES, "clause_predicates": ss.CLAUSE_PREDICATES,
            "destination_patterns": ss.DEST_PATTERNS, "body_templates": ss.BODY_TEMPLATES,
            "natural_templates": ss.NATURAL_TEMPLATES, "mover_templates": ss.MOVER_TEMPLATES}
    rl.write(out, rows, built["pairs"], built["contexts"], built["certificates"], built["dropped"], meta, sch.schema())
    loaded = {r["cell_id"]: r for r in rl.load(out)["rows"]}
    different = [r["cell_id"] for r in rows if rl.dumps(dict(sorted(r.items()))) != rl.dumps(dict(sorted(
        loaded[r["cell_id"]].items())))]
    if different or len(loaded) != len(rows):
        raise SystemExit(f"round trip failed for {len(different)} cells, e.g. {different[:3]}")
    print(f"round trip: {len(rows)}/{len(rows)} cells equal", flush=True)
    return built


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    build_release(args.out, verbose=True)
    print(f"wrote {args.out}", flush=True)


if __name__ == "__main__":
    main()
