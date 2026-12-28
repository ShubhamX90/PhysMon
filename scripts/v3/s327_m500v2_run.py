#!/usr/bin/env python3
"""m500_v2 paradigm-pilot runner (amendment A6): a work-queue run that sends exactly the build's templated input.

`s170_sampled_run.py` wraps every prompt in its own instruction, so it cannot be used here: the m500_v2 build fixes the whole
input (system prompt, official chat template, answer-format line) and its token spans are computed on that input. This
runner keeps s170's queue layout, seeds, self-tests and provenance by importing them.

* `plan`    (login node, or a CPU job: it loads both builds) reads the committed subsample, checks the builds' manifest
            hashes, renders and templates every prompt, runs A6 feasibility check 1, checks the seal, and writes
            `data/v2/runs/<run_id>/spec.json`, `shards/*.jsonl` (one row per job: hashes, gold, contract; no prompt text) and
            `prompts.jsonl.gz` (the templated texts, by sha256). `--dry-run` writes to scratch and can never be run.
* `work`    (GPU job) as s170: versions, spec, shard, prompt and model-file hashes, the token ids of every prompt, a short
            generation, then shards from the queue. A shard holds one answer format; each job is sampled k times with s170's
            request seeds.
* `collect` (login node) writes `results/m500_v2/paradigm_pilot/<run_id>/raw_records.jsonl.gz` and `run_summary.json`.
* `status`  as s170.
"""

from __future__ import annotations

import argparse
import contextlib
import gzip
import hashlib
import importlib
import importlib.util
import io
import json
import os
import pkgutil
import random
import socket
import sys
import time
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "src"))

from physmon.benchmark import reasoning_contract_v2 as rc2  # noqa: E402
from physmon.benchmark.v3 import scoring as sc  # noqa: E402
from physmon.governance.v2_contract import missing_record_fields  # noqa: E402
from physmon.models import generation as gen  # noqa: E402
from physmon.runtime.workqueue import WorkQueue, sha256_file  # noqa: E402
from physmon.scoring import grading_views as gv  # noqa: E402
from physmon.scoring.v2_scorer import ParsedOutput, normalise_unit  # noqa: E402
from physmon.utils.paths import expand_model_path, physmon_scratch_path  # noqa: E402


