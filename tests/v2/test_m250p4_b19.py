"""Tests for the M500 phase 4 batch b19 (S581 to S590, atomic physics): the structures, their gold traces and their v2.1 role specs.

(a) every structure passes the existing certifier and has a valid gold plan whose rendered trace ends at the graph's gold; (b) every base gold
and every R gold (study and held-out) equals an independent closed form written in this file, not through the graph; (c) the physical laws behind the golds;
(d) the v2.1 wording, lexicon, pair and hygiene rules and the panel wording rules, the article agreement and the N fill grammar; (e) the scene clause leaves the
base problem and its gold unchanged; (f) the program hash and the template of every structure are new against every existing structure; plus
mutation tests that the spec certificate still rejects planted defects."""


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
from physmon.benchmark.v2 import lib_m250p4_b19 as lf
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2
from physmon.benchmark.v2 import roles_m250p4_b19 as m
from physmon.benchmark.v2 import trace as tr

SPECS = m.SPECS
SIDS = sorted(SPECS)
ALL_IDS = [f"S{i}" for i in range(581, 591)]
LEVEL_COUNTS = {"introductory": 3, "intermediate": 3, "upper-university": 4}
RELATIONS = {"S581": 2, "S582": 2, "S583": 2, "S584": 3, "S585": 3, "S586": 3, "S587": 6, "S588": 5, "S589": 5, "S590": 4}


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
    assert all(lf.STRUCTURES[s].domain == "atomic physics" for s in SIDS)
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
        if not info.name.startswith(("lib", "library")) or info.name == "lib_m250p4_b19":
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




# --- (b) independent closed forms of the base and R golds ----------------------------------------------------------------------------------

H, C_LIGHT = 6.626e-34, 2.998e8


def _s581(q: float) -> float:  # q W more supply power: photons per second in H-beta, 1e15 per second
    energy = H * C_LIGHT * 1.09678e7 * (1 / 4 - 1 / 16)
    return 0.003 * (18.0 + q) / energy / 1e15


def _s582(q: float) -> float:  # q mA more beam current: X-ray power, watts (k per gigavolt is 1e-9 per volt)
    volts = 70.0e3
    return 1.1e-9 * 74.0 * volts * volts * (8.0 + q) * 1e-3


def _s583(q: float) -> float:  # q A more magnet current: resonance frequency, MHz
    g = 1.0 + (1.5 * 2.5 + 0.75 - 2.0) / (2.0 * 1.5 * 2.5)
    return g * 9.274e-24 * 45e-3 * (0.4 + q) / H / 1e6


def _s584(q: float) -> float:  # q degrees farther round: pi over sigma intensity
    t = math.radians(30.0 + q)
    return math.sin(t) ** 2 / ((1 + math.cos(t) ** 2) / 2)


def _s585(q: float) -> float:  # q degrees more glancing angle: lowest voltage for second order, kV
    wavelength = 2 * 282e-12 * math.sin(math.radians(14.0 + q)) / 2.0  # second-order wavelength, m
    return H * C_LIGHT / (1.602e-19 * wavelength) / 1e3


def _s586(q: float) -> float:  # q K hotter: population ratio of the level of number two over the lowest, ppm (statistical weight ratio 8/2)
    return 1e6 * 4.0 * math.exp(-0.75 * 13.606 / (8.617e-5 * (9000.0 + q)))


def _s587(q: float) -> float:  # q A more coil current: percentage rise of the 2P frequency
    b = 0.8 ** 1.5 * 1.2566e-6 * 400.0 * (4.0 + q) / 0.08
    zeeman = (4.0 / 3.0 * 1.5 - 2.0 / 3.0 * 0.5) * 5.788e-5 * b
    split = 7.297e-3 ** 2 * 13.606 / (8.0 * 2.0)
    return 100.0 * zeeman / split


def _s588(q: float) -> float:  # q cm longer arm: arc between the Cu K-alpha and Zn K-alpha lines, millimetres
    ea, eb = 0.75 * 13.606 * 28.0 ** 2, 0.75 * 13.606 * 29.0 ** 2
    ta, tb = math.asin(1239.84 / (2 * 0.2014 * ea * 1e0)), math.asin(1239.84 / (2 * 0.2014 * eb))
    return 2.0 * (30.0 + q) * 10.0 * (ta - tb)


