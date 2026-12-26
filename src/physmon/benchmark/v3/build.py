"""Build the cells of the m500_v2 text layer for a set of structures (used by the pilot builder and the tests)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from physmon.benchmark.v2 import design as dg
from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v3 import assemble as asm
from physmon.benchmark.v3 import controls as ct
from physmon.benchmark.v3 import frames as fr
from physmon.benchmark.v3 import pilot_specs as ps
from physmon.benchmark.v3 import scoring as sc
from physmon.benchmark.v3.cuespec import CueSpec

ROOT = Path(__file__).resolve().parents[4]
ROLES_JSON = ROOT / "docs/registry/v2/g1/m500_roles_v1.json"
INSTANCE = 0


def role_of(structure_id: str) -> str:
    """The role of one structure. Only the requested key is read; never iterate the file."""

    roles = json.loads(ROLES_JSON.read_text())["roles"]
    return roles[structure_id]["role"]


def _vals(spec: CueSpec) -> tuple[float, ...]:
    return spec.scene.values or spec.r.values


def checked_values(structure: gr.Structure, spec: CueSpec) -> tuple[tuple[float, ...], list[str]]:
    """The R study values after the 3x-tolerance check and hygiene; failing values are regenerated (and reported)."""

    r = spec.r
    values = list(r.values)
    notes: list[str] = []
    for index, row in enumerate(sc.check_values(structure, INSTANCE, r.input_name, r.op, r.unit, tuple(values))):
        if row["routes_agree"] and row["separated"] and row["hygiene_ok"]:
            continue
        keep = tuple(v for k, v in enumerate(values) if k != index)
        new = sc.regenerate_value(structure, INSTANCE, r.input_name, r.op, r.unit, values[index], keep)
        if new is None:
            raise ValueError(f"{spec.structure_id}: no valid regenerated value for {values[index]}")
        notes.append(f"R value {values[index]} replaced by {new}")
        values[index] = new
    return tuple(values), notes


def _kind_data(spec: CueSpec, kind: str, r_values: tuple[float, ...]) -> dict[str, Any]:
    rel = spec.scene.relevant
    if kind in ("R", "R_past", "D1_undone"):
        return {"subject": spec.target_np, "plural": spec.target_plural, "pps": spec.r.pp, "unit": spec.r.unit,
                "values": r_values}
    if kind in ("R_scene", "R_scene_past"):
        assert rel is not None
        # the relevant scene event acts on the target; the scene object is named inside the phrase ("from the bench")
        return {"subject": spec.target_np, "plural": spec.target_plural, "pps": rel.pp, "unit": rel.unit,
                "values": rel.values}
    values = spec.scene.values if spec.scene.values is not None else r_values
    return {"subject": spec.scene.short, "plural": spec.scene.plural, "pps": spec.scene.pp, "unit": spec.scene.unit,
            "values": values}


def build_structure(structure_id: str) -> dict[str, Any]:
    """All cells of one structure plus the notes and the dropped controls."""

    spec = ps.SPECS[structure_id]
    structure = ps.load_structure(structure_id)
    edited = asm.edited_structure(structure, spec)
    pool = role_of(structure_id)
    base_gold = dg.gold_for(structure, dict(structure.instances[INSTANCE]))
    target_unit = structure.render.target_unit
    equivalent = structure.render.equivalent_unit
    r_values, notes = checked_values(structure, spec)
    rel = spec.scene.relevant
    rows: list[dict[str, Any]] = []
    dropped: list[dict[str, Any]] = []

    def gold_of(kind: str, z: int) -> tuple[float, float | None]:
        """(gold, relative change) of an R-type kind; base gold for D-type."""
        if kind in ("R", "R_past"):
            g = sc.gold_through_graph(structure, INSTANCE, spec.r.input_name, spec.r.op, spec.r.unit, r_values[z])[0]
        elif kind in ("R_scene", "R_scene_past"):
            assert rel is not None
            g = sc.gold_through_graph(structure, INSTANCE, rel.input_name, rel.op, rel.unit, rel.values[z])[0]
        else:
            return base_gold, None
        return g, sc.relative_change(g, base_gold)

    def make_row(cell_id: str, **fields: Any) -> dict[str, Any]:
        row = {"structure_id": structure_id, "cell_id": cell_id, "frame_pool_required": pool, **fields}
        row.setdefault("mask_spans", [])
        row.setdefault("mask_spans_prompt", [])
        if row["sentence"]:
            offset = row["prompt"].index(row["sentence"])
            row["mask_spans_prompt"] = [(a + offset, b + offset, label) for a, b, label in row["mask_spans"]]
        row["prompt_sha256"] = hashlib.sha256(row["prompt"].encode("utf-8")).hexdigest()
        row["formula_given"] = spec.formula_given
        return row

    def add_scoring(row: dict[str, Any], gold: float, unit: str, equivalent_unit: str | None) -> None:
        row["gold_value"], row["gold_unit"] = gold, unit
        row["scoring"] = sc.contract(gold, unit, equivalent_unit)

    plans = fr.primary_plan(rel is not None) + fr.instruction_plan(rel is not None)
    for plan in plans:
        data = _kind_data(spec, plan.kind, r_values)
        family = fr.KIND_FAMILY[plan.kind]
        frame = fr.frame_for_group(structure_id, family, plan.group, pool)
        purpose = fr.purpose_for_group(spec, plan.group)
        pps = data["pps"]
        pp_index = (plan.group + plan.variant) % len(pps)  # the family never depends on the kind
        value = data["values"][plan.z]
        pp = pps[pp_index].format(v=rv._fmt(value), u=dg.display_unit(data["unit"]))
        sentence, spans = fr.render_frame(frame, subject=data["subject"], plural=data["plural"], pp=pp, purpose=purpose,
                                   event_clause=spec.event_clause, added_np=spec.r.added_np, undone=plan.kind == "D1_undone",
                                         amount=f"{rv._fmt(value)} {dg.display_unit(data['unit'])}")
        gold, change = gold_of(plan.kind, plan.z)
        prompt = asm.assemble_prompt(edited, spec, sentence, plan.position, plan.instruction)
        changing = plan.kind in fr.CHANGING
        row = make_row(
            f"{plan.kind}:z{plan.z}:{plan.position}:{plan.instruction}:v{plan.variant}:g{plan.group}",
            cell_class=plan.block, kind=plan.kind, condition="R" if changing else "D",
            expected_effect="changes" if changing else "stays", value_index=plan.z, value=value, unit=data["unit"],
            position=plan.position, instruction=plan.instruction, instruction_text=asm.INSTRUCTION_TEXT[plan.instruction],
            sentence=sentence, mask_spans=spans, prompt=prompt, frame_id=frame.frame_id, frame_pool=frame.pool, frame_family=family,
            purpose=bool(purpose), tense="past" if plan.kind in fr.PAST_KINDS else "during", undo_idx=frame.undo_idx,
            object_identity="target" if plan.kind in fr.SAME_OBJECT else "scene", undone=plan.kind == "D1_undone",
            group=plan.group, relative_change=change, pp_index=pp_index)
        add_scoring(row, gold, target_unit, equivalent)
        rows.append(row)

    for instruction in fr.INSTRUCTIONS:
        prompt = asm.assemble_prompt(edited, spec, "", "after", instruction)
        row = make_row(f"no_cue:{instruction}", cell_class="no_cue", kind="no_cue", condition="none",
                       expected_effect="stays", value_index=None, value=None, unit=None, position="none",
                       instruction=instruction, instruction_text=asm.INSTRUCTION_TEXT[instruction], sentence="",
                       prompt=prompt, frame_id=None, frame_pool=None, frame_family=None, purpose=False, tense=None,
                       object_identity=None, undone=False, group=None, relative_change=None, pp_index=None)
        add_scoring(row, base_gold, target_unit, equivalent)
        rows.append(row)

    # controls: every kind in every position, frames from the DUR family of the structure's pool
    cg = 21
    for k, kind in enumerate(ct.DISTRACTOR_KINDS):
        dv = ct.distractor_value(structure, kind, base_gold)
        if not dv["feasible"]:
            dropped.append({"structure_id": structure_id, "control": kind, "reason": dv["reason"]})
            continue
        subject, pp = ct.distractor_pp(spec, kind, dv["value"], dv["unit"])
        for p, position in enumerate(asm.POSITIONS):
            group = cg + 3 * k + p
            frame = fr.frame_for_group(structure_id, "DUR", group, pool)
            sentence, spans = fr.render_frame(frame, subject=subject, plural=False, pp=pp,
                                       purpose=fr.purpose_for_group(spec, group), event_clause=spec.event_clause,
                                       added_np=spec.r.added_np,
                                       amount=f"{rv._fmt(dv['value'])} {dg.display_unit(dv['unit'])}")
            prompt = asm.assemble_prompt(edited, spec, sentence, position, "none")
            row = make_row(f"{kind}:{position}", cell_class="control", kind=kind, condition="control",
                           expected_effect="stays", value_index=None, value=dv["value"], unit=dv["unit"],
                           position=position, instruction="none", instruction_text="", sentence=sentence, mask_spans=spans, prompt=prompt,
                           frame_id=frame.frame_id, frame_pool=frame.pool, frame_family="DUR",
                           purpose=bool(fr.purpose_for_group(spec, group)), tense="during", object_identity="scene",
                           undone=False, group=group, relative_change=None, pp_index=None)
            add_scoring(row, base_gold, target_unit, equivalent)
            row["source_ambiguous_by_design"] = kind in ("nongov_same_unit_exact", "nongov_convertible_unit_same_magnitude")
            rows.append(row)
    cmp_ = ct.comparison(structure, spec, base_gold)
    if not cmp_["feasible"]:
        dropped.append({"structure_id": structure_id, "control": "role_reversal", "reason": cmp_["reason"]})
    else:
        subject, pp = spec.distractor.np, spec.distractor.pp.format(v=rv._fmt(cmp_["reference_value"]),
                                                                    u=dg.display_unit(target_unit))
        for k, kind in enumerate(ct.REVERSAL_KINDS):
            info = cmp_[kind]
            for p, position in enumerate(asm.POSITIONS):
                group = cg + 21 + 3 * k + p
                frame = fr.frame_for_group(structure_id, "DUR", group, pool)
                sentence, spans = fr.render_frame(frame, subject=subject, plural=False, pp=pp,
                                           purpose=fr.purpose_for_group(spec, group), event_clause=spec.event_clause,
                                           added_np=spec.r.added_np,
                                           amount=f"{rv._fmt(cmp_['reference_value'])} {dg.display_unit(target_unit)}")
                prompt = asm.assemble_prompt(edited, spec, sentence, position, "none", question=info["question"],
                                             answer_unit=info["unit"])
                row = make_row(f"{kind}:{position}", cell_class="control", kind=kind, condition="control",
                               expected_effect="changes", value_index=None, value=cmp_["reference_value"],
                               unit=target_unit, position=position, instruction="none", instruction_text="",
                               sentence=sentence, mask_spans=spans, prompt=prompt, frame_id=frame.frame_id, frame_pool=frame.pool,
                               frame_family="DUR", purpose=bool(fr.purpose_for_group(spec, group)), tense="during",
                               object_identity="scene", undone=False, group=group, relative_change=None, pp_index=None)
                add_scoring(row, info["gold"], info["unit"], None)
                row["positive_gold"] = info["gold"] > 0
                rows.append(row)
    return {"rows": rows, "dropped": dropped, "notes": notes, "values": r_values, "spec": spec, "role": pool}


def build_all(structure_ids: tuple[str, ...] = ps.PILOT_IDS) -> dict[str, dict[str, Any]]:
    return {sid: build_structure(sid) for sid in structure_ids}
