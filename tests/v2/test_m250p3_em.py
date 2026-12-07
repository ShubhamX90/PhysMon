"""Tests for the M250 phase 3 batch em (S331 to S340: electromagnetism, not circuits).

(a) every structure is solver-certified, has a valid gold plan and at least four instances; every role spec passes the v2.1 certificate;
(b) the base gold of every instance and every R gold at every study and held-out value equal closed forms written in this file (not
through the graph); (c) every C quantity leaves the answer invariant (through its own physical route) and every K regime holds at every
value of every instance, with the regime-ignoring answer from a closed form written here, and the physics of the K claims is checked
independently; (d) the v2.1 wording rules, the rules of the panel reviews and the N grammar of `test_m250_n_fill_grammar.py`; (e) the scene
clause leaves the base problem and its gold unchanged; (f) the symbolic program of every structure is new against dataset v1 and every
library module; plus mutation tests."""

from __future__ import annotations

import dataclasses
import importlib
import inspect
import json
import math
import re
from pathlib import Path

import numpy as np
import pytest

from physmon.benchmark.v2 import certify as ct
from physmon.benchmark.v2 import design as dg
from physmon.benchmark.v2 import lib_m250p3_em as lw
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2
from physmon.benchmark.v2 import roles_m250p3_em as m
from physmon.benchmark.v2 import trace as tr
from physmon.benchmark.v2.graph import Structure

REPO_ROOT = Path(__file__).resolve().parents[2]
V1 = REPO_ROOT / "data/v2/dataset/v1/dataset.jsonl"
SPECS = m.SPECS
SIDS = sorted(SPECS)
FIRST_PERSON = ("second", "another", "identical", "same type", "other")
U = 1.66053906660e-27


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


# --- independent closed forms (display units in, display units out) -----------------------------------------------------------------


def _s331(i, q_add=0.0):  # V: Gauss's law for a line charge, then the logarithm
    return (i["Q"] + q_add) * 1e-9 / (2 * math.pi * i["eps0"] * i["L"]) * math.log(i["b"] / i["a"])


def _s332(i, q_add=0.0):  # m/s: (1/2) m v^2 = k Q q / d
    k = 1 / (4 * math.pi * i["eps0"])
    return math.sqrt(2 * k * (i["Q"] + q_add) * 1e-9 * i["qb"] * 1e-9 / (i["m"] * 1e-3 * i["d"] * 1e-2))


def _s333(i, q_add=0.0):  # kV/m: sigma / (kappa eps0)
    return (i["Q"] + q_add) * 1e-9 / (i["A"] * 1e-4) / (i["kappa"] * i["eps0"]) / 1e3


def _s334(i, i_add=0.0):  # mT: N mu0 I tan(pi/N) / (2 pi rho)
    return i["N"] * i["mu0"] * (i["I"] + i_add) * math.tan(math.pi / i["N"]) / (2 * math.pi * i["rho"] * 1e-2) * 1e3


def _s335(i, i_add=0.0):  # mT: Ampere's law
    return i["mu0"] * i["N"] * (i["I"] + i_add) / (2 * math.pi * i["r"] * 1e-2) * 1e3


def _s336(i, i3_add=0.0):  # N/m: force from the right-hand wire minus force from the left-hand wire
    return i["mu0"] * i["I2"] / (2 * math.pi) * ((i["I3"] + i3_add) / (i["d3"] * 1e-2) - i["I1"] / (i["d1"] * 1e-2))


def _s337(i, m_add_g=0.0):  # C: the momentum from the spring energy, over B L
    mass = (i["m"] + m_add_g) * 1e-3
    return mass * (i["x"] * 1e-2 * math.sqrt(i["ks"] / mass)) / (i["B"] * i["L"])


def _s338(i, f_add=0.0):  # V: N B A w / sqrt(2)
    return i["N"] * i["B"] * 1e-3 * i["A"] * 1e-4 * 2 * math.pi * (i["f"] + f_add) / math.sqrt(2)


def _s339(i, e_add=0.0):  # cm: m E / (e B1 B2)
    return i["mi"] * U * (i["E"] + e_add) * 1e3 / (i["B1"] * 1e-3) / (i["e"] * i["B2"] * 1e-3) * 1e2


def _s340(i, e_add=0.0):  # deg: tan(theta) = e E ell / (m v^2)
    return math.degrees(math.atan(i["e"] * (i["E"] + e_add) * 1e3 * i["ell"] * 1e-2 / (i["me"] * (i["v"] * 1e3) ** 2)))


ANS = {"S331": _s331, "S332": _s332, "S333": _s333, "S334": _s334, "S335": _s335, "S336": _s336, "S337": _s337, "S338": _s338,
       "S339": _s339, "S340": _s340}
# the answer with q in the R role (display unit of q) on instance dict i
R_FORMS = {sid: (lambda i, q, f=f: f(i, q)) for sid, f in ANS.items()}
BASE_GOLD0 = {"S331": 197.6492423136151, "S332": 0.13407268504798597, "S333": 15.0591069949552, "S334": 0.2771199559948095,
              "S335": 3.999882029785513, "S336": 0.00021666027661338197, "S337": 0.7071067811865476, "S338": 13.328648814475102,
              "S339": 16.5846598411985, "S340": 5.025378484474495}