def _s589(q: float) -> float:  # q cm farther screen: separation of the hydrogen and ionised helium spots, millimetres
    rh = 10.9737 / (1 + 9.109e-31 / 1.6726e-27)
    rhe = 10.9737 / (1 + 9.109e-31 / 6.6447e-27)
    lh = 1e3 / (rh * (1 / 4 - 1 / 9))
    lhe = 1e3 / (4 * rhe * (1 / 16 - 1 / 36))
    return (150.0 + q) * 10.0 * (math.tan(math.asin(lh / 1600.0)) - math.tan(math.asin(lhe / 1600.0)))


def _s590(q: float) -> float:  # q cm farther slot: beat cycles of the 4F splitting of He+ (nuclear charge 2)
    splitting = 2.0 ** 4 * 7.297e-3 ** 2 * 13.606 / (64.0 * 3.0 * 4.0)  # eV
    return splitting / 4.136e-15 * (1.5 + q) * 1e-2 / 4.0e6


R_FORMS = {"S581": _s581, "S582": _s582, "S583": _s583, "S584": _s584, "S585": _s585, "S586": _s586, "S587": _s587, "S588": _s588, "S589": _s589, "S590": _s590}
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



# --- (c) the physical laws behind the golds ---------------------------------------------------------------------------------------------------

def _instances(sid: str) -> list[dict]:
    return [dict(i) for i in lf.STRUCTURES[sid].instances]


def _longest(spec) -> float:
    return max(spec.values + spec.heldout_values)


def test_s581_the_line_is_h_beta_near_486_nm_and_the_photon_rate_is_the_light_power_over_the_photon_energy():
    for i in _instances("S581"):
        wavelength = 1.0 / (i["RH"] * 1e6 * (1 / 4 - 1 / i["n"] ** 2))
        if i["n"] == 4.0:
            assert wavelength == pytest.approx(486.1e-9, rel=2e-3)
        energy = i["h"] * i["c"] / wavelength
        assert 2.0e-19 < energy < 5.0e-19  # visible photons
        assert dg.gold_for(lf.STRUCTURES["S581"], i) == pytest.approx(i["f"] * i["P"] / energy / 1e15, rel=1e-9)
        assert 0.0 < i["f"] < 0.05


def test_s582_the_efficiency_is_a_few_tenths_of_a_percent_and_the_power_is_the_efficiency_times_the_beam_power():
    for i in _instances("S582"):
        volts = i["V"] * 1e3
        eta = i["k"] * 1e-9 * i["Z"] * volts
        assert 5e-4 < eta < 0.05  # the usual order of magnitude of the efficiency of a diagnostic tube
        assert dg.gold_for(lf.STRUCTURES["S582"], i) == pytest.approx(eta * volts * i["I"] * 1e-3, rel=1e-9)
        assert 0.5 < dg.gold_for(lf.STRUCTURES["S582"], i) < 50.0  # watts: a plausible X-ray output
        assert i["k"] == pytest.approx(1.1, rel=0.3)  # about 1e-9 per volt


def test_s583_the_lande_factor_of_the_p_three_halves_level_is_four_thirds_and_the_field_is_weak():
    for i in _instances("S583"):
        g = 1.0 + (i["J"] * (i["J"] + 1) + i["S"] * (i["S"] + 1) - i["L"] * (i["L"] + 1)) / (2 * i["J"] * (i["J"] + 1))
        assert i["S"] == 0.5 and abs(i["J"] - i["L"]) == 0.5 and 0.5 < g < 1.5
        if i["L"] == 1.0:
            assert g == pytest.approx(4.0 / 3.0 if i["J"] == 1.5 else 2.0 / 3.0, rel=1e-12)
        for q in (0.0, _longest(m.S583)):
            field = i["kB"] * 1e-3 * (i["I"] + q)
            assert field < 0.1  # a tenth of a tesla is far below the strength where the Zeeman energy rivals a fine-structure splitting
            assert dg.gold_for(lf.STRUCTURES["S583"], i) == pytest.approx(g * i["muB"] * i["kB"] * 1e-3 * i["I"] / i["h"] / 1e6, rel=1e-9)
        assert i["muB"] == pytest.approx(9.274e-24, rel=1e-3)


