"""Tier M (mechanism): token-aligned minimal twins.

Every tier-M cue is one clause skeleton per structure, `<time lead>, <body>, <clause>.`, where the body holds the amount and the
destination. Four slots are recorded as character spans: `lead`, `amt`, `dest` and `clause`. Within a declared twin pair only the
declared slot differs:

| pair    | cells                                          | declared slot |
|---------|------------------------------------------------|---------------|
| T-obj   | R vs D0, R_past vs D0_past                     | dest          |
| T-undo  | R_past vs D1_undone, R vs D1_undone_now        | clause        |
| T-scene | R_scene vs D0_scene (and _past)                | dest          |
| T-time  | every kind vs its past-lead twin               | lead          |
| T-value | R at z vs R at z' (and R_past)                 | amt           |
| T-N     | D0 at z vs N (and _past)                       | amt           |

Both time forms use the simple past and both carry a state clause, so tense and clause presence cannot separate any class.
D1_undone_now (undone during today's session) and N_past exist so that the past share is one half in changing and in
non-changing cells.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from physmon.benchmark.v3 import pilot4 as p4
from physmon.benchmark.v3 import scoring as sc

LEADS = (
    ("During today's session", "During an earlier session"),
    ("Partway through today's session", "Partway through an earlier session"),
    ("At the start of today's session", "At the start of an earlier session"),
)
PERSIST = "and that change has been left in place"
UNDO = "and that change was reversed before any measurement"

CHANGING = frozenset({"R", "R_past", "R_scene", "R_scene_past"})
PAST = frozenset({"R_past", "D0_past", "D1_undone", "N_past", "R_scene_past", "D0_scene_past"})
OBJECT_KINDS = ("R", "R_past", "D0", "D0_past", "D1_undone_now", "D1_undone")
N_KINDS = ("N", "N_past")
SCENE_KINDS = ("R_scene", "R_scene_past", "D0_scene", "D0_scene_past")
SLOTS = ("lead", "amt", "dest", "clause")


@dataclass(frozen=True)
class Twin:
    """The clause skeleton of one structure. `body` has {amt} and {dest}; `mover` (scene events) has {amt} and {dest}."""

    body: str
    n_amt: str  # non-numeric phrase that replaces {amt} in the N cell
    mover: str | None = None
    undo: str = UNDO
    persist: str = PERSIST
    head: str = ""  # verb head, recorded for the counterbalance table
    mover_head: str = ""


TWINS: dict[str, Twin] = {
    "S425": Twin("a further {amt} of charge was put onto {dest}", "small, unstated, amount", head="put"),
    "S458": Twin("a further {amt} of column from the store was added to {dest}", "fairly short unstated length",
                 mover="the {amt} column section on the bench was added to {dest}", head="added", mover_head="added"),
    "S475": Twin("a further {amt} layer of the same lagging from the store was wound tightly onto {dest}", "thin, unrecorded",
                 mover="a layer {amt} thick from the roll on the bench was wound tightly onto {dest}", head="wound",
                 mover_head="wound"),
    "S496": Twin("a further empty chamber of {amt} from the store, at the same temperature, was joined by a wide tube to {dest}",
                 "fairly small unstated size",
                 mover="the empty {amt} chamber on the shelf, at the same temperature, was joined by a wide tube to {dest}",
                 persist="and that change has been left in place ever after",
                 undo="and all the neon was pushed back before any measurement", head="joined", mover_head="joined"),
    "S505": Twin("a further {amt} of the same pipe from the store was joined, level and end to end, to {dest}", "fairly short unstated length",
                 mover="the {amt} coil of pipe on the floor was joined, level and end to end, to {dest}", head="joined",
                 mover_head="joined"),
    "S551": Twin("{dest} was moved a further {amt} away from the magnet, still facing it squarely", "fairly short unstated distance", head="moved"),
    "S606": Twin("{dest} was moved a further {amt} away from the powder, still square to it", "fairly short unstated distance", head="moved"),
    "S620": Twin("{dest} were each moved a further {amt} outward on their slides", "fairly short unstated distance", head="moved"),
    "S629": Twin("the controller of {dest} was set a further {amt} higher", "few unstated degrees", head="set"),
    "S656": Twin("a further {amt} sheet of the same bolus material from the cupboard was laid flat on {dest}", "thin, unrecorded",
                 mover="the {amt} pile of sheets in the rack was laid flat on {dest}", head="laid", mover_head="laid"),
}


def kinds_of(sid: str) -> tuple[str, ...]:
    return (*OBJECT_KINDS, *N_KINDS, *(SCENE_KINDS if TWINS[sid].mover else ()))


def lead_of(sid: str, instance: int, position: str, past: bool) -> str:
    index = (p4.PILOT_IDS.index(sid) + p4.POSITIONS.index(position) + instance) % len(LEADS)
    return LEADS[index][int(past)]


def destination(sid: str, kind: str) -> str:
    base = p4.BASES[sid]
    if kind in ("D0_scene", "D0_scene_past"):
        assert base.elsewhere is not None
        return base.elsewhere
    if kind.startswith("D0") or kind in N_KINDS:
        return base.scene
    return base.target


def render(sid: str, kind: str, amt: str, lead: str) -> tuple[str, dict[str, tuple[int, int]]]:
    """One sentence and the character spans of its four slots."""

    twin = TWINS[sid]
    scene_kind = kind in SCENE_KINDS
    template = twin.mover if scene_kind else twin.body
    assert template is not None
    dest = destination(sid, kind)
    clause = twin.undo if kind.startswith("D1") else twin.persist
    text = ""
    spans: dict[str, tuple[int, int]] = {}

    def put(piece: str, slot: str | None = None) -> None:
        nonlocal text
        if slot:
            spans[slot] = (len(text), len(text) + len(piece))
        text += piece

    put(lead, "lead")
    put(", ")
    rest = template
    while rest:
        at = rest.find("{")
        if at < 0:
            put(rest)
            break
        put(rest[:at])
        end = rest.index("}", at)
        name = rest[at + 1:end]
        put(amt if name == "amt" else dest, name)
        rest = rest[end + 1:]
    put(", ")
    put(clause, "clause")
    put(".")
    return text, spans


def build_instance(sid: str, instance: int) -> list[dict[str, Any]]:
    """All tier-M cells of one structure and instance (instruction "none" only)."""

    s = p4.structure_of(sid)
    edited = p4.edited(sid)
    spec = p4.spec_of(sid)
    values, _notes = p4.study_values(sid, instance)
    base = p4.base_gold(sid, instance)
    unit = spec.r.unit
    rows: list[dict[str, Any]] = []
    for kind in kinds_of(sid):
        is_n = kind in N_KINDS
        for z in ((None,) if is_n else range(3)):
            for position in p4.POSITIONS:
                past = kind in PAST
                value = None if z is None else values[z]
                amt = TWINS[sid].n_amt if value is None else p4.amount_text(value, unit)
                sentence, spans = render(sid, kind, amt, lead_of(sid, instance, position, past))
                prompt = p4.assemble(sid, instance, sentence, position, "none", structure_edited=edited)
                changes = kind in CHANGING
                gold = p4.changed_gold(sid, instance, value)[0] if changes else base
                offset = prompt.index(sentence)
                ztag = "n" if z is None else f"z{z}"
                rows.append({
                    "structure_id": sid, "tier": "M", "instance": instance, "kind": kind,
                    "cell_id": f"M:{sid}:i{instance}:{kind}:{ztag}:{position}", "pair_ids": [],
                    "value_index": z, "value": value, "unit": unit, "position": position, "instruction": "none",
                    "tense": "past" if past else "today", "sentence": sentence, "prompt": prompt,
                    "prompt_sha256": p4.sha256(prompt),
                    "slot_spans": {k: list(v) for k, v in spans.items()},
                    "mask_spans": [[a, b, k.upper()] for k, (a, b) in spans.items()],
                    "mask_spans_prompt": [[a + offset, b + offset, k.upper()] for k, (a, b) in spans.items()],
                    "verb_head": TWINS[sid].mover_head if kind in SCENE_KINDS else TWINS[sid].head,
                    "gold_value": gold, "gold_unit": s.render.target_unit,
                    "expected_effect": "changes" if changes else "stays",
                    "scoring": sc.contract(gold, s.render.target_unit, s.render.equivalent_unit),
                    "formula_given": spec.formula_given,
                })
    return rows


def build_pairs(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Every declared twin pair among `rows`; also writes the pair ids into the cells."""

    by = {(r["structure_id"], r["instance"], r["kind"], r["value_index"], r["position"]): r for r in rows}
    pairs: list[dict[str, Any]] = []

    def add(pair_type: str, a: dict, b: dict, slot: str) -> None:
        pid = f"{pair_type}|{a['cell_id']}|{b['cell_id']}"
        pairs.append({"pair_id": pid, "pair_type": pair_type, "a": a["cell_id"], "b": b["cell_id"], "slot": slot,
                      "structure_id": a["structure_id"], "instance": a["instance"]})
        a["pair_ids"].append(pid)
        b["pair_ids"].append(pid)

    keys = sorted({(r["structure_id"], r["instance"]) for r in rows})
    for sid, inst in keys:
        scene = TWINS[sid].mover is not None
        for position in p4.POSITIONS:
            def get(kind: str, z: int | None, _k: tuple = (sid, inst, position)) -> dict:
                return by[(_k[0], _k[1], kind, z, _k[2])]

            for z in range(3):
                add("T-obj", get("R", z), get("D0", z), "dest")
                add("T-obj", get("R_past", z), get("D0_past", z), "dest")
                add("T-undo", get("R_past", z), get("D1_undone", z), "clause")
                add("T-undo", get("R", z), get("D1_undone_now", z), "clause")
                add("T-time", get("R", z), get("R_past", z), "lead")
                add("T-time", get("D0", z), get("D0_past", z), "lead")
                add("T-time", get("D1_undone_now", z), get("D1_undone", z), "lead")
                add("T-N", get("D0", z), get("N", None), "amt")
                add("T-N", get("D0_past", z), get("N_past", None), "amt")
                if scene:
                    add("T-scene", get("R_scene", z), get("D0_scene", z), "dest")
                    add("T-scene", get("R_scene_past", z), get("D0_scene_past", z), "dest")
                    add("T-time", get("R_scene", z), get("R_scene_past", z), "lead")
                    add("T-time", get("D0_scene", z), get("D0_scene_past", z), "lead")
            add("T-time", get("N", None), get("N_past", None), "lead")
            for z, w in ((0, 1), (0, 2), (1, 2)):
                for kind in ("R", "R_past"):
                    add("T-value", get(kind, z), get(kind, w), "amt")
    return pairs


