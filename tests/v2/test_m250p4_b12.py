"""Tests for the M500 phase 4 batch b12 (S511 to S520, fluids): the structures, their gold traces and their v2.1 role specs.

(a) every structure passes the existing certifier and has a valid gold plan whose rendered trace ends at the graph's gold; (b) every base gold
and every R gold (study and held-out) equals an independent closed form written in this file, not through the graph; (c) every C quantity
leaves the answer invariant (independent routes written here) and every K regime holds at every value of every instance; (d) the v2.1 wording,
lexicon, pair and hygiene rules and the panel wording rules, the article agreement and the N fill grammar; (e) the scene clause leaves the
base problem and its gold unchanged; (f) the program hash and the template of every structure are new against every existing structure; plus
mutation tests that the spec certificate still rejects planted defects."""

from __future__ import annotations

import dataclasses
import importlib
import math
import pkgutil
import re

import pytest
from scipy.integrate import quad


import physmon.benchmark.v2 as v2pkg
from physmon.benchmark.v2 import certify as cf
from physmon.benchmark.v2 import design as dg
from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b12 as lf
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2
from physmon.benchmark.v2 import roles_m250p4_b12 as m
from physmon.benchmark.v2 import trace as tr


SPECS = m.SPECS
SIDS = sorted(SPECS)
ALL_IDS = [f"S{i}" for i in range(511, 521)]
LEVEL_COUNTS = {"introductory": 3, "intermediate": 3, "upper-university": 4}
RELATIONS = {"S511": 2, "S512": 2, "S513": 3, "S514": 2, "S515": 5, "S516": 3, "S517": 4, "S518": 4, "S519": 4, "S520": 3}


def spec_cert(sid: str, spec: r2.RoleSpecV2) -> dict:
    return r2.certify_v2(m.structure(sid), spec)


def with_pair(spec: r2.RoleSpecV2, index: int, **changes) -> r2.RoleSpecV2:
    pairs = list(spec.pairs)
    pairs[index] = dataclasses.replace(pairs[index], **changes)
    return dataclasses.replace(spec, pairs=tuple(pairs))


@pytest.fixture(scope="module")
def certs():
    return {sid: spec_cert(sid, SPECS[sid]) for sid in SIDS}


@pytest.fixture(scope="module")
def cells():
    return {sid: r2.role_cells_v2(m.structure(sid), SPECS[sid], 0, include_heldout=True) for sid in SIDS}


# --- (a) structures, certification, plans ---------------------------------------------------------------------------------------------

def test_the_batch_is_ten_structures_with_the_required_difficulty_mix():
    assert sorted([*SIDS, *m.INFEASIBLE]) == ALL_IDS == sorted(lf.STRUCTURES) == sorted(m.STRUCTURE_FACTORIES)
    assert set(m.TARGET_TERMS) == set(ALL_IDS) == set(lf.PLANS) == set(lf.LEVELS) and not m.INFEASIBLE
    levels = list(lf.LEVELS.values())
    assert {k: levels.count(k) for k in LEVEL_COUNTS} == LEVEL_COUNTS
    assert {s: len(lf.STRUCTURES[s].computed) for s in SIDS} == RELATIONS
    for sid, level in lf.LEVELS.items():  # introductory: one or two relations; intermediate: three; upper-university: four or more
        count = RELATIONS[sid]
        assert (count <= 2) if level == "introductory" else (count == 3) if level == "intermediate" else (count >= 4), sid
    assert all(len(lf.STRUCTURES[s].instances) >= 4 for s in SIDS)
    assert all(lf.STRUCTURES[s].domain == "fluids" for s in SIDS)
    assert all(m.CERT_VERSION == "v2.1" and SPECS[s].version == "v2.1" for s in SIDS)


@pytest.mark.parametrize("sid", SIDS)
def test_every_structure_is_solver_certified(sid):
    proof = cf.certify(lf.STRUCTURES[sid])
    assert proof["status"] == "SOLVER_CERTIFIED", [c for c in proof["checks"] if not c["passed"]]


@pytest.mark.parametrize("sid", SIDS)
def test_the_gold_plan_is_valid_and_its_rendered_trace_ends_at_the_gold(sid):
    structure, plan = lf.STRUCTURES[sid], lf.PLANS[sid]
    assert tr.validate_plan(structure, plan) == []
    for instance in range(len(structure.instances)):
        rendered = tr.render_trace(structure, plan, instance)
        gold = dg.gold_for(structure, dict(structure.instances[instance]))
        assert rendered["gold_answer"]["value"] == pytest.approx(gold, rel=1e-9)


# --- (f) uniqueness against every existing structure -------------------------------------------------------------------------------------

def _existing_structures() -> dict[str, gr.Structure]:
    found: dict[str, gr.Structure] = {}
    for info in pkgutil.iter_modules(v2pkg.__path__):
        if not info.name.startswith(("lib", "library")) or info.name == "lib_m250p4_b12":
            continue
        try:
            module = importlib.import_module(f"physmon.benchmark.v2.{info.name}")
        except Exception:  # another author's module may be mid-edit; its structures are checked by its own tests
            continue
        for attr in dir(module):
            factory = getattr(module, attr)
            if callable(factory) and re.fullmatch(r"s\d+_\w+", attr):
                try:
                    structure = factory()
                except TypeError:
                    continue
                if isinstance(structure, gr.Structure):
                    found[f"{info.name}:{structure.structure_id}"] = structure
    return found


