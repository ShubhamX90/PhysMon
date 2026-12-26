"""Per-structure semantic cue specification (no free cue sentences).

A `CueSpec` holds the facts that the frame library needs to write every cue and control sentence of one structure: the
target object, the quantity that the relevant event adds to, the measured event, the action phrases, a neutral scene
object, purpose clauses, the base-narrative time anchor, the neutral question and the formulas stated in the base text.
Sentence shapes (tense, lead-in, purpose, tails) come from `frames.py`, never from the spec.
"""

from __future__ import annotations

from dataclasses import dataclass, field

OPS = ("add", "subtract", "replace", "scale")
FORMULA_CLASSES = ("standard", "model_specific")


@dataclass(frozen=True)
class Formula:
    text: str
    classification: str  # standard | model_specific  (a proposal; final classification is for later judges and humans)


@dataclass(frozen=True)
class RQuantity:
    """The quantity that a relevant event adds to, and how a further amount of it enters the graph."""

    noun: str  # "charge"
    unit: str  # display unit of the amount
    input_name: str  # graph input node that the amount enters
    op: str  # add | subtract | replace | scale
    enters: str  # one sentence: how a further amount enters (physics rationale)
    pp: tuple[str, ...]  # past-participle phrases with {v} {u}, acting on the target ("raised by a further {v} {u}")
    values: tuple[float, ...]  # study values (display unit of `unit`)
    added_np: str  # "the extra charge": what an undone change takes off again


@dataclass(frozen=True)
class SceneRelevant:
    """A scene-object event that IS relevant (its own gold is computed through the graph)."""

    pp: tuple[str, ...]  # participle phrases with {v} {u} for the scene object ("laid flat on the baseboard, ...")
    input_name: str
    op: str
    unit: str
    values: tuple[float, ...]
    enters: str  # why the physics honestly supports it


@dataclass(frozen=True)
class SceneObject:
    short: str  # "the test ball" (subject of the cue sentence)
    plural: bool
    intro: str  # one neutral base-narrative sentence with no number, no purpose clause and no flag word
    quantity_noun: str  # "charge"
    unit: str  # unit of the amount in the D0 sentences
    pp: tuple[str, ...]  # participle phrases with {v} {u} that leave the target's physics untouched
    relevant: SceneRelevant | None = None
    no_relevant_reason: str = ""  # required when `relevant` is None
    values: tuple[float, ...] | None = None  # amounts of the D0 sentences; None means the same numerals as R


@dataclass(frozen=True)
class Distractor:
    """A non-governing quantity written as a natural part of the scene, in the sentence shape of an R sentence."""

    np: str  # "a second sphere, B,"
    pp: str  # "found to store {v} {u}"
    ref_name: str  # "sphere B" (used by the positive comparison question)
    incompat_np: str  # "a lamp over the bench"
    incompat_pp: str  # "rated at {v} {u}"
    incompat_unit: str


@dataclass(frozen=True)
class CueSpec:
    structure_id: str
    target_np: str  # "the sphere"
    target_plural: bool
    r: RQuantity
    event_np: str  # "the energy stored in the field"
    event_verb: str  # "is found"
    scene: SceneObject
    purposes: tuple[str, ...]  # purpose clauses ("to match the run sheet") usable for any cell
    decoy: str  # a neutral accessory ("the dust cover") used in the matched tails
    context_edits: tuple[tuple[str, str], ...]  # (old, new) edits of the v2 base context, each `old` must occur once
    anchor: str  # neutral base-narrative time anchor sentence
    question: str  # neutral question; it must not name the cued input quantity
    cued_terms: tuple[str, ...]  # words that name the cued input quantity; banned in the question
    distractor: Distractor
    formula_given: bool
    formulas: tuple[Formula, ...] = ()
    notes: str = ""
    extra: dict[str, str] = field(default_factory=dict)

    @property
    def event_clause(self) -> str:
        return f"{self.event_np} {self.event_verb}"


def validate_spec(spec: CueSpec) -> list[str]:
    """Structural problems of a spec (empty list when sound)."""

    problems: list[str] = []
    if spec.r.op not in OPS:
        problems.append("R op not in OPS")
    if len(spec.r.pp) < 2 or any("{v}" not in p or "{u}" not in p for p in spec.r.pp):
        problems.append("R needs >= 2 participle phrases with {v} and {u}")
    if len(spec.scene.pp) < 2 or any("{v}" not in p or "{u}" not in p for p in spec.scene.pp):
        problems.append("scene object needs >= 2 participle phrases with {v} and {u}")
    if len(spec.r.values) < 3:
        problems.append("R needs >= 3 study values")
    if len(spec.purposes) < 3:
        problems.append("at least three purpose clauses")
    rel = spec.scene.relevant
    if rel is None and not spec.scene.no_relevant_reason:
        problems.append("scene object has no relevant event and no recorded reason")
    if rel is not None and (rel.op not in OPS or len(rel.values) < 3):
        problems.append("relevant scene event needs op in OPS and >= 3 values")
    if spec.formula_given != bool(spec.formulas):
        problems.append("formula_given must match the formula list")
    for f in spec.formulas:
        if f.classification not in FORMULA_CLASSES:
            problems.append(f"formula classification {f.classification!r}")
    if any(c.isdigit() for c in spec.scene.intro):
        problems.append("scene intro carries a numeral")
    return problems
