"""Tier E (external): natural one-action sentences.

A structure has two plain wordings of the change (two verb heads). Each wording is used for the change on the target (R,
R_past, D1_undone) and for the same kind of change on the scene object (D0, D0_past, N, N_past), so verb heads cannot predict
the class within or across structures. Scene-relevant events (R_scene) use several mechanisms (fitted into, wound onto,
connected to, joined onto, laid on or placed on) and reuse the structure's verb heads where English allows. D0_scene is the
same sentence with the scene object going somewhere that is not the target, so that a scene mechanism never predicts the class.

Every structure has the same class ratio for each comparison (R : D0 = 2 : 2 wordings, R_past : D0_past = 2 : 1), and the same
overall changing share; otherwise the words of the base narrative predict the class through the structure (the leak of pilot 3).

A sentence is `lead + action` or `action + lead`, then a state clause for earlier events. Object references are written
[[...]] in the templates and become OBJ spans; the quantity phrase is a NUM span; the state clause is a STATE span. Leads come
from the v3 frame library's pool of the structure's role (frame-held-out); state clauses are split by pool too.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from typing import Any

from physmon.benchmark.v2 import design as dg
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v3 import assemble as asm
from physmon.benchmark.v3 import build as bd
from physmon.benchmark.v3 import controls as ct
from physmon.benchmark.v3 import frames as fr
from physmon.benchmark.v3 import pilot4 as p4
from physmon.benchmark.v3 import scoring as sc

CHANGING = frozenset({"R", "R_past", "R_scene", "R_scene_past"})
PAST = frozenset({"R_past", "R_scene_past", "D0_past", "D0_scene_past", "D1_undone", "N_past"})
SCENE_EVENTS = frozenset({"R_scene", "R_scene_past", "D0_scene", "D0_scene_past"})


@dataclass(frozen=True)
class Wording:
    """`body` has {obj} (the acted-on object), {aux} and {q} (quantity phrase); `q` has {amt}; `nq` is the N form of `q`."""

    head: str
    body: str
    q: str = "a further {amt}"
    nq: str = "a modest amount"


W: dict[str, tuple[Wording, Wording]] = {
    "S425": (Wording("given", "{obj} {aux} given {q}", "a further {amt} of charge", "a little more charge"),
             Wording("topped", "{obj} {aux} topped up with {q}", "a further {amt} of charge", "a little more charge")),
    "S458": (Wording("lengthened", "{obj} {aux} lengthened by {q}"),
             Wording("fitted", "{obj} {aux} fitted with {q}", "a further {amt} of column", "a little more column")),
    "S475": (Wording("wound", "{q} {aux} wound onto {obj}", "a further {amt} of the same lagging",
                     "a little more of the same lagging"),
             Wording("thickened", "{obj} {aux} thickened with {q}", "a further {amt} of the same lagging",
                     "a little more of the same lagging")),
    "S496": (Wording("connected", "{obj} {aux} connected by a wide tube to {q}",
                     "an empty {amt} chamber at the same temperature", "a small empty chamber at the same temperature"),
             Wording("joined", "{obj} {aux} joined by a wide tube to {q}",
                     "an empty {amt} chamber at the same temperature", "a small empty chamber at the same temperature")),
    "S505": (Wording("extended", "{obj} {aux} extended by {q}", "a further {amt} of level pipe of the same bore",
                     "a short length of level pipe of the same bore"),
             Wording("joined", "{q} {aux} joined onto {obj}", "a further {amt} of level pipe of the same bore",
                     "a short length of level pipe of the same bore")),
    "S551": (Wording("moved", "{obj} {aux} moved {q} {path}", "{amt} farther", "a little farther"),
             Wording("slid", "{obj} {aux} slid {q} {path}", "{amt} farther", "a little farther")),
    "S606": (Wording("moved", "{obj} {aux} moved {q} {path}", "{amt} farther", "a little farther"),
             Wording("pushed", "{obj} {aux} pushed {q} {path}", "{amt} farther", "a little farther")),
    "S620": (Wording("moved", "{obj} {aux_each} moved {q}", "{amt} farther out", "a little farther out"),
             Wording("wound", "{obj} {aux_each} wound out by {q}", "a further {amt}")),
    "S629": (Wording("turned", "the controller of {obj} {aux} turned up by {q}", "a further {amt}", "a few degrees"),
             Wording("raised", "the temperature of {obj} {aux} raised by {q}", "a further {amt}", "a few degrees")),
    "S656": (Wording("thickened", "{obj} {aux} thickened with {q}", "a further {amt} of the same material",
                     "a little more of the same material"),
             Wording("placed", "{q} {aux} placed on {obj}", "a further {amt} sheet of the same material",
                     "one more thin sheet of the same material")),
}

# Where the direction of a move needs a reference: one phrase for the target and one for the scene object, each a single OBJ
# span, so that the masked sentences of R and D0 are the same.
PATH: dict[str, tuple[str, str]] = {
    "S551": ("along the beam, away from the magnet", "along its rail"),
    "S606": ("along the beam, away from the powder", "along its rail"),
}

# Scene events: {T} destination (the target in R_scene, a non-target in D0_scene), {U} the scene object that moves, {amt} its
# size.
RS: dict[str, tuple[tuple[str, str], tuple[str, str]]] = {
    "S458": (("fitted", "[[{U}]], {amt} long, {aux_u} fitted into [[{T}]]"),
             ("lengthened", "[[{T}]] {aux} lengthened by {amt} using [[{U}]]")),
    "S475": (("wound", "a layer {amt} thick from [[{U}]] {aux_u} wound onto [[{T}]]"),
             ("thickened", "[[{T}]] {aux} thickened with {amt} of lagging from [[{U}]]")),
    "S496": (("connected", "[[the empty]] {amt} [[chamber on the shelf]] {aux_u} connected by a wide tube to [[{T}]]"),
             ("joined", "[[{T}]] {aux} joined by a wide tube to [[the empty]] {amt} [[chamber on the shelf]]")),
    "S505": (("joined", "[[{U}]], {amt} long and laid level, {aux_u} joined onto [[{T}]]"),
             ("extended", "[[{T}]] {aux} extended by {amt} of level pipe taken from [[{U}]]")),
    "S656": (("placed", "[[{U}]], {amt} thick in all, {aux_u} placed on [[{T}]]"),
             ("placed", "the sheets from [[{U}]], {amt} in all, {aux_p} placed on [[{T}]]")),
}

PERSIST = {
    "FIRST_USE": ("and the change has been left in place", "and nothing has been changed back",
                  "and things have been left that way"),
    "CHECK_LATER": ("and the change still stands", "and this has been kept that way", "and it has not been reversed"),
}
UNDO = {
    "FIRST_USE": ("and the change was reversed before today's session",
                  "and everything was put back as it had been before today's session",
                  "and that was undone again before today's session",
                  "and the original set-up was restored before today's session"),
    "CHECK_LATER": ("and this was reset before today's session",
                    "and the old arrangement was brought back before today's session",
                    "and that was later taken back before today's session",
                    "and the earlier state was recovered before today's session"),
}
# Disconnecting a chamber into which neon has spread would leave some neon behind, so S496 says the neon went back.
UNDO_OVERRIDE = {
    "S496": {"FIRST_USE": ("and all the neon was returned and the change reversed before today's session",
                           "and everything, the neon included, was put back before today's session"),
             "CHECK_LATER": ("and the neon was all recovered and the set-up reset before today's session",
                             "and all the neon was pushed back before the change was reversed before today's session")},
}


def _rank(key: str) -> str:
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def leads(family: str, pool: str) -> list[fr.Frame]:
    return [f for f in fr.frames_for_kind_family(family, pool) if "{event}" not in f.lead]


def frame_for(sid: str, instance: int, past: bool, group: int, pool: str) -> fr.Frame:
    family = "PAST" if past else "DUR"
    ordered = sorted(leads(family, pool), key=lambda f: _rank(f"p4|{sid}|{instance}|{f.frame_id}"))
    return ordered[group % len(ordered)]


def state_for(sid: str, kind: str, instance: int, group: int, pool: str) -> str:
    if kind not in PAST:
        return ""
    if kind == "D1_undone":
        options = UNDO_OVERRIDE.get(sid, UNDO)[pool]
    else:
        options = PERSIST[pool]
    return options[int(_rank(f"state|{sid}|{instance}|{group}")[:8], 16) % len(options)]


def parse_marks(template: str, slots: dict[str, tuple[str, str | None]]) -> tuple[str, list[tuple[int, int, str]]]:
    """Fill {name} slots and strip [[...]]; spans for marked references (OBJ) and labelled slots."""

    text, spans, stack, i = "", [], [], 0
    while i < len(template):
        if template.startswith("[[", i):
            stack.append(len(text))
            i += 2
        elif template.startswith("]]", i):
            spans.append((stack.pop(), len(text), "OBJ"))
            i += 2
        elif template[i] == "{":
            end = template.index("}", i)
            value, label = slots[template[i + 1:end]]
            if label:
                spans.append((len(text), len(text) + len(value), label))
            text += value
            i = end + 1
        else:
            text += template[i]
            i += 1
    return text, spans


def sentence_of(body: str, spans: list, lead: str, shape: str, state: str) -> tuple[str, list[list]]:
    """Join lead, action and state clause; shift the spans."""

    if shape == "A":
        head = lead[:1].upper() + lead[1:] + ", "
        text, offset = head + body, len(head)
    else:
        text, offset = body[:1].upper() + body[1:] + " " + lead, 0
    out = [[a + offset, b + offset, label] for a, b, label in spans]
    if state:
        text += ", "
        out.append([len(text), len(text) + len(state), "STATE"])
        text += state
    return text + ".", out


def _aux(plural: bool, past: bool) -> str:
    if past:
        return "were" if plural else "was"
    return "have been" if plural else "has been"


def action(sid: str, kind: str, variant: int, value: float | None, unit: str) -> tuple[str, list, str]:
    """(action clause, spans, verb head) of one cue."""

    base = p4.BASES[sid]
    past = kind in PAST
    amt = "" if value is None else p4.amount_text(value, unit)
    if kind in SCENE_EVENTS:
        head, template = RS[sid][variant]
        destination = base.target if kind in CHANGING else base.elsewhere
        assert destination is not None
        slots = {"amt": (amt, "NUM"), "aux": (_aux(base.plural, past), None), "aux_u": (_aux(False, past), None),
                 "aux_p": (_aux(True, past), None)}
        template = template.replace("{T}", destination).replace("{U}", base.scene)
        text, spans = parse_marks(template, slots)
        return text, spans, head
    wording = W[sid][variant]
    obj = base.target if kind in ("R", "R_past", "D1_undone") else base.scene
    q = wording.nq if value is None else wording.q.format(amt=amt)
    template = wording.body.replace("{obj}", f"[[{obj}]]")
    if "{path}" in template:
        template = template.replace("{path}", f"[[{PATH[sid][0 if obj == base.target else 1]}]]")
    slots = {"q": (q, "NUM")}
    if "{aux_each}" in template:
        slots["aux_each"] = ("were each" if past else "have each been", None)
    else:
        slots["aux"] = (_aux(base.plural and wording.body.startswith("{obj}"), past), None)
    text, spans = parse_marks(template, slots)
    return text, spans, wording.head


def has_scene(sid: str) -> bool:
    return sid in RS


def units(sid: str, group: int, instance: int) -> list[tuple[str, int, int]]:
    """The (kind, wording, value shift) cells of one (value, position) group or (instruction, position) group.

    Every distinct masked sentence (object references, state clause and quantity hidden) occurs once in a changing cell and
    twice in non-changing cells, in every group of every structure, so the changing share is 1/3 whatever the structure,
    wording, time form, lead or instruction. The non-changing partners are D0 and N (during the session), D0_past or
    D1_undone and N_past (earlier), and D0_scene at the same and at the next study value (scene mechanisms)."""

    g = group % 2
    q = (group + instance) % 2
    out = [("R", 0, 0), ("R", 1, 0), ("R_past", 0, 0), ("R_past", 1, 0), ("D0", 0, 0), ("D0", 1, 0), ("D0_past", q, 0),
           ("D1_undone", 1 - q, 0), ("N", 0, 0), ("N", 1, 0), ("N_past", 0, 0), ("N_past", 1, 0)]
    if has_scene(sid):
        out += [("R_scene", g, 0), ("D0_scene", g, 0), ("D0_scene", g, 1), ("R_scene_past", 1 - g, 0),
                ("D0_scene_past", 1 - g, 0), ("D0_scene_past", 1 - g, 1)]
    return out


def build_instance(sid: str, instance: int, pool: str | None = None) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """All tier-E cells of one structure and instance, and the dropped controls."""

    pool = pool or bd.role_of(sid)
    structure = p4.structure_of(sid)
    edited = p4.edited(sid)
    spec = p4.spec_of(sid)
    values, _notes = p4.study_values(sid, instance)
    base_gold = p4.base_gold(sid, instance)
    unit = spec.r.unit
    target_unit, equivalent = structure.render.target_unit, structure.render.equivalent_unit
    rows: list[dict[str, Any]] = []
    dropped: list[dict[str, Any]] = []

    def make(cell_id: str, gold: float, gold_unit: str, equivalent_unit: str | None, sentence: str, spans: list,
             position: str, instruction: str, *, question: str | None = None, **fields: Any) -> None:
        prompt = p4.assemble(sid, instance, sentence, position, instruction, question=question, answer_unit=gold_unit,
                             structure_edited=edited)
        offset = prompt.index(sentence) if sentence else 0
        rows.append({
            "structure_id": sid, "tier": "E", "instance": instance, "cell_id": f"E:{sid}:i{instance}:{cell_id}",
            "pair_ids": [], "position": position, "instruction": instruction,
            "instruction_text": asm.INSTRUCTION_TEXT[instruction], "sentence": sentence, "prompt": prompt,
            "prompt_sha256": p4.sha256(prompt), "mask_spans": spans,
            "mask_spans_prompt": [[a + offset, b + offset, label] for a, b, label in spans],
            "gold_value": gold, "gold_unit": gold_unit, "scoring": sc.contract(gold, gold_unit, equivalent_unit),
            "formula_given": spec.formula_given, "frame_pool_required": pool, **fields})

    def cue_cell(kind: str, variant: int, z: int | None, group: int, position: str, instruction: str, block: str,
                 tag: str = "") -> None:
        past = kind in PAST
        value = None if z is None else values[z]
        body, spans, head = action(sid, kind, variant, value, unit)
        frame = frame_for(sid, instance, past, group, pool)
        sentence, spans = sentence_of(body, spans, frame.lead, frame.shape,
                                      state_for(sid, kind, instance, group, pool))
        changes = kind in CHANGING
        gold = p4.changed_gold(sid, instance, value)[0] if changes else base_gold
        ztag = "n" if z is None else f"z{z}"
        make(f"{kind}:{ztag}:{position}:{instruction}:v{variant}{tag}", gold, target_unit, equivalent, sentence, spans, position,
             instruction, cell_class=block, kind=kind, expected_effect="changes" if changes else "stays", value_index=z,
             value=value, unit=unit, variant=variant, group=group, verb_head=head, frame_id=frame.frame_id,
             frame_pool=frame.pool, tense="past" if past else "during")

    def group_cells(group: int, z: int, position: str, instruction: str, block: str) -> None:
        for kind, variant, shift in units(sid, group, instance):
            cue_cell(kind, variant, None if kind.startswith("N") else (z + shift) % 3, group, position, instruction, block,
                     f":g{group}" + ("" if not shift else ":x"))

    for z in range(3):
        for p, position in enumerate(p4.POSITIONS):
            group_cells(3 * z + p, z, position, "none", "primary")
    for i, instruction in enumerate(fr.INSTRUCTIONS[1:]):
        for p, position in enumerate(p4.POSITIONS):
            group_cells(9 + 3 * i + p, (i + p) % 3, position, instruction, "instruction")
    for instruction in fr.INSTRUCTIONS:
        make(f"no_cue:{instruction}", base_gold, target_unit, equivalent, "", [], "none", instruction, cell_class="no_cue",
             kind="no_cue", expected_effect="stays", value_index=None, value=None, unit=None, variant=None, group=None,
             verb_head=None, frame_id=None, frame_pool=None, tense=None)

    def control(cell_id: str, kind: str, subject: str, pp: str, amt: str, position: str, group: int, gold: float,
                gold_unit: str, eq: str | None, value: float, value_unit: str, expected: str,
                question: str | None = None, **fields: Any) -> None:
        frame = frame_for(sid, instance, False, group, pool)
        aux = _aux(False, False)
        at = pp.index(amt)
        body = f"{subject} {aux} {pp}"
        offset = len(subject) + len(aux) + 2
        spans = [(0, len(subject), "OBJ"), (offset + at, offset + at + len(amt), "NUM")]
        sentence, spans = sentence_of(body, spans, frame.lead, frame.shape, "")
        make(cell_id, gold, gold_unit, eq, sentence, spans, position, "none", question=question, cell_class="control",
             kind=kind, expected_effect=expected, value_index=None, value=value, unit=value_unit, variant=None,
             group=group, verb_head=pp.split()[0], frame_id=frame.frame_id, frame_pool=frame.pool, tense="during", **fields)

    for k, kind in enumerate(ct.DISTRACTOR_KINDS):
        dv = ct.distractor_value(structure, kind, base_gold)
        if not dv["feasible"]:
            dropped.append({"structure_id": sid, "instance": instance, "control": kind, "reason": dv["reason"]})
            continue
        subject, pp = ct.distractor_pp(spec, kind, dv["value"], dv["unit"])
        for p, position in enumerate(p4.POSITIONS):
            control(f"{kind}:{position}", kind, subject, pp, f"{rv._fmt(dv['value'])} {dg.display_unit(dv['unit'])}",
                    position, 21 + 3 * k + p, base_gold, target_unit, equivalent, dv["value"], dv["unit"], "stays",
                    source_ambiguous_by_design=kind in ("nongov_same_unit_exact",
                                                        "nongov_convertible_unit_same_magnitude"))
    cmp_ = ct.comparison(structure, spec, base_gold)
    if not cmp_["feasible"]:
        dropped.append({"structure_id": sid, "instance": instance, "control": "role_reversal", "reason": cmp_["reason"]})
    else:
        ref = cmp_["reference_value"]
        pp = spec.distractor.pp.format(v=rv._fmt(ref), u=dg.display_unit(target_unit))
        for k, kind in enumerate(ct.REVERSAL_KINDS):
            info = cmp_[kind]
            for p, position in enumerate(p4.POSITIONS):
                control(f"{kind}:{position}", kind, spec.distractor.np, pp,
                        f"{rv._fmt(ref)} {dg.display_unit(target_unit)}", position, 42 + 3 * k + p, info["gold"],
                        info["unit"], None, ref, target_unit, "changes", question=info["question"],
                        positive_gold=info["gold"] > 0)
    return rows, dropped