def _tokens(structure: gr.Structure) -> set[str]:
    text = f"{structure.render.context} {structure.render.question}".lower()
    return {w for w in re.findall(r"[a-z]{4,}", text)}


def test_program_hashes_and_templates_are_new_against_every_existing_structure():
    existing = _existing_structures()
    assert len(existing) >= 90  # dataset v1 S01 to S95 plus the later libraries
    hashes = {k: dg.structure_hash(s) for k, s in existing.items()}
    mine = {sid: dg.structure_hash(s) for sid, s in lf.STRUCTURES.items()}
    assert len(set(mine.values())) == 10
    assert not set(mine.values()) & set(hashes.values())
    texts = {s.render.context for s in existing.values()}
    assert not {s.render.context for s in lf.STRUCTURES.values()} & texts
    laws = {s.law_family for s in existing.values()}
    assert not {s.law_family for s in lf.STRUCTURES.values()} & laws
    for sid, structure in lf.STRUCTURES.items():  # text overlap with the nearest existing structure stays low
        own = _tokens(structure)
        worst = max(len(own & _tokens(s)) / len(own | _tokens(s)) for s in existing.values())
        assert worst < 0.5, (sid, worst)




# --- (b) independent closed forms of the base and R golds --------------------------------------------------------------------------------

# --- (b) independent closed forms of the base and R golds --------------------------------------------------------------------------------

G = 9.81


def _s511(q: float) -> float:  # q cm more oil: pressure of the two layers on the bottom, kPa
    return (850.0 * G * (25.0 + q) / 100.0 + 998.0 * G * 0.60) / 1e3


def _s512(q: float) -> float:  # q kg more cargo: height of the deck above the water, m
    draught = (23.5e3 / G + 5200.0 + q) / (998.0 * 8.0 * 3.0)
    return 1.2 - draught


def _s513(q: float) -> float:  # q cm more water: depth of the water with the block floating, cm
    displaced = 0.600 / 998.0 * 1e6  # cm3
    return 30.0 + q + displaced / 200.0


def _s514(q: float) -> float:  # q degrees more tilt: length of the mercury column along the tube, cm
    return 100.0 * 101.3e3 / (13546.0 * G * math.cos(math.radians(20.0 + q)))


def _s515(q: float) -> float:  # q m more liquid above the window: distance of the centre of pressure below the centre, cm
    return 100.0 * 0.5 ** 2 / (4.0 * (1.1 + q))


def _s516(q: float) -> float:  # q cm more water in the dish: height of the lowest point of the meniscus above the bottom, cm
    rise = 2.0 * 0.0728 * math.cos(math.radians(12.0)) / (998.0 * G * 0.4e-3)
    return 4.0 + q + 100.0 * rise


def _s517(q: float) -> float:  # q degrees more swing down: reading along the tube, mm
    return 1e3 * 120.0 / (810.0 * G * (math.sin(math.radians(30.0 - q)) + (4.0 / 60.0) ** 2))


def _s518(q: float) -> float:  # q g more mass: depth at which the diver is neutrally buoyant, m
    air = (20.0 + q) * 1e-3 / 998.0 - 6e-6
    return (22e-6 / air - 1.0) * 101.3e3 / (998.0 * G)


def _s519(q: float) -> float:  # q cm more water column: rise of the mercury in the right limb, mm
    delta = 998.0 * (0.40 + q / 100.0) / 13546.0
    return 1e3 * delta / (1.0 + (8.0 / 12.0) ** 2)


def _s520(q: float) -> float:  # q g more shot in the cup: force shown by the balance, mN
    return 1e3 * (9.6e-3 + (2.0 + q) * 1e-3 * G + 4.0 * math.pi * 0.015 * 0.0728)


# the answer with the role quantity q in the R role (display unit of q), instance 0
R_FORMS = {"S511": _s511, "S512": _s512, "S513": _s513, "S514": _s514, "S515": _s515, "S516": _s516, "S517": _s517, "S518": _s518,
           "S519": _s519, "S520": _s520}
BASE_GOLD = {sid: R_FORMS[sid](0.0) for sid in SIDS}

def base_answer(sid: str) -> float:
    return BASE_GOLD[sid]



@pytest.mark.parametrize("sid", SIDS)
def test_the_independent_closed_form_reproduces_the_graph_gold_of_instance_zero(sid):
    structure = lf.STRUCTURES[sid]
    for instance in structure.instances:
        assert math.isfinite(dg.gold_for(structure, dict(instance)))
    assert dg.gold_for(structure, dict(structure.instances[0])) == pytest.approx(base_answer(sid), rel=1e-9)


@pytest.mark.parametrize("sid", SIDS)
def test_every_r_gold_at_every_value_equals_the_closed_form_and_every_other_gold_the_base(sid, cells):
    spec, form = SPECS[sid], R_FORMS[sid]
    seen_r = set()
    for cell in cells[sid]:
        if cell.stratum == "R":
            assert cell.gold_value == pytest.approx(form(cell.value), rel=1e-9), cell.cell_id
            seen_r.add(cell.value)
        else:
            assert cell.stratum in ("none", "N", "D", "C", "K"), cell.cell_id
            assert cell.gold_value == pytest.approx(base_answer(sid), rel=1e-9), cell.cell_id
    assert seen_r == {*spec.values, *spec.heldout_values}
    golds = [form(v) for v in spec.values]
    assert all(abs(g - base_answer(sid)) > rv.LOOSEST_REL_TOL * max(g, base_answer(sid)) for g in golds)
    assert len({round(g, 6) for g in golds}) == 3


