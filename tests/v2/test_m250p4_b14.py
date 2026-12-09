"""Tests for the M500 phase 4 batch b14 (S531 to S540, acoustics): the structures, their gold traces and their v2.1 role specs.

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
from physmon.benchmark.v2 import lib_m250p4_b14 as lf
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2
from physmon.benchmark.v2 import roles_m250p4_b14 as m
from physmon.benchmark.v2 import trace as tr

SPECS = m.SPECS
SIDS = sorted(SPECS)
ALL_IDS = [f"S{i}" for i in range(531, 541)]
LEVEL_COUNTS = {"introductory": 3, "intermediate": 3, "upper-university": 4}
RELATIONS = {"S531": 2, "S532": 2, "S533": 3, "S534": 3, "S535": 2, "S536": 3, "S537": 4, "S538": 4, "S539": 4, "S540": 4}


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
    assert all(lf.STRUCTURES[s].domain == "acoustics" for s in SIDS)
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
        if not info.name.startswith(("lib", "library")) or info.name == "lib_m250p4_b14":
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

def _db(x: float) -> float:
    return 10.0 * math.log10(x)


def _s531(q: float) -> float:  # q m further out: intensity level of the loudspeaker, dB
    return _db(0.040 / (4.0 * math.pi * (2.5 + q) ** 2) / 1e-12)


def _s532(q: float) -> float:  # q cm more pipe: lowest resonance of the open pipe, Hz
    return 343.0 / (2.0 * ((60.0 + q) / 100.0 + 1.2 * 0.02))


def _s533(q: float) -> float:  # q cm more board: level behind the limp partition, dB
    x = math.pi * 500.0 * 700.0 * ((2.0 + q) / 100.0) / (1.20 * 343.0)
    return 86.0 - _db(1.0 + x * x)


def _s534(q: float) -> float:  # q mm/s more belt speed: shortening of the wavelength of the echo, nm
    u = (60.0 + q) / 1000.0
    echo = 5.0e6 * (1480.0 + u) / (1480.0 - u)
    return (1480.0 / 5.0e6 - 1480.0 / echo) * 1e9


def _s535(q: float) -> float:  # q g more clay: beat frequency of the forks, Hz
    return 128.0 * (1.0 - math.sqrt(50.0 / (50.0 + 1.5 + q)))


def _s536(q: float) -> float:  # q cm more foam: level at the far face, dB
    return 92.0 - _db(math.e) * 14.0 * (20.0 + q) / 100.0


def _s537(q: float) -> float:  # q m more cable: pressure level at the hydrophone, dB re 1 micropascal
    r = 350.0 + q
    intensity = 600.0 / (4.0 * math.pi * r * r) * 10.0 ** (-12.0 * r / 1000.0 / 10.0)
    return 20.0 * math.log10(math.sqrt(intensity * 1025.0 * 1500.0) / 1e-6)


def _s538(q: float) -> float:  # q m2 more boards: reverberation time, s
    absorption = 0.05 * (236.0 - 18.0 - q) + 0.65 * (18.0 + q)
    return 0.161 * 240.0 / absorption


def _s539(q: float) -> float:  # q m further out on the bisector: level of the two loudspeakers in phase, dB
    d = math.hypot(1.0 + q, 1.6 / 2.0)
    p1 = math.sqrt(1.20 * 343.0 * 2.0e-4 / (4.0 * math.pi * d * d))
    return 20.0 * math.log10(2.0 * p1 / 20e-6)


def _s540(q: float) -> float:  # q cm more longer branch: attenuation of the Herschel-Quincke tube, dB
    l1, l2, g = 0.80, (110.0 + q) / 100.0, 0.40
    ph = math.pi * 300.0 * (l2 - l1) / 343.0
    ratio = (math.exp(-2 * g * l1) + math.exp(-2 * g * l2) + 2.0 * math.exp(-g * (l1 + l2)) * math.cos(2.0 * ph)) / 4.0
    return -_db(ratio)


# the answer with the role quantity q in the R role (display unit of q), instance 0
R_FORMS = {"S531": _s531, "S532": _s532, "S533": _s533, "S534": _s534, "S535": _s535, "S536": _s536, "S537": _s537, "S538": _s538,
           "S539": _s539, "S540": _s540}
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


def test_composition_c_only_and_the_recorded_absences(certs):
    assert [s for s in SIDS if SPECS[s].cancelling is not None] == ["S534"]
    assert "c_familiarity_tag" not in certs["S534"]["failed"] and "c_heldout_two_certified" in certs["S534"]["checks"]


# --- (c) the physical laws behind the golds ---------------------------------------------------------------------------------------------------

def _instances(sid: str) -> list[dict]:
    return [dict(i) for i in lf.STRUCTURES[sid].instances]


def test_s531_and_s539_the_level_follows_the_power_spread_over_the_sphere_and_the_microphone_is_far_from_the_loudspeakers():
    for i in _instances("S531"):
        intensity = i["P"] / (4.0 * math.pi * i["r"] ** 2)
        assert dg.gold_for(lf.STRUCTURES["S531"], i) == pytest.approx(10.0 * math.log10(intensity / i["I0"]), rel=1e-12)
        assert i["r"] > 1.0  # far compared with a small loudspeaker
    for i in _instances("S539"):
        d = math.hypot(i["x"], i["s"] / 2.0)
        p_one = math.sqrt(i["rho"] * i["c"] * i["P"] / (4.0 * math.pi * d * d))
        assert i["rho"] * i["c"] * (i["P"] / (4.0 * math.pi * d * d)) == pytest.approx(p_one ** 2, rel=1e-12)  # I = p^2/(rho c)
        assert dg.gold_for(lf.STRUCTURES["S539"], i) == pytest.approx(20.0 * math.log10(2.0 * p_one / (i["p0"] * 1e-6)), rel=1e-9)
        assert dg.gold_for(lf.STRUCTURES["S539"], i) > 20.0 * math.log10(p_one / (i["p0"] * 1e-6)) + 5.9  # two in-phase pressures add: six decibels above one speaker


def test_s532_the_open_pipe_has_half_a_wavelength_in_its_effective_length_and_a_small_radius():
    for i in _instances("S532"):
        leff = i["L"] / 100.0 + 1.2 * i["a"] / 100.0
        f = dg.gold_for(lf.STRUCTURES["S532"], i)
        assert f == pytest.approx(i["c"] / (2.0 * leff), rel=1e-12)
        assert i["c"] / f == pytest.approx(2.0 * leff, rel=1e-12)
        assert i["a"] / 100.0 < 0.1 * i["c"] / f  # the radius is small compared with the wavelength, even after the longest R (which lengthens the pipe)
        assert 2.0 * f == pytest.approx(i["c"] / leff, rel=1e-12)  # the next mode has a whole wavelength in the effective length


def test_s533_the_limp_partition_transmits_the_fraction_one_over_one_plus_x_squared():
    for i in _instances("S533"):
        z = i["rho"] * i["c"]
        mass = i["rw"] * i["d"] / 100.0
        w = 2.0 * math.pi * i["f"]
        x = math.pi * i["f"] * mass / z
        transmitted = 4.0 * z * z / (4.0 * z * z + (w * mass) ** 2)  # |2 Z/(2 Z + i w m)|^2
        assert transmitted == pytest.approx(1.0 / (1.0 + x * x), rel=1e-12)
        assert dg.gold_for(lf.STRUCTURES["S533"], i) == pytest.approx(i["Lin"] + 10.0 * math.log10(transmitted), rel=1e-12)
        assert x > 10.0  # a heavy board: the incident intensity is cut by more than twenty decibels


def test_s534_the_echo_of_a_point_reflector_and_the_speed_is_far_below_the_speed_of_sound():
    for i in _instances("S534"):
        u = i["v"] / 1000.0  # the bead moves straight towards the probe along the line joining them
        assert (i["v"] + 42.0) / 1000.0 / i["c"] < 1e-3
        f0 = i["f0"] * 1e6
        echo = f0 * (i["c"] + u) / (i["c"] - u)
        exact = (i["c"] / f0 - i["c"] / echo) * 1e9  # nm
        assert dg.gold_for(lf.STRUCTURES["S534"], i) == pytest.approx(exact, rel=1e-9)
        assert echo - f0 > 2.0 * f0 * u / i["c"]  # the exact law is a little above its linear limit; the gold is the exact law
        assert exact == pytest.approx(lf._solve_belt_shift(f0, i["c"], i["v"] / 1000.0) * 1e9, rel=1e-6)


def test_s534_c_the_distance_of_the_bead_from_the_probe_cancels_in_the_echo_frequency():
    for i in _instances("S534")[:2]:
        f0, c = i["f0"] * 1e6, i["c"]
        u = i["v"] / 1000.0
        values = []
        for q in (0.004, 0.011, 0.5):
            def arrival(t_sent: float) -> float:
                met = (q + c * t_sent) / (c + u)  # the front meets the bead
                return met + (q - u * met) / c  # and is back at the probe
            values.append((c / f0 - c * (arrival(1.0 / f0) - arrival(0.0))) * 1e9)
        assert values[0] == pytest.approx(values[1], rel=1e-5) and values[1] == pytest.approx(values[2], rel=1e-3)
        assert values[0] == pytest.approx(dg.gold_for(lf.STRUCTURES["S534"], i), rel=1e-4)


def test_s535_the_loaded_fork_is_lower_and_the_beat_stays_a_beat_after_the_largest_r():
    for i in _instances("S535"):
        f1 = i["f0"] * math.sqrt(i["me"] / (i["me"] + i["mc"]))
        assert dg.gold_for(lf.STRUCTURES["S535"], i) == pytest.approx(i["f0"] - f1, rel=1e-9)
        k = i["me"] / 1e3 * (2.0 * math.pi * i["f0"]) ** 2  # the stiffness fixed by the unloaded fork gives the same f1
        assert math.sqrt(k / ((i["me"] + i["mc"]) / 1e3)) / (2.0 * math.pi) == pytest.approx(f1, rel=1e-12)
        worst = i["f0"] * (1.0 - math.sqrt(i["me"] / (i["me"] + i["mc"] + 3.4)))
        assert i["mc"] + 3.4 < 0.15 * i["me"] and 0.0 < dg.gold_for(lf.STRUCTURES["S535"], i) < worst < 12.0  # small loading, a slow beat


def test_s536_the_foam_passes_exp_minus_alpha_d_and_absorbs_noticeably():
    for i in _instances("S536"):
        d = i["d"] / 100.0
        gold = dg.gold_for(lf.STRUCTURES["S536"], i)
        assert gold == pytest.approx(i["Lin"] - 10.0 * math.log10(math.e) * i["al"] * d, rel=1e-12)
        assert 0.1 < i["al"] * d < 6.0  # neither transparent nor opaque


def test_s537_the_water_is_deeper_than_the_range_premise_and_absorption_matters():
    for i in _instances("S537"):
        spread = i["P"] / (4.0 * math.pi * i["r"] ** 2) * 10.0 ** (-i["al"] * i["r"] / 10000.0)
        gold = 20.0 * math.log10(math.sqrt(spread * i["rho"] * i["c"]) / (i["pr"] * 1e-6))
        assert dg.gold_for(lf.STRUCTURES["S537"], i) == pytest.approx(gold, rel=1e-9)
        assert i["al"] * i["r"] / 1000.0 > 1.0  # the absorption loses more than a decibel, so neglecting it is a real error


def test_s538_sabine_holds_for_a_room_that_is_not_heavily_damped_after_the_largest_r():
    for i in _instances("S538"):
        longest = max(m.S538.values + m.S538.heldout_values)
        assert i["S"] - i["St"] - longest > 0.0
        absorption = i["ap"] * (i["S"] - i["St"] - longest) + i["at"] * (i["St"] + longest)
        assert absorption / i["S"] < 0.2  # the mean absorption coefficient stays below one fifth
        base = i["ap"] * (i["S"] - i["St"]) + i["at"] * i["St"]
        assert dg.gold_for(lf.STRUCTURES["S538"], i) == pytest.approx(i["ks"] * i["V"] / base, rel=1e-12)
        assert 24.0 * math.log(10.0) / i["ks"] == pytest.approx(343.2, rel=1e-3)  # Sabine's constant goes with a speed of sound of about 343 m/s


def test_s540_the_quincke_tube_is_below_its_null_after_the_largest_r_and_equals_the_phasor_mean():
    for i in _instances("S540"):
        longest = max(m.S540.values + m.S540.heldout_values)
        l1, l2 = i["l1"] / 100.0, i["l2"] / 100.0
        k = 2.0 * math.pi * i["f"] / i["c"]
        mean = 0.5 * (complex(math.cos(k * l1), -math.sin(k * l1)) * math.exp(-i["g"] * l1) + complex(math.cos(k * l2), -math.sin(k * l2)) * math.exp(-i["g"] * l2))
        assert dg.gold_for(lf.STRUCTURES["S540"], i) == pytest.approx(-10.0 * math.log10(abs(mean) ** 2), rel=1e-9)
        assert math.pi * i["f"] * (l2 - l1 + longest / 100.0) / i["c"] < 0.9 * math.pi / 2.0  # the longest branch stays short of the first null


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
        "S531": "the trolley that carries the day's glassware has been wheeled away from the bench, to leave room at the bench, to add",
        "S532": "the telescopic pointer on the lecture bench has been drawn out a further stretch, to reach the top of the diagram, to add",
        "S533": "a further sheet of plywood has been laid under the foot of the spectrometer stand on the side bench to add",
        "S534": "the paper drive of the chart recorder has been set to run faster, to resolve the traces, to add",
        "S535": "a further paper clip has been hung on the spring balance on the stand at the end of the bench, to stretch it further, to add",
        "S536": "a further rod has been screwed into the top of the retort stand on the bench, to bring the clamp to the beaker, to add",
        "S537": "a further length of cable has been spliced onto the end of the reel of signal cable in the instrument hut, to reach the mast, to add",
        "S538": "a further dust sheet has been laid over the bare instruments on the shelves of the apparatus store to add",
        "S539": "the mobile whiteboard on castors has been rolled away from the bench, to be read by the whole class, to add",
        "S540": "the telescopic arm of the magnifier over the log book has been drawn out a further stretch, to bring the lens over the page, to add"}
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
    spec = SPECS["S531"]
    assert "reversal_free" in spec_cert("S531", with_pair(spec, 1, d_attach="On an earlier day, for one run, the microphone had been moved straight out from the loudspeaker along the same line and then returned, to add"))["failed"]
    assert "consequence_free" in spec_cert("S531", with_pair(spec, 0, r_attach="the stand of the microphone is drawn out, so that the level is lower, to add"))["failed"]
    assert "marker_free" in spec_cert("S531", with_pair(spec, 0, d_attach="the trolley of glassware that is idle is wheeled away from the bench to add"))["failed"]
    assert "remoteness_free_d" in spec_cert("S531", with_pair(spec, 0, d_attach="the trolley of glassware is wheeled away from the bench in the next room to add"))["failed"]


def test_a_co_present_d_on_the_target_and_a_same_object_d_without_a_time_anchor_are_rejected():
    spec = SPECS["S531"]
    assert "d_not_on_target" in spec_cert("S531", with_pair(spec, 0, d_attach="the microphone is moved out from the loudspeaker to add"))["failed"]
    assert "d_not_on_target" in spec_cert("S531", with_pair(spec, 1, d_attach="Before the level is read, the microphone had been moved out to add"))["failed"]
    assert "d0_refers_to_scene_object" in spec_cert("S531", dataclasses.replace(spec, scene_refs=("sofa",)))["failed"]


def test_a_changed_value_set_breaks_hygiene():
    s521 = SPECS["S531"]
    assert "value_hygiene" in spec_cert("S531", dataclasses.replace(s521, values=(2.5, 3.3, 4.2)))["failed"]  # 2.5 m is the distance stated in the base text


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




def test_the_batch_has_one_c_no_k_and_the_reasons_for_every_absence_are_recorded():
    c_ids = sorted(s for s in SIDS if SPECS[s].cancelling is not None)
    assert c_ids == ["S534"] and all(SPECS[s].conditional is None for s in SIDS)
    assert set(m.NO_C) == set(SIDS) - set(c_ids) and set(m.NO_K) == set(SIDS) and not m.K_KINDS and not m.INFEASIBLE
    assert SPECS["S534"].cancelling.familiarity == "uncommon"
    assert all(len(reason) >= r2.MIN_RATIONALE for reason in [*m.NO_C.values(), *m.NO_K.values()])
    assert "fake" in m.NO_K["S537"]
