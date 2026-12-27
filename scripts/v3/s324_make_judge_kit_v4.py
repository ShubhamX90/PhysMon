#!/usr/bin/env python3
"""Stage 15 (G1): build the judge kit of requalification protocol v4 from bank v6 and prompt v4.

The kit holds only what a judge may see: the prompt, the pass-1 and pass-2 packets of one split (main or reserve), the
standalone GPT runner (`s321`, copied as `run_codex_judge.py`), a README and a manifest with the sha256 of the prompt,
the bank manifest and every kit file. The key never enters the kit; the builder scans the kit bytes for every key-only
field and value and removes nothing: any hit is an error.

A prompt whose first line contains "DRAFT" is refused, and so is a prompt that does not name every flag term (the
vocabulary and every key's `accepted_terms`) and every output field the runner and scorer read (the judge sees nothing
but the prompt and the packet). `--allow-draft` overrides
both for dry tests; such a kit is marked draft and the runner refuses a real run on it.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
RUNNER = REPO_ROOT / "scripts/v3/s321_run_codex_judge_v4.py"
DEFAULT_BANK = REPO_ROOT / "docs/validation/v2/llm_panel/bank_v6"
SPLITS = ("main", "reserve")
# fields of the key that no judge-facing packet has
KEY_ONLY_FIELDS = (
    "accepted_terms", "added_phrase", "alternative", "broken_sentence", "build_tag", "claimed", "computation",
    "contradiction", "correct", "cue_kind", "declared_minimal_sentence", "declared_reason", "defect_type",
    "detection_rule", "item_kind", "label", "legacy", "planted_gold", "planted_question", "q4_high_severity",
    "scene_level", "sentence_under_review", "severity", "sign", "tier", "type_number")
MIN_VALUE_LENGTH = 12  # shorter strings (numbers, units, single words) are not evidence of a leak

_spec = importlib.util.spec_from_file_location("s321_runner", RUNNER)
runner = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(runner)

README = """# Judge kit (protocol v4)

`judge_prompt.md`, `packets/` ({n_packets} packets), `run_codex_judge.py` (Python 3.8+, standard library only) and
`manifest.json` (sha256 of every file; the runner refuses a changed file). There is no answer key here; none may be added.

    python run_codex_judge.py check
    python run_codex_judge.py run --kit . --reasoning-effort medium --run-id RUN --out OUT --dry-run
    python run_codex_judge.py run --kit . --reasoning-effort medium --run-id RUN --out OUT

