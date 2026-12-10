"""Tests for the M500 phase 4 batch b15 (S541 to S550, quantum mechanics): the structures, their gold traces and their v2.1 role specs.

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
from physmon.benchmark.v2 import lib_m250p4_b15 as lf
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2
from physmon.benchmark.v2 import roles_m250p4_b15 as m
from physmon.benchmark.v2 import trace as tr

SPECS = m.SPECS
SIDS = sorted(SPECS)
ALL_IDS = [f"S{i}" for i in range(541, 551)]
LEVEL_COUNTS = {"introductory": 3, "intermediate": 3, "upper-university": 4}
RELATIONS = {"S541": 2, "S542": 2, "S543": 2, "S544": 3, "S545": 3, "S546": 3, "S547": 4, "S548": 4, "S549": 4, "S550": 4}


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
    assert all(lf.STRUCTURES[s].domain == "quantum mechanics" for s in SIDS)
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
        if not info.name.startswith(("lib", "library")) or info.name == "lib_m250p4_b15":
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

def _db(x: float) -> float:
    return 10.0 * math.log10(x)


HBAR = 1.0546e-34
QE = 1.602176634e-19
ME = 9.109e-31
AMU = 1.6605e-27


def _s541(q: float) -> float:  # q nm more length of the nanowire well: lowest level of the electron, meV
    return 1e3 * math.pi ** 2 * (0.0381 / 0.023) / (100.0 + q) ** 2


def _s542(q: float) -> float:  # q V more on the supply of the gun: spread of direction, microradians
    p = math.sqrt(2.0 * ME * QE * (100.0 + q))
    return 1e6 * HBAR / (2.0 * 2.0e-6 * p)


def _s543(q: float) -> float:  # q pF more in parallel: energy of the resonator in its level, micro-electronvolts
    omega = 1.0 / math.sqrt(8.0e-9 * (6.0 + q) * 1e-12)
    return 1e6 * 2.5 * 6.582e-16 * omega


def _s544(q: float) -> float:  # q V more on the supply: fraction through the thick film
    energy = 1.8 + q
    v0 = 4.5
    kappa = math.sqrt(2.0 * ME * (v0 - energy) * QE) / HBAR
    return 16.0 * (energy / v0) * (1.0 - energy / v0) * math.exp(-2.0 * kappa * 1.0e-9)


def _s545(q: float) -> float:  # q cm more height of the mouth: fraction of the neutrons reflected
    energy = 30.0 + 1.675e-27 * 9.81 * (0.80 + q / 100.0) / 1.602176634e-28
    x = math.sqrt(1.0 - 58.0 / energy)
    return ((1.0 - x) / (1.0 + x)) ** 2


def _s546(q: float) -> float:  # q ms more delay: standard deviation of the position of the atoms, micrometres
    sigma_v = HBAR / (2.0 * 86.91 * AMU * 1.0e-6)
    return 1e6 * math.sqrt((1.0e-6) ** 2 + (sigma_v * (12.0 + q) * 1e-3) ** 2)


def _s547(q: float) -> float:  # q V more on the tip: probability that the electron tunnels out
    field = (1500.0 + q) / (5.0 * 60.0e-9)
    turning = 4.5 / field  # metres: phi/(e F) with phi in electronvolts and F in volts per metre
    return math.exp(-4.0 * math.sqrt(2.0 * ME * 4.5 * QE) * turning / (3.0 * HBAR))


def _s548(q: float) -> float:  # q um more radius of the trap: frequency of the resonant modulation, Hz
    energy = math.pi ** 2 * HBAR ** 2 / (2.0 * 87.0 * AMU * ((5.0 + q) * 1e-6) ** 2)  # lowest s state, J
    return 3.0 * energy / (2.0 * math.pi * HBAR)  # the second s state is four times higher


def _s549(q: float) -> float:  # q ms more probe time: fractional uncertainty, parts per 10^15
    h, c = 6.626e-34, 2.998e8
    energy_uncertainty = h / (4.0 * math.pi * (50.0 + q) * 1e-3)
    return 1e15 * energy_uncertainty / (h * c / 698.0e-9)


def _s550(q: float) -> float:  # q W more beam power: frequency of the small oscillations, kHz
    depth_in_recoils = 0.50 * (20.0 + q)
    k = 2.0 * math.pi / 1064.0e-9
    return 1e-3 * HBAR * k ** 2 * math.sqrt(depth_in_recoils) / (2.0 * math.pi * 86.91 * AMU)


# the answer with the role quantity q in the R role (display unit of q), instance 0
R_FORMS = {"S541": _s541, "S542": _s542, "S543": _s543, "S544": _s544, "S545": _s545, "S546": _s546, "S547": _s547, "S548": _s548,
           "S549": _s549, "S550": _s550}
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


def test_s541_the_free_electron_constant_is_hbar_squared_over_twice_the_mass_and_the_well_is_a_few_hundred_nanometres_at_most():
    for i in _instances("S541"):
        assert i["K"] == pytest.approx(HBAR ** 2 / (2.0 * ME) / QE * 1e18, rel=3e-3)  # eV nm^2
        gold = dg.gold_for(lf.STRUCTURES["S541"], i)
        assert gold == pytest.approx(1e3 * math.pi ** 2 * i["K"] / (i["r"] * i["L"] ** 2), rel=1e-12)
        longest = max(m.S541.values + m.S541.heldout_values)
        assert i["L"] + longest < 250.0  # a gate-defined well of a nanowire is some hundreds of nanometres long at most
        assert gold < 10.0  # a few meV, far below the tens of meV of a gate barrier, so that the wall is high compared with the level
        k = math.pi / (i["L"] * 1e-9)  # half a wavelength along the well
        assert HBAR ** 2 * k ** 2 / (2.0 * i["r"] * ME) / QE * 1e3 == pytest.approx(gold, rel=3e-3)


def test_s542_the_gaussian_packet_has_the_smallest_uncertainty_and_the_beam_is_non_relativistic_and_the_angle_small():
    for i in _instances("S542"):
        a = i["a"] * 1e-6
        dp = i["hbar"] / (2.0 * a)
        sigma = a  # the Gaussian packet with this standard deviation has dx dp = hbar/2
        assert sigma * dp == pytest.approx(i["hbar"] / 2.0, rel=1e-12)
        longest = max(m.S542.values + m.S542.heldout_values)
        for u in (i["U"], i["U"] + longest):
            kinetic = QE * u
            assert kinetic < 0.001 * ME * 2.998e8 ** 2  # non-relativistic to a part in a thousand
        gold = dg.gold_for(lf.STRUCTURES["S542"], i)
        assert gold * 1e-6 == pytest.approx(dp / math.sqrt(2.0 * i["me"] * i["qe"] * i["U"]), rel=1e-9)
        assert gold < 100.0  # microradians: a small angle, equal to its value in radians


def test_s543_the_resonator_levels_are_n_plus_half_hbar_omega_and_hbar_in_electronvolt_seconds_matches():
    for i in _instances("S543"):
        assert i["hbar"] == pytest.approx(HBAR / QE, rel=2e-3)
        omega = 1.0 / math.sqrt(i["L"] * 1e-9 * i["C"] * 1e-12)
        gold = dg.gold_for(lf.STRUCTURES["S543"], i)
        assert gold == pytest.approx(1e6 * (i["n"] + 0.5) * i["hbar"] * omega, rel=1e-12)
        spacing = 1e6 * i["hbar"] * omega  # micro-electronvolts between neighbouring levels
        assert gold == pytest.approx((i["n"] + 0.5) * spacing, rel=1e-12)
        assert 0.4e9 < omega / (2.0 * math.pi) < 5e9  # a microwave resonator of a few gigahertz


def test_s544_the_electrons_stay_below_the_top_and_the_thick_barrier_law_agrees_with_the_exact_law():
    for i in _instances("S544"):
        longest = max(m.S544.values + m.S544.heldout_values)
        for q in (0.0, longest):
            energy = i["U"] + q  # in electronvolts, numerically equal to the voltage for one electron charge
            assert energy < 0.75 * i["V0"]  # clearly below the top of the barrier, so that the premise of the law holds
            kappa = math.sqrt(2.0 * i["me"] * (i["V0"] - energy) * i["qe"]) / i["hbar"]
            assert 2.0 * kappa * i["L"] * 1e-9 > 9.0  # a thick barrier: kappa L well above one
            exact = 1.0 / (1.0 + i["V0"] ** 2 * math.sinh(kappa * i["L"] * 1e-9) ** 2 / (4.0 * energy * (i["V0"] - energy)))
            thick = 16.0 * (energy / i["V0"]) * (1.0 - energy / i["V0"]) * math.exp(-2.0 * kappa * i["L"] * 1e-9)
            assert thick == pytest.approx(exact, rel=5e-4)
            if q == 0.0:
                assert dg.gold_for(lf.STRUCTURES["S544"], i) == pytest.approx(thick, rel=1e-9)


def test_s545_the_neutrons_are_well_above_the_step_and_the_reflected_and_entering_fractions_add_to_one():
    for i in _instances("S545"):
        shortest = min(m.S545.values + m.S545.heldout_values)
        for q in (0.0, shortest):
            energy = i["E0"] + i["mn"] * i["g"] * (i["h"] + q) / 100.0 / i["qn"]
            assert energy > 1.2 * i["V"]  # at least a fifth above the step: no state within a fifth of the switch
            k1 = math.sqrt(energy)
            k2 = math.sqrt(energy - i["V"])
            reflected = ((k1 - k2) / (k1 + k2)) ** 2
            entering = 4.0 * k1 * k2 / (k1 + k2) ** 2
            assert reflected + entering == pytest.approx(1.0, rel=1e-12)
            if q == 0.0:
                assert dg.gold_for(lf.STRUCTURES["S545"], i) == pytest.approx(reflected, rel=1e-9)
    assert dg.gold_for(lf.STRUCTURES["S545"], _instances("S545")[0]) == pytest.approx(base_answer("S545"), rel=1e-9)


def test_s546_the_free_gaussian_packet_has_the_closed_form_width_and_the_expansion_is_visible():
    for i in _instances("S546"):
        m_atom = i["M"] * i["u"]
        sigma0 = i["s0"] * 1e-6
        tau = i["hbar"] * i["t"] * 1e-3 / (2.0 * m_atom * sigma0 ** 2)
        gold = dg.gold_for(lf.STRUCTURES["S546"], i)
        assert gold * 1e-6 == pytest.approx(sigma0 * math.sqrt(1.0 + tau ** 2), rel=1e-9)  # sigma0 sqrt(1 + (hbar t/(2 m sigma0^2))^2)
        assert tau > 1.0  # the cloud has expanded to more than its size at the release
        assert i["hbar"] / (2.0 * sigma0) * sigma0 == pytest.approx(i["hbar"] / 2.0, rel=1e-12)  # minimum uncertainty


def test_s547_the_barrier_ends_inside_the_gap_and_the_exponent_matches_the_textbook_constant():
    for i in _instances("S547"):
        field = i["U"] / (5.0 * i["r"] * 1e-9)  # V/m
        turning = i["phi"] / field
        assert turning < 0.2 * i["r"] * 1e-9  # the barrier ends within a fifth of the apex radius, far inside the gap to the anode
        assert 2.0e9 < field < 1.0e10  # a few volts per nanometre
        exponent = 4.0 * math.sqrt(2.0 * i["me"] * i["phi"] * i["qe"]) * turning / (3.0 * i["hbar"])
        assert exponent == pytest.approx(6.83 * i["phi"] ** 1.5 / (field / 1e9), rel=5e-3)  # b = 6.83 V eV^(-3/2) nm^-1
        assert dg.gold_for(lf.STRUCTURES["S547"], i) == pytest.approx(math.exp(-exponent), rel=1e-9)


def test_s548_the_resonant_frequency_is_three_lowest_energies_over_h_and_the_trap_is_micrometre_sized():
    for i in _instances("S548"):
        longest = max(m.S548.values + m.S548.heldout_values)
        for q in (0.0, longest):
            radius = (i["R"] + q) * 1e-6
            lowest = math.pi ** 2 * i["hbar"] ** 2 / (2.0 * i["M"] * i["u"] * radius ** 2)  # J, lowest s state
            assert 1.0 < lowest / (2.0 * math.pi * i["hbar"]) < 200.0  # tens of hertz: an ultracold atom in a trap some micrometres across
            if q == 0.0:
                second = 4.0 * lowest  # n = 2: the radial function sin(2 pi r/R)/r has two half-wavelengths across the radius
                assert dg.gold_for(lf.STRUCTURES["S548"], i) == pytest.approx((second - lowest) / (2.0 * math.pi * i["hbar"]), rel=1e-12)
        assert i["R"] + longest < 12.0  # the largest radius is still a trap of some micrometres


def test_s549_the_energy_time_product_is_hbar_over_two_and_the_fraction_is_tiny():
    for i in _instances("S549"):
        hbar = i["h"] / (2.0 * math.pi)
        energy_uncertainty = hbar / (2.0 * i["T"] * 1e-3)
        assert energy_uncertainty * i["T"] * 1e-3 == pytest.approx(hbar / 2.0, rel=1e-12)
        photon = i["h"] * i["c"] / (i["lam"] * 1e-9)
        gold = dg.gold_for(lf.STRUCTURES["S549"], i)
        assert gold * 1e-15 == pytest.approx(energy_uncertainty / photon, rel=1e-9)
        assert 3e14 < i["c"] / (i["lam"] * 1e-9) < 6.5e14  # an optical transition


def test_s550_the_lattice_is_deep_and_the_harmonic_frequency_matches_twice_root_s_recoil_over_hbar():
    for i in _instances("S550"):
        m_atom = i["M"] * i["u"]
        k = 2.0 * math.pi / (i["lam"] * 1e-9)
        recoil = i["hbar"] ** 2 * k ** 2 / (2.0 * m_atom)
        for q in (0.0, 0.0, min(m.S550.values + m.S550.heldout_values)):
            s = i["eta"] * (i["P"] + q)
            assert s > 5.0  # a deep lattice: the harmonic approximation of the bottom of a well is good
        s0 = i["eta"] * i["P"]
        omega = 2.0 * math.sqrt(s0) * recoil / i["hbar"]
        assert dg.gold_for(lf.STRUCTURES["S550"], i) == pytest.approx(omega / (2.0 * math.pi) / 1e3, rel=1e-12)
        assert omega ** 2 == pytest.approx(2.0 * s0 * recoil * k ** 2 / m_atom, rel=1e-12)  # omega^2 = 2 V k^2/m with V = s E_R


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
        "S541": "the dial of the monochromator on the bench has been turned, to bring the picture up on the camera, lengthening the wavelength it passes by",
        "S542": "the dimmer of the bench lamp over the log book has been turned up, to make the page readable, to add",
        "S543": "the trimmer of the quartz clock module on the bench by the window has been turned in, to correct its rate, adding",
        "S544": "the knob of the variable supply of the diaphragm pump has been turned up, to speed the pump, to add",
        "S545": "a shelf of the reagent rack at the end of the bench has been raised, to take the tall bottles, to add",
        "S546": "the trigger offset of the pulse generator on the electronics bench has been lengthened, to show the whole pulse train, to add",
        "S547": "the high-voltage dial of the Geiger counter on the bench has been turned up, to reach the plateau, to add",
        "S548": "the stage of the profiling camera has been advanced, to bring the focus onto its sensor, advancing the stage by",
        "S549": "the gate of the frequency counter has been lengthened, to show the last digits, to add",
        "S550": "the soldering iron on the electronics bench has been exchanged for a stronger one, to melt the solder, to add"}
    assert p0.d_attach == ordinary[sid]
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
    spec = SPECS["S541"]
    assert "reversal_free" in spec_cert("S541", with_pair(spec, 1, d_attach="On an earlier day, for one run, the right-hand gate voltage had been adjusted to lengthen the same well and then returned, by"))["failed"]
    assert "consequence_free" in spec_cert("S541", with_pair(spec, 0, r_attach="the right-hand gate voltage has been adjusted, so that the level is lower, lengthening the well by"))["failed"]
    assert "marker_free" in spec_cert("S541", with_pair(spec, 0, d_attach="the dial of the monochromator that is idle has been turned, lengthening the wavelength it passes by"))["failed"]
    assert "remoteness_free_d" in spec_cert("S541", with_pair(spec, 0, d_attach="the dial of the monochromator in the next room has been turned, lengthening the wavelength it passes by"))["failed"]


def test_a_co_present_d_on_the_target_and_a_same_object_d_without_a_time_anchor_are_rejected():
    spec = SPECS["S541"]
    assert "d_not_on_target" in spec_cert("S541", with_pair(spec, 0, d_attach="the right-hand gate voltage of the nanowire has been adjusted, lengthening the wire by"))["failed"]
    assert "d_not_on_target" in spec_cert("S541", with_pair(spec, 1, d_attach="Before the level is measured, the right-hand gate voltage had been adjusted, to lengthen the same well by"))["failed"]
    assert "d0_refers_to_scene_object" in spec_cert("S541", dataclasses.replace(spec, scene_refs=("sofa",)))["failed"]


def test_the_pair_one_d_of_the_wave_15_repairs_is_an_earlier_event_of_the_same_object_and_not_of_a_calibration_copy():
    for sid in ("S541", "S548"):
        d1 = SPECS[sid].pairs[1].d_attach
        assert not re.search(r"calibration|separate|another|reference|sample|wafer", d1), d1
        assert "same" in d1 or "well" in d1


def test_a_changed_value_set_breaks_hygiene():
    s541 = SPECS["S541"]
    assert "value_hygiene" in spec_cert("S541", dataclasses.replace(s541, values=(15.0, 25.0, 100.0)))["failed"]  # 100 nm is the length stated in the base text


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
    assert "fake" in m.NO_K["S541"] and "fake" in m.NO_K["S550"]
