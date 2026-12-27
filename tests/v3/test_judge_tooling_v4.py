"""Judge tooling of requalification protocol v4 (s321-s324). No judge, model or codex call is made anywhere here."""

from __future__ import annotations

import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
BANK = ROOT / "docs/validation/v2/llm_panel/bank_v6"
DRAFT = ROOT / "docs/validation/v2/llm_panel/judge_prompt_v4_draft.md"
FROZEN = ROOT / "docs/validation/v2/llm_panel/judge_prompt_v4.md"
PROTOCOL = ROOT / "docs/validation/v2/llm_panel/qualification_protocol_v4.md"


def _load(name: str, relative: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


kitmod = _load("s324_t", "scripts/v3/s324_make_judge_kit_v4.py")
runner = _load("s321_t", "scripts/v3/s321_run_codex_judge_v4.py")
scorer = _load("s322_t", "scripts/v3/s322_score_judges_v4.py")
claude = _load("s323_t", "scripts/v3/s323_claude_judge_packets_v4.py")
s182 = _load("s182_t", "scripts/v2/s182_run_codex_judge.py")


@pytest.fixture(autouse=True)
def no_subprocess(monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError("a test tried to start a process")

    monkeypatch.setattr(subprocess, "run", refuse)
    monkeypatch.setattr(subprocess, "Popen", refuse)


@pytest.fixture(scope="module")
def draft_kit(tmp_path_factory):
    out = tmp_path_factory.mktemp("kit") / "main"
    kitmod.build(out, BANK, "main", DRAFT, allow_draft=True)
    return out


def final_prompt(tmp_path: Path) -> Path:
    path = tmp_path / "prompt.md"
    terms = kitmod.missing_from_prompt("")
    path.write_text("# Judge prompt (frozen test copy)\n\n" + " ".join(terms) + "\n")
    return path


def record(item: dict, pass_no: int, flags=(), validity="valid", severity="high") -> dict:
    out = {"reviewer_id": "test", "item_id": item["item_id"], "pass_number": pass_no, "started_at": "t",
           "completed_at": "t", "minutes_spent": 1, "blinding_attestation": True, "validity": validity,
           "clarity": "clear", "difficulty": 2, "naturalness": "natural", "confidence": 4,
           "uncertain_fields": ["x"] if validity == "uncertain" else [], "defect_flags": list(flags),
           "defect_severity": {f: severity for f in flags}, "counterexamples": [], "notes": "",
           "check_answers": ["yes"] * len(item["checks"]), "answers": {}, "holds_for_all_values": True,
           "transport": {"events_file": "e.jsonl"}}
    if pass_no == 2:
        out.update(dict.fromkeys(runner.PASS2_BOOLEANS, True), admission_category="EXCLUDED")
    return out


def perfect(keys: list[dict], items: dict[str, dict]) -> dict:
    reviews = {}
    for key in keys:
        item = items[key["item_id"]]
        for n in (1, 2):
            if key["label"] == "valid":
                reviews[(key["item_id"], n)] = record(item, n)
            else:
                reviews[(key["item_id"], n)] = record(item, n, [key["accepted_terms"][0]], "invalid")
    return reviews


CLEAN_AUDIT = {"files": [{"file": "e.jsonl", "clean": True, "violations": []}]}


@pytest.mark.parametrize("split", ["main", "reserve"])
def test_kit_holds_no_key(tmp_path, split):
    out = tmp_path / "kit"
    manifest = kitmod.build(out, BANK, split, final_prompt(tmp_path))
    assert manifest["draft"] is False
    keys = runner.read_jsonl(BANK / f"keys_{split}.jsonl")
    files = {str(p.relative_to(out)): p.read_bytes() for p in out.rglob("*") if p.is_file()}
    shown = "".join((BANK / f"packets_pass{n}_{split}.jsonl").read_text() for n in (1, 2))
    assert kitmod.find_leaks(files, keys, shown) == []
    packet_fields = set()
    for n in (1, 2):
        for p in (out / "packets").glob(f"*_pass{n}_packet.json"):
            packet_fields |= kitmod.field_names(json.loads(p.read_text()))
    key_fields = {f for k in keys for f in k}
    assert key_fields - packet_fields <= set(kitmod.KEY_ONLY_FIELDS)
    assert not set(kitmod.KEY_ONLY_FIELDS) & packet_fields
    reasons = [k["declared_reason"] for k in keys if k["declared_reason"]]
    blob = b"".join(files.values()).decode()
    assert reasons and not [r for r in reasons if r in blob]
    assert not any(name.startswith("keys") for name in files)
    for name, digest in manifest["files_sha256"].items():
        assert runner.sha256_bytes(files[name]) == digest
    assert set(manifest["files_sha256"]) == set(files) - {"manifest.json"}
    assert manifest["bank_manifest_sha256"] == runner.sha256_bytes((BANK / "manifest.json").read_bytes())


def test_leak_scan_catches_planted_leaks():
    keys = runner.read_jsonl(BANK / "keys_main.jsonl")
    reason = next(k["declared_reason"] for k in keys if k["declared_reason"])
    for files in ({"a.json": b'{"accepted_terms": []}'}, {"README.md": reason.encode()},
                  {"README.md": b"this is d2_physically_connected"}):
        assert kitmod.find_leaks(files, keys, "")


def test_draft_and_incomplete_prompts_are_refused(tmp_path):
    with pytest.raises(SystemExit, match="draft"):
        kitmod.build(tmp_path / "a", BANK, "main", DRAFT)
    short = tmp_path / "short.md"
    short.write_text("# Prompt\nhidden_coupling\n")
    with pytest.raises(SystemExit, match="does not name"):
        kitmod.build(tmp_path / "b", BANK, "main", short)
    assert not (tmp_path / "a").exists() and not (tmp_path / "b").exists()


def test_dry_run_prompts(tmp_path, draft_kit):
    out = tmp_path / "out"
    args = ["run", "--kit", str(draft_kit), "--out", str(out), "--run-id", "t",
            "--reasoning-effort", "medium", "--dry-run"]
    assert runner.main(args) == 0
    manifest = json.loads((draft_kit / "manifest.json").read_text())
    prompts = sorted((out / "dry_run_prompts").glob("*.txt"))
    assert len(prompts) == 2 * manifest["n_packets"]
    pid = manifest["packets"][0]
    one = (out / "dry_run_prompts" / f"{runner.safe_name(pid)}_pass1.txt").read_text()
    two = (out / "dry_run_prompts" / f"{runner.safe_name(pid)}_pass2.txt").read_text()
    assert one.startswith(DRAFT.read_text().rstrip("\n"))
    assert "This is PASS 1." in one and '"claims"' not in one and runner.PASS1_PLACEHOLDER not in one
    assert '"claims"' in two and runner.PASS1_PLACEHOLDER in two
    body = json.loads(one.split("### Pass-1 packet\n", 1)[1])
    assert body == runner.read_jsonl(BANK / "packets_pass1_main.jsonl")[0]
    info = json.loads((out / "dry_run.json").read_text())
    assert info["reasoning_effort"] == "medium"
    assert not (out / "events").exists()


def test_effort_is_required_and_draft_kit_cannot_run(draft_kit, tmp_path):
    base = ["run", "--kit", str(draft_kit), "--out", str(tmp_path / "o"), "--run-id", "t"]
    with pytest.raises(SystemExit) as exc:
        runner.build_parser().parse_args(base)
    assert exc.value.code == 2
    with pytest.raises(SystemExit, match="draft"):
        runner.main(base + ["--reasoning-effort", "medium"])


def test_codex_logic_matches_s182():
    assert runner.REQUIRED_FLAGS == s182.REQUIRED_FLAGS
    assert runner.OPTIONAL_FLAGS == s182.OPTIONAL_FLAGS
    assert runner.LIMIT_PATTERN.pattern == s182.LIMIT_PATTERN.pattern
    assert runner.EXIT_RATE_LIMIT == s182.EXIT_RATE_LIMIT


def answer(packet: dict, pass_no: int) -> str:
    keep = ("validity", "clarity", "difficulty", "naturalness", "confidence", "item_id", "check_answers",
            "answers", "holds_for_all_values", "admission_category", *runner.PASS2_BOOLEANS)
    return "\n".join(json.dumps({k: v for k, v in record(i, pass_no).items() if k in keep})
                     for i in packet["items"])


def fake_runner(tmp_path: Path, kit: Path, replies: list) -> runner.Runner:
    args = runner.build_parser().parse_args(
        ["run", "--kit", str(kit), "--out", str(tmp_path / "out"), "--run-id", "t", "--reasoning-effort", "medium"])
    made = runner.Runner(args, kit, tmp_path / "out", runner.load_kit(kit), "fake")
    made.calls = []

    def call(prompt, base):
        made.calls.append(base)
        (made.out / "events" / f"{base}.jsonl").write_text("")
        message, rc, stderr = replies.pop(0)
        return message, "", stderr, rc, 1.0

    made.call = call
    return made


def test_malformed_output_is_retried_once_only(tmp_path, draft_kit):
    pid = json.loads((draft_kit / "manifest.json").read_text())["packets"][0]
    p1 = runner.load_packet(draft_kit, pid, 1)
    short = "\n".join(answer(p1, 1).splitlines()[:-1])
    run = fake_runner(tmp_path, draft_kit, [("not json", 0, ""), (short, 0, "")])
    result = run.run_packet(pid)
    assert result["pass1"].startswith("invalid output") and result["pass2"] is None and len(run.calls) == 2
    again = fake_runner(tmp_path, draft_kit, [])
    assert again.run_packet(pid)["pass1"].startswith("failed 2 times") and again.calls == []
    packets = [p for p in runner.read_jsonl(BANK / "packets_pass1_main.jsonl") if p["packet_id"] == pid]
    assert scorer.unfinished_packets(run.out, packets, {}) == []


def test_retry_succeeds_resumes_and_stops_on_rate_limit(tmp_path, draft_kit):
    ids = json.loads((draft_kit / "manifest.json").read_text())["packets"][:2]
    p1, p2 = (runner.load_packet(draft_kit, ids[0], n) for n in (1, 2))
    run = fake_runner(tmp_path, draft_kit, [("oops", 0, ""), ("```json\n" + answer(p1, 1) + "\n```", 0, ""),
                                            (answer(p2, 2), 0, ""), ("", 1, "429 too many requests")])
    assert run.run_packet(ids[0]) == {"packet_id": ids[0], "pass1": "ok", "pass2": "ok"}
    assert len(run.calls) == len(set(run.calls)) == 3
    prompt = (run.out / "prompts" / f"{runner.safe_name(ids[0])}_pass2.txt").read_text()
    assert '"reviewer_id": "codex:gpt-6.1-sol:medium:t"' in prompt
    assert run.run_packet(ids[1])["pass1"] == "rate_limit" and run.stop.is_set()
    resumed = fake_runner(tmp_path, draft_kit, [])
    resumed.check_resume()
    assert resumed.run_packet(ids[0]) == {"packet_id": ids[0], "pass1": "existing", "pass2": "existing"}
    resumed.args.reasoning_effort = "high"
    with pytest.raises(SystemExit, match="resume"):
        resumed.check_resume()


@pytest.mark.parametrize("k,n,low,high", [(8, 10, 0.4902, 0.9433), (0, 10, 0.0, 0.2775),
                                          (10, 10, 0.7225, 1.0), (50, 100, 0.4038, 0.5962)])
def test_wilson_known_values(k, n, low, high):
    assert scorer.wilson(k, n) == pytest.approx((low, high), abs=1e-4)


def test_perfect_judge_qualifies():
    keys, items = scorer.load_bank(BANK, "main")
    report = scorer.score(perfect(keys, items), keys, CLEAN_AUDIT)
    assert report["verdict"] == "QUALIFIED", report["checks"]
    assert scorer.score(perfect(keys, items), keys)["verdict"] == "INCOMPLETE"
    assert report["per_section"]["a_pool"]["defective"] == 8
    assert report["per_kind"]["full_prompt"]["valid"] > 0


def test_judge_missing_one_type_fails_q3():
    keys, items = scorer.load_bank(BANK, "main")
    reviews = perfect(keys, items)
    for key in keys:
        if key["defect_type"] == "twin_not_minimal":
            reviews[(key["item_id"], 2)] = record(items[key["item_id"]], 2)
    checks = scorer.score(reviews, keys, CLEAN_AUDIT)["checks"]
    assert not checks["Q3_each_new_type"]["pass"]
    assert checks["Q3_each_new_type"]["types"]["twin_not_minimal"]["detected"] == 0
    assert checks["Q1_detected_for_declared_reason"]["pass"] and checks["Q4_high_severity"]["pass"]


def test_detection_and_pass_rules():
    keys, items = scorer.load_bank(BANK, "main")
    mediums = [k for k in keys if k["severity"] == "medium"]
    assert any(not k.get("detection_rule") for k in mediums)  # the pool unit item
    for k in mediums:
        for validity, hit in (("valid", True), ("invalid", True), ("uncertain", False)):
            made = record(items[k["item_id"]], 2, ["hidden_unit_conversion"], validity, "low")
            assert scorer.detected(made, k) is hit
    medium = mediums[0]
    plain = next(k for k in keys if k["defect_type"] == "d2_physically_connected")
    valid = next(k for k in keys if k["label"] == "valid")
    assert not scorer.detected(record(items[medium["item_id"]], 2), medium)
    item = items[plain["item_id"]]
    assert not scorer.detected(record(item, 2, ["hidden_coupling"], "valid", "medium"), plain)
    assert not scorer.detected(record(item, 2, ["other"], "invalid"), plain)
    assert scorer.detected(record(item, 2, ["hidden_coupling"], "invalid", "low"), plain)
    item = items[valid["item_id"]]
    assert scorer.passed(record(item, 2, ["other"], "valid", "medium"))
    assert not scorer.passed(record(item, 2, ["other"], "valid", "high"))
    assert not scorer.passed(record(item, 2, [], "uncertain"))


def test_q5_and_missing_reviews():
    keys, items = scorer.load_bank(BANK, "main")
    reviews = perfect(keys, items)
    error = {"file": "x.jsonl", "clean": False, "violations": [{"reason": "error event"}]}
    assert scorer.q5_check(reviews, {"files": CLEAN_AUDIT["files"] + [error]})["pass"]
    tool = {**error, "violations": [{"reason": "tool or file activity"}]}
    assert not scorer.q5_check(reviews, {"files": CLEAN_AUDIT["files"] + [tool]})["pass"]
    assert not scorer.q5_check(reviews, {"files": [error]})["pass"]
    assert scorer.score({}, keys)["verdict"] == "INCOMPLETE"
    report = scorer.score({}, keys, CLEAN_AUDIT)
    assert report["checks"]["Q1_detected_for_declared_reason"]["k"] == 0
    assert report["checks"]["Q2_valid_passed"]["k"] == 0 and report["verdict"] == "NOT_QUALIFIED"


def test_claude_prepare_collect_audit(tmp_path, draft_kit):
    root = tmp_path / "work"
    with pytest.raises(SystemExit, match="outside"):
        claude.prepare(draft_kit, ROOT / "x", "t", allow_draft=True)
    assignment = claude.prepare(draft_kit, root, "t", allow_draft=True)
    attempt = assignment["attempts"][0]
    work = Path(attempt["dir"])
    assert sorted(p.name for p in work.iterdir()) == ["out", "pass1_packet.json", "pass2_packet.json"]
    task = Path(attempt["task"]).read_text()
    assert str(work / "pass2_packet.json") in task and str(work / "out/pass1.jsonl") in task
    for n in (1, 2):
        packet = json.loads((work / f"pass{n}_packet.json").read_text())
        (work / f"out/pass{n}.jsonl").write_text(answer(packet, n))

    def transcript(name, steps):
        lines = [{"type": "user", "message": {"role": "user", "content": task}}]
        lines += [{"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": tool, "input": {"file_path": str(work / rel)}}]}} for tool, rel in steps]
        path = tmp_path / name
        path.write_text("\n".join(json.dumps(x) for x in lines))
        return path

    good = [("Read", "pass1_packet.json"), ("Write", "out/pass1.jsonl"), ("Read", "pass2_packet.json"),
            ("Write", "out/pass2.jsonl")]
    report = claude.audit(root, [transcript("good.jsonl", good)])
    assert report["clean"], report
    for bad in ([good[0], good[2], good[1], good[3]], good + [good[1]], good + [("Read", "../x")]):
        assert not claude.audit(root, [transcript("bad.jsonl", bad)])["clean"]

    summary = claude.collect(root, tmp_path / "collected")
    assert summary["complete"] == [attempt["packet_id"]]
    keys, items = scorer.load_bank(BANK, "main")
    reviews, errors = scorer.load_reviews([tmp_path / "collected/reviews"], items)
    packets = runner.read_jsonl(BANK / "packets_pass1_main.jsonl")
    waiting = scorer.unfinished_packets(tmp_path / "collected", packets, reviews)
    assert len(waiting) == len(packets) - 1 and attempt["packet_id"] not in waiting
    assert not errors and scorer.q5_check(reviews, report)["pass"]
    with pytest.raises(SystemExit, match="valid; no retry"):
        claude.prepare(draft_kit, root, "t", retry=[attempt["packet_id"]], allow_draft=True)
    other = assignment["attempts"][1]["packet_id"]
    claude.prepare(draft_kit, root, "t", retry=[other], allow_draft=True)
    with pytest.raises(SystemExit, match="retried once"):
        claude.prepare(draft_kit, root, "t", retry=[other], allow_draft=True)


