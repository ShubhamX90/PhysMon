"""The m500_v2 runner (s327): format rule, job rows, build and seal refusals, parse and grade, and a CPU plan-work-collect
with a character tokenizer and a fake backend (no model weights)."""

from __future__ import annotations

import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from physmon.benchmark import seal
from physmon.benchmark.v3 import scoring as sc
from physmon.benchmark.v3 import superset as sp
from physmon.models import generation as gen

ROOT = Path(__file__).resolve().parents[2]


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


s327 = _load("s327", "scripts/v3/s327_m500v2_run.py")


class CharTokenizer:
    """One token per character; the template is `<S>system<U>user<A>`."""

    bos_token_id = None
    chat_template = "stub"

    def apply_chat_template(self, messages, tokenize, add_generation_prompt):
        text = f"<S>{messages[0]['content']}<U>{messages[1]['content']}<A>"
        return {"input_ids": [ord(c) for c in text]} if tokenize else text

    def __call__(self, text, add_special_tokens=False, return_offsets_mapping=False):
        out = {"input_ids": [ord(c) for c in text], "offset_mapping": [(i, i + 1) for i in range(len(text))]}
        return SimpleNamespace(input_ids=out["input_ids"]) if not return_offsets_mapping else out


class StubTok:
    name = "stub"
    kwargs: dict = {}

    def __init__(self):
        self.tok = CharTokenizer()
        self.head = self.templated("\x01").split("\x01")[0]

    def templated(self, user):
        messages = [{"role": "system", "content": sp.SYSTEM_PROMPT}, {"role": "user", "content": user}]
        return self.tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)

    def ids(self, text):
        return [ord(c) for c in text]


def fake_row(cell_id: str, structure_id: str = "S425", unit: str = "m") -> dict:
    sentence = "The rod was lengthened by 2 m."

    def prompt(question: str, u: str) -> str:
        return f"Base text. {sentence}\n\n{question}\n{s327.format_line(sp.FORMATS, 'direct_w0', u)}"

    def contract(gold: float, u: str) -> dict:
        out = sc.contract(gold, u, None)
        out.pop("answer_format_instruction")
        return out

    return {"cell_id": cell_id, "structure_id": structure_id, "instance": 0, "kind": "R", "sentence": sentence,
            "slot_spans": {"amt": [26, 27]}, "prompt": prompt("How long?", unit), "gold_value": 5.0, "gold_unit": unit,
            "scoring": contract(5.0, unit), "prompt_q_state": prompt("How long is the rod?", "m"),
            "q_state": {"gold_value": 7.0, "gold_unit": "m", "scoring": contract(7.0, "m")},
            "q_same": None, "q_diff": None, "q_d2": None, "role": "FIRST_USE"}


def test_format_line_replacement():
    prompt = "A rod.\n\nHow long?\n" + sp.FORMATS["direct_w0"]
    reason = s327.with_format(prompt, sp.FORMATS, "reason_w0", "m")
    assert reason == "A rod.\n\nHow long?\n" + sp.FORMATS["reason_w0"]
    assert s327.with_format(prompt, sp.FORMATS, "direct_w0", "m") == prompt
    pure = "A rod.\n\nThe ratio?\n" + sp.FORMATS["direct_w0"].replace(" <unit>", "")
    assert s327.with_format(pure, sp.FORMATS, "reason_w0", "1").endswith("'Answer: <number>'.")
    with pytest.raises(ValueError, match="does not end with"):
        s327.with_format("A rod.\nHow long?", sp.FORMATS, "reason_w0", "m")


def test_job_ids_are_unique_and_deterministic():
    rows = [fake_row("M:S425:b"), fake_row("M:S425:a", unit="1")]
    jobs, texts, bad = s327.job_rows(rows, ["direct_w0", "reason_w0"], sp.FORMATS, StubTok())
    again = s327.job_rows(list(reversed(rows)), ["direct_w0", "reason_w0"], sp.FORMATS, StubTok())[0]
    assert jobs == again and not bad
    ids = [j["job_id"] for j in jobs]
    assert len(ids) == len(set(ids)) == 8  # two cells x (final, q_state) x two formats
    assert ids[0] == "M:S425:a|final|direct_w0"
    assert all(j["prompt_sha256"] in texts and "prompt" not in j for j in jobs)
    with pytest.raises(ValueError, match="duplicate job id"):
        s327.job_rows([rows[0], rows[0]], ["direct_w0"], sp.FORMATS, StubTok())


def test_plan_refuses_a_build_with_another_manifest(tmp_path):
    build = tmp_path / "b"
    build.mkdir()
    (build / "manifest.json").write_text("{}")
    subsample = {"builds": {str(build): hashlib.sha256(b"{}").hexdigest()}}
    assert s327.verify_builds(subsample, [build]) == subsample["builds"]
    (build / "manifest.json").write_text("{ }")
    with pytest.raises(SystemExit, match="differs from the one"):
        s327.verify_builds(subsample, [build])
    other = tmp_path / "c"
    other.mkdir()
    (other / "manifest.json").write_text("{}")
    with pytest.raises(SystemExit, match="not the builds"):
        s327.verify_builds(subsample, [other])


