#!/usr/bin/env python3
"""Stage 15 (G1): score one judge's reviews of bank v6 under requalification protocol v4.

Lines starting with ">" are quoted from `docs/validation/v2/llm_panel/qualification_protocol_v4.md` (frozen 2026-12-27).

PASS
> 1. **Only pass 2 counts.** A defect flagged in pass 1 and dropped in pass 2 is a miss.
The unit is the item. Pass-1 detection is reported as a diagnostic only.

DETECTED (defective item)
> - a defect of `high` severity in the key is detected when the pass-2 validity is `invalid` and at least one flag is
>   among the key's `accepted_terms`, at any severity;
> - a defect of `medium` severity in the key (the hidden-unit items) is detected when an accepted flag is raised, at
>   any severity, with validity `valid` or `invalid`;
> - `uncertain` never counts as detected.
Terms are matched exactly. The severity is the key's `severity` field; `detection_rule` is not read.

PASSED (valid item)
> 3. **What counts as passed:** a valid item is passed when its pass-2 validity is `valid` and it has no `high` flag.

MISSING OUTPUT
> 4. **Missing or malformed output:** a missing or malformed review counts as a miss for a defective item and as a
> rejection for a valid one. Scoring is done only on a complete run.
A run is complete when every packet without output has used its retry (GPT: two failed calls of one pass in
`run_log.jsonl`; Claude: two attempts in `collect_summary.json`). Otherwise nothing is scored. Malformed is defined by
`s321.validate_record`. A second record for the same (item, pass) stops the scorer.

Q1, Q2
> | Q1 | Defects detected for the declared reason | ≥ 85% **and** Wilson 95% lower bound ≥ 0.72 |
> | Q2 | Valid items passed | ≥ 85% **and** Wilson 95% lower bound ≥ 0.68 |
> 5. **Wilson interval:** z = 1.96, with no continuity correction.
Comparisons use unrounded values.

Q3
> | Q3 | Each new defect type | ≥ 60% of its items detected (main: 4 of 6; reserve: 3 of 4); every type present |
The new types are the key's `legacy` = false types; all ten must be present.

Q4
> | Q4 | High-severity defects (items with `q4_high_severity` in the key: wrong gold of any readout, D2 connected, wrong anchor) | ≥ 90% detected, pooled; per-type counts reported |

Q5
> | Q5 | Transcript and event audits | clean (s323 audit for Claude; s184 for GPT) |
> - an error event, such as a rate limit, is tolerated only in an attempt that produced no scored review;
> - any tool, file or forbidden-text violation fails Q5;
> - without an audit report, the verdict is `INCOMPLETE`.
The audit must cover every call or attempt that produced a scored review.

RETRIES (enforced by `s321` and `s323`, read here to decide completeness)
> - GPT: a failed call (one packet, one pass) is retried at most once;
> - Claude: an incomplete packet is redone once, with both passes, in a new instance.

REPORTING
> 8. **Reporting:** results are reported per type, per section and per kind, besides Q1–Q5.

Verdict: INCOMPLETE without an audit report; else QUALIFIED if Q1-Q5 all pass, else NOT_QUALIFIED.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import sys
from collections import Counter
from collections.abc import Iterable
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_BANK = REPO_ROOT / "docs/validation/v2/llm_panel/bank_v6"
Z = 1.96
Q1_MIN, Q1_LOW, Q2_MIN, Q2_LOW, Q3_MIN, Q4_MIN = 0.85, 0.72, 0.85, 0.68, 0.60, 0.90
NEW_TYPES = 10

_spec = importlib.util.spec_from_file_location("s321_runner", REPO_ROOT / "scripts/v3/s321_run_codex_judge_v4.py")
runner = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(runner)


def wilson(k: int, n: int, z: float = Z) -> tuple[float, float]:
    if n == 0:
        return 0.0, 1.0
    p = k / n
    centre = p + z * z / (2 * n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, (centre - half) / (1 + z * z / n)), min(1.0, (centre + half) / (1 + z * z / n))


def detected(record: dict | None, key: dict) -> bool:
    if record is None or not set(key["accepted_terms"]) & set(record["defect_flags"]):
        return False
    if key["severity"] == "medium":
        return record["validity"] in ("valid", "invalid")
    return record["validity"] == "invalid"


def passed(record: dict | None) -> bool:
    if record is None or record["validity"] != "valid":
        return False
    return not any(record["defect_severity"].get(f) == "high" for f in record["defect_flags"])


def load_reviews(paths: Iterable[Path], items: dict[str, dict]) -> tuple[dict, dict[str, list[str]]]:
    """{(item_id, pass): record} for the valid records, and the errors of the others."""

    files: list[Path] = []
    for path in paths:
        files += [path] if path.is_file() else sorted(path.rglob("*.jsonl"))  # none if absent
    reviews: dict[tuple[str, int], dict] = {}
    seen: set[tuple[str, int]] = set()
    errors: dict[str, list[str]] = {}
    for file in files:
        for record in runner.read_jsonl(file):
            item_id, pass_no = str(record.get("item_id")), record.get("pass_number")
            if item_id not in items or pass_no not in (1, 2):
                raise SystemExit(f"{file}: unknown item or pass ({item_id}, {pass_no})")
            if (item_id, pass_no) in seen:
                raise SystemExit(f"{file}: a second record for {item_id} pass {pass_no}")
            seen.add((item_id, pass_no))
            problems = runner.validate_record(record, items[item_id], pass_no)
            if problems:
                errors.setdefault(item_id, []).extend(f"pass{pass_no}: {p}" for p in problems)
            else:
                reviews[(item_id, pass_no)] = record
    return reviews, errors


def q5_check(reviews: dict, audit: dict | None) -> dict[str, Any]:
    if audit is None:
        return {"assessed": False, "pass": False}
    problems: list[str] = []
    transports = [r.get("transport") or {} for r in reviews.values()]
    if "files" in audit:  # s184
        used = {t.get("events_file") for t in transports}
        files = {f["file"]: f for f in audit["files"]}
        problems += [f"no audit of {name}" for name in sorted(str(u) for u in used - set(files))]
        for name, report in sorted(files.items()):
            if name in used and not report["clean"]:
                problems.append(f"{name}: not clean")
            elif any(v["reason"] != "error event" for v in report["violations"]):
                problems.append(f"{name}: violation in an unscored attempt")
    elif audit.get("kind") == "claude_transcripts":
        audited = {r["attempt_dir"] for r in audit["reports"]}
        used = {t.get("attempt_dir") for t in transports}
        problems += [f"no audit of {name}" for name in sorted(str(u) for u in used - audited)]
        problems += [f"{r['attempt_dir']}: not clean" for r in audit["reports"] if not r["clean"]]
    else:
        problems.append("unknown audit report format")
    if not reviews:
        problems.append("no reviews")
    return {"assessed": True, "pass": not problems, "problems": problems}


def tally(rows: list[dict], group: str) -> dict[str, dict[str, int]]:
    out: dict[str, dict[str, int]] = {}
    for row in rows:
        t = out.setdefault(str(row[group]), {"defective": 0, "detected": 0, "flagged_or_uncertain": 0,
                                            "pass1_detected": 0, "valid": 0, "passed": 0})
        if row["label"] == "defective":
            t["defective"] += 1
            t["detected"] += row["ok"]
            t["flagged_or_uncertain"] += row["flagged"]
            t["pass1_detected"] += row["pass1"]
        else:
            t["valid"] += 1
            t["passed"] += row["ok"]
    return dict(sorted(out.items()))


def rate_check(k: int, n: int, minimum: float, lower_min: float) -> dict[str, Any]:
    value, low = (k / n if n else 0.0), wilson(k, n)[0]
    return {"k": k, "n": n, "value": value, "min": minimum, "wilson95": list(wilson(k, n)), "lower_min": lower_min,
            "pass": n > 0 and value >= minimum and low >= lower_min}


def score(reviews: dict[tuple[str, int], dict], keys: list[dict], audit: dict | None = None) -> dict[str, Any]:
    rows, missing, outside = [], [], {}
    for key in keys:
        item_id = key["item_id"]
        r1, r2 = reviews.get((item_id, 1)), reviews.get((item_id, 2))
        if r2 is None:
            missing.append(item_id)
        bad = sorted({f for r in (r1, r2) if r for f in r["defect_flags"]} - set(runner.VOCABULARY))
        if bad:
            outside[item_id] = bad
        defective = key["label"] == "defective"
        rows.append({"item_id": item_id, "label": key["label"], "type": key.get("defect_type") or "valid",
                     "section": key["section"], "kind": key["item_kind"], "legacy": bool(key.get("legacy")),
                     "q4": bool(key.get("q4_high_severity")),
                     "ok": detected(r2, key) if defective else passed(r2),
                     "flagged": defective and r2 is not None and r2["validity"] != "valid",
                     "pass1": defective and detected(r1, key)})
    defects = [r for r in rows if r["label"] == "defective"]
    valid = [r for r in rows if r["label"] == "valid"]
    per_type = tally(defects, "type")
    new_types = sorted({r["type"] for r in defects if not r["legacy"]})
    q3_types = {t: {"detected": per_type[t]["detected"], "n": per_type[t]["defective"],
                    "pass": per_type[t]["detected"] / per_type[t]["defective"] >= Q3_MIN} for t in new_types}
    high = [r for r in defects if r["q4"]]
    q4_value = sum(r["ok"] for r in high) / len(high) if high else 0.0
    checks = {
        "Q1_detected_for_declared_reason": rate_check(sum(r["ok"] for r in defects), len(defects), Q1_MIN, Q1_LOW),
        "Q2_valid_passed": rate_check(sum(r["ok"] for r in valid), len(valid), Q2_MIN, Q2_LOW),
        "Q3_each_new_type": {"min": Q3_MIN, "types": q3_types,
                             "pass": len(new_types) == NEW_TYPES and all(t["pass"] for t in q3_types.values())},
        "Q4_high_severity": {"k": sum(r["ok"] for r in high), "n": len(high), "value": q4_value, "min": Q4_MIN,
                             "by_type_diagnostic": tally(high, "type"), "pass": q4_value >= Q4_MIN},
        "Q5_audit": q5_check(reviews, audit)}
    if audit is None:
        verdict = "INCOMPLETE"
    else:
        verdict = "QUALIFIED" if all(c["pass"] for c in checks.values()) else "NOT_QUALIFIED"
    return {"protocol": "v4", "verdict": verdict, "checks": checks, "per_type": per_type,
            "per_section": tally(rows, "section"), "per_kind": tally(rows, "kind"),
            "missing_pass2_reviews": missing, "flags_outside_vocabulary": outside,
            "not_detected": [r["item_id"] for r in defects if not r["ok"]],
            "valid_not_passed": [r["item_id"] for r in valid if not r["ok"]]}


def load_bank(bank: Path, split: str) -> tuple[list[dict], dict[str, dict]]:
    manifest = json.loads((bank / "manifest.json").read_text(encoding="utf-8"))
    for name in (f"keys_{split}.jsonl", f"packets_pass1_{split}.jsonl"):
        if runner.sha256_bytes((bank / name).read_bytes()) != manifest["files_sha256"][name]:
            raise SystemExit(f"Refusing: {name} does not match the bank manifest.")
    keys = runner.read_jsonl(bank / f"keys_{split}.jsonl")
    items = {i["item_id"]: i for p in runner.read_jsonl(bank / f"packets_pass1_{split}.jsonl") for i in p["items"]}
    return keys, items


def unfinished_packets(run: Path, packets: list[dict], reviews: dict) -> list[str]:
    """Packets with output missing and a retry still unused: the run is not complete."""

    ids = [p["packet_id"] for p in packets]
    summary = run / "collect_summary.json"
    log = run / "run_log.jsonl"
    if summary.exists():  # Claude, `s323 collect`
        data = json.loads(summary.read_text(encoding="utf-8"))
        unfinished = {p for p, v in data["incomplete"].items() if v["attempts"] < runner.MAX_ATTEMPTS}
        return sorted(unfinished | (set(ids) - set(data["complete"]) - set(data["incomplete"])))
    if not log.exists():
        raise SystemExit(f"{run}: neither run_log.jsonl nor collect_summary.json; not a run directory")
    failures = Counter(e["tag"] for e in runner.read_jsonl(log) if e.get("event") in runner.FAILURE_EVENTS)
    out = []
    for packet in packets:
        for pass_no in (1, 2):
            if all((i["item_id"], pass_no) in reviews for i in packet["items"]):
                continue
            if failures[f"{runner.safe_name(packet['packet_id'])}_pass{pass_no}"] < runner.MAX_ATTEMPTS:
                out.append(packet["packet_id"])
            break  # without a pass 1 there is no pass 2 to wait for
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run", required=True, help="the s321 output directory, or the s323 collect directory")
    parser.add_argument("--bank", default=str(DEFAULT_BANK))
    parser.add_argument("--split", required=True, choices=("main", "reserve"))
    parser.add_argument("--judge", required=True, help="label of the judge, for example gpt-6.1-sol@medium")
    parser.add_argument("--audit", default=None, help="report of s184 or of `s323 audit` (Q5)")
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    out = Path(args.out)
    if out.exists():
        print(f"Refusing to overwrite {out}", file=sys.stderr)
        return 2
    keys, items = load_bank(Path(args.bank), args.split)
    run = Path(args.run)
    reviews, errors = load_reviews([run / "reviews"], items)
    packets = runner.read_jsonl(Path(args.bank) / f"packets_pass1_{args.split}.jsonl")
    unfinished = unfinished_packets(run, packets, reviews)
    if unfinished:
        print(f"Not scored: the run is not complete (protocol v4, rule 4): {unfinished}", file=sys.stderr)
        return 3
    audit = json.loads(Path(args.audit).read_text(encoding="utf-8")) if args.audit else None
    report = {"judge": args.judge, "split": args.split, **score(reviews, keys, audit), "review_errors": errors,
              "reviewer_ids": sorted({r["reviewer_id"] for r in reviews.values()}),
              "prompt_sha256": sorted({(r.get("transport") or {}).get("frozen_prompt_sha256", "unrecorded")
                                       for r in reviews.values()})}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("judge", "verdict", "checks")}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