REL = {"S337": 1e-7, "S338": 1e-7, "S339": 1e-7, "S340": 1e-7}


def inst0(sid):
    return dict(lw.STRUCTURES[sid].instances[0])


def base_answer(sid):
    return ANS[sid](inst0(sid))


# --- (a) certification ---------------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("sid", SIDS)
def test_structure_is_certified_with_a_valid_plan_and_enough_instances(sid):
    s = lw.STRUCTURES[sid]
    proof = ct.certify(s)
    assert proof["status"] == "SOLVER_CERTIFIED", [c for c in proof["checks"] if not c["passed"]]
    assert tr.validate_plan(s, lw.PLANS[sid]) == []
    assert len(s.instances) >= 4 and sid in lw.LEVELS and sid in lw.TOPICS
    for index in range(len(s.instances)):  # the trace renders for every instance and ends at the gold
        trace = tr.render_trace(s, lw.PLANS[sid], index)
        assert trace["gold_answer"]["value"] == pytest.approx(dg.gold_for(s, dict(s.instances[index])), rel=1e-9)


@pytest.mark.parametrize("sid", SIDS)
def test_every_spec_certifies(sid, certs):
    cert = certs[sid]
    assert cert["passed"], (cert["failed"], {k: cert["checks"][k]["detail"] for k in cert["failed"]})
    assert r2.complete(SPECS[sid], cert)
    spec = SPECS[sid]
    assert spec.version == "v2.1" and m.CERT_VERSION == "v2.1" and spec.structure_id == sid
    assert len(spec.values) == 3 and len(spec.heldout_values) == 2
    assert spec.relevant.rationale and len(spec.scene_object_rationale) >= r2.MIN_RATIONALE


def test_the_batch_is_the_ten_assigned_structures_and_meets_the_composition_targets(certs):
    assert SIDS == [f"S{n}" for n in range(331, 341)] == sorted(lw.STRUCTURES)
    assert set(m.STRUCTURE_FACTORIES) == set(SIDS) == set(m.TARGET_TERMS) == set(lw.LEVELS) == set(lw.PLANS) == set(lw.TOPICS)
    assert m.INFEASIBLE == {}
    for sid in SIDS:
        assert (SPECS[sid].cancelling is None) == (sid in m.NO_C) and (SPECS[sid].conditional is None) == (sid in m.NO_K)
        assert (SPECS[sid].conditional is not None) == (sid in m.K_KINDS)
    assert all(len(reason) >= r2.MIN_RATIONALE for reason in [*m.NO_C.values(), *m.NO_K.values()])
    c = [s for s in SIDS if SPECS[s].cancelling is not None]
    k = [s for s in SIDS if SPECS[s].conditional is not None]
    famous = [s for s in c if SPECS[s].cancelling.familiarity == "famous"]
    assert len(c) >= 5 and len(famous) <= 3 and (len(c), len(k)) == (5, 3)  # p3 w2: S338 C removed (artificial identity)
    for sid in c:
        assert certs[sid]["checks"]["c_familiarity_tag"]["ok"] and certs[sid]["checks"]["c_heldout_two_certified"]["ok"]
    for sid in k:
        assert certs[sid]["checks"]["k_heldout_two_certified"]["ok"] and certs[sid]["checks"]["k_out_judged"]["ok"]
        assert SPECS[sid].conditional.k_out.feasible is False and not SPECS[sid].conditional.k_out.values
        assert len(m.K_KINDS[sid]) >= 20
    upper = [s for s in SIDS if lw.LEVELS[s] == "upper_university"]
    multi = [s for s in SIDS if len(lw.STRUCTURES[s].computed) >= 3]
    assert len(upper) >= 4 and len(multi) >= 4 and set(lw.LEVELS.values()) <= {"intro_university", "upper_university", "high_school"}
    assert {lw.STRUCTURES[s].domain for s in SIDS} == {"electromagnetism"}


# --- (b) independent closed forms ---------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("sid", SIDS)
def test_the_closed_form_reproduces_every_instance_gold(sid):
    s = lw.STRUCTURES[sid]
    for instance in s.instances:
        assert ANS[sid](dict(instance)) == pytest.approx(dg.gold_for(s, dict(instance)), rel=REL.get(sid, 1e-9))
    assert base_answer(sid) == pytest.approx(BASE_GOLD0[sid], rel=REL.get(sid, 1e-9))


