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

Pilot 3: one plain sentence per cue. Every sentence is [lead] [object] [aux] [change phrase] [purpose] [state clause]; the
object, the change phrase (verb, amount, unit) and the state clause (persistence or undo) are the meaning-bearing spans and are
recorded as character offsets at generation time (`mask_spans`), so the masked gate can hide them without guessing. Tense, lead,
purpose and shape are balanced across changing and non-changing cells; the undo wordings (eight, spread over both pools) vary.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

from physmon.benchmark.v3.cuespec import CueSpec

KINDS = ("R", "R_past", "R_scene", "R_scene_past", "D0", "D0_past", "D1_undone")
CHANGING = frozenset({"R", "R_past", "R_scene", "R_scene_past"})
KIND_FAMILY = {"R": "DUR", "R_scene": "DUR", "D0": "DUR", "R_past": "PAST", "R_scene_past": "PAST", "D0_past": "PAST",
               "D1_undone": "PAST"}
SAME_OBJECT = frozenset({"R", "R_past", "D1_undone"})
PAST_KINDS = frozenset({"R_past", "R_scene_past", "D0_past", "D1_undone"})
POOLS = ("FIRST_USE", "CHECK_LATER")

DUR_LEADS = (
    "during the session", "while the session is under way", "in the course of the session", "at some point in the session",
    "during the session, before {event}", "once the session is under way", "partway through the session",
    "between the start of the session and the measurement", "within the session, before {event}",
    "over the course of the session", "after the session has started and before {event}", "in the middle of the session",
    "early in the session", "late in the session", "as the session goes on", "in the first part of the session",
)
PAST_LEADS = (
    "on an earlier day", "some days ago", "at the previous session", "last week", "on the day before",
    "in an earlier run", "a few days earlier", "at an earlier visit to the laboratory", "earlier this week",
    "during the previous run", "on a previous occasion", "the week before",
    "two days ago", "earlier in the month", "at the last calibration", "during the last visit",
)
LEADS = {"DUR": DUR_LEADS, "PAST": PAST_LEADS}
SHAPES = ("A", "C")
PERSIST_PAST = ("and it was left that way", "and it stayed that way afterwards", "and it was left in place")
UNDO_WORDINGS = (
    "and it was taken off again before the session", "and it was put back as it had been before the session",
    "and this was reset before the session", "and everything was returned to its original setting before the session",
    "and {added} was taken out before the session", "and the original arrangement was restored before the session",
    "and this was undone before the session", "and {added} was withdrawn before the session",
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
    undo_idx: int  # undo wording family used when the frame renders D1_undone; -1 for DUR frames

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
    has_undo = family == "PAST"
    return tuple(Frame(fid, family, i, s, pool_of[fid], undo_of[fid] if has_undo else -1) for fid, i, s in ids)


FRAMES: dict[str, tuple[Frame, ...]] = {fam: build_family(fam) for fam in ("DUR", "PAST")}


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


Span = tuple[int, int, str]  # (start, end, label) in characters; labels OBJ, CHANGE, NUM, STATE
OPEN, CLOSE = "\u27e6", "\u27e7"  # markers around object references inside a change-phrase template


def split_marks(pp: str) -> tuple[str, list[tuple[int, int]]]:
    """Strip the object-reference markers of a change phrase; return the clean text and the marked offsets."""

    clean, marks, start = [], [], None
    for ch in pp:
        if ch == OPEN:
            start = sum(len(c) for c in clean)
        elif ch == CLOSE:
            marks.append((start, sum(len(c) for c in clean)))
        else:
            clean.append(ch)
    return "".join(clean), marks


def render_frame(frame: Frame, *, subject: str, plural: bool, pp: str, purpose: str, event_clause: str,
                 added_np: str, amount: str, undone: bool = False) -> tuple[str, list[Span]]:
    """One cue sentence and the spans of its meaning-bearing parts: the object (OBJ), the whole change phrase (CHANGE), the amount
    and unit inside it (NUM, nested in CHANGE) and the persistence or undo clause (STATE). `pp` has the numeral filled in and
    contains `amount` ("20 cm") exactly once."""

    aux = ("have been" if plural else "has been") if frame.family == "DUR" else "had been"
    pp, marks = split_marks(pp)
    lead = frame.lead.format(event=event_clause)
    purp = f", {purpose}" if purpose else ""
    if frame.family == "DUR":
        state = ""  # during the session the change simply stands; no state clause (dropped in every during-session cell)
    elif undone:
        state = undo_text(frame, added_np)
    else:
        state = PERSIST_PAST[frame.tail_idx]
    clause = [(", ", None), (state, "STATE")] if state else []
    if frame.shape == "A":
        segs = [(_cap(lead) + ", ", None), (subject, "OBJ"), (f" {aux} ", None), (pp, "CHANGE"), (purp, None), *clause,
                (".", None)]
    else:
        segs = [(_cap(subject), "OBJ"), (f", {lead}, {aux} ", None), (pp, "CHANGE"), (purp, None), *clause, (".", None)]
    text, spans, pos = "", [], 0
    for seg, label in segs:
        if label:
            spans.append((pos, pos + len(seg), label))
        if label == "CHANGE":
            at = pos + seg.index(amount)
            spans.append((at, at + len(amount), "NUM"))
            spans.extend((pos + a, pos + b, "OBJ") for a, b in marks)
        text += seg
        pos += len(seg)
    return text, spans


PLACEHOLDER = {"OBJ": "<OBJ>", "CHANGE": "<CHANGE>", "STATE": "<STATE>", "NUM": "<NUM>"}
MASK_LABELS = {"gate": ("OBJ", "STATE", "NUM"), "full": ("OBJ", "STATE", "CHANGE")}


def add_num_span(spans: list, change_text_amount: str, text: str) -> list:
    """Spans with a NUM span added inside the CHANGE span (for cells built before NUM spans were stored)."""

    if any(x[2] == "NUM" for x in spans):
        return [tuple(x) for x in spans]
    out = [tuple(x) for x in spans]
    for a, b, label in spans:
        if label == "CHANGE":
            at = a + text[a:b].index(change_text_amount)
            out.append((at, at + len(change_text_amount), "NUM"))
    return out


def mask_text(text: str, spans: list[Span] | list[list], mode: str = "gate") -> str:
    """Replace spans by placeholders. mode "gate": object, state and amount (the change verb stays visible); mode "full":
    object, state and the whole change phrase. The target and the scene object share <OBJ>."""

    keep = MASK_LABELS[mode]
    out, pos = [], 0
    for start, end, label in sorted((tuple(x) for x in spans if x[2] in keep), key=lambda t: (t[0], -t[1])):
        if start < pos:  # nested inside a span that is already masked
            continue
        out.append(text[pos:start])
        out.append(PLACEHOLDER[label])
        pos = end
    out.append(text[pos:])
    return "".join(out)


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


def doubled_kinds(has_scene_relevant: bool) -> tuple[str, ...]:
    """Kinds written twice (two action variants), so that the changing share is 1/2 in every structure and the past share is
    1/2 in changing and non-changing cells: D0 always; R and R_past where there is no relevant scene event."""

    return ("D0",) if has_scene_relevant else ("D0", "R", "R_past")


def _kinds(has_scene_relevant: bool) -> list[str]:
    kinds = ["R", "R_past", "D0", "D0_past", "D1_undone"]
    if has_scene_relevant:
        kinds[2:2] = ["R_scene", "R_scene_past"]
    return kinds


def primary_plan(has_scene_relevant: bool) -> list[CellPlan]:
    """Primary crossed design. D0 is written twice (two scene-action variants), so the past share is 1/2 in changing cells
    (R, R_past[, R_scene, R_scene_past]) and in non-changing cells (D0 x2, D0_past, D1_undone) alike."""

    return [CellPlan(kind, z, position, variant, 3 * z + p) for kind in _kinds(has_scene_relevant) for z in range(3)
            for p, position in enumerate(POSITIONS) for variant in ((0, 1) if kind in doubled_kinds(has_scene_relevant) else (0,))]


def instruction_plan(has_scene_relevant: bool) -> list[CellPlan]:
    """Instruction block: every kind x four instruction conditions x three positions; the value index rotates."""

    plans = []
    for kind in _kinds(has_scene_relevant):
        for i, instruction in enumerate(INSTRUCTIONS[1:]):
            for p, position in enumerate(POSITIONS):
                for variant in ((0, 1) if kind in doubled_kinds(has_scene_relevant) else (0,)):
                    plans.append(CellPlan(kind, (i + p) % 3, position, variant, 9 + 3 * i + p, instruction, "instruction"))
    return plans
