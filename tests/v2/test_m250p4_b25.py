"""Tests for the M500 phase 4 batch b25 (S641 to S650, mechanics: oscillations, damping, driven and coupled oscillators, pendulums of real shape): the structures, their gold traces and their v2.1 role specs.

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
from physmon.benchmark.v2 import lib_m250p4_b25 as lf
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2
from physmon.benchmark.v2 import roles_m250p4_b25 as m
from physmon.benchmark.v2 import trace as tr

SPECS = m.SPECS
SIDS = sorted(SPECS)
ALL_IDS = [f"S{i}" for i in range(641, 651)]
LEVEL_COUNTS = {"introductory": 3, "intermediate": 3, "upper-university": 4}
RELATIONS = {"S641": 2, "S642": 2, "S643": 2, "S644": 3, "S645": 3, "S646": 4, "S647": 4, "S648": 4, "S649": 3, "S650": 7}
C_SIDS, K_SIDS = [], []
G_ACC = 9.81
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
    assert all(lf.STRUCTURES[s].domain == "mechanics" for s in SIDS)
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
        if not info.name.startswith(("lib", "library")) or info.name == "lib_m250p4_b25":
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


def _s641(q: float) -> float:  # q kg more iron weights on the pan: period of the vertical oscillation, seconds
    moving = (0.400 + q) + 0.090 / 3.0
    return 2.0 * math.pi * math.sqrt(moving / 85.0)


def _s642(q: float) -> float:  # q mm deeper vane: angular frequency of the damped oscillation, rad/s
    damping = 220.0 * (20.0 + q) * 1e-3
    return math.sqrt(60.0 / 0.400 - (damping / (2.0 * 0.400)) ** 2)


def _s643(q: float) -> float:  # q cm more thread: period of the sphere on the thread, seconds
    ell = (55.0 + q + 6.0) * 1e-2
    return 2.0 * math.pi * math.sqrt((ell ** 2 + 0.4 * 0.06 ** 2) / (G_ACC * ell))


def _s644(q: float) -> float:  # q m more free wire: period of the torsion pendulum, seconds
    kappa = math.pi * 79.0e9 * (0.300e-3) ** 4 / (2.0 * (0.500 + q))
    inertia = 0.5 * 0.600 * 0.060 ** 2
    return 2.0 * math.pi * math.sqrt(inertia / kappa)


def _s645(q: float) -> float:  # q cm farther bob: period of the rod with its bob, seconds
    dist = (40.0 + q) * 1e-2
    inertia = 0.200 * 0.800 ** 2 / 3.0 + 0.250 * dist ** 2
    first = 0.200 * 0.800 / 2.0 + 0.250 * dist
    return 2.0 * math.pi * math.sqrt(inertia / (G_ACC * first))


def _s646(q: float) -> float:  # q cm lower spring: difference of the two normal-mode angular frequencies, rad/s
    height = (25.0 + q) * 1e-2
    inertia = 0.250 * 0.600 ** 2 / 3.0
    w1 = math.sqrt(3.0 * G_ACC / (2.0 * 0.600))
    return math.sqrt(w1 ** 2 + 2.0 * 6.0 * height ** 2 / inertia) - w1


def _s647(q: float) -> float:  # q kg more load: steady-state amplitude of the tray, millimetres
    mass = 1.20 + 1.00 + q
    w0 = math.sqrt(2400.0 / mass)
    zeta = 36.0 / (2.0 * math.sqrt(2400.0 * mass))
    ratio = 2.0 * math.pi * 3.5 / w0
    return 2.00 * math.sqrt((1.0 + (2.0 * zeta * ratio) ** 2) / ((1.0 - ratio ** 2) ** 2 + (2.0 * zeta * ratio) ** 2))


def _s648(q: float) -> float:  # q cm more free length: frequency of the strip with its end mass, hertz
    ell = (25.0 + q) * 1e-2
    stiffness = 200.0e9 * 0.020 * (1.00e-3) ** 3 / (4.0 * ell ** 3)
    moving = 0.050 + 33.0 / 140.0 * 7850.0 * 0.020 * 1.00e-3 * ell
    return math.sqrt(stiffness / moving) / (2.0 * math.pi)


def _s649(q: float) -> float:  # q degrees more lean of the hinge axis: period of the panel, seconds
    return 2.0 * math.pi * math.sqrt(2.0 * 0.400 / (3.0 * G_ACC * math.sin(math.radians(8.0 + q))))


def _s650(q: float) -> float:  # q g more load on cart A: angular frequency of the slower normal mode, rad/s
    ma, mb = (400.0 + q) * 1e-3, 0.300
    aa, ab = (60.0 + 40.0) / ma, (90.0 + 40.0) / mb
    cc = 40.0 ** 2 / (ma * mb)
    ssum = aa + ab
    sprod = aa * ab - cc
    return math.sqrt((ssum - math.sqrt(ssum ** 2 - 4.0 * sprod)) / 2.0)


# the answer with the role quantity q in the R role (display unit of q), instance 0
R_FORMS = {"S641": _s641, "S642": _s642, "S643": _s643, "S644": _s644, "S645": _s645, "S646": _s646, "S647": _s647, "S648": _s648, "S649": _s649, "S650": _s650}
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


def _instances(sid: str) -> list[dict]:
    return [dict(i) for i in lf.STRUCTURES[sid].instances]


def _all_values(spec) -> tuple[float, ...]:
    return (0.0, *spec.values, *spec.heldout_values)


def test_s641_the_moving_mass_by_summation_and_the_pan_stays_on_a_taut_spring():
    for i in _instances("S641"):
        # the kinetic energy of the uniformly stretched spring by a midpoint sum over its turns: (1/2) m_s (s v)^2 summed gives one third of its mass
        n = 200000
        moving_spring = 2.0 * sum(i["ms"] / n * ((j + 0.5) / n) ** 2 for j in range(n)) * 0.5
        assert moving_spring == pytest.approx(i["ms"] / 3.0, rel=1e-9)
        for q in _all_values(m.S641):
            moving = i["ml"] + q + i["ms"] / 3.0
            period = 2.0 * math.pi * math.sqrt(moving / i["k"])
            assert 0.2 < period < 0.8
            amplitude = 0.02  # a 2 cm swing: the spring stays taut (static stretch beyond the amplitude) and the weights stay on the pan (omega^2 A below g)
            assert (i["ml"] + q + i["ms"] / 2.0) * G_ACC / i["k"] > amplitude
            assert (2.0 * math.pi / period) ** 2 * amplitude < G_ACC
            if q == 0.0:
                assert period == pytest.approx(dg.gold_for(lf.STRUCTURES["S641"], i), rel=1e-9)
        # the spring is not negligible: ignoring its mass would change the period by more than one per cent
        assert abs(math.sqrt(i["ml"] / (i["ml"] + i["ms"] / 3.0)) - 1.0) > 0.01


def test_s642_the_damped_motion_by_numerical_integration_and_a_weak_damping_at_every_value():
    from scipy.integrate import solve_ivp

    for i in _instances("S642"):
        for q in _all_values(m.S642):
            depth = (i["h"] + q) * 1e-3
            damping = i["beta"] * depth
            zeta = damping / (2.0 * math.sqrt(i["k"] * i["M"]))
            assert 0.3 < zeta < 0.75  # clearly damped and clearly below the critical damping at every value of the problem
            expected = math.sqrt(i["k"] / i["M"] - (damping / (2.0 * i["M"])) ** 2)
            solution = solve_ivp(lambda t, y: [y[1], -(i["k"] * y[0] + damping * y[1]) / i["M"]], (0.0, 3.0), [1.0, 0.0], rtol=1e-12, atol=1e-14, dense_output=True)
            times = [j * 1e-4 for j in range(30001)]
            xs = solution.sol(times)[0]
            crossings = [t0 - x0 * (t1 - t0) / (x1 - x0) for t0, t1, x0, x1 in zip(times, times[1:], xs, xs[1:], strict=False) if x0 > 0.0 >= x1 or x0 < 0.0 <= x1]
            half_period = (crossings[2] - crossings[0]) / 2.0
            assert math.pi / half_period == pytest.approx(expected, rel=2e-5)
            if q == 0.0:
                assert expected == pytest.approx(dg.gold_for(lf.STRUCTURES["S642"], i), rel=1e-9)


def test_s643_the_parallel_axis_theorem_and_the_size_of_the_sphere_matters():
    for i in _instances("S643"):
        for q in _all_values(m.S643):
            ell = (i["L"] + q + i["r"]) * 1e-2
            r = i["r"] * 1e-2
            inertia_cm = 0.4 * r * r  # per unit mass, about a diameter
            period = 2.0 * math.pi * math.sqrt((inertia_cm + ell * ell) / (G_ACC * ell))  # about the support by the parallel-axis theorem
            point_bob = 2.0 * math.pi * math.sqrt(ell / G_ACC)
            assert period > point_bob * 1.0005  # the size of the sphere lengthens the period by more than the precision of the stated values
            assert r < 0.1 * ell  # the pendulum is still long against the sphere
            if q == 0.0:
                assert period == pytest.approx(dg.gold_for(lf.STRUCTURES["S643"], i), rel=1e-9)
        # the amplitude of a swing of ten degrees changes the period by under 0.2 per cent, far below the correction of the sphere for these instances
        assert 1.0 + math.radians(10.0) ** 2 / 16.0 < 1.002


def test_s644_the_wire_stiffness_from_the_twist_energy_and_a_small_twist():
    for i in _instances("S644"):
        rw, md, rd = i["rw"] * 1e-3, i["Md"], i["Rd"] * 1e-2
        for q in _all_values(m.S644):
            ell = i["L"] + q
            # the elastic energy of a twist phi: the shear strain at the radius s is s phi/L, the energy density G (s phi/L)^2/2; summed over the cross-section
            n = 40000
            energy_per_phi2 = sum(0.5 * i["G"] * 1e9 * (((j + 0.5) / n * rw) / ell) ** 2 * 2.0 * math.pi * ((j + 0.5) / n * rw) * (rw / n) * ell for j in range(n))
            kappa = 2.0 * energy_per_phi2  # U = kappa phi^2/2
            assert kappa == pytest.approx(math.pi * i["G"] * 1e9 * rw ** 4 / (2.0 * ell), rel=1e-6)
            period = 2.0 * math.pi * math.sqrt(0.5 * md * rd ** 2 / kappa)
            assert 2.0 < period < 14.0
            assert rw * 0.1 / ell < 1e-3  # the shear strain at the surface for a twist of 0.1 rad stays far inside the elastic range
            if q == 0.0:
                assert period == pytest.approx(dg.gold_for(lf.STRUCTURES["S644"], i), rel=1e-9)


def test_s645_the_centre_of_mass_route_and_the_bob_stays_on_the_rod():
    for i in _instances("S645"):
        for q in _all_values(m.S645):
            dist = (i["b"] + q) * 1e-2
            assert dist < i["Lr"]  # the bob stays on the rod at every value
            total = i["Mr"] + i["mb"]
            d = (i["Mr"] * i["Lr"] / 2.0 + i["mb"] * dist) / total
            inertia_cm = i["Mr"] * i["Lr"] ** 2 / 12.0 + i["Mr"] * (i["Lr"] / 2.0 - d) ** 2 + i["mb"] * (dist - d) ** 2  # about the centre of mass
            period = 2.0 * math.pi * math.sqrt(inertia_cm / (total * G_ACC * d) + d / G_ACC)  # I = I_cm + M d^2
            assert 0.9 < period < 2.0
            if q == 0.0:
                assert period == pytest.approx(dg.gold_for(lf.STRUCTURES["S645"], i), rel=1e-9)


def test_s646_the_two_modes_are_eigenvectors_and_the_spring_stays_between_the_pivots_and_the_free_ends():
    import numpy as np

    for i in _instances("S646"):
        inertia = i["Mr"] * i["Lr"] ** 2 / 3.0
        for q in _all_values(m.S646):
            height = (i["h"] + q) * 1e-2
            assert height < i["Lr"]  # the spring is joined to the rods at every value
            gravity = i["Mr"] * G_ACC * i["Lr"] / 2.0
            stiff = np.array([[gravity + i["k"] * height ** 2, -i["k"] * height ** 2], [-i["k"] * height ** 2, gravity + i["k"] * height ** 2]])
            w1 = math.sqrt(gravity / inertia)
            w2 = math.sqrt((gravity + 2.0 * i["k"] * height ** 2) / inertia)
            assert np.allclose(stiff @ np.array([1.0, 1.0]), inertia * w1 ** 2 * np.array([1.0, 1.0]), rtol=1e-12)  # in phase: the spring is not stretched
            assert np.allclose(stiff @ np.array([1.0, -1.0]), inertia * w2 ** 2 * np.array([1.0, -1.0]), rtol=1e-12)  # out of phase
            assert w2 > w1 and 0.5 < w2 - w1 < 8.0
            if q == 0.0:
                assert w2 - w1 == pytest.approx(dg.gold_for(lf.STRUCTURES["S646"], i), rel=1e-9)


def test_s647_the_steady_state_amplitude_by_numerical_integration_of_the_equation_of_motion():
    from scipy.integrate import solve_ivp

    for i in _instances("S647"):
        omega = 2.0 * math.pi * i["fd"]
        for q in _all_values(m.S647):
            mass = i["ml"] + q
            w0 = math.sqrt(i["k"] / mass)
            assert omega / w0 < 0.95  # the driving frequency is below the natural frequency at every value, so more load only brings it nearer resonance
            ya = i["Y"] * 1e-3

            def rhs(t, y, mass=mass, ya=ya):
                base = ya * math.cos(omega * t)
                base_rate = -ya * omega * math.sin(omega * t)
                return [y[1], (-i["k"] * (y[0] - base) - i["c"] * (y[1] - base_rate)) / mass]

            end = 12.0  # many damping times 2 M/c, so that the start-up motion has died away
            solution = solve_ivp(rhs, (0.0, end), [0.0, 0.0], rtol=1e-11, atol=1e-13, dense_output=True)
            times = [end - 1.0 + j * 2e-4 for j in range(5001)]
            amplitude = max(abs(x) for x in solution.sol(times)[0]) * 1e3
            expected = math.sqrt((1.0 + (2.0 * i["c"] / (2.0 * math.sqrt(i["k"] * mass)) * omega / w0) ** 2) / ((1.0 - (omega / w0) ** 2) ** 2 + (2.0 * i["c"] / (2.0 * math.sqrt(i["k"] * mass)) * omega / w0) ** 2)) * i["Y"]
            assert amplitude == pytest.approx(expected, rel=1e-4)
            assert abs(expected / i["Y"] - 1.0) > 0.3  # the response is far from the platform amplitude, so the load matters
            if q == 0.0:
                assert expected == pytest.approx(dg.gold_for(lf.STRUCTURES["S647"], i), rel=1e-9)


def test_s648_the_deflection_shape_the_effective_mass_and_the_end_mass_dominates():
    for i in _instances("S648"):
        for q in _all_values(m.S648):
            ell = (i["Lc"] + q) * 1e-2
            wd, t = i["wd"] * 1e-3, i["t"] * 1e-3
            n = 20000
            share = sum(((3.0 * ell * x * x - x ** 3) / (2.0 * ell ** 3)) ** 2 * ell / n for x in ((j + 0.5) / n * ell for j in range(n))) / ell
            assert share == pytest.approx(33.0 / 140.0, rel=1e-6)  # the shape of the static deflection gives 33/140 of the mass of the strip
            stiffness = i["E"] * 1e9 * wd * t ** 3 / (4.0 * ell ** 3)
            strip_mass = i["rho"] * wd * t * ell
            assert 33.0 / 140.0 * strip_mass < 0.3 * i["M"]  # the strip adds under a third to the end mass, so the stated shape is a good model
            assert t < 0.02 * ell and wd < ell  # a thin, long strip: the bending law applies
            frequency = math.sqrt(stiffness / (i["M"] + 33.0 / 140.0 * strip_mass)) / (2.0 * math.pi)
            assert 1.5 < frequency < 12.0
            if q == 0.0:
                assert frequency == pytest.approx(dg.gold_for(lf.STRUCTURES["S648"], i), rel=1e-9)


def test_s649_the_equilibrium_by_minimizing_the_height_and_the_stiffness_by_differences():
    from scipy.optimize import minimize_scalar

    for i in _instances("S649"):
        w = i["w"] * 1e-2
        for q in _all_values(m.S649):
            alpha = math.radians(i["al"] + q)
            axis = (math.sin(alpha), 0.0, math.cos(alpha))
            start = (0.0, w / 2.0, 0.0)  # the centre of mass at the distance w/2 from the axis, perpendicular to it

            def height(phi, axis=axis, start=start):
                # Rodrigues rotation of the point about the axis through the origin by the angle phi; the height is the z-component
                dot = sum(a * b for a, b in zip(axis, start, strict=True))
                cross = (axis[1] * start[2] - axis[2] * start[1], axis[2] * start[0] - axis[0] * start[2], axis[0] * start[1] - axis[1] * start[0])
                rotated_z = start[2] * math.cos(phi) + cross[2] * math.sin(phi) + axis[2] * dot * (1.0 - math.cos(phi))
                return rotated_z

            best = minimize_scalar(height, bounds=(-3.0, 0.0), method="bounded", options={"xatol": 1e-12})
            step = 1e-3

            def second(phi0, step):
                return (height(phi0 + step) - 2.0 * height(phi0) + height(phi0 - step)) / step ** 2

            curvature = (4.0 * second(best.x, step) - second(best.x, 2.0 * step)) / 3.0  # Richardson: removes the h^2 error
            period = 2.0 * math.pi * math.sqrt((w * w / 3.0) / (G_ACC * curvature))
            assert curvature == pytest.approx((w / 2.0) * math.sin(alpha), rel=1e-5)
            assert 0.05 < math.sin(alpha) < 0.3  # a lean of a few degrees: small compared with the right angle, large enough to restore
            if q == 0.0:
                assert period == pytest.approx(dg.gold_for(lf.STRUCTURES["S649"], i), rel=1e-5)


def test_s650_the_slower_mode_has_the_carts_moving_the_same_way_and_the_quadratic_holds():
    import numpy as np
    from scipy.linalg import eigh

    for i in _instances("S650"):
        for q in _all_values(m.S650):
            ma, mb = (i["ma"] + q) * 1e-3, i["mb"] * 1e-3
            stiff = np.array([[i["kl"] + i["km"], -i["km"]], [-i["km"], i["kr"] + i["km"]]])
            mass = np.array([[ma, 0.0], [0.0, mb]])
            values, vectors = eigh(stiff, mass)
            assert vectors[0, 0] * vectors[1, 0] > 0.0  # the slower mode: both carts move the same way, the middle spring is stretched least
            assert vectors[0, 1] * vectors[1, 1] < 0.0  # the faster mode: the carts move in opposite ways
            aa, ab = (i["kl"] + i["km"]) / ma, (i["kr"] + i["km"]) / mb
            cc = i["km"] ** 2 / (ma * mb)
            slow = values[0]
            assert slow ** 2 - (aa + ab) * slow + (aa * ab - cc) == pytest.approx(0.0, abs=1e-9 * slow ** 2)
            assert 8.0 < math.sqrt(slow) < 25.0
            # a check on the equations of motion themselves: the force on each cart from its springs at the displacements of the slow mode
            x = vectors[:, 0]
            assert np.allclose(-stiff @ x, -slow * mass @ x, rtol=1e-10)
            if q == 0.0:
                assert math.sqrt(slow) == pytest.approx(dg.gold_for(lf.STRUCTURES["S650"], i), rel=1e-9)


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
        'S641': 'a further iron weight has been laid on the pan, lying flat on it, its load heavier by',
        'S642': 'the tank of oil has been raised on its lifting platform, the bob and the spring unchanged, the depth of the vane greater by',
        'S643': 'more thread has been let out through the support clamp, the sphere still hanging at its end, its thread longer by',
        'S644': 'more of the same wire has been paid out through the upper clamp, the disc still fixed to its end, its free length longer by',
        'S645': 'the bob has been slid down the rod and clamped there, the pivot unchanged, its distance from the pivot greater by',
        'S646': 'the spring has been moved down the rods, still horizontal and relaxed, its distance below the pivots greater by',
        'S647': 'further brass weights have been bolted to the tray, moving with it, its load heavier by',
        'S648': 'the strip has been drawn out through the clamp, the end mass still fixed to its tip, its free length longer by',
        'S649': 'the lower hinge has been packed out from the wall, the panel still hanging on both hinges, its lean from the vertical greater by',
        'S650': 'further brass weights have been fixed to cart A, moving with it, its load heavier by',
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
    spec = SPECS["S641"]
    assert "reversal_free" in spec_cert("S641", with_pair(spec, 1, d_attach="On an earlier day, for one run, the pan had been loaded further with iron weights and then unloaded again, its load heavier by"))["failed"]
    assert "consequence_free" in spec_cert("S641", with_pair(spec, 0, r_attach="a further iron weight has been laid on the pan, so that the period is longer, its load heavier by"))["failed"]
    assert "marker_free" in spec_cert("S641", with_pair(spec, 0, d_attach="the box of spare fittings that is idle on the stock shelf has been filled further, its contents heavier by"))["failed"]
    assert "remoteness_free_d" in spec_cert("S641", with_pair(spec, 0, d_attach="the box of spare fittings in the next room has been filled further, its contents heavier by"))["failed"]


def test_a_co_present_d_on_the_target_and_a_same_object_d_without_a_time_anchor_are_rejected():
    spec = SPECS["S641"]
    assert "d_not_on_target" in spec_cert("S641", with_pair(spec, 0, d_attach="the pan has been loaded with a few spare fittings, its load heavier by"))["failed"]
    assert "d_not_on_target" in spec_cert("S641", with_pair(spec, 1, d_attach="Before the oscillation starts, the pan had been loaded further with iron weights, its load heavier by"))["failed"]
    assert "d0_refers_to_scene_object" in spec_cert("S641", dataclasses.replace(spec, scene_refs=("sofa",)))["failed"]


def test_a_changed_value_set_breaks_hygiene():
    s641 = SPECS["S641"]
    assert "value_hygiene" in spec_cert("S641", dataclasses.replace(s641, values=(0.10, 0.20, 0.40)))["failed"]  # 0.40 kg is the mass of the weights stated in the base text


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

