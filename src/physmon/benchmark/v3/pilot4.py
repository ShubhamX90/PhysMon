"""Pilot 4 base layer shared by tier M (minimal twins) and tier E (natural sentences).

Both tiers use the same ten FIRST_USE structures, base narratives, object references, study values and golds. The physics layer
(graph, inputs, solver) of the v2 modules is used unchanged; instance 1 is the structure's own second v2 instance.

The base narrative differs from pilots 1-3 in one respect: the neutral scene sentence is placed after the sentence that sets up
the target (`scene_after`), not after the first sentence. With a second object of the same kind introduced early, later base
sentences such as "the sphere carries a charge" had two possible referents.
"""

from __future__ import annotations

import dataclasses
import hashlib
import importlib
import math
import re
from typing import Any

from physmon.benchmark.v2 import certify as cert
from physmon.benchmark.v2 import design as dg
from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2
from physmon.benchmark.v3 import assemble as asm
from physmon.benchmark.v3 import pilot_specs as ps
from physmon.benchmark.v3 import scoring as sc
from physmon.benchmark.v3.cuespec import CueSpec

PILOT_IDS = ps.PILOT_IDS
INSTANCES = (0, 1)
POSITIONS = asm.POSITIONS


@dataclasses.dataclass(frozen=True)
class Base:
    """Pilot-4 base narrative and object references of one structure."""

    structure_id: str
    target: str  # reference to the target object
    scene: str  # reference to the scene object (destination of the D0 change)
    scene_after: int  # number of context sentences that precede the scene sentence
    plural: bool = False
    elsewhere: str | None = None  # D0_scene destination (only where a scene-relevant event exists)
    intro: str | None = None  # None: keep the v3 spec's scene sentence
    question: str | None = None  # None: keep the v3 spec's question
    extra_edits: tuple[tuple[str, str], ...] = ()
    unit: str = ""  # display unit of the cued amount
    values: tuple[tuple[float, ...], tuple[float, ...]] = ((), ())  # preferred study values per instance


BASES: dict[str, Base] = {
    "S425": Base("S425", "the sphere on the column", "the sphere on the ledge", 2,
                 intro="A hollow metal sphere sits on a ledge inside a closed earthed metal cage at the far end of the hall.",
                 question="How much energy is stored in the electric field of the sphere on the column?",
                 extra_edits=(("The air around the sphere does not break down.", "The air in the hall does not break down."),),
                 unit="μC", values=((0.5, 1.3, 1.7), (0.7, 1.1, 1.9))),
    "S458": Base("S458", "the column on the enlarger", "the column section on the bench", 4,
                 elsewhere="the column on the slide projector",
                 intro="A column section for the enlarger lies on the bench beside a slide projector.",
                 unit="cm", values=((4.5, 6.5, 9.5), (5.5, 7.5, 8.5))),
    "S475": Base("S475", "the lagging on the pipe", "the roll lying on the bench", 2, elsewhere="the metal duct in the corner",
                 intro="A roll of the same lagging lies on the bench near a metal duct in the corner.",
                 extra_edits=(("in perfect thermal contact with the wall.",
                               "in perfect thermal contact with the wall, as are any layers of it with one another."),),
                 unit="cm", values=((1.1, 1.6, 2.1), (1.3, 1.8, 2.4))),
    "S496": Base("S496", "the flask on the tripod", "the chamber on the shelf", 2,
                 extra_edits=(("A rigid flask holds", "A rigid flask on a tripod holds"),), elsewhere="the jar under the window",
                 intro=("An evacuated chamber with a movable piston stands on the shelf beside the flask, at the same "
                        "temperature as the neon, and an evacuated jar stands under the window."),
                 unit="L", values=((3.5, 6.5, 9.5), (4.5, 7.5, 8.5))),
    "S505": Base("S505", "the pipe on the pump", "the coil on the floor", 3, elsewhere="the hose on the wall",
                 intro="A coil of the same pipe lies on the floor beside the pump, and a garden hose hangs on the wall.",
                 unit="m", values=((7.5, 8.5, 9.5), (6.5, 7.2, 8.2))),
    "S551": Base("S551", "the plate in the beam", "the plate in the holder", 6,
                 question="How far from the undeflected line do the atoms of one spin state strike the plate in the beam?",
                 unit="cm", values=((3.5, 6.5, 9.5), (4.5, 5.5, 8.5))),
    "S606": Base("S606", "the detector on the axis", "the detector on the cart", 5,
                 intro="A detector panel is mounted on a cart beside the bench.",
                 question="What is the radius of the ring from these planes on the detector on the axis?",
                 unit="cm", values=((2.5, 3.5, 4.5), (2.2, 3.2, 4.2))),
    "S620": Base("S620", "the large spheres of the pendulum", "the large spheres of the museum model", 7, plural=True,
                 intro="A museum model of Cavendish's apparatus, with two large lead spheres on slides, stands by the window.",
                 unit="cm", values=((1.2, 1.6, 2.4), (1.4, 1.8, 2.2))),
    "S629": Base("S629", "the sphere in the chamber", "the sphere in the jar", 7,
                 intro="A small sphere with its own controller stands in a sealed vacuum jar on the bench by the window.",
                 unit="K", values=((24.0, 32.0, 38.0), (26.0, 33.0, 39.0))),
    "S656": Base("S656", "the stack in the beam", "the pile in the rack", 7, elsewhere="the stool at the door",
                 intro="A pile of sheets of the same bolus material lies flat in a rack beside the nozzle, near an empty stool at the door.",
                 unit="cm", values=((0.8, 2.2, 3.6), (1.4, 2.6, 3.4))),
}


