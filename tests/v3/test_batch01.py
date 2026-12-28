"""Tests of m500_v2 scale-up batch 1: the pilot-5d superset on ten new FIRST_USE structures (tokenizers only, no model)."""

from __future__ import annotations

import copy
import json
import math
from collections import Counter
from pathlib import Path

import pytest

from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v3 import batch_build as bb
from physmon.benchmark.v3 import p5d as p5c
from physmon.benchmark.v3 import p5d_checks as chk
from physmon.benchmark.v3 import p5d_release as rl
from physmon.benchmark.v3 import p5d_spec as ss
from physmon.benchmark.v3 import superset as sp
from physmon.benchmark.v3 import superset_schema as sch

pytestmark = pytest.mark.skipif(not all(Path(m["path"], "tokenizer.json").exists() for m in sp.MODELS.values()),
                                reason="local tokenizers are not available on this machine")

B = bb.batch_module("b01")
# moved-part events, C, K and an intermediate value; no moved part, no intermediate value; decrease only and a re-expressed unit
SIDS = ("S42", "S25", "S36")


@pytest.fixture(scope="module", autouse=True)
def batch():
    with bb.registered("b01"):
        yield


@pytest.fixture(scope="module")
def toks():
    return sp.load_tokenizers()


@pytest.fixture(scope="module")
def built(toks, batch):
    out = p5c.build_all(toks, ids=SIDS)
    p5c.add_token_spans(out["rows"], toks)
    p5c.add_first_diff(out["rows"], toks)
    chk.chk.compute_predictability(out["rows"])
    out["cells"] = {r["cell_id"]: r for r in out["rows"]}
    return out


def test_specs_cover_the_batch_and_state_their_limits():
    assert set(p5c.active().specs) == set(p5c.active().ids) == set(B.IDS) and len(B.IDS) == 10
    drawn = json.loads((Path(__file__).resolve().parents[2] / "docs/registry/v2/g1/m500_v2_batch1.json").read_text())
    assert all(sid in json.dumps(drawn) for sid in B.IDS)
    for sid, sd in p5c.active().specs.items():
        assert not any(c.isdigit() for c in sd.scene), sid
        assert sd.d2 is not None and not sd.d2_infeasible, sid
        assert (len(sd.signs) == 2) == (sd.sign_note == "both"), sid
        assert sd.isolation, sid
        ck = p5c.active().ck.get(sid, {})
        assert ("C" in ck) != (sid in B.NO_C) and ("K" in ck) != (sid in B.NO_K), sid
    assert [s for s, sd in p5c.active().specs.items() if sd.signs != (1, -1)] == ["S36"]


def test_registration_is_removed_on_exit_and_the_lean_id_is_reversible():
    assert bb.unpad_id(bb.pad_id("S06")) == "S06" and bb.pad_id("S62") == "S062"
    with bb.registered("b01"):
        pass
    # leaving an inner registration restores the outer one, not the pilot
    assert p5c.active().ids == B.IDS and p5c.active().load_structure("S36").instances[0]["d"] > 1


def test_tier_e_has_six_kinds_per_structure_with_free_sentences():
    total = []
    for sid in p5c.active().ids:
        blocks, phrase = p5c.tier_e_text(sid)
        assert set(blocks) == set(p5c.tier_e_kinds(sid)) and len(blocks) == 5 and phrase, sid
        total += [sentence for _sign, sentence in blocks.values()]
    assert len(set(total)) == len(total) == 50 and all(s.count("{q}") == 1 for s in total)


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