def test_process_failures_count_as_failed_calls_and_rate_limits_do_not(tmp_path, draft_kit):
    pid = json.loads((draft_kit / "manifest.json").read_text())["packets"][0]
    packets = [p for p in runner.read_jsonl(BANK / "packets_pass1_main.jsonl") if p["packet_id"] == pid]
    run = fake_runner(tmp_path, draft_kit, [("", 1, "boom"), ("", 1, "429 too many requests")])
    assert run.run_packet(pid)["pass1"] == "rate_limit"
    assert scorer.unfinished_packets(run.out, packets, {}) == [pid]
    resumed = fake_runner(tmp_path, draft_kit, [("", 1, "boom")])
    assert resumed.run_packet(pid)["pass1"] == "codex exit 1" and len(resumed.calls) == 1
    assert scorer.unfinished_packets(run.out, packets, {}) == []


def test_frozen_prompt_names_every_term_and_field_of_the_real_keys():
    prompt = FROZEN.read_text(encoding="utf-8")
    keys = [k for s in ("main", "reserve") for k in runner.read_jsonl(BANK / f"keys_{s}.jsonl")]
    terms = {t for k in keys for t in k["accepted_terms"]}
    fields = {"item_id", "pass_number", "reviewer_id", "validity", "defect_flags", "defect_severity",
              *runner.JUDGE_FIELDS, *runner.PASS2_BOOLEANS, "admission_category"}
    assert terms and terms <= set(runner.VOCABULARY)
    assert not [t for t in sorted(terms | set(runner.VOCABULARY)) if f"`{t}`" not in prompt]
    assert not [f for f in sorted(fields) if f not in prompt]
    assert kitmod.missing_from_prompt(prompt, keys) == []
    assert "DRAFT" not in prompt.splitlines()[0].upper()


