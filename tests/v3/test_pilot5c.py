"""Tests of pilot 5c: the revised m500_v2 superset on the ten FIRST_USE structures (tokenizers only, no model)."""

from __future__ import annotations

import copy
import math
from collections import Counter
from pathlib import Path

import pytest

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v3 import p5c
from physmon.benchmark.v3 import p5c_checks as chk
from physmon.benchmark.v3 import p5c_release as rl
from physmon.benchmark.v3 import p5c_spec as ss
from physmon.benchmark.v3 import superset as sp
from physmon.benchmark.v3 import superset_schema as sch

pytestmark = pytest.mark.skipif(not all(Path(m["path"], "tokenizer.json").exists() for m in sp.MODELS.values()),
                                reason="local tokenizers are not available on this machine")

# no D2 and a K cell; moved-part events with D2; a C cell and the changed R input
SIDS = ("S425", "S458", "S505")


@pytest.fixture(scope="module")
def toks():
    return sp.load_tokenizers()


@pytest.fixture(scope="module")
def built(toks):
    out = p5c.build_all(toks, ids=SIDS)
    p5c.add_token_spans(out["rows"], toks)
    p5c.add_first_diff(out["rows"], toks)
    chk.chk.compute_predictability(out["rows"])
    out["cells"] = {r["cell_id"]: r for r in out["rows"]}
    return out


def test_specs_cover_the_ten_structures_and_state_their_limits():
    assert set(ss.SPECS) == set(p5c.PILOT_IDS) and len(p5c.PILOT_IDS) == 10
    for sid, sd in ss.SPECS.items():
        assert not any(c.isdigit() for c in sd.scene), sid
        assert (sd.d2 is None) == bool(sd.d2_infeasible), sid
        assert (len(sd.signs) == 2) == (sd.sign_note == "both"), sid
        assert sd.isolation, sid
    assert [s for s, sd in ss.SPECS.items() if sd.d2 is None] == ["S425"]


def test_tier_e_has_six_free_sentences_per_kind_and_they_are_not_one_skeleton():
    total = []
    for sid in p5c.PILOT_IDS:
        blocks = p5c.tier_e_text(sid)
        sentences = [s for block in blocks.values() for s in block]
        assert all(s.count("{q}") == 1 for s in sentences), sid
        assert len(set(sentences)) == len(sentences), sid
        total += sentences
    assert len(total) >= 1200


def test_render_natural_marks_the_spans():
    text, spans = p5c.render_natural("Today <the flask> got {q} more ~water~ |and kept it|.", "4.5 L")
    assert text == "Today the flask got 4.5 L more water and kept it."
    assert {k: text[a:b] for k, (a, b) in spans.items()} == {
        "dest": "the flask", "quantity": "4.5 L", "change": "water", "clause": "and kept it"}


def test_wording_rules_catch_the_reviewed_defects():
    for bad in ("The change remained in force after that.", "It was put back before any reading.", "It was later restored.",
                "the column that is on the enlarger", "and the same change has been kept"):
        assert chk.wording_problems(bad), bad
    assert not chk.wording_problems("The detector that the cone strikes was slid back.")
    mover = {"sentence": "Today the flask was given the 11 L chamber.", "kind": "R_scene", "object": "mover", "tier": "M",
             "cell_class": "primary", "sign": 1}
    assert any("installation" in p for p in chk.cue_sentence_problems(mover))
    redone = {"sentence": "The change was undone, then made again.", "kind": "R_redone", "object": "target", "tier": "M",
              "cell_class": "primary", "sign": 1}
    assert any("still in place" in p for p in chk.cue_sentence_problems(redone))


def test_certificates_pass_and_d2_is_a_stated_same_unit_disconnected_value(built):
    assert all(c["passed"] for c in built["certificates"])
    assert chk.premise_gate(built["rows"], built["certificates"])["gate_pass"]
    assert chk.chk.domain_gate(built["certificates"])["gate_pass"]
    for (sid, _i), ctx in built["contexts"].items():
        if ctx.sd.d2 is None:
            assert not any(r["kind_family"] == "D2" for r in built["rows"] if r["structure_id"] == sid)
            continue
        s = ctx.d2_structure
        assert ctx.sd.d2.node not in gr.ancestors(s, s.target) and ctx.input_name in gr.ancestors(s, s.target)
        assert ctx.sd.d2.unit == ctx.unit
        assert f"{sp.fmt_num(ctx.d2_base)} " in " ".join(ctx.link)
        assert p5c.disconnected_certificate(ctx)["gold_unchanged"]