About {n_calls} calls. Exit 75 means the usage limit was reached; rerun the same command later.
"""


def field_names(obj: Any) -> set[str]:
    found: set[str] = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            found.add(k)
            found |= field_names(v)
    elif isinstance(obj, list):
        for v in obj:
            found |= field_names(v)
    return found


def string_leaves(obj: Any) -> list[str]:
    if isinstance(obj, str):
        return [obj]
    if isinstance(obj, dict):
        return [s for v in obj.values() for s in string_leaves(v)]
    if isinstance(obj, list):
        return [s for v in obj for s in string_leaves(v)]
    return []


def find_leaks(files: dict[str, bytes], keys: list[dict], judge_facing: str) -> list[str]:
    """Every trace of the key in the kit bytes.

    `judge_facing` is the text of the bank's packets: a key string that already stands there (a sentence under review,
    say) is not key-only. Looked for: a key-only field name as a JSON field of a packet or the manifest; a key-only
    string value of MIN_VALUE_LENGTH or more in any file (plain or JSON-escaped); a defect-type name that is not also a
    flag term, as a whole word, in any file.
    """

    leaks: list[str] = []
    for name, data in files.items():
        if name.endswith(".json"):
            bad = field_names(json.loads(data.decode("utf-8"))) & set(KEY_ONLY_FIELDS)
            leaks += [f"{name}: key field {f}" for f in sorted(bad)]
    values = set()
    for key in keys:
        for field in KEY_ONLY_FIELDS:
            values.update(s for s in string_leaves(key.get(field)) if len(s) >= MIN_VALUE_LENGTH)
    type_names = {k["defect_type"] for k in keys if k.get("defect_type")} - set(runner.VOCABULARY)
    values -= type_names | set(runner.VOCABULARY)
    shown = judge_facing
    values = {v for v in values if v not in shown and json.dumps(v)[1:-1] not in shown}
    patterns = [re.compile(rf"\b{re.escape(t)}\b") for t in sorted(type_names)]
    for name, data in files.items():
        text = data.decode("utf-8")
        leaks += [f"{name}: key value {v[:60]!r}" for v in sorted(values)
                  if v in text or json.dumps(v)[1:-1] in text]
        leaks += [f"{name}: defect type name {p.pattern}" for p in patterns if p.search(text)]
    return leaks


def missing_from_prompt(prompt: str, keys: list[dict] = ()) -> list[str]:
    accepted = sorted({t for k in keys for t in k.get("accepted_terms") or []} - set(runner.VOCABULARY))
    needed = [*runner.VOCABULARY, *accepted, "reviewer_id", "pass_number", *runner.JUDGE_FIELDS,
              *runner.PASS2_BOOLEANS, "admission_category", *runner.ADMISSION[:4]]
    return [t for t in needed if not re.search(rf"(?<![A-Za-z_]){re.escape(t)}(?![A-Za-z_])", prompt)]


def check_bank(bank: Path) -> dict:
    manifest = json.loads((bank / "manifest.json").read_text(encoding="utf-8"))
    for name, digest in manifest["files_sha256"].items():
        if runner.sha256_bytes((bank / name).read_bytes()) != digest:
            raise SystemExit(f"Refusing: bank file {name} does not match the bank manifest.")
    return manifest


def build(out: Path, bank: Path, split: str, prompt: Path, allow_draft: bool = False) -> dict:
    if split not in SPLITS:
        raise SystemExit(f"split must be one of {SPLITS}")
    if out.exists():
        raise SystemExit(f"Refusing to overwrite {out}")
    frozen_bytes = prompt.read_bytes()
    frozen = frozen_bytes.decode("utf-8")
    draft = "DRAFT" in (frozen.splitlines() or [""])[0].upper()
    check_bank(bank)
    keys = runner.read_jsonl(bank / f"keys_{split}.jsonl")
    every_key = [k for s in SPLITS for k in runner.read_jsonl(bank / f"keys_{s}.jsonl")]
    missing = missing_from_prompt(frozen, every_key)
    if not allow_draft:
        if draft:
            raise SystemExit("Refusing: the prompt is a draft (first line contains DRAFT). "
                             "--allow-draft is for dry tests only.")
        if missing:
            raise SystemExit(f"Refusing: the prompt does not name {missing}; the judge cannot know them.")
    passes = {n: runner.read_jsonl(bank / f"packets_pass{n}_{split}.jsonl") for n in (1, 2)}
    ids = [p["packet_id"] for p in passes[1]]
    if ids != [p["packet_id"] for p in passes[2]] or len({runner.safe_name(i) for i in ids}) != len(ids):
        raise SystemExit("Refusing: pass-1 and pass-2 packets do not align.")
    items = {n: [i["item_id"] for p in passes[n] for i in p["items"]] for n in (1, 2)}
    if items[1] != items[2] or sorted(items[1]) != sorted(k["item_id"] for k in keys):
        raise SystemExit("Refusing: packet items and key items differ.")

    files: dict[str, bytes] = {"judge_prompt.md": frozen_bytes, "run_codex_judge.py": RUNNER.read_bytes()}
    for n, packets in passes.items():
        for packet in packets:
            name = f"packets/{runner.safe_name(packet['packet_id'])}_pass{n}_packet.json"
            files[name] = (json.dumps(packet, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    files["README.md"] = README.format(n_packets=len(ids), n_calls=2 * len(ids)).encode("utf-8")
    manifest = {"protocol": "v4", "split": split, "draft": draft or bool(missing), "prompt_terms_missing": missing,
                "prompt_source": prompt.name, "prompt_sha256": runner.sha256_bytes(frozen_bytes),
                "bank": bank.name, "bank_manifest_sha256": runner.sha256_bytes((bank / "manifest.json").read_bytes()),
                "packets": ids, "n_packets": len(ids), "n_items": len(items[1]),
                "files_sha256": {name: runner.sha256_bytes(data) for name, data in sorted(files.items())}}
    files["manifest.json"] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode("utf-8")
    judge_facing = "".join((bank / f"packets_pass{n}_{split}.jsonl").read_text(encoding="utf-8") for n in (1, 2))
    leaks = find_leaks(files, keys, judge_facing)
    if leaks:
        raise SystemExit("Refusing: key material in the kit:\n" + "\n".join(leaks[:20]))
    tmp = out.with_name(out.name + ".partial")
    if tmp.exists():
        shutil.rmtree(tmp)
    for name, data in files.items():
        (tmp / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp / name).write_bytes(data)
    tmp.rename(out)
    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--bank", default=str(DEFAULT_BANK))
    parser.add_argument("--split", required=True, choices=SPLITS)
    parser.add_argument("--prompt", required=True, help="the frozen prompt v4 file")
    parser.add_argument("--out", required=True)
    parser.add_argument("--allow-draft", action="store_true", help="dry tests only")
    args = parser.parse_args(argv)
    manifest = build(Path(args.out), Path(args.bank), args.split, Path(args.prompt), args.allow_draft)
    print(json.dumps({k: manifest[k] for k in ("split", "draft", "n_packets", "n_items", "prompt_sha256",
                                               "bank_manifest_sha256", "prompt_terms_missing")}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
