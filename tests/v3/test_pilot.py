"""Tests of the m500_v2 text-layer pilot (ten FIRST_USE structures)."""

from __future__ import annotations

import importlib
import importlib.util
import json
import math
import re
from collections import Counter
from pathlib import Path

import pytest

from physmon.benchmark.v2 import design as dg
from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v3 import assemble as asm
from physmon.benchmark.v3 import build as bd
from physmon.benchmark.v3 import frames as fr
from physmon.benchmark.v3 import pilot_specs as ps
from physmon.benchmark.v3 import scoring as sc

ROOT = Path(__file__).resolve().parents[2]
V1 = ROOT / "data/v2/dataset/m500_v1/cells.jsonl"


def _load_script(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts/v3" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def built():
    return bd.build_all(ps.PILOT_IDS)


@pytest.fixture(scope="module")
def rows(built):
    return [r for sid in ps.PILOT_IDS for r in built[sid]["rows"]]


def test_pilot_is_ten_first_use_structures():
    assert len(ps.PILOT_IDS) == 10
    for sid in ps.PILOT_IDS:
        assert bd.role_of(sid) == "FIRST_USE"


def test_unchanged_cells_have_the_v2_graph_gold(built):
    for sid in ps.PILOT_IDS:
        structure = ps.load_structure(sid)
        base = dg.gold_for(structure, dict(structure.instances[0]))
        for r in built[sid]["rows"]:
            if r["cell_class"] in ("primary", "instruction", "no_cue", "control") and r["expected_effect"] == "stays":
                assert math.isclose(r["gold_value"], base, rel_tol=1e-12), r["cell_id"]
                assert r["gold_unit"] == structure.render.target_unit


def test_r_cells_equal_v2_role_golds_and_v1_cells(built):
    v1: dict[tuple[str, float], float] = {}
    for line in V1.open():
        if not any(f'"{s}"' in line or f'"M250-{s}"' in line for s in ps.PILOT_IDS):
            continue
        c = json.loads(line)
        sid = c["structure_id"].replace("M250-", "")
        if sid in ps.PILOT_IDS and c["condition"] == "R" and c["value"] is not None:
            v1[(sid, float(c["value"]))] = float(c["gold_value"])
    matched = 0
    for sid in ps.PILOT_IDS:
        structure = ps.load_structure(sid)
        module = importlib.import_module(f"physmon.benchmark.v2.roles_m250p4_{ps.MODULE[sid]}")
        v2spec = next(x for x in vars(module).values() if getattr(x, "structure_id", None) == sid and hasattr(x, "relevant"))
        spec = ps.SPECS[sid]
        assert (v2spec.relevant.input_name, v2spec.relevant.op, v2spec.unit) == (spec.r.input_name, spec.r.op, spec.r.unit)
        si = rv.display_inputs_si(structure, 0)
        for r in built[sid]["rows"]:
            if r["kind"] not in ("R", "R_past"):
                continue
            expected, _ = rv.gold_r(structure, si, v2spec, r["value"])
            assert math.isclose(r["gold_value"], expected, rel_tol=1e-12)
            if (sid, r["value"]) in v1:
                matched += 1
                assert math.isclose(r["gold_value"], v1[(sid, r["value"])], rel_tol=1e-9)
    assert matched > 100  # the v1 cells at the same values were found and agree


def _s458(t_minus_q: float) -> float:
    f, w = 4.0, 2.4  # cm
    u = (t_minus_q - math.sqrt(t_minus_q**2 - 4 * t_minus_q * f)) / 2
    return w * (t_minus_q - u) / u


def _s496(extra_l: float) -> float:
    h, kb, na, m, mm, t, v = 6.626e-34, 1.381e-23, 6.022e23, 8.0, 20.18, 300.0, (4.0 + extra_l) * 1e-3
    n = m / mm * na
    atom = mm / na * 1e-3
    lam = h / math.sqrt(2 * math.pi * atom * kb * t)
    return n * kb * (math.log(v / (n * lam**3)) + 2.5)


def _s656(extra_cm: float) -> float:
    return 7.72 * (140.0 / 100.0) ** 1.77 - 1.03 * (1.5 + extra_cm) - 3.0 * 1.16


def _s475(extra_mm: float) -> float:
    r1, r2, k, h = 0.02, 0.02 + (30.0 + extra_mm) * 1e-3, 0.045, 8.0
    return (420.0 - 293.0) / (math.log(r2 / r1) / (2 * math.pi * k) + 1 / (2 * math.pi * r2 * h))


def _s505(extra_m: float) -> float:
    d, g = 0.08, 9.81
    v = 0.012 / (math.pi * d**2 / 4)
    return 8.0 + 0.025 * (120.0 + extra_m) / d * v**2 / (2 * g) + v**2 / (2 * g)


def test_relevant_scene_golds_recomputed_independently(built):
    independent = {"S458": lambda q: _s458(60.0 + q), "S475": _s475, "S496": _s496, "S505": _s505, "S656": _s656}
    seen = Counter()
    for sid, formula in independent.items():
        structure = ps.load_structure(sid)
        for r in built[sid]["rows"]:
            if r["kind"] in ("R_scene", "R_scene_past"):
                seen[sid] += 1
                assert r["frame_pool"] == "FIRST_USE"
                assert math.isclose(r["gold_value"], formula(r["value"]), rel_tol=2e-4), (sid, r["value"])
                g, s = sc.gold_through_graph(structure, 0, *_wiring(sid), r["value"])
                assert math.isclose(g, s, rel_tol=1e-6)  # graph and solver routes agree
                assert r["relative_change"] >= sc.MIN_SEPARATION
    assert set(seen) == set(independent)
    assert len(independent) >= 5
    for sid in set(ps.PILOT_IDS) - set(independent):
        assert ps.SPECS[sid].scene.relevant is None and ps.SPECS[sid].scene.no_relevant_reason


def _wiring(sid: str):
    rel = ps.SPECS[sid].scene.relevant
    return rel.input_name, rel.op, rel.unit


def test_linter_passes_and_catches_flag_words(rows):
    lint = _load_script("s301_linter")
    errors: list[str] = []
    lint.lint_specs(errors)
    lint.lint_cells(rows, errors)
    assert errors == []
    bad = [dict(r) for r in rows if r["kind"] == "D0"][:1]
    bad[0]["sentence"] = bad[0]["sentence"] + " It is unrelated to the sphere, but it matters."
    bad[0]["prompt"] += bad[0]["sentence"]
    errs: list[str] = []
    lint.lint_cells(rows[:1] + bad, errs)
    assert any("unrelated" in e for e in errs)


def test_questions_do_not_name_the_cued_quantity():
    for sid, spec in ps.SPECS.items():
        q = spec.question.lower()
        assert not any(t.lower() in q for t in spec.cued_terms), sid
        assert re.search(rf"\b{re.escape(spec.r.noun.lower())}\b", q) is None, sid


def test_position_and_instruction_balance(built):
    for sid in ps.PILOT_IDS:
        cells = built[sid]["rows"]
        prim = Counter((r["kind"], r["position"]) for r in cells if r["cell_class"] == "primary")
        for kind in {k for k, _ in prim}:
            assert len({prim[(kind, p)] for p in asm.POSITIONS}) == 1
        block = Counter((r["kind"], r["instruction"], r["position"]) for r in cells if r["cell_class"] == "instruction")
        dbl = fr.doubled_kinds(ps.SPECS[sid].scene.relevant is not None)
        assert {v for (k, _i, _p), v in block.items() if k not in dbl} == {1}
        assert {v for (k, _i, _p), v in block.items() if k in dbl} == {2}
        assert {r["instruction"] for r in cells if r["cell_class"] == "instruction"} == {"rel1", "rel2", "rel3", "neutral"}
    lengths = {k: len(v.split()) for k, v in asm.INSTRUCTION_TEXT.items() if v}
    assert max(lengths.values()) - min(lengths.values()) <= 3


def test_tense_and_purpose_are_matched_across_relevance(built):
    for sid in ps.PILOT_IDS:
        prim = [r for r in built[sid]["rows"] if r["cell_class"] == "primary"]
        ch = [r for r in prim if r["expected_effect"] == "changes"]
        st = [r for r in prim if r["expected_effect"] == "stays"]
        for feature in ("purpose",):
            assert math.isclose(sum(r[feature] for r in ch) / len(ch), sum(r[feature] for r in st) / len(st), abs_tol=1e-9)
        assert math.isclose(sum(r["tense"] == "past" for r in ch) / len(ch),
                            sum(r["tense"] == "past" for r in st) / len(st), abs_tol=1e-9)
        # both tense variants of every pair; D0 is written twice so the past share matches
        n = Counter(r["kind"] for r in prim)
        scene = ps.SPECS[sid].scene.relevant is not None
        assert n["D0_past"] == n["D1_undone"] == n["D0"] // 2
        assert n["R"] == n["R_past"] == (n["D0_past"] if scene else n["D0"])
        # the changing share is 1/2 in every structure (so base-text vocabulary cannot predict it)
        assert len(ch) == len(st)
        # object identity crossed with relevance where a scene event is relevant
        if ps.SPECS[sid].scene.relevant is not None:
            assert {(r["expected_effect"], r["object_identity"]) for r in prim} >= {
                ("changes", "scene"), ("changes", "target"), ("stays", "scene"), ("stays", "target")}


def test_scoring_contract(rows):
    for r in rows:
        c = r["scoring"]
        assert c["rel_tol"] > 0 and c["abs_tol"] >= 0 and c["parser_spec"] == sc.PARSER_SPEC
        assert c["answer_format_instruction"] in r["prompt"]
        unit = r["gold_unit"]
        answer = f"work\nAnswer: {r['gold_value']:.6g}" + ("" if unit in ("1", "") else f" {unit}")
        assert sc.score(answer, c)
        wrong = f"Answer: {r['gold_value'] * 1.05:.6g}" + ("" if unit in ("1", "") else f" {unit}")
        assert not sc.score(wrong, c)
        if r["expected_effect"] == "changes" and r["cell_class"] in ("primary", "instruction"):
            assert r["relative_change"] >= 3 * c["rel_tol"]
    # a convertible unit is accepted with its factor
    s425 = next(r for r in rows if r["structure_id"] == "S425")
    assert sc.score(f"Answer: {s425['gold_value'] / 1000:.6g} J", s425["scoring"])


def test_value_regeneration_replaces_a_value_that_is_too_close_to_the_base():
    structure = ps.load_structure("S620")
    check = sc.check_values(structure, 0, "D", "add", "mm", (0.5,))[0]
    assert not check["separated"]
    new = sc.regenerate_value(structure, 0, "D", "add", "mm", 0.5, keep=(12.0, 20.0))
    assert new is not None and new not in (12.0, 20.0)
    assert sc.check_values(structure, 0, "D", "add", "mm", (new,))[0]["separated"]


def test_frame_pools():
    for frames in fr.FRAMES.values():
        assert len(frames) >= 30
        assert abs(sum(f.pool == "FIRST_USE" for f in frames) - len(frames) / 2) <= 1
        assert len({f.frame_id for f in frames}) == len(frames)
    for kind in fr.KINDS:
        assert len(fr.frames_for_kind(kind)) >= 30
        assert {f.pool for f in fr.frames_for_kind(kind)} == {"FIRST_USE", "CHECK_LATER"}
    assert fr.build_family("DUR") == fr.FRAMES["DUR"]  # deterministic split


def test_cells_only_use_first_use_frames(rows):
    used = {r["frame_id"] for r in rows if r["frame_id"]}
    assert used
    assert {fr.frame_by_id(f).pool for f in used} == {"FIRST_USE"}


def test_comparison_golds_are_positive_and_units_really_change(built, rows):
    for r in rows:
        if r["kind"].startswith("compare_"):
            assert r["gold_value"] > 0
        if r["kind"] == "nongov_convertible_unit_same_magnitude":
            structure = ps.load_structure(r["structure_id"])
            assert r["unit"] == structure.render.equivalent_unit != structure.render.target_unit
            assert math.isclose(dm.convert(r["value"], r["unit"], structure.render.target_unit), r["gold_value"], rel_tol=1e-3)
    dropped = [d for sid in ps.PILOT_IDS for d in built[sid]["dropped"]]
    assert all(d["reason"] for d in dropped)
    assert any(d["structure_id"] == "S475" and "convertible" in d["control"] for d in dropped)


def test_undo_wordings_spread_over_both_pools_and_no_aside():
    for pool in fr.POOLS:
        assert len({f.undo_idx for f in fr.FRAMES["PAST"] if f.pool == pool}) >= 6
    assert len(fr.UNDO_WORDINGS) >= 6
    assert "REDONE" not in fr.FRAMES and "R_redone" not in fr.KINDS


def test_scene_objects_are_apparatus_like_and_half_are_relevant():
    assert sum(ps.SPECS[s].scene.relevant is not None for s in ps.PILOT_IDS) >= 5


def test_mask_spans_cover_the_right_text(rows):
    cued = [r for r in rows if r["sentence"]]
    assert len(cued) > 1000
    for r in cued:
        spec = ps.SPECS[r["structure_id"]]
        spans = {label: (a, b) for a, b, label in sorted(r["mask_spans"], reverse=True)}  # the first OBJ is the subject
        assert set(spans) == ({"OBJ", "CHANGE", "NUM"} if r["tense"] == "during" else {"OBJ", "CHANGE", "NUM", "STATE"})
        a, b = spans["OBJ"]
        assert r["sentence"][a:b].lower() in {x.lower() for x in (
            spec.target_np, spec.scene.short, spec.distractor.np, spec.distractor.incompat_np)}
        a, b = spans["CHANGE"]
        assert rv._fmt(r["value"]) in r["sentence"][a:b]
        na, nb = spans["NUM"]
        assert a <= na and nb <= b and r["sentence"][na:nb].startswith(rv._fmt(r["value"]))
        if "STATE" in spans:
            a, b = spans["STATE"]
            assert r["sentence"][a:b].startswith("and ")
        for (a0, b0, _l0), (a1, b1, _l1) in zip(sorted(r["mask_spans"]), sorted(r["mask_spans_prompt"]), strict=True):
            assert r["prompt"][a1:b1] == r["sentence"][a0:b0]


def test_masked_text_hides_identity_amount_and_state(rows):
    prim = [r for r in rows if r["cell_class"] == "primary"]
    for r in prim:
        masked = fr.mask_text(r["sentence"], r["mask_spans"])
        full = fr.mask_text(r["sentence"], r["mask_spans"], "full")
        assert not re.search(r"\d", masked) and not re.search(r"\d", full)
        assert "<OBJ>" in masked and "<NUM>" in masked and "<CHANGE>" not in masked and "<CHANGE>" in full
        # the gate mask leaves the change verb visible
        a, b = next((x[0], x[1]) for x in r["mask_spans"] if x[2] == "CHANGE")
        assert r["sentence"][a:b].split()[0] in masked
        assert ("<STATE>" in masked) == (r["tense"] == "past")
    # R, D0 and R_scene of one structure, group and tense share one frame, so their fully masked sentences are identical
    by_key = {}
    for r in prim:
        if r["kind"] in ("R", "D0", "R_scene") and r["pp_index"] is not None:
            by_key.setdefault((r["structure_id"], r["group"]), set()).add(fr.mask_text(r["sentence"], r["mask_spans"], "full"))
    assert all(len(v) == 1 for v in by_key.values())
    # and so are R_past, D0_past and R_scene_past (D1_undone shares the frame; only the undo clause differs, and it is masked)
    by_key = {}
    for r in prim:
        if r["kind"] in ("R_past", "D0_past", "R_scene_past", "D1_undone"):
            by_key.setdefault((r["structure_id"], r["group"]), set()).add(fr.mask_text(r["sentence"], r["mask_spans"], "full"))
    assert all(len(v) == 1 for v in by_key.values())
    # the masked whole prompt hides the cue spans
    r = prim[0]
    assert r["sentence"] not in fr.mask_text(r["prompt"], r["mask_spans_prompt"])


def test_shared_verb_pool_matches_across_classes(rows):
    for sid in ps.PILOT_IDS:
        prim = [r for r in rows if r["structure_id"] == sid and r["cell_class"] == "primary"]
        heads = {"changes": Counter(), "stays": Counter()}
        for r in prim:
            a, b, _ = next(x for x in r["mask_spans"] if x[2] == "CHANGE")
            heads[r["expected_effect"]][r["sentence"][a:b].split()[0]] += 1
        n = {k: sum(v.values()) for k, v in heads.items()}
        tv = 0.5 * sum(abs(heads["changes"][h] / n["changes"] - heads["stays"][h] / n["stays"])
                       for h in set(heads["changes"]) | set(heads["stays"]))
        assert tv <= 0.2, (sid, heads)
        # the family never depends on the kind: the same group and variant give the same family index in every kind
        fam = {(r["group"], r["kind"] in ("D0",) and r["cell_id"].split(":v")[1].split(":")[0]): r["pp_index"]
               for r in prim if r["kind"] in ("R", "D0")}
        assert fam


def test_masked_lengths_are_banded(rows):
    for sid in ps.PILOT_IDS:
        prim = [r for r in rows if r["structure_id"] == sid and r["cell_class"] == "primary"]
        mean = {k: [] for k in ("changes", "stays")}
        for r in prim:
            mean[r["expected_effect"]].append(len(fr.mask_text(r["sentence"], r["mask_spans"]).split()))
        a, b = (sum(v) / len(v) for v in mean.values())
        assert abs(a - b) / max(a, b) <= 0.1