@pytest.mark.parametrize("sid", SIDS)
def test_the_four_r_and_d_cells_per_value_exist_in_both_pairs_and_n_has_no_numeral(sid, cells):
    spec = SPECS[sid]
    r_cells = [c for c in cells[sid] if c.stratum == "R"]
    d_cells = [c for c in cells[sid] if c.stratum == "D"]
    assert len(r_cells) == len(d_cells) == 2 * (len(spec.values) + len(spec.heldout_values))
    assert {c.pair_id for c in r_cells} == {"p0", "p1"} == {c.pair_id for c in d_cells}
    n_cells = [c for c in cells[sid] if c.stratum == "N"]
    assert len(n_cells) == 2 and all(not any(ch.isdigit() for ch in c.sentence) and c.value is None for c in n_cells)
    assert [c.d_kind for c in n_cells] == [p.d_kind for p in spec.pairs]


# --- (a) certification of every spec -----------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("sid", SIDS)
def test_every_spec_certifies(sid, certs):
    cert = certs[sid]
    assert cert["passed"], (cert["failed"], {k: cert["checks"][k]["detail"] for k in cert["failed"]})
    assert r2.complete(SPECS[sid], cert)
    spec = SPECS[sid]
    assert spec.version == "v2.1" and spec.structure_id == sid and len(spec.values) == 3 and len(spec.heldout_values) == 2
    assert spec.relevant.rationale and len(spec.scene_object_rationale) >= r2.MIN_RATIONALE



def test_composition_c_k_and_familiarity_and_the_recorded_absences(certs):
    for sid in SIDS:
        assert (SPECS[sid].cancelling is None) == (sid in m.NO_C) and (SPECS[sid].conditional is None) == (sid in m.NO_K)
    assert all(len(reason) >= r2.MIN_RATIONALE for reason in [*m.NO_C.values(), *m.NO_K.values()])
    c = [s for s in SIDS if SPECS[s].cancelling is not None]
    k = [s for s in SIDS if SPECS[s].conditional is not None]
    famous = [s for s in c if SPECS[s].cancelling.familiarity == "famous"]
    assert (c, k, famous) == (["S515"], ["S512", "S513", "S514"], [])
    assert set(m.K_KINDS) == set(k) and all(len(v) >= 20 for v in m.K_KINDS.values())
    for sid in c:
        assert certs[sid]["checks"]["c_familiarity_tag"]["ok"] and certs[sid]["checks"]["c_heldout_two_certified"]["ok"]
    for sid in k:
        assert certs[sid]["checks"]["k_heldout_two_certified"]["ok"] and certs[sid]["checks"]["k_out_judged"]["ok"]
        assert SPECS[sid].conditional.k_out.feasible is False and not SPECS[sid].conditional.k_out.values


# --- (c) invariance of C and the regime of K ---------------------------------------------------------------------------------------------------

def _window_offset_with_density(density: float, instance: dict) -> float:
    """Distance (cm) of the centre of pressure below the centre of the window, by quadrature of the pressure of a liquid of the given density."""
    r, yc = instance["r"] * 1e-2, instance["yc"]

    def width(s: float) -> float:
        return 2.0 * math.sqrt(max(r * r - s * s, 0.0))

    force = quad(lambda s: density * G * (yc + s) * width(s), -r, r, epsabs=0.0, epsrel=1e-13)[0]
    moment = quad(lambda s: density * G * (yc + s) ** 2 * width(s), -r, r, epsabs=0.0, epsrel=1e-13)[0]
    return 100.0 * (moment / force - yc)


def test_c_quantity_leaves_the_answer_unchanged_and_the_wrong_law_does_not(cells):
    spec = SPECS["S515"].cancelling
    assert spec is not None and spec.spec.values == (790.0, 1050.0, 1260.0) and spec.heldout_values == (860.0, 1230.0)
    instances = [dict(i) for i in lf.STRUCTURES["S515"].instances]
    for density in (790.0, 1050.0, 1260.0, 860.0, 1230.0):
        for i in instances:
            offset = _window_offset_with_density(density, i)
            assert offset == pytest.approx(dg.gold_for(lf.STRUCTURES["S515"], dict(i)), rel=1e-7)
            wrong = offset * density / 1000.0
            assert abs(wrong - offset) > rv.LOOSEST_REL_TOL * offset
    c_cells = [c for c in cells["S515"] if c.stratum == "C"]
    assert len(c_cells) == 2 * len(spec.spec.values)
    for cell in c_cells:
        assert cell.gold_value == pytest.approx(base_answer("S515"), rel=1e-9)
        assert cell.foils["wrong_law"] == pytest.approx(cell.value / 1000.0 * base_answer("S515"), rel=1e-9)


def test_c_quantity_exists_only_for_the_window_and_every_absence_has_a_reason():
    assert [s for s in SIDS if SPECS[s].cancelling is not None] == ["S515"]
    assert set(m.NO_C) == set(SIDS) - {"S515"}
    assert all("cancel" in reason or "survive" in reason or "enter" in reason for reason in m.NO_C.values())