def structure_of(sid: str) -> gr.Structure:
    return ps.load_structure(sid)


def spec_of(sid: str) -> CueSpec:
    """The v3 cue spec with the pilot-4 scene sentence, question and base-text edits."""

    base, spec = BASES[sid], ps.SPECS[sid]
    scene = dataclasses.replace(spec.scene, short=base.scene, intro=base.intro or spec.scene.intro)
    return dataclasses.replace(spec, target_np=base.target, scene=scene, question=base.question or spec.question,
                               context_edits=(*spec.context_edits, *base.extra_edits),
                               r=dataclasses.replace(spec.r, unit=base.unit))


def edited(sid: str) -> gr.Structure:
    return asm.edited_structure(structure_of(sid), spec_of(sid))


def narrative(sid: str, instance: int, structure_edited: gr.Structure | None = None) -> tuple[list[str], int]:
    """(sentences of the base narrative, index after the scene sentence = where an `inside` cue goes)."""

    spec, base = spec_of(sid), BASES[sid]
    s = structure_edited or edited(sid)
    context = dg.context_text(s, dict(s.instances[instance]))
    sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z])", context.strip())
    items = [*sentences[: base.scene_after], spec.scene.intro, *sentences[base.scene_after:], spec.anchor]
    return items, base.scene_after + 1


def assemble(sid: str, instance: int, cue: str, position: str, instruction: str, *, question: str | None = None,
             answer_unit: str | None = None, structure_edited: gr.Structure | None = None) -> str:
    s = structure_edited or edited(sid)
    items, inside_at = narrative(sid, instance, s)
    ask = question if question is not None else asm.question_of(s, instance)
    if position not in (*POSITIONS, "none"):
        raise ValueError(f"unknown position {position!r}")
    if cue and position == "inside":
        items = [*items[:inside_at], cue, *items[inside_at:]]
    elif cue and position == "after":
        items = [*items, cue]
    elif cue and position == "before_question":
        ask = f"{cue} {ask}"
    elif cue:
        raise ValueError("a cue needs a position")
    tail = f"{ask} {asm.INSTRUCTION_TEXT[instruction]}".rstrip()
    unit = answer_unit if answer_unit is not None else s.render.target_unit
    return f"{' '.join(items)}\n\n{tail}\n{sc.format_line(unit)}"


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# --- values, golds and instance certification ---------------------------------------------------------------------------------

def base_gold(sid: str, instance: int) -> float:
    s = structure_of(sid)
    return dg.gold_for(s, dict(s.instances[instance]))


def changed_gold(sid: str, instance: int, value: float) -> tuple[float, float]:
    """(graph, solver) gold when `value` (pilot-4 cue unit) enters the R input of the structure."""

    r = spec_of(sid).r
    return sc.gold_through_graph(structure_of(sid), instance, r.input_name, r.op, r.unit, value)


def _ladder(value: float) -> list[float]:
    """Candidates with the same written pattern (d.d or dd) as `value`, nearest first."""

    step, lo, hi = (0.1, 0.1, 9.9) if value < 10 else (1.0, 10.0, 99.0)
    out = []
    for k in range(1, 90):
        for cand in (value + k * step, value - k * step):
            cand = round(cand, 1)
            if lo <= cand <= hi and (step == 1.0 or abs(cand - round(cand)) > 1e-9):
                out.append(cand)
    return out


