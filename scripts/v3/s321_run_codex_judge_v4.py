#!/usr/bin/env python3
"""Stage 15 (G1): GPT judge runner for the item format (prompt v4), through `codex exec` with a ChatGPT login.

Standard library only (Python 3.8+); `s324_make_judge_kit_v4.py` copies this file into each kit as `run_codex_judge.py`.
The isolation, flag check and rate-limit logic are copied from `scripts/v2/s182_run_codex_judge.py`. Every call is a
fresh, ephemeral `codex exec` session in an empty temporary directory: one call per packet per pass. Pass 1 gets the
pass-1 packet only; pass 2 gets the pass-2 packet plus that packet's own locked pass-1 output. The answer is one JSON
object per item (JSON lines).

Subcommands
  check   Codex flags, login status, global instruction files (calls codex)
  smoke   one trivial call (calls codex)
  run     all packets of the kit; resumable; `--dry-run` writes the exact prompts and never calls codex

Protocol v4, scoring rule 7: "GPT: a failed call (one packet, one pass) is retried at most once". A failed call is a
process failure, a time-out or a malformed or incomplete answer; the count is kept across resumed runs. A call stopped by
the usage limit is not a failed call: the run stops (exit 75) and the call is made again on resume. Nothing of an earlier attempt is overwritten (events/ and stderr/ get a new attempt number).

Outputs under --out: reviews/pass{1,2}/<packet>.jsonl (scored by `s322_score_judges_v4.py`), prompts/, events/ (audit
with `scripts/v2/s184_audit_codex_events.py`), stderr/, run_log.jsonl, summary.json. OPENAI_API_KEY and CODEX_API_KEY are
removed from the environment of every call.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

RUNNER_VERSION = "v4-1"
EXIT_RATE_LIMIT = 75
DEFAULT_MODEL = "gpt-6.1-sol"
EFFORTS = ("low", "medium", "high", "xhigh")
MAX_ATTEMPTS = 2
FAILURE_EVENTS = ("process_failure", "invalid_output")

REQUIRED_FLAGS = (("--model",), ("--json",), ("--ephemeral",), ("--skip-git-repo-check",),
                  ("--output-last-message", "-o"))
OPTIONAL_FLAGS = {"ignore_user_config": "--ignore-user-config", "config_override": "-c"}
GLOBAL_INSTRUCTION_FILES = ("AGENTS.md", "AGENTS.override.md")
LIMIT_PATTERN = re.compile(r"rate.?limit|usage limit|quota|too many requests|\b429\b|try again (in|later)|limit reached",
                           re.IGNORECASE)

VOCABULARY = (
    # prompt v3
    "hidden_coupling", "missing_assumption", "relevant_variable_removed_from_equation",
    "failed_transformation_identity", "inconsistent_units", "invalid_parameter_domain",
    "insufficient_boundary_condition", "invalid_numerical_precision", "contradictory_distractor_statement",
    "rendering_not_minimal", "other",
    # prompt v4
    "wrong_temporal_anchor", "undo_ambiguous", "unstated_readjustment", "action_not_physical",
    "hidden_unit_conversion")
SEVERITIES = ("high", "medium", "low")
VALIDITY = ("valid", "invalid", "uncertain")
CLARITY = ("clear", "ambiguous", "unclear")
NATURALNESS = ("natural", "slightly_artificial", "artificial")
SCALE = (1, 2, 3, 4, 5)
ADMISSION = ("CERTIFIED_AND_VALIDATED", "SOLVER_VALID_LANGUAGE_AMBIGUOUS", "SOLVER_INVALID", "ANSWER_AMBIGUOUS",
             "NATURALNESS_FLAG", "REVISED_REVALIDATED", "EXCLUDED", "UNREVIEWED")
PASS2_BOOLEANS = ("equation_consistent", "units_consistent", "answer_correct", "precision_adequate")
JUDGE_FIELDS = ("item_id", "validity", "clarity", "difficulty", "naturalness", "confidence", "uncertain_fields",
                "defect_flags", "defect_severity", "counterexamples", "notes", "check_answers", "answers",
                "holds_for_all_values")
SOLVING_SECTIONS = ("c_sample", "d_tier_e")

TRANSPORT_NOTE = """---
## Transport instructions for this run (these replace the file-handling lines above)