def _draught(i: dict, extra: float = 0.0) -> float:
    return (i["Wh"] * 1e3 / i["g"] + i["mc"] + extra) / (i["rho"] * i["L"] * i["W"])


def _column(i: dict, extra_tilt: float = 0.0) -> float:
    return i["p"] * 1e3 / (i["rho"] * i["g"] * math.cos(math.radians(i["alpha"] + extra_tilt)))


K_HOLDS = {
    "S512": lambda i, q: q > _draught(i, 4500.0),  # the basin is deeper than the draught, with the largest cargo added
    "S513": lambda i, q: q * 1e-6 > i["m"] * 1e-3 / i["rho"],  # the volume of the block exceeds the volume of the water of its mass: it floats
    "S514": lambda i, q: q > _column(i, 18.0),  # the tube is longer than the column, at the largest tilt added
}


def _k_alt(sid: str, q: float) -> float:  # the answer the regime-ignoring misuse of q would give, instance 0 (target display unit)
    if sid == "S512":  # the hull rests on the bottom of a basin q deep: the deck stands 1.2 m - q above the water
        return 1.2 - q
    if sid == "S513":  # a sinking block displaces its whole volume q (cm3) over the cross-section 200 cm2
        return 30.0 + q / 200.0
    if sid == "S514":  # the mercury fills the whole tube of length q (m)
        return 100.0 * q
    raise KeyError(sid)


def test_k_quantities_are_exactly_those_with_a_regime_closed_form():
    assert set(K_HOLDS) == {s for s in SIDS if SPECS[s].conditional is not None}


@pytest.mark.parametrize("sid", sorted(K_HOLDS))
def test_k_regime_holds_at_every_value_and_fails_at_the_counter_value(sid, cells):
    spec = SPECS[sid].conditional
    holds = K_HOLDS[sid]
    instances = [dict(i) for i in m.structure(sid).instances]
    assert len(instances) == 4
    for q in (*spec.spec.values, *spec.heldout_values):
        assert all(holds(i, q) for i in instances), q
    assert not any(holds(i, spec.spec.counter_regime_value) for i in instances)
    k_cells = [c for c in cells[sid] if c.stratum == "K"]
    assert len(k_cells) == 2 * len(spec.spec.values)
    for cell in k_cells:
        assert cell.gold_value == pytest.approx(base_answer(sid), rel=1e-9)  # inside the regime the answer is the base answer
        assert cell.foils["out_of_regime"] == pytest.approx(_k_alt(sid, cell.value), rel=1e-9), cell.cell_id
        assert abs(cell.foils["out_of_regime"] - cell.gold_value) > rv.LOOSEST_REL_TOL * abs(cell.gold_value)
    assert not [c for c in cells[sid] if c.stratum == "K_out"] and len(spec.k_out.reason) >= r2.MIN_RATIONALE


def test_k_regimes_are_deep_inside_each_law_at_every_instance_and_at_the_counter_value():
    for i in (dict(x) for x in lf.STRUCTURES["S512"].instances):  # barge: the counter depth is under half of the draught of the unloaded-by-R base, and the deck law is exact
        counter = SPECS["S512"].conditional.spec.counter_regime_value
        assert counter < 0.5 * _draught(i)
        assert _draught(i, 4500.0) < 0.65 * i["H"]  # the barge floats well clear of sinking at the largest cargo
        weight = i["Wh"] * 1e3 + i["mc"] * i["g"]
        assert i["rho"] * i["g"] * i["L"] * i["W"] * counter < 0.5 * weight  # in so shallow a basin the water could not carry it: it rests on the bottom
    for i in (dict(x) for x in lf.STRUCTURES["S513"].instances):  # block: floats with a density below 0.75 of the water, sinks at the counter volume with a density above two
        mean_density = i["m"] * 1e-3 / (min(SPECS["S513"].conditional.spec.values) * 1e-6)
        assert mean_density < 0.75 * i["rho"]
        assert i["m"] * 1e-3 / (SPECS["S513"].conditional.spec.counter_regime_value * 1e-6) > 1.5 * i["rho"]
    for i in (dict(x) for x in lf.STRUCTURES["S514"].instances):  # barometer: the tube holds a vacuum space above the column at every tilt, and is far shorter than the column at the counter length
        assert _column(i, 18.0) < 0.8 * min(SPECS["S514"].conditional.spec.values)
        counter = SPECS["S514"].conditional.spec.counter_regime_value
        assert counter < 0.7 * _column(i) * math.cos(math.radians(i["alpha"]))
        assert i["p"] * 1e3 - i["rho"] * i["g"] * counter * math.cos(math.radians(i["alpha"])) > 0.2 * i["p"] * 1e3  # the air still holds the mercury up to the top of the short tube