def test_golds_and_state_golds_follow_the_graph(built):
    for r in built["rows"]:
        ctx = built["contexts"][(r["structure_id"], r["instance"])]
        if r["kind_family"] == "control":
            continue
        if r["kind"] == p5c.K_OUT_KIND:  # past the threshold the law switches; no input moves
            assert r["expected_effect"] == "changes" and r["sign"] is None and r["q_state"]["gold_value"] == ctx.x
            assert r["gold_value"] != ctx.base_gold and r["foils"]["wrong_regime"] == ctx.base_gold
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
            signs = {str(x) for x in p5c.active().specs[sid].signs}
            assert set(design["sign"]) == signs and set(design["scene_order"]) == set(p5c.ORDERS)
            assert len(design["sign_x_order"]) == 2 * len(signs)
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
    cells = [r for r in built["rows"] if r["structure_id"] == "S42" and chk.is_factorial(r)]
    for mover in (True, False):
        sub = [r for r in cells if (r["object"] == "mover") is mover]
        assert math.isclose(sum(r["expected_effect"] == "changes" for r in sub) / len(sub), 4 / 32)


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
        for sid in ("S42", "S25"):
            near = {r["value"] for r in k if r["instance"] == i and r["structure_id"] == sid
                    and 1.0 < r["regime_checks"]["value_over_boundary"] <= 1.5}
            assert len(near) >= 2, (sid, i)


def test_release_round_trip_is_lossless_lean_schema_valid_and_byte_identical(built, tmp_path):
    rows = built["rows"]
    schemas = rl.schema()
    manifests = []
    for name in ("a", "b"):
        rl.write(tmp_path / name, rows, built["pairs"], built["contexts"], built["certificates"], built["dropped"], {}, schemas)
        manifests.append((tmp_path / name / "manifest.json").read_bytes())
    assert manifests[0] == manifests[1]
    release = rl.load(tmp_path / "a")
    assert {cell["s"] for cell in release["lean"]} == {bb.pad_id(sid) for sid in SIDS}
    assert {r["structure_id"] for r in release["rows"]} == set(SIDS)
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


def test_the_extra_controls_of_structures_without_an_intermediate_value_or_an_increase(built):
    dropped = {(d["structure_id"], d["control"]) for d in built["dropped"]}
    assert ("S25", "A16_intermediate_value") in dropped
    assert not any(r["kind"] == "A16_intermediate_value" for r in built["rows"] if r["structure_id"] == "S25")
    reorder = [r for r in built["rows"] if r["structure_id"] == "S36" and r["kind"] == "base_reorder"]
    assert reorder and {r["sign"] for r in built["rows"] if r["structure_id"] == "S36" and r["sign"] is not None} == {-1}


def test_every_k_value_of_every_structure_holds_its_condition(toks):
    from physmon.benchmark.v2 import dimensions as dm
    from physmon.benchmark.v2 import rolevalue as rv

    for sid, entry in p5c.active().ck.items():
        if "K" not in entry:
            continue
        _wrapped, spec = p5c.active().ck_spec(sid, "K")
        for i in p5c.INSTANCES:
            ctx = p5c.Ctx(sid, i, toks)
            env = p5c.node_values(ctx, ctx.si)
            boundary = p5c.active().k_boundary(ctx)
            for v in [*entry["K"]["values"][i], *entry["K"]["heldout"][i]]:
                holds = rv._eval_expr(spec.predicate, ctx.structure, env, dm.to_si(v, entry["K"]["unit"]))
                assert holds > 0.5 and v >= (1 + p5c.K_MARGIN) * boundary, (sid, i, v, boundary)
            for v in (entry["K"]["kout"] or ((), ()))[i]:
                holds = rv._eval_expr(spec.predicate, ctx.structure, env, dm.to_si(v, entry["K"]["unit"]))
                assert holds < 0.5 and v <= (1 - p5c.K_MARGIN) * boundary, (sid, i, v, boundary)


def test_k_out_is_certified_and_every_k_value_keeps_its_margin(built):
    cells = built["rows"]
    assert {r["structure_id"] for r in cells if r["kind"] == p5c.K_OUT_KIND} == {"S42", "S25"}
    for c in built["certificates"]:
        assert c["k_out"]["feasible"] == (c["structure_id"] in ("S42", "S25"))
        assert c["k_out"]["passed"] if c["k_out"]["feasible"] else c["k_out"]["reason"]
    assert chk.margin_gate(cells)["gate_pass"]
    assert any(p["pair_type"] == "T-regime" for p in built["pairs"])
    near = copy.deepcopy([r for r in cells if r["kind"] == p5c.K_OUT_KIND][:1])
    near[0]["regime_checks"][p5c.active().k_ratio_key] = 0.95
    assert not chk.margin_gate(near)["gate_pass"]


