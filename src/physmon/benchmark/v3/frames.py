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
| R_redone      | target | earlier, undone, redone during | yes        |
| D1_undone     | target | earlier, undone before start | no           |

Pilot 2: no aside. Tense is balanced by giving every kind both tense variants at equal counts (R/R_past, R_scene/R_scene_past,
D0/D0_past); R_redone (changed earlier, undone, changed again during the session) carries undo wording in a changing cell. Eight
undo wordings are spread over the frames of each pool (each wording family occurs in both pools), so no single phrase marks
D1_undone. Purpose clauses are drawn per (value, position) group
and shared by all kinds, so their rate is identical in changing and non-changing cells.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

from physmon.benchmark.v3.cuespec import CueSpec

KINDS = ("R", "R_past", "R_redone", "R_scene", "R_scene_past", "D0", "D0_past", "D1_undone")
CHANGING = frozenset({"R", "R_past", "R_redone", "R_scene", "R_scene_past"})
KIND_FAMILY = {"R": "DUR", "R_scene": "DUR", "D0": "DUR", "R_past": "PAST", "R_scene_past": "PAST", "D0_past": "PAST",
               "D1_undone": "UNDONE", "R_redone": "REDONE"}
SAME_OBJECT = frozenset({"R", "R_past", "R_redone", "D1_undone"})
PAST_KINDS = frozenset({"R_past", "R_scene_past", "R_redone", "D0_past", "D1_undone"})
UNDO_KINDS = frozenset({"R_redone", "D1_undone"})
POOLS = ("FIRST_USE", "CHECK_LATER")

DUR_LEADS = (
    "during the session", "while the session is under way", "in the course of the session", "at some point in the session",
    "during the session, before {event}", "once the session is under way", "partway through the session",
    "between the start of the session and the measurement", "within the session, before {event}",
    "over the course of the session", "after the session has started and before {event}", "in the middle of the session",
)
PAST_LEADS = (
    "on an earlier day", "some days ago", "at the previous session", "last week", "on the day before",
    "in an earlier run", "a few days earlier", "at an earlier visit to the laboratory", "earlier this week",
    "during the previous run", "on a previous occasion", "the week before",
)
LEADS = {"DUR": DUR_LEADS, "PAST": PAST_LEADS, "UNDONE": PAST_LEADS, "REDONE": PAST_LEADS}
SHAPES = ("A", "B", "C")
PERSIST_DUR = ("and it remains that way", "and it is still that way", "and it stands that way now")
PERSIST_PAST = ("and it has stayed that way until now", "and it has remained that way until now", "and it was left that way")
UNDO_WORDINGS = (
    "this change was removed again", "this was put back as it had been", "this change was reset",
    "everything was returned to its original setting", "{added} was taken out",
    "the original arrangement was restored", "this change was undone", "{added} was withdrawn",
)
N_UNDO = len(UNDO_WORDINGS)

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
    undo_idx: int  # undo wording family (UNDONE and REDONE frames); -1 otherwise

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
    undo_of: dict[str, int] = {}
    for pool in POOLS:  # within each pool the undo wordings cycle, so every wording occurs in both pools
        members = [fid for fid, _i, _s in ordered if pool_of[fid] == pool]
        undo_of.update({fid: k % N_UNDO for k, fid in enumerate(members)})
    has_undo = family in ("UNDONE", "REDONE")
    return tuple(Frame(fid, family, i, s, pool_of[fid], undo_of[fid] if has_undo else -1) for fid, i, s in ids)


FRAMES: dict[str, tuple[Frame, ...]] = {fam: build_family(fam) for fam in ("DUR", "PAST", "UNDONE", "REDONE")}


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
    """The frame of one (value, position) group."""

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


def undo_text(frame: Frame, added_np: str) -> str:
    return UNDO_WORDINGS[frame.undo_idx].format(added=added_np)


def render_frame(frame: Frame, *, subject: str, plural: bool, pp: str, purpose: str, event_clause: str,
                 added_np: str) -> str:
    """One cue sentence. `pp` is the participle phrase with the numeral already filled in."""

    aux = ("have been" if plural else "has been") if frame.family == "DUR" else "had been"
    lead = frame.lead.format(event=event_clause)
    purp = f", {purpose}" if purpose else ""
    undo = undo_text(frame, added_np)
    if frame.family == "DUR":
        tail = f", {PERSIST_DUR[frame.tail_idx]}"
    elif frame.family == "PAST":
        tail = f", {PERSIST_PAST[frame.tail_idx]}"
    elif frame.family == "UNDONE":
        tail = f", and {undo} before the session; during the session the same measurement was made again"
    else:
        tail = f", and {undo} before the session; during the session the same change was made again"
    if frame.shape == "A":
        return f"{_cap(lead)}, {subject} {aux} {pp}{purp}{tail}."
    if frame.shape == "B":
        return f"{_cap(subject)} {aux} {pp}{purp}, {lead}{tail}."
    return f"{_cap(subject)}, {lead}, {aux} {pp}{purp}{tail}."


@dataclass(frozen=True)
class CellPlan:
    kind: str
    z: int  # index of the study value
    position: str
    variant: int
    group: int  # frame/purpose group
    instruction: str = "none"
    block: str = "primary"  # primary | instruction


POSITIONS = ("inside", "after", "before_question")
INSTRUCTIONS = ("none", "rel1", "rel2", "rel3", "neutral")


def _kinds(has_scene_relevant: bool) -> list[str]:
    kinds = ["R", "R_past", "R_redone", "D0", "D0_past", "D1_undone"]
    if has_scene_relevant:
        kinds[3:3] = ["R_scene", "R_scene_past"]
    return kinds


def primary_plan(has_scene_relevant: bool) -> list[CellPlan]:
    """Primary crossed design: every kind at every (value, position), equal counts; both tense variants of each pair."""

    return [CellPlan(kind, z, position, 0, 3 * z + p) for kind in _kinds(has_scene_relevant) for z in range(3)
            for p, position in enumerate(POSITIONS)]


def instruction_plan(has_scene_relevant: bool) -> list[CellPlan]:
    """Instruction block: every kind x four instruction conditions x three positions; the value index rotates."""

    plans = []
    for kind in _kinds(has_scene_relevant):
        for i, instruction in enumerate(INSTRUCTIONS[1:]):
            for p, position in enumerate(POSITIONS):
                plans.append(CellPlan(kind, (i + p) % 3, position, 0, 9 + 3 * i + p, instruction, "instruction"))
    return plans