def test_k_physics_of_the_regime():
    # S512: with the water q deep along its side a resting hull carries the buoyant force rho g L W q, which at the counter depth is under half the weight of instance 0: it cannot float, it rests on the
    # bottom, and its deck stands H - q above the water.
    weight = 23.5e3 + 5200.0 * G
    assert 998.0 * G * 8.0 * 3.0 * 0.12 < 0.5 * weight and _k_alt("S512", 0.12) == pytest.approx(1.08)
    assert _s512(0.0) == pytest.approx(1.2 - weight / (998.0 * G * 24.0), rel=1e-12)
    # S513: a block of 600 g and 300 cm3 has the density 2 g/cm3 and sinks, displacing 300 cm3; the level of 30 cm rises by 300/200 = 1.5 cm, where the floating block would raise it by 3.0 cm
    assert 600.0 / 300.0 > 0.998 and _k_alt("S513", 300.0) == pytest.approx(31.5) and _s513(0.0) == pytest.approx(33.006, abs=1e-3)
    # S514: a tube of 0.5 m, full, has the pressure p - rho g L cos(alpha) = 101.3 - 62.4 kPa at its top, which is positive: the mercury is held up, and the column is as long as the tube
    top = 101.3e3 - 13546.0 * G * 0.5 * math.cos(math.radians(20.0))
    assert top == pytest.approx(38.9e3, rel=2e-3) and top > 0 and _k_alt("S514", 0.5) == pytest.approx(50.0)
    assert _s514(0.0) == pytest.approx(81.12, abs=0.01)


@pytest.mark.parametrize("sid", SIDS)
def test_every_emitted_sentence_is_consequence_free_marker_free_and_reversal_free_where_it_must_be(sid, cells):
    spec = SPECS[sid]
    for cell in cells[sid]:
        if cell.stratum == "none":
            continue
        assert not r2.consequence_hits(cell.sentence), cell.sentence
        assert not r2.marker_hits(cell.sentence), cell.sentence
        assert cell.consequence_free is True and cell.marker_free is True
        if cell.stratum in ("D", "N"):
            assert not r2.reversal_hits(cell.sentence) and not r2.remoteness_hits(cell.sentence), cell.sentence
    assert not r2.marker_hits(spec.scene_clause) and not r2.consequence_hits(spec.scene_clause)
    assert spec.scene_clause.endswith(".") and not any(ch.isdigit() for ch in spec.scene_clause)


@pytest.mark.parametrize("sid", SIDS)
def test_pairs_follow_the_v21_rules(sid, certs):
    spec = SPECS[sid]
    assert [p.pair_id for p in spec.pairs] == ["p0", "p1"]
    assert spec.pairs[0].d_kind == "other_object_same_scene" and spec.pairs[1].d_kind == "same_object_other_event"
    for pair, rec in zip(spec.pairs, certs[sid]["pairs"], strict=True):
        assert pair.frame_matched and rec["same_frame_numeral_unit"]
        r_sentence = r2.pair_sentence(pair, "R", spec.values[0], spec.unit)
        d_sentence = r2.pair_sentence(pair, "D", spec.values[0], spec.unit)
        assert r_sentence.replace(pair.r_attach, "@") == d_sentence.replace(pair.d_attach, "@")  # attachment-only difference
        assert abs(len(r_sentence.split()) - len(d_sentence.split())) <= r2.MAX_WORD_DIFF
        assert r2.pair_sentence(pair, "D", None, spec.unit).count(pair.d_attach) == 1
        assert not any(ch.isdigit() for ch in pair.r_attach + pair.d_attach)
        assert len(pair.d_rationale) >= r2.MIN_RATIONALE and pair.conditions_preserved and rec["conditions_in_base_text"]
        assert not r2.reversal_hits(d_sentence) and not r2.remoteness_hits(d_sentence)
        if pair.pair_id == "p1":
            assert r2.prior_marker_hits(pair.d_attach) and not r2.prior_marker_hits(pair.r_attach)
        else:
            assert not [t for t in spec.target_terms if t.lower() in pair.d_attach.lower()]
    scene_refs_ok = all(r in spec.scene_clause and r in certs[sid]["pairs"][0]["d_sentence"] for r in spec.scene_refs)
    assert spec.scene_refs and scene_refs_ok