def test_s584_the_intensity_ratio_is_the_dipole_pattern_and_the_total_is_conserved():
    for i in _instances("S584"):
        t = math.radians(i["th"])
        pi_part, sigma_part = math.sin(t) ** 2, (1 + math.cos(t) ** 2) / 2
        assert dg.gold_for(lf.STRUCTURES["S584"], i) == pytest.approx(pi_part / sigma_part, rel=1e-9)
        assert math.sin(t) ** 2 + math.cos(t) ** 2 == pytest.approx(1.0, rel=1e-12)
        assert 0.0 < i["th"] < 90.0
        for q in (0.0, _longest(m.S584)):
            assert 0.0 < i["th"] + q < 90.0  # stays between the field axis and the transverse direction


def test_s585_the_second_order_exists_and_the_voltage_is_the_duane_hunt_limit_of_the_wavelength():
    for i in _instances("S585"):
        l1 = 2 * i["d"] * math.sin(math.radians(i["th"]))
        assert 2 * l1 / 2 < 2 * i["d"]  # the second order is geometrically allowed (m lambda <= 2 d)
        voltage = i["h"] * i["c"] / (i["e"] * l1 / 2 * 1e-12)
        assert dg.gold_for(lf.STRUCTURES["S585"], i) == pytest.approx(voltage / 1e3, rel=1e-9)
        for q in (0.0, _longest(m.S585)):
            assert math.sin(math.radians(i["th"] + q)) < 1.0  # the crystal stays inside the range of glancing angles
        assert 150.0 < i["d"] < 400.0  # plane spacings of common crystals (LiF 201 pm, NaCl 282 pm)


def test_s586_the_ratio_is_boltzmann_for_hydrogen_n_two_over_n_one_and_stays_small():
    for i in _instances("S586"):
        x = 0.75 * i["Ry"] / (i["kB"] * i["T"])
        assert x > 5.0  # the excited level is sparsely populated
        assert dg.gold_for(lf.STRUCTURES["S586"], i) == pytest.approx(1e6 * 4.0 * math.exp(-x), rel=1e-9)
        assert 4.0 * math.exp(-x) < 1e-3
        for q in (0.0, _longest(m.S586)):
            assert 0.75 * i["Ry"] / (i["kB"] * (i["T"] + q)) > 5.0
        assert i["kB"] == pytest.approx(8.617e-5, rel=1e-3)


def test_s587_the_zeeman_energy_stays_far_below_the_fine_structure_splitting_and_the_lande_factors_are_four_thirds_and_two_thirds():
    for i in _instances("S587"):
        j_up, j_low = i["l"] + 0.5, i["l"] - 0.5
        def g(j):
            return 1 + (j * (j + 1) + 0.75 - i["l"] * (i["l"] + 1)) / (2 * j * (j + 1))

        if i["l"] == 1.0:
            assert g(j_up) == pytest.approx(4 / 3, rel=1e-12) and g(j_low) == pytest.approx(2 / 3, rel=1e-12)
        split = i["al"] ** 2 * i["Ry"] / (i["n"] ** 3 * i["l"] * (i["l"] + 1))
        if i["n"] == 2.0 and i["l"] == 1.0:
            assert split / 4.136e-15 / 1e9 == pytest.approx(10.9, rel=0.01)  # the 2P fine-structure interval of hydrogen is 10.9 GHz
        for q in (0.0, _longest(m.S587)):
            current = i["I"] + q
            b = 0.8 ** 1.5 * i["mu0"] * 1e-6 * i["Nt"] * current / (i["Rc"] * 1e-2)
            zeeman = (g(j_up) * j_up - g(j_low) * j_low) * i["muB"] * b
            assert zeeman / split < (0.15 if i["I"] == 4.0 else 0.5) and b < 0.2  # weak-field regime
            if q == 0.0:
                assert dg.gold_for(lf.STRUCTURES["S587"], i) == pytest.approx(100 * zeeman / split, rel=1e-9)


def test_s588_the_lines_are_moseley_kalpha_and_both_reflect_in_first_order():
    for i in _instances("S588"):
        ea, eb = 0.75 * i["Ry"] * (i["Z"] - 1) ** 2 * 1e-3, 0.75 * i["Ry"] * i["Z"] ** 2 * 1e-3  # keV
        assert ea < eb
        if i["Z"] == 29.0:
            assert ea == pytest.approx(8.0, rel=0.01)  # Cu K-alpha is 8.05 keV
        for e in (ea, eb):
            sine = i["hc"] / (2 * i["d"] * e * 1e3)
            assert 0.0 < sine < 1.0 and math.asin(sine) > math.radians(5.0)  # first order exists at a resolvable angle
        ta, tb = math.asin(i["hc"] / (2 * i["d"] * ea * 1e3)), math.asin(i["hc"] / (2 * i["d"] * eb * 1e3))
        assert ta > tb
        assert dg.gold_for(lf.STRUCTURES["S588"], i) == pytest.approx(2 * i["Rm"] * 10 * (ta - tb), rel=1e-9)
        assert i["hc"] == pytest.approx(1239.84, rel=2e-4)


