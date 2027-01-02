"""PROTOTYPE, untracked (rule 20 draft): build the text of a structure from an accepted spec.

A structure's three objects are told apart by a person's first name ("Diego's cylinder"); the target and the same-level object
share noun X, the different-level object has noun Y, and instance 1 swaps X and Y in every text (X equal to Y: "shared"). Values, golds, units,
attribute names and physics are inherited from the accepted spec: only strings are rewritten.

Markers in the rewritten strings: §T §S §D the three names; §x the noun of the target and same object in instance 0; §y the
noun of the different object in instance 0. Instance 1 reads §x as Y and §y as X.
"""

from __future__ import annotations

import dataclasses
import re
from collections.abc import Callable
from typing import Any

from physmon.benchmark.v3.p5d_spec import SC

CK_TEXT = ("name", "sentences", "premises")


def walk(value: Any, fn: Callable[[str], str]) -> Any:
    """`fn` applied to every string inside a spec value; numbers and functions stay."""

    if isinstance(value, str):
        return fn(value)
    if isinstance(value, tuple | list):
        return type(value)(walk(v, fn) for v in value)
    if isinstance(value, dict):
        return {k: walk(v, fn) for k, v in value.items()}
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return dataclasses.replace(value, **{f.name: walk(getattr(value, f.name), fn) for f in dataclasses.fields(value)})
    return value


def reorder_values(text: str, diff_first: bool) -> str:
    """The value sentence with the different-level object's clause before the same-level object's clause."""

    if not diff_first:
        return text
    head = "Before any session, "
    assert text.startswith(head) and text.endswith("."), text
    parts = []
    for part in text[len(head):-1].split("; "):
        clauses = re.split(r",? and (?=the )", part)
        assert len(clauses) == 2, part
        parts.append(" and ".join(reversed(clauses)))
    return head + "; ".join(parts) + "."


def instantiate(value: Any, names: tuple[str, str, str], x: str, y: str) -> Any:
    table = {"§T": names[0], "§S": names[1], "§D": names[2], "§x": x, "§y": y}

    def fill(s: str) -> str:
        for mark, word in table.items():
            s = s.replace(mark, word)
        return s

    return walk(value, fill)


def rewrite(base: SC, ck: dict[str, dict], *, old: tuple[str, str, str], names: tuple[str, str, str], pair: tuple[str, str],
            edits: list[tuple[str, str]], same_first: bool, scene_tail: str, head_evidence: str, where: str = " in the laboratory",
            verb: str = "are set up") \
        -> tuple[SC, dict[str, dict], list[tuple[str, str]]]:
    """(spec of instance 0 with `instance1`, its CK entries, the edits as marked) for one structure."""

    first, second = ("§S's §x", "§D's §y") if same_first else ("§D's §y", "§S's §x")
    refs = ("§T's §x", "§S's §x", "§D's §y")
    all_edits = list(edits)
    for was, now in zip(old, refs, strict=True):  # the old destination references, also where they open a sentence
        all_edits += [(f"the {was}", now), (f"The {was}", now)]
    used: set[str] = set()

    def apply(s: str) -> str:
        for was, now in all_edits:
            if was in s:
                used.add(was)
                s = s.replace(was, now)
        return s

    marked = dataclasses.replace(base, scene_values_text=reorder_values(base.scene_values_text, not same_first))
    marked = walk(dataclasses.replace(marked, dests=(), instance1=None), apply)
    marked_ck = {stratum: {**entry, **{k: walk(entry[k], apply) for k in CK_TEXT}} for stratum, entry in ck.items()}
    unused = [was for was, _now in edits if was not in used]
    assert not unused, unused
    marked = dataclasses.replace(
        marked,
        scene=f"{first} and {second} {verb}{where}, {scene_tail}.",  # reads in both item orders
        scene_refs=(refs[1], refs[2]),
        posture=(("located", head_evidence), ("located", verb), ("located", verb)),
        dests=((refs,), (("the §x §T set up", "the §x §S set up", "the §y §D set up"),)))
    x, y = pair
    specs, cks = [], []
    for nouns in ((x, y), (y, x)):
        spec = instantiate(marked, names, *nouns)
        specs.append(dataclasses.replace(spec, object_nouns=(nouns[0], nouns[0], nouns[1]), object_names=names))
        cks.append(instantiate({s: {k: e[k] for k in CK_TEXT} for s, e in marked_ck.items()}, names, *nouns))
    entries = {s: {**ck[s], **cks[0][s], "i1": cks[1][s]} for s in ck}
    return dataclasses.replace(specs[0], instance1=specs[1]), entries, all_edits


def pool_components(specs: dict[str, SC]) -> dict[str, tuple]:
    """(object noun, no preposition, the name that tells the object apart) of the three objects, instance 0."""

    return {sid: tuple((n, "none", name) for n, name in zip(sd.object_nouns, sd.object_names, strict=True))
            for sid, sd in specs.items()}
