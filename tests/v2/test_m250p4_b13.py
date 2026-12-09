"""Tests for the M500 phase 4 batch b13 (S521 to S530, waves): the structures, their gold traces and their v2.1 role specs.

(a) every structure passes the existing certifier and has a valid gold plan whose rendered trace ends at the graph's gold; (b) every base gold
and every R gold (study and held-out) equals an independent closed form written in this file, not through the graph; (c) the physical laws behind the golds (independent checks of the dispersion relations, the group speeds and the regimes of every instance); (d) the v2.1 wording,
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
import sympy

import physmon.benchmark.v2 as v2pkg
from physmon.benchmark.v2 import certify as cf
from physmon.benchmark.v2 import design as dg
from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b13 as lf
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2
from physmon.benchmark.v2 import roles_m250p4_b13 as m
from physmon.benchmark.v2 import trace as tr

SPECS = m.SPECS
SIDS = sorted(SPECS)
ALL_IDS = [f"S{i}" for i in range(521, 531)]
LEVEL_COUNTS = {"introductory": 3, "intermediate": 3, "upper-university": 4}
RELATIONS = {"S521": 2, "S522": 2, "S523": 2, "S524": 3, "S525": 3, "S526": 3, "S527": 4, "S528": 4, "S529": 4, "S530": 4}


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
    assert all(lf.STRUCTURES[s].domain == "waves" for s in SIDS)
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
        if not info.name.startswith(("lib", "library")) or info.name == "lib_m250p4_b13":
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

G = 9.81


def _s521(q: float) -> float:  # q m more string: time for a pulse to run along the horizontal part, ms
    return (3.5 + q) / math.sqrt(2.0 * G / 6e-3) * 1e3


def _s522(q: float) -> float:  # q cm more water: round-trip time of the ultrasonic pulse, ms
    return 2.0 * (85.0 + q) / 100.0 / math.sqrt(2200e6 / 998.0) * 1e3


def _s523(q: float) -> float:  # q kg more load: mean power of the wave on the string, W
    speed = math.sqrt((2.55 + q) * G / 6.2e-3)
    return 0.5 * 6.2e-3 * (2.0 * math.pi * 400.0) ** 2 * (1e-3) ** 2 * speed


def _s524(q: float) -> float:  # q N more tension: lowest frequency of the string with a free ring, Hz
    return math.sqrt((150.0 + q) / 6e-3) / (4.0 * 0.75)


def _s525(q: float) -> float:  # q m more distance of the end board: round-trip time of the crest, s
    return 2.0 * (24.0 + q) / math.sqrt(G * 0.24)


def _s526(q: float) -> float:  # q m more fibre: transit time of the pulse at the group speed, ns
    lam = sympy.Symbol("lam", positive=True)
    index = 1.458 + 0.00354 / lam ** 2  # lam in micrometres
    group = float((index - lam * sympy.diff(index, lam)).subs(lam, 0.85))
    return (120.0 + q) * group / 299.8e6 * 1e9


def _s527(q: float) -> float:  # q cm more string: load for four loops at 60 Hz, g
    length = (150.0 + q) / 100.0
    speed = 60.0 * 2.0 * length / 4.0
    return 1.8e-3 * speed ** 2 / G * 1e3


def _s528(q: float) -> float:  # q cm longer wave: power for each metre of width of the deep-water wave train, W/m
    lam = (200.0 + q) / 100.0
    return 0.5 * 998.0 * G * (15e-3) ** 2 * 0.5 * math.sqrt(G * lam / (2.0 * math.pi))


def _s529(q: float) -> float:  # q g more mass on every bead: group speed of the wave on the chain, m/s
    w0_sq = 200.0 / ((40.0 + q) / 1e3 * 0.10)
    omega = 2.0 * math.pi * 20.0
    return 0.10 * math.sqrt(w0_sq - omega ** 2 / 4.0)


def _s530(q: float) -> float:  # q cm more column: time for the microwave pulse to cross the plasma, ns
    omega_p = math.sqrt(4.0e16 * (1.602e-19) ** 2 / (8.854e-12 * 9.109e-31))
    omega = 2.0 * math.pi * 3.0e9
    group = 299.8e6 * math.sqrt(1.0 - (omega_p / omega) ** 2)
    return (60.0 + q) / 100.0 / group * 1e9


# the answer with the role quantity q in the R role (display unit of q), instance 0
R_FORMS = {"S521": _s521, "S522": _s522, "S523": _s523, "S524": _s524, "S525": _s525, "S526": _s526, "S527": _s527, "S528": _s528,
           "S529": _s529, "S530": _s530}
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
    for sid in SIDS:
        assert SPECS[sid].cancelling is None and SPECS[sid].conditional is None
    assert set(m.NO_C) == set(SIDS) == set(m.NO_K) and not m.K_KINDS and not m.INFEASIBLE
    assert all(len(reason) >= r2.MIN_RATIONALE for reason in [*m.NO_C.values(), *m.NO_K.values()])
    assert all("cancel" in reason or "survive" in reason for reason in m.NO_C.values())


# --- (c) the physical laws behind the golds ---------------------------------------------------------------------------------------------------

def _instances(sid: str) -> list[dict]:
    return [dict(i) for i in lf.STRUCTURES[sid].instances]


def test_s521_and_s527_the_load_holds_the_string_taut_and_the_string_weight_is_negligible_after_every_r():
    for sid, extra in (("S521", (0.0, 2.6)), ("S527", (0.0, 0.72))):
        for i in _instances(sid):
            length = i["L"] + extra[1] if sid == "S521" else i["L"] / 100.0 + extra[1]
            load = i["m"] if sid == "S521" else dg.gold_for(lf.STRUCTURES[sid], i) / 1e3
            assert i["mu"] * 1e-3 * length / load < 0.025, (sid, i)  # the string weighs less than two and a half per cent of the load
    # the pulse of S521 runs at sqrt(T/mu) with T = m g: its time is L sqrt(mu/(m g))
    i = _instances("S521")[0]
    assert dg.gold_for(lf.STRUCTURES["S521"], i) == pytest.approx(i["L"] * math.sqrt(i["mu"] * 1e-3 / (i["m"] * i["g"])) * 1e3, rel=1e-12)


def test_s522_the_speed_of_sound_in_the_water_is_the_realistic_one():
    for i in _instances("S522"):
        speed = math.sqrt(i["B"] * 1e6 / i["rho"])
        assert 1440.0 < speed < 1520.0  # sound in fresh water at ordinary temperatures


def test_s523_the_wave_is_small_in_amplitude_and_the_mean_power_equals_the_flux_of_the_energy_density():
    for i in _instances("S523"):
        tension = i["m"] * i["g"]
        speed = math.sqrt(tension / (i["mu"] * 1e-3))
        k = 2.0 * math.pi * i["f"] / speed
        assert k * i["A"] * 1e-3 < 0.1  # slope of the string at most a tenth
        assert dg.gold_for(lf.STRUCTURES["S523"], i) == pytest.approx(0.5 * tension * (i["A"] * 1e-3) ** 2 * k * 2.0 * math.pi * i["f"], rel=1e-9)  # mean of -T y_x y_t


def test_s524_the_lowest_mode_has_a_quarter_wavelength_and_the_ring_is_a_free_end():
    for i in _instances("S524"):
        speed = math.sqrt(i["T"] / (i["mu"] * 1e-3))
        f = dg.gold_for(lf.STRUCTURES["S524"], i)
        assert f == pytest.approx(speed / (4.0 * i["L"] / 100.0), rel=1e-12)
        # the first mode with a node at x = 0 and zero slope at x = L is sin(pi x/(2 L)); the next one has three quarter-wavelengths, at three times the frequency
        k1 = math.pi / (2.0 * i["L"] / 100.0)
        assert math.sin(0.0) == 0.0 and math.cos(k1 * i["L"] / 100.0) == pytest.approx(0.0, abs=1e-12)
        assert 3.0 * f == pytest.approx(speed * 3.0 * math.pi / (2.0 * i["L"] / 100.0) / (2.0 * math.pi), rel=1e-12)


def test_s525_the_wave_is_long_compared_with_the_depth_and_the_crest_runs_out_and_back():
    for i in _instances("S525"):
        speed = math.sqrt(i["g"] * i["h"] / 100.0)
        assert dg.gold_for(lf.STRUCTURES["S525"], i) == pytest.approx(2.0 * i["xw"] / speed, rel=1e-12)
        wavelength_floor = 20.0 * i["h"] / 100.0
        assert i["xw"] > 3.0 * wavelength_floor  # the board is far (here more than three of the shortest allowed wavelengths) from the paddle
        # the exact linear-theory speed at the shortest allowed wavelength differs from sqrt(g h) by less than two per cent
        exact = math.sqrt(i["g"] * wavelength_floor / (2.0 * math.pi) * math.tanh(2.0 * math.pi * (i["h"] / 100.0) / wavelength_floor))
        assert abs(exact / speed - 1.0) < 0.02


def test_s526_the_group_index_is_the_cauchy_value_and_exceeds_the_phase_index():
    lam = sympy.Symbol("lam", positive=True)
    for i in _instances("S526"):
        wavelength = i["lam"] / 1000.0  # micrometres
        index = i["A"] + i["B"] / lam ** 2
        phase = float(index.subs(lam, wavelength))
        group = float((index - lam * sympy.diff(index, lam)).subs(lam, wavelength))
        assert group == pytest.approx(i["A"] + 3.0 * i["B"] / wavelength ** 2, rel=1e-12)
        assert group > phase > 1.4  # normal dispersion: the group index exceeds the phase index
        assert dg.gold_for(lf.STRUCTURES["S526"], i) == pytest.approx(i["L"] * group / (i["c"] * 1e6) * 1e9, rel=1e-9)


def test_s527_the_driven_string_has_n_loops_at_the_driving_frequency():
    for i in _instances("S527"):
        load = dg.gold_for(lf.STRUCTURES["S527"], i) / 1e3
        tension = load * i["g"]
        speed = math.sqrt(tension / (i["mu"] * 1e-3))
        length = i["L"] / 100.0
        assert i["n"] * speed / (2.0 * length) == pytest.approx(i["f"], rel=1e-9)  # the n-th mode of the pinned string is at the driving frequency
        wavelength = speed / i["f"]
        assert i["n"] * wavelength / 2.0 == pytest.approx(length, rel=1e-9) and float(i["n"]).is_integer()


def test_s528_deep_water_waves_have_group_speed_half_the_phase_speed_and_the_stated_depth_is_not_needed():
    for i in _instances("S528"):
        lam = i["lam"] / 100.0
        k = 2.0 * math.pi / lam
        omega = math.sqrt(i["g"] * k)
        h = 1e-6
        group = (math.sqrt(i["g"] * (k + h)) - math.sqrt(i["g"] * (k - h))) / (2.0 * h)
        assert group == pytest.approx(0.5 * omega / k, rel=1e-8)
        assert dg.gold_for(lf.STRUCTURES["S528"], i) == pytest.approx(0.5 * i["rho"] * i["g"] * (i["A"] * 1e-3) ** 2 * group, rel=1e-8)
        for extra in (0.0, 0.89):  # the steepness a k stays small after the longest R value too (and the shortest wave is the steepest)
            assert (i["A"] * 1e-3) * 2.0 * math.pi / (lam + extra) < 0.1
        assert lam > 10.0 * 0.0174  # the wavelength is far above the capillary length of water, 1.7 cm, so surface tension is negligible


def test_s529_the_beaded_chain_obeys_the_lattice_dispersion_relation_and_stays_inside_its_band():
    for i in _instances("S529"):
        tension, a, m_bead, f = i["T"], i["a"] / 100.0, i["mb"] / 1e3, i["f"]
        omega = 2.0 * math.pi * f
        w0 = math.sqrt(tension / (m_bead * a))
        k = 2.0 / a * math.asin(omega / (2.0 * w0))
        # the bead equation m y'' = T (y[n+1] + y[n-1] - 2 y[n])/a is satisfied by y[n] = cos(k a n - omega t) at the sampled points
        for n, t in ((0, 0.0), (3, 0.0021), (7, 0.0044)):
            y = [math.cos(k * a * (n + d) - omega * t) for d in (-1, 0, 1)]
            assert -m_bead * omega ** 2 * y[1] == pytest.approx(tension * (y[2] + y[0] - 2.0 * y[1]) / a, rel=1e-9, abs=1e-9)
        assert dg.gold_for(lf.STRUCTURES["S529"], i) == pytest.approx(a * w0 * math.cos(k * a / 2.0), rel=1e-9)
        for extra in (0.0, 0.053):  # the frequency stays below 0.8 of the cut-off 2 w0 after the heaviest R value
            assert omega / (2.0 * math.sqrt(tension / ((m_bead + extra) * a))) < 0.8
        assert dg.gold_for(lf.STRUCTURES["S529"], i) < a * w0  # slower than the long-wave limit a w0 = sqrt(T a/m)


def test_s530_the_plasma_wave_has_the_group_speed_c_squared_over_the_phase_speed_and_the_carrier_is_well_above_cutoff():
    for i in _instances("S530"):
        omega_p = math.sqrt(i["n"] * i["e"] ** 2 / (i["eps0"] * i["me"]))
        omega = 2.0 * math.pi * i["f"] * 1e9
        c = i["c"] * 1e6
        assert omega / omega_p > 1.2  # no state within 20 per cent of the cut-off
        phase = c / math.sqrt(1.0 - (omega_p / omega) ** 2)
        group = c ** 2 / phase
        assert dg.gold_for(lf.STRUCTURES["S530"], i) == pytest.approx(i["L"] / 100.0 / group * 1e9, rel=1e-9)
        assert group < c < phase
    first = _instances("S530")[0]
    assert math.sqrt(first["n"] * first["e"] ** 2 / (first["eps0"] * first["me"])) / (2.0 * math.pi) / 1e9 == pytest.approx(8.98 * math.sqrt(first["n"]) / 1e9, rel=2e-3)  # f_p = 8.98 sqrt(n) Hz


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
    # rule 3: the action on the co-present object is an ordinary one for that kind of object
    ordinary = {
        "S521": "a further length of chain has been shackled on to the restraining chain of the gas cylinder by the wall of the laboratory, to reach the wall bracket, to add",
        "S522": "a further depth of liquid nitrogen has been poured into the storage dewar beside the cryostat from the transfer vessel, to fill it for the samples that are to be cooled, to add",
        "S523": "a further mass of weights has been stacked on the board over the glued veneer, to keep the joint flat, to add",
        "S524": "the motor mount of the small lathe has been slid out a further notch to tighten the drive belt, to add",
        "S525": "a further length of hose has been coupled on to the compressed-air hose on its reel on the wall, to reach the blasting cabinet, to add",
        "S526": "a further length of cable has been joined on to the network cable with a coupler, to reach the control desk, to add",
        "S527": "a further length of flex has been drawn down through the ceiling rose of the pendant lamp over the reading table, to bring the lamp near the run sheets, to add",
        "S528": "a further length of shelf has been screwed on to the end of the wall shelf, to carry the last bottles, to add",
        "S529": "a further mass of water has been poured into the balance tube, to match the sample tube, to add",
        "S530": "a further length of flexible hose has been clipped on to the extraction arm over the soldering station, to reach the tip of the iron, to add"}
    assert p0.d_attach == ordinary[sid]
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
    spec = SPECS["S521"]
    assert "reversal_free" in spec_cert("S521", with_pair(spec, 1, d_attach="On an earlier occasion only, a further length had been taken out"))["failed"]
    assert "consequence_free" in spec_cert("S521", with_pair(spec, 0, r_attach="a further length of the same string is spliced on, so that the pulse is slower, to add"))["failed"]
    assert "marker_free" in spec_cert("S521", with_pair(spec, 0, d_attach="a further length of chain that is idle is shackled on to the restraining chain to add"))["failed"]
    assert "remoteness_free_d" in spec_cert("S521", with_pair(spec, 0, d_attach="a further length of chain is shackled on to the restraining chain in the next room to add"))["failed"]


def test_a_co_present_d_on_the_target_and_a_same_object_d_without_a_time_anchor_are_rejected():
    spec = SPECS["S521"]
    assert "d_not_on_target" in spec_cert("S521", with_pair(spec, 0, d_attach="a further length of string is spliced onto the clamp end to add"))["failed"]
    assert "d_not_on_target" in spec_cert("S521", with_pair(spec, 1, d_attach="Before the pulse is sent, the string had been spliced to a further length to add"))["failed"]
    assert "d0_refers_to_scene_object" in spec_cert("S521", dataclasses.replace(spec, scene_refs=("sofa",)))["failed"]


def test_a_changed_value_set_breaks_hygiene():
    s521 = SPECS["S521"]
    assert "value_hygiene" in spec_cert("S521", dataclasses.replace(s521, values=(6.0, 1.5, 2.6)))["failed"]  # 6 is the linear density in grams per metre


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




def test_the_batch_has_no_c_and_no_k_by_design_and_the_reasons_name_the_nesting_of_the_laws():
    assert not m.K_KINDS and set(m.NO_K) == set(SIDS) == set(m.NO_C)
    for sid in ("S523", "S525", "S527", "S528"):
        assert "fake" in m.NO_K[sid] and "per cent" in m.NO_K[sid]