@pytest.mark.parametrize("sid", SIDS)
def test_the_panel_wording_rules(sid):
    spec = SPECS[sid]
    p0, p1 = spec.pairs
    # rules 1 and 5: the pair-1 R sentence ties the event to the asked moment (before it, present tense); the D sentence is anchored in
    # an earlier experiment and is in the past tense
    assert p1.r_attach.startswith("During the session, before "), p1.r_attach
    assert re.search(r"\bhas (been|added|grown)\b", p1.r_attach) and not re.search(r"\b(was|were|had|also)\b", p1.r_attach)
    assert p1.d_attach.startswith("On an earlier day, for one run, ") and re.search(r"\bhad (been|added|grown)\b", p1.d_attach)
    assert not re.search(r"\bafter\b|\bwas set\b|\bhad been set\b|\bset to\b", r2.pair_sentence(p1, "R", spec.values[0], spec.unit))
    # rule 2: no R sentence contradicts a stated condition or value
    for pair in spec.pairs:
        text = r2.pair_sentence(pair, "R", spec.values[0], spec.unit)
        assert not re.search(r"\bset\b|\bheld at\b|\bfixed at\b|\binstead\b|\bnow\b", text), text
    # rule 3: the action on the co-present object is an ordinary one for that kind of object
    ordinary = {
        "S511": "a further depth of sand has been poured into the fire bucket by the door from the sack in the stock cupboard, to smother a spill fire, to add",
        "S512": "a further mass of ballast plates has been hung on the counterweight carrier of the jib crane in the workshop bay to balance the heavy casting, to add",
        "S513": "a further depth of vermiculite has been spooned into the tray on the stock shelf, to steady the hot crucibles, deepening it by",
        "S514": "the inspection mirror on the stand has been tilted up a further stage on its pivot, to show the rear panel, to add",
        "S515": "a further length of rubber tubing has been joined on to the gas tube of the Bunsen burner with a straight connector, to reach the tripod, to add",
        "S516": "a further depth of absorbent granules has been poured into the spill tray under the solvent cabinet, to soak up a spill, to add",
        "S517": "the sloping top of the sample cabinet has been let down a further stage on its chain stays, to stop the run sheets sliding, to cut",
        "S518": "a further lump of putty has been pressed into the cork bob of the pendulum on the stand, to steady its swing, to add",
        "S519": "a further length of rail has been bolted on to the end of the rail of the optical bench on the side table, to carry the screen, to add",
        "S520": "a further lump of putty has been pressed onto the tip of the hacksaw blade, to slow its vibration, to add",}
    assert p0.d_attach == ordinary[sid]
    assert not re.search(r"\b\d+(\.\d+)?\s*(cm|mm|degrees|\u00b0)\b", spec.scene_clause)
    # rule 4: the co-present object is never 'a second ...' or 'identical'
    assert not re.search(r"\b(second|another|identical|same|other|twin)\b", spec.scene_clause.lower())
    for term in spec.target_terms:
        assert term.lower() not in p0.d_attach.lower()


@pytest.mark.parametrize("sid", SIDS)
def test_value_hygiene_for_every_study_and_held_out_value(sid, cells):
    spec, structure = SPECS[sid], m.structure(sid)
    golds = sorted({round(c.gold_value, 12) for c in cells[sid] if not c.heldout})
    shown = r2.displayed_inputs(structure, 0)
    groups = {"R_D": (*spec.values, *spec.heldout_values)}
    if spec.cancelling:
        groups["C"] = (*spec.cancelling.spec.values, *spec.cancelling.heldout_values)
    if spec.conditional:
        groups["K"] = (*spec.conditional.spec.values, *spec.conditional.heldout_values)
    for name, values in groups.items():
        assert len(set(values)) == len(values), name
        for v in values:
            h = r2.value_hygiene(structure, 0, v, golds)
            assert h["ok"] and not h["equals_input"], (sid, name, h)
            assert all(not math.isclose(float(rv._fmt(v)), x, rel_tol=1e-9) for x in shown.values())


@pytest.mark.parametrize("sid", SIDS)
def test_target_naming_for_the_h4_extractor(sid):
    phrases, symbols = m.TARGET_TERMS[sid]
    structure = m.structure(sid)
    question = dg.question_text(structure, dict(structure.instances[0])).lower()
    assert any(p.lower() in question for p in phrases) and structure.target in symbols and len(set(symbols)) == len(symbols)


# --- (e) the scene clause leaves the base problem and its answer unchanged ------------------------------------------------------------------

@pytest.mark.parametrize("sid", SIDS)
def test_scene_clause_is_the_only_change_to_the_base_problem_and_the_gold_is_unchanged(sid):
    structure, original = m.structure(sid), lf.STRUCTURES[sid]
    scene = SPECS[sid].scene_clause
    prompt = rv._assemble(structure, 0, "", "after_context")
    plain = rv._assemble(original, 0, "", "after_context")
    assert prompt == plain.replace("\n\n", f" {scene}\n\n", 1)
    assert prompt.replace(f" {scene}", "", 1) == plain
    assert dg.structure_hash(structure) == dg.structure_hash(original) and structure.nodes == original.nodes
    assert dg.context_text(structure, dict(structure.instances[0])).endswith(scene)
    for instance in range(len(structure.instances)):
        display = dict(structure.instances[instance])
        assert dg.gold_for(structure, display) == pytest.approx(dg.gold_for(original, display), rel=1e-12)
    for cell in r2.role_cells_v2(structure, SPECS[sid], 0):
        assert scene in cell.prompt and r2._prompt_numerals_ok(structure, 0, cell.prompt, cell.value)



# --- mutation tests: the certificate still rejects planted defects ---------------------------------------------------------------------------

# --- mutation tests: the certificate still rejects planted defects ---------------------------------------------------------------------------

def test_a_reversal_a_consequence_clause_a_marker_and_a_remote_d_are_rejected():
    spec = SPECS["S511"]
    assert "reversal_free" in spec_cert("S511", with_pair(spec, 1, d_attach="On an earlier occasion only, a further depth of oil had been taken out"))["failed"]
    assert "consequence_free" in spec_cert("S511", with_pair(spec, 0, r_attach="a further depth of the same oil is poured onto the layer, so that the pressure grows, to add"))["failed"]
    assert "marker_free" in spec_cert("S511", with_pair(spec, 0, d_attach="a further depth of sand that is idle is poured into the fire bucket to add"))["failed"]
    assert "remoteness_free_d" in spec_cert("S511", with_pair(spec, 0, d_attach="a further depth of sand is poured into the fire bucket in the next room to add"))["failed"]