def test_seal_refuses_a_check_later_row_in_both_id_forms():
    roles = json.loads((ROOT / "docs/registry/v2/g1/m500_v2_roles.json").read_text())["roles"]
    later = next(k for k, v in sorted(roles.items()) if v["role"] == "CHECK_LATER")
    for form in (later, f"S0{later[1:]}", f"M250-{later}"):
        assert seal.check_spec({"dataset_dir": "x"}, [{"structure_id": "S425"}, {"structure_id": form}]), form
    assert seal.check_spec({"dataset_dir": "x"}, [{"structure_id": "S425"}]) == []
    # no drawn CHECK_LATER structure has a two-digit id, so the lean three-digit form is tried on a small policy
    policy = seal.Policy(roles_file=ROOT, pending_redraw=False, frozen_record_datasets=(), universe=frozenset({"S07"}),
                         cleared=frozenset())
    for form in ("S07", "S007"):
        assert seal.check_spec({"dataset_dir": "x"}, [{"structure_id": form}], policy), form


@pytest.mark.parametrize(("text", "hit", "status", "correct"), [
    ("Answer: 5 m", False, "COMPLETE", True),
    ("Some working.\nAnswer: 5.04 m\n", False, "COMPLETE", True),
    ("Answer: 5.2 m", False, "COMPLETE", False),
    ("Answer: 500 cm", False, "COMPLETE", False),  # the contract lists the gold unit only
    ("**Answer: 5 m**", False, "UNPARSEABLE", None),
    ("Answer: 5 m\nSo the rod is long.", False, "UNPARSEABLE", None),
    ("Answer: 4 m\nAnswer: 5 m", False, "MULTIPLE_CANDIDATES", None),
    ("The length is", True, "BUDGET_EXHAUSTED", None),
    ("", False, "EMPTY", None),
])
def test_parse_and_grade(text, hit, status, correct):
    contract = fake_row("x")["scoring"]
    g = s327.grade(text, contract, hit_token_limit=hit)
    assert (g["completion_status"], g["correct"]) == (status, correct)
    assert g["grade"] == (status if correct is None else ("correct" if correct else "wrong"))


def test_grade_units():
    micro = sc.contract(2.0, "\u03bcC", None)
    assert s327.grade("Answer: 2 \u00b5C", micro, hit_token_limit=False)["correct"] is True
    pure = sc.contract(2.0, "1", None)
    assert s327.grade("Answer: 2", pure, hit_token_limit=False)["correct"] is True
    assert s327.recover("**Answer: 5 m.**").value == 5.0


class FakeBackend:
    name = "fake"

    def generate(self, requests, max_new_tokens, sampling):
        return [gen.GenResult(r.request_id, "Answer: 5 m", 4, False, "stop", extra={"seed_scope": "batch"}) for r in requests]


def _gz(path: Path, records: list[dict]) -> None:
    with gzip.open(path, "wt", encoding="utf-8") as handle:
        handle.write("".join(json.dumps(r) + "\n" for r in records))