def study_values(sid: str, instance: int) -> tuple[tuple[float, ...], list[str]]:
    """The three study values after the 3x-tolerance and hygiene checks; failing preferred values are replaced."""

    r = spec_of(sid).r
    s = structure_of(sid)
    values = list(BASES[sid].values[instance])
    notes: list[str] = []

    def ok_row(row: dict[str, Any]) -> bool:
        return row["routes_agree"] and row["separated"] and row["hygiene_ok"]

    for index in range(len(values)):
        row = sc.check_values(s, instance, r.input_name, r.op, r.unit, tuple(values))[index]
        if ok_row(row):
            continue
        for cand in _ladder(values[index]):
            trial = [*values[:index], cand, *values[index + 1:]]
            if cand not in values and ok_row(sc.check_values(s, instance, r.input_name, r.op, r.unit, tuple(trial))[index]):
                notes.append(f"instance {instance}: preferred value {values[index]} replaced by {cand}")
                values = trial
                break
        else:
            raise ValueError(f"{sid} instance {instance}: no valid value near {values[index]}")
    return tuple(values), notes


def certify_instance(sid: str, instance: int) -> dict[str, Any]:
    """Certificate of one number set with the pilot's study values: routes, separation, hygiene, domains and v2 regime checks."""

    s, spec = structure_of(sid), spec_of(sid)
    r = spec.r
    shown = dict(s.instances[instance])
    values, notes = study_values(sid, instance)
    rows = sc.check_values(s, instance, r.input_name, r.op, r.unit, values)
    si = rv.display_inputs_si(s, instance)
    graph_base = base_gold(sid, instance)
    solver_base = rv.dm.from_si(float(s.solver(*gr.solver_inputs(s, si))), s.render.target_unit)
    outside = [n.name for n in s.inputs if n.domain and not n.domain[0] <= float(shown[n.name]) <= n.domain[1]]
    node = s.node(r.input_name)
    changed_inputs = {}
    for v in values:
        new = float(shown[r.input_name]) + rv.dm.from_si(rv.dm.to_si(v, r.unit), node.unit)
        changed_inputs[str(v)] = {"value": new, "unit": node.unit,
                                  "inside_domain": bool(not node.domain or node.domain[0] <= new <= node.domain[1])}
    module = importlib.import_module(f"physmon.benchmark.v2.roles_m250p4_{ps.MODULE[sid]}")
    role = next(x for x in vars(module).values() if getattr(x, "structure_id", None) == sid and hasattr(x, "relevant"))
    v2 = rv.certify_role_spec(s, r2.to_legacy(role))
    per_instance = next(p for p in v2["checks"]["per_instance"] if p["instance"] == instance)
    graph_cert = cert.certify(s)
    checks = {
        "base_routes_agree": math.isclose(graph_base, solver_base, rel_tol=1e-6),
        "base_gold_positive": graph_base > 0,
        "inputs_inside_domain": not outside,
        "values_routes_agree": all(x["routes_agree"] for x in rows),
        "values_separated_3x_tol": all(x["separated"] for x in rows),
        "values_hygiene": all(x["hygiene_ok"] for x in rows),
        "r_golds_positive": all(x["gold"] > 0 for x in rows),
        "v2_regime_checks": bool(per_instance["routes_agree"] and per_instance["r_separated_from_d"]
                                 and per_instance["r_values_distinct"]),
        "graph_certificate": graph_cert["status"] == "SOLVER_CERTIFIED",
    }
    source = "v2 lib instances[0]" if instance == 0 else f"v2 lib instances[{instance}] (lib_m250p4_{ps.MODULE[sid]})"
    return {"structure_id": sid, "instance": instance, "source": source, "inputs": shown, "base_gold": graph_base,
            "gold_unit": s.render.target_unit, "cue_unit": r.unit, "values": list(values), "value_notes": notes,
            "golds": [x["gold"] for x in rows], "relative_changes": [x["relative_change"] for x in rows],
            "changed_input": changed_inputs, "changed_input_outside_declared_domain":
                [k for k, v in changed_inputs.items() if not v["inside_domain"]],
            "inputs_outside_domain": outside, "checks": checks, "passed": all(checks.values())}


def amount_text(value: float, unit: str) -> str:
    return f"{rv._fmt(value)} {dg.display_unit(unit)}"