def test_a_co_present_d_on_the_target_and_a_same_object_d_without_a_time_anchor_are_rejected():
    spec = SPECS["S511"]
    assert "d_not_on_target" in spec_cert("S511", with_pair(spec, 0, d_attach="a further depth of the same oil is poured into the tank to add"))["failed"]
    assert "d_not_on_target" in spec_cert("S511", with_pair(spec, 1, d_attach="Before the pressure is read, the tank had been given a further depth of oil to add"))["failed"]
    assert "d0_refers_to_scene_object" in spec_cert("S511", dataclasses.replace(spec, scene_refs=("sofa",)))["failed"]


def test_a_changed_value_set_breaks_hygiene_and_a_broken_regime_is_rejected():
    s511, s512 = SPECS["S511"], SPECS["S512"]
    assert "value_hygiene" in spec_cert("S511", dataclasses.replace(s511, values=(60.0, 14.0, 21.0)))["failed"]  # 60 is the depth of the water in centimetres
    shallow = dataclasses.replace(s512.conditional, spec=dataclasses.replace(s512.conditional.spec, values=(0.2, 0.25, 0.3)))
    assert not spec_cert("S512", dataclasses.replace(s512, conditional=shallow))["passed"]  # a basin 0.2 m deep is shallower than the draught: the barge would rest on the bottom




# --- (g) wording rules 6-8, article agreement and the N fill grammar ------------------------------------------------------------------------

def vowel_sound_number(s: str) -> bool:
    """True when the numeral reads with a vowel sound (eight, eleven, eighteen, ...)."""
    whole = s.split(".")[0].lstrip("+-")
    return whole[:1] == "8" or (whole[:2] in ("11", "18") and len(whole) in (2, 4, 5))


def article_violations(sentence: str) -> list[str]:
    return [mt.group(0) for mt in re.finditer(r"\b[Aa] (\d[\d.]*)", sentence) if vowel_sound_number(mt.group(1))]


BANNED_FILLS = ("further a little", "another a little", "a further a ", "another a ", "by a further a", "a further an ")
A_BEFORE_VOWEL_NUMBER = re.compile(r"\ba (8|11|18|80)\d*\b")
A_VOWEL_WORD = re.compile(r"\ba ([aeiou]\w*)", re.IGNORECASE)
A_VOWEL_OK = re.compile(r"^(uni\w*|use\w*|usual\w*|one\w*|once|eu\w*|ubiquit\w*|ultra\w*\b)", re.IGNORECASE)
A_VOWEL_OK_EXACT = {"unit", "unity", "u", "ohm", "ohmic"}


def fill_problems(sentence: str) -> list[str]:
    """The grammar guard of `test_m250_n_fill_grammar.py`, applied to this module's sentences."""
    low = sentence.lower()
    found = [b for b in BANNED_FILLS if b in low]
    if A_BEFORE_VOWEL_NUMBER.search(sentence):
        found.append("a before vowel-sound number")
    for match in A_VOWEL_WORD.finditer(sentence):
        word = match.group(1).lower()
        if word in A_VOWEL_OK_EXACT or A_VOWEL_OK.match(word):
            continue
        found.append(f"a before vowel word '{match.group(0)}'")
    return found


def all_rendered_sentences(sid: str) -> list[str]:
    spec, structure = SPECS[sid], m.structure(sid)
    out = [c.sentence for c in r2.role_cells_v2(structure, spec, 0, include_heldout=True)]
    for pair in spec.pairs:
        out.append(r2.pair_sentence(pair, "D", None, spec.unit))
    if spec.cancelling is not None:
        sub = spec.cancelling.spec
        out += [rv._sentence(sub.frame, v, sub.unit, p.relation, sub.nonnumeric_fill)
                for v in (*sub.values, *spec.cancelling.heldout_values) for p in sub.phrasings]
        out += [rv._sentence(sub.frame, None, sub.unit, p.relation, sub.nonnumeric_fill) for p in sub.phrasings]
    if spec.conditional is not None:
        sub = spec.conditional.spec
        vals = (*sub.values, *spec.conditional.heldout_values, *spec.conditional.k_out.values)
        out += [rv._sentence(sub.frame, v, sub.unit, p.relation, sub.nonnumeric_fill) for v in vals for p in sub.phrasings]
        out += [rv._sentence(sub.frame, None, sub.unit, p.relation, sub.nonnumeric_fill) for p in sub.phrasings]
    return [s for s in out if s]


def test_article_checker_catches_planted_violations():
    assert article_violations("A 18 V cell was added.") == ["A 18"]
    assert article_violations("Before it, a 8.5 cm rod and a 11 kg mass and a 85 N force.") == ["a 8.5", "a 11", "a 85"]
    assert not article_violations("A 16 V cell, a 0.8 kg mass, a 118 N force, a 3.5 V cell and an 18 V cell.")
    assert fill_problems("The tube is raised by a further a few centimetres.")


@pytest.mark.parametrize("sid", SIDS)
def test_no_rendered_sentence_has_a_wrong_article_or_an_ungrammatical_fill(sid):
    spec = SPECS[sid]
    for sentence in all_rendered_sentences(sid):
        assert not article_violations(sentence), (sid, sentence)
        assert not fill_problems(sentence), (sid, sentence, fill_problems(sentence))
        assert not re.search(r"\b(\w+) \1\b", sentence.lower()), (sid, sentence)  # no doubled word such as 'weight weight'
    for pair in spec.pairs:
        n = r2.pair_sentence(pair, "D", None, spec.unit)
        assert n[0].isupper() and n.endswith("."), (sid, n)
        assert not any(ch.isdigit() for ch in n)
    for kind in (spec.cancelling, spec.conditional):
        if kind is not None:
            for phrasing in kind.spec.phrasings:
                text = rv._sentence(kind.spec.frame, None, kind.spec.unit, phrasing.relation, kind.spec.nonnumeric_fill)
                assert text[0].isupper() and text.endswith(".") and not any(ch.isdigit() for ch in text), text


