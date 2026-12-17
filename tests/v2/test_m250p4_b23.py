"""Tests for the M500 phase 4 batch b23 (S621 to S630, astrophysics: stellar luminosity, radiation pressure, the push-to-pull ratio behind the Eddington limit, the equilibrium temperature of a planet, the Doppler redshift): the structures, their gold traces and their v2.1 role specs.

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
from scipy.integrate import dblquad, quad
from scipy.optimize import minimize_scalar

import physmon.benchmark.v2 as v2pkg
from physmon.benchmark.v2 import certify as cf
from physmon.benchmark.v2 import design as dg
from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b23 as lf
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2
from physmon.benchmark.v2 import roles_m250p4_b23 as m
from physmon.benchmark.v2 import trace as tr

SPECS = m.SPECS
SIDS = sorted(SPECS)
ALL_IDS = [f"S{i}" for i in range(621, 631)]
LEVEL_COUNTS = {"introductory": 3, "intermediate": 3, "upper-university": 4}
RELATIONS = {"S621": 2, "S622": 2, "S623": 2, "S624": 3, "S625": 3, "S626": 3, "S627": 4, "S628": 4, "S629": 4, "S630": 4}
C_SIDS, K_SIDS = ["S625", "S626", "S627", "S629"], ["S628"]
SIGMA, C_LIGHT, G = 5.670e-8, 2.998e8, 6.674e-11
H_PLANCK, K_BOLTZMANN = 6.62607015e-34, 1.380649e-23  # exact SI values, for the independent check of Wien's constant only
ARCSEC = math.pi / 648000.0
REL = {sid: 2e-6 if sid == "S622" else 1e-9 for sid in ALL_IDS}  # S622: the graph subtracts two nearly equal frequencies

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
    assert all(lf.STRUCTURES[s].domain == "astrophysics" for s in SIDS)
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
        if not info.name.startswith(("lib", "library")) or info.name == "lib_m250p4_b23":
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


def _s621(q: float) -> float:  # q W more heater power: peak wavelength, micrometres
    t = ((80.0 + q) / (4.0 * math.pi * 0.005 ** 2 * SIGMA)) ** 0.25
    return 1e6 * 2.898e-3 / t


def _s622(q: float) -> float:  # q mm/s faster carriage: beat frequency, kilohertz
    v = (120.0 + q) * 1e-3
    return 1e-3 * 2.0 * v * 473.6e12 / (C_LIGHT + v)


def _s623(q: float) -> float:  # q degrees more tilt: rise of the reading, micrograms
    return 1e9 * 2.0 * 5.0 * math.cos(math.radians(30.0 + q)) / C_LIGHT / 9.81


def _s624(q: float) -> float:  # q cm farther radiometer: absorbed power, milliwatts
    d = (80.0 + q) * 1e-2
    return 1e3 * SIGMA * 2000.0 ** 4 * (0.005 / d) ** 2 * 1.00e-4


def _s625(q: float) -> float:  # q cm farther ball: steady temperature, kelvin
    return 1600.0 * math.sqrt(0.0100 / (2.0 * (40.0 + q) * 1e-2))


def _s626(q: float) -> float:  # q g more craft: ratio of push to pull
    return (2.0 * 3.828e26 * 32.0 / (4.0 * math.pi * C_LIGHT)) / (G * 1.989e30 * (150.0 + q) * 1e-3)


def _s627(q: float) -> float:  # q mm longer lever arm: turn of the vane, milliradians
    kappa = 4.0 * math.pi ** 2 * 40.0e-7 / 120.0 ** 2
    return 1e3 * 2.0 * 0.800 / C_LIGHT * (25.0 + q) * 1e-3 / kappa


def _s628(q: float) -> float:  # q cm wider stop: power at the detector, femtowatts
    dist = 1.496e11 / (6.25e-3 * ARCSEC)
    area = math.pi * (((40.0 + q) * 1e-2) ** 2 - 0.12 ** 2) / 4.0
    return 1e15 * 0.80 * 2.0e26 / (4.0 * math.pi * dist ** 2) * area


def _s629(q: float) -> float:  # q K hotter sphere: angle of the thread, microradians
    push = SIGMA * (1800.0 + q) ** 4 * (0.0100 / 0.100) ** 2 * math.pi * 0.002 ** 2 / C_LIGHT
    return 1e6 * math.atan(push / (20.0e-6 * 9.81))


def _s630(q: float) -> float:  # q degrees more incidence: separation of the two lines, seconds of arc
    n, lam = 1800.0e3, 656.47e-9
    shifted = lam * (1.0 + 150.0 / 2.998e5)
    sin_a = math.sin(math.radians(20.0 + q))
    return (math.asin(n * shifted - sin_a) - math.asin(n * lam - sin_a)) / ARCSEC


# the answer with the role quantity q in the R role (display unit of q), instance 0
R_FORMS = {"S621": _s621, "S622": _s622, "S623": _s623, "S624": _s624, "S625": _s625, "S626": _s626, "S627": _s627, "S628": _s628, "S629": _s629, "S630": _s630}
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


def test_composition_four_c_one_k_and_the_recorded_absences(certs):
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


def _cap_irradiance(a: float, d: float) -> float:
    """Irradiance, per unit exitance, on a small surface facing a uniform Lambertian sphere of radius a at the distance d: the radiance
    (exitance over pi) times cos(theta) integrated over the visible cap."""

    cap = math.asin(a / d)
    value, _ = dblquad(lambda th, ph: math.cos(th) * math.sin(th) / math.pi, 0.0, 2.0 * math.pi, 0.0, cap, epsabs=0.0, epsrel=1e-11)
    return value


def test_s621_wien_constant_and_the_temperature_range():
    # the stated b agrees with the peak of Planck's law in wavelength to the stated digits
    x = minimize_scalar(lambda y: -(y ** 5 / math.expm1(y)), bounds=(3.0, 7.0), method="bounded", options={"xatol": 1e-12}).x
    b_planck = H_PLANCK * C_LIGHT / (K_BOLTZMANN * x)
    assert b_planck == pytest.approx(2.898e-3, rel=2e-4)
    for i in _instances("S621"):
        for q in _all_values(m.S621):
            p = i["P"] + q
            t = (p / (4.0 * math.pi * (i["a"] * 1e-3) ** 2 * i["sigma"])) ** 0.25
            assert 1000.0 < t < 2500.0  # a glowing sphere, far above the cold walls
            assert 4.0 * math.pi * (i["a"] * 1e-3) ** 2 * i["sigma"] * t ** 4 == pytest.approx(p, rel=1e-12)
            assert (77.0 / t) ** 4 < 1e-5  # even walls at the temperature of liquid nitrogen would return a negligible share


def test_s622_the_mirror_doppler_formula_and_the_beat_close_to_two_v_f_over_c():
    for i in _instances("S622"):
        f = i["f"] * 1e12
        for q in _all_values(m.S622):
            v = (i["v"] + q) * 1e-3
            beta = v / i["c"]
            # the returned frequency is the frequency seen by the moving mirror, f (1 - beta)/sqrt(1 - beta^2), sent back from a source
            # receding at v, times sqrt(1 - beta^2)/(1 + beta) once more: f (1 - beta)/(1 + beta) = f (c - v)/(c + v)
            seen = f * (1.0 - beta) / math.sqrt(1.0 - beta * beta)
            returned = seen * math.sqrt(1.0 - beta * beta) / (1.0 + beta)
            assert returned == pytest.approx(f * (i["c"] - v) / (i["c"] + v), rel=1e-14)
            beat = 2.0 * v * f / (i["c"] + v)
            assert beat == pytest.approx(2.0 * v * f / i["c"], rel=1e-8)  # very nearly 2 v f/c
            assert 1e5 < beat < 1e6  # some hundreds of kilohertz: a fast photodiode follows it


def test_s623_the_force_is_the_change_of_the_vertical_momentum_of_the_beam():
    for i in _instances("S623"):
        for q in _all_values(m.S623):
            th = math.radians(i["th"] + q)
            assert th < math.radians(60.0)
            down_in, down_out = -i["P"] / i["c"] * math.cos(th), i["P"] / i["c"] * math.cos(th)
            assert down_out - down_in == pytest.approx(2.0 * i["P"] * math.cos(th) / i["c"], rel=1e-12)
        assert dg.gold_for(lf.STRUCTURES["S623"], i) == pytest.approx(1e9 * 2.0 * i["P"] * math.cos(math.radians(i["th"])) / i["c"] / i["g"], rel=1e-9)


def test_s624_the_irradiance_of_a_uniform_sphere_is_exactly_its_exitance_times_a_over_d_squared():
    for i in _instances("S624"):
        a = i["a"] * 1e-3
        for q in _all_values(m.S624):
            d = (i["d"] + q) * 1e-2
            assert _cap_irradiance(a, d) == pytest.approx((a / d) ** 2, rel=1e-8)
            assert math.sqrt(i["A"] * 1e-4) < 0.02 * d  # the disc is small beside its distance


def test_s625_the_ball_radius_cancels_and_the_parallel_beam_is_a_fine_idealisation():
    c = m.S625.cancelling
    for i in _instances("S625"):
        a = i["a"] * 1e-2
        for q in _all_values(m.S625):
            d = (i["d"] + q) * 1e-2
            temps = []
            for radius in (*c.spec.values, *c.heldout_values):
                s = radius * 1e-3
                absorbed = 4.0 * math.pi * a * a * SIGMA * i["Ts"] ** 4 / (4.0 * math.pi * d * d) * math.pi * s * s
                temps.append((absorbed / (4.0 * math.pi * s * s * SIGMA)) ** 0.25)
                assert s < 0.05 * d
            assert max(temps) == pytest.approx(min(temps), rel=1e-12)
            assert temps[0] == pytest.approx(i["Ts"] * math.sqrt(a / (2.0 * d)), rel=1e-12)
            # the exact share of a black ball (its scalar irradiance, the solid angle of the source) differs from the parallel beam by < 0.1%
            solid = 2.0 * math.pi * (1.0 - math.sqrt(1.0 - (a / d) ** 2))
            assert abs(solid / math.pi / (a / d) ** 2 - 1.0) < 1e-3


def test_s626_the_distance_cancels_from_the_ratio_and_the_push_is_twice_the_momentum_flux():
    c = m.S626.cancelling
    for i in _instances("S626"):
        for q in _all_values(m.S626):
            mass = (i["m"] + q) * 1e-3
            ratios = []
            for au in (*c.spec.values, *c.heldout_values):
                r = au * 1.496e11
                push = 2.0 * i["L"] / (4.0 * math.pi * r * r) / i["c"] * i["A"]
                pull = i["G"] * i["M"] * mass / (r * r)
                ratios.append(push / pull)
            assert max(ratios) == pytest.approx(min(ratios), rel=1e-12)
            assert 0.1 < ratios[0] < 1.0  # the Sun still wins: the craft is bound
            if q == 0.0:
                assert ratios[0] == pytest.approx(dg.gold_for(lf.STRUCTURES["S626"], i), rel=1e-9)


def test_s627_the_spot_area_cancels_and_the_turn_stays_small():
    c = m.S627.cancelling
    for i in _instances("S627"):
        kappa = 4.0 * math.pi ** 2 * i["I"] * 1e-7 / i["T"] ** 2
        for q in _all_values(m.S627):
            arm = (i["b"] + q) * 1e-3
            angles = []
            for spot in (*c.spec.values, *c.heldout_values):
                pressure = 2.0 * (i["P"] * 1e-3 / (spot * 1e-6)) / i["c"]
                angles.append(pressure * spot * 1e-6 * arm / kappa)
            assert max(angles) == pytest.approx(min(angles), rel=1e-12)
            assert angles[0] < 0.03  # radians: a small turn, the beam still square on to within a few hundredths
            assert math.cos(angles[0]) > 0.999


def test_s628_the_mirror_wider_than_every_opening_and_the_k_law_outside():
    k = m.S628.conditional
    for i in _instances("S628"):
        widest = i["D"] + max((*m.S628.values, *m.S628.heldout_values))
        assert min((*k.spec.values, *k.heldout_values)) > widest  # every K mirror takes every opening of the R cells too
        dist = i["au"] / math.tan(i["p"] * 1e-3 * ARCSEC)
        assert dist == pytest.approx(i["au"] / (i["p"] * 1e-3 * ARCSEC), rel=1e-12)  # small angle
        assert 1.0e18 < dist < 1.0e19  # a hundred to some hundreds of parsecs
        intensity = i["L"] / (4.0 * math.pi * dist ** 2)
        gold = dg.gold_for(lf.STRUCTURES["S628"], i)
        for mirror in (*k.spec.values, *k.heldout_values):
            limited = 1e15 * i["tau"] * intensity * math.pi * (min(mirror, i["D"]) ** 2 - i["Ds"] ** 2) * 1e-4 / 4.0
            assert limited == pytest.approx(gold, rel=1e-9)  # the stop limits the beam
            rim = 1e15 * i["tau"] * intensity * math.pi * ((mirror * 1e-2) ** 2 - (i["Ds"] * 1e-2) ** 2) / 4.0
            assert abs(rim - gold) > 0.01 * gold  # the out-of-regime law is far from the gold
        assert k.spec.counter_regime_value < i["D"]


def test_s629_the_net_flux_of_a_sphere_the_reflecting_bead_and_the_thread_length_cancel():
    c = m.S629.cancelling
    for i in _instances("S629"):
        a, d, s = i["a"] * 1e-2, i["d"] * 1e-2, i["s"] * 1e-3
        assert _cap_irradiance(a, d) == pytest.approx((a / d) ** 2, rel=1e-8)  # the net flux at the bead, exactly
        # a specular sphere in a parallel beam: the momentum given back by the reflected rays integrates to zero along the beam,
        # so the force is that of a black disc of the same cross-section
        back, _ = quad(lambda t: math.cos(2.0 * t) * 2.0 * math.sin(t) * math.cos(t), 0.0, math.pi / 2.0, epsabs=1e-14, epsrel=0.0)
        assert abs(back) < 1e-12
        for q in _all_values(m.S629):
            push = SIGMA * (i["Ts"] + q) ** 4 * (a / d) ** 2 * math.pi * s * s / i["c"]
            angles = []
            for length in (*c.spec.values, *c.heldout_values):
                ell = length * 1e-2
                angles.append(math.atan2(push * ell, i["m"] * 1e-6 * i["g"] * ell))
            assert max(angles) == pytest.approx(min(angles), rel=1e-12)
            assert angles[0] < 1e-5  # radians: the bead hardly moves
            if q == 0.0:
                assert 1e6 * angles[0] == pytest.approx(dg.gold_for(lf.STRUCTURES["S629"], i), rel=1e-9)


def test_s630_the_first_order_exists_and_the_doppler_formula_is_good_to_the_displayed_digits():
    for i in _instances("S630"):
        lam = i["lam"] * 1e-9
        beta_v = i["v"] / i["c"]
        shift_first = lam * beta_v
        shift_exact = lam * (math.sqrt((1.0 + beta_v) / (1.0 - beta_v)) - 1.0)
        assert abs(shift_exact - shift_first) / shift_first < 1e-3
        for q in _all_values(m.S630):
            sin_a = math.sin(math.radians(i["al"] + q))
            for wavelength in (lam, lam * (1.0 + beta_v)):
                s = i["N"] * 1e3 * wavelength - sin_a
                assert -0.95 < s < 0.95  # the first order leaves the grating, away from grazing
            if q == 0.0:
                b1 = math.asin(i["N"] * 1e3 * lam - sin_a)
                b2 = math.asin(i["N"] * 1e3 * lam * (1.0 + beta_v) - sin_a)
                assert (b2 - b1) / ARCSEC == pytest.approx(dg.gold_for(lf.STRUCTURES["S630"], i), rel=1e-7)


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
        'S621': 'the controller of the heater has been turned up, the sphere still hanging at the centre, its output greater by',
        'S622': 'the motor controller of the carriage has been turned up, the carriage still running straight along the beam, its speed greater by',
        'S623': 'the beam has been tilted farther from the vertical by its steering optics, still meeting the mirror at its centre, its tilt greater by',
        'S624': 'the radiometer has been slid along the rail away from the sphere, its disc still facing it squarely, its distance greater by',
        'S625': 'the slider holding the ball has been moved along its rail away from the sphere, the ball still level with it, its distance greater by',
        'S626': "a further sensor has been bolted onto the frame of the craft, the sail itself unchanged, the craft's mass greater by",
        'S627': 'the beam has been moved out along the vane by its steering optics, still square on to it, its lever arm longer by',
        'S628': 'the adjustable stop in front of the primary mirror has been opened wider, still centred on the tube, its diameter greater by',
        'S629': 'the controller of the sphere has been turned up, the sphere still in its place, its surface temperature higher by',
        'S630': 'the grating has been turned on its mount, the light still meeting it in one plane, its angle of incidence greater by',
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
    spec = SPECS["S624"]
    assert "reversal_free" in spec_cert("S624", with_pair(spec, 1, d_attach="On an earlier day, for one run, the radiometer had been moved along its rail and then returned again, its distance from it greater by"))["failed"]
    assert "consequence_free" in spec_cert("S624", with_pair(spec, 0, r_attach="the radiometer has been slid along the rail, so that the power is weaker, its distance greater by"))["failed"]
    assert "marker_free" in spec_cert("S624", with_pair(spec, 0, d_attach="the hook on the pegboard that is idle by the bench has been moved up, its height greater by"))["failed"]
    assert "remoteness_free_d" in spec_cert("S624", with_pair(spec, 0, d_attach="the hook on the pegboard in the next room has been moved up, its height greater by"))["failed"]


def test_a_co_present_d_on_the_target_and_a_same_object_d_without_a_time_anchor_are_rejected():
    spec = SPECS["S624"]
    assert "d_not_on_target" in spec_cert("S624", with_pair(spec, 0, d_attach="the radiometer has been slid along the rail by hand, its distance greater by"))["failed"]
    assert "d_not_on_target" in spec_cert("S624", with_pair(spec, 1, d_attach="Before the recording starts, the radiometer had been moved along its rail, its distance from it greater by"))["failed"]
    assert "d0_refers_to_scene_object" in spec_cert("S624", dataclasses.replace(spec, scene_refs=("sofa",)))["failed"]


def test_a_changed_value_set_breaks_hygiene():
    s624 = SPECS["S624"]
    assert "value_hygiene" in spec_cert("S624", dataclasses.replace(s624, values=(17.0, 28.0, 80.0)))["failed"]  # 80 cm is the distance stated in the base text


def test_c_expressions_that_keep_their_quantity_and_k_values_outside_the_regime_are_rejected():
    for sid in C_SIDS:
        spec = SPECS[sid]
        broken = dataclasses.replace(spec.cancelling, spec=dataclasses.replace(spec.cancelling.spec, expr_with_q=f"({spec.cancelling.spec.expr_with_q})*(1+q)"))
        assert not spec_cert(sid, dataclasses.replace(spec, cancelling=broken))["passed"]
    s628 = SPECS["S628"]
    narrow = dataclasses.replace(s628.conditional, spec=dataclasses.replace(s628.conditional.spec, values=(25.0, 32.0, 38.0)))
    assert not spec_cert("S628", dataclasses.replace(s628, conditional=narrow))["passed"]  # mirrors no wider than the stop of 40 cm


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