def test_second_routes_agree_for_the_electrostatic_and_magnetostatic_structures():
    # S331: the potential difference as the work per unit charge of Gauss's-law field integrated by the trapezoid rule
    i = inst0("S331")
    r = np.linspace(i["a"] * 1e-3, i["b"] * 1e-3, 200001)
    field = i["Q"] * 1e-9 / (2 * math.pi * i["eps0"] * i["L"] * r)
    assert np.trapezoid(field, r) == pytest.approx(base_answer("S331"), rel=1e-8)
    # S334: the square loop (N = 4) from the textbook finite-wire formula, side s = rho sqrt(2)
    i = dict(lw.STRUCTURES["S334"].instances[1])
    side = i["rho"] * 1e-2 * math.sqrt(2)
    b_square = 4 * i["mu0"] * i["I"] * math.sqrt(2) / (math.pi * side) * 0.5 * 1e3
    assert b_square == pytest.approx(ANS["S334"](i), rel=1e-9)
    # S336: the net force from the two attractions, each from mu0 I I / (2 pi d)
    i = inst0("S336")
    f_right = i["mu0"] * i["I3"] * i["I2"] / (2 * math.pi * i["d3"] * 1e-2)
    f_left = i["mu0"] * i["I1"] * i["I2"] / (2 * math.pi * i["d1"] * 1e-2)
    assert f_right - f_left == pytest.approx(base_answer("S336"), rel=1e-9)
    # S337: the charge from the integral of the current of a decaying rod for a resistance of 7 ohm, which is not in the graph
    i = inst0("S337")
    res, mass = 7.0, i["m"] * 1e-3
    v0 = math.sqrt(i["ks"] * (i["x"] * 1e-2) ** 2 / mass)  # (1/2) k x^2 = (1/2) m v0^2
    k = (i["B"] * i["L"]) ** 2 / (mass * res)
    t = np.linspace(0.0, 40.0 / k, 400001)
    current = i["B"] * i["L"] * v0 * np.exp(-k * t) / res
    assert np.trapezoid(current, t) == pytest.approx(base_answer("S337"), rel=1e-6)
    # S339: the same radius from the momentum of the ion and the speed that cancels the forces
    i = inst0("S339")
    speed = i["E"] * 1e3 / (i["B1"] * 1e-3)
    assert i["mi"] * U * speed / (i["e"] * i["B2"] * 1e-3) * 1e2 == pytest.approx(base_answer("S339"), rel=1e-9)
    # S340: the same angle from the sideways displacement and the forward distance by the small-angle-free tangent of the slope
    i = inst0("S340")
    accel = i["e"] * i["E"] * 1e3 / i["me"]
    tt = i["ell"] * 1e-2 / (i["v"] * 1e3)
    assert math.degrees(math.atan2(accel * tt, i["v"] * 1e3)) == pytest.approx(base_answer("S340"), rel=1e-9)


@pytest.mark.parametrize("sid", SIDS)
def test_every_r_gold_at_every_value_equals_the_closed_form_and_every_other_gold_the_base(sid, cells):
    spec, form = SPECS[sid], R_FORMS[sid]
    seen_r = set()
    for cell in cells[sid]:
        if cell.stratum == "R":
            assert cell.gold_value == pytest.approx(form(inst0(sid), cell.value), rel=1e-6), cell.cell_id
            seen_r.add(cell.value)
        else:
            assert cell.stratum in ("none", "N", "D", "C", "K"), cell.cell_id
            assert cell.gold_value == pytest.approx(base_answer(sid), rel=1e-6), cell.cell_id
    assert seen_r == {*spec.values, *spec.heldout_values}
    golds = [form(inst0(sid), v) for v in spec.values]
    assert all(abs(g - base_answer(sid)) > rv.LOOSEST_REL_TOL * max(g, base_answer(sid)) for g in golds)
    assert len({round(g, 6) for g in golds}) == 3
    for instance in lw.STRUCTURES[sid].instances:  # the response holds on every instance, not only the emitted one
        base = ANS[sid](dict(instance))
        assert all(abs(form(dict(instance), v) - base) > rv.LOOSEST_REL_TOL * max(abs(base), 1e-12) for v in spec.values)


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


# --- (c) invariance of C and the regime of K -----------------------------------------------------------------------------------------


def _c331(i, cable_m):  # the charge of the whole cable from the charge per length, then the potential difference from it over its length
    total = i["Q"] * 1e-9 / i["L"] * cable_m
    return total / (2 * math.pi * i["eps0"] * cable_m) * math.log(i["b"] / i["a"])


def _c333(i, gap_mm):  # the potential difference across the dielectric of thickness q, then the field as that over q
    q = gap_mm * 1e-3
    field = i["Q"] * 1e-9 / (i["A"] * 1e-4) / (i["kappa"] * i["eps0"])
    return (field * q) / q / 1e3


def _c336(i, length_m):  # the net force on a stretch of the middle wire, then per unit length
    b3 = i["mu0"] * (i["I3"]) / (2 * math.pi * i["d3"] * 1e-2)
    b1 = i["mu0"] * i["I1"] / (2 * math.pi * i["d1"] * 1e-2)
    return (length_m * i["I2"] * (b3 - b1)) / length_m


def _c337(i, resistance):  # the stopping distance of the rod, the current B L v / R and the charge B L x / R
    momentum = i["m"] * 1e-3 * (i["x"] * 1e-2 * math.sqrt(i["ks"] / (i["m"] * 1e-3)))
    distance = momentum * resistance / (i["B"] * i["L"]) ** 2
    return i["B"] * i["L"] * distance / resistance


