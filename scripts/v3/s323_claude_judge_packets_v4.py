#!/usr/bin/env python3
"""Stage 15 (G1): the Claude side of requalification protocol v4. No model is called here.

  prepare  from a judge kit: one work directory per packet (pass-1 file, pass-2 file, empty out/) outside the
           repository, and one self-contained task text per packet for a fresh Claude instance
  collect  validate the instances' JSON lines and write them in the runner's review layout (for `s322`)
  audit    check each instance's transcript (adapted from `scripts/v2/s180_audit_judge_transcripts.py`): only Read and
           Write; only the two packet files and its own outputs; pass 1 saved before pass 2 is opened and never
           rewritten afterwards

Protocol v4: `claude-opus-5-5` at default effort, "one instance per packet doing both passes"; "Claude: an incomplete
packet is redone once, with both passes, in a new instance" (`prepare --retry`). Instances are started with their working
directory at the run root, at most two at a time. Injected project context is reported; it does not fail the audit, which
fails on any access outside the assignment.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]


def _load(name: str, relative: str) -> Any:
    spec = importlib.util.spec_from_file_location(name, REPO_ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


runner = _load("s321_runner", "scripts/v3/s321_run_codex_judge_v4.py")
s180 = _load("s180_audit", "scripts/v2/s180_audit_judge_transcripts.py")
MAX_ATTEMPTS = 2
MODEL = "claude-opus-5-5"  # protocol v4, at default effort
FORBIDDEN = (*s180.FORBIDDEN_PATTERNS, "bank_v6", "keys_main", "keys_reserve")
# text that shows the instance was given the project's own context at start
CONTEXT_MARKERS = ("PhysMon Instructions for Claude Code", "MEMORY.md", "docs/status/HANDOFF")

TASK = """{prompt}

---
## Your assignment

Reviewer id: {reviewer_id}
Packet id: {packet_id}

The file rules above apply to exactly these four paths. Use only the Read and Write tools.

1. Read the pass-1 packet: {pass1}
2. Review every item, then Write your pass-1 review to: {out1}
3. Only after that file is saved, Read the pass-2 packet: {pass2}
4. Review every item again with the authors' claims, then Write your pass-2 review to: {out2}