def test_d2_has_its_own_state_question_and_lure_covariates(built):
    cells = [r for r in built["rows"] if r["kind"] == "D2" and r["value_index"] is not None and r["tier"] == "M"]
    assert cells
    for r in cells:
        ctx = built["contexts"][(r["structure_id"], r["instance"])]
        assert math.isclose(r["q_d2"]["gold_value"], ctx.d2_base + r["sign"] * ctx.values[r["value_index"]])
        assert r["q_d2"]["question"] in r["prompt_q_d2"] and r["q_d2"]["scoring"]["gold_value"] == r["q_d2"]["gold_value"]
        assert r["q_state"]["gold_value"] == ctx.x
        assert r["lure"]["same_unit"] and 0 <= r["lure"]["lexical_overlap_jaccard"] < 1
        assert r["lure"]["naive_relevance_rating"] is None
    assert any(r["q_d2"] and r["q_d2"]["gold_value"] == r["q_d2"]["base_value"] for r in built["rows"] if "undone" in r["kind"])


def test_golds_and_state_golds_follow_the_graph(built):
    for r in built["rows"]:
        ctx = built["contexts"][(r["structure_id"], r["instance"])]
        if r["kind_family"] == "control":
            continue
        if r["expected_effect"] == "changes":
            graph, solver = ctx.gold(r["sign"], r["value"])
            assert math.isclose(graph, solver, rel_tol=1e-6) and r["gold_value"] == graph
            assert math.isclose(r["q_state"]["gold_value"], ctx.x + r["sign"] * r["value"])
        else:
            assert r["gold_value"] == ctx.base_gold and r["q_state"]["gold_value"] == ctx.x


def test_scene_values_have_questions_contracts_and_misuse_foils(built):
    seen = Counter()
    for r in built["rows"]:
        if r["q_scene"] is None:
            continue
        ctx = built["contexts"][(r["structure_id"], r["instance"])]
        level = r["q_scene"]["level"]
        base = ctx.scene_base[level]
        kind = r.get("control_of") or r["kind"]
        want = base if "undone" in kind else base + r["sign"] * ctx.values[r["value_index"]]
        assert math.isclose(r["q_scene"]["gold_value"], want), r["cell_id"]
        assert r["q_scene"]["scoring"]["rel_tol"] == 0.01 and ctx.value_sentence in r["prompt_q_scene"]
        assert {f"scene_{level}_as_input", f"scene_{level}_applied"} <= set(r["foils"])
        seen[(r["structure_id"], level)] += 1
    assert set(seen) == {(s, lv) for s in SIDS for lv in p5c.LEVELS}


def test_direction_and_scene_order_are_crossed_inside_every_structure(built):
    report = chk.counterbalance_gate(built["rows"], built["pairs"])
    assert report["gate_pass"], report["flagged"][:5]
    for sid in SIDS:
        for i in p5c.INSTANCES:
            design = report["design"][f"{sid} i{i}"]
            assert set(design["sign"]) == {"1", "-1"} and set(design["scene_order"]) == set(p5c.ORDERS)
            assert len(design["sign_x_order"]) == 4
    for r in [r for r in built["rows"][:3000] if r["kind"] != "base_reorder"]:  # the reorder control moves a head sentence
        before = r["prompt"].index(built["contexts"][(r["structure_id"], r["instance"])].scene_sentence)
        head = r["prompt"].index(built["contexts"][(r["structure_id"], r["instance"])].head[-1])
        assert (before < head) == (r["scene_order"] == "before")
    broken = [r for r in built["rows"] if not (r["sign"] == -1 and r["kind"] == "R")]
    assert not chk.counterbalance_gate(broken, built["pairs"])["gate_pass"]


def test_moved_part_events_have_the_same_changing_share_as_direct_events(built):
    cells = [r for r in built["rows"] if r["structure_id"] == "S458" and chk.is_factorial(r)]
    share = {}
    for mover in (True, False):
        sub = [r for r in cells if (r["object"] == "mover") is mover]
        share[mover] = sum(r["expected_effect"] == "changes" for r in sub) / len(sub)
    assert math.isclose(share[True], 4 / 18) and math.isclose(share[False], 4 / 18)