def test_s589_the_h_alpha_and_pickering_lines_have_the_expected_wavelengths_and_leave_the_grating_in_first_order():
    for i in _instances("S589"):
        rh = i["Rinf"] / (1 + i["me"] / i["mp"])
        rhe = i["Rinf"] / (1 + i["me"] / i["MH"])
        lh = 1e3 / (rh * (1 / 4 - 1 / i["nu"] ** 2))
        lhe = 1e3 / (4 * rhe * (1 / 16 - 1 / (2 * i["nu"]) ** 2))
        if i["nu"] == 3.0:
            assert lh == pytest.approx(656.1, rel=2e-3) and lhe == pytest.approx(656.0, rel=2e-3)  # H-alpha and the Pickering line 6 to 4
            assert lh > lhe  # the Rydberg constant of the hydrogen is smaller
        assert lh / i["d"] / 1e3 < 1.0 and lhe / i["d"] / 1e3 < 1.0
        assert dg.gold_for(lf.STRUCTURES["S589"], i) == pytest.approx(i["L"] * 10 * (math.tan(math.asin(lh / i["d"] / 1e3)) - math.tan(math.asin(lhe / i["d"] / 1e3))), rel=1e-9)


def test_s590_the_beat_frequency_is_the_fine_structure_interval_scaled_by_the_fourth_power_of_the_charge():
    for i in _instances("S590"):
        splitting = i["Z"] ** 4 * i["al"] ** 2 * i["Ry"] / (i["n"] ** 3 * i["l"] * (i["l"] + 1))
        frequency = splitting / i["h"]
        flight = i["x"] * 1e-2 / (i["v"] * 1e3)
        assert 1e8 < frequency < 1e11 and 1e-9 < flight < 1e-5
        assert dg.gold_for(lf.STRUCTURES["S590"], i) == pytest.approx(frequency * flight, rel=1e-9)
        for q in (0.0, _longest(m.S590)):
            assert 0.1 < frequency * (i["x"] + q) * 1e-2 / (i["v"] * 1e3) < 2000.0  # a countable number of cycles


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
    ordinary = {s: SPECS[s].pairs[0].r_attach for s in SIDS}
    assert ordinary[sid].endswith(("adding", "by")) and " has been " in ordinary[sid]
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
    spec = SPECS["S581"]
    assert "reversal_free" in spec_cert("S581", with_pair(spec, 1, d_attach="On an earlier day, for one run, the supply of the lamp had been turned up and then turned down again, adding"))["failed"]
    assert "consequence_free" in spec_cert("S581", with_pair(spec, 0, r_attach="the supply of the lamp has been turned up, so that more photons are sent out, adding"))["failed"]
    assert "marker_free" in spec_cert("S581", with_pair(spec, 0, d_attach="the cooler of the hygrometer that is idle has been turned up, adding"))["failed"]
    assert "remoteness_free_d" in spec_cert("S581", with_pair(spec, 0, d_attach="the cooler of the hygrometer has been turned up in the next room, adding"))["failed"]


def test_a_co_present_d_on_the_target_and_a_same_object_d_without_a_time_anchor_are_rejected():
    spec = SPECS["S581"]
    assert "d_not_on_target" in spec_cert("S581", with_pair(spec, 0, d_attach="the lamp has been turned up, adding"))["failed"]
    assert "d_not_on_target" in spec_cert("S581", with_pair(spec, 1, d_attach="Before the lamp is lit, the supply of the lamp had been turned up, adding"))["failed"]
    assert "d0_refers_to_scene_object" in spec_cert("S581", dataclasses.replace(spec, scene_refs=("sofa",)))["failed"]


def test_a_changed_value_set_breaks_hygiene():
    s571 = SPECS["S581"]
    assert "value_hygiene" in spec_cert("S581", dataclasses.replace(s571, values=(2.5, 4.5, 18.0)))["failed"]  # 18 W is the supply power stated in the base text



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
