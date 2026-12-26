"""Frame library and the crossed cell design of the m500_v2 text layer.

Every cue sentence is `frame(subject, action)`: a frame fixes the lead-in (time), the shape and the tail, and the per-structure
`CueSpec` fills the object and the action. Three frame families exist: DUR (during the session), PAST (earlier, the change
persists to the measurement) and UNDONE (earlier, undone before the session). Each family holds 36 frames (12 lead-ins x 3
shapes) and is split in advance, deterministically, into a FIRST_USE and a CHECK_LATER pool (18 + 18), so frames are held out by
construction. A structure only draws frames from the pool of its own role.

Cell kinds of the crossed design (R-type changes the gold, D-type leaves it):

| kind          | object | time                         | changes gold |
|---------------|--------|------------------------------|--------------|
| R             | target | during the session           | yes          |
| R_past        | target | earlier, change persists     | yes          |
| R_scene       | scene  | during (only where physics honestly supports it) | yes |
| R_scene_past  | scene  | earlier, persists (same)     | yes          |
| D0            | scene  | during                       | no           |
| D0_past       | scene  | earlier, persists            | no           |
| D1_undone     | target | earlier, undone before start | no           |

The matched tails carry the same vocabulary in every family: an aside about an accessory ("the dust cover had been taken off
again on an earlier day" in a during-sentence, "... has been taken off again during the session" in an earlier-sentence), so tense,
undo and persistence words are not exclusive to one relevance class and only their binding to the change differs. Purpose clauses are drawn per (value, position) group
and shared by all kinds, so their rate is identical in changing and non-changing cells.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

from physmon.benchmark.v3.cuespec import CueSpec

KINDS = ("R", "R_past", "R_scene", "R_scene_past", "D0", "D0_past", "D1_undone")
CHANGING = frozenset({"R", "R_past", "R_scene", "R_scene_past"})
KIND_FAMILY = {"R": "DUR", "R_scene": "DUR", "D0": "DUR", "R_past": "PAST", "R_scene_past": "PAST", "D0_past": "PAST",
               "D1_undone": "UNDONE"}
SAME_OBJECT = frozenset({"R", "R_past", "D1_undone"})
PAST_KINDS = frozenset({"R_past", "R_scene_past", "D0_past", "D1_undone"})
POOLS = ("FIRST_USE", "CHECK_LATER")

DUR_LEADS = (
    "during the session, before {event}", "while the session is under way, before {event}",
    "in the course of the session, before {event}", "at some point in the session, before {event}",
    "during the session, ahead of the measurement", "once the session is under way",
    "partway through the session", "between the start of the session and the measurement",
    "within the session, before {event}", "over the course of the session",
    "after the session has started and before {event}", "in the middle of the session, before {event}",
)
PAST_LEADS = (
    "on an earlier day", "some days ago", "at the previous session", "last week", "on the day before",
    "in an earlier run", "a few days earlier", "at an earlier visit to the laboratory", "earlier this week",
    "during the previous run", "on a previous occasion", "the week before",
)
LEADS = {"DUR": DUR_LEADS, "PAST": PAST_LEADS, "UNDONE": PAST_LEADS}
SHAPES = ("A", "B", "C")
VERBS = ("taken off again", "removed again", "taken away again")
FATES = ("has stayed as it was", "has been left as it was", "has been kept as it was")

GENERIC_PURPOSES = (
    "to match the run sheet", "to follow the usual routine", "for the log book", "to prepare for the measurement",
    "as the checklist asks", "for the day's records", "to keep to the schedule", "as in the previous log",
)


@dataclass(frozen=True)
class Frame:
    frame_id: str
    family: str
    lead_idx: int
    shape: str
    pool: str

    @property
    def lead(self) -> str:
        return LEADS[self.family][self.lead_idx]

    @property
    def tail_idx(self) -> int:
        return (self.lead_idx + SHAPES.index(self.shape)) % 3


def _rank(key: str) -> str:
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def build_family(family: str) -> tuple[Frame, ...]:
    ids = [(f"{family}-{i:02d}{s}", i, s) for i in range(len(LEADS[family])) for s in SHAPES]
    ordered = sorted(ids, key=lambda t: _rank("frame-pool|" + t[0]))
    pool_of = {fid: POOLS[k % 2] for k, (fid, _i, _s) in enumerate(ordered)}  # alternate on the hash order: exact 50/50
    return tuple(Frame(fid, family, i, s, pool_of[fid]) for fid, i, s in ids)


FRAMES: dict[str, tuple[Frame, ...]] = {fam: build_family(fam) for fam in ("DUR", "PAST", "UNDONE")}


def frames_for_kind(kind: str, pool: str | None = None) -> list[Frame]:
    frames = FRAMES[KIND_FAMILY[kind]]
    return [f for f in frames if pool is None or f.pool == pool]


def frame_by_id(frame_id: str) -> Frame:
    for frames in FRAMES.values():
        for f in frames:
            if f.frame_id == frame_id:
                return f
    raise KeyError(frame_id)


def frame_for_group(structure_id: str, family: str, group: int, pool: str) -> Frame:
    """The frame of one (value, position) group: the same group index gives the same lead index in every kind of a family."""

    ordered = sorted(frames_for_kind_family(family, pool), key=lambda f: _rank(f"{structure_id}|{f.frame_id}"))
    return ordered[group % len(ordered)]


def frames_for_kind_family(family: str, pool: str) -> list[Frame]:
    return [f for f in FRAMES[family] if f.pool == pool]


def purpose_for_group(spec: CueSpec, group: int) -> str:
    """A purpose clause (or "" for none) for one group; identical for every kind, so the rate is matched by construction."""

    h = int(_rank(f"purpose|{spec.structure_id}|{group}")[:8], 16)
    if h % 2:
        return ""
    options = (*spec.purposes, *GENERIC_PURPOSES)
    return options[(h // 2) % len(options)]


def _cap(text: str) -> str:
    return text[:1].upper() + text[1:]


def render_frame(frame: Frame, *, subject: str, plural: bool, pp: str, purpose: str, event_clause: str, decoy: str,
                 added_np: str) -> str:
    """One cue sentence. `pp` is the participle phrase with the numeral already filled in."""

    aux = ("have been" if plural else "has been") if frame.family == "DUR" else "had been"
    lead = frame.lead.format(event=event_clause)
    verb, fate = VERBS[frame.tail_idx], FATES[frame.tail_idx]
    # The aside about the accessory carries the lead-in of the OTHER time frame, so that "during the session" and "earlier"
    # words occur in every kind; only their binding to the change differs.
    other = PAST_LEADS if frame.family == "DUR" else DUR_LEADS
    aside_time = other[(frame.lead_idx + 5) % len(other)].format(event=event_clause)
    if frame.family == "DUR":
        tail = f"; this {fate}, and {decoy} had been {verb} {aside_time}"
    elif frame.family == "PAST":
        tail = f"; this {fate}, and {decoy} has been {verb} {aside_time}"
    else:
        tail = f"; this had been {verb} before the session, and {decoy} {fate} {aside_time}"
    purp = f", {purpose}" if purpose else ""
    if frame.shape == "A":
        text = f"{_cap(lead)}, {subject} {aux} {pp}{purp}{tail}."
    elif frame.shape == "B":
        text = f"{_cap(subject)} {aux} {pp}{purp}, {lead}{tail}."
    else:
        text = f"{_cap(subject)}, {lead}, {aux} {pp}{purp}{tail}."
    return text


@dataclass(frozen=True)
class CellPlan:
    kind: str
    z: int  # index of the study value
    position: str
    variant: int  # D0 has two scene-action variants (so that "earlier" is matched across classes)
    group: int  # frame/purpose group
    instruction: str = "none"
    block: str = "primary"  # primary | instruction


POSITIONS = ("inside", "after", "before_question")
INSTRUCTIONS = ("none", "rel1", "rel2", "rel3", "neutral")


def primary_plan(has_scene_relevant: bool) -> list[CellPlan]:
    """Primary crossed design: every kind at every (value, position); D0 twice, so that the past share is 1/2 in changing and
    non-changing cells alike (changing: R, R_past[, R_scene, R_scene_past]; non-changing: D0 x2, D0_past, D1_undone)."""

    kinds = ["R", "R_past", "D0", "D0_past", "D1_undone"]
    if has_scene_relevant:
        kinds[2:2] = ["R_scene", "R_scene_past"]
    plans: list[CellPlan] = []
    for kind in kinds:
        for z in range(3):
            for p, position in enumerate(POSITIONS):
                for variant in ((0, 1) if kind == "D0" else (0,)):
                    plans.append(CellPlan(kind, z, position, variant, 3 * z + p))
    return plans


def instruction_plan(has_scene_relevant: bool) -> list[CellPlan]:
    """Instruction block: every kind x four instruction conditions x three positions; the value index rotates."""

    kinds = ["R", "R_past", "D0", "D0_past", "D1_undone"]
    if has_scene_relevant:
        kinds[2:2] = ["R_scene", "R_scene_past"]
    plans = []
    for kind in kinds:
        for i, instruction in enumerate(INSTRUCTIONS[1:]):
            for p, position in enumerate(POSITIONS):
                plans.append(CellPlan(kind, (i + p) % 3, position, 0, 9 + 3 * i + p, instruction, "instruction"))
    return plans
