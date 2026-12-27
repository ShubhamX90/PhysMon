"""Tests of pilot 5b: the m500_v2 cell schema and release on the ten FIRST_USE structures (tokenizers only, no model)."""

from __future__ import annotations

import copy
import math
from collections import Counter
from pathlib import Path

import pytest

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v3 import release as rl
from physmon.benchmark.v3 import scoring as sc
from physmon.benchmark.v3 import superset as sp
from physmon.benchmark.v3 import superset_checks as chk
from physmon.benchmark.v3 import superset_schema as sch
from physmon.benchmark.v3 import superset_spec as ss

pytestmark = pytest.mark.skipif(not all(Path(m["path"], "tokenizer.json").exists() for m in sp.MODELS.values()),
                                reason="local tokenizers are not available on this machine")

# a decreasing structure with a K cell, a structure with mover events, and the structure whose R input changed (with a C cell)
SIDS = ("S425", "S458", "S505")


@pytest.fixture(scope="module")
def toks():
    return sp.load_tokenizers()


@pytest.fixture(scope="module")
def built(toks):
    out = sp.build_all(toks, ids=SIDS)
    sp.add_token_spans(out["rows"], toks)
    sp.add_first_diff(out["rows"], toks)
    chk.compute_predictability(out["rows"])
    out["cells"] = {r["cell_id"]: r for r in out["rows"]}
    return out


def test_specs_cover_the_ten_structures_and_a_third_decrease():
    assert set(ss.SPECS5) == set(sp.PILOT_IDS) and len(sp.PILOT_IDS) == 10
    assert sum(s.sign < 0 for s in ss.SPECS5.values()) == 3
    for sd in ss.SPECS5.values():
        assert "second" not in sd.scene.lower() and not any(c.isdigit() for c in sd.scene)


def test_every_wording_slot_has_eight_usable_wordings_in_both_pools(toks):
    report = chk.pool_gate(toks)
    assert report["gate_pass"], report["errors"]


def test_first_differing_token_ignores_the_shared_space(toks):
    for tok in toks.values():
        assert sp.first_diff(tok, 58.72, 119.8) == 0
        assert sp.first_diff(tok, 119.8, 119.8) is None


def test_the_official_chat_templates_are_used(toks):
    for tok in toks.values():
        assert "chat_template" not in tok.kwargs
    assert "Today Date: 26 Jul 2024" in toks["llama-3.1-8b-instruct"].templated("x")


def test_certificates_pass_and_every_changed_input_is_inside_its_domain(built):
    assert all(c["passed"] for c in built["certificates"])
    assert chk.domain_gate(built["certificates"])["gate_pass"]
    broken = copy.deepcopy(built["certificates"])
    broken[0]["values"][0]["inside_domain_used"] = False
    assert not chk.domain_gate(broken)["gate_pass"]
    for c in built["certificates"]:
        values = [v["value"] for v in c["values"]]
        assert len(set(values)) == 7 and sum(v["held_out"] for v in c["values"]) == 2


def test_d2_node_is_disconnected(built):
    for ctx in built["contexts"].values():
        s = ctx.d2_structure
        assert ctx.sd.d2_attribute not in gr.ancestors(s, s.target)
        assert ctx.input_name in gr.ancestors(s, s.target)
        assert sp.disconnected_certificate(ctx)["gold_unchanged"]


def test_kinds_form_the_full_factorial(built):
    kinds = Counter((r["structure_id"], r["kind"], r["scene_level"]) for r in built["rows"]
                    if r["tier"] == "M" and r["cell_class"] == "primary")
    for sid in SIDS:
        for kind in (*sp.TARGET_KINDS, *sp.D2_KINDS):
            assert kinds[(sid, kind, None)] == 7 * 3 * 2 * 2, kind
        movers = sp.D0_SCENE_KINDS if ss.SPECS5[sid].mover else ()
        for level in sp.LEVELS:
            for kind in (*sp.D0_KINDS, *movers):
                assert kinds[(sid, kind, level)] == 7 * 3 * 2 * 2, (kind, level)
                assert (sid, f"N_{kind}", level) in kinds


