"""Tests of pilot 5d: the revised m500_v2 superset on the ten FIRST_USE structures (tokenizers only, no model)."""

from __future__ import annotations

import copy
import dataclasses
import math
from collections import Counter
from pathlib import Path

import pytest

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v3 import p5d as p5c
from physmon.benchmark.v3 import p5d_checks as chk
from physmon.benchmark.v3 import p5d_release as rl
from physmon.benchmark.v3 import p5d_spec as ss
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
        both = [len(x) == 2 for x in (sd.signs_i or (sd.signs, sd.signs))]
        assert all(both) == (sd.sign_note == "both"), sid
        assert sd.signs_i is None or (sid == "S656" and both == [True, False])
        assert sd.isolation, sid
    assert [s for s, sd in ss.SPECS.items() if sd.d2 is None] == ["S425"]


def test_tier_e_has_six_kinds_per_structure_with_free_sentences():
    total = []
    for sid in p5c.PILOT_IDS:
        blocks, phrase = p5c.tier_e_text(sid)
        assert set(blocks) == set(p5c.tier_e_kinds(sid)) and len(blocks) == 5 and phrase, sid
        assert (("D2", None) in blocks) == (ss.SPECS[sid].d2 is not None), sid
        total += [sentence for _sign, sentence in blocks.values()]
    assert len(set(total)) == len(total) == 50 and all(s.count("{q}") == 1 for s in total)


def test_state_clauses_are_anagram_pairs_of_at_most_ten_words(toks):
    words = lambda text: sorted(chk.WORD.findall(text.lower()))  # noqa: E731
    for pool, sets in ss.CLAUSE_SETS.items():
        assert len(p5c.clause_sets(toks, pool)) == len(sets) >= 8
        for persist, undo, redo, redo_undone in sets:
            assert words(persist) == words(undo) and persist != undo, pool
            assert words(redo) == words(redo_undone) and redo != redo_undone, pool
            assert all(len(c.split()) <= chk.MAX_CLAUSE_WORDS for c in (persist, undo, redo, redo_undone))


def test_every_object_has_all_eight_events_and_moved_parts_match_direct_events():
    for kinds in (p5c.TARGET_KINDS, p5c.D0_KINDS, p5c.D2_KINDS, p5c.MOVER_TARGET_KINDS, p5c.D0_SCENE_KINDS, p5c.D2_SCENE_KINDS):
        assert len(set(kinds)) == 8
    assert "D1_redone_undone" in p5c.TARGET_KINDS and {"D0_redone", "D0_redone_past", "D2_redone", "D2_redone_past"} <= set(
        p5c.KIND_INFO)
    assert p5c.state_of("D2_redone_undone_now") == "redo_undone" and p5c.family_of("D1_redone_undone") == "D1"
    assert p5c.CHANGING == {"R", "R_past", "R_redone", "R_redone_past", "R_scene", "R_scene_past", "R_scene_redone",
                            "R_scene_redone_past"}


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
    clause = ss.CLAUSE_SETS[p5c.POOL][0][0]
    given = f"Today the flask was given the 11 L chamber, {clause}."
    mover = {"sentence": given, "kind": "R_scene", "object": "mover", "tier": "M", "cell_class": "primary", "sign": 1,
             "slot_spans": {"clause": [given.index(clause), given.index(clause) + len(clause)]}}
    assert any("installation" in p for p in chk.cue_sentence_problems(mover))
    quad = ss.CLAUSE_SETS[p5c.POOL][0]
    text = f"Then more was added, {quad[1]}."
    wrong = {"sentence": text, "kind": "R", "object": "target", "tier": "M", "cell_class": "primary", "sign": 1,
             "slot_spans": {"clause": [text.index(quad[1]), text.index(quad[1]) + len(quad[1])]}}
    assert any("not a registered persist clause" in p for p in chk.cue_sentence_problems(wrong))
    assert not chk.cue_sentence_problems({**wrong, "kind": "D1_undone_now"})


