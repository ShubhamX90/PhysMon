"""Tests of pilot 4: tier-M twins, tier-E cells and the second number set (ten FIRST_USE structures)."""

from __future__ import annotations

import math
import re
from collections import Counter

import pytest

from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v3 import build as bd
from physmon.benchmark.v3 import gates4 as g4
from physmon.benchmark.v3 import natural as nt
from physmon.benchmark.v3 import pilot4 as p4
from physmon.benchmark.v3 import scoring as sc
from physmon.benchmark.v3 import twins as tw

KEYS = [(sid, i) for sid in p4.PILOT_IDS for i in p4.INSTANCES]
PAIR_SLOTS = {"T-obj": "dest", "T-scene": "dest", "T-undo": "clause", "T-time": "lead", "T-value": "amt", "T-N": "amt"}


@pytest.fixture(scope="module")
def tier_m():
    rows = [r for sid, i in KEYS for r in tw.build_instance(sid, i)]
    return rows, tw.build_pairs(rows)


@pytest.fixture(scope="module")
def tier_e():
    return [r for sid, i in KEYS for r in nt.build_instance(sid, i)[0]]


def test_only_the_ten_first_use_structures():
    assert len(p4.PILOT_IDS) == 10 and set(p4.BASES) == set(p4.PILOT_IDS)
    assert all(bd.role_of(sid) == "FIRST_USE" for sid in p4.PILOT_IDS)


@pytest.mark.parametrize("sid", p4.PILOT_IDS)
def test_both_instances_are_certified_and_differ(sid):
    certificates = [p4.certify_instance(sid, i) for i in p4.INSTANCES]
    for c in certificates:
        assert c["passed"], c["checks"]
        assert all(x >= sc.MIN_SEPARATION for x in c["relative_changes"])
    a, b = certificates
    assert a["inputs"] != b["inputs"] and a["base_gold"] != b["base_gold"]
    assert b["source"].startswith("v2 lib instances[1]")


def test_twin_prompts_differ_only_in_the_declared_slot(tier_m):
    rows, pairs = tier_m
    cells = {r["cell_id"]: r for r in rows}
    for pair in pairs:
        a, b = cells[pair["a"]], cells[pair["b"]]
        assert pair["slot"] == PAIR_SLOTS[pair["pair_type"]]
        assert tw.word_diff_ok(a, b, pair["slot"])["ok"], pair["pair_id"]
        assert (a["instance"], a["position"], a["structure_id"]) == (b["instance"], b["position"], b["structure_id"])
        assert (a["gold_value"] == b["gold_value"]) == (pair["pair_type"] in ("T-time", "T-N")), pair["pair_id"]
        if pair["pair_type"] != "T-value":
            assert a["value"] == b["value"] or pair["pair_type"] == "T-N"


def test_diff_check_rejects_a_change_outside_the_slot(tier_m):
    rows, pairs = tier_m
    cells = {r["cell_id"]: r for r in rows}
    pair = next(p for p in pairs if p["pair_type"] == "T-obj")
    a, b = cells[pair["a"]], dict(cells[pair["b"]])
    b["prompt"] = b["prompt"].replace("?", " today?", 1)
    assert not tw.word_diff_ok(a, b, "dest")["ok"]


def test_every_cell_is_in_a_pair_and_pair_counts(tier_m):
    rows, pairs = tier_m
    assert all(r["pair_ids"] for r in rows)
    n_scene = sum(tw.TWINS[s].mover is not None for s in p4.PILOT_IDS)
    counts = Counter(p["pair_type"] for p in pairs)
    assert counts["T-obj"] == 10 * 2 * 3 * 3 * 2 and counts["T-undo"] == counts["T-obj"]
    assert counts["T-scene"] == n_scene * 2 * 3 * 3 * 2
    assert counts["T-N"] == 10 * 2 * 3 * 3 * 2


def test_counterbalance_of_declared_features(tier_m):
    rows, _pairs = tier_m
    report = g4.counterbalance(rows)
    without_n = report["declared_features_without_N_cells"]
    assert without_n["n_flagged"] == 0, [x for x in without_n["features"] if x["flag"]]
    # with the N cells the only flag is the one they define: a cell without a numeral never changes the answer
    assert [x["feature"] for x in report["declared_features"]["features"] if x["flag"]] == ["numeral=absent"]
    for sid, rates in report["per_structure"].items():
        assert rates["changes"]["past_share"] == rates["stays"]["past_share"] == 0.5, sid


def test_no_prompt_hash_repeats_within_a_structure(tier_m, tier_e):
    for rows in (tier_m[0], tier_e):
        assert len({(r["structure_id"], r["prompt_sha256"]) for r in rows}) == len(rows)
        assert len({r["cell_id"] for r in rows}) == len(rows)


def test_r_and_scene_golds_come_from_the_graph(tier_m, tier_e):
    for r in [*tier_m[0], *tier_e]:
        if r["cell_class" if r["tier"] == "E" else "tier"] == "control":
            continue
        sid, inst = r["structure_id"], r["instance"]
        structure = p4.structure_of(sid)
        if r["kind"] in ("R", "R_past", "R_scene", "R_scene_past"):
            spec = p4.spec_of(sid)
            graph, solver = sc.gold_through_graph(structure, inst, spec.r.input_name, spec.r.op, spec.r.unit, r["value"])
            assert math.isclose(graph, solver, rel_tol=1e-6)
            assert r["gold_value"] == graph and r["expected_effect"] == "changes"
            assert sc.separation_ok(graph, p4.base_gold(sid, inst))
        else:
            assert r["gold_value"] == p4.base_gold(sid, inst) and r["expected_effect"] == "stays", r["cell_id"]


