"""Tests for the M500 phase 4 batch b18 (S571 to S580, particle physics): the structures, their gold traces and their v2.1 role specs.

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
from physmon.benchmark.v2 import lib_m250p4_b18 as lf
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2
from physmon.benchmark.v2 import roles_m250p4_b18 as m
from physmon.benchmark.v2 import trace as tr

SPECS = m.SPECS
SIDS = sorted(SPECS)
ALL_IDS = [f"S{i}" for i in range(571, 581)]
LEVEL_COUNTS = {"introductory": 3, "intermediate": 3, "upper-university": 4}
RELATIONS = {"S571": 2, "S572": 2, "S573": 2, "S574": 3, "S575": 3, "S576": 3, "S577": 5, "S578": 4, "S579": 4, "S580": 4}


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
    assert all(lf.STRUCTURES[s].domain == "particle physics" for s in SIDS)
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
        if not info.name.startswith(("lib", "library")) or info.name == "lib_m250p4_b18":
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

LN2 = math.log(2.0)


def _s571(q: float) -> float:  # q h more planned data taking: events recorded, thousands (1 nb^-1 s^-1 times 1 nb is 1 per second)
    return 0.80 * (0.20 * 25.0) * (6.0 + q) * 3600.0 / 1e3


def _s572(q: float) -> float:  # q bar more pressure: lowest pion momentum times c, GeV
    dn = 4.5e-4 * (1.2 + q)
    return 0.13957 / math.sqrt((1.0 + dn) ** 2 - 1.0)


def _s573(q: float) -> float:  # q cm more tube: charge on the wire, picocoulombs
    pairs = 2.4e3 * (40.0 + q) / 26.0
    return 1e12 * 2.0e4 * pairs * 1.602e-19


def _s574(q: float) -> float:  # q m more flight path: delay of the kaon, nanoseconds
    def beta(m: float) -> float:
        return 3.0 / math.sqrt(3.0 ** 2 + m ** 2)

    return 1e9 * (15.0 + q) / 2.998e8 * (1.0 / beta(0.49368) - 1.0 / beta(0.13957))


def _s575(q: float) -> float:  # q cm more distance: radius of the ring, centimetres
    b = 1.5 / math.sqrt(1.5 ** 2 + 0.13957 ** 2)
    return (40.0 + q) * math.tan(math.acos(1.0 / (1.030 * b)))


def _s576(q: float) -> float:  # q mm more paddle: probability of no photoelectron
    return math.exp(-(2.0 * 1e3 * (4.0 + q) * 0.1) * 10.0 * 4.0e-4)  # MeV per cm times cm, in keV, times the yield and the fraction


def _s577(q: float) -> float:  # q d more exposure: interactions recorded, thousands
    flux = 6.0 * 9.0e19 / (4.0 * math.pi * 2500.0 ** 2)  # per cm^2 and second
    protons = 800.0 * 0.13 / 1.673e-27
    return 1e-3 * 0.70 * flux * 6.0e-43 * protons * (5.0 + q) * 86400.0


def _s578(q: float) -> float:  # q microseconds more window: decays registered, thousands
    stops = 150.0 * 2.0 * 3600.0
    return 1e-3 * 0.60 * stops * (math.exp(-0.40 / 2.197) - math.exp(-(0.40 + 2.0 + q) / 2.197))


def _s579(q: float) -> float:  # q degrees farther round for the arm: kinetic energy of the recoil proton, MeV
    t, m = 6000.0, 938.27
    pc = math.sqrt(t * (t + 2.0 * m))
    pk = pc * math.cos(math.radians(20.0 + q))
    return 2.0 * m * pk ** 2 / ((t + 2.0 * m) ** 2 - pk ** 2)


def _s580(q: float) -> float:  # q m farther back for the calorimeter plane: separation of the showers, centimetres
    energy = 2000.0 + 134.98
    half = math.asin(134.98 / energy)
    return 100.0 * 2.0 * (3.0 + q) * math.tan(half)


# the answer with the role quantity q in the R role (display unit of q), instance 0
R_FORMS = {"S571": _s571, "S572": _s572, "S573": _s573, "S574": _s574, "S575": _s575, "S576": _s576, "S577": _s577, "S578": _s578, "S579": _s579, "S580": _s580}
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


def test_s571_the_production_rate_is_luminosity_times_cross_section_and_the_units_convert_exactly():
    for i in _instances("S571"):
        lum_cm = i["L"] * 1e33  # one per nanobarn per second is 1e33 per square centimetre per second
        sigma_cm = i["sg"] * 1e-33  # one nanobarn is 1e-33 square centimetres
        rate = lum_cm * sigma_cm  # events produced per second
        assert rate == pytest.approx(i["L"] * i["sg"], rel=1e-12) and 0.5 < rate < 50.0
        assert dg.gold_for(lf.STRUCTURES["S571"], i) == pytest.approx(1e-3 * i["eps"] * rate * i["t"] * 3600.0, rel=1e-9)
        assert 0.0 < i["eps"] < 1.0


def test_s572_the_pion_speed_equals_the_speed_of_light_in_the_gas_at_the_threshold_and_the_index_stays_near_one():
    for i in _instances("S572"):
        for q in (0.0, _longest(m.S572)):
            n = 1.0 + i["kn"] * (i["P"] + q)
            assert n - 1.0 < 2e-3  # a gas, not a liquid
            threshold = i["mc2"] * 1e-3 / math.sqrt(n * n - 1.0)  # GeV
            beta = threshold / math.hypot(threshold, i["mc2"] * 1e-3)
            assert beta * n == pytest.approx(1.0, rel=1e-12)  # the pion's speed is c/n exactly at the threshold
            above = 1.2 * threshold
            assert above / math.hypot(above, i["mc2"] * 1e-3) * n > 1.0  # more momentum gives light
            below = 0.8 * threshold
            assert below / math.hypot(below, i["mc2"] * 1e-3) * n < 1.0  # less gives none
            if q == 0.0:
                assert dg.gold_for(lf.STRUCTURES["S572"], i) == pytest.approx(threshold, rel=1e-9)
        assert i["mc2"] == pytest.approx(139.57, rel=1e-3)  # the charged-pion rest energy


def test_s573_the_pairs_and_the_charge_are_those_of_a_minimum_ionising_track_in_argon():
    for i in _instances("S573"):
        deposit_ev = i["dE"] * 1e3 * i["x"]  # eV along the whole tube
        pairs = deposit_ev / i["W"]
        assert 1000.0 < pairs < 10000.0  # a few thousand ion pairs along tens of centimetres
        assert i["dE"] == pytest.approx(2.4, rel=0.25) and i["W"] == pytest.approx(26.0, rel=0.15)  # argon: about 2.4 keV/cm and 26 eV per pair
        assert dg.gold_for(lf.STRUCTURES["S573"], i) == pytest.approx(1e12 * i["G"] * pairs * i["e"], rel=1e-9)
        assert i["e"] == pytest.approx(1.602176634e-19, rel=1e-3)
        for q in (0.0, _longest(m.S573)):
            assert 1.0 < 1e12 * i["G"] * i["dE"] * 1e3 * (i["x"] + q) / i["W"] * i["e"] < 100.0  # picocoulombs: a measurable signal


def test_s574_the_kaon_is_slower_the_delay_matches_the_series_and_the_momentum_is_far_above_the_rest_energies():
    for i in _instances("S574"):
        c = i["c"] * 1e3
        p = i["pc"]
        assert i["mpi"] == pytest.approx(139.57, rel=1e-3) and i["mK"] == pytest.approx(493.68, rel=1e-3)
        pi, kaon = math.hypot(p, i["mpi"] * 1e-3), math.hypot(p, i["mK"] * 1e-3)
        assert p / kaon < p / pi < 1.0  # the kaon is the slower
        delay = 1e9 * i["L"] / c * (kaon / p - pi / p)
        assert dg.gold_for(lf.STRUCTURES["S574"], i) == pytest.approx(delay, rel=1e-9)
        series = 1e9 * i["L"] / c * ((i["mK"] * 1e-3) ** 2 - (i["mpi"] * 1e-3) ** 2) / (2.0 * p * p)  # first order in (m/p)^2
        assert delay == pytest.approx(series, rel=2e-2)
        assert 0.1 < delay < 5.0  # nanoseconds: a measurable delay
        assert i["mK"] * 1e-3 < 0.25 * p  # the momentum is far above the rest energies: relativistic motion


def test_s575_the_cone_satisfies_the_wavefront_condition_and_the_pion_is_well_above_the_threshold():
    for i in _instances("S575"):
        mc2 = i["mc2"] * 1e-3
        beta = i["pc"] / math.hypot(i["pc"], mc2)
        assert i["n"] * beta > 1.02  # clearly above threshold
        assert i["pc"] > 1.5 * mc2 / math.sqrt(i["n"] ** 2 - 1.0)  # clearly above the threshold momentum
        cos_theta = 1.0 / (i["n"] * beta)
        theta = math.acos(cos_theta)
        assert (1.0 / i["n"]) == pytest.approx(beta * math.cos(theta), rel=1e-12)  # light travels c/n t, the pion beta c t cos(theta) along the cone
        assert dg.gold_for(lf.STRUCTURES["S575"], i) == pytest.approx(i["d"] * math.tan(theta), rel=1e-9)
        assert 0.1 < theta < 0.6  # radians


def test_s576_the_mean_photoelectrons_are_in_the_stated_range_and_the_poisson_sum_of_all_counts_is_one():
    for i in _instances("S576"):
        for q in (0.0, _longest(m.S576)):
            mean = i["dE"] * 1e3 * (i["x"] + q) * 0.1 * i["Y"] * i["f"]
            assert 1.0 < mean < 12.0  # the paddle sometimes gives none, and the answer is not 0 or 1 to display accuracy
            counts = [math.exp(-mean) * mean ** k / math.factorial(k) for k in range(80)]
            assert sum(counts) == pytest.approx(1.0, rel=1e-12) and counts[0] == pytest.approx(math.exp(-mean), rel=1e-12)
            if q == 0.0:
                assert dg.gold_for(lf.STRUCTURES["S576"], i) == pytest.approx(counts[0], rel=1e-9)
        assert i["dE"] == pytest.approx(2.0, rel=0.12)  # about 2 MeV per centimetre in plastic scintillator


def test_s577_the_flux_is_the_emission_over_the_sphere_the_beam_is_not_weakened_and_the_counts_are_large():
    for i in _instances("S577"):
        emitted = i["nv"] * i["F"]
        assert emitted == pytest.approx(5.4e20, rel=0.4)  # a reactor of a few gigawatts: about 6 antineutrinos in each of about 2e20 fissions per second at most
        flux = emitted / (4.0 * math.pi * (i["d"] * 100.0) ** 2)  # per cm^2 and second
        protons = i["M"] * i["h"] / i["mp"]
        rate = flux * i["sg"] * protons
        assert 0.01 < rate < 5.0  # interactions per second
        sigma_macro = i["h"] * 0.86 / (i["mp"] * 1e3) * i["sg"]  # per cm, for a scintillator of density 0.86 g/cm^3
        assert sigma_macro * 100.0 < 1e-15  # over a metre of detector the interaction probability per antineutrino is tiny, so the beam is not weakened
        assert dg.gold_for(lf.STRUCTURES["S577"], i) == pytest.approx(1e-3 * i["eps"] * rate * i["t"] * 86400.0, rel=1e-9)
        assert i["mp"] == pytest.approx(1.6726e-27, rel=1e-3)


def test_s578_the_fraction_in_the_window_is_the_integral_of_the_decay_density_and_the_run_is_long_enough():
    for i in _instances("S578"):
        density = lambda t: math.exp(-t / i["tau"]) / i["tau"]  # noqa: E731 - decay probability density per microsecond
        for q in (0.0, _longest(m.S578)):
            lo, hi, steps = i["t0"], i["t0"] + i["w"] + q, 20000
            h = (hi - lo) / steps
            integral = h * (0.5 * density(lo) + sum(density(lo + k * h) for k in range(1, steps)) + 0.5 * density(hi))
            closed = math.exp(-lo / i["tau"]) - math.exp(-hi / i["tau"])
            assert integral == pytest.approx(closed, rel=1e-6) and 0.0 < closed < 1.0
            if q == 0.0:
                assert dg.gold_for(lf.STRUCTURES["S578"], i) == pytest.approx(1e-3 * i["eps"] * i["Rs"] * i["T"] * 3600.0 * closed, rel=1e-9)
        assert i["tau"] == pytest.approx(2.197, rel=2e-3)  # the mean lifetime of the muon at rest
        assert i["T"] * 3600.0 * 1e6 > 1e3 * i["tau"]  # the run is far longer than the window, as the problem says


def test_s579_the_recoil_conserves_energy_and_momentum_with_the_scattered_proton():
    for i in _instances("S579"):
        for q in (0.0, _longest(m.S579)):
            t, mass, phi = i["T"] * 1e3, i["m"], math.radians(i["th"] + q)  # MeV
            p = math.sqrt(t * (t + 2.0 * mass))
            tr = 2.0 * mass * (p * math.cos(phi)) ** 2 / ((t + 2.0 * mass) ** 2 - (p * math.cos(phi)) ** 2)
            qr = math.sqrt(tr * (tr + 2.0 * mass))  # recoil momentum times c
            scattered = (p - qr * math.cos(phi), -qr * math.sin(phi))  # momentum of the scattered beam proton
            e_scattered = math.hypot(scattered[0], scattered[1], mass)
            assert e_scattered + (tr + mass) == pytest.approx(t + 2.0 * mass, rel=1e-12)  # energy
            assert 0.0 < tr < t and phi < math.pi / 2.0
            if q == 0.0:
                assert dg.gold_for(lf.STRUCTURES["S579"], i) == pytest.approx(tr, rel=1e-9)
        assert i["m"] == pytest.approx(938.27, rel=1e-3)  # the proton rest energy


def test_s580_the_two_equal_photons_have_the_invariant_mass_of_the_pion_and_land_symmetrically():
    for i in _instances("S580"):
        mass, energy = i["m"] * 1e-3, i["T"] + i["m"] * 1e-3  # GeV
        momentum = math.sqrt(energy ** 2 - mass ** 2)
        half = math.asin(mass / energy)  # each photon makes this angle with the line of flight
        e_photon = energy / 2.0
        assert 2.0 * e_photon * math.cos(half) == pytest.approx(momentum, rel=1e-12)  # the longitudinal momenta add up to that of the pion
        opening = 2.0 * half
        assert math.sqrt(2.0 * e_photon * e_photon * (1.0 - math.cos(opening))) == pytest.approx(mass, rel=1e-12)  # the invariant mass of the pair is the pion mass
        assert i["m"] == pytest.approx(134.98, rel=2e-3)
        for q in (0.0, _longest(m.S580)):
            assert 100.0 * 2.0 * (i["d"] + q) * math.tan(half) > 3.0  # centimetres, resolvable showers
            if q == 0.0:
                assert dg.gold_for(lf.STRUCTURES["S580"], i) == pytest.approx(100.0 * 2.0 * i["d"] * math.tan(half), rel=1e-9)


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
        'S571': 'the planned period of data taking has been lengthened, with the luminosity staying at its constant value for the added time, by',
        'S572': 'more of the same gas has been let into the counter, the temperature and the volume staying as they are, bringing the pressure up by',
        'S573': 'a further length of the same tube, with the same gas and wire, has been joined on in line, lengthening the tube by',
        'S574': 'a further section of the same pipe has been joined on at the far end, the second counter being moved to the new end, lengthening the path by',
        'S575': 'the detector plane has been moved farther out along the line of the pion, the radiator staying where it is, by',
        'S576': 'a further plate of the same scintillator has been bonded on behind the paddle, in perfect optical contact with it, thickening the paddle by',
        'S577': 'the planned exposure has been lengthened, the fissions and the detector staying as they are, by',
        'S578': 'the closing of the window has been put later, its opening staying where it is, by',
        'S579': 'the detector arm has been swung farther away from the beam, the beam and the target staying where they are, by',
        'S580': 'the calorimeter plane has been moved farther out along the line of flight, the decay point staying where it is, by',
    }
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
    spec = SPECS["S571"]
    assert "reversal_free" in spec_cert("S571", with_pair(spec, 1, d_attach="On an earlier day, for one run, the period of data taking had been lengthened in the plan and then shortened again, to add"))["failed"]
    assert "consequence_free" in spec_cert("S571", with_pair(spec, 0, r_attach="the planned period of data taking has been lengthened, so that more events are recorded, to add"))["failed"]
    assert "marker_free" in spec_cert("S571", with_pair(spec, 0, d_attach="the timer of the hotplate that is idle has been wound on to add"))["failed"]
    assert "remoteness_free_d" in spec_cert("S571", with_pair(spec, 0, d_attach="the timer of the hotplate has been wound on in the next room to add"))["failed"]


def test_a_co_present_d_on_the_target_and_a_same_object_d_without_a_time_anchor_are_rejected():
    spec = SPECS["S571"]
    assert "d_not_on_target" in spec_cert("S571", with_pair(spec, 0, d_attach="the detector of the collider has been wound on to add"))["failed"]
    assert "d_not_on_target" in spec_cert("S571", with_pair(spec, 1, d_attach="Before the data taking starts, the period of data taking had been lengthened in the plan to add"))["failed"]
    assert "d0_refers_to_scene_object" in spec_cert("S571", dataclasses.replace(spec, scene_refs=("sofa",)))["failed"]


def test_a_changed_value_set_breaks_hygiene():
    s571 = SPECS["S571"]
    assert "value_hygiene" in spec_cert("S571", dataclasses.replace(s571, values=(2.5, 4.5, 6.0)))["failed"]  # 6 h is the planned time stated in the base text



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