Never write the pass-1 file again after you have opened the pass-2 packet. Each output file holds JSON lines only: one
JSON object per item of the packet, in the packet's order, each with its `item_id` and `pass_number`, and nothing else
(no code fences, no surrounding array). Leave `reviewer_id`, `started_at`, `completed_at`, `minutes_spent` and
`blinding_attestation` to the harness. Do not open, list or search anything else. When both files are saved, reply only
"done" and the two paths.
"""


def prepare(kit: Path, root: Path, run_id: str, retry: list[str] | None = None,
            allow_draft: bool = False) -> dict:
    manifest = runner.load_kit(kit)
    if manifest["draft"] and not allow_draft:
        raise SystemExit("Refusing: the kit was built from a draft prompt.")
    root = root.resolve()
    if root == REPO_ROOT or REPO_ROOT in root.parents:
        raise SystemExit("Refusing: the work directory must be outside the repository.")
    if any(p in str(root) for p in FORBIDDEN):
        raise SystemExit(f"Refusing: the work path contains one of {FORBIDDEN}; the audit would flag it.")
    path = root / "assignment.json"
    prompt = (kit / "judge_prompt.md").read_text(encoding="utf-8")
    if retry is None:
        if root.exists():
            raise SystemExit(f"Refusing to overwrite {root}")
        assignment = {"run_id": run_id, "model": MODEL, "prompt_sha256": manifest["prompt_sha256"],
                      "kit_manifest_sha256": manifest["kit_manifest_sha256"], "attempts": []}
        todo = [(p, 1) for p in manifest["packets"]]
    else:
        assignment = json.loads(path.read_text(encoding="utf-8"))
        if (assignment["kit_manifest_sha256"], assignment["run_id"], assignment["model"]) != \
                (manifest["kit_manifest_sha256"], run_id, MODEL):
            raise SystemExit("Refusing: kit, run id or model differ from the first preparation.")
        todo = []
        for packet_id in retry:
            attempts = [a for a in assignment["attempts"] if a["packet_id"] == packet_id]
            if not attempts or len(attempts) >= MAX_ATTEMPTS:
                raise SystemExit(f"{packet_id}: not prepared, or already retried once")
            if not attempt_reviews(attempts[0], assignment)[2]:
                raise SystemExit(f"{packet_id}: the first attempt is valid; no retry")
            todo.append((packet_id, len(attempts) + 1))
    for packet_id, n in todo:
        name = f"{runner.safe_name(packet_id)}_a{n}"
        work = root / name
        (work / "out").mkdir(parents=True)
        for pass_no in (1, 2):
            source = kit / "packets" / f"{runner.safe_name(packet_id)}_pass{pass_no}_packet.json"
            shutil.copyfile(source, work / f"pass{pass_no}_packet.json")
        attempt = {"packet_id": packet_id, "attempt": n, "attempt_dir": name, "dir": str(work),
                   "task": str(root / "tasks" / f"{name}.md"),
                   "reviewer_id": f"{MODEL}:{run_id}:{name}", "prepared_at": runner.now()}
        text = TASK.format(prompt=prompt.rstrip("\n"), reviewer_id=attempt["reviewer_id"], packet_id=packet_id,
                           pass1=work / "pass1_packet.json", pass2=work / "pass2_packet.json",
                           out1=work / "out/pass1.jsonl", out2=work / "out/pass2.jsonl")
        (root / "tasks").mkdir(exist_ok=True)
        Path(attempt["task"]).write_text(text, encoding="utf-8")
        attempt["task_sha256"] = runner.sha256_text(text)
        assignment["attempts"].append(attempt)
    path.write_text(json.dumps(assignment, indent=2) + "\n", encoding="utf-8")
    return assignment


def attempt_reviews(attempt: dict, assignment: dict) -> tuple[list | None, list | None, list[str]]:
    """(pass-1 records, pass-2 records, problems) of one attempt directory."""

    work, records, problems = Path(attempt["dir"]), {}, []
    for pass_no in (1, 2):
        records[pass_no] = None
        output = work / "out" / f"pass{pass_no}.jsonl"
        if not output.exists():
            problems.append(f"pass{pass_no}: no output")
            continue
        stamp = datetime.fromtimestamp(output.stat().st_mtime, timezone.utc).isoformat(timespec="seconds")
        harness = {"reviewer_id": attempt["reviewer_id"], "started_at": stamp, "completed_at": stamp,
                   "minutes_spent": 1,  # not measured for Claude instances
                   "transport": {"packet_id": attempt["packet_id"], "attempt_dir": attempt["attempt_dir"],
                                 "model_requested": assignment["model"], "minutes_measured": False,
                                 "frozen_prompt_sha256": assignment["prompt_sha256"],
                                 "kit_manifest_sha256": assignment["kit_manifest_sha256"]}}
        packet = json.loads((work / f"pass{pass_no}_packet.json").read_text(encoding="utf-8"))
        text = output.read_text(encoding="utf-8")
        try:
            given = runner.parse_lines(text)
        except ValueError:
            given = []
        if any(o.get("pass_number", pass_no) != pass_no for o in given):
            problems.append(f"pass{pass_no}: a line carries another pass_number")
            continue
        records[pass_no], found = runner.finalize_output(text, packet, pass_no, harness)
        problems += [f"pass{pass_no}: {p}" for p in found]
    return records[1], records[2], problems


def collect(root: Path, out: Path) -> dict:
    """The first attempt with two valid passes is used (a later one never replaces it), else the latest attempt."""

    assignment = json.loads((root / "assignment.json").read_text(encoding="utf-8"))
    if out.exists():
        raise SystemExit(f"Refusing to overwrite {out}")
    by_packet: dict[str, list[dict]] = {}
    for attempt in assignment["attempts"]:
        by_packet.setdefault(attempt["packet_id"], []).append(attempt)
    summary: dict[str, Any] = {"complete": [], "incomplete": {}}
    for packet_id, attempts in by_packet.items():
        results = [(a, attempt_reviews(a, assignment)) for a in attempts]
        _, (pass1, pass2, problems) = next((r for r in results if not r[1][2]), results[-1])
        for pass_no, records in ((1, pass1), (2, pass2)):
            if records:
                runner.write_jsonl(out / "reviews" / f"pass{pass_no}" / f"{runner.safe_name(packet_id)}.jsonl",
                                   records)
        if problems:
            summary["incomplete"][packet_id] = {"attempts": len(attempts), "problems": problems[:10]}
        else:
            summary["complete"].append(packet_id)
    out.mkdir(parents=True, exist_ok=True)
    (out / "collect_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def user_text(transcript: Path) -> str:
    """The text of the user messages (tool results are not text blocks and are left out)."""

    found = []
    for line in transcript.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        message = obj.get("message") if isinstance(obj.get("message"), dict) else obj
        if message.get("role") == "user" or obj.get("type") == "user":
            content = message.get("content", "")
            if isinstance(content, list):
                content = "\n".join(str(c.get("text", "")) for c in content if isinstance(c, dict))
            found.append(str(content))
    return "\n".join(found)


def audit_transcript(transcript: Path, work: str) -> dict[str, Any]:
    work = os.path.normpath(work)
    readable = {f"{work}/{n}" for n in ("pass1_packet.json", "pass2_packet.json", "out/pass1.jsonl",
                                          "out/pass2.jsonl")}
    writable = {f"{work}/out/pass1.jsonl", f"{work}/out/pass2.jsonl"}
    violations: list[dict] = []
    n_calls, saved, opened = 0, False, False
    raw = transcript.read_text(encoding="utf-8", errors="replace")
    models: set[str] = set()
    for line in raw.splitlines():
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        message = obj.get("message")
        if isinstance(message, dict) and message.get("model"):
            models.add(str(message["model"]))
        for use in s180._tool_uses(obj):
            n_calls += 1
            name = str(use.get("name", ""))
            inp = use.get("input", {}) if isinstance(use.get("input"), dict) else {}
            accessed = {k: str(v) for k, v in inp.items() if k in s180.ACCESS_FIELDS}
            text = json.dumps(accessed, ensure_ascii=False)
            reasons = []
            if name in s180.WEB_TOOLS:
                reasons.append("web access")
            elif name not in s180.ALLOWED_TOOLS:
                reasons.append(f"tool {name} not allowed")
            reasons += [f"forbidden text {p}" for p in FORBIDDEN if p in text]
            target = os.path.normpath(accessed["file_path"]) if "file_path" in accessed else None
            if name == "Read":
                if target not in readable:
                    reasons.append("read outside the assignment")
                elif target == f"{work}/pass2_packet.json":
                    if not saved:
                        reasons.append("pass 2 opened before pass 1 was saved")
                    opened = True
            elif name == "Write":
                if target not in writable:
                    reasons.append("write outside the assignment")
                elif target.endswith("pass1.jsonl"):
                    if opened:
                        reasons.append("pass 1 written after pass 2 was opened")
                    saved = True
            if reasons:
                violations.append({"tool": name, "reasons": reasons, "input": text[:300]})
    return {"transcript": str(transcript), "n_tool_calls": n_calls, "violations": violations,
            "models_seen": sorted(models),
            "project_context_seen": [m for m in CONTEXT_MARKERS if m in raw],
            "clean": n_calls > 0 and not violations}


def audit(root: Path, transcripts: list[Path]) -> dict:
    """Each transcript is matched to the attempt whose directory its assignment (a user message) names."""

    assignment = json.loads((root / "assignment.json").read_text(encoding="utf-8"))
    openings = {t: user_text(t) for t in transcripts}
    reports, problems, used = [], [], set()
    for attempt in assignment["attempts"]:
        mine = [t for t, text in openings.items() if f"{attempt['dir']}/pass1_packet.json" in text]
        ran = any((Path(attempt["dir"]) / "out").iterdir())
        if len(mine) != 1:
            if mine or ran:
                problems.append(f"{attempt['attempt_dir']}: {len(mine)} transcripts")
            continue
        used.add(mine[0])
        reports.append({"attempt_dir": attempt["attempt_dir"], **audit_transcript(mine[0], attempt["dir"])})
    problems += [f"unmatched transcript {t}" for t in transcripts if t not in used]
    return {"kind": "claude_transcripts", "reports": reports, "problems": problems,
            "clean": bool(reports) and not problems and all(r["clean"] for r in reports)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("--kit", required=True)
    p.add_argument("--root", required=True, help="work directory outside the repository")
    p.add_argument("--run-id", required=True)
    p.add_argument("--retry", nargs="+", default=None, help="packet ids for their one second instance")
    p.add_argument("--allow-draft", action="store_true", help="dry tests only")
    c = sub.add_parser("collect")
    c.add_argument("--root", required=True)
    c.add_argument("--out", required=True)
    a = sub.add_parser("audit")
    a.add_argument("--root", required=True)
    a.add_argument("--transcript", required=True, nargs="+")
    a.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    if args.command == "prepare":
        result = prepare(Path(args.kit), Path(args.root), args.run_id, args.retry, args.allow_draft)
        print(json.dumps([x["task"] for x in result["attempts"]], indent=2))
        return 0
    if args.command == "collect":
        summary = collect(Path(args.root), Path(args.out))
        print(json.dumps(summary, indent=2))
        return 1 if summary["incomplete"] else 0
    out = Path(args.out)
    if out.exists():
        print(f"Refusing to overwrite {out}", file=sys.stderr)
        return 2
    report = audit(Path(args.root), [Path(t) for t in args.transcript])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"clean": report["clean"], "problems": report["problems"],
                      "not_clean": [r["attempt_dir"] for r in report["reports"] if not r["clean"]],
                      "models_seen": sorted({m for r in report["reports"] for m in r["models_seen"]}),
                      "project_context_seen": sorted({m for r in report["reports"]
                                                      for m in r["project_context_seen"]})}, indent=2))
    return 0 if report["clean"] else 1


if __name__ == "__main__":
    sys.exit(main())
