"""Tests for the M500 phase 4 batch b20 (S591 to S600, solid-state physics): the structures, their gold traces and their v2.1 role specs.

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
from physmon.benchmark.v2 import lib_m250p4_b20 as lf
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2
from physmon.benchmark.v2 import roles_m250p4_b20 as m
from physmon.benchmark.v2 import trace as tr

SPECS = m.SPECS
SIDS = sorted(SPECS)
ALL_IDS = [f"S{i}" for i in range(591, 601)]
LEVEL_COUNTS = {"introductory": 3, "intermediate": 3, "upper-university": 4}
RELATIONS = {"S591": 2, "S592": 2, "S593": 2, "S594": 3, "S595": 3, "S596": 3, "S597": 5, "S598": 5, "S599": 4, "S600": 5}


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
        if not info.name.startswith(("lib", "library")) or info.name == "lib_m250p4_b20":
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

KB, QE = 1.381e-23, 1.602e-19


def _vt(t: float) -> float:  # thermal voltage, volts
    return KB * t / QE


def _s591(q: float) -> float:  # q mA more current: Hall voltage, millivolts
    n = 5.0e15 * 1e6  # per cubic metre
    return 1e3 * (30.0 + q) * 1e-3 * 0.40 / (n * QE * 0.50e-3)


def _s592(q: float) -> float:  # q mV more forward voltage: diode current, microamperes
    return 1e6 * 20.0e-15 * (math.exp((0.550 + q * 1e-3) / _vt(300.0)) - 1.0)


def _s593(q: float) -> float:  # q K more bath temperature: resistance of the germanium element, kilohms
    t = 300.0 + q
    return 2.0 * math.exp(0.66 / (2.0 * 8.617e-5) * (1.0 / t - 1.0 / 290.0))


def _s594(q: float) -> float:  # q V more reverse bias: junction capacitance, picofarads
    na, nd, ni = 2.0e23, 1.0e22, 1.0e16  # per cubic metre
    eps = 11.7 * 8.854e-12
    vbi = _vt(300.0) * math.log(na * nd / ni ** 2)
    width = math.sqrt(2.0 * eps * (vbi + 2.0 + q) / QE * (1.0 / na + 1.0 / nd))
    return 1e12 * eps * 0.50e-6 / width


def _s595(q: float) -> float:  # q s more exposure: charge delivered, millicoulombs
    photons_per_second = 200e-6 / (6.626e-34 * 2.998e8 / 850e-9)
    return 1e3 * 0.80 * QE * photons_per_second * (30.0 + q)


def _s596(q: float) -> float:  # q A more coil current: Hall angle, degrees
    return math.degrees(math.atan(0.39 * 0.050 * (6.0 + q)))


def _s597(q: float) -> float:  # q K more stage temperature: built-in potential, volts
    t = 320.0 + q
    nc, nv = 2.8e19 * (t / 300.0) ** 1.5, 1.04e19 * (t / 300.0) ** 1.5  # per cubic centimetre
    ni2 = nc * nv * math.exp(-1.12 * QE / (KB * t))
    return _vt(t) * math.log(1.0e17 * 1.0e16 / ni2)


def _s598(q: float) -> float:  # q K more bath temperature: mean free path, nanometres
    t, n, m = 330.0 + q, 8.47e28, 9.109e-31
    rho = 17.2e-9 * t / 293.0
    tau = m / (n * QE ** 2 * rho)
    v_f = 1.055e-34 * (3.0 * math.pi ** 2 * n) ** (1.0 / 3.0) / m
    return 1e9 * v_f * tau


def _s599(q: float) -> float:  # q micrometres farther for the probe: excess at the probe, percent of that at the lit face
    diffusion = 450e-4 * _vt(300.0)
    length = math.sqrt(diffusion * 10e-6)
    return 100.0 * math.exp(-(150.0 + q) * 1e-6 / length)


def _s600(q: float) -> float:  # q mm farther for the collector: full width at half maximum, millimetres
    speed = 0.19 * 20.0 / 25e-3
    time = (5.0 + q) * 1e-3 / speed
    diffusion = 0.19 * _vt(300.0)
    sigma = math.sqrt(2.0 * diffusion * time)
    return 1e3 * 2.0 * math.sqrt(2.0 * math.log(2.0)) * sigma


# the answer with the role quantity q in the R role (display unit of q), instance 0
R_FORMS = {"S591": _s591, "S592": _s592, "S593": _s593, "S594": _s594, "S595": _s595, "S596": _s596, "S597": _s597, "S598": _s598, "S599": _s599, "S600": _s600}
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


def test_composition_one_c_one_k_and_the_recorded_absences(certs):
    assert [s for s in SIDS if SPECS[s].cancelling is not None] == ["S596"]
    assert [s for s in SIDS if SPECS[s].conditional is not None] == ["S595"]
    for sid in SIDS:
        assert (SPECS[sid].cancelling is None) == (sid in m.NO_C) and (SPECS[sid].conditional is None) == (sid in m.NO_K)
    assert set(m.K_KINDS) == {"S595"} and not m.INFEASIBLE
    assert SPECS["S596"].cancelling.familiarity == "standard"
    k = SPECS["S595"].conditional
    assert k.k_out.feasible is False and not k.k_out.values





# --- (c) the physical laws behind the golds ---------------------------------------------------------------------------------------------------

def _instances(sid: str) -> list[dict]:
    return [dict(i) for i in lf.STRUCTURES[sid].instances]


def _longest(spec) -> float:
    return max(spec.values + spec.heldout_values)


def test_s591_the_hall_voltage_is_the_force_balance_of_one_kind_of_carrier_and_the_plate_stays_extrinsic():
    for i in _instances("S591"):
        n = i["ND"] * 1e6
        for q in (0.0, _longest(m.S591)):
            current = (i["I"] + q) * 1e-3
            width = 4e-3  # any width: the drift speed falls as the width grows and the Hall voltage is the field times the width
            drift = current / (width * i["t"] * 1e-3) / (n * i["e"])
            assert 1e3 * drift * i["B"] * width == pytest.approx(1e3 * current * i["B"] / (n * i["e"] * i["t"] * 1e-3), rel=1e-12)
            assert 1.0 < 1e3 * drift * i["B"] * width < 300.0  # millivolts: an ordinary Hall signal
        assert i["ND"] > 1e5 * 1.0e10  # far above the intrinsic density of silicon at room temperature, so the electrons are the only carriers
        assert i["e"] == pytest.approx(1.602176634e-19, rel=1e-3)


def test_s592_the_diode_is_far_into_forward_conduction_and_the_current_stays_small():
    for i in _instances("S592"):
        vt = i["kB"] * i["T"] / i["e"]
        for q in (0.0, _longest(m.S592)):
            v = i["V"] + q * 1e-3
            assert v / vt > 15.0  # the minus one of the diode law is below a millionth of the exponential
            current = i["Is"] * 1e-15 * math.expm1(v / vt)
            assert 1e-6 < current < 5e-3  # amperes: small enough that the bulk and lead resistance stay negligible
        assert dg.gold_for(lf.STRUCTURES["S592"], i) == pytest.approx(1e6 * i["Is"] * 1e-15 * math.expm1(i["V"] / vt), rel=1e-9)


def test_s593_the_element_follows_the_boltzmann_factor_of_half_the_gap_and_falls_when_warmed():
    for i in _instances("S593"):
        golds = []
        for q in (0.0, *m.S593.values):
            t = i["T"] + q
            ratio_density = math.exp(-i["Eg"] / (2.0 * i["kB"] * t)) / math.exp(-i["Eg"] / (2.0 * i["kB"] * i["T0"]))
            golds.append(i["R0"] / ratio_density)  # resistance inversely proportional to the intrinsic density at fixed mobility
        assert golds == sorted(golds, reverse=True)
        assert dg.gold_for(lf.STRUCTURES["S593"], i) == pytest.approx(golds[0], rel=1e-9)
        assert i["kB"] == pytest.approx(8.617e-5, rel=1e-3) and i["Eg"] == pytest.approx(0.66, rel=0.03)  # germanium


def test_s594_the_two_depleted_layers_hold_equal_charge_and_the_layer_is_thin():
    for i in _instances("S594"):
        na, nd, ni = i["NA"] * 1e6, i["ND"] * 1e6, i["ni"] * 1e6
        eps = i["er"] * i["e0"]
        vbi = i["kB"] * i["T"] / i["e"] * math.log(na * nd / ni ** 2)
        assert 0.6 < vbi < 1.0  # volts: a silicon junction
        for q in (0.0, _longest(m.S594)):
            total = vbi + i["VR"] + q
            width = math.sqrt(2.0 * eps * total / i["e"] * (na + nd) / (na * nd))
            xn, xp = width * na / (na + nd), width * nd / (na + nd)
            assert nd * xn == pytest.approx(na * xp, rel=1e-12)  # charge balance
            drop = i["e"] * (nd * xn ** 2 + na * xp ** 2) / (2.0 * eps)
            assert drop == pytest.approx(total, rel=1e-12)  # Poisson's equation across the two layers
            assert 0.1e-6 < width < 2e-6  # metres: far thinner than the area is wide, so the parallel-plate form holds


def test_s594_every_study_value_leaves_a_reverse_bias_under_the_subtracted_misreading():
    assert all(2.0 - q > 0.0 for q in (*m.S594.values, *m.S594.heldout_values))


def test_s595_photons_above_the_gap_give_charge_in_proportion_and_the_k_regime_is_the_absorption_edge():
    k = m.S595.conditional.spec
    for i in _instances("S595"):
        photon_ev = i["h"] * i["c"] / (i["lam"] * 1e-9) / 1.602e-19
        assert 1.3 < photon_ev < 1.7
        rate = i["P"] * 1e-6 / (photon_ev * 1.602e-19)
        assert dg.gold_for(lf.STRUCTURES["S595"], i) == pytest.approx(1e3 * i["eta"] * i["e"] * rate * i["t"], rel=1e-9)
    photon_ev0 = 6.626e-34 * 2.998e8 / 850e-9 / 1.602176634e-19
    assert all(v < photon_ev0 - 0.1 for v in (*k.values, *m.S595.conditional.heldout_values))  # in the regime: the photons are absorbed
    assert k.counter_regime_value > photon_ev0 + 0.3  # out of it: no photon is absorbed and the charge is zero, far from the gold


def test_s596_the_hall_angle_does_not_depend_on_the_carrier_density():
    c = m.S596.cancelling
    for i in _instances("S596"):
        b = i["k"] * 1e-3 * i["Im"]
        mu = i["mu"] * 1e-4
        angles = []
        for density in (*c.spec.values, *c.heldout_values):
            n = density * 1e6
            field_along = 120.0
            j = n * 1.602e-19 * mu * field_along
            field_across = j * b / (n * 1.602e-19)  # Hall coefficient 1/(n e) times J B
            angles.append(math.degrees(math.atan2(field_across, field_along)))
        assert max(angles) == pytest.approx(min(angles), rel=1e-12)
        assert angles[0] == pytest.approx(dg.gold_for(lf.STRUCTURES["S596"], i), rel=1e-9)
        assert mu * b < 0.3  # a small Hall angle
    for density in (*c.spec.values, *c.heldout_values):  # every density is far above the intrinsic density of germanium, about 2.4e13 per cm^3
        assert density > 50.0 * 2.4e13


def test_s597_the_junction_stays_extrinsic_and_the_potential_is_the_gap_less_the_two_offsets():
    for i in _instances("S597"):
        for q in (0.0, _longest(m.S597)):
            t = i["T"] + q
            nc, nv = i["Nc0"] * (t / i["T0"]) ** 1.5, i["Nv0"] * (t / i["T0"]) ** 1.5
            ni = math.sqrt(nc * nv) * math.exp(-i["Eg"] * i["e"] / (2.0 * i["kB"] * t))
            assert ni < 1e-3 * min(i["NA"], i["ND"])  # far below the doping: the junction stays extrinsic
            kt = i["kB"] * t / i["e"]
            vbi = kt * math.log(i["NA"] * i["ND"] / ni ** 2)
            assert vbi == pytest.approx(i["Eg"] - kt * math.log(nc / i["ND"]) - kt * math.log(nv / i["NA"]), rel=1e-9)
            assert 0.5 < vbi < i["Eg"]
            if q == 0.0:
                assert dg.gold_for(lf.STRUCTURES["S597"], i) == pytest.approx(vbi, rel=1e-9)


def test_s598_the_fermi_speed_and_the_collision_time_are_those_of_copper():
    for i in _instances("S598"):
        kf = (3.0 * math.pi ** 2 * i["n"]) ** (1.0 / 3.0)
        v_f = i["hb"] * kf / i["m"]
        assert v_f == pytest.approx(1.57e6, rel=0.01)  # the textbook Fermi speed of copper
        e_f = i["hb"] ** 2 * kf ** 2 / (2.0 * i["m"]) / 1.602e-19
        assert e_f == pytest.approx(7.0, rel=0.02)  # electronvolts
        for q in (0.0, _longest(m.S598)):
            rho = i["rho0"] * 1e-9 * (i["T"] + q) / i["T0"]
            tau = i["m"] / (i["n"] * i["e"] ** 2 * rho)
            assert 1e-14 < tau < 3e-14 and 10.0 < 1e9 * v_f * tau < 45.0  # seconds; nanometres
            if q == 0.0:
                assert dg.gold_for(lf.STRUCTURES["S598"], i) == pytest.approx(1e9 * v_f * tau, rel=1e-9)


def test_s599_the_exponential_solves_the_diffusion_equation_and_the_probe_stays_within_a_few_lengths():
    for i in _instances("S599"):
        d = i["mu"] * 1e-4 * i["kB"] * i["T"] / i["e"]
        ell = math.sqrt(d * i["tau"] * 1e-6)
        h = 1e-7
        for x in (i["x"] * 1e-6, (i["x"] + _longest(m.S599)) * 1e-6):
            p = [math.exp(-(x + k * h) / ell) for k in (-1, 0, 1)]
            assert d * (p[0] - 2.0 * p[1] + p[2]) / h ** 2 == pytest.approx(p[1] / (i["tau"] * 1e-6), rel=1e-5)  # D p'' = p/tau
            assert x / ell < 4.0
        assert 30e-6 < ell < 300e-6  # metres: a diffusion length of about a tenth of a millimetre
        assert dg.gold_for(lf.STRUCTURES["S599"], i) == pytest.approx(100.0 * math.exp(-i["x"] * 1e-6 / ell), rel=1e-9)


def test_s600_the_gaussian_half_width_and_the_collector_stays_on_the_bar():
    for i in _instances("S600"):
        for q in (0.0, _longest(m.S600)):
            d = (i["d"] + q) * 1e-3
            assert i["d"] + q < 0.8 * i["L"]  # the collector stays on the bar
            v = i["mu"] * 1e-4 * i["V"] / (i["L"] * 1e-3)
            t = d / v
            var = 2.0 * i["mu"] * 1e-4 * i["kB"] * i["T"] / i["e"] * t
            half = math.sqrt(2.0 * math.log(2.0) * var)
            assert math.exp(-half ** 2 / (2.0 * var)) == pytest.approx(0.5, rel=1e-12)
            assert 2.0 * half < 0.5 * d  # the pulse is much narrower than its path
            if q == 0.0:
                assert dg.gold_for(lf.STRUCTURES["S600"], i) == pytest.approx(1e3 * 2.0 * half, rel=1e-9)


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
        'S591': 'the setting of the current source has been turned up, the field of the magnet staying at its value, its current higher by',
        'S592': 'the setting of the supply has been turned up, the diode staying at its temperature, its forward voltage higher by',
        'S593': 'the controller of the bath has been turned up, the bath then being held there, its setting higher by',
        'S594': 'the bias supply has been turned up, the whole of its setting being across the junction, its bias higher by',
        'S595': 'the planned exposure has been lengthened, the laser keeping its steady power for the added time, its length greater by',
        'S596': 'the current in the coils of the magnet has been turned up, the field staying proportional to it, its current higher by',
        'S597': 'the controller of the stage has been turned up, the junction then being held there, its setting higher by',
        'S598': 'the controller of the bath has been turned up, the bath then being held there with the wire in it, its setting higher by',
        'S599': 'the probe has been moved farther along the bar from the lit end face, the light staying where it is, its distance greater by',
        'S600': 'the collector has been moved farther along the bar from the injector, the injector staying where it is, its distance greater by',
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
    spec = SPECS["S591"]
    assert "reversal_free" in spec_cert("S591", with_pair(spec, 1, d_attach="On an earlier day, for one run, the plate current had been turned up and then turned down again, its current higher by"))["failed"]
    assert "consequence_free" in spec_cert("S591", with_pair(spec, 0, r_attach="the setting of the current source has been turned up, so that the Hall voltage rises, its current higher by"))["failed"]
    assert "marker_free" in spec_cert("S591", with_pair(spec, 0, d_attach="the light box that is idle on the side bench has been turned up, its LED drive higher by"))["failed"]
    assert "remoteness_free_d" in spec_cert("S591", with_pair(spec, 0, d_attach="the light box in the next room has been turned up, its LED drive higher by"))["failed"]


def test_a_co_present_d_on_the_target_and_a_same_object_d_without_a_time_anchor_are_rejected():
    spec = SPECS["S591"]
    assert "d_not_on_target" in spec_cert("S591", with_pair(spec, 0, d_attach="the current source of the plate has been turned up, its current higher by"))["failed"]
    assert "d_not_on_target" in spec_cert("S591", with_pair(spec, 1, d_attach="Before the current source is switched on, the plate current had been turned up, its current higher by"))["failed"]
    assert "d0_refers_to_scene_object" in spec_cert("S591", dataclasses.replace(spec, scene_refs=("sofa",)))["failed"]


def test_a_changed_value_set_breaks_hygiene():
    s591 = SPECS["S591"]
    assert "value_hygiene" in spec_cert("S591", dataclasses.replace(s591, values=(12.0, 18.0, 30.0)))["failed"]  # 30 mA is the setting stated in the base text


def test_a_c_expression_that_keeps_the_density_and_k_values_outside_the_regime_are_rejected():
    s596, s595 = SPECS["S596"], SPECS["S595"]
    broken = dataclasses.replace(s596.cancelling, spec=dataclasses.replace(s596.cancelling.spec, expr_with_q=f"({s596.cancelling.spec.expr_with_q})*(1+q/1e21)"))
    assert not spec_cert("S596", dataclasses.replace(s596, cancelling=broken))["passed"]
    wide = dataclasses.replace(s595.conditional, spec=dataclasses.replace(s595.conditional.spec, values=(1.6, 1.8, 2.0)))
    assert not spec_cert("S595", dataclasses.replace(s595, conditional=wide))["passed"]  # gaps above the photon energy of about 1.46 eV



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
    assert set(m.NO_C) == set(SIDS) - {"S596"} and set(m.NO_K) == set(SIDS) - {"S595"} and not m.INFEASIBLE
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
    assert re.search(r"not yet switched on|has not started|no pulse has been injected", context), context
    for pair in spec.pairs:
        sentence = r2.pair_sentence(pair, "R", spec.values[0], spec.unit).lower()
        assert re.search(r"before the .+ (is switched on|starts|is injected)", sentence), sentence
        assert not re.search(r"before it ends|before it is received", sentence)