def _load_s170() -> Any:
    spec = importlib.util.spec_from_file_location("s170_sampled_run", REPO_ROOT / "scripts/v2/s170_sampled_run.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


s170 = _load_s170()

RUNNER = "scripts/v3/s327_m500v2_run.py"
RECORD_CONTRACT = "m500v2-run-1"
RESULTS_DIR = "results/m500_v2/paradigm_pilot"
SUBSAMPLE = "results/m500_v2/paradigm_pilot/subsample.json"
DEFAULT_BUILDS = ("/scratch/pabitra/physmon/m500_v2/pilot_5d", "/scratch/pabitra/physmon/m500_v2/batch_01")
DRY_RUNS_DIR = "/scratch/pabitra/physmon/m500_v2/dryrun_runs"
PROMPTS_FILE = "prompts.jsonl.gz"
PARSE_THRESHOLD = 0.95  # A6 feasibility check 2
# readout -> key of its prompt in a full row
PROMPT_KEY = {"final": "prompt", "q_state": "prompt_q_state", "q_same": "prompt_q_same", "q_diff": "prompt_q_diff",
              "q_d2": "prompt_q_d2"}
DIRECT_READOUTS = tuple(PROMPT_KEY)
REASON_READOUTS = ("final", "q_state")


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def ids_sha256(ids: list[int]) -> str:
    return sha256_text(",".join(map(str, ids)))


def readouts_for(fmt: str) -> tuple[str, ...]:
    return REASON_READOUTS if fmt.startswith("reason") else DIRECT_READOUTS


# --- prompts ------------------------------------------------------------------------------------------------------------------

def format_line(answer_formats: dict[str, str], fmt: str, gold_unit: str) -> str:
    line = answer_formats[fmt]
    return line.replace(" <unit>", "") if gold_unit == "1" else line


def with_format(prompt: str, answer_formats: dict[str, str], fmt: str, gold_unit: str, primary: str = "direct_w0") -> str:
    """The build's format rule: replace the last line of the prompt. The line replaced must be the build's primary one."""

    stem, sep, last = prompt.rpartition("\n")
    if not sep or last != format_line(answer_formats, primary, gold_unit):
        raise ValueError(f"the prompt does not end with the {primary} format line: {last!r}")
    return stem + sep + format_line(answer_formats, fmt, gold_unit)


def readout_of(row: dict[str, Any], label: str) -> dict[str, Any] | None:
    """(prompt, gold, unit, contract) of one readout of a full row; None where the row has no such question."""

    if label == "final":
        return {"prompt": row["prompt"], "gold_value": row["gold_value"], "gold_unit": row["gold_unit"],
                "contract": row["scoring"]}
    query = row.get(label)
    if query is None or PROMPT_KEY[label] not in row:
        return None
    return {"prompt": row[PROMPT_KEY[label]], "gold_value": query["gold_value"], "gold_unit": query["gold_unit"],
            "contract": query["scoring"]}


def job_rows(rows: list[dict[str, Any]], formats: list[str], answer_formats: dict[str, str], tok: Any) \
        -> tuple[list[dict[str, Any]], dict[str, str], list[str]]:
    """(job rows, templated texts by sha256, ids of the jobs whose two tokenization routes differ)."""

    from physmon.benchmark import seal

    jobs: list[dict[str, Any]] = []
    texts: dict[str, str] = {}
    mismatched: list[str] = []
    seen: set[str] = set()
    bos = getattr(tok.tok, "bos_token_id", None)
    for row in sorted(rows, key=lambda r: r["cell_id"]):
        for fmt in formats:
            for label in readouts_for(fmt):
                readout = readout_of(row, label)
                if readout is None:
                    continue
                job_id = f"{row['cell_id']}|{label}|{fmt}"
                if job_id in seen:
                    raise ValueError(f"duplicate job id {job_id}")
                seen.add(job_id)
                user = with_format(readout["prompt"], answer_formats, fmt, readout["gold_unit"])
                text = tok.templated(user)
                ids = list(tok.ids(text))
                if ids != chat_ids(tok, user) or (bos is not None and ids[:2] == [bos, bos]):
                    mismatched.append(job_id)
                sha = sha256_text(text)
                texts[sha] = text
                jobs.append({
                    "job_id": job_id, "structure_id": seal.norm(row["structure_id"]), "instance": row["instance"],
                    "cell_id": row["cell_id"], "kind": row["kind"], "readout": label, "format": fmt,
                    "prompt_sha256": sha, "prompt_ids_sha256": ids_sha256(ids), "n_prompt_tokens": len(ids),
                    "gold_value": readout["gold_value"], "gold_unit": readout["gold_unit"], "contract": readout["contract"],
                    "tolerance": {"rel": readout["contract"]["rel_tol"], "abs": readout["contract"]["abs_tol"]},
                    "design": {k: row.get(k) for k in ("tier", "value_index", "position", "scene_level", "scene_order")},
                    "role": row.get("role")})
    return jobs, texts, mismatched


def chat_ids(tok: Any, user: str) -> list[int]:
    """The ids of `apply_chat_template(tokenize=True)` with the build's system prompt and template arguments."""

    from physmon.benchmark.v3 import superset as sp

    out = tok.tok.apply_chat_template([{"role": "system", "content": sp.SYSTEM_PROMPT}, {"role": "user", "content": user}],
                                      tokenize=True, add_generation_prompt=True, **tok.kwargs)
    ids = out if isinstance(out, list) else out["input_ids"]
    return list(ids[0] if ids and isinstance(ids[0], list) else ids)


def make_tokenizer(model_dir: Path, meta: dict[str, Any]) -> Any:
    """The build's `superset.Tok` of this model (matched by the model directory's name)."""

    from physmon.benchmark.v3 import superset as sp

    names = [n for n, info in sp.MODELS.items() if Path(info["path"]).name == model_dir.name]
    if len(names) != 1:
        raise SystemExit(f"Refusing: no build tokenizer for model directory {model_dir.name}")
    tok = sp.Tok(names[0])
    if meta["system_prompt"] != sp.SYSTEM_PROMPT or meta["models"][tok.name]["template_kwargs"] != tok.kwargs:
        raise SystemExit("Refusing: the build's system prompt or template arguments differ from the code's")
    for name in ("tokenizer.json", "tokenizer_config.json"):
        if sha256_file(Path(sp.MODELS[tok.name]["path"]) / name) != sha256_file(model_dir / name):
            raise SystemExit(f"Refusing: {name} of the model differs from the tokenizer the build used")
    return tok


# --- builds -------------------------------------------------------------------------------------------------------------------

def verify_builds(subsample: dict[str, Any], builds: list[Path]) -> dict[str, str]:
    """The manifest sha256 per build, after refusing on any difference from the subsample's record."""

    recorded = {str(Path(k).resolve()): v for k, v in subsample["builds"].items()}
    given = {str(b.resolve()): sha256_file(b / "manifest.json") for b in builds}
    if set(recorded) != set(given):
        raise SystemExit(f"Refusing: builds {sorted(given)} are not the builds of the subsample {sorted(recorded)}")
    changed = sorted(b for b in given if given[b] != recorded[b])
    if changed:
        raise SystemExit(f"Refusing: the manifest of {changed} differs from the one the subsample was drawn from")
    return {str(b): given[str(b.resolve())] for b in builds}


@contextlib.contextmanager
def bundle_of(build: Path):
    """Register the structure tables of a build (ten pilot structures, or the scale-up batch that holds its ids)."""

    from physmon.benchmark import seal
    from physmon.benchmark.v3 import batch_build, batch_specs, p5d

    with gzip.open(build / "cells.jsonl.gz", "rt", encoding="utf-8") as handle:
        sids = {seal.norm(json.loads(line)["s"]) for line in handle}
    if sids <= set(p5d.PILOT_IDS):
        yield
        return
    for info in pkgutil.iter_modules(batch_specs.__path__):
        module = importlib.import_module(f"{batch_specs.__name__}.{info.name}")
        if not info.ispkg and sids <= set(getattr(module, "IDS", ())):
            with batch_build.registered(info.name):
                yield
            return
    raise SystemExit(f"Refusing: no structure tables for {build}")


def load_build(build: Path, wanted: set[str]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """(the full rows of `wanted`, the build meta); the release loader verifies file and prompt hashes."""

    from physmon.benchmark.v3 import p5d_release

    with bundle_of(build):
        release = p5d_release.load(build, sidecars=False)
    return [r for r in release["rows"] if r["cell_id"] in wanted], release["meta"]


def sidecar(build: Path, name: str, wanted: set[str]) -> dict[str, dict]:
    out = {}
    with gzip.open(build / name, "rt", encoding="utf-8") as handle:
        for line in handle:
            entry = json.loads(line)
            if entry["id"] in wanted:
                out[entry.pop("id")] = entry
    return out


def check_spans(rows: list[dict[str, Any]], offsets: dict[str, dict], spans: dict[str, dict], tok: Any,
                answer_formats: dict[str, str], formats: list[str]) -> tuple[int, int, list[str]]:
    """A6 check 1 on stored spans: (readouts checked, slots checked, problems).

    For every readout of every row: the stored slot characters are the declared slot text; the stored token span is the
    tight cover of those characters on the templated input; the stored token counts match, per answer format too."""

    n_readouts = n_slots = 0
    problems: list[str] = []
    head = len(tok.head)
    for row in rows:
        cid = row["cell_id"]
        for label in PROMPT_KEY:
            readout = readout_of(row, label)
            if readout is None:
                continue
            n_readouts += 1
            prompt, stored = readout["prompt"], spans[cid][label]
            text = tok.templated(prompt)
            enc = tok.tok(text, add_special_tokens=False, return_offsets_mapping=True)
            chars = enc["offset_mapping"]
            if stored["n_tokens"] != len(enc["input_ids"]):
                problems.append(f"{cid} {label}: n_tokens {stored['n_tokens']} != {len(enc['input_ids'])}")
                continue
            for fmt in formats:
                n = len(tok.ids(tok.templated(with_format(prompt, answer_formats, fmt, readout["gold_unit"]))))
                if stored["n_tokens_by_format"][fmt] != n:
                    problems.append(f"{cid} {label}: n_tokens[{fmt}] {stored['n_tokens_by_format'][fmt]} != {n}")
            declared = {k: row["sentence"][a:b] for k, (a, b) in row["slot_spans"].items()} if row["sentence"] else {}
            if set(declared) != set(offsets[cid][label]["slots"]) or set(declared) != set(stored["slots"]):
                problems.append(f"{cid} {label}: slot names differ")
                continue
            for name, want in declared.items():
                n_slots += 1
                start, end = offsets[cid][label]["slots"][name]
                a, b = stored["slots"][name]
                if prompt[start:end] != want:
                    problems.append(f"{cid} {label} {name}: offsets give {prompt[start:end]!r}, declared {want!r}")
                elif not (chars[a][0] <= start + head < chars[a][1] and chars[b - 1][0] < end + head <= chars[b - 1][1]):
                    problems.append(f"{cid} {label} {name}: tokens {a}:{b} give {text[chars[a][0]:chars[b - 1][1]]!r}, "
                                    f"declared {want!r}")
    return n_readouts, n_slots, problems


# --- plan ---------------------------------------------------------------------------------------------------------------------

def shard_jobs(jobs: list[dict[str, Any]], formats: list[str], size: int) -> dict[str, list[dict[str, Any]]]:
    """Shards of at most `size` jobs, one answer format each (the token budget is a property of the generation call)."""

    shards: dict[str, list[dict[str, Any]]] = {}
    for fmt in formats:
        mine = sorted((j for j in jobs if j["format"] == fmt),
                      key=lambda j: (j["structure_id"], j["instance"], j["cell_id"], j["readout"]))
        for i in range(0, len(mine), size):
            shards[f"shard_{len(shards):04d}"] = mine[i:i + size]
    return shards


def write_gz_lines(path: Path, records: list[str]) -> None:
    buffer = io.BytesIO()
    with gzip.GzipFile(fileobj=buffer, mode="wb", mtime=0) as handle:
        for line in records:
            handle.write((line + "\n").encode("utf-8"))
    path.write_bytes(buffer.getvalue())


def cmd_plan(args: argparse.Namespace) -> int:
    from physmon.benchmark import seal

    runs_dir = args.runs_dir or (DRY_RUNS_DIR if args.dry_run else s170.RUNS_DIR)
    run_dir = s170.resolve(runs_dir) / args.run_id
    if args.dry_run and run_dir.resolve().is_relative_to((REPO_ROOT / "data").resolve()):
        print("Refusing: a dry-run plan is never written under data/.", file=sys.stderr)
        return 2
    if run_dir.exists() and any(run_dir.iterdir()):
        print(f"Refusing to overwrite an existing run: {run_dir}", file=sys.stderr)
        return 2
    formats = list(args.formats)
    budgets = {f: args.max_new_tokens_reason if f.startswith("reason") else args.max_new_tokens_direct for f in formats}
    registry = yaml.safe_load((REPO_ROOT / s170.REGISTRY).read_text(encoding="utf-8"))["models"][args.model_key]
    manifest = s170.model_manifest(args.model_key, args.manifest)
    model_dir = Path(args.model_path or expand_model_path(registry["path"]))
    family = registry.get("family", "")
    if registry["name"].startswith("Qwen/Qwen3"):
        print("Refusing: Qwen3 is not in this pilot (A6); its thinking switch is not handled here.", file=sys.stderr)
        return 2
    sampling = gen.sampling_from_generation_config(model_dir, thinking=None, family=family)
    subsample_path = s170.resolve(args.subsample)
    subsample = json.loads(subsample_path.read_text(encoding="utf-8"))
    builds = [Path(b) for b in args.builds]
    build_shas = verify_builds(subsample, builds)
    wanted = set(subsample["ids"])

    rows: list[dict[str, Any]] = []
    per_build: list[tuple[Path, list[dict[str, Any]]]] = []
    answer_formats: dict[str, str] | None = None
    tok = None
    for build in builds:
        mine, meta = load_build(build, wanted)
        if answer_formats is not None and meta["answer_formats"] != answer_formats:
            raise SystemExit("Refusing: the builds use different answer formats")
        answer_formats = meta["answer_formats"]
        tok = tok or make_tokenizer(model_dir, meta)
        rows.extend(mine)
        per_build.append((build, mine))
    found = [r["cell_id"] for r in rows]
    if len(found) != len(set(found)) or set(found) != wanted:
        raise SystemExit(f"Refusing: {len(wanted - set(found))} subsample cells are missing or duplicated in the builds")

    jobs, texts, mismatched = job_rows(rows, formats, answer_formats, tok)
    shards = shard_jobs(jobs, formats, args.shard_size)
    longest = {f: max((j["n_prompt_tokens"] for j in jobs if j["format"] == f), default=0) for f in formats}
    for fmt in formats:
        if args.backend == "vllm" and longest[fmt] + budgets[fmt] > args.max_model_len:
            print(f"Refusing: {fmt}: longest prompt ({longest[fmt]}) + max_new_tokens ({budgets[fmt]}) exceeds "
                  f"max_model_len ({args.max_model_len}).", file=sys.stderr)
            return 2

    sampled = set(random.Random(args.span_seed).sample(sorted(wanted), min(args.span_sample, len(wanted))))
    n_readouts = n_slots = 0
    problems: list[str] = []
    for build, mine in per_build:
        here = [r for r in mine if r["cell_id"] in sampled]
        if not here:
            continue
        ids = {r["cell_id"] for r in here}
        a, b, c = check_spans(here, sidecar(build, "offsets.jsonl.gz", ids),
                              sidecar(build, f"token_spans.{tok.name}.jsonl.gz", ids), tok, answer_formats,
                              ["direct_w0", "reason_w0"])
        n_readouts, n_slots, problems = n_readouts + a, n_slots + b, problems + c
    feasibility = {
        "a6_check_1": "pass" if not (mismatched or problems) else "FAIL",
        "n_prompts_compared_with_apply_chat_template": len(jobs), "n_tokenization_mismatches": len(mismatched),
        "mismatched_first": mismatched[:5], "span_sample_cells": len(sampled), "span_seed": args.span_seed,
        "span_readouts_checked": n_readouts, "span_slots_checked": n_slots, "n_span_problems": len(problems),
        "span_problems_first": problems[:10]}
    print(json.dumps({"feasibility_check_1": feasibility}, indent=2), flush=True)
    if feasibility["a6_check_1"] != "pass" and not args.dry_run:
        print("Refusing: A6 feasibility check 1 failed.", file=sys.stderr)
        return 2

    dataset_dir = " ".join(str(b) for b in builds)
    sealed = seal.check_spec({"dataset_dir": dataset_dir}, jobs)
    if sealed:
        print(f"Refusing: {sealed}", file=sys.stderr)
        return 2
    try:
        versions, prefix = s170.env_versions(args.env), str(s170.env_prefix(args.env))
    except SystemExit as exc:
        if not args.dry_run:
            raise
        versions, prefix = {}, f"MISSING: {exc}"
    if args.backend == "vllm" and not versions.get("vllm") and not args.dry_run:
        print(f"Refusing: backend vllm but environment {args.env} has no vllm", file=sys.stderr)
        return 2

    (run_dir / "shards").mkdir(parents=True)
    shard_hashes = {}
    for name, shard in shards.items():
        path = run_dir / "shards" / f"{name}.jsonl"
        path.write_text("".join(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n" for r in shard), encoding="utf-8")
        shard_hashes[name] = sha256_file(path)
    write_gz_lines(run_dir / PROMPTS_FILE, [json.dumps({"sha256": k, "text": texts[k]}, ensure_ascii=False)
                                            for k in (j["prompt_sha256"] for j in jobs) if k in texts])
    counts: dict[str, int] = {}
    for j in jobs:
        key = f"{j['format']}|{j['readout']}"
        counts[key] = counts.get(key, 0) + 1
    # no "thinking" key and no "prompt" row field: s170, run on this spec by mistake, stops before it can generate
    spec = {
        "run_id": args.run_id, "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "purpose": args.purpose,
        "data_role": args.data_role, "phase_id": args.phase_id, "runner": RUNNER, "record_contract": RECORD_CONTRACT,
        "dry_run": args.dry_run, "source": "m500_v2_builds", "dataset_dir": dataset_dir, "builds": build_shas,
        "subsample": str(args.subsample), "dataset_files_sha256": {subsample_path.name: sha256_file(subsample_path)},
        "prompts_file_sha256": sha256_file(run_dir / PROMPTS_FILE), "answer_formats": answer_formats, "formats": formats,
        "max_new_tokens": budgets, "max_model_len": args.max_model_len, "max_prompt_tokens": max(longest.values()),
        "max_prompt_tokens_by_format": longest, "n_cells": len(rows), "n_jobs": len(jobs), "n_samples": args.k,
        "sample_offset": 0, "n_pairs": len(jobs) * args.k, "jobs_by_format_readout": counts, "seed_base": args.seed,
        "model_key": args.model_key, "model_name": registry["name"], "model_path": registry["path"],
        "model_revision": manifest.get("revision"), "tokenizer_name": tok.name,
        "model_files": {f["path"]: {"sha256": f["sha256"], "size": f["size"]} for f in manifest["files"]},
        "backend": args.backend, "env": args.env, "env_prefix": prefix, "env_expected": versions,
        "sampling": sampling.as_dict(), "batch_size": args.batch_size, "dtype": args.dtype,
        "scoring_contract_version": sc.CONTRACT_VERSION, "parser_spec": sc.PARSER_SPEC, "feasibility": feasibility,
        "shards": shard_hashes, "shard_size": args.shard_size, "est_shard_s": args.est_shard_s,
    }
    (run_dir / "spec.json").write_text(json.dumps(spec, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"run_dir": str(run_dir), "n_cells": len(rows), "n_jobs": len(jobs), "n_pairs": spec["n_pairs"],
                      "n_shards": len(shards), "jobs_by_format_readout": counts, "max_prompt_tokens_by_format": longest,
                      "spec_sha256": sha256_file(run_dir / "spec.json"), "sampling": spec["sampling"],
                      "env_expected": versions}, indent=2))
    return 0


# --- parse and grade ----------------------------------------------------------------------------------------------------------

def assess(text: str, *, hit_token_limit: bool) -> tuple[str, ParsedOutput, int]:
    """(completion status, parsed answer, number of `Answer:` lines) with s170's statuses and the m500_v2 answer line.

    COMPLETE needs the last non-empty line to be `Answer: <number> [<unit>]` and no `Answer:` line that disagrees."""

    lines = [line for line in text.strip().splitlines() if line.strip()]
    if not lines:
        status = "BUDGET_EXHAUSTED" if hit_token_limit else "EMPTY"
        return status, ParsedOutput(status), 0
    matches = [sc._ANSWER.match(line) for line in lines]
    found = [m for m in matches if m]
    answers = {(m.group("value"), normalise_unit((m.group("unit") or "").strip())) for m in found}
    if len(answers) > 1:
        return "MULTIPLE_CANDIDATES", ParsedOutput("MULTIPLE_CANDIDATES"), len(found)
    if not matches[-1]:
        status = "BUDGET_EXHAUSTED" if hit_token_limit else "UNPARSEABLE"
        return status, ParsedOutput(status), len(found)
    value, unit = next(iter(answers))
    return "COMPLETE", ParsedOutput("PARSED", float(value), unit, value), len(found)


def recover(text: str) -> ParsedOutput | None:
    """Diagnostic only: the last line read after Markdown/LaTeX markup and a closing period are removed."""

    lines = [line for line in rc2.normalise_markup(text).strip().splitlines() if line.strip()]
    match = sc._ANSWER.match(lines[-1].strip().rstrip(".")) if lines else None
    if not match:
        return None
    unit = normalise_unit((match.group("unit") or "").strip())
    return ParsedOutput("PARSED", float(match.group("value")), unit, match.group("value"))


def grade(text: str, contract: dict[str, Any], *, hit_token_limit: bool) -> dict[str, Any]:
    """Status, parsed line and the correct flag under the row's contract (None, never False, when there is no answer)."""

    text = text.replace("\u00b5", "\u03bc")  # the micro sign and the Greek mu are one unit symbol
    status, parsed, n_lines = assess(text, hit_token_limit=hit_token_limit)
    correct = sc.score(text, contract) if status == "COMPLETE" else None
    return {"completion_status": status, "parsed": parsed, "n_final_lines": n_lines, "correct": correct,
            "grade": status if correct is None else ("correct" if correct else "wrong")}


# --- work ---------------------------------------------------------------------------------------------------------------------

def read_lines(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def load_prompts(spec: dict[str, Any], run_dir: Path) -> dict[str, str]:
    path = run_dir / PROMPTS_FILE
    if sha256_file(path) != spec["prompts_file_sha256"]:
        raise ValueError(f"{PROMPTS_FILE} hash mismatch")
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        entries = [json.loads(line) for line in handle.read().split("\n") if line]
    for e in entries:
        if sha256_text(e["text"]) != e["sha256"]:
            raise ValueError(f"prompt {e['sha256'][:12]} does not reproduce its sha256")
    return {e["sha256"]: e["text"] for e in entries}


def prompt_ids(tokenizer: Any, row: dict[str, Any], prompts: dict[str, str]) -> list[int]:
    ids = list(tokenizer(prompts[row["prompt_sha256"]], add_special_tokens=False).input_ids)
    if ids_sha256(ids) != row["prompt_ids_sha256"]:
        raise ValueError(f"{row['job_id']}: the token ids differ from the plan's")
    return ids


def load_tokenizer(model_dir: Path) -> Any:
    import transformers

    return transformers.AutoTokenizer.from_pretrained(str(model_dir), local_files_only=True, trust_remote_code=False)


def make_record(pair: dict[str, Any], result: gen.GenResult, spec: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    if result.finish_reason not in ("stop", "length"):
        raise RuntimeError(f"abnormal finish_reason {result.finish_reason!r}")
    g = grade(result.text, pair["contract"], hit_token_limit=result.hit_limit)
    parsed, status = g["parsed"], g["completion_status"]
    gold_value, gold_unit = float(pair["gold_value"]), pair["gold_unit"]
    views = gv.grade_all(parsed, gold_value, gold_unit)
    recovered = recover(result.text) if status != "COMPLETE" else None
    fmt = pair["format"]
    record: dict[str, Any] = {name: None for name in (
        "structure_uuid", "template_cluster_id", "symbolic_program_hash", "cue_semantic_role", "cue_numeric_value",
        "unit_type", "numeric_proximity", "digit_overlap", "isolation_condition", "target_answer_ids", "target_span_start",
        "target_span_end", "gold_logprob_raw", "gold_logprob_per_token", "alternative_scores")}
    record.update({
        "run_id": spec["run_id"], "phase_id": spec["phase_id"], "exploratory_or_confirmatory": "exploratory",
        "data_role": spec["data_role"], "cue_type": pair["kind"], "cue_position": pair["design"].get("position"),
        "model_id": spec["model_name"], "model_commit": spec["model_revision"], "tokenizer_commit": ctx["tokenizer_sha256"],
        "chat_template": ctx["chat_template_sha256"], "answer_wrapper_id": f"m500_v2:{fmt}",
        "generated_answer_raw": result.text,
        "parsed_answer": ({"value": parsed.value, "unit": parsed.unit, "value_text": parsed.value_text}
                          if status == "COMPLETE" else None),
        "parse_status": status, "completion_status": status, "correctness": g["grade"], "correct": g["correct"],
        "correctness_rule": f"row contract {pair['contract']['contract_version']}",
        "grade_declared": views["declared"], "grade_convertible": views["convertible"], "grade_rel1pct": views["rel1pct"],
        "value_in_gold_unit": views["value_in_gold_unit"],
        "recovered_value": recovered.value if recovered else None,
        "recovered_unit": recovered.unit if recovered else None,
        "n_final_lines": g["n_final_lines"], "n_generated_tokens": result.n_new_tokens, "hit_token_limit": result.hit_limit,
        "finish_reason": result.finish_reason, "n_prompt_tokens": pair["n_prompt_tokens"],
        "prompt_sha256": pair["prompt_sha256"], "sample_index": pair["sample_index"], "seed": pair["seed"],
        "seed_scope": result.extra.get("seed_scope"), "sampling": spec["sampling"],
        "max_new_tokens": spec["max_new_tokens"][fmt], "backend": ctx["backend"], "backend_config": ctx.get("backend_config"),
        "dtype": spec["dtype"], "oom_fallback": result.oom_fallback, "wall_time": ctx["wall_per_record"],
        "artifact_checksum": None, "job_id": f"{pair['job_id']}:s{pair['sample_index']}",
        "structure_id": pair["structure_id"], "instance": pair["instance"], "cell_id": pair["cell_id"], "kind": pair["kind"],
        "readout": pair["readout"], "format": fmt, "design": pair["design"], "role": pair.get("role"),
        "gold_value": gold_value, "gold_unit": gold_unit, "status": "OK", "record_contract": spec["record_contract"],
        "source_commit": ctx["source_commit"], "authorization_ref": ctx["authorization_ref"], "shard": ctx["shard"],
        "worker_id": ctx["worker_id"], "slurm_job_id": ctx["slurm_job_id"], "partition": ctx["partition"],
        "gpu_name": ctx["gpu_name"],
    })
    missing = missing_record_fields(record)
    if missing:
        raise RuntimeError(f"record violates the v2 data contract; missing {missing}")
    record["artifact_checksum"] = sha256_text(json.dumps(record, sort_keys=True, default=str))
    return record


def safe_record(pair: dict[str, Any], result: gen.GenResult, spec: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    """make_record, or an explicit RECORD_ERROR record with the raw text when scoring fails (never a silent drop)."""

    try:
        return make_record(pair, result, spec, ctx)
    except Exception as exc:
        return {"run_id": spec["run_id"], "status": "RECORD_ERROR", "error": repr(exc)[:500],
                "job_id": f"{pair['job_id']}:s{pair['sample_index']}", "structure_id": pair["structure_id"],
                "instance": pair["instance"], "cell_id": pair["cell_id"], "readout": pair["readout"], "format": pair["format"],
                "sample_index": pair["sample_index"], "seed": pair["seed"], "generated_answer_raw": result.text,
                "n_generated_tokens": result.n_new_tokens, "hit_token_limit": result.hit_limit,
                "completion_status": "RECORD_ERROR", "correctness": "RECORD_ERROR", "correct": None,
                "source_commit": ctx.get("source_commit"), "shard": ctx.get("shard"), "worker_id": ctx.get("worker_id"),
                "slurm_job_id": ctx.get("slurm_job_id")}


def expand(rows: list[dict[str, Any]], spec: dict[str, Any]) -> list[dict[str, Any]]:
    """The k samples of every job of a shard, with s170's request seeds."""

    return [{**row, "sample_index": k, "seed": s170.request_seed(spec["seed_base"], row["job_id"], k)}
            for row in rows for k in range(spec["sample_offset"], spec["sample_offset"] + spec["n_samples"])]


def cmd_work(args: argparse.Namespace) -> int:
    spec, run_dir = s170.load_spec(args.run_id, args.runs_dir)
    if spec.get("runner") != RUNNER or spec.get("dry_run"):
        print(f"Refusing: {args.run_id} is a dry run or was not planned by {RUNNER}.", file=sys.stderr)
        return s170.EXIT_SPEC
    queue_dir = Path(args.queue_root) if args.queue_root else physmon_scratch_path("queue", args.run_id)
    queue = WorkQueue(queue_dir, list(spec["shards"]), stale_after_s=args.stale_after_s)
    if not queue.unclaimed() and not (args.self_test_only or args.check_only):
        print(json.dumps({"event": "nothing_to_do", "status": queue.status()}), flush=True)
        return s170.EXIT_NOTHING_TO_DO
    gate_open, gate_detail = s170.gate_status(queue.root, args.runs_dir)
    if not gate_open and not args.check_only:
        print(json.dumps({"event": "gate_closed", "requires": gate_detail}), flush=True)
        return s170.EXIT_NOTHING_TO_DO
    started = time.time()
    if (args.time_budget_s is not None and not args.self_test_only
            and args.time_budget_s < 1.25 * spec["est_shard_s"] + args.startup_allowance_s):
        print(json.dumps({"event": "budget_too_small", "budget_s": args.time_budget_s, "est_shard_s": spec["est_shard_s"]}),
              flush=True)
        return s170.EXIT_NOTHING_TO_DO
    source_commit = os.environ.get("PHYSMON_SOURCE_COMMIT", "")
    if not source_commit:
        print("Refusing to run: PHYSMON_SOURCE_COMMIT is not set (jobs run from a snapshot of a pushed commit).",
              file=sys.stderr)
        return s170.EXIT_SPEC
    if spec["backend"] == "vllm":
        os.environ["VLLM_WORKER_MULTIPROC_METHOD"] = "spawn"  # CUDA must not be initialised here first (see s170)
        if args.device.startswith("cuda") and not args.check_only and s170.nvidia_smi_gpu() is None:
            print("Refusing to run: a CUDA device was requested but nvidia-smi reports none.", file=sys.stderr)
            return s170.EXIT_NO_GPU
        compiler = s170.ensure_c_compiler()
        print(json.dumps({"event": "c_compiler", **compiler}), flush=True)
        if not compiler["ok"]:
            print("Refusing to run: no working C compiler for Triton on this node.", file=sys.stderr)
            return s170.EXIT_ENV
        libcuda = s170.libcuda_dirs()
        print(json.dumps({"event": "libcuda", "dirs": libcuda}), flush=True)
        if not libcuda and not args.check_only:
            print("Refusing to run: libcuda.so.1 is not in the linker cache or LD_LIBRARY_PATH.", file=sys.stderr)
            return s170.EXIT_ENV
    elif args.device.startswith("cuda") and not args.check_only:
        import torch

        if not torch.cuda.is_available():
            print("Refusing to run: a CUDA device was requested but none is available.", file=sys.stderr)
            return s170.EXIT_NO_GPU
    model_dir = Path(args.model_path or expand_model_path(spec["model_path"]))
    code, report = s170.self_test(spec, run_dir, model_dir, expected_spec_sha=args.expect_spec_sha256,
                                  check_hashes=not args.skip_model_hash)
    shard_rows: dict[str, list[dict[str, Any]]] = {}
    prompts: dict[str, str] = {}
    if not code:
        try:  # every prompt's text and token ids, in this environment's tokenizer, before any model is loaded
            prompts = load_prompts(spec, run_dir)
            shard_rows = {name: read_lines(run_dir / "shards" / f"{name}.jsonl") for name in spec["shards"]}
            check_tok = load_tokenizer(model_dir)
            for rows in shard_rows.values():
                for row in rows:
                    prompt_ids(check_tok, row, prompts)
            report["n_prompts_verified"] = sum(map(len, shard_rows.values()))
        except (OSError, ValueError, KeyError) as exc:
            code, report = s170.EXIT_SPEC, {**report, "error": str(exc)}
    header = {"event": "self_test", "code": code, "report": report, "host": socket.gethostname(),
              "slurm_job_id": os.environ.get("SLURM_JOB_ID", ""), "partition": os.environ.get("SLURM_JOB_PARTITION", ""),
              "source_commit": source_commit, "elapsed_s": round(time.time() - started, 1)}
    print(json.dumps(header, default=str), flush=True)
    if code or args.check_only:
        return code
    tokenizer, backend = s170.build_backend(spec, model_dir, args.device)
    tok_file = model_dir / "tokenizer.json"
    ctx = {"tokenizer_sha256": sha256_file(tok_file) if tok_file.exists() else None,
           "chat_template_sha256": sha256_text(str(getattr(tokenizer, "chat_template", "") or "")), "backend": backend.name,
           "backend_config": getattr(backend, "config", None), "source_commit": source_commit,
           "authorization_ref": args.authorization_ref, "worker_id": queue.worker_id, "slurm_job_id": queue.slurm_job_id,
           "partition": os.environ.get("SLURM_JOB_PARTITION", ""), "gpu_name": s170.gpu_name(spec["backend"])}
    sampling = gen.SamplingSpec(**spec["sampling"])

    def requests_for(pairs: list[dict[str, Any]]) -> list[gen.GenRequest]:
        return [gen.GenRequest(f"{p['job_id']}:s{p['sample_index']}", prompt_ids(tokenizer, p, prompts), int(p["seed"]))
                for p in pairs]

    first = expand(shard_rows[sorted(spec["shards"])[0]][:1], spec)[0]
    smoke = backend.generate(requests_for([first]), 16, sampling)[0]
    print(json.dumps({"event": "smoke", "n_new_tokens": smoke.n_new_tokens, "text_head": smoke.text[:80]}), flush=True)
    if smoke.n_new_tokens < 1:
        return s170.EXIT_SMOKE
    if args.self_test_only:
        print(json.dumps({"event": "self_test_only_done", "elapsed_s": round(time.time() - started, 1)}), flush=True)
        return 0
    shard_times: list[float] = []
    n_shards = n_records = 0
    while True:
        estimate = max(shard_times) if shard_times else spec["est_shard_s"]
        if args.time_budget_s and (time.time() - started) + 1.25 * estimate > args.time_budget_s:
            print(json.dumps({"event": "stop_time_budget", "elapsed_s": round(time.time() - started, 1),
                              "estimate_s": estimate}), flush=True)
            break
        shard = queue.claim_next()
        if shard is None:
            break
        try:
            pairs = expand(shard_rows[shard], spec)
            formats = {p["format"] for p in pairs}
            if len(formats) != 1:
                raise ValueError(f"{shard} mixes answer formats {sorted(formats)}")
            t0 = time.time()
            results = backend.generate(requests_for(pairs), spec["max_new_tokens"][formats.pop()], sampling)
            wall = time.time() - t0
            s170.save_raw(queue.root, shard, queue.worker_id, pairs, results)  # raw generations survive a scoring failure
            shard_ctx = {**ctx, "shard": shard, "wall_per_record": round(wall / max(len(pairs), 1), 4)}
            records = [safe_record(p, r, spec, shard_ctx) for p, r in zip(pairs, results, strict=True)]
            queue.complete(shard, records, {"wall_s": round(wall, 1), "tokens": sum(r.n_new_tokens for r in results),
                                            "partition": ctx["partition"], "gpu_name": ctx["gpu_name"],
                                            "n_record_errors": sum(r["status"] == "RECORD_ERROR" for r in records)})
        except BaseException:
            queue.release(shard)
            raise
        shard_times.append(wall)
        n_shards += 1
        n_records += len(records)
        print(json.dumps({"event": "shard_done", "shard": shard, "n_records": len(records), "wall_s": round(wall, 1),
                          "queue": queue.status()}), flush=True)
        queue.log_worker({"n_shards": n_shards, "n_records": n_records, "last_shard": shard, "partition": ctx["partition"]})
    print(json.dumps({"event": "worker_done", "n_shards": n_shards, "n_records": n_records,
                      "elapsed_s": round(time.time() - started, 1), "queue": queue.status()}), flush=True)
    return 0


# --- collect ------------------------------------------------------------------------------------------------------------------

def parse_rates(records: list[dict[str, Any]], key: str) -> dict[str, dict[str, Any]]:
    """Share of records with a COMPLETE answer line, per value of `key` (every record is in the denominator)."""

    out: dict[str, dict[str, Any]] = {}
    for r in records:
        cell = out.setdefault(str(r.get(key)), {"n": 0, "n_parsed": 0})
        cell["n"] += 1
        cell["n_parsed"] += r.get("completion_status") == "COMPLETE"
    for cell in out.values():
        cell["rate"] = cell["n_parsed"] / cell["n"]
        cell["passes_0_95"] = cell["rate"] >= PARSE_THRESHOLD
    return out


def cmd_collect(args: argparse.Namespace) -> int:
    spec, run_dir = s170.load_spec(args.run_id, args.runs_dir)
    if (run_dir / s170.SEAL_FILE).exists() and not args.unseal_ref:
        print(f"Refusing: {args.run_id} is sealed ({s170.SEAL_FILE}); pass --unseal-ref <decision-log entry>.",
              file=sys.stderr)
        return 2
    root = Path(args.queue_root) if args.queue_root else physmon_scratch_path("queue", args.run_id)
    out_dir = s170.resolve(args.results_dir) / args.run_id
    if out_dir.exists() and any(out_dir.iterdir()):
        print(f"Refusing to overwrite: {out_dir}", file=sys.stderr)
        return 2
    missing, bad, lines = [], [], []
    workers: dict[str, int] = {}
    for shard in sorted(spec["shards"]):
        done, result = root / "done" / f"{shard}.json", root / "results" / f"{shard}.jsonl"
        if not done.exists() or not result.exists():
            missing.append(shard)
            continue
        meta = json.loads(done.read_text(encoding="utf-8"))
        if sha256_file(result) != meta["records_sha256"]:
            bad.append(shard)
            continue
        lines.extend(line for line in result.read_text(encoding="utf-8").split("\n") if line.strip())
        key = f"{meta.get('slurm_job_id')}@{meta.get('partition')}"
        workers[key] = workers.get(key, 0) + 1
    if bad:
        print(f"Refusing: shards whose records do not match their done marker: {bad}", file=sys.stderr)
        return 3
    if missing and not args.allow_partial:
        print(f"Refusing: {len(missing)} shards not done ({missing[:5]}...); use --allow-partial to collect what exists",
              file=sys.stderr)
        return 4
    out_dir.mkdir(parents=True, exist_ok=True)
    raw = out_dir / "raw_records.jsonl.gz"
    write_gz_lines(raw, lines)
    records = [json.loads(line) for line in lines]

    def count(key: str) -> dict[str, int]:
        out: dict[str, int] = {}
        for r in records:
            out[str(r.get(key))] = out.get(str(r.get(key)), 0) + 1
        return out

    summary = {"run_id": args.run_id, "spec_sha256": sha256_file(run_dir / "spec.json"), "n_records": len(records),
               "n_pairs_planned": spec["n_pairs"], "n_shards_missing": len(missing), "shards_missing": missing,
               "records_sha256": sha256_file(raw), "completion_status": count("completion_status"),
               "correctness": count("correctness"), "parse_rate_by_format": parse_rates(records, "format"),
               "parse_rate_by_readout": parse_rates(records, "readout"), "parse_rate_threshold": PARSE_THRESHOLD,
               "tokens_total": sum(int(r.get("n_generated_tokens") or 0) for r in records), "workers": workers,
               "data_role": spec["data_role"], "note": "raw records only; a status other than correct/wrong is never wrong"}
    (out_dir / "run_summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ("n_records", "n_pairs_planned", "n_shards_missing", "completion_status",
                                              "parse_rate_by_format")}, indent=2))
    return 0 if not missing else 1


# --- command line -------------------------------------------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("plan")
    p.add_argument("--run-id", required=True)
    p.add_argument("--runs-dir", default=None, help=f"default {s170.RUNS_DIR}; with --dry-run {DRY_RUNS_DIR}")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--purpose", default="m500_v2 paradigm pilot (A6)")
    p.add_argument("--data-role", default="EXPLORATION")
    p.add_argument("--phase-id", default="stage15")
    p.add_argument("--subsample", default=SUBSAMPLE)
    p.add_argument("--builds", nargs="+", default=list(DEFAULT_BUILDS))
    p.add_argument("--model-key", required=True)
    p.add_argument("--model-path", default=None, help="override the registry path (tests only)")
    p.add_argument("--manifest", default=None, help="override the manifest path (tests only)")
    p.add_argument("--formats", nargs="+", default=["direct_w0", "reason_w0"])
    p.add_argument("--k", type=int, default=8)
    p.add_argument("--max-new-tokens-direct", type=int, default=48)
    p.add_argument("--max-new-tokens-reason", type=int, default=1536)
    p.add_argument("--backend", choices=["hf", "vllm"], default="vllm")
    p.add_argument("--env", default="physmon-vllm")
    p.add_argument("--seed", type=int, default=20261112)
    p.add_argument("--max-model-len", type=int, default=16384)
    p.add_argument("--batch-size", type=int, default=8)
    p.add_argument("--dtype", default="bfloat16")
    p.add_argument("--shard-size", type=int, default=128, help="jobs per shard (k generations each)")
    p.add_argument("--est-shard-s", type=float, default=1800.0)
    p.add_argument("--span-sample", type=int, default=200)
    p.add_argument("--span-seed", type=int, default=20261207)
    w = sub.add_parser("work")
    w.add_argument("--run-id", required=True)
    w.add_argument("--runs-dir", default=s170.RUNS_DIR)
    w.add_argument("--authorization-ref", required=True)
    w.add_argument("--expect-spec-sha256", default=None)
    w.add_argument("--queue-root", default=None)
    w.add_argument("--time-budget-s", type=float, default=None)
    w.add_argument("--stale-after-s", type=float, default=900.0)
    w.add_argument("--startup-allowance-s", type=float, default=900.0)
    w.add_argument("--device", default="cuda")
    w.add_argument("--model-path", default=None, help="override the registry path (tests only)")
    w.add_argument("--skip-model-hash", action="store_true", help="tests only")
    w.add_argument("--self-test-only", action="store_true")
    w.add_argument("--check-only", action="store_true", help="hashes and token ids only; no model is loaded")
    c = sub.add_parser("collect")
    c.add_argument("--run-id", required=True)
    c.add_argument("--runs-dir", default=s170.RUNS_DIR)
    c.add_argument("--queue-root", default=None)
    c.add_argument("--allow-partial", action="store_true")
    c.add_argument("--results-dir", default=RESULTS_DIR)
    c.add_argument("--unseal-ref", default=None)
    s = sub.add_parser("status")
    s.add_argument("--run-id", required=True)
    s.add_argument("--runs-dir", default=s170.RUNS_DIR)
    s.add_argument("--queue-root", default=None)
    args = parser.parse_args(argv)
    return {"plan": cmd_plan, "work": cmd_work, "collect": cmd_collect, "status": s170.cmd_status}[args.command](args)


if __name__ == "__main__":
    raise SystemExit(main())