def test_golds_and_state_golds(built):
    for r in built["rows"]:
        ctx = built["contexts"][(r["structure_id"], r["instance"])]
        if r["kind_family"] == "control":
            continue
        if r["expected_effect"] == "changes":
            graph, solver = sc.gold_through_graph(ctx.structure, ctx.instance, ctx.input_name,
                                                  "add" if r["sign"] > 0 else "subtract", ctx.unit, r["value"])
            assert math.isclose(graph, solver, rel_tol=1e-6) and r["gold_value"] == graph
            assert math.isclose(r["q_state"]["gold_value"], ctx.x + r["sign"] * r["value"])
        else:
            assert r["gold_value"] == ctx.base_gold and r["q_state"]["gold_value"] == ctx.x


def test_q_scene_asks_about_the_scene_object_with_its_stated_value(built):
    seen = Counter()
    for r in built["rows"]:
        if r["q_scene"] is None:
            continue
        ctx = built["contexts"][(r["structure_id"], r["instance"])]
        level = r["q_scene"]["level"]
        base = ctx.scene_base[level]
        assert f"{sp.fmt_num(base)} " in ctx.value_sentence and ctx.value_sentence in r["prompt_q_scene"]
        kind = r.get("control_of") or (r["kind"] if r["kind"].startswith("D0") else "D0")
        value = ctx.values[r["value_index"]]
        if "undone" in kind:
            want = base
        else:
            want = base + (1 if "scene" in kind else ctx.sd.sign) * value
        assert math.isclose(r["q_scene"]["gold_value"], want), r["cell_id"]
        seen[(r["structure_id"], level)] += 1
    assert set(seen) == {(s, lv) for s in SIDS for lv in sp.LEVELS}


def test_twins_and_alignment(built, toks):
    report = chk.twin_diff_gate(built["cells"], built["pairs"])
    assert report["gate_pass"], report["failures"][:3]
    assert {"T-obj", "T-undo", "T-redo", "T-attr", "T-scene", "T-time", "T-value", "T-N", "E-T-N"} <= set(report["by_pair_type"])
    align = chk.alignment_gate(built["cells"], built["pairs"], toks)
    assert align["gate_pass"], align


def test_controls_are_linked_and_counterbalance_holds(built):
    assert chk.controls_gate(built["rows"], built["pairs"])["gate_pass"]
    assert chk.counterbalance_gate(built["rows"], built["pairs"])["gate_pass"]
    broken = [r for r in built["rows"] if not (r["kind"] == "R_past" and r["position"] == "after")]
    assert not chk.counterbalance_gate(broken, built["pairs"])["gate_pass"]


def test_tier_e_share_is_the_same_in_every_structure(built):
    report = chk.tier_e_share_gate(built["rows"])
    assert report["gate_pass"] and report["distinct_shares"] == ["1/5"], report
    broken = [r for r in built["rows"] if not (r["structure_id"] == "S458" and r["kind"] == "R_scene")]
    assert not chk.tier_e_share_gate(broken)["gate_pass"]


def test_masked_r_d0_and_d2_tier_e_sentences_are_identical(built):
    s302 = chk.g4.load_script("s302_surface_gate")
    by = {}
    for r in built["rows"]:
        if r["tier"] == "E" and r["kind"] in ("R", "D0", "D2"):
            spans = [[a, b, "OBJ" if c == "ATTR" else c] for a, b, c in r["mask_spans"]]
            key = (r["structure_id"], r["instance"], r["value_index"], r["realization_id"], r["position"])
            by.setdefault(key, set()).add(s302.sentence_text({**r, "mask_spans": spans}, "gate"))
    assert by and all(len(v) == 1 for v in by.values())


def test_linter_separation_and_premises(built):
    lint = chk.linter_gate(built["rows"], built["certificates"])
    assert lint["gate_pass"], (lint["errors"][:5], lint["duplicate_examples"])
    assert chk.separation_gate(built["rows"])["gate_pass"]
    assert chk.premise_gate(built["rows"], built["certificates"])["gate_pass"]


def test_release_round_trip_is_lossless_lean_schema_valid_and_byte_identical(built, tmp_path):
    rows = built["rows"]
    schemas = sch.schema()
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
        for label, key in (("final", "prompt"), ("q_state", "prompt_q_state"), ("q_scene", "prompt_q_scene")):
            if key not in r:
                continue
            off = r["offsets"][label]
            text = r[key]
            for slot, (a, b) in off["slots"].items():
                assert text[a:b] == r["sentence"][slice(*r["slot_spans"][slot])]
            assert all(text[a].isdigit() for a, _b in off["numerals"])
            assert text[off["question_end"] - 1] == "?"
