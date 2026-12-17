"""Tests for the M500 phase 4 batch b24 (S631 to S640, special relativity: length contraction, time dilation, the relativistic Doppler effect, energy and momentum, collisions): the structures, their gold traces and their v2.1 role specs.

(a) every structure passes the existing certifier and has a valid gold plan whose rendered trace ends at the graph's gold; (b) every base gold
and every R gold (study and held-out) equals an independent closed form written in this file, not through the graph; (c) the physical laws behind the golds (independent checks of the laws, the conservation laws, the limits and the geometry of every instance); (d) the v2.1 wording,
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
from physmon.benchmark.v2 import lib_m250p4_b24 as lf
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2
from physmon.benchmark.v2 import roles_m250p4_b24 as m
from physmon.benchmark.v2 import trace as tr

SPECS = m.SPECS
SIDS = sorted(SPECS)
ALL_IDS = [f"S{i}" for i in range(631, 641)]
LEVEL_COUNTS = {"introductory": 3, "intermediate": 3, "upper-university": 4}
RELATIONS = {"S631": 2, "S632": 3, "S633": 2, "S634": 3, "S635": 4, "S636": 6, "S637": 6, "S638": 4, "S639": 3, "S640": 2}
C_SIDS, K_SIDS = [], []
C_LIGHT, E_CH, M_E, M_PI, M_MU, M_P = 2.998e8, 1.602e-19, 9.109e-31, 2.488e-28, 1.884e-28, 1.673e-27
REL = {sid: 1e-9 for sid in ALL_IDS}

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
    assert all(lf.STRUCTURES[s].domain == "special relativity" for s in SIDS)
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
        if not info.name.startswith(("lib", "library")) or info.name == "lib_m250p4_b24":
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


def _s631(q: float) -> float:  # q m farther downstream scanner: distance in the frame of the electrons, metres
    gamma = 1.0 + E_CH * 300.0e3 / (M_E * C_LIGHT ** 2)
    return (2.40 + q) / gamma


def _s632(q: float) -> float:  # q A more coil current: laboratory lifetime, nanoseconds
    xi = E_CH * 0.0300 * (45.0 + q) * 1.20 / (M_PI * C_LIGHT)
    return 26.0 * math.sqrt(1.0 + xi * xi)


def _s633(q: float) -> float:  # q nm longer laser wavelength: wavelength in the frame of the ions, nanometres
    beta = 90000.0 / 2.998e5
    return (600.0 + q) * math.sqrt((1.0 - beta) / (1.0 + beta))


def _s634(q: float) -> float:  # q kV more potential difference: wavelength of the forward radiation, millimetres
    gamma = 1.0 + E_CH * (500.0 + q) * 1e3 / (M_E * C_LIGHT ** 2)
    beta = math.sqrt(1.0 - 1.0 / gamma ** 2)
    return 10.0 * 3.00 * (1.0 / beta - 1.0)


def _s635(q: float) -> float:  # q A more beam current: force on the dump, millinewtons
    kinetic = E_CH * 400.0e3
    momentum = math.sqrt(kinetic * kinetic + 2.0 * kinetic * M_E * C_LIGHT ** 2) / C_LIGHT
    return 1e3 * (1.50 + q) / E_CH * momentum


def _s636(q: float) -> float:  # q A more winding current: revolutions in one laboratory lifetime
    field = 0.0500 * (29.0 + q)
    xi = E_CH * field * 7.11 / (M_MU * C_LIGHT)
    gamma = math.sqrt(1.0 + xi * xi)
    beta = xi / gamma
    return gamma * 2.197e-6 / (2.0 * math.pi * 7.11 / (beta * C_LIGHT))


def _s637(q: float) -> float:  # q cm farther plane: share of the particles X that decay before it
    e1, e2, mc2 = 8.00, 3.50, 0.511e-3
    p_total = math.sqrt(e1 ** 2 - mc2 ** 2) - math.sqrt(e2 ** 2 - mc2 ** 2)
    beta = p_total / (e1 + e2)
    length = beta / math.sqrt(1.0 - beta * beta) * C_LIGHT * 180e-12
    return 1.0 - math.exp(-(2.00 + q) * 1e-2 / length)


def _s638(q: float) -> float:  # q degrees more arm angle: wavelength at the detector, nanometres
    gamma = 1.0 + E_CH * 11.0e6 / (M_P * C_LIGHT ** 2)
    beta = math.sqrt(1.0 - 1.0 / gamma ** 2)
    return 121.57 * gamma * (1.0 - beta * math.cos(math.radians(60.0 + q)))


def _s639(q: float) -> float:  # q cm farther screen: distance between the two spots, centimetres
    gamma = 1.0 + E_CH * 1.80e6 / (M_E * C_LIGHT ** 2)
    return 2.0 * (30.0 + q) * math.sqrt(2.0 / (gamma + 1.0))


def _s640(q: float) -> float:  # q m more tube: time on the clock of a muon, nanoseconds
    beta = 285000.0 / 2.998e5
    return 1e9 * (12.0 + q) / (285000.0e3) * math.sqrt(1.0 - beta * beta)


# the answer with the role quantity q in the R role (display unit of q), instance 0
R_FORMS = {"S631": _s631, "S632": _s632, "S633": _s633, "S634": _s634, "S635": _s635, "S636": _s636, "S637": _s637, "S638": _s638, "S639": _s639, "S640": _s640}
BASE_GOLD = {sid: R_FORMS[sid](0.0) for sid in SIDS}

BASE_GOLD = {sid: R_FORMS[sid](0.0) for sid in SIDS}


def base_answer(sid: str) -> float:
    return BASE_GOLD[sid]


@pytest.mark.parametrize("sid", SIDS)
def test_the_independent_closed_form_reproduces_the_graph_gold_of_instance_zero(sid):
    structure = lf.STRUCTURES[sid]
    for instance in structure.instances:
        assert math.isfinite(dg.gold_for(structure, dict(instance)))
    assert dg.gold_for(structure, dict(structure.instances[0])) == pytest.approx(base_answer(sid), rel=REL[sid])


@pytest.mark.parametrize("sid", SIDS)
def test_every_r_gold_at_every_value_equals_the_closed_form_and_every_other_gold_the_base(sid, cells):
    spec, form = SPECS[sid], R_FORMS[sid]
    seen_r = set()
    for cell in cells[sid]:
        if cell.stratum == "R":
            assert cell.gold_value == pytest.approx(form(cell.value), rel=REL[sid]), cell.cell_id
            seen_r.add(cell.value)
        else:
            assert cell.stratum in ("none", "N", "D", "C", "K"), cell.cell_id
            assert cell.gold_value == pytest.approx(base_answer(sid), rel=REL[sid]), cell.cell_id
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
    assert [s for s in SIDS if SPECS[s].cancelling is not None] == C_SIDS == []
    assert [s for s in SIDS if SPECS[s].conditional is not None] == K_SIDS == []
    assert set(m.NO_C) == set(SIDS) == set(m.NO_K) and not m.K_KINDS and not m.INFEASIBLE


# --- (c) the physical laws behind the golds ---------------------------------------------------------------------------------------------------

def _instances(sid: str) -> list[dict]:
    return [dict(i) for i in lf.STRUCTURES[sid].instances]


def _all_values(spec) -> tuple[float, ...]:
    return (0.0, *spec.values, *spec.heldout_values)


def _beta_from_kinetic(kinetic: float, rest_energy: float) -> float:
    """The speed in units of c from the kinetic energy, by the momentum: beta = p c/(T + m c^2), (p c)^2 = T^2 + 2 T m c^2."""
    return math.sqrt(kinetic * kinetic + 2.0 * kinetic * rest_energy) / (kinetic + rest_energy)


def test_s631_the_contracted_distance_two_routes_and_a_clearly_relativistic_beam():
    for i in _instances("S631"):
        kinetic, rest = i["e"] * i["U"] * 1e3, i["me"] * i["c"] ** 2
        gamma = 1.0 + kinetic / rest
        beta = _beta_from_kinetic(kinetic, rest)
        assert gamma == pytest.approx(1.0 / math.sqrt(1.0 - beta * beta), rel=1e-12)
        assert gamma > 1.4  # the contraction is more than a quarter of the distance: not a small correction
        for q in _all_values(m.S631):
            length = i["d"] + q
            assert length * math.sqrt(1.0 - beta * beta) == pytest.approx(length / gamma, rel=1e-12)
            assert length / gamma < 0.75 * length


def test_s632_the_pion_momentum_range_and_the_total_energy_route():
    for i in _instances("S632"):
        for q in _all_values(m.S632):
            p = i["e"] * i["kap"] * (i["I"] + q) * i["rho"]
            energy = math.sqrt((p * i["c"]) ** 2 + (i["mpi"] * i["c"] ** 2) ** 2)
            gamma = energy / (i["mpi"] * i["c"] ** 2)
            p_mev = p * i["c"] / 1.602176634e-13
            assert 300.0 < p_mev < 800.0  # a pion beam of a few hundred MeV/c
            assert 2.5 < gamma < 7.0
            if q == 0.0:
                assert gamma * i["tau0"] == pytest.approx(dg.gold_for(lf.STRUCTURES["S632"], i), rel=1e-9)
            # the velocity of the pions follows from p = gamma m v: it is below c at every value of the problem
            speed = p / (gamma * i["mpi"])
            assert speed < i["c"] and speed / i["c"] == pytest.approx(math.sqrt(1.0 - 1.0 / gamma ** 2), rel=1e-10)


def test_s633_the_wave_four_vector_and_the_head_on_doppler_factor():
    for i in _instances("S633"):
        c, v = i["c"] * 1e3, i["v"] * 1e3
        beta = v / c
        assert 0.2 < beta < 0.45  # clearly relativistic: the second-order term is several per cent of the first
        for q in _all_values(m.S633):
            lam = (i["lam"] + q) * 1e-9
            # both routes: the Lorentz transformation of (omega, k) and the closed Doppler factor
            omega = 2.0 * math.pi * c / lam
            gamma = 1.0 / math.sqrt(1.0 - beta * beta)
            omega_ion = gamma * (omega + v * omega / c)
            assert 2.0 * math.pi * c / omega_ion * 1e9 == pytest.approx((i["lam"] + q) * math.sqrt((1.0 - beta) / (1.0 + beta)), rel=1e-12)
        # the first-order Doppler formula, lambda (1 - beta), would be off by more than one per cent
        exact = i["lam"] * math.sqrt((1.0 - beta) / (1.0 + beta))
        assert abs(i["lam"] * (1.0 - beta) - exact) > 0.01 * exact


def test_s634_the_crest_spacing_equals_the_rest_frame_route_and_the_forward_limit():
    for i in _instances("S634"):
        rest = i["me"] * i["c"] ** 2
        for q in _all_values(m.S634):
            total = i["e"] * (i["U"] + q) * 1e3 + rest
            gamma = total / rest
            beta = math.sqrt(1.0 - 1.0 / gamma ** 2)
            lu = i["lu"] * 1e-2
            lam = lu * (1.0 - beta) / beta
            # the route through the frame of the electron: the field of the undulator has the wavelength lu/gamma there and moves at beta c, so the electron
            # meets its crests at the wavelength lu/(beta gamma) of oscillation; the forward Doppler shift multiplies a wavelength by gamma (1 - beta)
            assert lu / (beta * gamma) * gamma * (1.0 - beta) == pytest.approx(lam, rel=1e-12)
            assert beta < 0.95  # a modest speed: the two-gamma-squared limit lu/(2 gamma^2) is off by tens of per cent
            assert abs(lu / (2.0 * gamma ** 2) - lam) > 0.1 * lam
            assert 1e-3 < lam < 1e-2  # millimetre waves
            if q == 0.0:
                assert 1e3 * lam == pytest.approx(dg.gold_for(lf.STRUCTURES["S634"], i), rel=1e-9)


def test_s635_the_momentum_flux_two_routes_and_the_beam_power():
    for i in _instances("S635"):
        rest = i["me"] * i["c"] ** 2
        for q in _all_values(m.S635):
            current = i["I"] + q
            total = i["e"] * i["U"] * 1e3 + rest
            p_energy = math.sqrt(total * total - rest * rest) / i["c"]
            kinetic = i["e"] * i["U"] * 1e3
            assert p_energy == pytest.approx(math.sqrt(kinetic * kinetic + 2.0 * kinetic * rest) / i["c"], rel=1e-12)
            force = current / i["e"] * p_energy
            power = current * i["U"] * 1e3
            assert force * i["c"] > power  # the momentum flux times c exceeds the kinetic power: (p c)/T > 1 for every voltage
            assert force * i["c"] / power < 3.0
            if q == 0.0:
                assert 1e3 * force == pytest.approx(dg.gold_for(lf.STRUCTURES["S635"], i), rel=1e-9)
            # classical momentum m v for the same speed would be off by the Lorentz factor
            beta = p_energy * i["c"] / total
            assert abs(i["me"] * beta * i["c"] - p_energy) > 0.2 * p_energy


def test_s636_the_orbit_equations_and_the_radius_dropping_out_of_the_count():
    for i in _instances("S636"):
        for q in _all_values(m.S636):
            field = i["kap"] * (i["I"] + q)
            counts = []
            for radius in (i["R"], 0.5 * i["R"], 1.7 * i["R"]):
                p = i["e"] * field * radius
                gamma = math.sqrt(1.0 + (p / (i["mmu"] * i["c"])) ** 2)
                omega = i["e"] * field / (gamma * i["mmu"])  # the exact angular frequency of the orbit, e B/(gamma m)
                beta = omega * radius / i["c"]
                assert beta == pytest.approx(math.sqrt(1.0 - 1.0 / gamma ** 2), rel=1e-12)  # the orbit speed is the speed of the muon
                counts.append(gamma * i["tau0"] * 1e-6 * omega / (2.0 * math.pi))
            assert max(counts) == pytest.approx(min(counts), rel=1e-12)
            assert counts[0] == pytest.approx(i["e"] * field * i["tau0"] * 1e-6 / (2.0 * math.pi * i["mmu"]), rel=1e-12)
            assert 15.0 < math.sqrt(1.0 + (i["e"] * field * i["R"] / (i["mmu"] * i["c"])) ** 2) < 50.0  # a strongly relativistic muon
            if q == 0.0:
                assert counts[0] == pytest.approx(dg.gold_for(lf.STRUCTURES["S636"], i), rel=1e-9)


def test_s637_the_invariant_energy_the_boost_and_the_exponential_share():
    for i in _instances("S637"):
        mc2 = i["mc2"] * 1e-3
        p1, p2 = math.sqrt(i["E1"] ** 2 - mc2 ** 2), math.sqrt(i["E2"] ** 2 - mc2 ** 2)
        total_energy, total_momentum = i["E1"] + i["E2"], p1 - p2
        invariant = math.sqrt(total_energy ** 2 - total_momentum ** 2)
        assert 9.0 < invariant < 12.0  # the energy of a B factory
        beta = total_momentum / total_energy
        gamma = 1.0 / math.sqrt(1.0 - beta * beta)
        assert gamma * beta == pytest.approx(total_momentum / invariant, rel=1e-12)  # beta gamma = P c/W
        # boosting the pair to the frame with velocity beta c leaves the total momentum zero and the energy W
        e1_cm = gamma * (i["E1"] - beta * p1)
        e2_cm = gamma * (i["E2"] + beta * p2)
        assert e1_cm + e2_cm == pytest.approx(invariant, rel=1e-12)
        assert gamma * (p1 - p2 - beta * (i["E1"] + i["E2"])) == pytest.approx(0.0, abs=1e-9)
        length = gamma * beta * i["c"] * i["tau"] * 1e-12
        assert 0.005 < length < 0.05
        gold = dg.gold_for(lf.STRUCTURES["S637"], i)
        for q in _all_values(m.S637):
            share = 1.0 - math.exp(-(i["D"] + q) * 1e-2 / length)
            assert 0.2 < share < 0.995
            if q == 0.0:
                assert share == pytest.approx(gold, rel=1e-9)


def test_s638_the_aberration_route_and_the_transverse_limit():
    for i in _instances("S638"):
        rest = i["mp"] * i["c"] ** 2
        gamma = 1.0 + i["e"] * i["U"] * 1e6 / rest
        beta = math.sqrt(1.0 - 1.0 / gamma ** 2)
        assert 0.1 < beta < 0.3
        for q in _all_values(m.S638):
            theta = math.radians(i["th"] + q)
            cos_rest = (math.cos(theta) - beta) / (1.0 - beta * math.cos(theta))  # aberration of the direction of the photon
            assert -1.0 < cos_rest < 1.0
            assert i["lam0"] / (gamma * (1.0 + beta * cos_rest)) == pytest.approx(i["lam0"] * gamma * (1.0 - beta * math.cos(theta)), rel=1e-12)
        # at ninety degrees in the laboratory the factor is gamma: the transverse Doppler shift
        assert gamma * (1.0 - beta * math.cos(math.radians(90.0))) == pytest.approx(gamma, rel=1e-15)
        assert gamma * (1.0 - beta * math.cos(math.radians(60.0))) < 1.0 < gamma  # a blue shift at sixty degrees, a red shift at ninety


def test_s639_energy_and_momentum_are_conserved_and_the_slow_limit_is_a_right_angle():
    for i in _instances("S639"):
        rest = i["me"] * i["c"] ** 2
        total = i["e"] * i["U"] * 1e6 + rest
        gamma = total / rest
        p = math.sqrt(total * total - rest * rest)
        theta = math.atan(math.sqrt(2.0 / (gamma + 1.0)))
        out = (total + rest) / 2.0
        p_out = math.sqrt(out * out - rest * rest)
        assert 2.0 * p_out * math.cos(theta) == pytest.approx(p, rel=1e-12)  # momentum along the beam
        assert 2.0 * out == pytest.approx(total + rest, rel=1e-15)  # energy: the second electron started at rest
        assert p_out * math.sin(theta) - p_out * math.sin(theta) == 0.0  # momentum across the beam cancels
        assert math.degrees(2.0 * theta) < 70.0  # far below the classical ninety degrees
        for q in _all_values(m.S639):
            assert 2.0 * (i["L"] + q) * math.tan(theta) > 0.0
        slow = 1.0 + 1e-6  # nearly at rest: the classical right angle between the outgoing electrons
        assert math.degrees(2.0 * math.atan(math.sqrt(2.0 / (slow + 1.0)))) == pytest.approx(90.0, abs=1e-3)


def test_s640_the_proper_time_is_the_invariant_interval_of_the_passage():
    for i in _instances("S640"):
        c, v = i["c"] * 1e3, i["v"] * 1e3
        assert v / c > 0.9  # clearly relativistic
        for q in _all_values(m.S640):
            length = i["L"] + q
            interval = math.sqrt((length / v) ** 2 - (length / c) ** 2)  # sqrt(dt^2 - dx^2/c^2) between the entry and the exit of the muon
            gamma = 1.0 / math.sqrt(1.0 - (v / c) ** 2)
            assert interval == pytest.approx(length / (gamma * v), rel=1e-10)
            if q == 0.0:
                assert interval * 1e9 == pytest.approx(dg.gold_for(lf.STRUCTURES["S640"], i), rel=1e-9)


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
        'S631': 'the downstream scanner has been slid farther down the line, still on the axis, its distance from the upstream one greater by',
        'S632': 'the supply of the bending magnet has been turned up, the slit still in its place, its coil current greater by',
        'S633': 'the laser has been tuned longer, its beam still running head-on along the axis, its wavelength longer by',
        'S634': "a further section has been switched on behind the main one in the accelerating column, the electrons still flying straight on, the column's potential difference greater by",
        'S635': 'the grid of the gun has been eased open, the electron energy unchanged, its beam current greater by',
        'S636': 'the supply of the dipole magnets has been turned up, the orbit radius unchanged, the winding current greater by',
        'S637': 'the plane has been shifted outward on its mount, still square across the axis, its distance from the collision point greater by',
        'S638': 'the detector arm has been swung farther round from the beam, still looking at the region behind the cell, its angle greater by',
        'S639': 'the screen has been slid farther out along the axis, still square across it, its distance from the foil greater by',
        'S640': 'a further section has been joined onto the downstream end of the tube, in line with it, its length greater by',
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
    spec = SPECS["S631"]
    assert "reversal_free" in spec_cert("S631", with_pair(spec, 1, d_attach="On an earlier day, for one run, the downstream scanner had been moved along the line and then returned again, its distance from the upstream one greater by"))["failed"]
    assert "consequence_free" in spec_cert("S631", with_pair(spec, 0, r_attach="the downstream scanner has been slid farther down the line, so that the distance is shorter, its distance greater by"))["failed"]
    assert "marker_free" in spec_cert("S631", with_pair(spec, 0, d_attach="the floor cable protector that is idle in the aisle has been lengthened, its cover longer by"))["failed"]
    assert "remoteness_free_d" in spec_cert("S631", with_pair(spec, 0, d_attach="the floor cable protector in the next room has been lengthened, its cover longer by"))["failed"]


def test_a_co_present_d_on_the_target_and_a_same_object_d_without_a_time_anchor_are_rejected():
    spec = SPECS["S631"]
    assert "d_not_on_target" in spec_cert("S631", with_pair(spec, 0, d_attach="the downstream scanner has been slid along by hand, its distance from the upstream one greater by"))["failed"]
    assert "d_not_on_target" in spec_cert("S631", with_pair(spec, 1, d_attach="Before the pulse is fired, the downstream scanner had been moved along the line, its distance from the upstream one greater by"))["failed"]
    assert "d0_refers_to_scene_object" in spec_cert("S631", dataclasses.replace(spec, scene_refs=("sofa",)))["failed"]


def test_a_changed_value_set_breaks_hygiene():
    s631 = SPECS["S631"]
    assert "value_hygiene" in spec_cert("S631", dataclasses.replace(s631, values=(0.60, 0.90, 2.40)))["failed"]  # 2.40 m is the distance stated in the base text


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
    assert set(m.NO_C) == set(SIDS) == set(m.NO_K) and not m.INFEASIBLE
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
    assert re.search(r"counting the .+ as it stands while the .+ lasts\?$", question), question
    context = structure.render.context.lower()
    assert re.search(r"has not started|has not been (launched|fuelled|fired)", context), context
    for pair in spec.pairs:
        sentence = r2.pair_sentence(pair, "R", spec.values[0], spec.unit).lower()
        assert re.search(r"^during the session, before the .+ (starts|is fired),", sentence), sentence
        assert not re.search(r"\bnow\b|\bto add\b|\badding\b", sentence)


def test_pair_1_is_always_the_same_object_and_never_a_sample_or_copy():
    for sid in SIDS:
        p1 = SPECS[sid].pairs[1]
        assert not re.search(r"\b(sample|copy|calibration|reference|second|another)\b", p1.d_attach.lower()), (sid, p1.d_attach)


def test_the_r_material_wording_and_elapsed_time():
    # no answer depends on an elapsed time: no input of any structure is a duration of the measured process
    for sid in SIDS:
        for node in lf.STRUCTURES[sid].inputs:
            assert not re.search(r"elapsed|duration|lasts for", node.description.lower()), (sid, node.description)
    # pair-0 and pair-1 endings: a plain noun, a comparative, then "by"
    for sid in SIDS:
        for pair in SPECS[sid].pairs:
            for text in (pair.r_attach, pair.d_attach):
                assert re.search(r"\b\w+ (greater|larger|longer|wider|steeper|heavier|higher|lower) by$", text), (sid, text)

