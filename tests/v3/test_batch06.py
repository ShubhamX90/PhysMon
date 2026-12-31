"""Tests of m500_v2 scale-up batch 6: the pilot-5d superset on ten structures of both data roles (tokenizers only, no model)."""

from __future__ import annotations

import copy
import json
import math
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import pytest

from physmon.benchmark.v2 import design as dg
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

B = bb.batch_module("b06")
# a re-expressed density; a C cell with a printed-bare count and the K / K_out fuse; a single-direction structure in km; a C cell
SIDS = ("S366", "S47", "S348", "S368")


@pytest.fixture(scope="module", autouse=True)
def batch():
    with bb.registered("b06"):
        yield


@pytest.fixture(scope="module")
def toks():
    return sp.load_tokenizers()


@pytest.fixture(scope="module")
def built(toks, batch):
    out = p5c.build_all(toks, ids=SIDS)
    out["toks"] = toks
    p5c.add_token_spans(out["rows"], toks)
    p5c.add_first_diff(out["rows"], toks)
    chk.chk.compute_predictability(out["rows"])
    out["cells"] = {r["cell_id"]: r for r in out["rows"]}
    return out


def test_specs_cover_the_batch_and_state_their_limits():
    assert set(p5c.active().specs) == set(p5c.active().ids) == set(B.IDS) and len(B.IDS) == 10
    order = json.loads((Path(__file__).resolve().parents[2] / "docs/registry/v2/g1/m500_v2_batch_order.json").read_text())
    assert list(B.IDS) == order["batches"]["b06"]
    for sid, sd in p5c.active().specs.items():
        assert not any(c.isdigit() for c in sd.scene), sid
        assert sd.d2 is not None and not sd.d2_infeasible, sid
        assert (len(sd.signs) == 2) == (sd.sign_note == "both"), sid
        assert sd.signs == ((1,) if sid == "S348" else (1, -1)) and sd.mover is None, sid
        assert sd.isolation, sid
        ck = p5c.active().ck.get(sid, {})
        assert ("C" in ck) != (sid in B.NO_C) and ("K" in ck) != (sid in B.NO_K), sid


def test_registration_is_removed_on_exit_and_the_lean_id_is_reversible():
    assert bb.unpad_id(bb.pad_id("S45")) == "S45" and bb.pad_id("S45") == "S045"
    with bb.registered("b06"):
        pass
    # leaving an inner registration restores the outer one, not the pilot
    assert p5c.active().ids == B.IDS and p5c.active().load_structure("S366").node("rho").unit == "kg/m^3"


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


def test_twins_alignment_and_controls(built, toks):
    report = chk.twin_diff_gate(built["cells"], built["pairs"])
    assert report["gate_pass"], report["failures"][:3]
    assert {"T-obj", "T-undo", "T-redo", "T-attr", "T-time", "T-value", "T-N", "E-T-N"} <= set(report["by_pair_type"])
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


def test_compare_ratio_is_not_a_constant_and_c_and_k_cells_exist(built):
    ratios = {(r["structure_id"], r["instance"], round(r["gold_value"], 2)) for r in built["rows"] if r["kind"] == "compare_ratio"}
    assert len({x[2] for x in ratios}) == len(ratios) == 2 * len(SIDS)
    assert not [r for r in built["rows"] if r["kind"] == "N_K"]
    assert {r["structure_id"] for r in built["rows"] if r["kind"] == p5c.K_OUT_KIND} == {"S47"}
    assert {r["structure_id"] for r in built["rows"] if r["kind"] == "C"} == {"S47", "S348", "S368"}
    assert {r["structure_id"] for r in built["rows"] if r["kind"] == "K"} == {"S47"}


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


def test_the_re_expressed_units_change_no_gold(built):
    assert all(c["v1_comparison"]["gold_equal"] for c in built["certificates"])
    load = p5c.active().load_structure
    assert load("S366").node("rho").unit == load("S367").node("rho").unit == "kg/m^3"
    assert load("S356").node("Eday").unit == "GJ" and load("S348").node("h").unit == "km"
    assert load("S348").instances[0]["h"] == 1.5 and load("S366").instances[0]["rho"] == 8960.0


def test_only_s47_has_a_k_cell_and_every_other_structure_says_why():
    assert [sid for sid, entry in p5c.active().ck.items() if "K" in entry] == ["S47"]
    assert set(B.NO_K) == set(B.IDS) - {"S47"} and all(B.NO_K.values())


