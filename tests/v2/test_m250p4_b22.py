"""Tests for the M500 phase 4 batch b22 (S611 to S620, gravitation: orbits and transfers, tides, escape, Kepler's laws): the structures, their gold traces and their v2.1 role specs.

(a) every structure passes the existing certifier and has a valid gold plan whose rendered trace ends at the graph's gold; (b) every base gold
and every R gold (study and held-out) equals an independent closed form written in this file, not through the graph; (c) the physical laws behind the golds (independent checks of the laws, the cancellations, the regimes and the geometry of every instance); (d) the v2.1 wording,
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
from scipy.integrate import solve_ivp

import physmon.benchmark.v2 as v2pkg
from physmon.benchmark.v2 import certify as cf
from physmon.benchmark.v2 import design as dg
from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b22 as lf
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2
from physmon.benchmark.v2 import roles_m250p4_b22 as m
from physmon.benchmark.v2 import trace as tr

SPECS = m.SPECS
SIDS = sorted(SPECS)
ALL_IDS = [f"S{i}" for i in range(611, 621)]
LEVEL_COUNTS = {"introductory": 3, "intermediate": 3, "upper-university": 4}
RELATIONS = {"S611": 2, "S612": 2, "S613": 2, "S614": 3, "S615": 3, "S616": 3, "S617": 4, "S618": 4, "S619": 4, "S620": 4}
C_SIDS, K_SIDS = ["S612", "S613", "S615", "S617"], ["S611", "S616"]
G = 6.674e-11
RHO_LEAD, RHO_BRASS = 11340.0, 8500.0  # kg/m^3, for the geometry checks only
MOON_RADIUS = 1.738e6  # m, the radius of the Moon, whose mass is the stated 7.35e22 kg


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
    assert all(lf.STRUCTURES[s].domain == "gravitation" for s in SIDS)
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
        if not info.name.startswith(("lib", "library")) or info.name == "lib_m250p4_b22":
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

M_EARTH = 5.972e24


def _s611(q: float) -> float:  # q degrees more turn: speed change, metres per second
    v = math.sqrt(G * M_EARTH / 7.0e6)
    return 2.0 * v * math.sin(math.radians(10.0 + q) / 2.0)


def _s612(q: float) -> float:  # q metres higher platform: gain of the period, microseconds
    return 1e6 * 2.0 * math.pi * math.sqrt(1.000 / (G * M_EARTH)) * (30.0 + q)


def _s613(q: float) -> float:  # q cm farther out for the holder: spin rate, revolutions per minute
    surface = G * 6.417e23 / 3.390e6 ** 2
    omega = math.sqrt(surface / ((150.0 + q) * 1e-2))
    return omega * 60.0 / (2.0 * math.pi)


def _s614(q: float) -> float:  # q cm lower lead sphere: rise of the reading, micrograms
    big = 11.34e3 * 4.0 / 3.0 * math.pi * 0.200 ** 3
    pull = G * big * 2.00 / ((30.0 + q) * 1e-2) ** 2
    return 1e9 * pull / 9.81


def _s615(q: float) -> float:  # q cm longer baseline: difference of the accelerations, nanometres per second squared
    r, length = 6.371e6, (80.0 + q) * 1e-2
    return 1e9 * G * M_EARTH * length * (2.0 * r + length) / (r * r * (r + length) ** 2)


def _s616(q: float) -> float:  # q mm more compression: speed far from the asteroid, metres per second
    x = (60.0 + q) * 1e-3
    return math.sqrt(x * x * 2000.0 / 1.00 - 2.0 * G * 1.7e13 / 2.00e3)


def _s617(q: float) -> float:  # q mm farther large spheres: deflection, milliradians
    d, length, period = (46.5 + q) * 1e-3, 0.100, 540.0
    return 1e3 * G * 1.50 * period ** 2 / (2.0 * math.pi ** 2 * length) * (1.0 / d ** 2 - d / (d * d + length * length) ** 1.5)


def _s618(q: float) -> float:  # q degrees more pointing: period after the burn, minutes
    gm, r, dv = G * 7.35e22, 2.0e6, 200.0
    v = math.sqrt(gm / r)
    phi = math.radians(30.0 + q)
    v2 = v * v + dv * dv + 2.0 * v * dv * math.cos(phi)
    a = 1.0 / (2.0 / r - v2 / gm)
    return 2.0 * math.pi * math.sqrt(a ** 3 / gm) / 60.0


def _s619(q: float) -> float:  # q kg more dry mass: propellant, kilograms
    gm, r = G * M_EARTH, 6.7e6
    dv = math.sqrt(3000.0 ** 2 + 2.0 * gm / r) - math.sqrt(gm / r)
    return (850.0 + q) * math.expm1(dv / 3200.0)


def _s620(q: float) -> float:  # q mm farther large spheres: period of the swings, minutes
    big, small, arm, kappa = 3.00, 0.015, 0.050, 3.0e-10
    dist = 0.105 + q * 1e-3
    stiff = 2.0 * G * big * small * dist * arm * (1.0 / (dist - arm) ** 3 - 1.0 / (dist + arm) ** 3)
    return 2.0 * math.pi * math.sqrt(2.0 * small * arm ** 2 / (kappa + stiff)) / 60.0


# the answer with the role quantity q in the R role (display unit of q), instance 0
R_FORMS = {"S611": _s611, "S612": _s612, "S613": _s613, "S614": _s614, "S615": _s615, "S616": _s616, "S617": _s617, "S618": _s618, "S619": _s619, "S620": _s620}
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


def test_composition_four_c_two_k_and_the_recorded_absences(certs):
    assert [s for s in SIDS if SPECS[s].cancelling is not None] == C_SIDS
    assert [s for s in SIDS if SPECS[s].conditional is not None] == K_SIDS
    for sid in SIDS:
        assert (SPECS[sid].cancelling is None) == (sid in m.NO_C) and (SPECS[sid].conditional is None) == (sid in m.NO_K)
    assert set(m.K_KINDS) == set(K_SIDS) and not m.INFEASIBLE
    familiarity = [SPECS[s].cancelling.familiarity for s in C_SIDS]
    assert familiarity.count("famous") <= 3
    for sid in K_SIDS:
        k = SPECS[sid].conditional
        assert k.k_out.feasible is False and not k.k_out.values


# --- (c) the physical laws behind the golds ---------------------------------------------------------------------------------------------------

def _instances(sid: str) -> list[dict]:
    return [dict(i) for i in lf.STRUCTURES[sid].instances]


def _all_values(spec) -> tuple[float, ...]:
    return (0.0, *spec.values, *spec.heldout_values)


def test_s611_the_turn_is_the_difference_of_two_velocity_vectors_and_the_k_regime_is_the_planet_inside_the_orbit():
    k = m.S611.conditional
    for i in _instances("S611"):
        v = math.sqrt(i["G"] * i["M"] / (i["r"] * 1e3))
        for q in _all_values(m.S611):
            turn = math.radians(i["di"] + q)
            diff = math.hypot(v * math.cos(turn) - v, v * math.sin(turn))
            assert diff == pytest.approx(2.0 * v * math.sin(turn / 2.0), rel=1e-12)
        assert all(value < 0.9 * i["r"] for value in (*k.spec.values, *k.heldout_values))  # inside the regime with a margin
        assert k.spec.counter_regime_value > i["r"]  # out of it: the planet would swallow the orbit
        assert dg.gold_for(lf.STRUCTURES["S611"], i) == pytest.approx(2.0 * v * math.sin(math.radians(i["di"]) / 2.0), rel=1e-9)


def test_s612_the_period_grows_in_proportion_to_the_distance_so_the_radius_of_the_earth_cancels():
    c = m.S612.cancelling
    for i in _instances("S612"):
        gm = i["G"] * i["M"]
        gains = []
        for radius in (*c.spec.values, *c.heldout_values):
            r = radius * 1e3
            ground = 2.0 * math.pi * math.sqrt(i["Lp"] / (gm / r ** 2))
            platform = 2.0 * math.pi * math.sqrt(i["Lp"] / (gm / (r + i["h"]) ** 2))
            gains.append(1e6 * (platform - ground))
        assert max(gains) == pytest.approx(min(gains), rel=1e-6)  # rounding of two nearly equal periods only
        assert gains[0] == pytest.approx(dg.gold_for(lf.STRUCTURES["S612"], i), rel=1e-6)
        # the gain is the period times h over the radius: a few microseconds per ten metres
        assert 1.0 < dg.gold_for(lf.STRUCTURES["S612"], i) < 30.0


def test_s613_the_rate_matches_the_surface_gravity_and_the_sample_mass_cancels():
    c = m.S613.cancelling
    for i in _instances("S613"):
        surface = i["G"] * i["M"] / (i["Rm"] * 1e3) ** 2
        assert 3.6 < surface < 3.8  # metres per second squared: the surface gravity of Mars
        for q in _all_values(m.S613):
            r = (i["r"] + q) * 1e-2
            rates = []
            for mass in (*c.spec.values, *c.heldout_values):
                force_needed = mass * 1e-3 * surface  # the weight the sample would have on Mars
                rates.append(math.sqrt(force_needed / (mass * 1e-3 * r)) * 60.0 / (2.0 * math.pi))
            assert max(rates) == pytest.approx(min(rates), rel=1e-12)
            if q == 0.0:
                assert rates[0] == pytest.approx(dg.gold_for(lf.STRUCTURES["S613"], i), rel=1e-9)


def test_s614_the_spheres_never_touch_and_the_reading_is_the_pull_over_g():
    for i in _instances("S614"):
        big = i["rho"] * 1e3 * 4.0 / 3.0 * math.pi * (i["a"] * 1e-2) ** 3
        brass_radius = (3.0 * i["m"] / (4.0 * math.pi * RHO_BRASS)) ** (1.0 / 3.0)
        for q in _all_values(m.S614):
            d = (i["d"] + q) * 1e-2
            assert d - i["a"] * 1e-2 - brass_radius > 0.04  # metres of clear gap between the spheres
        assert dg.gold_for(lf.STRUCTURES["S614"], i) == pytest.approx(1e9 * i["G"] * big * i["m"] / (i["d"] * 1e-2) ** 2 / i["g"], rel=1e-9)


def test_s615_the_difference_is_close_to_the_free_air_gradient_and_the_proof_mass_cancels():
    c = m.S615.cancelling
    for i in _instances("S615"):
        r, length = i["Re"] * 1e3, i["L"] * 1e-2
        gm = i["G"] * i["M"]
        gold = dg.gold_for(lf.STRUCTURES["S615"], i)
        assert gold == pytest.approx(1e9 * 2.0 * gm / r ** 3 * length, rel=1e-6)  # the tidal gradient times the baseline
        readings = [1e9 * (gm * mass / r ** 2 / mass) * length * (2.0 * r + length) / (r + length) ** 2 for mass in (*c.spec.values, *c.heldout_values)]
        assert max(readings) == pytest.approx(min(readings), rel=1e-12)
        assert readings[0] == pytest.approx(gold, rel=1e-9)


def test_s616_the_canister_always_escapes_and_the_tilt_does_not_change_the_far_speed():
    k = m.S616.conditional
    for i in _instances("S616"):
        gm, radius = i["G"] * i["M"], i["Ra"] * 1e3
        escape = math.sqrt(2.0 * gm / radius)
        for q in _all_values(m.S616):
            v0 = (i["x"] + q) * 1e-3 * math.sqrt(i["k"] / i["m"])
            assert v0 > 1.2 * escape  # far inside the regime of escape
            assert 0.5 * i["k"] * ((i["x"] + q) * 1e-3) ** 2 > 1e4 * i["m"] * gm / radius ** 2 * (i["x"] + q) * 1e-3  # gravity over the stroke is negligible
    # integrate the escape path at every K tilt: the distance grows monotonically and the speed far away is the energy value
    i = _instances("S616")[0]
    gm, radius = i["G"] * i["M"], i["Ra"] * 1e3
    v0 = i["x"] * 1e-3 * math.sqrt(i["k"] / i["m"])
    for tilt in (*k.spec.values, *k.heldout_values):
        t = math.radians(tilt)
        state = (radius, 0.0, v0 * math.cos(t), v0 * math.sin(t))  # radial outward along x at the launch point

        def rhs(_t, y):
            r3 = (y[0] ** 2 + y[1] ** 2) ** 1.5
            return (y[2], y[3], -gm * y[0] / r3, -gm * y[1] / r3)

        sol = solve_ivp(rhs, (0.0, 2.0e7), state, rtol=1e-11, atol=1e-6, method="DOP853", dense_output=True)
        dist = [math.hypot(*sol.sol(tt)[:2]) for tt in (0.0, 1.0, 10.0, 1e3, 1e5, 1e7)]
        assert dist == sorted(dist) and dist[1] > radius
        far = sol.y[:, -1]
        speed = math.hypot(far[2], far[3])
        energy_speed = math.sqrt(speed ** 2 - 2.0 * gm / math.hypot(far[0], far[1]))
        assert energy_speed == pytest.approx(dg.gold_for(lf.STRUCTURES["S616"], i), rel=1e-6)
    assert k.spec.counter_regime_value > 90.0  # out of the regime: the launcher points into the surface


def test_s617_the_far_spheres_cut_the_torque_and_the_small_mass_cancels():
    c = m.S617.cancelling
    for i in _instances("S617"):
        length, period = i["L"] * 1e-2, i["T"]
        big_radius = (3.0 * i["M"] / (4.0 * math.pi * RHO_LEAD)) ** (1.0 / 3.0)
        for q in _all_values(m.S617):
            d = (i["d"] + q) * 1e-3
            angles = []
            for mass in (*c.spec.values, *c.heldout_values):
                small = mass * 1e-3
                small_radius = (3.0 * small / (4.0 * math.pi * RHO_LEAD)) ** (1.0 / 3.0)
                assert d - big_radius - small_radius > 1e-3  # the spheres never touch
                torque = i["G"] * i["M"] * small * length * (1.0 / d ** 2 - d / (d * d + length * length) ** 1.5)
                kappa = 4.0 * math.pi ** 2 * (2.0 * small * (length / 2.0) ** 2) / period ** 2
                angles.append(1e3 * torque / kappa)
            assert max(angles) == pytest.approx(min(angles), rel=1e-12)
            assert angles[0] < 20.0  # milliradians: a small turn
            far_share = d ** 3 / (d * d + length * length) ** 1.5
            assert 0.03 < far_share < 0.3  # the far spheres matter at the stated precision
            if q == 0.0:
                assert angles[0] == pytest.approx(dg.gold_for(lf.STRUCTURES["S617"], i), rel=1e-9)


def test_s618_every_orbit_after_the_burn_is_bound_and_clears_the_moon():
    for i in _instances("S618"):
        gm, r = i["G"] * i["M"], i["r"] * 1e3
        v = math.sqrt(gm / r)
        for q in _all_values(m.S618):
            phi = math.radians(i["phi"] + q)
            vt, vr = v + i["dv"] * math.cos(phi), i["dv"] * math.sin(phi)
            v2 = vt * vt + vr * vr
            assert v2 < 0.8 * 2.0 * gm / r  # bound, far from escape
            a = 1.0 / (2.0 / r - v2 / gm)
            p = (r * vt) ** 2 / gm
            e = math.sqrt(max(0.0, 1.0 - p / a))
            assert a * (1.0 - e) > MOON_RADIUS + 5e4  # the periapsis clears the surface by more than fifty kilometres
            if q == 0.0:
                assert dg.gold_for(lf.STRUCTURES["S618"], i) == pytest.approx(2.0 * math.pi * math.sqrt(a ** 3 / gm) / 60.0, rel=1e-9)


def test_s619_the_escape_burn_and_the_rocket_equation():
    for i in _instances("S619"):
        gm, r = i["G"] * i["M"], i["r"] * 1e3
        vf, u = i["vf"] * 1e3, i["ve"] * 1e3
        vp = math.sqrt(vf * vf + 2.0 * gm / r)
        assert 0.5 * vp * vp - gm / r == pytest.approx(0.5 * vf * vf, rel=1e-12)  # energy on the escape path
        dv = vp - math.sqrt(gm / r)
        for q in _all_values(m.S619):
            dry = i["md"] + q
            loaded = dry * math.exp(dv / u)
            assert loaded - dry == pytest.approx(dry * math.expm1(dv / u), rel=1e-12)
            if q == 0.0:
                assert loaded - dry == pytest.approx(dg.gold_for(lf.STRUCTURES["S619"], i), rel=1e-9)


def test_s620_the_spheres_clear_each_other_and_the_stiffness_is_the_second_derivative_of_the_energy():
    for i in _instances("S620"):
        arm, small = i["l"] * 1e-2, i["m"] * 1e-3
        big_radius = (3.0 * i["M"] / (4.0 * math.pi * RHO_LEAD)) ** (1.0 / 3.0)
        small_radius = (3.0 * small / (4.0 * math.pi * RHO_LEAD)) ** (1.0 / 3.0)
        for q in _all_values(m.S620):
            dist = i["D"] * 1e-2 + q * 1e-3
            assert dist - arm - big_radius - small_radius > 4e-3  # metres of clear gap

            def energy(theta, dist=dist):
                total = 0.0
                for s in (1.0, -1.0):
                    x, y = s * arm * math.cos(theta), s * arm * math.sin(theta)
                    for bx in (dist, -dist):
                        total -= i["G"] * i["M"] * small / math.hypot(bx - x, y)
                return total

            h = 2e-3
            numeric = (energy(h) - 2.0 * energy(0.0) + energy(-h)) / h ** 2
            closed = 2.0 * i["G"] * i["M"] * small * dist * arm * (1.0 / (dist - arm) ** 3 - 1.0 / (dist + arm) ** 3)
            assert numeric == pytest.approx(closed, rel=1e-4)
            assert closed > 0.0  # the pulls stiffen the pendulum
        assert dg.gold_for(lf.STRUCTURES["S620"], i) < 2.0 * math.pi * math.sqrt(2.0 * small * arm ** 2 / i["kap"]) / 60.0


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
        'S611': 'the planned turn of the plane has been enlarged, the speed still to be kept unchanged, its angle larger by',
        'S612': 'the platform has been carried higher up the tower by its lift, the pendulum still standing on it, its height greater by',
        'S613': 'the sample holder has been moved out along the arm and clamped again, its distance from the axis greater by',
        'S614': 'the jack under the lead sphere has been lowered, the sphere staying directly beneath, the distance between the centres greater by',
        'S615': 'the upper sensor has been slid up the mast, still directly above the lower one, the baseline longer by',
        'S616': 'the spring of the launcher has been pressed in further by its motor, the canister still on it, its compression greater by',
        'S617': 'both large spheres have been slid outward along their slides, each still on its line, the distance to the small spheres greater by',
        'S618': 'the planned pointing of the burn has been swung farther from the direction of flight, its size kept, its angle wider by',
        'S619': 'a further instrument has been bolted onto the probe, its tanks still empty, its dry mass heavier by',
        'S620': 'both large spheres have been slid outward along the line, one on each side, their distance from the fibre greater by',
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
    spec = SPECS["S614"]
    assert "reversal_free" in spec_cert("S614", with_pair(spec, 1, d_attach="On an earlier day, for one run, the lead sphere had been lowered on its jack and then raised again, its depth below it greater by"))["failed"]
    assert "consequence_free" in spec_cert("S614", with_pair(spec, 0, r_attach="the jack under the lead sphere has been lowered, so that the pull is weaker, the distance between the centres greater by"))["failed"]
    assert "marker_free" in spec_cert("S614", with_pair(spec, 0, d_attach="the sit-stand desk that is idle by the wall has been raised, its height greater by"))["failed"]
    assert "remoteness_free_d" in spec_cert("S614", with_pair(spec, 0, d_attach="the sit-stand desk in the next room has been raised, its height greater by"))["failed"]


def test_a_co_present_d_on_the_target_and_a_same_object_d_without_a_time_anchor_are_rejected():
    spec = SPECS["S614"]
    assert "d_not_on_target" in spec_cert("S614", with_pair(spec, 0, d_attach="the jack under the lead sphere has been lowered by hand, its height lower by"))["failed"]
    assert "d_not_on_target" in spec_cert("S614", with_pair(spec, 1, d_attach="Before the weighing starts, the lead sphere had been lowered on its jack, its depth below it greater by"))["failed"]
    assert "d0_refers_to_scene_object" in spec_cert("S614", dataclasses.replace(spec, scene_refs=("sofa",)))["failed"]


def test_a_changed_value_set_breaks_hygiene():
    s614 = SPECS["S614"]
    assert "value_hygiene" in spec_cert("S614", dataclasses.replace(s614, values=(5.0, 8.0, 30.0)))["failed"]  # 30.0 cm is the distance stated in the base text


def test_c_expressions_that_keep_their_quantity_and_k_values_outside_the_regime_are_rejected():
    for sid in C_SIDS:
        spec = SPECS[sid]
        broken = dataclasses.replace(spec.cancelling, spec=dataclasses.replace(spec.cancelling.spec, expr_with_q=f"({spec.cancelling.spec.expr_with_q})*(1+q)"))
        assert not spec_cert(sid, dataclasses.replace(spec, cancelling=broken))["passed"]
    s611, s616 = SPECS["S611"], SPECS["S616"]
    wide = dataclasses.replace(s611.conditional, spec=dataclasses.replace(s611.conditional.spec, values=(7200.0, 7600.0, 8000.0)))
    assert not spec_cert("S611", dataclasses.replace(s611, conditional=wide))["passed"]  # radii beyond the orbit of 7000 km
    down = dataclasses.replace(s616.conditional, spec=dataclasses.replace(s616.conditional.spec, values=(100.0, 120.0, 150.0)))
    assert not spec_cert("S616", dataclasses.replace(s616, conditional=down))["passed"]  # tilts below the horizontal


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
    assert set(m.NO_C) == set(SIDS) - set(C_SIDS) and set(m.NO_K) == set(SIDS) - set(K_SIDS) and not m.INFEASIBLE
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
    assert re.search(r"has not started|has not been (launched|fuelled)", context), context
    for pair in spec.pairs:
        sentence = r2.pair_sentence(pair, "R", spec.values[0], spec.unit).lower()
        assert re.search(r"^during the session, before the .+ (starts|is launched|is fuelled),", sentence), sentence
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