def test_posture_owner_validity_and_mention_gates(built):
    rows, certificates = built["rows"], built["certificates"]
    for gate in (chk.posture_gate(rows, certificates), chk.d2_object_gate(certificates), chk.validity_gate(certificates)):
        assert gate["gate_pass"], gate
    assert chk.count_gate(rows, certificates)["gate_pass"]
    dest = next(r for r in rows if "dest" in r["slot_spans"] and " resting " in r["sentence"])
    broken = dict(dest, sentence=dest["sentence"].replace(" resting ", " driving "))
    assert not chk.posture_gate([broken], certificates)["gate_pass"]
    fewer = copy.deepcopy(certificates)
    d2_noun = chk.count_nouns(p5c.active().specs[fewer[0]["structure_id"]])[1]
    fewer[0]["base_sentences"]["tail"] = [*fewer[0]["base_sentences"]["tail"], f"Its {d2_noun} and {d2_noun} are noted."]
    assert not chk.count_gate(rows, fewer)["gate_pass"]


def test_the_values_of_one_c_or_k_quantity_have_one_digit_shape():
    # "0.55 A" and "1.1 A" differ by a token for some tokenizers, which breaks the alignment of value and number-free twins
    for sid, entry in p5c.active().ck.items():
        for stratum, x in entry.items():
            for i in p5c.INSTANCES:
                shapes = {"".join("d" if c.isdigit() else c for c in sp.fmt_num(v))
                          for v in [*x["values"][i], *x["heldout"][i]]}
                assert len(shapes) == 1, (sid, stratum, i, shapes)
                if x.get("kout"):
                    assert len({"".join("d" if c.isdigit() else c for c in sp.fmt_num(v)) for v in x["kout"][i]}) == 1


def test_the_batch_builder_changes_no_function_and_no_source():
    source = Path(bb.__file__).read_text()
    assert not [w for w in ("inspect.getsource", "exec(", "compile(", "setattr(", "import inspect") if w in source]
    before = {name: getattr(p5c, name) for name in dir(p5c) if callable(getattr(p5c, name))}
    pilot_tables = dict(ss.SPECS), dict(ss.CK)
    with bb.registered("b01"):
        assert all(getattr(p5c, name) is f for name, f in before.items())
        assert (dict(ss.SPECS), dict(ss.CK)) == pilot_tables
    assert p5c.PILOT.ids == p5c.PILOT_IDS


def test_no_numeral_free_k_twin_and_every_cell_carries_its_drawn_role(built):
    assert chk.kind_gate(built["rows"])["gate_pass"]
    kinds = {r["kind"] for r in built["rows"]}
    assert "N_K" not in kinds and {"K", "N_C", "N_D0", "N_D1_undone", "N_D2"} <= kinds
    drawn = json.loads(p5c.ROLES_PATH.read_text())["roles"]
    assert all(r["role"] == drawn[r["structure_id"]]["role"] == "FIRST_USE" for r in built["rows"])
    assert chk.formula_gate(built["rows"], built["certificates"])["gate_pass"]
    assert not any(r["formula_given"] for r in built["rows"])


def test_the_s16_fuse_holds_for_the_largest_current_the_circuit_reaches(toks):
    ck = p5c.active().ck["S16"]["K"]
    for i in p5c.INSTANCES:
        ctx = p5c.Ctx("S16", i, toks)
        final = ctx.display["V"] / ctx.display["R"]  # the current keeps rising after it is measured
        assert min(*ck["values"][i], *ck["heldout"][i]) > final > ctx.base_gold