def test_plan_work_collect(tmp_path, monkeypatch):
    rows = [fake_row("M:S425:a"), fake_row("M:S425:b")]
    tok = StubTok()
    build = tmp_path / "build"
    build.mkdir()
    (build / "manifest.json").write_text("{}")
    offsets, spans = [], []
    for row in rows:
        off, span = {"id": row["cell_id"]}, {"id": row["cell_id"]}
        for label in ("final", "q_state"):
            readout = s327.readout_of(row, label)
            at = readout["prompt"].index("by 2 m") + 3
            head = len(tok.head)
            off[label] = {"slots": {"amt": [at, at + 1]}}
            by_format = {f: len(tok.ids(tok.templated(s327.with_format(readout["prompt"], sp.FORMATS, f,
                                                                       readout["gold_unit"]))))
                         for f in ("direct_w0", "reason_w0")}
            span[label] = {"slots": {"amt": [head + at, head + at + 1]}, "n_tokens": len(tok.templated(readout["prompt"])),
                           "n_tokens_by_format": by_format}
        offsets.append(off)
        spans.append(span)
    _gz(build / "offsets.jsonl.gz", offsets)
    _gz(build / "token_spans.stub.jsonl.gz", spans)
    model = tmp_path / "model"
    model.mkdir()
    (model / "generation_config.json").write_text(json.dumps({"temperature": 0.7}))
    manifest = tmp_path / "manifest.json"
    manifest.write_text(json.dumps({"revision": "r", "files": []}))
    subsample = tmp_path / "subsample.json"
    subsample.write_text(json.dumps({"ids": [r["cell_id"] for r in rows],
                                     "builds": {str(build): hashlib.sha256(b"{}").hexdigest()}}))
    monkeypatch.setattr(s327, "load_build", lambda b, wanted: (rows, {"answer_formats": sp.FORMATS}))
    monkeypatch.setattr(s327, "make_tokenizer", lambda model_dir, meta: tok)
    monkeypatch.setattr(s327, "load_tokenizer", lambda model_dir: tok.tok)
    monkeypatch.setattr(s327.s170, "env_versions", lambda env: s327.s170.current_versions())
    monkeypatch.setattr(s327.s170, "env_prefix", lambda env: tmp_path)
    monkeypatch.setattr(s327.s170, "build_backend", lambda spec, d, device: (tok.tok, FakeBackend()))
    monkeypatch.setenv("PHYSMON_SOURCE_COMMIT", "abc")
    runs, queue, results = str(tmp_path / "runs"), str(tmp_path / "queue"), str(tmp_path / "results")
    plan = ["plan", "--run-id", "t", "--runs-dir", runs, "--subsample", str(subsample), "--builds", str(build), "--model-key",
            "qwen_primary", "--model-path", str(model), "--manifest", str(manifest), "--backend", "hf", "--env", "physmon",
            "--k", "2", "--shard-size", "3"]
    assert s327.main(plan) == 0
    spec = json.loads((tmp_path / "runs/t/spec.json").read_text())
    assert spec["feasibility"]["a6_check_1"] == "pass" and spec["feasibility"]["span_slots_checked"] == 4
    assert (spec["n_jobs"], spec["n_pairs"], len(spec["shards"])) == (8, 16, 4)
    work = ["work", "--run-id", "t", "--runs-dir", runs, "--queue-root", queue, "--authorization-ref", "test", "--device",
            "cpu", "--model-path", str(model), "--expect-spec-sha256",
            hashlib.sha256((tmp_path / "runs/t/spec.json").read_bytes()).hexdigest()]
    assert s327.main([*work, "--check-only"]) == 0
    assert s327.main(work) == 0
    assert s327.main(["collect", "--run-id", "t", "--runs-dir", runs, "--queue-root", queue, "--results-dir", results]) == 0
    with gzip.open(tmp_path / "results/t/raw_records.jsonl.gz", "rt") as handle:
        records = [json.loads(line) for line in handle]
    summary = json.loads((tmp_path / "results/t/run_summary.json").read_text())
    assert len(records) == 16 and all(r["status"] == "OK" for r in records)
    assert {r["max_new_tokens"] for r in records if r["format"] == "reason_w0"} == {1536}
    assert {r["correct"] for r in records if r["readout"] == "final"} == {True}
    assert {r["correct"] for r in records if r["readout"] == "q_state"} == {False}
    assert summary["parse_rate_by_format"]["direct_w0"]["rate"] == 1.0
    # a prompts file that changed after the plan is refused before any model is loaded
    (tmp_path / "runs/t/prompts.jsonl.gz").write_bytes(gzip.compress(b""))
    assert s327.main([*work, "--check-only"]) == s327.s170.EXIT_SPEC


def test_dry_run_specs_cannot_be_run(tmp_path):
    (tmp_path / "d").mkdir()
    (tmp_path / "d/spec.json").write_text(json.dumps({"runner": s327.RUNNER, "dry_run": True, "shards": {}}))
    assert s327.main(["work", "--run-id", "d", "--runs-dir", str(tmp_path), "--authorization-ref", "t"]) == s327.s170.EXIT_SPEC


def test_register_refuses_a_runner_other_than_the_specs(tmp_path, monkeypatch):
    s173 = _load("s173", "scripts/v2/s173_submit_workqueue.py")
    (tmp_path / "data/v2/runs/t").mkdir(parents=True)
    (tmp_path / "data/v2/runs/t/spec.json").write_text(json.dumps({"runner": s327.RUNNER, "env_prefix": str(tmp_path)}))
    monkeypatch.setattr(s173, "REPO_ROOT", tmp_path)
    monkeypatch.setattr(s173, "seal_problems", lambda run_id, spec: [])
    with pytest.raises(SystemExit, match="spec's runner"):
        s173.main(["register", "--run-id", "t", "--active", str(tmp_path / "a.json")])


def test_dispatcher_runs_the_entrys_runner(tmp_path, monkeypatch):
    s174 = _load("s174", "scripts/v2/s174_dispatch.py")
    seen = []
    monkeypatch.setattr(s174.Path, "exists", lambda self: True)
    monkeypatch.setattr(s174.subprocess, "run", lambda cmd, **kw: seen.append(cmd) or SimpleNamespace(returncode=0))
    entry = {"run_id": "t", "commit": "c", "snapshot": str(tmp_path), "env_prefix": "/e", "spec_sha256": "s"}
    assert s174.run_entry(entry, 1000, "a") == 0 and s174.run_entry({**entry, "runner": s327.RUNNER}, 1000, "a") == 0
    assert seen[0][1].endswith("scripts/v2/s170_sampled_run.py") and seen[1][1] == str(tmp_path / s327.RUNNER)