You review one packet, one pass, in a single step. Everything you need is in this message. Do not read any files, run any
commands, use any tools or the web. Do not look for other information about the items.
Your final message must be JSON lines only: exactly one JSON object per item of the packet, in the packet's order, each on
its own line, with nothing before or after and no code fences. Give every item its `item_id`. Leave `reviewer_id`,
`started_at`, `completed_at`, `minutes_spent` and `blinding_attestation` to the harness (any values you give are
replaced).
"""
PASS1_PLACEHOLDER = "<<LOCKED PASS-1 OUTPUT OF THIS PACKET: inserted at run time>>"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def safe_name(packet_id: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", packet_id)


def write_jsonl(path: Path, records: list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records), encoding="utf-8")
    os.replace(str(tmp), str(path))


def read_jsonl(path: Path) -> list:
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


# ---------------------------------------------------------------- output contract

def parse_lines(text: str) -> list:
    """The JSON objects of an answer: objects separated by white space only (code-fence lines are dropped)."""

    body = "\n".join(x for x in (text or "").splitlines() if not x.strip().startswith("```")).strip()
    decoder, pos, out = json.JSONDecoder(), 0, []
    while pos < len(body):
        obj, end = decoder.raw_decode(body, pos)  # ValueError on anything that is not JSON
        if not isinstance(obj, dict):
            raise ValueError("a line is not a JSON object")
        out.append(obj)
        pos = end
        while pos < len(body) and body[pos].isspace():
            pos += 1
    return out


def validate_record(record: dict, item: dict, pass_no: int) -> list:
    """Errors of one complete review record (harness fields filled) for one packet item."""

    errors = []
    for name in ("reviewer_id", "started_at", "completed_at"):
        if not record.get(name):
            errors.append("missing %s" % name)
    if record.get("item_id") != item["item_id"]:
        errors.append("item_id does not match")
    if record.get("pass_number") != pass_no:
        errors.append("pass_number does not match")
    if record.get("blinding_attestation") is not True:
        errors.append("blinding_attestation must be true")
    minutes = record.get("minutes_spent")
    if not isinstance(minutes, (int, float)) or isinstance(minutes, bool) or minutes <= 0:
        errors.append("minutes_spent must be a positive number")
    for name, allowed in (("validity", VALIDITY), ("clarity", CLARITY), ("naturalness", NATURALNESS),
                          ("difficulty", SCALE), ("confidence", SCALE)):
        if record.get(name) not in allowed:
            errors.append("%s=%r is not one of %s" % (name, record.get(name), list(allowed)))
    for name in ("uncertain_fields", "defect_flags", "counterexamples"):
        if not isinstance(record.get(name), list):
            errors.append("%s must be a list" % name)
    if errors:
        return errors
    flags = record["defect_flags"]
    if not all(isinstance(f, str) for f in flags):
        return ["defect_flags must be a list of strings"]
    severity = record.get("defect_severity") or {}
    if not isinstance(severity, dict) or any(severity.get(f) not in SEVERITIES for f in flags):
        errors.append("defect_severity must give high, medium or low for every flag")
    if record["validity"] == "uncertain" and not record["uncertain_fields"]:
        errors.append("validity 'uncertain' needs at least one entry in uncertain_fields")
    if record["validity"] == "invalid" and not flags:
        errors.append("validity 'invalid' needs at least one entry in defect_flags")
    answers = record.get("check_answers")
    if not isinstance(answers, list) or len(answers) != len(item["checks"]):
        errors.append("check_answers must have one entry per check (%d)" % len(item["checks"]))
    if item["section"] in SOLVING_SECTIONS:
        if not isinstance(record.get("answers"), dict):
            errors.append("a solving item needs 'answers'")
    elif not isinstance(record.get("holds_for_all_values"), bool):
        errors.append("a piece needs 'holds_for_all_values' (true or false)")
    if pass_no == 2:
        for name in PASS2_BOOLEANS:
            if not isinstance(record.get(name), bool):
                errors.append("pass 2 needs '%s' (true or false)" % name)
        if record.get("admission_category") not in ADMISSION:
            errors.append("admission_category must be one of %s" % list(ADMISSION))
    return errors


def finalize_output(text: str, packet: dict, pass_no: int, harness: dict):
    """(records, problems) for one answer. `harness` holds the fields only the harness knows."""

    try:
        objects = parse_lines(text)
    except ValueError as exc:
        return None, ["not JSON lines: %s" % str(exc)[:200]]
    items = {i["item_id"]: i for i in packet["items"]}
    got = [str(o.get("item_id")) for o in objects]
    if sorted(got) != sorted(items):
        missing, extra = sorted(set(items) - set(got)), sorted(set(got) - set(items))
        return None, ["items differ from the packet: missing %s, unknown %s, %d lines for %d items"
                      % (missing[:5], extra[:5], len(got), len(items))]
    records, problems = [], []
    for obj in objects:
        record = dict(obj)
        record.update(harness, pass_number=pass_no, blinding_attestation=True)
        for name in ("uncertain_fields", "defect_flags", "counterexamples"):
            record.setdefault(name, [])
        record.setdefault("notes", "")
        record.setdefault("defect_severity", {})
        problems += ["%s: %s" % (record["item_id"], e)
                     for e in validate_record(record, items[record["item_id"]], pass_no)]
        records.append(record)
    return (None, problems) if problems else (records, [])


def build_prompt(frozen: str, reviewer_id: str, pass_no: int, packet: dict, pass1: list | None = None,
                 placeholder: bool = False) -> str:
    parts = [frozen.rstrip("\n"), "", TRANSPORT_NOTE, "Reviewer id: %s" % reviewer_id,
             "Packet id: %s" % packet["packet_id"], "This is PASS %d." % pass_no, ""]
    body = json.dumps(packet, indent=2, ensure_ascii=False)
    if pass_no == 1:
        parts += ["Review pass 1 now, from this packet alone. Do not use anything else about the items.", "",
                  "### Pass-1 packet", body]
    else:
        if placeholder:
            locked = PASS1_PLACEHOLDER
        else:
            locked = "\n".join(json.dumps({k: v for k, v in r.items() if k != "transport"}, ensure_ascii=False)
                               for r in pass1 or [])
        parts += ["Your locked pass-1 review follows (one line per item), then the pass-2 packet. Review pass 2 now.",
                  "", "### Your locked pass-1 review", locked, "", "### Pass-2 packet", body]
    return "\n".join(parts) + "\n"


# ---------------------------------------------------------------- codex (copied from s182)

def clean_env() -> dict:
    return {k: v for k, v in os.environ.items() if k not in ("OPENAI_API_KEY", "CODEX_API_KEY")}


def codex_home() -> Path:
    return Path(os.environ.get("CODEX_HOME") or (Path.home() / ".codex"))


def global_instructions() -> list:
    return [str(codex_home() / n) for n in GLOBAL_INSTRUCTION_FILES if (codex_home() / n).exists()]


def codex_help(codex: str) -> str:
    out = subprocess.run([codex, "exec", "--help"], capture_output=True, text=True, timeout=120, env=clean_env())
    return (out.stdout or "") + (out.stderr or "")


def flag_report(codex: str) -> dict:
    help_text = codex_help(codex)
    required = {"/".join(alts): any(a in help_text for a in alts) for alts in REQUIRED_FLAGS}
    optional = {name: flag in help_text for name, flag in OPTIONAL_FLAGS.items()}
    return {"required": required, "optional": optional, "ok": all(required.values())}


def codex_version(codex: str) -> str:
    try:
        out = subprocess.run([codex, "--version"], capture_output=True, text=True, timeout=60, env=clean_env())
        return (out.stdout or out.stderr).strip()
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def event_types(stdout: str) -> dict:
    counts: dict = {}
    for line in (stdout or "").splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        kind = str(ev.get("type"))
        item = ev.get("item")
        if isinstance(item, dict) and item.get("type"):
            kind += ":" + str(item["type"])
        counts[kind] = counts.get(kind, 0) + 1
    return counts


def preflight(args: argparse.Namespace) -> None:
    if shutil.which(args.codex) is None and not Path(args.codex).exists():
        raise SystemExit("Codex CLI not found (%s)." % args.codex)
    report = flag_report(args.codex)
    if not report["ok"]:
        missing = [k for k, v in report["required"].items() if not v]
        raise SystemExit("`codex exec --help` does not list %s; nothing was sent." % missing)
    if not args.keep_user_config and not report["optional"]["ignore_user_config"]:
        raise SystemExit("`--ignore-user-config` is not listed; use --keep-user-config only after checking config.toml.")
    if not report["optional"]["config_override"]:
        raise SystemExit("`-c` (config override) is not listed, so the reasoning effort cannot be set.")
    status = subprocess.run([args.codex, "login", "status"], capture_output=True, text=True, timeout=60,
                            env=clean_env())
    if status.returncode != 0:  # otherwise every packet would use up its one retry
        raise SystemExit("`codex login status` failed; nothing was sent.")
    found = global_instructions()
    if found and not args.allow_user_instructions:
        raise SystemExit("Global Codex instruction files exist (%s); move them away or pass "
                         "--allow-user-instructions and record why." % found)


# ---------------------------------------------------------------- run

def load_kit(kit: Path) -> dict:
    """The kit manifest, after checking every file it lists against its sha256."""

    raw = (kit / "manifest.json").read_bytes()
    manifest = json.loads(raw.decode("utf-8"))
    for name, digest in manifest["files_sha256"].items():
        if sha256_bytes((kit / name).read_bytes()) != digest:
            raise SystemExit("Refusing: %s does not match the kit manifest." % name)
    manifest["kit_manifest_sha256"] = sha256_bytes(raw)
    return manifest


def load_packet(kit: Path, packet_id: str, pass_no: int) -> dict:
    path = kit / "packets" / ("%s_pass%d_packet.json" % (safe_name(packet_id), pass_no))
    return json.loads(path.read_text(encoding="utf-8"))


def next_free(directory: Path, stem: str, suffix: str) -> str:
    n = 1
    while (directory / ("%s_a%d%s" % (stem, n, suffix))).exists():
        n += 1
    return "%s_a%d" % (stem, n)


class Runner:
    def __init__(self, args: argparse.Namespace, kit: Path, out: Path, manifest: dict, version: str):
        self.args, self.kit, self.out, self.manifest, self.version = args, kit, out, manifest, version
        self.lock = threading.Lock()
        self.stop = threading.Event()
        self.frozen = (kit / "judge_prompt.md").read_text(encoding="utf-8")
        self.reviewer_id = "codex:%s:%s:%s" % (args.model, args.reasoning_effort, args.run_id)
        for sub in ("reviews/pass1", "reviews/pass2", "prompts", "events", "stderr"):
            (out / sub).mkdir(parents=True, exist_ok=True)

    def identity(self) -> dict:
        return {"model": self.args.model, "reasoning_effort": self.args.reasoning_effort, "run_id": self.args.run_id,
                "prompt_sha256": self.manifest["prompt_sha256"],
                "kit_manifest_sha256": self.manifest["kit_manifest_sha256"]}

    def log_events(self) -> list:
        path = self.out / "run_log.jsonl"
        return read_jsonl(path) if path.exists() else []

    def log(self, event: dict) -> None:
        with self.lock:
            with (self.out / "run_log.jsonl").open("a", encoding="utf-8") as handle:
                handle.write(json.dumps({"at": now(), **self.identity(), **event}, ensure_ascii=False) + "\n")

    def check_resume(self) -> None:
        for event in self.log_events():
            differs = [k for k, v in self.identity().items() if event.get(k) != v]
            if differs:
                raise SystemExit("Refusing to resume %s: %s differ from the earlier run. Use a new --out."
                                 % (self.out, differs))

    def command(self, last_message: Path) -> list:
        cmd = [self.args.codex, "exec", "--model", self.args.model, "--ephemeral", "--skip-git-repo-check", "--json",
               "--output-last-message", str(last_message)]
        if not self.args.keep_user_config:
            cmd.append("--ignore-user-config")
        cmd += ["-c", 'model_reasoning_effort="%s"' % self.args.reasoning_effort]
        return cmd + ["-"]

    def call(self, prompt: str, base: str):
        """One fresh codex session in an empty directory. Returns (last_message, stdout, stderr, returncode, seconds)."""

        with tempfile.TemporaryDirectory(prefix="judge_") as empty:
            last = Path(empty) / "last_message.txt"
            start = time.time()
            try:
                proc = subprocess.run(self.command(last), input=prompt, capture_output=True, text=True,
                                      cwd=empty, timeout=self.args.timeout, env=clean_env())
                stdout, stderr, rc = proc.stdout, proc.stderr, proc.returncode
            except subprocess.TimeoutExpired as exc:
                stdout = (exc.stdout.decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else exc.stdout) or ""
                stderr, rc = "timeout after %ss" % self.args.timeout, -9
            message = last.read_text(encoding="utf-8") if last.exists() else ""
        (self.out / "events" / (base + ".jsonl")).write_text(stdout or "", encoding="utf-8")
        (self.out / "stderr" / (base + ".txt")).write_text(stderr or "", encoding="utf-8")
        return message, stdout or "", stderr or "", rc, time.time() - start

    def review_pass(self, packet_id: str, pass_no: int, pass1: list | None):
        """(records, "ok") or (None, reason). At most two failed calls ever, counted from the run log."""

        tag = "%s_pass%d" % (safe_name(packet_id), pass_no)
        packet = load_packet(self.kit, packet_id, pass_no)
        prompt = build_prompt(self.frozen, self.reviewer_id, pass_no, packet, pass1)
        (self.out / "prompts" / (tag + ".txt")).write_text(prompt, encoding="utf-8")
        reason = "no attempt"
        while True:
            if self.stop.is_set():
                return None, "stopped"
            failures = sum(e.get("event") in FAILURE_EVENTS and e.get("tag") == tag for e in self.log_events())
            if failures >= MAX_ATTEMPTS:
                return None, reason if reason != "no attempt" else "failed %d times; not retried" % failures
            base = next_free(self.out / "events", tag, ".jsonl")
            started = now()
            message, stdout, stderr, rc, seconds = self.call(prompt, base)
            if rc != 0 or '"turn.failed"' in stdout:
                if LIMIT_PATTERN.search(stderr + stdout):
                    self.stop.set()
                    self.log({"tag": tag, "call": base, "event": "rate_limit", "rc": rc})
                    return None, "rate_limit"
                reason = "codex exit %s" % rc
                self.log({"tag": tag, "call": base, "event": "process_failure", "rc": rc,
                          "stderr_tail": stderr[-300:]})
                continue
            transport = {"runner_version": RUNNER_VERSION, "codex_version": self.version,
                         "model_requested": self.args.model, "reasoning_effort": self.args.reasoning_effort,
                         "packet_id": packet_id, "events_file": base + ".jsonl", "prompt_sha256": sha256_text(prompt),
                         "frozen_prompt_sha256": sha256_text(self.frozen),
                         "kit_manifest_sha256": self.manifest["kit_manifest_sha256"],
                         "transport_note_sha256": sha256_text(TRANSPORT_NOTE), "event_types": event_types(stdout)}
            harness = {"reviewer_id": self.reviewer_id, "started_at": started, "completed_at": now(),
                       "minutes_spent": round(max(seconds, 1.0) / 60.0 / len(packet["items"]), 4),
                       "transport": transport}
            records, problems = finalize_output(message, packet, pass_no, harness)
            if records is None:
                reason = "invalid output: %s" % "; ".join(problems[:3])
                (self.out / "stderr" / (base + ".rejected.txt")).write_text(message, encoding="utf-8")
                self.log({"tag": tag, "call": base, "event": "invalid_output", "problems": problems[:20]})
                continue
            self.log({"tag": tag, "call": base, "event": "ok", "seconds": round(seconds, 1)})
            return records, "ok"

    def run_packet(self, packet_id: str) -> dict:
        result = {"packet_id": packet_id, "pass1": None, "pass2": None}
        paths = {n: self.out / "reviews" / ("pass%d" % n) / (safe_name(packet_id) + ".jsonl") for n in (1, 2)}
        if paths[1].exists():
            pass1, result["pass1"] = read_jsonl(paths[1]), "existing"
        else:
            pass1, result["pass1"] = self.review_pass(packet_id, 1, None)
            if pass1 is None:
                return result
            write_jsonl(paths[1], pass1)
        if paths[2].exists():
            result["pass2"] = "existing"
            return result
        pass2, result["pass2"] = self.review_pass(packet_id, 2, pass1)
        if pass2 is not None:
            write_jsonl(paths[2], pass2)
        return result


def select_packets(args: argparse.Namespace, manifest: dict) -> list:
    packets = args.packets or manifest["packets"]
    unknown = [p for p in packets if p not in manifest["packets"]]
    if unknown:
        raise SystemExit("Packets not in the kit: %s" % unknown)
    return packets


def dry_run(args: argparse.Namespace, kit: Path, out: Path, manifest: dict) -> int:
    """Write the exact prompts. Pass 2 holds a placeholder where the run inserts the locked pass-1 output."""

    frozen = (kit / "judge_prompt.md").read_text(encoding="utf-8")
    reviewer = "codex:%s:%s:%s" % (args.model, args.reasoning_effort, args.run_id)
    target = out / "dry_run_prompts"
    target.mkdir(parents=True, exist_ok=True)
    packets = select_packets(args, manifest)
    for packet_id in packets:
        for n in (1, 2):
            text = build_prompt(frozen, reviewer, n, load_packet(kit, packet_id, n), placeholder=True)
            (target / ("%s_pass%d.txt" % (safe_name(packet_id), n))).write_text(text, encoding="utf-8")
    info = {"dry_run": True, "model": args.model, "reasoning_effort": args.reasoning_effort, "packets": len(packets),
            "calls_without_retries": 2 * len(packets), "max_calls": 2 * MAX_ATTEMPTS * len(packets),
            "prompt_sha256": manifest["prompt_sha256"], "kit_manifest_sha256": manifest["kit_manifest_sha256"],
            "draft_kit": manifest["draft"]}
    (out / "dry_run.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(info, indent=2))
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    kit, out = Path(args.kit), Path(args.out)
    manifest = load_kit(kit)
    if args.dry_run:
        return dry_run(args, kit, out, manifest)
    if manifest["draft"]:
        raise SystemExit("Refusing: the kit was built from a draft prompt (dry runs only).")
    packets = select_packets(args, manifest)
    preflight(args)
    out.mkdir(parents=True, exist_ok=True)
    runner = Runner(args, kit, out, manifest, codex_version(args.codex))
    runner.check_resume()
    runner.log({"event": "run_start", "codex_version": runner.version, "n_packets": len(packets)})
    results = []
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        for res in pool.map(runner.run_packet, packets):
            results.append(res)
            print("%-20s pass1=%s pass2=%s" % (res["packet_id"], res["pass1"], res["pass2"]), flush=True)
    return finish(runner, results)


def finish(runner: Runner, results: list) -> int:
    done = ("ok", "existing")
    failed = [r for r in results if r["pass1"] not in done or r["pass2"] not in done]
    stopped = runner.stop.is_set()
    summary = {**runner.identity(), "codex_version": runner.version, "packets_complete": len(results) - len(failed),
               "packets_incomplete": len(failed), "stopped_for_rate_limit": stopped, "incomplete": failed,
               "finished_at": now()}
    (runner.out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    runner.log({"event": "run_end", "packets_incomplete": len(failed), "stopped_for_rate_limit": stopped})
    print(json.dumps({k: summary[k] for k in ("packets_complete", "packets_incomplete", "stopped_for_rate_limit")}))
    if stopped:
        print("Usage limit reached: rerun the same command after the window resets.", file=sys.stderr)
        return EXIT_RATE_LIMIT
    return 1 if failed else 0


def cmd_check(args: argparse.Namespace) -> int:
    print("codex version:", codex_version(args.codex))
    report = flag_report(args.codex) if shutil.which(args.codex) or Path(args.codex).exists() else {"ok": False}
    print("flags:", json.dumps(report))
    status = subprocess.run([args.codex, "login", "status"], capture_output=True, text=True, timeout=60,
                            env=clean_env())
    print("login status:", (status.stdout or status.stderr).strip(), "(exit %d)" % status.returncode)
    print("global instruction files:", global_instructions() or "none")
    return 0 if report.get("ok") and status.returncode == 0 else 1


def cmd_smoke(args: argparse.Namespace) -> int:
    preflight(args)
    with tempfile.TemporaryDirectory(prefix="judge_smoke_") as empty:
        last = Path(empty) / "last.txt"
        cmd = [args.codex, "exec", "--model", args.model, "--ephemeral", "--skip-git-repo-check", "--json",
               "--output-last-message", str(last)]
        if not args.keep_user_config:
            cmd.append("--ignore-user-config")
        cmd += ["-c", 'model_reasoning_effort="%s"' % args.reasoning_effort, "-"]
        proc = subprocess.run(cmd, input='Reply with exactly {"smoke": true} and nothing else.\n', capture_output=True,
                              text=True, cwd=empty, timeout=args.timeout, env=clean_env())
        message = last.read_text(encoding="utf-8") if last.exists() else ""
    print(json.dumps({"exit_code": proc.returncode, "final_message": message[:200],
                      "event_types": event_types(proc.stdout), "stderr_tail": (proc.stderr or "")[-300:]}, indent=2))
    return 0 if proc.returncode == 0 and "smoke" in message else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("check", "smoke", "run"):
        p = sub.add_parser(name)
        p.add_argument("--codex", default="codex", help="path to the Codex CLI")
        if name == "check":
            continue
        p.add_argument("--model", default=DEFAULT_MODEL)
        p.add_argument("--reasoning-effort", required=True, choices=EFFORTS, help="always explicit; no default")
        p.add_argument("--timeout", type=int, default=1800, help="seconds per call")
        p.add_argument("--keep-user-config", action="store_true")
        p.add_argument("--allow-user-instructions", action="store_true")
        if name == "run":
            p.add_argument("--kit", default=".")
            p.add_argument("--out", required=True)
            p.add_argument("--run-id", required=True)
            p.add_argument("--packets", nargs="*", default=None, help="a subset (trials: use a different --out)")
            p.add_argument("--workers", type=int, default=1)
            p.add_argument("--dry-run", action="store_true", help="write the prompts; never call codex")
    return parser


def main(argv: list | None = None) -> int:
    args = build_parser().parse_args(argv)
    return {"check": cmd_check, "smoke": cmd_smoke, "run": cmd_run}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