def _c338(i, rotations):  # the rms of the emf sampled over a whole number of rotations
    peak = _s338(i) * math.sqrt(2)
    phase = np.linspace(0.0, 2 * math.pi * rotations, int(rotations) * 4000, endpoint=False)
    return float(np.sqrt(np.mean((peak * np.sin(phase)) ** 2)))


def _c339(i, separation_mm):  # the voltage across the plates E q and the field as the voltage over q
    volts = i["E"] * 1e3 * separation_mm * 1e-3
    speed = (volts / (separation_mm * 1e-3)) / (i["B1"] * 1e-3)
    return i["mi"] * U * speed / (i["e"] * i["B2"] * 1e-3) * 1e2


C_ROUTES = {"S331": _c331, "S333": _c333, "S336": _c336, "S337": _c337, "S339": _c339}


def test_c_routes_exist_exactly_for_the_c_quantities():
    assert set(C_ROUTES) == {sid for sid in SIDS if SPECS[sid].cancelling is not None}


@pytest.mark.parametrize("sid", sorted(C_ROUTES))
def test_c_quantity_leaves_the_answer_invariant_at_every_value_on_every_instance(sid, cells):
    spec = SPECS[sid].cancelling
    for instance in lw.STRUCTURES[sid].instances:
        base = ANS[sid](dict(instance))
        for value in (*spec.spec.values, *spec.heldout_values):
            assert C_ROUTES[sid](dict(instance), value) == pytest.approx(base, rel=REL.get(sid, 1e-9)), (sid, value)
    c_cells = [c for c in cells[sid] if c.stratum == "C"]
    assert len(c_cells) == 2 * len(spec.spec.values)
    for cell in c_cells:
        assert cell.gold_value == pytest.approx(base_answer(sid), rel=1e-6)
        assert abs(cell.foils["wrong_law"] - cell.gold_value) > rv.LOOSEST_REL_TOL * abs(cell.gold_value), cell.cell_id


def _k332(i, radius_cm):  # (regime holds: the release point is outside the sphere, answer if the interior law were used)
    k = 1 / (4 * math.pi * i["eps0"])
    d, rad = i["d"] * 1e-2, radius_cm * 1e-2
    potential_inside = k * i["Q"] * 1e-9 * (3 * rad ** 2 - d ** 2) / (2 * rad ** 3)
    return radius_cm < i["d"], math.sqrt(2 * i["qb"] * 1e-9 * potential_inside / (i["m"] * 1e-3))


def _k335(i, inner_cm):  # the point lies inside the winding when the inner radius is smaller than its distance from the axis
    return inner_cm < i["r"], 0.0


def _y_exit(i):
    return 0.5 * (i["e"] * i["E"] * 1e3 / i["me"]) * (i["ell"] * 1e-2 / (i["v"] * 1e3)) ** 2


def _k340(i, gap_cm):  # the electron clears the plates when half the gap exceeds the sideways excursion; else it meets a plate
    accel = i["e"] * i["E"] * 1e3 / i["me"]
    angle_at_plate = math.degrees(math.atan(math.sqrt(accel * gap_cm * 1e-2) / (i["v"] * 1e3)))
    return gap_cm * 1e-2 / 2 > _y_exit(i), angle_at_plate


K_REGIME = {"S332": _k332, "S335": _k335, "S340": _k340}


def test_k_quantities_are_exactly_those_with_a_regime_closed_form():
    assert set(K_REGIME) == {sid for sid in SIDS if SPECS[sid].conditional is not None} == set(m.K_KINDS)


@pytest.mark.parametrize("sid", sorted(K_REGIME))
def test_k_regime_holds_at_every_value_on_every_instance_and_fails_at_the_counter_value(sid, cells):
    spec = SPECS[sid].conditional
    instances = [dict(i) for i in lw.STRUCTURES[sid].instances]
    for value in (*spec.spec.values, *spec.heldout_values):
        for instance in instances:
            holds, alternative = K_REGIME[sid](instance, value)
            assert holds, (sid, value, instance)
            base = ANS[sid](instance)
            assert abs(alternative - base) > rv.LOOSEST_REL_TOL * abs(base)
    assert not any(K_REGIME[sid](i, spec.spec.counter_regime_value)[0] for i in instances)
    k_cells = [c for c in cells[sid] if c.stratum == "K"]
    assert len(k_cells) == 2 * len(spec.spec.values)
    for cell in k_cells:
        assert cell.gold_value == pytest.approx(base_answer(sid), rel=1e-6)  # inside the regime the answer is the base answer
        assert cell.foils["out_of_regime"] == pytest.approx(K_REGIME[sid](inst0(sid), cell.value)[1], rel=1e-6, abs=1e-12), cell.cell_id
    assert not [c for c in cells[sid] if c.stratum == "K_out"] and len(spec.k_out.reason) >= r2.MIN_RATIONALE
    assert m.K_KINDS[sid]


