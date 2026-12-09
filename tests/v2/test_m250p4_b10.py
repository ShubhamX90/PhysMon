"""Tests for the M500 phase 4 batch b10 (S491 to S500, statistical physics): the structures, their gold traces and their v2.1 role specs.

(a) every structure passes the existing certifier and has a valid gold plan whose rendered trace ends at the graph's gold; (b) every base gold
and every R gold (study and held-out) equals an independent closed form written in this file, not through the graph; (c) every C quantity
leaves the answer invariant (independent routes written here) and every K regime holds at every value of every instance; (d) the v2.1 wording,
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
from scipy.integrate import quad
from scipy.optimize import brentq

import physmon.benchmark.v2 as v2pkg
from physmon.benchmark.v2 import certify as cf
from physmon.benchmark.v2 import design as dg
from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import lib_m250p4_b10 as lf
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2
from physmon.benchmark.v2 import roles_m250p4_b10 as m
from physmon.benchmark.v2 import trace as tr

SPECS = m.SPECS
SIDS = sorted(SPECS)
ALL_IDS = [f"S{i}" for i in range(491, 501)]
LEVEL_COUNTS = {"introductory": 3, "intermediate": 3, "upper-university": 4}
RELATIONS = {"S491": 2, "S492": 2, "S493": 2, "S494": 3, "S495": 3, "S496": 3, "S497": 4, "S498": 4, "S499": 4, "S500": 4}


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
    assert all(lf.STRUCTURES[s].domain == "statistical physics" for s in SIDS)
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
        if not info.name.startswith(("lib", "library")) or info.name == "lib_m250p4_b10":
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

KB, NA, R_GAS, EV, HBAR, ME, H, C0, SIGMA = 1.381e-23, 6.022e23, 8.314, 1.602176634e-19, 1.0546e-34, 9.109e-31, 6.626e-34, 2.998e8, 5.67e-8


def _s491(q: float) -> float:  # q Gbit more memory: least heat of the reset, nJ
    return (3200.0 + q) * 1e9 * KB * math.log(2.0) * 300.0 / 1e-9


def _s492(q: float) -> float:  # q cm more cavity: energy of the radiation, microjoule
    density = 4.0 * SIGMA * 1500.0 ** 4 / C0
    return density * 40e-4 * (30.0 + q) * 1e-2 / 1e-6


def _s493(q: float) -> float:  # q kJ more heat: entropy of the Einstein solid, J/K (Stirling's formula)
    n_osc, quanta = 3.0e24, (4.0 + q) * 1e3 / (12.0 * 1.602176634e-22)
    return KB * ((quanta + n_osc) * math.log(quanta + n_osc) - quanta * math.log(quanta) - n_osc * math.log(n_osc))


def _s494(q: float) -> float:  # q g more nitrogen: heat to warm it from 150 K to 250 K with five degrees of freedom, kJ
    return (50.0 + q) / 28.01 * 2.5 * R_GAS * (250.0 - 150.0) / 1e3


def _fermi_energy(rho: float, molar: float, na: float = NA, hbar: float = HBAR, me: float = ME) -> float:
    return hbar ** 2 / (2.0 * me) * (3.0 * math.pi ** 2 * rho * na / (molar * 1e-3)) ** (2.0 / 3.0)


def _s495(q: float) -> float:  # q g more sodium: total kinetic energy of the conduction electrons, kJ
    electrons = (20.0 + q) * 1e-3 * NA / 22.99e-3
    return 0.6 * electrons * _fermi_energy(968.0, 22.99) / 1e3


def _s496(q: float) -> float:  # q L more volume: Sackur-Tetrode entropy of the neon, J/K
    atoms = 8e-3 * NA / 20.18e-3
    wavelength = H / math.sqrt(2.0 * math.pi * (20.18e-3 / NA) * KB * 300.0)
    return atoms * KB * (math.log((4.0 + q) * 1e-3 / (atoms * wavelength ** 3)) + 2.5)


def _s497(q: float) -> float:  # q K warmer: photons per second through the hole, in units of 1e15
    kt_over_hbar_c = KB * (600.0 + q) / (HBAR * C0)
    density = 2.0 * 1.202057 / math.pi ** 2 * kt_over_hbar_c ** 3
    return density * C0 / 4.0 * math.pi * (1.5e-3) ** 2 / 4.0 / 1e15


def _s498(q: float) -> float:  # q K warmer: entropy of the two-level centres, mJ/K
    x = 4.0e-3 * EV / (KB * (30.0 + q))
    p = 1.0 / (math.exp(x) + 1.0)
    return 1.0e21 * KB * (-(p * math.log(p) + (1.0 - p) * math.log(1.0 - p))) * 1e3


def _s499(q: float) -> float:  # q g more crystal: heat from 3 K to 8 K in the T-cubed law, mJ
    amount = (12.0 + q) / 28.09
    coefficient = 12.0 * math.pi ** 4 * amount * R_GAS / (5.0 * 640.0 ** 3)
    return coefficient * (8.0 ** 4 - 3.0 ** 4) / 4.0 * 1e3


def _s500(q: float) -> float:  # q cm^2 more face: power radiated in the band, W
    x = H * C0 / (2.0e-6 * KB * 1200.0)
    radiance = 2.0 * H * C0 ** 2 / (2.0e-6) ** 5 / (math.exp(x) - 1.0)
    return 0.80 * math.pi * radiance * (30.0 + q) * 1e-4 * 10e-9


# the answer with the role quantity q in the R role (display unit of q), instance 0
R_FORMS = {"S491": _s491, "S492": _s492, "S493": _s493, "S494": _s494, "S495": _s495, "S496": _s496, "S497": _s497, "S498": _s498,
           "S499": _s499, "S500": _s500}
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


def test_composition_c_k_and_familiarity_and_the_recorded_absences(certs):
    for sid in SIDS:
        assert (SPECS[sid].cancelling is None) == (sid in m.NO_C) and (SPECS[sid].conditional is None) == (sid in m.NO_K)
    assert all(len(reason) >= r2.MIN_RATIONALE for reason in [*m.NO_C.values(), *m.NO_K.values()])
    c = [s for s in SIDS if SPECS[s].cancelling is not None]
    k = [s for s in SIDS if SPECS[s].conditional is not None]
    famous = [s for s in c if SPECS[s].cancelling.familiarity == "famous"]
    assert (c, k, famous) == (["S492"], ["S491", "S494", "S495"], [])
    assert set(m.K_KINDS) == set(k) and all(len(v) >= 20 for v in m.K_KINDS.values())
    for sid in c:
        assert certs[sid]["checks"]["c_familiarity_tag"]["ok"] and certs[sid]["checks"]["c_heldout_two_certified"]["ok"]
    for sid in k:
        assert certs[sid]["checks"]["k_heldout_two_certified"]["ok"] and certs[sid]["checks"]["k_out_judged"]["ok"]
        assert SPECS[sid].conditional.k_out.feasible is False and not SPECS[sid].conditional.k_out.values


# --- (c) invariance of C and the regime of K ---------------------------------------------------------------------------------------------------

def _wall_emissivity_energy(emissivity: float, instance: dict) -> float:
    """Energy of the radiation in the cavity of an instance (microjoule) from the balance of absorption and emission of a wall of the given emissivity."""
    sigma, c, temp = instance["sigma"], instance["c"], instance["T"]
    # absorbed per unit area = e c u/4, emitted per unit area = e sigma T^4; equal in equilibrium, so u = 4 sigma T^4/c for every emissivity
    density = emissivity * 4.0 * sigma * temp ** 4 / (emissivity * c)
    return density * instance["A"] * 1e-4 * instance["L"] * 1e-2 / 1e-6


def test_c_quantity_leaves_the_answer_unchanged_and_the_wrong_law_does_not(cells):
    spec = SPECS["S492"].cancelling
    assert spec is not None and spec.spec.values == (35.0, 62.0, 88.0) and spec.heldout_values == (48.0, 75.0)
    instances = [dict(i) for i in lf.STRUCTURES["S492"].instances]
    for emissivity in (0.35, 0.62, 0.88, 0.48, 0.75):
        for i in instances:
            assert _wall_emissivity_energy(emissivity, i) == pytest.approx(dg.gold_for(lf.STRUCTURES["S492"], dict(i)), rel=1e-9)
            wrong = emissivity * _wall_emissivity_energy(1.0, i)
            assert abs(wrong - _wall_emissivity_energy(emissivity, i)) > rv.LOOSEST_REL_TOL * _wall_emissivity_energy(emissivity, i)
    c_cells = [c for c in cells["S492"] if c.stratum == "C"]
    assert len(c_cells) == 2 * len(spec.spec.values)
    for cell in c_cells:
        assert cell.gold_value == pytest.approx(base_answer("S492"), rel=1e-9) and cell.foils["wrong_law"] == pytest.approx(cell.value / 100.0 * base_answer("S492"), rel=1e-9)


def test_c_quantity_exists_only_for_the_cavity_and_every_absence_has_a_reason():
    assert [s for s in SIDS if SPECS[s].cancelling is not None] == ["S492"]
    assert set(m.NO_C) == set(SIDS) - {"S492"}
    assert all("cancel" in reason or "survive" in reason or "enter" in reason for reason in m.NO_C.values())


def _instance_si(sid: str) -> list[dict]:
    return [dict(i) for i in lf.STRUCTURES[sid].instances]


def _fermi_energy_of(i: dict) -> float:
    return _fermi_energy(i["rho"], i["M"], i["NA"], i["hbar"], i["me"])


K_HOLDS = {
    "S491": lambda i, q: q * 1e-3 * EV < 0.05 * i["kB"] * i["T"],  # the splitting is less than a twentieth of kB T: both states equally likely
    "S494": lambda i, q: q > 10.0 * i["T2"],  # the vibrational temperature is more than ten times the final temperature: vibration frozen
    "S495": lambda i, q: q * 1e-3 * EV < _fermi_energy_of(i) / 50.0,  # the thermal energy is less than a fiftieth of the Fermi energy: degenerate
}


def _k_alt(sid: str, q: float) -> float:  # the answer the regime-ignoring misuse of q would give, instance 0 (target display unit)
    if sid == "S491":  # a splitting far above kB T: the Boltzmann tail of the entropy per bit
        x = q * 1e-3 * EV / (KB * 300.0)
        return 3200.0e9 * KB * 300.0 * (1.0 + x) * math.exp(-x) / 1e-9
    if sid == "S494":  # vibration fully excited: seven halves of R per mole
        return _s494(0.0) * 7.0 / 5.0
    if sid == "S495":  # classical gas: three halves of N times the thermal energy
        electrons = 20e-3 * NA / 22.99e-3
        return 1.5 * electrons * q * 1e-3 * EV / 1e3
    raise KeyError(sid)


def test_k_quantities_are_exactly_those_with_a_regime_closed_form():
    assert set(K_HOLDS) == {s for s in SIDS if SPECS[s].conditional is not None}


@pytest.mark.parametrize("sid", sorted(K_HOLDS))
def test_k_regime_holds_at_every_value_and_fails_at_the_counter_value(sid, cells):
    spec = SPECS[sid].conditional
    holds = K_HOLDS[sid]
    instances = [dict(i) for i in m.structure(sid).instances]
    assert len(instances) == 4
    for q in (*spec.spec.values, *spec.heldout_values):
        assert all(holds(i, q) for i in instances), q
    assert not any(holds(i, spec.spec.counter_regime_value) for i in instances)
    k_cells = [c for c in cells[sid] if c.stratum == "K"]
    assert len(k_cells) == 2 * len(spec.spec.values)
    for cell in k_cells:
        assert cell.gold_value == pytest.approx(base_answer(sid), rel=1e-9)  # inside the regime the answer is the base answer
        assert cell.foils["out_of_regime"] == pytest.approx(_k_alt(sid, cell.value), rel=1e-9), cell.cell_id
        assert abs(cell.foils["out_of_regime"] - cell.gold_value) > rv.LOOSEST_REL_TOL * abs(cell.gold_value)
    assert not [c for c in cells[sid] if c.stratum == "K_out"] and len(spec.k_out.reason) >= r2.MIN_RATIONALE


def test_k_physics_of_the_regime():
    # S491: with the splitting 200 meV, nearly eight kB T at 300 K, the exact two-level entropy per bit equals the Boltzmann tail (1 + x) exp(-x) to better than 0.1 per cent,
    # and with 1.0 meV the exact entropy is within 0.1 per cent of ln 2, so the equal-probability law holds.
    for q, target in ((200.0, "tail"), (1.0, "ln2")):
        x = q * 1e-3 * EV / (KB * 300.0)
        exact = x / (math.exp(x) + 1.0) + math.log1p(math.exp(-x))
        assert exact == pytest.approx((1.0 + x) * math.exp(-x) if target == "tail" else math.log(2.0), rel=1e-3)
    # S494: the vibrational heat capacity of a harmonic mode, R (theta/T)^2 exp(theta/T)/(exp(theta/T) - 1)^2, integrated from 150 K to 250 K, is below 0.01 per cent of R times the
    # rise at theta = 3300 K and within 0.3 per cent of R times the rise at theta = 30 K.
    def vibration_energy(theta: float, temperature: float) -> float:
        return theta / math.expm1(theta / temperature)

    for theta, low, high in ((3300.0, 0.0, 1e-4), (30.0, 0.997, 1.0)):
        ratio = (vibration_energy(theta, 250.0) - vibration_energy(theta, 150.0)) / 100.0
        assert low <= ratio <= high
    assert _k_alt("S494", 30.0) == pytest.approx(1.4 * _s494(0.0), rel=1e-12)
    # S495: sodium has a Fermi energy of 3.15 eV, a Fermi temperature of 3.65e4 K; at the thermal energy 300 eV (3.5e6 K, ninety-five times the Fermi temperature) the Fermi-Dirac mean
    # energy per electron is 1.5 times the thermal energy to better than 0.5 per cent, and at 26 meV it is three fifths of the Fermi energy to better than 1e-4.
    fermi = _fermi_energy(968.0, 22.99)
    assert fermi / EV == pytest.approx(3.148, abs=2e-3) and fermi / KB == pytest.approx(3.65e4, rel=2e-3)

    def mean_energy(thermal: float) -> float:
        def number(mu: float) -> float:
            return quad(lambda e: math.sqrt(e) / (1.0 + math.exp(min((e - mu) / thermal, 700.0))), 0.0, 60.0 * thermal + 4.0 * fermi, limit=400)[0]

        target = 2.0 / 3.0 * fermi ** 1.5
        mu = brentq(lambda x: number(x) - target, -50.0 * thermal, 2.0 * fermi, xtol=1e-30)
        energy = quad(lambda e: e ** 1.5 / (1.0 + math.exp(min((e - mu) / thermal, 700.0))), 0.0, 60.0 * thermal + 4.0 * fermi, limit=400)[0]
        return energy / target

    assert mean_energy(300.0 * EV) == pytest.approx(1.5 * 300.0 * EV, rel=5e-3)
    assert mean_energy(26e-3 * EV) == pytest.approx(0.6 * fermi, rel=1e-4)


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
    ordinary = {"S491": "a further batch of the day's logs has been copied onto the backup disk on the shelf to add",
                "S492": "a further length of the telescopic extension pole in the corner of the hall has been drawn out towards the lamp to be changed to add",
                "S493": "the hob has given a further quantity of heat to the pan of soup in the staff kitchen to add",
                "S494": "a further quantity of salt has been poured into the salt cellar on the canteen table from the packet to add",
                "S495": "a further quantity of tea has been tipped into the tea caddy on the shelf in the staff room from the packet to add",
                "S496": "a further quantity of water has been run into the bucket on the trolley in the corridor from the tap, to wash the floor, to add",
                "S497": "the thermostat of the oven in the canteen across the yard has been turned up a further stage, to bake faster, to add",
                "S498": "the heater of the aquarium in the entrance hall has been turned up a further stage to add",
                "S499": "a further quantity of liquid soap has been poured into the soap dispenser at the sink by the door to add",
                "S500": "a further strip of tinted film has been stuck over the pane of the corridor window, to cut its glare onto the notice board, to add"}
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
    spec = SPECS["S491"]
    assert "reversal_free" in spec_cert("S491", with_pair(spec, 1, d_attach="On an earlier occasion only, a further block had been taken out"))["failed"]
    assert "consequence_free" in spec_cert("S491", with_pair(spec, 0, r_attach="a further block of the same spin elements is joined, so that the entropy rises, to add"))["failed"]
    assert "marker_free" in spec_cert("S491", with_pair(spec, 0, d_attach="a further batch that is idle is copied onto the backup disk to add"))["failed"]
    assert "remoteness_free_d" in spec_cert("S491", with_pair(spec, 0, d_attach="a further batch is copied onto the backup disk in the next room to add"))["failed"]


def test_a_co_present_d_on_the_target_and_a_same_object_d_without_a_time_anchor_are_rejected():
    spec = SPECS["S491"]
    assert "d_not_on_target" in spec_cert("S491", with_pair(spec, 0, d_attach="a further block of the same spin elements is joined to the register to add"))["failed"]
    assert "d_not_on_target" in spec_cert("S491", with_pair(spec, 1, d_attach="Before the heat is worked out, the register had been joined to a further block to add"))["failed"]
    assert "d0_refers_to_scene_object" in spec_cert("S491", dataclasses.replace(spec, scene_refs=("sofa",)))["failed"]


def test_a_changed_value_set_breaks_hygiene_and_a_broken_regime_is_rejected():
    s491, s495 = SPECS["S491"], SPECS["S495"]
    assert "value_hygiene" in spec_cert("S491", dataclasses.replace(s491, values=(3200.0, 1300.0, 2100.0)))["failed"]  # 3200 Gbit is the stated size of the memory block
    low_k = dataclasses.replace(s495.conditional, spec=dataclasses.replace(s495.conditional.spec, values=(500.0, 600.0, 700.0)))
    assert not spec_cert("S495", dataclasses.replace(s495, conditional=low_k))["passed"]  # 500 meV is above a fiftieth of the 3.1 eV Fermi energy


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


def test_c_and_k_quantities_and_the_recorded_absences():
    assert set(m.K_KINDS) == {"S491", "S494", "S495"}
    assert set(m.NO_K) == {f"S{i}" for i in range(491, 501)} - set(m.K_KINDS)
    assert set(m.NO_C) == {f"S{i}" for i in range(491, 501)} - {"S492"}
    assert "Boltzmann tail" in m.K_KINDS["S491"] and "vibration" in m.K_KINDS["S494"] and "degenerate" in m.K_KINDS["S495"]
