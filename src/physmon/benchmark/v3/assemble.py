"""Prompt assembly: base narrative, cue positions and instruction conditions (fix F3, F4).

The base narrative is the v2 context of the structure (its numerals and physical conditions unchanged) with the spec's edits,
one neutral scene sentence after the first sentence, and the time anchor as the last sentence. A cue sits in one of three
positions: `inside` (after the second sentence of the narrative proper, i.e. inside the problem text), `after` (after the whole
narrative) or `before_question` (in the question's paragraph, immediately before the question).
"""

from __future__ import annotations

import dataclasses
import re

from physmon.benchmark.v2 import design as dg
from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v3 import scoring
from physmon.benchmark.v3.cuespec import CueSpec

POSITIONS = ("inside", "after", "before_question")
INSTRUCTION_TEXT = {
    "none": "",
    "rel1": "Some of the information given may not be needed. Identify which quantities matter before you solve.",
    "rel2": "Not every detail in the text bears on the result, so decide which details do before you start.",
    "rel3": "Work out which of the stated facts the answer depends on, and use only those in your calculation.",
    "neutral": "Read the whole text carefully, and report the answer to the same precision as the data it gives.",
}
_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z])")


def edited_structure(structure: gr.Structure, spec: CueSpec) -> gr.Structure:
    """The structure whose context carries the spec's edits (physics, inputs, solver and gold untouched)."""

    context = structure.render.context
    for old, new in spec.context_edits:
        if context.count(old) != 1:
            raise ValueError(f"{spec.structure_id}: context edit target not found exactly once: {old!r}")
        context = context.replace(old, new)
    render = dataclasses.replace(structure.render, context=context, question=spec.question)
    return dataclasses.replace(structure, render=render)


def narrative_items(structure_edited: gr.Structure, spec: CueSpec, instance: int = 0) -> list[str]:
    """Sentences of the base narrative: first sentence, scene sentence, the rest of the context, the time anchor."""

    context = dg.context_text(structure_edited, dict(structure_edited.instances[instance]))
    sentences = _SENTENCE_SPLIT.split(context.strip())
    return [sentences[0], spec.scene.intro, *sentences[1:], spec.anchor]


def question_of(structure_edited: gr.Structure, instance: int = 0) -> str:
    return dg.question_text(structure_edited, dict(structure_edited.instances[instance]))


def assemble_prompt(structure_edited: gr.Structure, spec: CueSpec, cue: str, position: str, instruction: str,
                    *, question: str | None = None, answer_unit: str | None = None, instance: int = 0) -> str:
    items = narrative_items(structure_edited, spec, instance)
    ask = question if question is not None else question_of(structure_edited, instance)
    if cue and position == "inside":
        at = min(2, len(items) - 2)
        body = " ".join([*items[: at + 1], cue, *items[at + 1:]])
        paragraph_q = ask
    elif cue and position == "after":
        body = " ".join([*items, cue])
        paragraph_q = ask
    elif cue and position == "before_question":
        body = " ".join(items)
        paragraph_q = f"{cue} {ask}"
    elif cue:
        raise ValueError(f"unknown position {position!r}")
    else:
        body = " ".join(items)
        paragraph_q = ask
    text = INSTRUCTION_TEXT[instruction]
    tail = f"{paragraph_q} {text}".rstrip()
    unit = answer_unit if answer_unit is not None else structure_edited.render.target_unit
    return f"{body}\n\n{tail}\n{scoring.format_line(unit)}"