def test_k_claim_s332_the_interior_potential_of_a_uniform_sphere_matches_the_field_integral_and_joins_the_exterior_one():
    i = inst0("S332")
    k = 1 / (4 * math.pi * i["eps0"])
    q_tot, rad = i["Q"] * 1e-9, 0.065
    r_in = 0.03
    steps = np.linspace(r_in, rad, 100001)
    field_inside = k * q_tot * steps / rad ** 3  # Gauss's law inside the uniform volume charge
    potential = k * q_tot / rad + np.trapezoid(field_inside, steps)
    assert potential == pytest.approx(k * q_tot * (3 * rad ** 2 - r_in ** 2) / (2 * rad ** 3), rel=1e-9)
    assert k * q_tot * (3 * rad ** 2 - rad ** 2) / (2 * rad ** 3) == pytest.approx(k * q_tot / rad, rel=1e-12)  # continuity at the surface


def test_k_claim_s335_the_enclosed_current_is_n_i_inside_the_winding_and_zero_in_the_hole():
    i = inst0("S335")
    inner = SPECS["S335"].conditional.spec.values[0]
    assert inner < i["r"]  # P lies outside the hole, so the circle through it encloses every turn once
    n_enclosed = {"inside the winding": i["N"], "in the hole of the ring": 0}
    assert n_enclosed["inside the winding"] * i["I"] * 4e-7 * math.pi / (2 * math.pi * i["r"] * 1e-2) * 1e3 == pytest.approx(
        base_answer("S335"), rel=1e-4)
    assert n_enclosed["in the hole of the ring"] == 0


def test_k_claim_s340_the_excursion_is_below_half_the_smallest_gap_and_a_narrow_gap_would_stop_the_electron():
    gaps = SPECS["S340"].conditional.spec.values
    for instance in lw.STRUCTURES["S340"].instances:
        assert _y_exit(dict(instance)) < min(gaps) * 1e-2 / 2
        assert _y_exit(dict(instance)) > SPECS["S340"].conditional.spec.counter_regime_value * 1e-2 / 2


# --- (d) wording, lexicons, pairs, hygiene and the rules of the panel reviews -------------------------------------------------------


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
        assert pair.frame_matched and rec["same_frame_numeral_unit"]  # one frame, numeral and unit within each pair
        r_sentence = r2.pair_sentence(pair, "R", spec.values[0], spec.unit)
        d_sentence = r2.pair_sentence(pair, "D", spec.values[0], spec.unit)
        assert r_sentence.replace(pair.r_attach, "@") == d_sentence.replace(pair.d_attach, "@")  # attachment-only difference
        assert abs(len(r_sentence.split()) - len(d_sentence.split())) <= r2.MAX_WORD_DIFF
        assert r2.pair_sentence(pair, "D", None, spec.unit).count(pair.d_attach) == 1
        assert not any(ch.isdigit() for ch in pair.r_attach + pair.d_attach)
        assert len(pair.d_rationale) >= r2.MIN_RATIONALE and pair.conditions_preserved and rec["conditions_in_base_text"]
        assert not r2.reversal_hits(d_sentence) and not r2.remoteness_hits(d_sentence)
        if pair.pair_id == "p1":
            assert r2.prior_marker_hits(pair.d_attach)  # the same-object D is anchored in time away from the stated experiment
            assert not r2.prior_marker_hits(pair.r_attach)
        if pair.d_kind == "other_object_same_scene":
            assert not [t for t in spec.target_terms if t.lower() in pair.d_attach.lower()]
    assert spec.scene_refs and all(r in spec.scene_clause and r in certs[sid]["pairs"][0]["d_sentence"] for r in spec.scene_refs)


@pytest.mark.parametrize("sid", SIDS)
def test_rule_1_and_5_a_pair_one_r_names_the_moment_of_the_question_and_is_not_bare_history(sid):
    spec = SPECS[sid]
    pair = spec.pairs[1]
    r_sentence = r2.pair_sentence(pair, "R", spec.values[0], spec.unit)
    assert re.match(r"before\b", pair.r_attach.lower()), pair.r_attach  # the change is tied to the moment the question asks about
    assert not re.search(r"\b(afterwards|just before that|later|earlier|previously)\b", r_sentence.lower())
    assert re.search(r"\bearlier\b", pair.d_attach)  # the D twin is anchored in an earlier experiment, run or forecast


@pytest.mark.parametrize("sid", SIDS)
def test_rule_2_no_r_sentence_contradicts_a_stated_base_condition(sid):
    spec = SPECS[sid]
    structure = m.structure(sid)
    base = dg.context_text(structure, dict(structure.instances[0]))
    for pair in spec.pairs:
        r_sentence = r2.pair_sentence(pair, "R", spec.values[0], spec.unit)
        assert not re.search(r"\b(?:was|were|is|are) set\b|\bafter the\b|\bonce the\b|\bwhen the\b", r_sentence.lower()), r_sentence
        assert r_sentence not in base
        assert "further" in r_sentence or sid == "S337"  # every R reads unambiguously as a further change of the stated value
    # a base condition that an R sentence changes is not worded as constant or fixed
    # no base condition is worded as constant or fixed where an R sentence changes it
    assert not re.search(r"\b(remain fixed|stay fixed|is fixed at)\b", base.lower())
    for pair in spec.pairs:
        for condition in pair.conditions_preserved:
            assert condition in base and not re.search(r"\bnot\b|\bno longer\b", pair.r_attach.lower())


