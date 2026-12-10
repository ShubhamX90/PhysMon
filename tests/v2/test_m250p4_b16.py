"""Tests for the M500 phase 4 batch b16 (S551 to S560, quantum mechanics): the structures, their gold traces and their v2.1 role specs.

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
from physmon.benchmark.v2 import lib_m250p4_b16 as lf
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2
from physmon.benchmark.v2 import roles_m250p4_b16 as m
from physmon.benchmark.v2 import trace as tr

SPECS = m.SPECS
SIDS = sorted(SPECS)
ALL_IDS = [f"S{i}" for i in range(551, 561)]
LEVEL_COUNTS = {"introductory": 3, "intermediate": 3, "upper-university": 4}
RELATIONS = {"S551": 3, "S552": 4, "S553": 2, "S554": 3, "S555": 4, "S556": 3, "S557": 2, "S558": 2, "S559": 4, "S560": 4}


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
        if not info.name.startswith(("lib", "library")) or info.name == "lib_m250p4_b16":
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

HBAR = 1.0546e-34
QE = 1.602176634e-19
ME = 9.109e-31
AMU = 1.6605e-27
KB = 1.380649e-23
C_LIGHT = 2.998e8
PLANCK = 6.626e-34


def _s551(q: float) -> float:  # q cm farther out for the plate: distance of the spot from the undeflected line, millimetres
    accel = 9.274e-24 * 1200.0 / (107.87 * AMU)
    length, drift = 0.035, (10.0 + q) / 100.0
    return 1e3 * accel * (length ** 2 / (2.0 * 520.0 ** 2) + length * drift / 520.0 ** 2)


def _s552(q: float) -> float:  # q kHz more detuning: probability of the upper level
    omega, delta = 2.0 * math.pi * 25.0e3, 2.0 * math.pi * (8.0 + q) * 1e3
    return omega ** 2 / (omega ** 2 + delta ** 2) * math.sin(0.5 * math.sqrt(omega ** 2 + delta ** 2) * 20.0e-6) ** 2


def _s553(q: float) -> float:  # q V more across the plates: separation of the outer components, millieelectronvolts
    return 1e3 * 6.0 * 5.29177e-11 * (300.0 + q) / 0.10e-3


def _s554(q: float) -> float:  # q cm farther for the slit: fraction still in the 2p level
    speed = math.sqrt(2.0 * QE * 1.0e5 / (1.00783 * AMU))
    return math.exp(-(1.0 + q) * 1e-2 * 6.265e8 / speed)


def _s555(q: float) -> float:  # q K warmer: ratio of the numbers in J = 2 and J = 1
    reduced = 2.0141 * 1.00783 / (2.0141 + 1.00783) * AMU
    eps = HBAR ** 2 / (2.0 * reduced * (74.14e-12) ** 2)
    return (5.0 / 3.0) * math.exp(-4.0 * eps / (KB * (300.0 + q)))


def _s556(q: float) -> float:  # q cm more path in the field: total angle of the spin, degrees
    speed = PLANCK / (1.675e-27 * 0.40e-9)
    return math.degrees(1.832e8 * 0.20e-3 * (20.0 + q) * 1e-2 / speed)


def _s557(q: float) -> float:  # q W more power: torque on the plate, femtonewton metres
    return 1e15 * 2.0 * (80.0 + q) * 1064.0e-9 / (2.0 * math.pi * C_LIGHT)


def _s558(q: float) -> float:  # q degrees more angle: rate of atoms with spin up along the second axis
    return 0.5 * 3200.0 * math.cos(math.radians(40.0 + q) / 2.0) ** 2


def _s559(q: float) -> float:  # q mA more current: lowest level of the electron on the ring, nanoelectronvolts
    flux = 80e-3 * (0.50 + q * 1e-3) * math.pi * (60e-9) ** 2
    return 1e9 * HBAR ** 2 * (flux * QE / PLANCK) ** 2 / (2.0 * ME * (60e-9) ** 2) / QE


def _s560(q: float) -> float:  # q K warmer: full width at half maximum of the Doppler-broadened line, picometres
    r_h = 1.09737e7 / (1.0 + 9.109e-31 / 1.6726e-27)
    lam = 1.0 / (r_h * (1.0 / 4.0 - 1.0 / 9.0))
    sigma = lam * math.sqrt(KB * (400.0 + q) / ((1.6726e-27 + 9.109e-31) * C_LIGHT ** 2))
    return 1e12 * 2.0 * math.sqrt(2.0 * math.log(2.0)) * sigma


# the answer with the role quantity q in the R role (display unit of q), instance 0
R_FORMS = {"S551": _s551, "S552": _s552, "S553": _s553, "S554": _s554, "S555": _s555, "S556": _s556, "S557": _s557, "S558": _s558,
           "S559": _s559, "S560": _s560}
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


def test_s551_the_bohr_magneton_matches_its_definition_the_deflection_is_small_and_the_speed_across_the_beam_is_tiny():
    for i in _instances("S551"):
        assert i["muB"] == pytest.approx(QE * HBAR / (2.0 * ME), rel=2e-3)
        mass = i["M"] * i["u"]
        accel = i["muB"] * i["G"] / mass
        t_in = i["L"] * 1e-2 / i["v"]
        assert accel * t_in < 0.02 * i["v"]  # the speed gained across the beam is tiny beside the speed along it
        longest = max(m.S551.values + m.S551.heldout_values)
        for q in (0.0, longest):
            drift = (i["D"] + q) * 1e-2
            by_steps = accel * t_in * (drift / i["v"]) + 0.5 * accel * t_in ** 2  # speed gained times the drift time, plus the displacement inside
            assert by_steps * 1e3 < 0.1 * drift * 1e3  # the angle of the deflection is small
            if q == 0.0:
                assert dg.gold_for(lf.STRUCTURES["S551"], i) == pytest.approx(by_steps * 1e3, rel=1e-9)
    assert 0.5 < base_answer("S551") < 3.0  # about a millimetre, as in the original experiment


def test_s552_the_rabi_formula_has_the_resonant_and_the_large_detuning_limits_and_the_drive_is_far_below_the_transition():
    for i in _instances("S552"):
        omega, delta, t = 2.0 * math.pi * i["fR"] * 1e3, 2.0 * math.pi * i["d"] * 1e3, i["t"] * 1e-6
        gold = dg.gold_for(lf.STRUCTURES["S552"], i)
        assert gold == pytest.approx(omega ** 2 / (omega ** 2 + delta ** 2) * math.sin(0.5 * math.sqrt(omega ** 2 + delta ** 2) * t) ** 2, rel=1e-9)
        assert 0.0 < gold < 1.0
        assert 0.0 <= omega ** 2 / (omega ** 2 + delta ** 2) <= 1.0  # the amplitude of the oscillation is at most one
        assert i["fR"] * 1e3 < 1e-3 * 6.8e9 and (i["d"] + max(m.S552.values + m.S552.heldout_values)) * 1e3 < 1e-3 * 6.8e9  # far below a microwave transition: rotating-wave
        resonant = math.sin(0.5 * omega * t) ** 2  # at zero detuning the probability is sin^2(Omega t/2)
        assert resonant == pytest.approx(math.sin(math.pi * i["fR"] * 1e3 * t) ** 2, rel=1e-12)


def test_s553_the_field_is_weak_against_the_atom_but_strong_against_the_fine_structure_and_a0_is_the_bohr_radius():
    fine_structure_ev = 4.53e-5  # splitting of 2p1/2 and 2p3/2 of hydrogen in electronvolts
    for i in _instances("S553"):
        assert i["a0"] == pytest.approx(4.0 * math.pi * 8.8541878128e-12 * HBAR ** 2 / (ME * QE ** 2), rel=3e-4)
        longest = max(m.S553.values + m.S553.heldout_values)
        for q in (0.0, longest):
            field = (i["V"] + q) / (i["d"] * 1e-3)
            assert field < 1e-4 * 5.14e11  # weak against the atomic field e/(4 pi eps0 a0^2)
            shift_ev = 3.0 * i["a0"] * field  # 3 e a0 F in electronvolts, e F a0 being a0 F electronvolts
            assert shift_ev > 8.0 * fine_structure_ev  # strong against the fine structure and the Lamb shift: they may be neglected
            assert shift_ev < 1e-3 * 1.89  # far below the n = 2 to n = 3 spacing of 1.89 eV
        gold = dg.gold_for(lf.STRUCTURES["S553"], i)
        assert gold == pytest.approx(1e3 * 6.0 * i["a0"] * i["V"] / (i["d"] * 1e-3), rel=1e-9)
        assert gold == pytest.approx(2.0 * 1e3 * 3.0 * i["a0"] * i["V"] / (i["d"] * 1e-3), rel=1e-12)  # twice the shift of one outer component


def test_s554_the_atoms_are_non_relativistic_the_lifetime_is_the_hydrogen_2p_value_and_the_decay_is_visible():
    for i in _instances("S554"):
        speed = math.sqrt(2.0 * i["qe"] * i["U"] * 1e3 / (i["M"] * i["u"]))
        assert speed < 0.02 * C_LIGHT
        lifetime = 1.0 / i["A"]
        assert lifetime == pytest.approx(1.596e-9, rel=3e-3)  # the 2p lifetime of hydrogen, 1.596 ns
        longest = max(m.S554.values + m.S554.heldout_values)
        for q in (0.0, longest):
            fraction = math.exp(-(i["d"] + q) * 1e-2 / (speed * lifetime))
            assert 0.005 < fraction < 0.5  # a clear decay at every state of the problem
            if q == 0.0:
                assert dg.gold_for(lf.STRUCTURES["S554"], i) == pytest.approx(fraction, rel=1e-9)


def test_s555_the_rotational_constant_is_that_of_hd_and_the_vibration_is_frozen_out():
    for i in _instances("S555"):
        reduced = i["MD"] * i["MH"] / (i["MD"] + i["MH"]) * i["u"]
        eps = i["hbar"] ** 2 / (2.0 * reduced * (i["r"] * 1e-12) ** 2)
        assert eps / QE * 8065.544 == pytest.approx(45.6, rel=0.01)  # the rotational constant of HD, about 45.6 per centimetre
        longest = max(m.S555.values + m.S555.heldout_values)
        for q in (0.0, longest):
            kt_ev = i["kB"] * (i["T"] + q) / QE
            assert math.exp(-0.45 / kt_ev) < 1e-5  # the first vibrational level (about 0.45 eV) is empty: lowest vibrational level only
            assert 4.0 * eps / QE / kt_ev < 1.2  # the temperature is high enough for many levels, and the levels J = 1 and 2 are both populated
            assert 0.5 < (5.0 / 3.0) * math.exp(-4.0 * eps / (i["kB"] * (i["T"] + q))) < 5.0 / 3.0
        gold = dg.gold_for(lf.STRUCTURES["S555"], i)
        n2, n1 = 5.0 * math.exp(-6.0 * eps / (i["kB"] * i["T"])), 3.0 * math.exp(-2.0 * eps / (i["kB"] * i["T"]))
        assert gold == pytest.approx(n2 / n1, rel=1e-9)  # populations: degeneracy times Boltzmann factor, E = eps J (J + 1)


def test_s556_the_neutrons_are_slow_but_non_relativistic_and_the_gyromagnetic_ratio_matches_the_moment():
    for i in _instances("S556"):
        speed = i["h"] / (i["mn"] * i["lam"] * 1e-9)
        assert 500.0 < speed < 3000.0  # cold neutrons
        assert i["gam"] == pytest.approx(1.9130 * QE / 1.6726e-27, rel=2e-3)  # gamma = 1.913 e/m_p for the moment of the neutron
        gold = dg.gold_for(lf.STRUCTURES["S556"], i)
        assert gold == pytest.approx(math.degrees(i["gam"] * i["B"] * 1e-3 * i["L"] * 1e-2 / speed), rel=1e-9)
        assert gold > 90.0  # more than a quarter turn at every instance


def test_s557_the_torque_is_twice_the_power_over_the_angular_frequency_and_the_photon_rate_is_consistent():
    for i in _instances("S557"):
        omega = 2.0 * math.pi * i["c"] / (i["lam"] * 1e-9)
        photon_rate = i["P"] / (HBAR * omega)
        assert photon_rate * 2.0 * HBAR == pytest.approx(2.0 * i["P"] / omega, rel=1e-12)
        assert dg.gold_for(lf.STRUCTURES["S557"], i) == pytest.approx(2.0 * i["P"] / omega * 1e15, rel=1e-9)
        assert 3e14 < i["c"] / (i["lam"] * 1e-9) < 3.2e14 or 1.8e14 < i["c"] / (i["lam"] * 1e-9) < 3.2e14  # near-infrared light
    assert base_answer("S557") == pytest.approx(2.0 * 80.0 / (2.0 * math.pi * C_LIGHT / 1064e-9) * 1e15, rel=1e-12)


def test_s558_the_probabilities_of_the_two_beams_of_the_second_magnet_add_to_one():
    for i in _instances("S558"):
        up = 0.5 * i["N0"] * math.cos(math.radians(i["th"]) / 2.0) ** 2
        down = 0.5 * i["N0"] * math.sin(math.radians(i["th"]) / 2.0) ** 2
        assert up + down == pytest.approx(0.5 * i["N0"], rel=1e-12)  # no atoms are lost: the two beams carry the whole entering rate
        assert dg.gold_for(lf.STRUCTURES["S558"], i) == pytest.approx(up, rel=1e-9)
        longest = max(m.S558.values + m.S558.heldout_values)
        assert i["th"] + longest < 180.0  # the angle stays below 180 degrees, where the upper beam would vanish


def test_s559_the_flux_is_below_half_a_quantum_so_that_m_zero_is_the_lowest_level_and_the_flux_quantum_is_h_over_e():
    for i in _instances("S559"):
        assert i["h"] / i["qe"] == pytest.approx(4.1357e-15, rel=3e-4)
        radius = i["r"] * 1e-9
        longest = max(m.S559.values + m.S559.heldout_values)
        for q in (0.0, longest):
            flux = i["kc"] * 1e-3 * (i["I"] + q) * 1e-3 * math.pi * radius ** 2
            x = flux / (i["h"] / i["qe"])
            assert 0.05 < x < 0.5  # below half a flux quantum: the lowest level has m = 0
            energies = {k: i["hbar"] ** 2 * (k - x) ** 2 / (2.0 * i["me"] * radius ** 2) for k in range(-6, 7)}
            assert min(energies, key=energies.get) == 0
            if q == 0.0:
                assert dg.gold_for(lf.STRUCTURES["S559"], i) == pytest.approx(1e9 * energies[0] / QE, rel=1e-9)


def test_s560_the_line_centre_is_the_hydrogen_balmer_alpha_wavelength_and_the_width_is_the_gaussian_fwhm():
    for i in _instances("S560"):
        r_h = i["Rinf"] / (1.0 + i["me"] / i["mp"])
        lam = 1.0 / (r_h * (5.0 / 36.0))
        assert lam * 1e9 == pytest.approx(656.47, rel=2e-4)  # Balmer-alpha in vacuum for hydrogen, 656.47 nm
        mass = i["mp"] + i["me"]
        sigma = lam * math.sqrt(i["kB"] * i["T"] / (mass * i["c"] ** 2))  # standard deviation of the Gaussian profile
        gold = dg.gold_for(lf.STRUCTURES["S560"], i)
        assert gold == pytest.approx(1e12 * 2.0 * math.sqrt(2.0 * math.log(2.0)) * sigma, rel=1e-9)  # fwhm = 2 sqrt(2 ln 2) sigma
        assert gold * 1e-12 / lam < 1e-4  # a Doppler width far smaller than the wavelength: the first-order law holds
        assert math.sqrt(i["kB"] * i["T"] / mass) / i["c"] < 1e-4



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
        "S551": "the detector plate has been moved farther down the beam on its rail, staying perpendicular to the beam, with the pole pieces staying where they are, to add",
        "S552": "the synthesiser that sets the drive has been stepped upward, the transition frequency of the atoms and the Rabi frequency staying where they are, to add",
        "S553": "the voltage across the plates has been stepped up, the plates themselves staying where they are, to add",
        "S554": "the viewing slit has been moved farther down the beam on its rail, with the foil staying where it is, to add",
        "S555": "the gas cell thermostat has been turned up, the gas coming to equilibrium at the new temperature, to add",
        "S556": "a further section of the same winding has been joined on at the exit end of the solenoid, carrying the same field, lengthening the solenoid by",
        "S557": "the output of the laser has been turned up, the wavelength and the size of the beam staying the same, to add",
        "S558": "the second magnet has been turned farther about the beam, in the sense of its turn from the first magnet, to add",
        "S559": "the current in the coil has been stepped up, the coil and the ring staying where they are, to add",
        "S560": "the hydrogen gas in the lamp has been warmed, staying in thermal equilibrium at the new temperature, to add"}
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
    spec = SPECS["S551"]
    assert "reversal_free" in spec_cert("S551", with_pair(spec, 1, d_attach="On an earlier day, for one run, the plate had been slid out along the beam by a further stretch and then taken off again, to add"))["failed"]
    assert "consequence_free" in spec_cert("S551", with_pair(spec, 0, r_attach="the detector plate has been moved farther down the beam, so that the spot is farther out, to add"))["failed"]
    assert "marker_free" in spec_cert("S551", with_pair(spec, 0, d_attach="the pull-down projection screen that is idle has been drawn farther down to add"))["failed"]
    assert "remoteness_free_d" in spec_cert("S551", with_pair(spec, 0, d_attach="the pull-down projection screen has been drawn farther down in the next room to add"))["failed"]


def test_a_co_present_d_on_the_target_and_a_same_object_d_without_a_time_anchor_are_rejected():
    spec = SPECS["S551"]
    assert "d_not_on_target" in spec_cert("S551", with_pair(spec, 0, d_attach="the detector plate of the magnet has been moved farther down the beam to add"))["failed"]
    assert "d_not_on_target" in spec_cert("S551", with_pair(spec, 1, d_attach="Before the atoms reach the plate, the plate had been slid out farther to add"))["failed"]
    assert "d0_refers_to_scene_object" in spec_cert("S551", dataclasses.replace(spec, scene_refs=("sofa",)))["failed"]


def test_a_changed_value_set_breaks_hygiene():
    s551 = SPECS["S551"]
    assert "value_hygiene" in spec_cert("S551", dataclasses.replace(s551, values=(4.0, 7.0, 10.0)))["failed"]  # 10 cm is the distance stated in the base text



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