def test_certificates_pass_and_d2_is_a_stated_same_unit_disconnected_value(built):
    assert all(c["passed"] for c in built["certificates"])
    assert chk.premise_gate(built["rows"], built["certificates"])["gate_pass"]
    assert chk.chk.domain_gate(built["certificates"])["gate_pass"]
    for (sid, _i), ctx in built["contexts"].items():
        if ctx.sd.d2 is None:
            assert not any(r["kind_family"].startswith("D2") for r in built["rows"] if r["structure_id"] == sid and r["tier"] == "M")
            continue
        s = ctx.d2_structure
        assert ctx.sd.d2.node not in gr.ancestors(s, s.target) and ctx.input_name in gr.ancestors(s, s.target)
        assert ctx.sd.d2.unit == ctx.unit
        assert f"{sp.fmt_num(ctx.d2_base)} " in " ".join(ctx.link)
        assert p5c.disconnected_certificate(ctx)["gold_unchanged"]


def test_every_cue_cell_is_asked_about_target_scene_objects_and_d2(built):
    seen = Counter()
    for r in built["rows"]:
        ctx = built["contexts"][(r["structure_id"], r["instance"])]
        cue = r["tier"] == "M" and r["value_index"] is not None and r["kind_family"] not in ("C", "K", "control")
        if not cue:
            continue
        asked = ["q_same", "q_diff", *(["q_d2"] if ctx.sd.d2 is not None else [])]
        for label in ("q_same", "q_diff", "q_d2"):
            query = r[label]
            assert (query is not None) == (label in asked), r["cell_id"]
            if query is None:
                continue
            obj, state, _time = p5c.KIND_INFO[r.get("control_of") or r["kind"]]
            obj = obj.removesuffix("_scene")
            hit = obj == "D2" if label == "q_d2" else obj == "D0" and r["scene_level"] == query["level"]
            changed = hit and state in ("persist", "redo")
            want = query["base_value"] + r["sign"] * r["value"] if changed else query["base_value"]
            assert query["asked_changed"] == changed and math.isclose(query["gold_value"], want), r["cell_id"]
            assert query["question"] in r[f"prompt_{label}"] and query["scoring"]["gold_value"] == query["gold_value"]
            seen[(label, obj, changed)] += 1
        if r["kind_family"].startswith("D2"):
            assert r["q_state"]["gold_value"] == ctx.x and r["lure"]["same_unit"]
            assert 0 <= r["lure"]["lexical_overlap_jaccard"] < 1 and r["lure"]["naive_relevance_rating"] is None
    for label in ("q_same", "q_diff", "q_d2"):
        assert {obj for lb, obj, _c in seen if lb == label} == {"R", "D0", "D2"}
        assert seen[(label, "D2" if label == "q_d2" else "D0", True)]


def test_every_changed_quantity_stays_inside_its_bounds(built):
    report = chk.bound_gate(built["rows"], built["certificates"])
    assert report["gate_pass"], report["bound_failures"][:5]
    broken = copy.deepcopy(built["certificates"])
    broken[0]["bound_checks"][0]["ok"] = False
    assert not chk.bound_gate(built["rows"], broken)["gate_pass"]
    # the pilot-5c liner (14.5 mm in a pipe of 15 mm outer radius) is outside the stated bounds
    lo, hi = ss.SPECS["S475"].d2.bounds[1]
    assert not lo < 14.5 < hi
    cells = copy.deepcopy([r for r in built["rows"] if r["q_same"] is not None][:1])
    cells[0]["q_same"]["gold_value"] = -1.0
    assert not chk.bound_gate(cells, built["certificates"])["gate_pass"]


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