def test_the_turn_number_is_printed_bare_in_every_c_cell(built):
    cells = [r for r in built["rows"] if r["structure_id"] == "S47" and r["kind"] in ("C", "N_C")]
    assert cells and all(f"{sp.fmt_num(r['value'])} 1" not in r["sentence"] for r in cells if r["kind"] == "C")
    assert chk.chk.controls_gate(built["rows"], built["pairs"])["gate_pass"]
    sid_entry = p5c.active().ck["S47"]["C"]
    assert sid_entry["unit"] == "1" and not bb.display_unit_problems(B)


def test_nouns_are_new_and_attribute_head_words_are_balanced():
    s335 = chk.g4.load_script("s335_batch_precheck")
    assert not s335.noun_role_problems("b06")
    assert not s335.head_balance_problems(B, s335.earlier_head_table("b06"))


def test_no_preposition_names_only_a_target_or_only_a_scene_object(built):
    s335 = chk.g4.load_script("s335_batch_precheck")
    assert not s335.one_role_prepositions(B.POOL_COMPONENTS)
    assert s335.one_role_prepositions({"S366": (("wire", "on", "barracks"), ("wire", "in", "outpost"), ("cord", "in", "resort"))})
    some = SimpleNamespace(IDS=SIDS, POOL_COMPONENTS={sid: B.POOL_COMPONENTS[sid] for sid in SIDS})
    rows = s335.slot_rows(built["rows"])
    assert not s335.slot_balance_problems(some, rows)[0]
    moved = []  # mutant: one target noun takes "on" while every scene object keeps "in"
    for r in rows:
        dest = r["sentence"][slice(*r["slot_spans"]["dest"])]
        if "in the barracks" in dest:
            r = {**r, "sentence": r["sentence"].replace(dest, dest.replace("in the barracks", "on the barracks"))}
        moved.append(r)
    assert any(p.startswith("preposition:") for p in s335.slot_balance_problems(some, moved)[0])


def test_k_values_keep_their_margin_and_k_out_switches_the_law(built):
    k_out = [r for r in built["rows"] if r["kind"] == p5c.K_OUT_KIND]
    assert k_out and all(r["gold_value"] == 0.0 for r in k_out)  # a blown fuse
    for c in built["certificates"]:
        assert c["k_out"]["feasible"] == (c["structure_id"] == "S47")
        assert c["k_out"].get("passed", True) and c["k_out"]["reason"]
    assert chk.margin_gate(built["rows"])["gate_pass"]


def test_posture_owner_validity_and_mention_gates(built):
    rows, certificates = built["rows"], built["certificates"]
    for gate in (chk.posture_gate(rows, certificates), chk.d2_object_gate(certificates), chk.validity_gate(certificates)):
        assert gate["gate_pass"], gate
    assert chk.count_gate(rows, certificates)["gate_pass"]
    dest = next(r for r in rows if "dest" in r["slot_spans"] and " standing " in r["sentence"])
    broken = dict(dest, sentence=dest["sentence"].replace(" standing ", " driving "))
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
    with bb.registered("b06"):
        assert all(getattr(p5c, name) is f for name, f in before.items())
        assert (dict(ss.SPECS), dict(ss.CK)) == pilot_tables
    assert p5c.PILOT.ids == p5c.PILOT_IDS


def test_no_numeral_free_k_twin_and_every_cell_carries_its_drawn_role(built):
    assert chk.kind_gate(built["rows"])["gate_pass"]
    kinds = {r["kind"] for r in built["rows"]}
    assert "N_K" not in kinds and {"K", "K_out", "N_C", "N_D0", "N_D1_undone", "N_D2"} <= kinds
    drawn = json.loads(p5c.ROLES_PATH.read_text())["roles"]
    assert all(r["role"] == drawn[r["structure_id"]]["role"] for r in built["rows"])
    assert {drawn[sid]["role"] for sid in B.IDS} == {"FIRST_USE", "CHECK_LATER"}
    assert chk.formula_gate(built["rows"], built["certificates"])["gate_pass"]
    assert not any(r["formula_given"] for r in built["rows"])




def test_a_printed_given_carries_the_figures_the_gold_reads():
    load = p5c.active().load_structure
    for sid in ("S366", "S367"):
        s = load(sid)
        assert [dg.input_text(s, "Ma", s.instances[i]["Ma"]) for i in (0, 1)] == ["63.55", "107.87"]