def test_twins_alignment_and_controls(built, toks):
    report = chk.twin_diff_gate(built["cells"], built["pairs"])
    assert report["gate_pass"], report["failures"][:3]
    assert {"T-obj", "T-undo", "T-redo", "T-attr", "T-scene", "T-time", "T-value", "T-N", "E-T-N"} <= set(report["by_pair_type"])
    align = chk.alignment_gate(built["cells"], built["pairs"], toks)
    assert align["gate_pass"], (align["totals"], align["unmatched_examples"])
    assert chk.chk.controls_gate(built["rows"], built["pairs"])["gate_pass"]
    cells = built["cells"]
    for p in built["pairs"]:
        if p["pair_type"] == "C-nocue":
            assert cells[p["a"]]["scene_order"] == cells[p["b"]]["scene_order"]


def test_linter_readout_separation_and_tier_e_share(built):
    lint = chk.linter_gate(built["rows"], built["certificates"])
    assert lint["gate_pass"], (lint["errors"][:5], lint["duplicate_examples"])
    report = chk.readout_separation_gate(built["rows"])
    assert report["gate_pass"], report["failures"][:5]
    broken = copy.deepcopy([r for r in built["rows"] if r["kind"] == "R"][:1])
    broken[0]["q_state"]["gold_value"] = broken[0]["gold_trace"]["input"]["base"] * 1.01
    assert not chk.readout_separation_gate(broken)["gate_pass"]
    assert chk.foil_report(built["rows"])["gate_pass"]
    share = chk.chk.tier_e_share_gate(built["rows"])
    assert share["gate_pass"] and share["distinct_shares"] == ["1/5"], share


def test_compare_ratio_is_not_a_constant_and_k_tests_the_condition(built):
    ratios = {(r["structure_id"], r["instance"], round(r["gold_value"], 2)) for r in built["rows"] if r["kind"] == "compare_ratio"}
    assert len({x[2] for x in ratios}) == len(ratios) == 2 * len(SIDS)
    k = [r for r in built["rows"] if r["kind"] == "K" and r["value"] is not None and r["cell_class"] == "primary"]
    assert k and all(r["regime_checks"]["predicate_holds"] for r in k)
    for i in p5c.INSTANCES:
        near = {r["value"] for r in k if r["instance"] == i and 1.0 < r["regime_checks"]["value_over_surface_field"] <= 1.5}
        assert len(near) >= 2


def test_release_round_trip_is_lossless_lean_schema_valid_and_byte_identical(built, tmp_path):
    rows = built["rows"]
    schemas = rl.schema()
    manifests = []
    for name in ("a", "b"):
        rl.write(tmp_path / name, rows, built["pairs"], built["contexts"], built["certificates"], built["dropped"], {}, schemas)
        manifests.append((tmp_path / name / "manifest.json").read_bytes())
    assert manifests[0] == manifests[1]
    release = rl.load(tmp_path / "a")
    for before, after in zip(rows, release["rows"], strict=True):
        assert rl.dumps(dict(sorted(before.items()))) == rl.dumps(dict(sorted(after.items()))), before["cell_id"]
    for cell in release["lean"]:
        assert sch.validate(cell, schemas["cell"]) == [], cell["id"]
    for pair in release["pairs"]:
        assert sch.validate(pair, schemas["pair"]) == []
    bad = copy.deepcopy(release["lean"][0])
    del bad["gold"]
    bad["pos"] = "middle"
    bad["extra_field"] = 1
    assert len(sch.validate(bad, schemas["cell"])) == 3
    sizes = [len(rl.dumps(c).encode()) for c in release["lean"]]
    assert sum(sizes) / len(sizes) <= 2048
    (tmp_path / "a" / "pairs.jsonl.gz").write_bytes(b"x")
    with pytest.raises(ValueError):
        rl.load(tmp_path / "a")


def test_offsets_point_at_the_named_text(built):
    for r in built["rows"]:
        for label, key in p5c.READOUTS:
            if key not in r:
                continue
            off = r["offsets"][label]
            text = r[key]
            for slot, (a, b) in off["slots"].items():
                assert text[a:b] == r["sentence"][slice(*r["slot_spans"][slot])]
            assert all(text[a].isdigit() for a, _b in off["numerals"])
            assert text[off["question_end"] - 1] == "?"
