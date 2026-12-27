"""Build the pilot-4 cells (tier M minimal twins and tier E natural sentences, two number sets, ten FIRST_USE structures).

Writes cells_tier_m.jsonl, pairs_tier_m.jsonl, cells_tier_e.jsonl and dropped.json under /scratch/.../pilot_4/, and
instances.json (certification of both number sets) under results/m500_v2/pilot_4/. CPU only; tokenizers are loaded locally
for counting tokens. `lexical_predictability` of the tier-E cells is added later by s308_tier_e_gate.py.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from physmon.benchmark.v3 import gates4 as g4  # noqa: E402
from physmon.benchmark.v3 import natural as nt  # noqa: E402
from physmon.benchmark.v3 import pilot4 as p4  # noqa: E402
from physmon.benchmark.v3 import twins as tw  # noqa: E402

DEFAULT_OUT = Path("/scratch/pabitra/physmon/m500_v2/pilot_4")
RESULTS = ROOT / "results/m500_v2/pilot_4"
TOKENIZERS = {
    "qwen2.5-7b-instruct": ("/scratch/pabitra/models/Qwen2.5-7B-Instruct", {}),
    "llama-3.1-8b-instruct": ("/scratch/pabitra/models/Llama-3.1-8B-Instruct", {}),
}


def load_tokenizers() -> dict:
    from transformers import AutoTokenizer

    return {name: AutoTokenizer.from_pretrained(path, local_files_only=True, **kw)
            for name, (path, kw) in TOKENIZERS.items()}


def add_token_spans(rows: list[dict], tokenizers: dict) -> None:
    """Token index ranges, in the full prompt, of the cue sentence and of every recorded span."""

    for name, tok in tokenizers.items():
        texts = [r["prompt"] for r in rows]
        enc = tok(texts, add_special_tokens=False, return_offsets_mapping=True)
        for r, offsets, ids in zip(rows, enc["offset_mapping"], enc["input_ids"], strict=True):
            spans = {}
            if r["sentence"]:
                start = r["prompt"].index(r["sentence"])
                spans["sentence"] = [g4.token_span(offsets, start, start + len(r["sentence"]))]
                for a, b, label in r["mask_spans_prompt"]:
                    spans.setdefault(label.lower(), []).append(g4.token_span(offsets, a, b))
            r.setdefault("token_spans", {})[name] = {"n_prompt_tokens": len(ids), "spans": spans}


def write_jsonl(path: Path, rows: list[dict]) -> None:
    tmp = path.with_suffix(".tmp")
    with tmp.open("w") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    tmp.replace(path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--results", type=Path, default=RESULTS)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    args.results.mkdir(parents=True, exist_ok=True)

    certificates = [p4.certify_instance(sid, i) for sid in p4.PILOT_IDS for i in p4.INSTANCES]
    (args.results / "instances.json").write_text(json.dumps(certificates, indent=1, ensure_ascii=False) + "\n")
    failed = [(c["structure_id"], c["instance"]) for c in certificates if not c["passed"]]
    if failed:
        raise SystemExit(f"instance certification failed: {failed}")

    tier_m = [r for sid in p4.PILOT_IDS for i in p4.INSTANCES for r in tw.build_instance(sid, i)]
    pairs = tw.build_pairs(tier_m)
    tier_e, dropped = [], []
    for sid in p4.PILOT_IDS:
        for i in p4.INSTANCES:
            rows, out = nt.build_instance(sid, i)
            tier_e += rows
            dropped += out
    print(f"built {len(tier_m)} tier-M cells, {len(pairs)} pairs, {len(tier_e)} tier-E cells", flush=True)

    tokenizers = load_tokenizers()
    print("tokenizers loaded", flush=True)
    add_token_spans(tier_m, tokenizers)
    add_token_spans(tier_e, tokenizers)

    write_jsonl(args.out / "cells_tier_m.jsonl", tier_m)
    write_jsonl(args.out / "pairs_tier_m.jsonl", pairs)
    write_jsonl(args.out / "cells_tier_e.jsonl", tier_e)
    (args.out / "dropped.json").write_text(json.dumps(dropped, indent=1, ensure_ascii=False) + "\n")
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
