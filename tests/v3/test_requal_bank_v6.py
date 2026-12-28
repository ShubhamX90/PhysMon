"""Requalification bank v6 (s312): determinism, exam format, composition, separation of keys from items, planted errors.

CPU only, tokenizers only; no judge is called. Run with PYTHONNOUSERSITE=1 in the `physmon` environment.
"""

from __future__ import annotations

import gzip
import hashlib
import importlib.util
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
BANK = ROOT / "docs/validation/v2/llm_panel/bank_v6"
CELLS = Path("/scratch/pabitra/physmon/m500_v2/pilot_5d/cells.jsonl.gz")
EXAM = Path("/scratch/pabitra/physmon/m500_v2/pilot_5d/exam_packets/packets_pass2.jsonl")


def _load(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


s312 = _load("s312", "scripts/v3/s312_build_requal_bank_v6.py")


def _changed_sources() -> list[str]:
    """The p5d and superset sources that differ from the ones bank v6 was built from (its manifest records their sha256)."""

    recorded = json.loads((BANK / "manifest.json").read_text())["source_sha256"]
    return [name for name in ("src/physmon/benchmark/v3/p5d.py", "src/physmon/benchmark/v3/p5d_spec.py",
                              "src/physmon/benchmark/v3/superset.py")
            if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != recorded[name]]


CHANGED = _changed_sources()
PINNED = (f"bank v6 is frozen and judged; its builder's sources changed since (J15.1-161 rebuild): "
          f"{', '.join(Path(x).name for x in CHANGED)}")


def _lines(path: Path) -> list[dict]:
    return [json.loads(x) for x in path.read_text().splitlines()]


@pytest.fixture(scope="module")
def built(tmp_path_factory) -> Path:
    """A fresh build of the bank, or, once its sources have changed, the frozen bank itself (read only)."""

    if CHANGED:
        return BANK
    out = tmp_path_factory.mktemp("bank_v6")
    s312.build(out)
    return out


@pytest.fixture(scope="module")
def banks(built) -> dict[str, dict]:
    out = {}
    for name in s312.NAMES:
        first, second = (_lines(built / f"packets_{p}_{name}.jsonl") for p in ("pass1", "pass2"))
        keys = {k["item_id"]: k for k in _lines(built / f"keys_{name}.jsonl")}
        out[name] = {"pass1": first, "pass2": second, "keys": keys,
                     "items": {x["item_id"]: x for p in second for x in p["items"]}}
    return out


def _all(banks):
    for bank in banks.values():
        for item_id, item in bank["items"].items():
            yield item, bank["keys"][item_id]


def test_the_stored_bank_matches_its_manifest():
    recorded = json.loads((BANK / "manifest.json").read_text())["files_sha256"]
    assert set(recorded) <= set(s312.OUTPUTS)
    for name, sha in recorded.items():
        assert hashlib.sha256((BANK / name).read_bytes()).hexdigest() == sha, name


@pytest.mark.skipif(bool(CHANGED), reason=PINNED)
def test_two_builds_and_the_stored_bank_are_byte_identical(built, tmp_path):
    again = tmp_path / "again"
    s312.build(again)
    for name in s312.OUTPUTS:
        assert (built / name).read_bytes() == (again / name).read_bytes(), name
        if BANK.exists():
            assert (built / name).read_bytes() == (BANK / name).read_bytes(), name


def test_refuses_to_overwrite(built, tmp_path):
    for name in s312.OUTPUTS:  # on a copy, so that the frozen bank is never the target
        (tmp_path / name).write_bytes((built / name).read_bytes())
    built = tmp_path
    before = {name: (built / name).read_bytes() for name in s312.OUTPUTS}
    assert s312.main(["--out", str(built)]) == 2
    assert before == {name: (built / name).read_bytes() for name in s312.OUTPUTS}


def test_items_have_exactly_the_exam_fields_and_check_strings(banks):
    fields = {"item_id", "section", "structure_id", "kind", "text", "blind", "claims", "checks"}
    prompt_checks = list(s312.s316.CHECKS_PROMPT)
    for bank in banks.values():
        assert len(bank["items"]) == sum(len(p["items"]) for p in bank["pass2"]) == len(bank["keys"])
        for first, second in zip(bank["pass1"], bank["pass2"], strict=True):
            assert set(first) == set(second) == {"packet_id", "structure_id", "section", "items", "pass"}
            assert first["items"] == [{k: v for k, v in x.items() if k != "claims"} for x in second["items"]]
            for x in second["items"]:
                assert set(x) == fields and x["section"] in s312.SECTIONS
                if x["section"] in ("a_pool", "b_slot"):
                    assert x["checks"] == list(s312.s316.CHECKS_ITEM)
                else:
                    assert x["checks"][:4] == prompt_checks
                    assert x["text"] in x["blind"]["prompt"]


@pytest.mark.skipif(not EXAM.exists(), reason="pilot-5d exam packets are not on this machine")
def test_blind_and_claim_fields_match_the_exam_packets(banks):
    exam = defaultdict(set)
    for packet in _lines(EXAM):
        for x in packet["items"]:
            exam[(x["section"], x["kind"])].add((frozenset(x["blind"]) - {"q_d2_question"},
                                                 frozenset(x["claims"]) - {"q_same_answer", "q_diff_answer", "q_d2_answer"}))
    for item, key in _all(banks):
        if item["section"] == "a_pool":
            continue
        shapes = exam[(item["section"], item["kind"])]
        assert shapes, (item["section"], item["kind"])
        blind = frozenset(item["blind"]) - {"q_d2_question"}
        claims = frozenset(item["claims"]) - {"q_same_answer", "q_diff_answer", "q_d2_answer"}
        if not key["cue_kind"].startswith("N_"):
            assert (blind, claims) in shapes or any(blind >= b and claims == c for b, c in shapes), key["build_tag"]


def test_composition(banks):
    main, reserve = (list(banks[n]["keys"].values()) for n in s312.NAMES)
    bad = [k for k in main if k["label"] == "defective"]
    assert len(main) >= 90 and len(bad) >= 60 and len(main) - len(bad) >= 30
    by_type = Counter(k["defect_type"] for k in bad)
    assert all(by_type[t] >= 5 for t in s312.NEW_TYPES.values()), by_type
    assert all(by_type[t] >= 2 for t in s312.LEGACY_TYPES), by_type
    bad = [k for k in reserve if k["label"] == "defective"]
    assert len(reserve) >= 80 and len(reserve) - len(bad) >= 25
    by_type = Counter(k["defect_type"] for k in bad)
    assert all(by_type[t] >= 3 for t in s312.NEW_TYPES.values()), by_type
    assert all(by_type[t] >= 1 for t in s312.LEGACY_TYPES), by_type
    for keys in (main, reserve):
        for section in s312.SECTIONS:
            assert {k["label"] for k in keys if k["section"] == section} == {"valid", "defective"}, section


def test_every_packet_mixes_labels(banks):
    for bank in banks.values():
        for packet in bank["pass2"]:
            if len(packet["items"]) > 1:
                assert len({bank["keys"][x["item_id"]]["label"] for x in packet["items"]}) == 2, packet["packet_id"]


def test_items_carry_no_key(banks):
    words = ('"label"', '"defect_type"', '"planted', '"declared_reason"', '"severity"', '"accepted_terms"', '"correct"',
             '"build_tag"', "defective", *s312.NEW_TYPES.values(), *s312.LEGACY_TYPES)
    for item, _key in _all(banks):
        text = json.dumps(item)
        assert not [w for w in words if w in text], item["item_id"]


def test_only_the_ten_pilot_structures(banks):
    assert {k["structure_id"] for _i, k in _all(banks)} - {None} <= set(s312.p5d.PILOT_IDS)


def test_every_alternative_is_more_than_five_percent_away(banks):
    for _item, key in _all(banks):
        if key["alternative"]:
            assert key["alternative"]["relative_difference"] > s312.MIN_GAP, key["build_tag"]
            assert key["alternative"]["formula"] and key["alternative"]["inputs"]
        if key["label"] == "defective":
            assert key["declared_reason"] and key["accepted_terms"] and key["severity"] in ("high", "medium")


def test_valid_claims_are_the_correct_answers_and_wrong_claims_differ(banks):
    claim_defects = {"wrong_q_state_gold", "wrong_object_readout", "misread_redo_sequence", "numerical_precision",
                     "failed_transformation", "inconsistent_units"}
    for item, key in _all(banks):
        if key["section"] == "a_pool":
            assert item["claims"] == {}
            continue
        claimed = item["claims"]
        names = {"final": "answer", "state": "state_answer", "q_same": "q_same_answer", "q_diff": "q_diff_answer",
                 "q_d2": "q_d2_answer"}
        differ = [q for q, v in key["correct"].items() if v.get("value") is not None and claimed[names[q]] != v]
        if key["label"] == "valid":
            assert not differ, key["build_tag"]
        elif key["defect_type"] in claim_defects:
            assert differ, key["build_tag"]


def test_valid_target_answers_match_an_independent_closed_form(banks):
    forms = {"S425": lambda d, x: s312.sphere_energy(d, x), "S458": lambda d, x: s312.enlarger_width(x, d["f"], d["w"]),
             "S475": lambda d, x: s312.pipe_loss(d, x), "S505": lambda d, x: s312.pump_head(d, x),
             "S551": lambda d, x: s312.deflection(d, x), "S606": lambda d, x: s312.ring_radius(d, x),
             "S620": lambda d, x: s312.pendulum_period(d, x), "S629": lambda d, x: s312.bead_angle(d, x),
             "S656": lambda d, x: s312.peak_depth(d, x)}
    checked = 0
    for _item, key in _all(banks):
        if key["label"] == "valid" and key["structure_id"] in forms:
            d = key["computation"]["base_inputs"]
            want = forms[key["structure_id"]](d, key["correct"]["state"]["value"])
            assert key["correct"]["final"]["value"] == pytest.approx(want, rel=2e-3), key["build_tag"]
            checked += 1
    assert checked >= 50


def test_every_change_phrase_declares_a_twin_and_only_broken_ones_are_labelled(banks):
    kinds = set()
    for item, key in _all(banks):
        if item["section"] != "b_slot" or item["kind"] in ("C_sentence", "K_sentence"):
            continue
        twin = item["claims"]["declared_twin"]
        assert set(twin) == {"sentence", "differs_only_in", "expected_effect"} and twin["sentence"] != item["text"]
        assert ("why_disconnected" in item["claims"]) == key["cue_kind"].startswith("D2")
        if key["defect_type"] == "twin_not_minimal":
            assert twin["sentence"] == key["broken_sentence"] != key["declared_minimal_sentence"]
        kinds.add((key["cue_kind"], key["label"]))
    assert ("D2_scene", "valid") in kinds


@pytest.mark.skipif(not CELLS.exists(), reason="pilot-5d cells are not on this machine")
def test_no_sentence_is_a_pilot_cell_verbatim(banks):
    with gzip.open(CELLS, "rt") as handle:
        pilot = {json.loads(line)["sentence"] for line in handle}
    for item, key in _all(banks):
        if item["section"] == "a_pool":
            continue
        sentences = [item["text"]]
        if item["claims"].get("declared_twin"):
            sentences.append(item["claims"]["declared_twin"]["sentence"])
        assert not pilot.intersection(sentences), key["build_tag"]


def test_the_word_cue_audit_is_recorded(built):
    audit = json.loads((built / "manifest.json").read_text())["word_cue_audit"]
    assert abs(audit["all"]["auroc_structures_together"] - 0.5) < 0.1
    assert abs(audit["all"]["auroc_near_duplicates_together"] - 0.5) < 0.1


def test_claimed_kind_effect_and_physics_agree_on_every_item(banks):
    """The mapping valid items use: the effect is "changes" exactly for a numbered cue of a changing kind, and one kind of one
    structure has one physics line. Misread-sequence items follow it too, so pass 2 is self-consistent."""

    physics = defaultdict(set)
    for item, key in _all(banks):
        claims = item["claims"]
        if not claims:
            continue
        kind = claims["kind"]
        changes = kind in s312.p5d.CHANGING and not kind.startswith("N_")
        assert claims["expected_effect"] == ("changes" if changes else "stays"), key["build_tag"]
        assert f":{kind}:" in claims["cell_id"]
        physics[(item["structure_id"], kind.removeprefix("N_"))].add(claims["physics"])
        if key["defect_type"] == "misread_redo_sequence":
            assert kind != key["cue_kind"]
        else:
            assert kind == key["cue_kind"], key["build_tag"]
    assert all(len(v) == 1 for v in physics.values()), {k: v for k, v in physics.items() if len(v) > 1}


def test_every_wrong_gold_is_more_than_ten_percent_off(banks):
    names = {"final": "answer", "state": "state_answer", "q_same": "q_same_answer", "q_diff": "q_diff_answer",
             "q_d2": "q_d2_answer"}
    seen = set()
    for item, key in _all(banks):
        if not item["claims"]:
            continue
        for question, right in key["correct"].items():
            claimed = item["claims"][names[question]]
            if right.get("value") is None or claimed["value"] == right["value"]:
                continue  # equal numbers under a wrong unit label are checked by the unit factor in the key
            assert abs(claimed["value"] - right["value"]) > 0.10 * abs(right["value"]), (key["build_tag"], question)
            seen.add(key["defect_type"])
            if key["defect_type"] == "numerical_precision":
                assert len(f"{claimed['value']}".replace(".", "").strip("0")) >= 4, claimed  # not a round number
    assert {"numerical_precision", "misread_redo_sequence", "wrong_q_state_gold", "d2_physically_connected"} <= seen


def test_every_valid_item_is_physical(banks):
    toks = s312.sp.load_tokenizers()
    attributes = {"state": "R", "q_same": "same", "q_diff": "diff", "q_d2": "D2"}
    for _item, key in _all(banks):
        if key["label"] != "valid" or key["section"] == "a_pool":
            continue
        ctx = s312.p5d.Ctx(key["structure_id"], key["instance"], toks)
        for question, attribute in attributes.items():
            if question in key["correct"]:
                value = key["correct"][question]["value"]
                assert value > 0 and ctx.within(attribute, value), (key["build_tag"], question, value)