def test_cue_cells_carry_scene_misuse_foils(built):
    for r in built["rows"]:
        if r["q_same"] is None or not r["sentence"] or r["kind"].startswith("N_"):
            continue
        assert {f"scene_{level}_as_input" for level in p5c.LEVELS} <= set(r["foils"]), r["cell_id"]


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
    words = report["clause_word_and_redo_changing_over_cells"]
    assert "redo_clause=present" in words and "clause_word=undone" in words and all(int(v.split("/")[0]) for v in words.values())
    # without the redone-undone events the redo wording would mark the changing class
    old = [r for r in built["rows"] if "redone_undone" not in r["kind"]]
    assert not chk.counterbalance_gate(old, built["pairs"])["gate_pass"]


def test_moved_part_events_have_the_same_changing_share_as_direct_events(built):
    cells = [r for r in built["rows"] if r["structure_id"] == "S458" and chk.is_factorial(r)]
    share = {}
    for mover in (True, False):
        sub = [r for r in cells if (r["object"] == "mover") is mover]
        share[mover] = sum(r["expected_effect"] == "changes" for r in sub) / len(sub)
    assert math.isclose(share[True], 4 / 32) and math.isclose(share[False], 4 / 32)


def test_twins_alignment_and_controls(built, toks):
    report = chk.twin_diff_gate(built["cells"], built["pairs"])
    assert report["gate_pass"], report["failures"][:3]
    assert {"T-obj", "T-undo", "T-redo", "T-attr", "T-mattr", "T-scene", "T-time", "T-value", "T-N", "E-T-N"} <= set(report["by_pair_type"])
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
    assert share["gate_pass"] and share["distinct_shares"] == ["1/3"], share


def test_compare_ratio_is_not_a_constant_and_k_tests_the_condition(built):
    ratios = {(r["structure_id"], r["instance"], round(r["gold_value"], 2)) for r in built["rows"] if r["kind"] == "compare_ratio"}
    assert len({x[2] for x in ratios}) == len(ratios) == 2 * len(SIDS)
    k = [r for r in built["rows"] if r["kind"] == "K" and r["value"] is not None and r["cell_class"] == "primary"]
    assert k and all(r["regime_checks"]["predicate_holds"] for r in k)
    for i in p5c.INSTANCES:
        # A12 keeps every value 20 % past the threshold, so "near" reaches 1.6 (1.5026 is the second value of instance 0)
        near = {r["value"] for r in k if r["instance"] == i and 1.0 < r["regime_checks"]["value_over_surface_field"] <= 1.6}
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


def test_no_state_clause_uses_a_register_or_presupposing_word():
    for pool, sets in ss.CLAUSE_SETS.items():
        for quad in sets:
            for text in quad:
                assert not chk.BANNED_CLAUSE_WORDS.search(text) and len(text.split()) <= chk.MAX_CLAUSE_WORDS, (pool, text)
    for bad in ("and that rollback came after measurement", "and annulment came first", "and the change was reissued",
                "and the change was renewed", "and the reading came first", "and the change lasted until measured"):
        assert chk.BANNED_CLAUSE_WORDS.search(bad), bad


def test_n_cells_ask_about_every_object_the_cue_did_not_leave_changed(built):
    seen = Counter()
    for r in built["rows"]:
        if r["tier"] != "M" or not r["kind"].startswith("N_"):
            continue
        ctx = built["contexts"][(r["structure_id"], r["instance"])]
        # the condition cue (N_C) changes no object: all their questions have the stated values
        obj, state, _time = p5c.KIND_INFO.get(r["kind"].removeprefix("N_"), ("", "", ""))
        obj = obj.removesuffix("_scene")
        for label in p5c.QUERIES:
            if label == "q_d2" and ctx.sd.d2 is None:
                assert r[label] is None
                continue
            level = label.removeprefix("q_")
            hit = obj == "D2" if label == "q_d2" else obj == "D0" and r["scene_level"] == level
            changed = hit and state in ("persist", "redo")
            assert (r[label] is None) == changed, (r["cell_id"], label)
            seen[(label, changed)] += 1
            if not changed:
                base = ctx.d2_base if label == "q_d2" else ctx.scene_base[level]
                assert r[label]["gold_value"] == base == r[label]["base_value"] and not r[label]["asked_changed"]
                assert r[label]["question"] in r[f"prompt_{label}"]
    assert all(seen[(label, flag)] for label in p5c.QUERIES for flag in (True, False))