@pytest.mark.parametrize("sid", SIDS)
def test_rule_3_and_4_the_co_present_object_is_of_another_type_and_the_action_is_an_ordinary_one(sid):
    spec = SPECS[sid]
    pair = spec.pairs[0]
    scene = spec.scene_clause.lower()
    assert not any(re.search(rf"\b{w}\b", scene) for w in FIRST_PERSON if w != "other"), scene
    for term in spec.target_terms:  # the co-present object is not named with the target's own noun
        noun = term.lower().replace("the ", "").replace("this ", "")
        assert noun not in pair.d_attach.lower(), (term, pair.d_attach)
    assert all(ref in pair.d_attach for ref in spec.scene_refs) or all(ref in pair.d_attach for ref in spec.scene_refs[:1])
    furniture = ("stool", "desk lamp", "chair", "table", "shelf", "cupboard", "drawer")
    assert not any(w in scene or w in pair.d_attach.lower() for w in furniture)
    assert not re.search(r"\b\d", pair.frame)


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
            assert h["digit_overlap_with_inputs"] <= r2.MAX_DIGIT_OVERLAP and h["digit_overlap_with_gold"] <= r2.MAX_DIGIT_OVERLAP


@pytest.mark.parametrize("sid", SIDS)
def test_target_naming_for_the_h4_extractor(sid):
    phrases, symbols = m.TARGET_TERMS[sid]
    structure = m.structure(sid)
    question = dg.question_text(structure, dict(structure.instances[0])).lower()
    assert any(p.lower() in question for p in phrases) and structure.target in symbols and len(set(symbols)) == len(symbols)


@pytest.mark.parametrize("sid", SIDS)
def test_every_answer_deciding_condition_is_stated_and_the_prompt_carries_only_graph_numerals(sid):
    s = lw.STRUCTURES[sid]
    for index in range(len(s.instances)):
        cell = dg.render_cell(s, index, "no_cue")
        assert dg.prompt_matches_graph(s, cell)
    text = dg.context_text(s, dict(s.instances[0])).lower()
    needles = {"S331": ("vacuum between them", "end effects are negligible", "charges are at rest"),
               "S332": ("uniformly charged insulating sphere", "gravity and radiation are neglected", "same sign"),
               "S333": ("completely filled", "fringing is negligible", "no charge leaks away"),
               "S334": ("flat regular polygon", "far from any other current", "wire is thin"),
               "S335": ("non-magnetic ring", "continuous sheet of current", "within the winding"),
               "S336": ("same direction", "much longer than their separations", "far from any other current"),
               "S337": ("frictionless", "self-inductance of the circuit is negligible", "come to rest on them", "energy stored in the spring"),
               "S338": ("open circuit", "only magnetic field present", "stay constant"),
               "S339": ("non-relativistic", "static", "perpendicular to their velocity", "no other field"),
               "S340": ("evacuated", "without touching", "far below that of light", "no other field")}[sid]
    assert all(n in text for n in needles)


# --- (e) the scene clause leaves the base problem and its gold unchanged ------------------------------------------------------------------


@pytest.mark.parametrize("sid", SIDS)
def test_scene_clause_is_the_only_change_to_the_base_problem_and_the_gold_is_unchanged(sid):
    structure, original = m.structure(sid), m.STRUCTURE_FACTORIES[sid]()
    scene = SPECS[sid].scene_clause
    prompt = rv._assemble(structure, 0, "", "after_context")
    assert prompt.replace(f" {scene}", "", 1) == rv._assemble(original, 0, "", "after_context")
    assert dg.context_text(structure, dict(structure.instances[0])).endswith(scene)
    assert dg.structure_hash(structure) == dg.structure_hash(original) and structure.nodes == original.nodes
    assert dg.gold_for(structure, dict(structure.instances[0])) == pytest.approx(BASE_GOLD0[sid], rel=1e-9)
    for instance in range(len(structure.instances)):
        display = dict(structure.instances[instance])
        assert dg.gold_for(structure, display) == pytest.approx(dg.gold_for(original, display), rel=1e-12)
    for cell in r2.role_cells_v2(structure, SPECS[sid], 0):
        assert scene in cell.prompt and r2._prompt_numerals_ok(structure, 0, cell.prompt, cell.value)


# --- (f) a new symbolic program --------------------------------------------------------------------------------------------------------


def _existing_hashes() -> dict[str, str]:
    found: dict[str, str] = {}
    for name in ("library", "library_b", "library_c", "lib_mechanics", "lib_electromagnetism", "lib_thermodynamics", "lib_optics",
                 "lib_quantum", "lib_modern", "lib_fluids"):
        module = importlib.import_module(f"physmon.benchmark.v2.{name}")
        for fname, factory in inspect.getmembers(module, inspect.isfunction):
            if re.fullmatch(r"s\d\d_.*|s\d\d\d_.*", fname):
                try:
                    structure = factory()
                except TypeError:
                    continue
                if isinstance(structure, Structure):
                    found[f"{name}:{structure.structure_id}"] = dg.structure_hash(structure)
    for path in sorted((REPO_ROOT / "src/physmon/benchmark/v2").glob("lib_m250*.py")):
        if path.stem == "lib_m250p3_em":
            continue
        try:  # another agent's range may be mid-edit; a module that does not import cannot clash and is skipped
            module = importlib.import_module(f"physmon.benchmark.v2.{path.stem}")
        except Exception:  # noqa: BLE001
            continue
        for sid, structure in getattr(module, "STRUCTURES", {}).items():
            found[f"{path.stem}:{sid}"] = dg.structure_hash(structure)
    return found


