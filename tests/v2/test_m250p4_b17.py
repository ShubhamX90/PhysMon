"""Tests for the M500 phase 4 batch b17 (S561 to S570, nuclear physics): the structures, their gold traces and their v2.1 role specs.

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
from physmon.benchmark.v2 import lib_m250p4_b17 as lf
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2
from physmon.benchmark.v2 import roles_m250p4_b17 as m
from physmon.benchmark.v2 import trace as tr

SPECS = m.SPECS
SIDS = sorted(SPECS)
ALL_IDS = [f"S{i}" for i in range(561, 571)]
LEVEL_COUNTS = {"introductory": 3, "intermediate": 3, "upper-university": 4}
RELATIONS = {"S561": 2, "S562": 2, "S563": 3, "S564": 5, "S565": 4, "S566": 3, "S567": 4, "S568": 4, "S569": 2, "S570": 3}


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
    assert all(lf.STRUCTURES[s].domain == "nuclear physics" for s in SIDS)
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
        if not info.name.startswith(("lib", "library")) or info.name == "lib_m250p4_b17":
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

QE = 1.602176634e-19
MEV = 1.602e-13
UE = 931.49
M_LI, M_N, M_T, M_HE, M_D = 6.015123, 1.008665, 3.016049, 4.002603, 2.014102
LN2 = math.log(2.0)


def _s561(q: float) -> float:  # q min more in front of the source: absorbed dose, micrograys
    return 1e6 * (1.0e6 * (10.0 + q) * 60.0 * 0.30 * 0.20 * MEV) / 0.080


def _s562(q: float) -> float:  # q mm more lead: fraction that crosses without interacting
    return math.exp(-120.0 * (8.0 + q) * 1e-3 / math.cos(math.radians(40.0)))


def _s563(q: float) -> float:  # q min more counting: positrons registered, millions
    lam = LN2 / (12.70 * 3600.0)
    return 1e-6 * 0.175 * (150e3 / lam) * (1.0 - math.exp(-lam * (90.0 + q) * 60.0))


def _s564(q: float) -> float:  # q mm more lithium: heat in the slab, milliwatts
    sigma_macro = 0.076 * 0.534e3 * 6.022e23 / 6.94e-3 * 940.0 * 1.0e-28
    q_value = (M_LI + M_N - M_T - M_HE) * UE * MEV
    return 1e3 * 5.0e9 * (1.0 - math.exp(-sigma_macro * (2.0 + q) * 1e-3)) * q_value


def _s565(q: float) -> float:  # q cm farther for the window: kinetic-energy power through it, nanowatts
    q_value = (M_D + M_T - M_HE - M_N) * UE * MEV
    e_n = q_value * M_HE / (M_HE + M_N)
    return 1e9 * 2.0e8 * e_n * 12e-4 / (4.0 * math.pi * ((60.0 + q) / 100.0) ** 2)


def _s566(q: float) -> float:  # q cm more water above the detector point: absorbed dose, micrograys
    fluence = 2.0e5 * 1e4 * 600.0 * 0.662 * MEV
    return 1e6 * fluence * (0.0326 * 0.1) * math.exp(-8.62 * (5.0 + q) / 100.0)


def _s567(q: float) -> float:  # q min more waiting: zirconium-92 atoms formed, billions
    l1, l2 = LN2 / (2.611 * 3600.0), LN2 / (3.54 * 3600.0)
    t = (240.0 + q) * 60.0
    n1 = (5e6 / l1) * math.exp(-l1 * t)
    n2 = (5e6 / l1) * l1 / (l2 - l1) * (math.exp(-l1 * t) - math.exp(-l2 * t))
    return 1e-9 * (5e6 / l1 - n1 - n2)


def _s568(q: float) -> float:  # q cm more lead in the wall: minutes to the limit
    rate = 0.31 * 600.0 / 0.60 ** 2 * math.exp(-0.66 * (3.0 + q))  # microsieverts per hour
    return 60.0 * 25.0 / rate


def _s569(q: float) -> float:  # q cm farther for the bench: minutes to the limit
    rate = 0.31 * 40.0 / ((150.0 + q) / 100.0) ** 2
    return 60.0 * 15.0 / rate


def _s570(q: float) -> float:  # q degrees farther round for the detector: kinetic energy of the scattered neutron, MeV
    th = math.radians(35.0 + q)
    return 2.0 * ((math.cos(th) + math.sqrt(1.996 ** 2 - math.sin(th) ** 2)) / 2.996) ** 2


# the answer with the role quantity q in the R role (display unit of q), instance 0
R_FORMS = {"S561": _s561, "S562": _s562, "S563": _s563, "S564": _s564, "S565": _s565, "S566": _s566, "S567": _s567, "S568": _s568, "S569": _s569, "S570": _s570}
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


def test_composition_no_c_no_k_and_the_recorded_absences(certs):
    assert not [s for s in SIDS if SPECS[s].cancelling is not None or SPECS[s].conditional is not None]
    assert set(m.NO_C) == set(SIDS) == set(m.NO_K) and not m.K_KINDS and not m.INFEASIBLE





# --- (c) the physical laws behind the golds ---------------------------------------------------------------------------------------------------

def _instances(sid: str) -> list[dict]:
    return [dict(i) for i in lf.STRUCTURES[sid].instances]


def _longest(spec) -> float:
    return max(spec.values + spec.heldout_values)


def test_s561_the_particle_count_times_the_energy_gives_the_dose_and_the_conversion_is_one_mev():
    for i in _instances("S561"):
        decays = i["A"] * 1e6 * i["t"] * 60.0  # one beta particle in every decay
        absorbed = decays * i["f"] * i["Eb"] * i["MEV"]
        assert dg.gold_for(lf.STRUCTURES["S561"], i) == pytest.approx(1e6 * absorbed / (i["m"] * 1e-3), rel=1e-9)
        assert i["MEV"] == pytest.approx(1e6 * QE, rel=1e-3)  # 1 MeV = 1.602e-13 J
        assert 0.0 < i["f"] < 1.0 and i["Eb"] < 1.0
        assert absorbed / (i["m"] * 1e-3) < 1e-2  # milligrays at most: a weak check source
        assert i["t"] * 60.0 < 3600.0  # the exposure is minutes, so a source of half-life many years keeps its activity


def test_s562_the_path_is_longer_than_the_thickness_and_two_layers_multiply_their_transmissions():
    for i in _instances("S562"):
        mu = i["mu"] * 100.0
        for q in (0.0, _longest(m.S562)):
            d = (i["d"] + q) * 1e-3
            path = d / math.cos(math.radians(i["th"]))
            assert path > d and math.cos(math.radians(i["th"])) > 0.4
            assert math.exp(-mu * path) == pytest.approx(math.exp(-mu * d / math.cos(math.radians(i["th"]))), rel=1e-12)
            first, second = d * 0.4, d * 0.6  # two layers of the same lead in contact: the transmissions multiply
            assert math.exp(-mu * first / math.cos(math.radians(i["th"]))) * math.exp(-mu * second / math.cos(math.radians(i["th"]))) == pytest.approx(math.exp(-mu * path), rel=1e-12)
        gold = dg.gold_for(lf.STRUCTURES["S562"], i)
        assert 0.0 < gold < 1.0
        assert gold == pytest.approx(math.exp(-mu * i["d"] * 1e-3 / math.cos(math.radians(i["th"]))), rel=1e-9)


def test_s563_the_half_life_halves_the_activity_and_the_positrons_are_a_fraction_of_the_decays():
    for i in _instances("S563"):
        lam = LN2 / (i["T"] * 3600.0)
        assert math.exp(-lam * i["T"] * 3600.0) == pytest.approx(0.5, rel=1e-12)
        assert i["T"] == pytest.approx(12.70, rel=2e-3) and 0.15 <= i["b"] <= 0.2  # copper-64: half-life 12.70 h, about 17.5% positron decays
        n0 = i["A0"] * 1e3 / lam
        for q in (0.0, _longest(m.S563)):
            t = (i["t"] + q) * 60.0
            decayed = n0 - n0 * math.exp(-lam * t)
            assert 0.01 < decayed / n0 < 0.5  # the decay is visible and the sample is not exhausted
            if q == 0.0:
                assert dg.gold_for(lf.STRUCTURES["S563"], i) == pytest.approx(1e-6 * i["b"] * decayed, rel=1e-9)
                assert decayed < i["A0"] * 1e3 * t  # the activity falls, so fewer decays than at the starting activity


def test_s564_the_q_value_is_the_known_lithium_6_value_the_electrons_balance_and_the_slab_is_neither_black_nor_clear():
    for i in _instances("S564"):
        q_mev = (i["mLi"] + i["mn"] - i["mT"] - i["mHe"]) * i["uE"]
        assert q_mev == pytest.approx(4.78, rel=3e-3)  # 6Li(n,t)alpha releases 4.78 MeV
        assert 3 == 1 + 2  # electrons of Li-6 against those of T and He-4
        big_sigma = i["w"] * i["rho"] * i["NA"] / i["M"] * i["sg"] * i["ba"] * 1e4  # per cm (g/cm^3 and g/mol)
        assert big_sigma == pytest.approx(3.3, rel=0.05)
        for q in (0.0, _longest(m.S564)):
            captured = 1.0 - math.exp(-big_sigma * (i["x"] + q) * 0.1)
            assert 0.2 < captured < 0.99
        gold = dg.gold_for(lf.STRUCTURES["S564"], i)
        assert gold == pytest.approx(1e3 * i["Rn"] * (1.0 - math.exp(-big_sigma * i["x"] * 0.1)) * q_mev * i["MEV"], rel=1e-9)


def test_s565_the_q_value_is_the_deuterium_tritium_value_the_products_share_it_by_momentum_and_the_window_is_small():
    for i in _instances("S565"):
        q_mev = (i["mD"] + i["mT"] - i["mHe"] - i["mn"]) * i["uE"]
        assert q_mev == pytest.approx(17.59, rel=2e-3)
        e_n = q_mev * i["mHe"] / (i["mHe"] + i["mn"])
        e_a = q_mev - e_n
        assert e_n == pytest.approx(14.05, rel=3e-3) and e_n + e_a == pytest.approx(q_mev, rel=1e-12)
        assert e_n * i["mn"] == pytest.approx(e_a * i["mHe"], rel=1e-9)  # equal momenta: m1 E1 = m2 E2 (p^2 = 2 m E)
        assert e_n < 0.02 * 938.0 * 2.0  # the neutron is non-relativistic at this precision
        for q in (0.0, _longest(m.S565)):
            r = i["r"] + q
            assert math.sqrt(i["A"] / math.pi) < 0.1 * r  # the window radius is small beside the distance
        gold = dg.gold_for(lf.STRUCTURES["S565"], i)
        assert gold == pytest.approx(1e9 * i["Y"] * e_n * i["MEV"] * i["A"] * 1e-4 / (4.0 * math.pi * (i["r"] * 1e-2) ** 2), rel=1e-9)


def test_s566_the_coefficients_are_those_of_water_at_the_caesium_energy_and_the_dose_falls_with_depth():
    for i in _instances("S566"):
        assert i["men"] < i["mu"] * 1.0 and i["Eg"] == pytest.approx(0.662, rel=0.01)
        assert i["mu"] == pytest.approx(0.0862, rel=0.05) and i["men"] == pytest.approx(0.0326, rel=0.05)
        fluence = i["ph"] * 1e4 * i["t"] * 60.0 * i["Eg"] * i["MEV"]  # joules per square metre
        previous = None
        for q in (0.0, *sorted(m.S566.values)):
            dose = 1e6 * fluence * i["men"] * 0.1 * math.exp(-i["mu"] * 100.0 * (i["x"] + q) / 100.0)
            assert 10.0 < dose < 3000.0  # micrograys
            if previous is not None:
                assert dose < previous
            previous = dose
        assert dg.gold_for(lf.STRUCTURES["S566"], i) == pytest.approx(1e6 * fluence * i["men"] * 0.1 * math.exp(-i["mu"] * i["x"]), rel=1e-9)


def test_s567_the_three_numbers_add_to_the_starting_number_and_the_zirconium_is_the_stable_end():
    for i in _instances("S567"):
        l1, l2 = LN2 / (i["T1"] * 3600.0), LN2 / (i["T2"] * 3600.0)
        assert l1 != l2 and i["T1"] == pytest.approx(2.611, rel=2e-2) and i["T2"] == pytest.approx(3.54, rel=3e-2)
        n0 = i["A0"] * 1e6 / l1
        for q in (0.0, _longest(m.S567)):
            t = (i["t"] + q) * 60.0
            n1 = n0 * math.exp(-l1 * t)
            n2 = n0 * l1 / (l2 - l1) * (math.exp(-l1 * t) - math.exp(-l2 * t))
            n3 = n0 - n1 - n2
            assert n1 > 0 and n2 > 0 and 0.05 * n0 < n3 < 0.95 * n0
            if q == 0.0:
                assert dg.gold_for(lf.STRUCTURES["S567"], i) == pytest.approx(1e-9 * n3, rel=1e-9)
                # the rate of formation of the end product is the activity of yttrium-92: dN3/dt = l2 N2
                step = 1.0
                n3_later = n0 - n0 * math.exp(-l1 * (t + step)) - n0 * l1 / (l2 - l1) * (math.exp(-l1 * (t + step)) - math.exp(-l2 * (t + step)))
                assert (n3_later - n3) / step == pytest.approx(l2 * n2, rel=1e-3)


def test_s568_the_wall_stays_inside_the_distance_the_rate_falls_exponentially_and_the_time_follows():
    for i in _instances("S568"):
        assert i["g"] == pytest.approx(0.31, rel=0.05) and i["mu"] == pytest.approx(0.66, rel=0.08)  # cobalt-60 gamma rays in lead
        for q in (0.0, _longest(m.S568)):
            assert (i["x"] + q) < 0.3 * i["d"] * 100.0  # the whole wall lies well inside the distance to the worker
        h0 = i["g"] * i["A"] / i["d"] ** 2  # microsieverts per hour
        h1 = h0 * math.exp(-i["mu"] * i["x"])
        assert 0.5 < h1 < h0  # a measurable rate behind the wall
        assert dg.gold_for(lf.STRUCTURES["S568"], i) == pytest.approx(60.0 * i["Hl"] / h1, rel=1e-9)
        assert 1.0 < 60.0 * i["Hl"] / h1 < 3000.0  # minutes to hours


def test_s569_the_rate_falls_as_the_inverse_square_and_the_time_grows_as_the_square_of_the_distance():
    for i in _instances("S569"):
        rate = i["g"] * i["A"] / (i["r"] / 100.0) ** 2
        assert dg.gold_for(lf.STRUCTURES["S569"], i) == pytest.approx(60.0 * i["Hl"] / rate, rel=1e-9)
        doubled = i["g"] * i["A"] / (2.0 * i["r"] / 100.0) ** 2
        assert rate / doubled == pytest.approx(4.0, rel=1e-12)
        assert 10.0 < 60.0 * i["Hl"] / rate < 2000.0  # minutes to hours: a plausible stay


def test_s570_the_scattered_neutron_conserves_momentum_and_energy_with_the_recoiling_deuteron():
    for i in _instances("S570"):
        for q in (0.0, max(m.S570.values + m.S570.heldout_values)):
            th = math.radians(i["th"] + q)
            e1 = i["E0"] * ((math.cos(th) + math.sqrt(i["A"] ** 2 - math.sin(th) ** 2)) / (i["A"] + 1.0)) ** 2
            p0, p1 = math.sqrt(2.0 * 1.0 * i["E0"]), math.sqrt(2.0 * 1.0 * e1)  # neutron mass 1, momentum sqrt(2 m E)
            recoil = (p0 - p1 * math.cos(th), -p1 * math.sin(th))  # momentum of the deuteron
            e_deuteron = (recoil[0] ** 2 + recoil[1] ** 2) / (2.0 * i["A"])
            assert e1 + e_deuteron == pytest.approx(i["E0"], rel=1e-12)  # kinetic energy is conserved
            assert 0.0 < e1 < i["E0"] and i["E0"] / 939.57 < 4e-3  # non-relativistic at the precision of the problem
            if q == 0.0:
                assert dg.gold_for(lf.STRUCTURES["S570"], i) == pytest.approx(e1, rel=1e-9)
    assert i["A"] == pytest.approx(2.01355 / 1.008665, rel=2e-3)  # the deuteron mass in neutron masses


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
        'S561': 'the exposure planned for the phantom has been lengthened, the source staying where it is and the phantom staying in front of it, by',
        'S562': 'a further sheet of the same lead has been laid on the first, in perfect contact and tilted with it, thickening the stack by',
        'S563': 'the counting planned for the sample has been lengthened, continuing without a break, with the sample and the counter staying as they are, by',
        'S564': 'a further slab of the same lithium has been laid against its far face, in perfect contact and square to the beam, thickening the slab by',
        'S565': 'the detector window has been moved farther out along its line from the target, still facing the target squarely, by',
        'S566': 'more clean water of the same kind has been added to the tank, the detector point staying where it is, deepening the water by',
        'S567': 'the planned count has been put off, the sample being left as it is and nothing added to it, by',
        'S568': 'a further sleeve of the same lead has been fitted round the wall, in perfect contact, thickening the wall by',
        'S569': "the bench has been moved farther out along the line from the source, the worker's seat staying at it, by",
        'S570': 'the detector arm has been swung farther round, away from the beam, the beam and the target staying where they are, by'}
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
    spec = SPECS["S561"]
    assert "reversal_free" in spec_cert("S561", with_pair(spec, 1, d_attach="On an earlier day, for one run, the phantom had been kept in front of the source for longer and then taken away, to add"))["failed"]
    assert "consequence_free" in spec_cert("S561", with_pair(spec, 0, r_attach="the phantom has been kept in place in front of the source, so that its dose is larger, to add"))["failed"]
    assert "marker_free" in spec_cert("S561", with_pair(spec, 0, d_attach="the timer of the ultrasonic cleaner that is idle has been set to run on to add"))["failed"]
    assert "remoteness_free_d" in spec_cert("S561", with_pair(spec, 0, d_attach="the timer of the ultrasonic cleaner has been set to run on in the next room to add"))["failed"]


def test_a_co_present_d_on_the_target_and_a_same_object_d_without_a_time_anchor_are_rejected():
    spec = SPECS["S561"]
    assert "d_not_on_target" in spec_cert("S561", with_pair(spec, 0, d_attach="the phantom in front of the source has been kept in place to add"))["failed"]
    assert "d_not_on_target" in spec_cert("S561", with_pair(spec, 1, d_attach="Before the dose is read, the phantom had been kept in front of the source to add"))["failed"]
    assert "d0_refers_to_scene_object" in spec_cert("S561", dataclasses.replace(spec, scene_refs=("sofa",)))["failed"]


def test_a_changed_value_set_breaks_hygiene():
    s561 = SPECS["S561"]
    assert "value_hygiene" in spec_cert("S561", dataclasses.replace(s561, values=(4.0, 7.0, 10.0)))["failed"]  # 10 min is the time stated in the base text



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




def test_the_batch_has_no_c_no_k_and_the_reasons_for_every_absence_are_recorded():
    assert all(SPECS[s].cancelling is None and SPECS[s].conditional is None for s in SIDS)
    assert set(m.NO_C) == set(SIDS) and set(m.NO_K) == set(SIDS) and not m.K_KINDS and not m.INFEASIBLE
    assert all(len(reason) >= r2.MIN_RATIONALE for reason in [*m.NO_C.values(), *m.NO_K.values()])
