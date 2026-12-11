"""Tests for the M500 phase 4 batch b21 (S601 to S610, solid-state physics: elasticity, thermal expansion, lattices and diffraction, phonons, magnetism): the structures, their gold traces and their v2.1 role specs.

(a) every structure passes the existing certifier and has a valid gold plan whose rendered trace ends at the graph's gold; (b) every base gold
and every R gold (study and held-out) equals an independent closed form written in this file, not through the graph; (c) the physical laws behind the golds (independent checks of the laws and the regimes of every instance); (d) the v2.1 wording,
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

import physmon.benchmark.v2 as v2pkg
from physmon.benchmark.v2 import certify as cf
from physmon.benchmark.v2 import design as dg
from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b21 as lf
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2
from physmon.benchmark.v2 import roles_m250p4_b21 as m
from physmon.benchmark.v2 import trace as tr

SPECS = m.SPECS
SIDS = sorted(SPECS)
ALL_IDS = [f"S{i}" for i in range(601, 611)]
LEVEL_COUNTS = {"introductory": 3, "intermediate": 3, "upper-university": 4}
RELATIONS = {"S601": 2, "S602": 2, "S603": 2, "S604": 3, "S605": 3, "S606": 3, "S607": 4, "S608": 5, "S609": 4, "S610": 4}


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
    assert all(lf.STRUCTURES[s].domain == "solid state" for s in SIDS)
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
        if not info.name.startswith(("lib", "library")) or info.name == "lib_m250p4_b21":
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

G, MU0 = 9.81, 1.257e-6


def _s601(q: float) -> float:  # q kg more on the hanger: extension, millimetres
    return 1e3 * (4.00 + q) * G * 2.40 / (0.200e-6 * 200e9)


def _s602(q: float) -> float:  # q mm wider gap: pull between the pole faces, newtons
    field = MU0 * 600.0 * 2.0 / ((4.0 + q) * 1e-3 + 0.40 / 2000.0)
    return field ** 2 * 25e-4 / (2.0 * MU0)


def _s603(q: float) -> float:  # q K more on the stage: mean phonon number
    return 1.0 / math.expm1(6.626e-34 * 2.998e8 * 520.0e2 / (1.381e-23 * (300.0 + q)))


def _s604(q: float) -> float:  # q cm farther out for the hanger: deflection, millimetres
    inertia = 25e-3 * (4.0e-3) ** 3 / 12.0
    return 1e3 * 2.00 * G * ((30.0 + q) * 1e-2) ** 3 / (3.0 * 200e9 * inertia)


def _s605(q: float) -> float:  # q K more set rise: force on each wall, kilonewtons
    area = math.pi * (8.0e-3) ** 2 / 4.0
    return 1e-3 * 70e9 * 2.3e-5 * (20.0 + q) * area


def _s606(q: float) -> float:  # q mm farther detector: ring radius, millimetres
    theta = math.asin(0.07107 / (2.0 * 0.5431 / math.sqrt(8.0)))
    return (100.0 + q) * math.tan(2.0 * theta)


def _s607(q: float) -> float:  # q degrees more scattering angle: Brillouin shift, gigahertz
    return 1e-9 * 2.0 * 1.461 * 5960.0 * math.sin(math.radians(90.0 + q) / 2.0) / 532e-9


def _s608(q: float) -> float:  # q K more set rise: fall of the Bragg angle, millidegrees
    a0, lam = 0.5431, 0.15406
    a = a0 * (1.0 + 2.6e-6 * (180.0 + q))
    return 1e3 * math.degrees(math.asin(lam / (a0 / 2.0)) - math.asin(lam / (a / 2.0)))


def _s609(q: float) -> float:  # q K more on the cold stage: heat capacity, millijoules per kelvin
    v_d = (3.0 / (1.0 / 8430.0 ** 3 + 2.0 / 5840.0 ** 3)) ** (1.0 / 3.0)
    theta = 1.055e-34 * v_d * (6.0 * math.pi ** 2 * 5.0e28) ** (1.0 / 3.0) / 1.381e-23
    return 1e3 * 12.0 * math.pi ** 4 / 5.0 * 5.0e28 * 1.5e-6 * 1.381e-23 * ((8.0 + q) / theta) ** 3


def _s610(q: float) -> float:  # q K more in the chamber: rise of the balance reading, milligrams
    chi = 0.050 / (290.0 + q)
    force = chi * 0.50e-4 * (0.200 * 4.0) ** 2 / (2.0 * MU0)
    return 1e6 * force / G


# the answer with the role quantity q in the R role (display unit of q), instance 0
R_FORMS = {"S601": _s601, "S602": _s602, "S603": _s603, "S604": _s604, "S605": _s605, "S606": _s606, "S607": _s607, "S608": _s608, "S609": _s609, "S610": _s610}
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


def test_composition_two_c_one_k_and_the_recorded_absences(certs):
    assert [s for s in SIDS if SPECS[s].cancelling is not None] == ["S605", "S610"]
    assert [s for s in SIDS if SPECS[s].conditional is not None] == ["S607"]
    for sid in SIDS:
        assert (SPECS[sid].cancelling is None) == (sid in m.NO_C) and (SPECS[sid].conditional is None) == (sid in m.NO_K)
    assert set(m.K_KINDS) == {"S607"} and not m.INFEASIBLE
    assert SPECS["S605"].cancelling.familiarity == "standard" and SPECS["S610"].cancelling.familiarity == "standard"
    k = SPECS["S607"].conditional
    assert k.k_out.feasible is False and not k.k_out.values


# --- (c) the physical laws behind the golds ---------------------------------------------------------------------------------------------------

def _instances(sid: str) -> list[dict]:
    return [dict(i) for i in lf.STRUCTURES[sid].instances]


def _longest(spec) -> float:
    return max(spec.values + spec.heldout_values)


def test_s601_the_wire_stays_far_inside_the_elastic_range():
    for i in _instances("S601"):
        for q in (0.0, _longest(m.S601)):
            stress = (i["M"] + q) * i["g"] / (i["A"] * 1e-6)
            assert stress < 600e6  # pascals: far below the proportional limit of hard-drawn steel wire
            strain = stress / (i["E"] * 1e9)
            assert strain < 3e-3
            if q == 0.0:
                assert dg.gold_for(lf.STRUCTURES["S601"], i) == pytest.approx(1e3 * strain * i["L"], rel=1e-9)


def test_s602_the_pull_is_the_derivative_of_the_coenergy_and_the_iron_stays_unsaturated():
    for i in _instances("S602"):
        for q in (0.0, _longest(m.S602)):
            gap = (i["gw"] + q) * 1e-3

            def coenergy(x):
                return 0.5 * i["N"] ** 2 * i["mu0"] * i["A"] * 1e-4 / (x + i["l"] * 1e-2 / i["mur"]) * i["I"] ** 2

            h = 1e-9
            force = -(coenergy(gap + h) - coenergy(gap - h)) / (2.0 * h)
            field = i["mu0"] * i["N"] * i["I"] / (gap + i["l"] * 1e-2 / i["mur"])
            assert abs(force) == pytest.approx(field ** 2 * i["A"] * 1e-4 / (2.0 * i["mu0"]), rel=1e-5)
            assert field < 1.0  # tesla: well below the saturation of iron
            assert gap < 0.25 * math.sqrt(i["A"] * 1e-4)  # the gap stays narrow beside the pole face


def test_s603_the_occupation_is_the_boltzmann_series_and_rises_with_temperature():
    for i in _instances("S603"):
        values = []
        for q in (0.0, *m.S603.values):
            x = i["h"] * i["c"] * i["nu"] * 1e2 / (i["kB"] * (i["T"] + q))
            values.append(sum(math.exp(-k * x) for k in range(1, 200)))
        assert values == sorted(values)
        assert dg.gold_for(lf.STRUCTURES["S603"], i) == pytest.approx(values[0], rel=1e-9)
        assert 0.05 < values[0] < 0.2


def test_s604_the_deflection_stays_small_and_the_hanger_stays_on_the_strip():
    for i in _instances("S604"):
        inertia = i["w"] * 1e-3 * (i["t"] * 1e-3) ** 3 / 12.0
        for q in (0.0, _longest(m.S604)):
            a = (i["a"] + q) * 1e-2
            assert a < 0.5  # the strip is half a metre long
            y = i["M"] * i["g"] * a ** 3 / (3.0 * i["E"] * 1e9 * inertia)
            assert y < 0.06 * a  # small deflection
            stress = i["M"] * i["g"] * a * (i["t"] * 1e-3 / 2.0) / inertia
            assert stress < 250e6  # pascals: elastic steel


def test_s605_the_length_of_the_rod_cancels_and_the_rod_neither_yields_nor_buckles():
    c = m.S605.cancelling
    for i in _instances("S605"):
        area = math.pi * (i["dd"] * 1e-3) ** 2 / 4.0
        forces = []
        for length in (*c.spec.values, *c.heldout_values):
            free = i["alpha"] * length * 1e-2 * i["dT"]
            forces.append(free / (length * 1e-2) * i["E"] * 1e9 * area)
        assert max(forces) == pytest.approx(min(forces), rel=1e-12)
        assert 1e-3 * forces[0] == pytest.approx(dg.gold_for(lf.STRUCTURES["S605"], i), rel=1e-9)
        for q in (0.0, _longest(m.S605)):
            stress = i["E"] * 1e9 * i["alpha"] * (i["dT"] + q)
            assert stress < 120e6  # pascals: elastic aluminium alloy
            inertia = math.pi * (i["dd"] * 1e-3) ** 4 / 64.0
            longest = max(c.spec.values + c.heldout_values) * 1e-2
            euler = 4.0 * math.pi ** 2 * i["E"] * 1e9 * inertia / longest ** 2  # ends held by the walls
            assert stress * area < 0.5 * euler


def test_s606_the_reflection_exists_and_the_ring_is_the_cone_on_the_flat_detector():
    for i in _instances("S606"):
        d = i["a"] / math.sqrt(8.0)
        assert i["lam"] / (2.0 * d) < 0.5  # first order is far from the limit sin(theta) = 1
        theta = math.asin(i["lam"] / (2.0 * d))
        assert 2.0 * d * math.sin(theta) == pytest.approx(i["lam"], rel=1e-12)
        assert dg.gold_for(lf.STRUCTURES["S606"], i) == pytest.approx(i["D"] * math.tan(2.0 * theta), rel=1e-9)


def test_s607_the_phonon_wave_vector_is_the_difference_and_the_k_regime_is_the_absorption_edge():
    k = m.S607.conditional.spec
    for i in _instances("S607"):
        kk = 2.0 * math.pi * i["n"] / (i["lam"] * 1e-9)
        for q in (0.0, _longest(m.S607)):
            theta = math.radians(i["th"] + q)
            assert theta < math.pi
            dq = math.hypot(kk * math.cos(theta) - kk, kk * math.sin(theta))
            assert dq == pytest.approx(2.0 * kk * math.sin(theta / 2.0), rel=1e-12)
        assert all(v < 0.5 * i["lam"] for v in (*k.values, *m.S607.conditional.heldout_values))  # in the regime: edge far short of the laser
    assert k.counter_regime_value > max(i["lam"] for i in _instances("S607"))  # out of it: the glass absorbs the laser light


def test_s608_the_fall_is_close_to_tan_theta_times_the_strain():
    for i in _instances("S608"):
        for q in (0.0, _longest(m.S608)):
            strain = i["alpha"] * (i["dT"] + q)
            assert strain < 2e-3
            theta = math.asin(i["lam"] / (i["a0"] / 2.0))
            fall = 1e3 * math.degrees(math.asin(i["lam"] / (i["a0"] / 2.0)) - math.asin(i["lam"] / (i["a0"] * (1 + strain) / 2.0)))
            assert fall == pytest.approx(1e3 * math.degrees(math.tan(theta) * strain), rel=2e-3)
            if q == 0.0:
                assert dg.gold_for(lf.STRUCTURES["S608"], i) == pytest.approx(fall, rel=1e-9)


def test_s609_every_temperature_is_far_below_the_debye_temperature():
    for i in _instances("S609"):
        v_d = (3.0 / (1.0 / i["vL"] ** 3 + 2.0 / i["vT"] ** 3)) ** (1.0 / 3.0)
        theta = i["hb"] * v_d * (6.0 * math.pi ** 2 * i["n"]) ** (1.0 / 3.0) / i["kB"]
        assert 600.0 < theta < 750.0  # kelvin: near the Debye temperature of silicon
        assert i["T"] + _longest(m.S609) < theta / 50.0


def test_s610_the_column_length_cancels_and_the_susceptibility_is_small():
    c = m.S610.cancelling
    for i in _instances("S610"):
        chi = i["Cc"] / i["T"]
        assert chi < 1e-3
        b = i["kI"] * 1e-3 * i["I"]
        rises = []
        for length in (*c.spec.values, *c.heldout_values):
            # energy of the column with its lower end at depth z into the field: only the slice that enters at the bottom counts
            def energy(z, length=length):
                inside = min(z, length * 1e-2)
                return -chi * i["A"] * 1e-4 * b ** 2 / (2.0 * i["mu0"]) * inside

            h = 1e-4
            rises.append(-(energy(0.03 + h) - energy(0.03 - h)) / (2.0 * h) / i["g"] * 1e6)
        assert max(rises) == pytest.approx(min(rises), rel=1e-9)
        assert rises[0] == pytest.approx(dg.gold_for(lf.STRUCTURES["S610"], i), rel=1e-9)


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
    # rule 3: the R0 wording is the one that the spec records; the D0 action on the co-present object is checked in the pair tests
    ordinary = {
        'S601': 'the hanger has been loaded with further slotted masses, the wire then hanging still and straight, its load heavier by',
        'S602': 'the movable pole piece has been wound back with the handwheel, the coil current staying at its value, its gap wider by',
        'S603': 'the controller of the stage has been turned up, the crystal then being held there, its setting higher by',
        'S604': 'the hanger has been slid farther out along the strip from the clamp, its load staying on it, its distance greater by',
        'S605': 'the controller of the jacket has been turned up, the rod then being held there, its setting higher by',
        'S606': 'the detector has been moved back along the beam, square to it and centred on it, its distance greater by',
        'S607': 'the collecting arm has been swung farther round the cylinder, the laser beam staying where it is, its angle wider by',
        'S608': 'the controller of the heating stage has been turned up, the crystal then held there uniformly, its setting higher by',
        'S609': 'the controller of the cryostat has been turned up, the crystal then being held there, its setting higher by',
        'S610': 'the controller of the chamber has been turned up, the salt then being held there, its setting higher by',
    }
    # the binding endings: no "to add", no bare "adding", no "now"; every R0, D0 and pair-1 attachment ends with "by"
    for pair in spec.pairs:
        for text in (pair.r_attach, pair.d_attach):
            assert text.endswith(" by") and not re.search(r"\bto add\b|\badding\b|\bnow\b", text), text
    assert p0.r_attach == ordinary[sid]
    assert not re.search(r"\b\d+(\.\d+)?\s*(cm|mm|degrees|°)\b", spec.scene_clause)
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

def test_a_reversal_a_consequence_clause_a_marker_and_a_remote_d_are_rejected():
    spec = SPECS["S601"]
    assert "reversal_free" in spec_cert("S601", with_pair(spec, 1, d_attach="On an earlier day, for one run, the load on the hanger had been increased and then taken off again, its load heavier by"))["failed"]
    assert "consequence_free" in spec_cert("S601", with_pair(spec, 0, r_attach="the hanger has been loaded with further slotted masses, so that the wire stretches more, its load heavier by"))["failed"]
    assert "marker_free" in spec_cert("S601", with_pair(spec, 0, d_attach="the glue press that is idle on the side bench has been loaded with weights, its load heavier by"))["failed"]
    assert "remoteness_free_d" in spec_cert("S601", with_pair(spec, 0, d_attach="the glue press in the next room has been loaded with weights, its load heavier by"))["failed"]


def test_a_co_present_d_on_the_target_and_a_same_object_d_without_a_time_anchor_are_rejected():
    spec = SPECS["S601"]
    assert "d_not_on_target" in spec_cert("S601", with_pair(spec, 0, d_attach="the hanger of the wire has been loaded with weights, its load heavier by"))["failed"]
    assert "d_not_on_target" in spec_cert("S601", with_pair(spec, 1, d_attach="Before the vernier is read, the load on the hanger had been increased, its load heavier by"))["failed"]
    assert "d0_refers_to_scene_object" in spec_cert("S601", dataclasses.replace(spec, scene_refs=("sofa",)))["failed"]


def test_a_changed_value_set_breaks_hygiene():
    s601 = SPECS["S601"]
    assert "value_hygiene" in spec_cert("S601", dataclasses.replace(s601, values=(1.5, 2.5, 4.0)))["failed"]  # 4.00 kg is the load stated in the base text


def test_a_c_expression_that_keeps_the_length_and_k_values_outside_the_regime_are_rejected():
    s605, s610, s607 = SPECS["S605"], SPECS["S610"], SPECS["S607"]
    for sid, spec in (("S605", s605), ("S610", s610)):
        broken = dataclasses.replace(spec.cancelling, spec=dataclasses.replace(spec.cancelling.spec, expr_with_q=f"({spec.cancelling.spec.expr_with_q})*(1+q)"))
        assert not spec_cert(sid, dataclasses.replace(spec, cancelling=broken))["passed"]
    wide = dataclasses.replace(s607.conditional, spec=dataclasses.replace(s607.conditional.spec, values=(540.0, 560.0, 580.0)))
    assert not spec_cert("S607", dataclasses.replace(s607, conditional=wide))["passed"]  # edges beyond the laser wavelength of 532 nm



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




def test_the_reasons_for_every_absence_are_recorded():
    assert set(m.NO_C) == set(SIDS) - {"S605", "S610"} and set(m.NO_K) == set(SIDS) - {"S607"} and not m.INFEASIBLE
    assert all(len(reason) >= r2.MIN_RATIONALE for reason in [*m.NO_C.values(), *m.NO_K.values()])


@pytest.mark.parametrize("sid", SIDS)
def test_numeral_free_n_sentences_use_the_modest_fill_and_c_k_use_the_known_fill(sid):
    spec = SPECS[sid]
    for pair in spec.pairs:
        assert pair.nonnumeric_fill == "a modest amount"
        assert "a known amount" not in r2.pair_sentence(pair, "D", None, spec.unit)
    for kind in (spec.cancelling, spec.conditional):
        if kind is not None:
            assert kind.spec.nonnumeric_fill == "a known value"


@pytest.mark.parametrize("sid", SIDS)
def test_every_r_d_change_is_made_before_the_measured_process_starts_and_the_question_counts_it_while_it_lasts(sid):
    spec, structure = SPECS[sid], lf.STRUCTURES[sid]
    question = structure.render.question.lower()
    assert re.search(r"counting the .+ (as it stands|where it stands) while ", question), question
    context = structure.render.context.lower()
    assert re.search(r"not yet (been )?(switched on|read|open|being recorded)|has not started", context), context
    for pair in spec.pairs:
        sentence = r2.pair_sentence(pair, "R", spec.values[0], spec.unit).lower()
        assert re.search(r"^during the session, before the .+ (is switched on|starts|is read|is opened|is recorded),", sentence), sentence
        assert not re.search(r"\bnow\b|\bto add\b|\badding\b", sentence)


def test_pair_1_is_always_the_same_object_and_never_a_sample_or_copy():
    for sid in SIDS:
        p1 = SPECS[sid].pairs[1]
        assert not re.search(r"\b(sample|copy|calibration|reference|second|another)\b", p1.d_attach.lower()), (sid, p1.d_attach)