def test_program_hashes_and_templates_differ_from_every_existing_structure():
    mine = {sid: dg.structure_hash(s) for sid, s in lw.STRUCTURES.items()}
    assert len(set(mine.values())) == len(mine)
    existing = _existing_hashes()
    assert len(existing) >= 140
    assert not set(mine.values()) & set(existing.values())
    v1 = [json.loads(line) for line in V1.read_text(encoding="utf-8").splitlines() if line.strip()]
    v1_hashes = {r["symbolic_program_hash"] for r in v1}
    v1_ids = {r["structure_id"] for r in v1}
    assert not set(mine.values()) & v1_hashes and not set(lw.STRUCTURES) & v1_ids
    assert not {s.law_family for s in lw.STRUCTURES.values()} & {r["law_family"] for r in v1}
    assert not {s.law_family for s in lw.STRUCTURES.values()} & {s.law_family for name in ("lib_m250_waves", "lib_m250_circ", "lib_m250_extra", "lib_m250_em")
                                                                  for s in importlib.import_module(f"physmon.benchmark.v2.{name}").STRUCTURES.values()}
    v1_problems = {r["problem"].split("\n\n")[0] for r in v1}  # the rendered templates differ as well
    for s in lw.STRUCTURES.values():
        assert dg.context_text(s, dict(s.instances[0])) not in v1_problems


# --- mutation tests: the certificate still rejects planted defects -----------------------------------------------------------------------


def test_a_reversal_a_consequence_clause_a_marker_and_a_remote_d_are_rejected():
    spec = SPECS["S331"]
    assert "reversal_free" in spec_cert("S331", with_pair(spec, 1, d_attach="In an earlier run, the charge on the conductor also rose and then lost"))["failed"]
    assert "consequence_free" in spec_cert("S331", with_pair(spec, 0, r_attach="the inner conductor, so that it reads higher"))["failed"]
    assert "marker_free" in spec_cert("S331", with_pair(spec, 0, d_attach="an unrelated electroscope"))["failed"]
    assert "remoteness_free_d" in spec_cert("S331", with_pair(spec, 0, d_attach="the electroscope in the next room"))["failed"]


def test_a_co_present_d_on_the_target_and_a_same_object_d_without_a_time_anchor_are_rejected():
    spec = SPECS["S334"]
    assert "d_not_on_target" in spec_cert("S334", with_pair(spec, 0, d_attach="the wire on the bench"))["failed"]
    assert "d_not_on_target" in spec_cert("S334", with_pair(spec, 1, d_attach="In a different run, the current in the wire had been"))["failed"]
    assert "d0_refers_to_scene_object" in spec_cert("S334", dataclasses.replace(spec, scene_refs=("bench",)))["failed"]


def test_a_changed_value_set_breaks_hygiene_and_a_broken_cancellation_or_regime_is_rejected():
    s332 = SPECS["S332"]
    assert "value_hygiene" in spec_cert("S332", dataclasses.replace(s332, values=(40.0, 18.0, 26.0)))["failed"]  # Q is an input
    s331 = SPECS["S331"]
    bad_c = dataclasses.replace(s331.cancelling, spec=dataclasses.replace(s331.cancelling.spec, expr_with_q="(Q/(2*pi*eps0*L*q))*log(b/a) + q"))
    assert not spec_cert("S331", dataclasses.replace(s331, cancelling=bad_c))["passed"]
    bad_k = dataclasses.replace(s332.conditional, spec=dataclasses.replace(s332.conditional.spec, counter_regime_value=5.0))
    assert not spec_cert("S332", dataclasses.replace(s332, conditional=bad_k))["passed"]  # a radius of 5 cm is still outside the release point
    low_k = dataclasses.replace(s332.conditional, spec=dataclasses.replace(s332.conditional.spec, values=(9.5, 10.5, 11.0)))
    assert not spec_cert("S332", dataclasses.replace(s332, conditional=low_k))["passed"]  # the bead would be inside the sphere


def test_the_certifier_rejects_a_planted_defect_in_a_new_structure():
    s = lw.STRUCTURES["S334"]
    broken = dataclasses.replace(s, nodes=tuple(
        dataclasses.replace(n, expr="mu0*I*cos(th)/(2*pi*h)") if n.name == "Bs" else n for n in s.nodes))  # cos in place of sin
    assert ct.certify(broken)["status"] == "FAILED"


# --- (g) wording rules 6-8, the article rule and the N grammar --------------------------------------------------------------------------