def test_exam_full_prompts_are_twelve_distinct_cells_over_the_four_states(built):
    packets = chk.g4.load_script("s316_exam_packets_5d")
    for sid in {r["structure_id"] for r in built["rows"]}:
        cells = packets.sample_cells(sid, built["rows"])
        assert len({r["cell_id"] for r in cells}) == 12
        assert len({(r["instance"], r["scene_order"], r["position"]) for r in cells}) == 12
        states = Counter(p5c.state_of(r["kind"].removeprefix("N_")) for r in cells)
        assert states == dict.fromkeys(ss.CLAUSE_STATES, 3)


def test_no_numeral_free_k_twin_roles_formulas_and_the_surface_gates(built):
    assert chk.kind_gate(built["rows"])["gate_pass"]
    kinds = {r["kind"] for r in built["rows"]}
    assert "N_K" not in kinds and {"K", "N_C", "N_D0", "N_D1_undone", "N_D2"} <= kinds
    assert not chk.kind_gate([*built["rows"], {"tier": "M", "cell_class": "primary", "kind": "N_K"}])["gate_pass"]
    assert {r["role"] for r in built["rows"]} == {"FIRST_USE"}
    report = chk.formula_gate(built["rows"], built["certificates"])
    assert report["gate_pass"] and report["n_marker_checks"] > 0, report
    assert not any(r["formula_given"] for r in built["rows"])  # none of these three keeps a model-specific formula
    broken = copy.deepcopy(built["certificates"])
    broken[-1]["base_sentences"]["tail"].append("The head lost is f times L over D.")
    assert not chk.formula_gate(built["rows"], broken)["gate_pass"]
    cells = chk._surface_cells(built["rows"])
    assert 0.5 < chk.state_oracle(cells) < 1


def test_every_numeral_of_a_base_text_is_a_typed_input(built, toks):
    report = chk.numeral_gate(built["certificates"])
    assert report["gate_pass"] and report["n_sentences"] > 50, report["errors"]
    broken = copy.deepcopy(built["certificates"])
    broken[0]["base_sentences"]["tail"].append("The room is 45 m long.")
    assert not chk.numeral_gate(broken)["gate_pass"]
    sd = ss.SPECS["S425"]
    fields = dict.fromkeys(("Q", "R", "eps0", "same", "diff"), "1")
    p5c.check_displayed_numerals("S425", sd, fields)
    with pytest.raises(ValueError, match="written into the base text"):
        p5c.check_displayed_numerals("S425", dataclasses.replace(sd, anchor="It is 45 m long."), fields)
    with pytest.raises(ValueError, match="which no input defines"):
        p5c.check_displayed_numerals("S425", sd, {})
    dp = p5c.Ctx("S656", 0, toks)
    shown = p5c.displayed_inputs(dp)["dp"]
    assert (shown["value"], shown["unit"], shown["used_by_solver"]) == (60.0, "cm", False)
    assert any("which is 60 cm from the nozzle" in s for s in dp.base_sentences)


def test_posture_owner_margin_and_validity_gates_of_a12(built):
    rows, certificates = built["rows"], built["certificates"]
    for gate in (chk.posture_gate(rows, certificates), chk.d2_object_gate(certificates), chk.validity_gate(certificates),
                 chk.margin_gate(rows), chk.count_gate(rows, certificates), chk.k_out_report(rows, certificates)):
        assert gate["gate_pass"], gate
    assert not any(r["kind"] == p5c.K_OUT_KIND for r in rows)  # S425: nothing may leak past the threshold
    assert not certificates[0]["k_out"]["feasible"] and certificates[0]["k_out"]["reason"]