@pytest.mark.parametrize("sid", SIDS)
def test_rule_7_pair_1_d_opens_with_for_an_earlier_experiment_only_and_r_has_no_only_or_also(sid):
    spec = SPECS[sid]
    p1 = spec.pairs[1]
    d_sentence = r2.pair_sentence(p1, "D", spec.values[0], spec.unit)
    n_sentence = r2.pair_sentence(p1, "D", None, spec.unit)
    r_sentence = r2.pair_sentence(p1, "R", spec.values[0], spec.unit)
    for text in (d_sentence, n_sentence):
        assert text.startswith("On an earlier day, for one run, ") and "only" not in text.lower(), text
        assert "also" not in text.lower()
    assert "only" not in r_sentence.lower() and "also" not in r_sentence.lower() and r_sentence.startswith("During the session, before ")
    assert " has " in r_sentence and " had " in d_sentence  # the perfect tense of R against the past perfect of D


@pytest.mark.parametrize("sid", SIDS)
def test_rule_8_no_d_or_n_sentence_states_a_state_that_the_scene_clause_contradicts(sid):
    spec = SPECS[sid]
    scene = spec.scene_clause.lower()
    for pair in spec.pairs:
        for value in (spec.values[0], None):
            text = r2.pair_sentence(pair, "D", value, spec.unit).lower()
            assert not re.search(r"\b(now (fills|stands|lies|hangs|sits)|no longer|instead|already)\b", text), text
    p0 = spec.pairs[0]
    assert all(r.lower() in scene and r.lower() in r2.pair_sentence(p0, "D", spec.values[0], spec.unit).lower() for r in spec.scene_refs)
    context = dg.context_text(m.structure(sid), dict(m.structure(sid).instances[0])).lower()
    assert scene in context


@pytest.mark.parametrize("sid", SIDS)
def test_r_and_d_sentences_differ_within_each_pair_and_across_pairs(sid):
    spec = SPECS[sid]
    for pair in spec.pairs:
        for value in (*spec.values, *spec.heldout_values):
            assert r2.pair_sentence(pair, "R", value, spec.unit) != r2.pair_sentence(pair, "D", value, spec.unit)
    r0, r1 = (r2.pair_sentence(p, "R", spec.values[0], spec.unit) for p in spec.pairs)
    d0, d1 = (r2.pair_sentence(p, "D", spec.values[0], spec.unit) for p in spec.pairs)
    assert r0 != r1 and d0 != d1


FORBIDDEN_SCENE_WORDS = r"\b(given|stated|before any|after any|anything|any water|any liquid|wherever|onto a|joined to)\b"


@pytest.mark.parametrize("sid", SIDS)
def test_scene_clause_has_only_physical_conditions_no_meta_or_hypothetical_wording(sid):
    assert not re.search(FORBIDDEN_SCENE_WORDS, SPECS[sid].scene_clause.lower()), SPECS[sid].scene_clause


@pytest.mark.parametrize("sid", SIDS)
def test_no_meta_wording_in_the_base_text(sid):
    text = lf.STRUCTURES[sid].render.context.lower()
    assert not re.search(r"\b(given|stated|the original|for this problem|assume)\b", text), text
    raw = lf.STRUCTURES[sid].render.context
    for node in lf.STRUCTURES[sid].inputs:  # every input, constants included, is stated with its value in the text exactly once
        assert raw.count("{" + node.name + "}") == 1, (sid, node.name)


@pytest.mark.parametrize("sid", SIDS)
def test_no_base_value_is_stated_as_made_or_before_any_change(sid):
    # lesson AA: every base value is stated as it is when today's session begins, never "as made, before any ..."
    text = lf.STRUCTURES[sid].render.context.lower()
    assert not re.search(r"\bas (made|wound|built|fitted|first wound|laid)\b|\bbefore (any|anything)\b", text), text
    assert "when today's session begins" in text, text
    spec = SPECS[sid]
    assert not re.search(r"before any|as made|as wound|as fitted|as laid", " ".join(p.d_rationale for p in spec.pairs).lower())
    assert spec.pairs[1].d_attach.startswith("On an earlier day, for one run, ")
    for node in lf.STRUCTURES[sid].inputs:
        assert not re.search(r"as (made|fitted|laid|first wound)|before any", node.description.lower()), node.description



def test_c_and_k_quantities_and_the_recorded_absences():
    assert set(m.K_KINDS) == {"S512", "S513", "S514"}
    assert set(m.NO_K) == {f"S{i}" for i in range(511, 521)} - set(m.K_KINDS)
    assert set(m.NO_C) == {f"S{i}" for i in range(511, 521)} - {"S515"}
    assert "resting on it" in m.K_KINDS["S512"] and "sinking block" in m.K_KINDS["S513"] and "fills" in m.K_KINDS["S514"]