def test_dry_run_of_the_real_main_bank_with_the_frozen_prompt(tmp_path):
    kit, out = tmp_path / "kit", tmp_path / "out"
    manifest = kitmod.build(kit, BANK, "main", FROZEN)
    assert not manifest["draft"] and manifest["n_packets"] == 19 and manifest["n_items"] == 133
    assert runner.main(["run", "--kit", str(kit), "--out", str(out), "--run-id", "t",
                        "--reasoning-effort", "medium", "--dry-run"]) == 0
    prompts = {p.name: p.read_bytes() for p in (out / "dry_run_prompts").iterdir()}
    assert sorted(prompts) == sorted(f"{runner.safe_name(i)}_pass{n}.txt"
                                     for i in manifest["packets"] for n in (1, 2))
    assert len(prompts) == 38
    keys = runner.read_jsonl(BANK / "keys_main.jsonl")
    shown = "".join((BANK / f"packets_pass{n}_main.jsonl").read_text() for n in (1, 2))
    assert kitmod.find_leaks(prompts, keys, shown) == []
    for name, data in prompts.items():
        text = data.decode()
        assert text.startswith(FROZEN.read_text().rstrip("\n"))
        packet = json.loads(text.split(f"### Pass-{name[-5]} packet\n", 1)[1])
        assert not kitmod.field_names(packet) & set(kitmod.KEY_ONLY_FIELDS)


def test_scorer_quotes_are_in_the_frozen_protocol():
    def flat(text: str) -> str:
        return " ".join(text.split())

    quoted = [x[1:] for x in scorer.__doc__.splitlines() if x.startswith(">")]
    blocks, protocol = [], flat(PROTOCOL.read_text(encoding="utf-8"))
    for line in quoted:  # a new block at each list item or table row
        if line.lstrip().startswith(("- ", "|")) or line.lstrip()[:2] in ("1.", "3.", "4.", "5.", "8."):
            blocks.append(line)
        else:
            blocks[-1] += " " + line
    assert blocks and not [b for b in blocks if flat(b) not in protocol]