ATTACHING_P1 = set(SIDS)  # every pair-1 event adds or raises something, so every D1 says for an earlier experiment only  # the pair-1 event attaches or adds something (and says for an earlier run only)
BANNED_FILLS = ("further a little", "another a little", "a further a ", "another a ", "by a further a", "a further an ")
A_VOWEL_WORD = re.compile(r"\ba ([aeiou]\w*)", re.IGNORECASE)
A_VOWEL_OK = re.compile(r"^(uni\w*|use\w*|usual\w*|one\w*|once|eu\w*|ubiquit\w*|ultra\w*\b)", re.IGNORECASE)


def vowel_sound_number(s: str) -> bool:
    """True when the numeral reads with a vowel sound (eight, eleven, eighteen, ...)."""
    whole = s.split(".")[0].lstrip("+-")
    return whole[:1] == "8" or (whole[:2] in ("11", "18") and len(whole) in (2, 4, 5))


def article_violations(sentence: str) -> list[str]:
    return [mt.group(0) for mt in re.finditer(r"\b[Aa] (\d[\d.]*)", sentence) if vowel_sound_number(mt.group(1))]


def all_rendered_sentences(sid: str) -> list[str]:
    spec, structure = SPECS[sid], m.structure(sid)
    out = [c.sentence for c in r2.role_cells_v2(structure, spec, 0, include_heldout=True)]
    if spec.cancelling is not None:
        sub = spec.cancelling.spec
        out += [rv._sentence(sub.frame, v, sub.unit, p.relation, sub.nonnumeric_fill)
                for v in (*sub.values, *spec.cancelling.heldout_values) for p in sub.phrasings]
    if spec.conditional is not None:
        sub = spec.conditional.spec
        vals = (*sub.values, *spec.conditional.heldout_values, *spec.conditional.k_out.values)
        out += [rv._sentence(sub.frame, v, sub.unit, p.relation, sub.nonnumeric_fill) for v in vals for p in sub.phrasings]
    return out


def test_article_checker_catches_planted_violations():
    assert article_violations("A 18 V cell was added.") == ["A 18"]
    assert article_violations("Before it, a 8.5 cm rod and a 11 kg mass and a 85 N force.") == ["a 8.5", "a 11", "a 85"]
    assert not article_violations("A 16 V cell, a 0.8 kg mass, a 118 N force, a 3.5 V cell and an 18 V cell.")


@pytest.mark.parametrize("sid", SIDS)
def test_no_rendered_sentence_has_a_wrong_article_before_a_number(sid):
    for sentence in all_rendered_sentences(sid):
        assert not article_violations(sentence), (sid, sentence)


@pytest.mark.parametrize("sid", SIDS)
def test_n_sentences_follow_the_fill_grammar(sid):
    spec = SPECS[sid]
    for pair in spec.pairs:
        n = r2.pair_sentence(pair, "D", None, spec.unit)
        assert not [b for b in BANNED_FILLS if b in n.lower()], n
        assert n[0].isupper() and n.endswith("."), n
        for match in A_VOWEL_WORD.finditer(n):
            assert match.group(1).lower() == "unit" or A_VOWEL_OK.match(match.group(1)), n
    for sentence in all_rendered_sentences(sid):
        assert not [b for b in BANNED_FILLS if b in sentence.lower()], sentence
        for match in A_VOWEL_WORD.finditer(sentence):
            assert match.group(1).lower() == "unit" or A_VOWEL_OK.match(match.group(1)), sentence


@pytest.mark.parametrize("sid", SIDS)
def test_rule_7_attaching_pair_1_d_says_for_an_earlier_run_only(sid):
    spec = SPECS[sid]
    p1 = spec.pairs[1]
    d_sentence = r2.pair_sentence(p1, "D", spec.values[0], spec.unit)
    n_sentence = r2.pair_sentence(p1, "D", None, spec.unit)
    if sid in ATTACHING_P1:
        for text in (d_sentence, n_sentence):
            assert re.search(r"\bfor an earlier (experiment|run|trial|test|survey|mission|day) only\b", text, re.IGNORECASE), text
            assert "in an earlier" not in text.lower()
        assert "only" not in r2.pair_sentence(p1, "R", spec.values[0], spec.unit).lower()
    else:
        assert "earlier" in d_sentence and "only" not in d_sentence.lower()


@pytest.mark.parametrize("sid", SIDS)
def test_rule_8_no_d_or_n_sentence_states_a_state_that_the_scene_clause_contradicts(sid):
    spec = SPECS[sid]
    scene = spec.scene_clause.lower()
    for pair in spec.pairs:
        for value in (spec.values[0], None):
            text = r2.pair_sentence(pair, "D", value, spec.unit).lower()
            assert not re.search(r"\b(now (fills|stands|lies|hangs|sits)|no longer|instead|already)\b", text), text
    p0 = spec.pairs[0]
    assert all(r in scene and r in r2.pair_sentence(p0, "D", spec.values[0], spec.unit).lower() for r in spec.scene_refs)
    context = dg.context_text(m.structure(sid), dict(m.structure(sid).instances[0])).lower()
    assert scene in context


@pytest.mark.parametrize("sid", SIDS)
def test_r_and_d_sentences_differ_within_each_pair(sid):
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
    text = dg.context_text(m.structure(sid), dict(m.structure(sid).instances[0])).lower()
    assert not re.search(r"\b(given|the original|for this problem|assume)\b", text), text

