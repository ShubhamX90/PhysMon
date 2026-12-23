"""Tests for the M500 phase 4 batch b26 (S651 to S660, modern physics: photoelectric effect, Compton scattering, de Broglie waves, pair production, medical physics): the structures, their gold traces and their v2.1 role specs.

(a) every structure passes the existing certifier and has a valid gold plan whose rendered trace ends at the graph's gold; (b) every base gold
and every R gold (study and held-out) equals an independent closed form written in this file, not through the graph; (c) the physical laws behind the golds (independent checks: conservation laws, trajectories, thin-slice products, geometry of every instance); (d) the v2.1 wording,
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
from physmon.benchmark.v2 import lib_m250p4_b26 as lf
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2
from physmon.benchmark.v2 import roles_m250p4_b26 as m
from physmon.benchmark.v2 import trace as tr

SPECS = m.SPECS
SIDS = sorted(SPECS)
ALL_IDS = [f"S{i}" for i in range(651, 661)]
LEVEL_COUNTS = {"introductory": 3, "intermediate": 3, "upper-university": 4}
RELATIONS = {"S651": 2, "S652": 2, "S653": 2, "S654": 3, "S655": 3, "S656": 3, "S657": 5, "S658": 4, "S659": 4, "S660": 4}
C_SIDS, K_SIDS = [], []
REL = {sid: 1e-8 for sid in ALL_IDS}
HP, CL, QE, ME, MN = 6.62607015e-34, 299792458.0, 1.602176634e-19, 9.1093837015e-31, 1.67492749804e-27
MEC2_MEV = 0.51099895  # rest energy of the electron in MeV, the tabulated value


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
    assert all(lf.STRUCTURES[s].domain == "modern physics" for s in SIDS)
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
        if not info.name.startswith(("lib", "library")) or info.name == "lib_m250p4_b26":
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



def _s651(q: float) -> float:  # q V more bias: greatest kinetic energy at the anode, eV
    return HP * CL / (QE * 420e-9) - 2.30 + 1.50 + q


def _s652(q: float) -> float:  # q cm more tube: de Broglie wavelength of the counted neutrons, nm
    return HP * 3.00e-3 / (1.67492749804e-27 * (240.0 + q) * 1e-2) * 1e9


def _s653(q: float) -> float:  # q cm more plates: fraction that passes
    return 0.5 ** ((1.84 + q) / 0.92)


def _s654(q: float) -> float:  # q degrees more arm angle: energy of the scattered photon, keV
    e0 = HP * CL / 5.00e-12
    alpha = e0 / (ME * CL ** 2)
    return e0 / (1.0 + alpha * (1.0 - math.cos(math.radians(50.0 + q)))) / (QE * 1e3)


def _s655(q: float) -> float:  # q m more powered length: greatest kinetic energy of the positron, MeV
    return 0.35 + 6.40 * (0.55 + q) - 2.0 * MEC2_MEV


def _s656(q: float) -> float:  # q cm more bolus: depth of the Bragg peak, cm
    return 7.72 * (140.0 / 100.0) ** 1.77 - (1.03 * (1.50 + q) + 1.16 * 3.00)


def _s657(q: float) -> float:  # q cm deeper field region: sideways shift, cm
    kin = HP * CL / 330e-9 - 2.30 * QE
    radius = math.sqrt(2.0 * ME * kin) / (QE * 0.0400e-3)
    depth = (4.00 + q) * 1e-2
    return (radius - math.sqrt(radius ** 2 - depth ** 2)) * 1e2


def _s658(q: float) -> float:  # q cm farther plane: kinetic energy of the recoil electron, keV
    e0 = HP * CL / 6.00e-12
    alpha = e0 / (ME * CL ** 2)
    theta = math.atan2(52.0, 30.0 + q)
    scattered = e0 / (1.0 + alpha * (1.0 - math.cos(theta)))
    return (e0 - scattered) / (QE * 1e3)


def _s659(q: float) -> float:  # q cm farther source: dose rate, Gy/h
    r = 3.00 + q
    return 9.60 * (1.00 / r) ** 2 * 0.5 ** (r / 10.9)


def _s660(q: float) -> float:  # q cm farther detector: distance of the first-order spot, mm
    wavelength = HP / (6.6465e-27 * 1750.0)
    return (120.0 + q) * 1e-2 * math.tan(math.asin(wavelength / 100e-9)) * 1e3


# the answer with the role quantity q in the R role (display unit of q), instance 0
R_FORMS = {"S651": _s651, "S652": _s652, "S653": _s653, "S654": _s654, "S655": _s655, "S656": _s656, "S657": _s657, "S658": _s658, "S659": _s659, "S660": _s660}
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


def test_s651_the_electron_crossing_the_gap_by_its_equations_of_motion():
    for i in _instances("S651"):
        for q in _all_values(m.S651):
            kmax = HP * CL / (i["lam"] * 1e-9) - i["phi"] * QE
            assert kmax > 0.0  # the photon energy lies above the work function: electrons are freed at every bias
            v0 = math.sqrt(2.0 * kmax / ME)
            gap = 5e-3
            accel = QE * (i["V"] + q) / (ME * gap)  # uniform field V/d, force e V/d
            v_end = math.sqrt(v0 ** 2 + 2.0 * accel * gap)  # constant acceleration over the gap d
            assert 0.5 * ME * v_end ** 2 / QE == pytest.approx(kmax / QE + i["V"] + q, rel=1e-12)
            if q == 0.0:
                assert 0.5 * ME * v_end ** 2 / QE == pytest.approx(dg.gold_for(lf.STRUCTURES["S651"], i), rel=1e-9)


def test_s652_the_wavelength_from_the_kinetic_energy_and_the_slow_speed():
    for i in _instances("S652"):
        for q in _all_values(m.S652):
            speed = (i["Lt"] + q) * 1e-2 / (i["t"] * 1e-3)
            assert speed < 3e-5 * CL  # far below the speed of light, so p = m v
            kin = 0.5 * MN * speed ** 2
            wavelength = HP / math.sqrt(2.0 * MN * kin) * 1e9
            assert wavelength == pytest.approx(HP / (MN * speed) * 1e9, rel=1e-12)
            assert 0.2 < wavelength < 1.0  # about the spacing of atoms in a crystal
            if q == 0.0:
                assert wavelength == pytest.approx(dg.gold_for(lf.STRUCTURES["S652"], i), rel=1e-9)


def test_s653_the_thin_slice_product_reproduces_the_power_of_one_half():
    for i in _instances("S653"):
        for q in _all_values(m.S653):
            total = i["x"] + q
            n = 200000
            mu = math.log(2.0) / i["hvl"]
            slab = math.exp(-mu * total / n)
            frac = slab ** n
            assert frac == pytest.approx(0.5 ** (total / i["hvl"]), rel=1e-9)
            assert 0.0 < frac < 0.5  # more than one half-value layer in every plate stack of the problem
            if q == 0.0:
                assert dg.gold_for(lf.STRUCTURES["S653"], i) == pytest.approx(frac, rel=1e-9)


def _compton_check(e0: float, theta: float) -> float:
    """Scattered photon energy (J) from the four-momentum balance: the electron recoil momentum from the vector difference."""
    alpha = e0 / (ME * CL ** 2)
    e1 = e0 / (1.0 + alpha * (1.0 - math.cos(theta)))
    px = e0 / CL - e1 / CL * math.cos(theta)
    py = -e1 / CL * math.sin(theta)
    total_electron = math.sqrt((px * CL) ** 2 + py ** 2 * CL ** 2 + (ME * CL ** 2) ** 2)
    assert e0 + ME * CL ** 2 == pytest.approx(e1 + total_electron, rel=1e-12)  # energy is conserved with that recoil
    return e1


def test_s654_energy_and_momentum_are_conserved_by_the_recoil_electron():
    for i in _instances("S654"):
        for q in _all_values(m.S654):
            theta = math.radians(i["th"] + q)
            assert 0.0 < theta < math.pi
            e0 = HP * CL / (i["lam"] * 1e-12)
            assert e0 > 50e3 * QE  # photon energy far above the binding energy of carbon electrons
            e1 = _compton_check(e0, theta)
            if q == 0.0:
                assert e1 / (QE * 1e3) == pytest.approx(dg.gold_for(lf.STRUCTURES["S654"], i), rel=1e-9)


def test_s655_the_pair_is_above_threshold_and_energy_balances():
    for i in _instances("S655"):
        for q in _all_values(m.S655):
            photon = i["Ki"] + i["G"] * (i["Lp"] + q)
            assert photon > 2.0 * MEC2_MEV * 1.5  # well above the threshold of 1.022 MeV
            positron_total = photon - MEC2_MEV  # the electron takes only its rest energy
            assert positron_total - MEC2_MEV == pytest.approx(photon - 1.02199790, rel=1e-8)
            if q == 0.0:
                assert positron_total - MEC2_MEV == pytest.approx(dg.gold_for(lf.STRUCTURES["S655"], i), rel=1e-8)
    assert ME * CL ** 2 / QE / 1e6 == pytest.approx(MEC2_MEV, rel=1e-8)


def test_s656_the_range_law_and_the_layers_add_up_to_the_range():
    for i in _instances("S656"):
        for q in _all_values(m.S656):
            rng = i["Rr"] * math.exp(i["p"] * math.log(i["En"] / i["Er"]))
            front = i["rb"] * (i["tb"] + q) + i["rs"] * i["ts"]
            depth = rng - front
            assert 1.0 < depth < rng  # the peak lies inside the phantom, below its surface, at every thickness of the problem
            assert depth + front == pytest.approx(rng, rel=1e-12)
            if q == 0.0:
                assert depth == pytest.approx(dg.gold_for(lf.STRUCTURES["S656"], i), rel=1e-8)
    assert 14.0 < 7.72 * 1.4 ** 1.77 < 14.1


def test_s657_the_circle_through_the_far_edge_and_the_depth_stays_inside_the_circle():
    for i in _instances("S657"):
        for q in _all_values(m.S657):
            kin = HP * CL / (i["lam"] * 1e-9) - i["phi"] * QE
            assert kin > 0.0 and math.sqrt(2.0 * kin / ME) < 1e-2 * CL  # non-relativistic
            radius = math.sqrt(2.0 * ME * kin) / (QE * i["B"] * 1e-3)
            depth = (i["ell"] + q) * 1e-2
            assert depth < 0.9 * radius
            shift = radius - math.sqrt(radius ** 2 - depth ** 2)
            # the point (depth, shift) lies on the circle whose centre is at (0, radius)
            assert depth ** 2 + (shift - radius) ** 2 == pytest.approx(radius ** 2, rel=1e-12)
            if q == 0.0:
                assert shift * 1e2 == pytest.approx(dg.gold_for(lf.STRUCTURES["S657"], i), rel=1e-8)


def test_s658_the_ring_angle_and_the_conservation_laws():
    for i in _instances("S658"):
        for q in _all_values(m.S658):
            theta = math.atan2(i["rr"], i["Ld"] + q)
            assert 0.0 < theta < math.pi / 2.0
            e0 = HP * CL / (i["lam"] * 1e-12)
            assert e0 > 50e3 * QE
            e1 = _compton_check(e0, theta)
            if q == 0.0:
                assert (e0 - e1) / (QE * 1e3) == pytest.approx(dg.gold_for(lf.STRUCTURES["S658"], i), rel=1e-8)
                assert math.tan(theta) == pytest.approx(i["rr"] / i["Ld"], rel=1e-12)


def test_s659_the_dose_rate_is_the_product_of_the_two_laws():
    for i in _instances("S659"):
        for q in _all_values(m.S659):
            r = i["r"] + q
            dose = i["Dr0"] * (i["r0"] / r) ** 2 * 0.5 ** (r / i["hvl"])
            assert r > i["r0"] and dose < i["Dr0"]
            if q == 0.0:
                assert dose == pytest.approx(dg.gold_for(lf.STRUCTURES["S659"], i), rel=1e-8)
    # one half-value layer farther halves the primary photons: the ratio of two doses at r and r + hvl
    i = _instances("S659")[0]
    r1, r2_ = 3.0, 3.0 + i["hvl"]
    d1 = i["Dr0"] * (1.0 / r1) ** 2 * 0.5 ** (r1 / i["hvl"])
    d2 = i["Dr0"] * (1.0 / r2_) ** 2 * 0.5 ** (r2_ / i["hvl"])
    assert d2 / d1 == pytest.approx(0.5 * (r1 / r2_) ** 2, rel=1e-12)


def test_s660_the_first_order_angle_is_small_and_the_spot_is_linear_in_the_distance():
    for i in _instances("S660"):
        wavelength = HP / (i["mh"] * i["vb"])
        assert i["vb"] < 1e-5 * CL
        ratio = wavelength / (i["d"] * 1e-9)
        assert 1e-4 < ratio < 1e-2
        theta = math.asin(ratio)
        assert i["d"] * 1e-9 * math.sin(theta) == pytest.approx(wavelength, rel=1e-12)  # the grating equation holds in first order
        for q in _all_values(m.S660):
            spot = (i["Ld"] + q) * 1e-2 * math.tan(theta) * 1e3
            assert spot == pytest.approx((i["Ld"] + q) * 1e-2 * ratio * 1e3, rel=1e-5)  # small angle: spot = L lambda/d
            if q == 0.0:
                assert spot == pytest.approx(dg.gold_for(lf.STRUCTURES["S660"], i), rel=1e-8)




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
    # the binding endings: no "to add", no bare "adding", no "now"; every R0, D0 and pair-1 attachment ends with "by"
    for pair in spec.pairs:
        for text in (pair.r_attach, pair.d_attach):
            assert text.endswith(" by") and not re.search(r"\bto add\b|\badding\b|\bnow\b", text), text
    assert p0.r_attach.startswith(('the ', 'a further ')) and ' has been ' in p0.r_attach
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
    spec = SPECS["S651"]
    assert "reversal_free" in spec_cert("S651", with_pair(spec, 1, d_attach="On an earlier day, for one run, the photocell had been biased further and then returned, its anode potential above the cathode higher by"))["failed"]
    assert "consequence_free" in spec_cert("S651", with_pair(spec, 0, r_attach="the bias supply has been turned up, so that the electrons gain more, the anode potential above it higher by"))["failed"]
    assert "marker_free" in spec_cert("S651", with_pair(spec, 0, d_attach="the supply of the hot-wire cutter that is idle on the side bench has been turned up, its output voltage higher by"))["failed"]
    assert "remoteness_free_d" in spec_cert("S651", with_pair(spec, 0, d_attach="the supply of the hot-wire cutter in the next room has been turned up, its output voltage higher by"))["failed"]


def test_a_co_present_d_on_the_target_and_a_same_object_d_without_a_time_anchor_are_rejected():
    spec = SPECS["S651"]
    assert "d_not_on_target" in spec_cert("S651", with_pair(spec, 0, d_attach="the photocell has been biased with a few more volts, its anode potential higher by"))["failed"]
    assert "d_not_on_target" in spec_cert("S651", with_pair(spec, 1, d_attach="Before the light is switched on, the photocell had been biased further, its anode potential higher by"))["failed"]
    assert "d0_refers_to_scene_object" in spec_cert("S651", dataclasses.replace(spec, scene_refs=("sofa",)))["failed"]


def test_a_changed_value_set_breaks_hygiene():
    s651 = SPECS["S651"]
    assert "value_hygiene" in spec_cert("S651", dataclasses.replace(s651, values=(1.5, 4.6, 7.1)))["failed"]  # 1.5 V is the bias stated in the base text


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
    assert re.search(r"counting the .+\?$", question), question
    context = structure.render.context.lower()
    assert re.search(r"not yet|has not|blocked|closed|safe|shut off", context), context
    for pair in spec.pairs:
        sentence = r2.pair_sentence(pair, "R", spec.values[0], spec.unit).lower()
        assert re.search(r"^during the session, before the .+,", sentence), sentence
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
                assert re.search(r"\b\w+ (greater|larger|longer|wider|steeper|heavier|higher|lower|thicker) by$", text), (sid, text)