def test_base_narrative_introduces_the_target_before_the_scene_sentence():
    for sid in p4.PILOT_IDS:
        items, inside_at = p4.narrative(sid, 0)
        spec = p4.spec_of(sid)
        assert items[inside_at - 1] == spec.scene.intro and inside_at - 1 >= 2
        assert not re.search(r"\d", spec.scene.intro)


def test_linter_is_clean(tier_m, tier_e):
    specs = {sid: p4.spec_of(sid) for sid in p4.PILOT_IDS}
    assert g4.lint_rows(tier_m[0], specs) == []
    assert g4.lint_rows(tier_e, specs) == []
    assert g4.grammar_problems("A 11 mm layer was added.") == ["a/an agreement"]


def test_controls_carry_no_flag_words(tier_e):
    s301 = g4.load_script("s301_linter")
    controls = [r for r in tier_e if r["cell_class"] == "control"]
    assert controls
    for r in controls:
        assert s301.text_problems(r["sentence"]) == [], r["cell_id"]


def test_tier_e_heads_and_past_share_are_balanced(tier_e):
    primary = [r for r in tier_e if r["cell_class"] == "primary"]
    for sid, inst in KEYS:
        sub = [r for r in primary if (r["structure_id"], r["instance"]) == (sid, inst)]
        changes = [r for r in sub if r["expected_effect"] == "changes"]
        stays = [r for r in sub if r["expected_effect"] == "stays"]
        assert (len(changes), len(stays)) == ((54, 108) if nt.has_scene(sid) else (36, 72)), sid
        assert sum(r["tense"] == "past" for r in changes) * 2 == len(changes)
        assert sum(r["tense"] == "past" for r in stays) * 2 == len(stays)
        # R and D0, and R_scene and D0_scene, use the same verb heads in the same numbers
        for a, b in (("R", "D0"), ("R_scene", "D0_scene"), ("R_scene_past", "D0_scene_past")):
            if a != "R" and not nt.has_scene(sid):
                continue
            heads = [Counter(r["verb_head"] for r in sub if r["kind"] == k) for k in (a, b)]
            share = {h: heads[1][h] / heads[0][h] for h in heads[0]}
            assert set(heads[0]) == set(heads[1]) and len(set(share.values())) == 1, (sid, a, b, heads)


def test_masked_r_and_d0_sentences_are_built_from_the_same_wording():
    for sid in p4.PILOT_IDS:
        for variant in (0, 1):
            for kinds in (("R", "D0"), ("R_past", "D0_past")):
                masked = []
                for kind in kinds:
                    text, spans, _head = nt.action(sid, kind, variant, 1.5, p4.spec_of(sid).r.unit)
                    for a, b, label in sorted(spans, reverse=True):
                        text = text[:a] + f"<{label}>" + text[b:]
                    masked.append(text)
                assert masked[0] == masked[1], (sid, variant, kinds)


def test_s496_undo_returns_the_neon(tier_m, tier_e):
    undone = [r for r in [*tier_m[0], *tier_e] if r["structure_id"] == "S496" and r["kind"].startswith("D1")]
    assert undone and all("neon" in r["sentence"].split(", and ")[-1] for r in undone)


def test_alignment_bookkeeping():
    encode = lambda text: text.split()  # noqa: E731
    res = tw.token_alignment("a b c d", "a x y d", encode)
    assert res == {"n_a": 4, "n_b": 4, "equal_length": True, "diff_a": [1, 3], "diff_b": [1, 3]}
    res = tw.token_alignment("a b d", "a x y d", encode)
    assert not res["equal_length"] and res["diff_a"] == [1, 2] and res["diff_b"] == [1, 3]
    assert tw.token_alignment("a a a", "a a a a", encode)["diff_b"] == [3, 4]
    offsets = [(0, 1), (1, 3), (3, 4), (4, 9)]
    assert g4.token_span(offsets, 2, 4) == [1, 3]
    with pytest.raises(ValueError):
        g4.token_span(offsets, 20, 21)


def test_slot_spans_cover_the_words_they_name(tier_m):
    for r in tier_m[0]:
        text = {k: r["sentence"][a:b] for k, (a, b) in r["slot_spans"].items()}
        assert set(text) == set(tw.SLOTS)
        assert text["dest"] == tw.destination(r["structure_id"], r["kind"])
        if r["value"] is not None:
            assert text["amt"] == f"{rv._fmt(r['value'])} {r['unit']}"
        for a, b, label in r["mask_spans_prompt"]:
            assert r["prompt"][a:b] == text[label.lower()]


def test_every_masked_sentence_has_the_same_changing_share(tier_e):
    """The masked frame gate holds by construction: a masked sentence is changing in one third of its cells."""

    s302 = g4.load_script("s302_surface_gate")
    counts: dict = {}
    for r in tier_e:
        if r["cell_class"] in ("primary", "instruction"):
            key = (r["structure_id"], r["instance"], r["group"], s302.sentence_text(r, "gate"))
            c = counts.setdefault(key, [0, 0])
            c[r["expected_effect"] == "changes"] += 1
    assert all(stays == 2 * changes for stays, changes in counts.values())