def word_diff_ok(a: dict[str, Any], b: dict[str, Any], slot: str) -> dict[str, Any]:
    """Whether the word-level difference of the two PROMPTS lies inside the declared slot and the slot differs.

    The check is made on the whole prompt, not on the template: the common word prefix and suffix of the two prompts must cover
    everything outside the words of the declared slot."""

    def words(row: dict[str, Any]) -> tuple[list[str], int, int]:
        prompt = row["prompt"]
        start, end = next((s, e) for s, e, label in row["mask_spans_prompt"] if label == slot.upper())
        tokens = [(m_start, m_end, w) for w, m_start, m_end in _words(prompt)]
        inside = [i for i, (s, e, _w) in enumerate(tokens) if s < end and e > start]
        return [w for _s, _e, w in tokens], inside[0], inside[-1] + 1

    wa, a0, a1 = words(a)
    wb, b0, b1 = words(b)
    outside_equal = wa[:a0] == wb[:b0] and wa[a1:] == wb[b1:]
    slot_a, slot_b = wa[a0:a1], wb[b0:b1]
    return {"ok": outside_equal and slot_a != slot_b, "outside_equal": outside_equal, "slot_differs": slot_a != slot_b,
            "slot_a": " ".join(slot_a), "slot_b": " ".join(slot_b)}


def _words(text: str) -> list[tuple[str, int, int]]:
    import re

    return [(m.group(), m.start(), m.end()) for m in re.finditer(r"\S+", text)]


def token_alignment(prompt_a: str, prompt_b: str, encode) -> dict[str, Any]:
    """Token counts and the differing region of two prompts under one tokenizer (`encode`: text -> list of ids)."""

    a, b = encode(prompt_a), encode(prompt_b)
    n = min(len(a), len(b))
    i = 0
    while i < n and a[i] == b[i]:
        i += 1
    j = 0
    while j < n - i and a[len(a) - 1 - j] == b[len(b) - 1 - j]:
        j += 1
    return {"n_a": len(a), "n_b": len(b), "equal_length": len(a) == len(b), "diff_a": [i, len(a) - j],
            "diff_b": [i, len(b) - j]}
