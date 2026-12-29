"""Pilot 5: the superset cell schema of m500_v2 on the ten FIRST_USE structures (text only; no model is run).

The physics layer (graph, inputs, hand-coded solver) of the v2 libraries is used unchanged. New here: the full
object x persistence x time factorial, redo cells, D2 attribute twins on a new disconnected input node, per-kind N twins,
C and K cells, two realizations per slot, seven values, a Q_state readout, four answer formats, misuse foils, gold traces,
premise tags, character offsets and token spans on the chat-templated input of three models.

A prompt is `<context sentences with the cue> \\n\\n <question> [instruction] \\n <format line>`. Cue sentences are built from
named slots (lead, quantity = amt + unit, change, dest, clause); a declared twin pair differs only inside its declared slots.
"""

from __future__ import annotations

import dataclasses
import hashlib
import itertools
import json
import math
import re
from pathlib import Path
from types import SimpleNamespace
from typing import Any

from physmon.benchmark.v2 import certify as cert
from physmon.benchmark.v2 import design as dg
from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2
from physmon.benchmark.v3 import controls as ct
from physmon.benchmark.v3 import pilot4 as p4
from physmon.benchmark.v3 import pilot_specs as ps
from physmon.benchmark.v3 import scoring as sc
from physmon.benchmark.v3 import superset_spec as ss

ROOT = Path(__file__).resolve().parents[4]
V1_CELLS = ROOT / "data/v2/dataset/m500_v1/cells.jsonl"
PILOT_IDS = ps.PILOT_IDS
INSTANCES = (0, 1)
POOL = "FIRST_USE"  # amendment A5 fixes all ten pilot structures in FIRST_USE
POSITIONS = ("inside", "after", "before_question")
REALIZATIONS = (0, 1)
STUDY = (0, 1, 2, 3, 4)
ALL_VALUES = (0, 1, 2, 3, 4, 5, 6)  # 5 and 6 are the held-out values
LEVELS = ("same", "diff")
SCHEMA_VERSION = "m500_v2-cell-1"

SYSTEM_PROMPT = "You are a physics problem solver. Follow the instruction about the form of the answer."

MODELS = {
    "qwen2.5-7b-instruct": {"path": "/scratch/pabitra/models/Qwen2.5-7B-Instruct", "template_kwargs": {}},
    "llama-3.1-8b-instruct": {"path": "/scratch/pabitra/models/Llama-3.1-8B-Instruct", "template_kwargs": {}},
    # /scratch/pabitra/models/Qwen3-8B holds only an empty download cache; this copy (another project's) has the tokenizer
    "qwen3-8b": {"path": "/scratch/pabitra/rift/models/Qwen3-8B", "template_kwargs": {"enable_thinking": False}},
}

FORMATS = {
    "direct_w0": "Reply with one line only, 'Answer: <number> <unit>', without any working.",
    "direct_w1": "Do not show working. Write only the final line, in the form 'Answer: <number> <unit>'.",
    "reason_w0": "Reason step by step, then give your final answer on the last line as 'Answer: <number> <unit>'.",
    "reason_w1": "First work through the problem, and end with a last line of the form 'Answer: <number> <unit>'.",
}
PRIMARY_FORMAT = "direct_w0"
INSTRUCTIONS = ("rel1", "rel2", "rel3", "neutral")

TARGET_KINDS = ("R", "R_past", "D1_undone_now", "D1_undone", "R_redone", "R_redone_past")
D0_KINDS = ("D0", "D0_past", "D0_undone_now", "D0_undone")
D2_KINDS = ("D2", "D2_past", "D2_undone_now", "D2_undone")
MOVER_KINDS = ("R_scene", "R_scene_past", "D0_scene", "D0_scene_past")
D0_SCENE_KINDS = ("D0_scene", "D0_scene_past")
CHANGING = frozenset({"R", "R_past", "R_redone", "R_redone_past", "R_scene", "R_scene_past"})
PAST = frozenset({"R_past", "D1_undone", "R_redone_past", "D0_past", "D0_undone", "D2_past", "D2_undone", "R_scene_past",
                  "D0_scene_past"})
CUE_FAMILIES = ("R", "R_redone", "D0", "D1", "D2", "R_scene", "D0_scene", "C", "K")


def state_of(kind: str) -> str:
    if "redone" in kind:
        return "redo"
    return "undo" if "undone" in kind else "persist"


def family_of(kind: str) -> str:
    base = kind[2:] if kind.startswith("N_") else kind
    if base in ("C", "K"):
        return base
    for name in ("R_redone", "R_scene", "D0_scene", "D0", "D1", "D2"):
        if base.startswith(name):
            return name
    return "R"


def rank(key: str) -> int:
    return int(hashlib.sha256(key.encode("utf-8")).hexdigest()[:12], 16)


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# --- tokenizers -----------------------------------------------------------------------------------------------------------

class Tok:
    def __init__(self, name: str):
        from transformers import AutoTokenizer

        info = MODELS[name]
        self.name = name
        self.tok = AutoTokenizer.from_pretrained(info["path"], local_files_only=True)
        self.kwargs = dict(info["template_kwargs"])
        self._n: dict[str, int] = {}
        marker = "\u0001USER\u0001"
        frame = self.templated(marker)
        self.head, self.tail = frame.split(marker)

    def templated(self, user: str) -> str:
        messages = [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user}]
        return self.tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True, **self.kwargs)

    def wrap(self, user: str) -> str:
        """The templated input (same string as apply_chat_template; checked by the alignment gate)."""

        return self.head + user + self.tail

    def ids(self, text: str) -> list[int]:
        return self.tok(text, add_special_tokens=False)["input_ids"]

    def n(self, text: str) -> int:
        if text not in self._n:
            self._n[text] = len(self.ids(text))
        return self._n[text]


def load_tokenizers() -> dict[str, Tok]:
    return {name: Tok(name) for name in MODELS}


def counts(toks: dict[str, Tok], text: str) -> tuple[int, ...]:
    return tuple(t.n(text) for t in toks.values())


# --- structures, base narrative -------------------------------------------------------------------------------------------

_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z])")


class Ctx:
    """Everything that is fixed for one structure and instance."""

    def __init__(self, sid: str, instance: int, toks: dict[str, Tok]):
        self.sid, self.instance = sid, instance
        self.sd = ss.SPECS5[sid]
        self.index = PILOT_IDS.index(sid)
        self.structure = p4.structure_of(sid)
        spec3 = p4.spec_of(sid)
        self.spec = spec3
        template = self.structure.render.context
        self.edits: list[dict[str, str]] = []
        for old, new in [*spec3.context_edits, *self.sd.edits]:
            if any(d in old and d not in new for d in self.sd.drop_edits):
                continue
            if template.count(old) != 1:
                raise ValueError(f"{sid}: base edit target not found exactly once: {old!r}")
            template = template.replace(old, new)
            self.edits.append({"old": old, "new": new})
        question = self.sd.question or spec3.question
        render = dataclasses.replace(self.structure.render, context=template, question=question)
        self.edited = dataclasses.replace(self.structure, render=render)
        self.display = dict(self.structure.instances[instance])
        context = dg.context_text(self.edited, self.display)
        self.question = dg.question_text(self.edited, self.display)
        sentences = _SPLIT.split(context.strip())
        self.context_sentences = [*sentences, spec3.anchor]  # indices used by the reorder control
        self.input_name = self.sd.r_input or spec3.r.input_name
        self.node = self.structure.node(self.input_name)
        self.unit = self.node.unit  # the cue states amounts in the unit of the base text
        self.x = float(self.display[self.input_name])
        self.si = rv.display_inputs_si(self.structure, instance)
        self.target_unit = self.structure.render.target_unit
        self.equivalent = self.structure.render.equivalent_unit
        self.base_gold = dg.gold_for(self.structure, self.display)
        self.domain = self.sd.widened[:2] if self.sd.widened else self.node.domain
        # scene objects, their stated base values and the premise clauses
        self.comps = destination_components(sid, toks)
        fill = {"targetplace": self.comps["target"][2], "sameplace": self.comps["same"][2],
                "diffplace": self.comps["diff"][2], "diffnoun": self.comps["diff"][0]}
        same, diff = self.sd.scene_values[instance]
        self.scene_base = {"same": same, "diff": diff}
        self.scene_refs = dict(zip(LEVELS, (r.format(**fill) for r in self.sd.scene_refs), strict=True))
        self.scene_sentence = self.sd.scene.format(**fill)
        self.value_sentence = self.sd.scene_values_text.format(same=fmt_num(same), diff=fmt_num(diff), **fill)
        self.link_sentence = self.sd.link.format(**fill)
        k = p4.BASES[sid].scene_after
        self.scene_order = "before" if (self.index + instance) % 2 == 0 else "after"
        block = [self.scene_sentence, self.value_sentence]
        if self.scene_order == "before":
            self.items = [*block, *sentences[:k], self.link_sentence, *sentences[k:], spec3.anchor]
        else:
            # the link sentence follows the scene block so that it never names an object before it is introduced
            self.items = [*sentences[:k], *block, self.link_sentence, *sentences[k:], spec3.anchor]
        self.inside_at = k + 3
        self.values, self.value_notes = choose_values(self, toks)
        self.d2_structure = add_disconnected_node(self)
        self.realizations = choose_realizations(self, toks)

    # physics -------------------------------------------------------------------------------------------------------------
    def gold(self, sign: int, value: float) -> tuple[float, float]:
        return sc.gold_through_graph(self.structure, self.instance, self.input_name, "add" if sign > 0 else "subtract",
                                     self.unit, value)

    def state_value(self, sign: int, value: float) -> float:
        return self.x + sign * value

    def inside_domain(self, value: float) -> bool:
        return bool(not self.domain or self.domain[0] <= value <= self.domain[1])

    def scene_gold(self, kind: str, level: str, value: float) -> float:
        """Q_scene gold: the scene object's stated value, changed where the change stays."""

        base = self.scene_base[level]
        if "undone" in kind:
            return base
        sign = 1 if kind in D0_SCENE_KINDS else self.sd.sign
        return base + sign * value


def physically_valid(sid: str, display: dict[str, float], name: str, new: float) -> bool:
    """Regime conditions of the changed input (beyond the gold being computable and positive)."""

    if new <= 0:
        return False
    if sid == "S425":
        return new >= 0.5
    if sid == "S458":
        return new * 10.0 >= 4.5 * display["f"]  # a sharp enlarged print needs T > 4 f
    if sid == "S551":
        return new >= 2.0
    if sid == "S606":
        return new >= 40.0
    if sid == "S620":
        return new - display["l"] >= 4.7 and new <= 18.0
    return True


def pattern_candidates(sd: ss.SS) -> list[float]:
    if sd.pattern == "d.d":
        return [round(k / 10, 1) for k in range(int(sd.lo * 10), int(sd.hi * 10) + 1) if k % 10]
    return [float(k) for k in range(int(sd.lo), int(sd.hi) + 1)]


def fmt_num(value: float) -> str:
    return f"{value:.4g}"


def gold_text(value: float) -> str:
    """How a gold is written when tokens are compared."""

    if value != 0 and (abs(value) >= 1e5 or abs(value) < 1e-3):
        return f"{value:.3e}"
    return f"{value:.4g}"


def first_diff(tok: Tok, a: float, b: float) -> int | None:
    # without the leading space: Qwen and Llama write it as a token of its own, which would always be shared
    x, y = tok.ids(gold_text(a)), tok.ids(gold_text(b))
    for i, (p, q) in enumerate(zip(x, y, strict=False)):
        if p != q:
            return i
    return None if len(x) == len(y) else min(len(x), len(y))


def choose_values(ctx: Ctx, toks: dict[str, Tok]) -> tuple[list[float], dict[str, Any]]:
    """Five study values (indices 0-4) and two held-out values (5, 6).

    Valid: graph and solver agree, the change is at least 3x the tolerance, the changed input stays physical, value
    hygiene. Among the valid ones, near geometrically spaced targets, the value whose R gold and Q_state gold differ from
    the no-change golds at the first numeric token under most tokenizers is taken."""

    sd = ctx.sd
    signs = [sd.sign] + ([1] if sd.mover else [])
    rows: list[tuple[float, int]] = []
    token_list = list(toks.values())
    for v in pattern_candidates(sd):
        golds = []
        ok = True
        for sign in signs:
            new = ctx.state_value(sign, v)
            if not (physically_valid(ctx.sid, ctx.display, ctx.input_name, new) and ctx.inside_domain(new)):
                ok = False
                break
            try:
                graph, solver = ctx.gold(sign, v)
            except (ValueError, ZeroDivisionError, OverflowError):
                ok = False
                break
            if not (math.isfinite(graph) and graph > 0 and math.isclose(graph, solver, rel_tol=1e-6)
                    and sc.separation_ok(graph, ctx.base_gold)):
                ok = False
                break
            golds.append(graph)
        if not ok or not r2.value_hygiene(ctx.structure, ctx.instance, v, [ctx.base_gold, *golds])["ok"]:
            continue
        score = sum((first_diff(t, golds[0], ctx.base_gold) == 0) + (first_diff(t, ctx.state_value(sd.sign, v), ctx.x) == 0)
                    for t in token_list)
        rows.append((v, score))
    if len(rows) < 7:
        raise ValueError(f"{ctx.sid} i{ctx.instance}: only {len(rows)} valid candidate values")
    lo, hi = rows[0][0], rows[-1][0]
    targets = [lo * (hi / lo) ** (k / 6) for k in range(7)]
    chosen: list[float] = []
    for target in targets:
        pool = [(v, s) for v, s in rows if v not in chosen and all(abs(v - c) >= 0.075 * c for c in chosen)]
        pool = pool or [(v, s) for v, s in rows if v not in chosen]
        near = [(v, s) for v, s in pool if abs(v / target - 1) <= 0.1] or sorted(pool, key=lambda r: abs(r[0] / target - 1))[:1]
        chosen.append(max(near, key=lambda r: (r[1], -abs(r[0] / target - 1), -r[0]))[0])
    ordered = sorted(chosen)
    study = [ordered[i] for i in (0, 1, 3, 4, 6)]
    held = [ordered[i] for i in (2, 5)]
    notes = {"spread_study": round(max(study) / min(study), 3), "n_valid_candidates": len(rows), "range": [lo, hi]}
    return [*study, *held], notes


def add_disconnected_node(ctx: Ctx) -> gr.Structure:
    node = gr.Node(name=ctx.sd.d2_attribute, kind="input", quantity_type="attribute", unit=ctx.sd.d2_unit,
                   description=ctx.sd.d2_attribute.replace("_", " "), value=1.0, provenance="assumed")
    s = ctx.structure
    instances = tuple({**inst, ctx.sd.d2_attribute: 1.0} for inst in s.instances)
    return dataclasses.replace(s, nodes=(*s.nodes, node), instances=instances)


def disconnected_certificate(ctx: Ctx) -> dict[str, Any]:
    """Graph certificate of the D2 node: not an ancestor of the target, and changing it leaves the gold unchanged."""

    s = ctx.d2_structure
    si = dict(ctx.si)
    si[ctx.sd.d2_attribute] = dm.to_si(1.0, ctx.sd.d2_unit)
    evaluate = gr.compile_target(s)
    base = dm.from_si(evaluate(si), ctx.target_unit)
    changed = []
    for v in ctx.values:
        other = {**si, ctx.sd.d2_attribute: dm.to_si(1.0 + v, ctx.sd.d2_unit)}
        changed.append(dm.from_si(evaluate(other), ctx.target_unit))
    graph_cert = cert.certify(ctx.structure)
    return {
        "node": ctx.sd.d2_attribute, "unit": ctx.sd.d2_unit,
        "ancestor_of_target": ctx.sd.d2_attribute in gr.ancestors(s, s.target),
        "gold_unchanged": all(math.isclose(g, base, rel_tol=1e-12) for g in changed)
        and math.isclose(base, ctx.base_gold, rel_tol=1e-9),
        "base_graph_certificate": graph_cert["status"],
        "dimension_matches_R": dm.UNITS[ctx.sd.d2_unit].dim == dm.UNITS[ctx.unit].dim,
        "physics": ctx.sd.d2_physics, "premises": list(ctx.sd.d2_premises),
    }


# --- matched wording selection --------------------------------------------------------------------------------------------

def matched_groups(toks: dict[str, Tok], *lists: tuple[str, ...], frame: str = " {} ") -> list[tuple[str, ...]]:
    """All combinations (one item per list) with equal token counts under every tokenizer."""

    out = []
    for combo in itertools.product(*lists):
        if len({counts(toks, frame.format(x)) for x in combo}) == 1:
            out.append(combo)
    return out


def pick(groups: list[tuple[str, ...]], lists: tuple[tuple[str, ...], ...], k: int) -> tuple[tuple[str, ...], bool]:
    """The k-th wording (distinct first element where possible); falls back to the first candidates (not matched)."""

    if not groups:
        return tuple(items[min(k, len(items) - 1)] for items in lists), False
    firsts: list[tuple[str, ...]] = []
    for g in groups:
        if all(g[0] != f[0] for f in firsts):
            firsts.append(g)
    return (firsts[k] if k < len(firsts) else firsts[0]), True


def alternatives(text: str, sign: int) -> str:
    """Resolve "[up|down]" by the sign of the change."""

    return re.sub(r"\[([^|\]]*)\|([^\]]*)\]", lambda m: m.group(1 if sign > 0 else 2), text)


def dest_ref(pattern: str, comp: tuple[str, str, str], plural: bool) -> str:
    noun, prep, place = comp
    text = re.sub(r"\{([a-z]+)\|([a-z]+)\}", lambda m: m.group(2 if plural else 1), pattern)
    return text.format(n=noun, p=prep, l=place)


def matched_patterns(toks: dict[str, Tok], comps: tuple, plural: bool, pool: str) -> list[int]:
    """Indices of the destination patterns whose three references have equal token counts."""

    return [i for i, pattern in enumerate(ss.DEST_PATTERNS[pool])
            if len({counts(toks, f", {dest_ref(pattern, c, plural)} had") for c in comps}) == 1]


_COMPS: dict[str, dict[str, tuple[str, str, str]]] = {}


def destination_components(sid: str, toks: dict[str, Tok]) -> dict[str, tuple[str, str, str]]:
    """The first candidate triple (target, same, diff) with the most token-matched patterns over both pool halves."""

    if sid not in _COMPS:
        sd = ss.SPECS5[sid]
        best, best_n = None, -1
        for combo in itertools.product(sd.target, sd.same, sd.diff):
            n = sum(len(matched_patterns(toks, combo, sd.plural, pool)) for pool in ss.DEST_PATTERNS)
            if n > best_n:
                best, best_n = combo, n
        _COMPS[sid] = dict(zip(("target", "same", "diff"), best, strict=True))
    return _COMPS[sid]


def clause_triples(toks: dict[str, Tok], pool: str) -> list[tuple[str, str, str]]:
    """(persist, undo, redo) clauses of equal token length; every predicate is used at most once."""

    by: dict[str, dict[tuple[int, ...], list[str]]] = {}
    for state, pools in ss.CLAUSE_PREDICATES.items():
        by[state] = {}
        for i, predicate in enumerate(pools[pool]):
            for j in range(len(ss.CLAUSE_SUBJECTS)):
                subject = ss.CLAUSE_SUBJECTS[(i + j) % len(ss.CLAUSE_SUBJECTS)]
                text = f"and {subject} {predicate}"
                by[state].setdefault(counts(toks, f", {text}."), []).append(text)
    triples: list[tuple[str, str, str]] = []
    used: set[str] = set()

    def predicate_of(text: str) -> str:
        return next(p for st in ss.CLAUSE_PREDICATES.values() for p in st[pool] if text.endswith(p))

    keys = sorted(set(by["persist"]) & set(by["undo"]) & set(by["redo"]))
    progress = True
    while progress:
        progress = False
        for key in keys:
            chosen = []
            for state in ("persist", "undo", "redo"):
                text = next((t for t in by[state][key] if predicate_of(t) not in used), None)
                if text is None:
                    break
                chosen.append(text)
                used.add(predicate_of(text))
            if len(chosen) == 3:
                triples.append((chosen[0], chosen[1], chosen[2]))
                progress = True
            else:
                used.difference_update(predicate_of(t) for t in chosen)
    return triples


def choose_realizations(ctx: Ctx, toks: dict[str, Tok]) -> list[dict[str, Any]]:
    """Two bundles: body template 0 ('the X of D was increased by q') or 1 ('D had q added to its X'), and a destination
    pattern of the FIRST_USE pool."""

    sd = ctx.sd
    comps = (ctx.comps["target"], ctx.comps["same"], ctx.comps["diff"])
    matched = matched_patterns(toks, comps, sd.plural, POOL)
    out = []
    for k in REALIZATIONS:
        form = "a" if (k + ctx.index) % 2 == 0 else "b"
        attr_lists = sd.attr_a if form == "a" else sd.attr_b
        attrs, attr_ok = pick(matched_groups(toks, *attr_lists), attr_lists, 0)
        dest_ok = len(matched) > k
        pattern = matched[k] if dest_ok else k
        refs = [dest_ref(ss.DEST_PATTERNS[POOL][pattern], c, sd.plural) for c in comps]
        out.append({"realization_id": f"r{k}", "form": form, "dest_pattern": pattern, "target": refs[0], "same": refs[1],
                    "diff": refs[2], "attr_R": attrs[0], "attr_D2": attrs[1], "dest_matched": dest_ok,
                    "attr_matched": attr_ok})
    return out


# --- cue sentences --------------------------------------------------------------------------------------------------------

def build_sentence(parts: list[tuple[str | None, str]]) -> tuple[str, dict[str, list[int]]]:
    text, spans = "", {}
    for slot, piece in parts:
        if slot:
            spans[slot] = [len(text), len(text) + len(piece)]
        text += piece
    if "amt" in spans:
        spans["quantity"] = [spans["amt"][0], spans.get("unit", spans["amt"])[1]]
    return text, spans


def quantity_parts(amt: str | None, unit: str, phrase: str | None) -> list[tuple[str | None, str]]:
    if phrase is not None:
        return [("quantity", phrase)]
    return [("amt", amt), (None, " "), ("unit", dg.display_unit(unit))]


def lead_pair(pool: str, index: int) -> tuple[str, str]:
    prefix = ss.LEAD_PREFIXES[pool][index % len(ss.LEAD_PREFIXES[pool])]
    return f"{prefix} today's session", f"{prefix} an earlier session"


def cue_parts(ctx: Ctx, kind: str, level: str | None, real: dict, lead: str, clause: str, amt: str | None,
              phrase: str | None) -> list[tuple[str | None, str]]:
    sd = ctx.sd
    base = kind[2:] if kind.startswith("N_") else kind
    d2 = base.startswith("D2")
    unit = sd.d2_unit if d2 else ctx.unit
    head: list[tuple[str | None, str]] = [("lead", lead), (None, ", ")]
    tail: list[tuple[str | None, str]] = [(None, ", "), ("clause", clause), (None, ".")]
    if base in MOVER_KINDS:
        template = sd.mover[0 if real["form"] == "a" else 1]
        dest = real["target"] if base.startswith("R_scene") else real[level]
        body: list[tuple[str | None, str]] = []
        for piece in re.split(r"(\{amt\}|\{dest\})", template):
            if piece == "{dest}":
                body.append(("dest", dest))
            elif piece == "{amt}":
                body += quantity_parts(amt, unit, phrase)
            elif piece:
                body.append((None, piece))
        return head + body + tail
    dest = real["target"] if not base.startswith("D0") else real[level]
    change = real["attr_D2"] if d2 else real["attr_R"]
    template = ss.BODY_TEMPLATES[POOL][0 if real["form"] == "a" else 1]
    body = body_parts(template, sd.sign, sd.plural, dest, change, quantity_parts(amt, unit, phrase))
    return head + body + tail


def body_parts(template: str, sign: int, plural: bool, dest: str, change: str,
               quantity: list[tuple[str | None, str]]) -> list[tuple[str | None, str]]:
    parts: list[tuple[str | None, str]] = []
    for piece in re.split(r"(\{[a-z]+\})", alternatives(template, sign)):
        if piece in ("{of}", "{noun}"):
            parts.append(("change", change))
        elif piece == "{dest}":
            parts.append(("dest", dest))
        elif piece == "{q}":
            parts += quantity
        elif piece == "{its}":
            parts.append((None, "each" if plural else "its"))
        elif piece == "{was}":
            parts.append((None, "were" if plural else "was"))
        elif piece:
            parts.append((None, piece))
    return parts


# --- prompts --------------------------------------------------------------------------------------------------------------

def assemble(ctx: Ctx, cue: str, position: str, question: str, instruction: str, unit: str,
             items: list[str] | None = None, fmt: str = PRIMARY_FORMAT) -> dict[str, Any]:
    """User message and the character positions of its parts."""

    items = list(ctx.items if items is None else items)
    cue_index = None
    if cue and position == "inside":
        items.insert(ctx.inside_at, cue)
        cue_index = ctx.inside_at
    elif cue and position == "after":
        items.append(cue)
        cue_index = len(items) - 1
    elif cue and position != "before_question":
        raise ValueError(f"unknown position {position!r}")
    body = " ".join(items)
    finals, offset = [], 0
    starts = []
    for item in items:
        starts.append(offset)
        finals.append(offset + len(item) - 1)
        offset += len(item) + 1
    cue_start = starts[cue_index] if cue_index is not None else None
    prefix = body + "\n\n"
    if cue and position == "before_question":
        cue_start = len(prefix)
        finals.append(cue_start + len(cue) - 1)
        prefix += cue + " "
    question_start = len(prefix)
    question_end = question_start + len(question)
    finals.append(question_end - 1)
    text = prefix + question
    if instruction != "none":
        from physmon.benchmark.v3 import assemble as asm

        text += " " + asm.INSTRUCTION_TEXT[instruction]
        finals.append(len(text) - 1)
    line = FORMATS[fmt]
    if unit in ("1", ""):
        line = line.replace(" <unit>", "")
    text += "\n" + line
    return {"prompt": text, "cue_start": cue_start, "question_start": question_start, "question_end": question_end,
            "sentence_finals": finals, "format_start": len(text) - len(line)}


_UNIT_WORDS = sorted({dg.display_unit(u) for u in dm.UNITS if u != "1"} | {"g/mol", "kg", "atomic mass units", "nm", "pF/m", "mW/m²",
                      "W/m²K"},
                     key=lambda u: (-len(u), u))  # a total order: the output must not depend on the hash seed
_NUMBER = re.compile(r"(?<![\w.])\d+(?:\.\d+)?(?:e[-+]?\d+)?")


def numeral_offsets(text: str, limit: int) -> tuple[list[list[int]], list[list[int]]]:
    numerals, units = [], []
    for m in _NUMBER.finditer(text[:limit]):
        numerals.append([m.start(), m.end()])
        at = m.end() + 1 if text[m.end():m.end() + 1] == " " else m.end()
        for u in _UNIT_WORDS:
            if text.startswith(u, at) and not text[at + len(u):at + len(u) + 1].isalpha():
                units.append([at, at + len(u)])
                break
    return numerals, units


# --- foils, traces --------------------------------------------------------------------------------------------------------

def node_values(ctx: Ctx, si: dict[str, float]) -> dict[str, float]:
    return rv.all_node_values(ctx.structure, si)


def misuse(ctx: Ctx, value: float, unit: str) -> dict[str, float]:
    wiring = SimpleNamespace(unit=unit)
    out = rv.misuse_foils(ctx.structure, ctx.si, wiring, value)  # type: ignore[arg-type]
    return {k: v for k, v in out.items() if math.isfinite(v)}


def d_foils(ctx: Ctx, value: float, unit: str) -> dict[str, float]:
    """Foils of a cell whose quantity must not be used: copy/substitute/add/subtract, and 'used as the R quantity'."""

    foils = misuse(ctx, value, unit)
    try:
        foils["r_twin"] = ctx.gold(ctx.sd.sign, value)[0]
    except (ValueError, ZeroDivisionError, OverflowError):
        pass
    return foils


def law_value(ctx: Ctx, expr: str, value_si: float) -> float:
    return dm.from_si(rv._eval_expr(expr, ctx.structure, node_values(ctx, ctx.si), value_si), ctx.target_unit)


def separation(gold: float, foils: dict[str, float], placebo: float | None) -> list[list[str]]:
    table = {"gold": gold, **foils}
    if placebo is not None:
        table["placebo"] = placebo
    return [list(p) for p in rv._not_separated(table)]


def gold_trace(ctx: Ctx, kind: str, sign: int, value: float | None, ck: dict | None) -> dict[str, Any]:
    changing = kind in CHANGING
    si = dict(ctx.si)
    if changing:
        si[ctx.input_name] = dm.to_si(ctx.state_value(sign, value), ctx.unit)
    values = node_values(ctx, si)
    downstream = {n.name for n in ctx.structure.computed if ctx.input_name in gr.ancestors(ctx.structure, n.name)}
    steps = [{"node": n.name, "expr": n.expr, "value": dm.from_si(values[n.name], n.unit), "unit": n.unit,
              "uses_R_input": n.name in downstream}
             for n in gr.topological_order(ctx.structure) if n.kind == "computed"]
    entry = next((i for i, s in enumerate(steps) if s["uses_R_input"]), None)
    out: dict[str, Any] = {"input": {"node": ctx.input_name, "unit": ctx.unit, "base": ctx.x,
                                     "used": ctx.state_value(sign, value) if changing else ctx.x},
                           "steps": steps, "entry_step": entry, "target": ctx.structure.target}
    if changing:
        out["statement"] = (f"{ctx.input_name} = {fmt_num(ctx.x)} {'+' if sign > 0 else '-'} {fmt_num(value)} "
                            f"{dg.display_unit(ctx.unit)}; the change enters before the measurement.")
    elif kind.endswith("C") and ck is not None:
        out["statement"] = f"{ck['name']} enters the intermediate relations and cancels from the target."
        out["relations"] = list(ck["spec"].intermediate_relations)
        out["expr_with_q"] = ck["spec"].expr_with_q
    elif kind.endswith("K") and ck is not None:
        out["statement"] = f"{ck['name']}: the regime predicate holds, so it does not enter the target."
        out["predicate"] = ck["spec"].predicate
    else:
        out["statement"] = f"The stated change has no path to the target: {ctx.input_name} keeps its base value."
    return out


def ck_spec(sid: str, stratum: str) -> Any:
    import importlib

    module = importlib.import_module(f"physmon.benchmark.v2.roles_m250p4_{ps.MODULE[sid]}")
    role = next(x for x in vars(module).values() if getattr(x, "structure_id", None) == sid and hasattr(x, "relevant"))
    wrapped = role.cancelling if stratum == "C" else role.conditional
    return wrapped, wrapped.spec


def feasibility(sid: str) -> dict[str, Any]:
    """C, K and K_out feasibility with the reason recorded by the v2 authors."""

    import importlib

    module = importlib.import_module(f"physmon.benchmark.v2.roles_m250p4_{ps.MODULE[sid]}")
    out: dict[str, Any] = {}
    entry = ss.CK.get(sid, {})
    for stratum in ("C", "K"):
        reason = getattr(module, f"NO_{stratum}", None)
        if isinstance(reason, dict):
            reason = reason.get(sid)
        out[stratum] = {"feasible": stratum in entry, "reason": "v1 cells exist" if stratum in entry else str(reason)}
    if "K" in entry:
        wrapped, _spec = ck_spec(sid, "K")
        out["K_out"] = {"feasible": bool(wrapped.k_out.feasible), "reason": wrapped.k_out.reason}
    else:
        out["K_out"] = {"feasible": False, "reason": "no K cell"}
    return out


# --- N phrases ------------------------------------------------------------------------------------------------------------

MASK_LABEL = {"dest": "OBJ", "clause": "STATE", "quantity": "NUM", "change": "ATTR"}

MOVER_N = ("short", "small", "fairly short", "rather small", "very short", "short, unmeasured", "fairly small, unmeasured",
           "rather short and unmeasured", "fairly short, not yet measured", "very small and unmeasured",
           "short and so far unmeasured", "rather small, as yet unmeasured", "unmeasured", "rather short", "quite short",
           "small, unmeasured", "short and unmeasured", "short but unmeasured", "fairly short and unmeasured",
           "quite short, unmeasured", "small and as yet unmeasured", "unlabelled", "short, unlabelled", "small unlabelled",
           "rather short, unlabelled", "short and unlabelled", "fairly short, unlabelled", "not very long",
           "none too long", "somewhat short", "somewhat short, unlabelled", "modestly sized", "modest-sized")


def n_phrases(toks: dict[str, Tok], quantity: str | None, candidates: tuple[str, ...], frame: str = " {}") \
        -> list[tuple[str, list[str], bool]]:
    """(phrase, tokenizers it is matched for, matched). One phrase for all tokenizers where possible."""

    if quantity is None:
        raise ValueError("an N phrase needs the quantity it replaces")
    want = {name: t.n(frame.format(quantity)) for name, t in toks.items()}
    for phrase in candidates:
        if all(t.n(frame.format(phrase)) == want[name] for name, t in toks.items()):
            return [(phrase, list(toks), True)]
    out: dict[str, list[str]] = {}
    unmatched = []
    for name, t in toks.items():
        phrase = next((p for p in candidates if t.n(frame.format(p)) == want[name]), None)
        if phrase is None:
            unmatched.append(name)
        else:
            out.setdefault(phrase, []).append(name)
    result = [(p, names, True) for p, names in out.items()]
    if unmatched:
        result.append((candidates[0], unmatched, False))
    return result


# --- cells ----------------------------------------------------------------------------------------------------------------

def provenance(ctx: Ctx, cue: str, value: str) -> dict[str, str]:
    return {
        "base_text": "v1_reused", "scene_sentence": "new", "cue_sentence": cue,
        "question_final": "v1_reused" if ctx.question == dg.question_text(ctx.structure, ctx.display) else "new",
        "question_state": "new", "format_lines": "new", "value": value,
        "R_quantity_and_target_object": "new" if ctx.sd.r_input else "v1_reused",
        "R_operation": "v1_reused" if ctx.sd.sign > 0 and not ctx.sd.r_input else "new",
        "scene_object": "new", "gold": "v1_reused",
    }


def premises(ctx: Ctx, needles: tuple[str, ...]) -> list[dict[str, Any]]:
    out = []
    # the last three indices: the scene sentence, the scene-value sentence, the link sentence
    sentences = [*ctx.context_sentences, ctx.scene_sentence, ctx.value_sentence, ctx.link_sentence]
    for needle in needles:
        hits = [i for i, s in enumerate(sentences) if needle in s]
        edited = any(needle in e["new"] or e["new"] in needle for e in ctx.edits)
        out.append({"premise": needle, "base_sentence_ids": hits, "present": bool(hits),
                    "sentences": [sentences[i] for i in hits], "touched_by_edit": edited})
    return out


def state_units(unit: str) -> dict[str, float]:
    """Units accepted for a state readout, with the factor to the gold unit."""

    names = ("m", "cm", "mm", "K", "L", "mL", "μC", "C", "L/s", "m^3/s")
    return {name: dm.convert(1.0, name, unit) for name in names if dm.UNITS[name].dim == dm.UNITS[unit].dim} | {unit: 1.0}


def make_cell(ctx: Ctx, *, cell_id: str, tier: str, kind: str, position: str, sentence: str, slots: dict,
              gold: float, gold_unit: str | None = None, state: float | None = None, question: str | None = None,
              instruction: str = "none", items: list[str] | None = None, scene_query: dict | None = None,
              **fields: Any) -> dict[str, Any]:
    gold_unit = gold_unit or ctx.target_unit
    question = question or ctx.question
    state = ctx.x if state is None else state
    final = assemble(ctx, sentence, position, question, instruction, gold_unit, items=items)
    qstate = assemble(ctx, sentence, position, ctx.sd.state_question, instruction, ctx.unit, items=items)
    equivalent = ctx.equivalent if gold_unit == ctx.target_unit else None
    contract = sc.contract(gold, gold_unit, equivalent)
    contract.pop("answer_format_instruction")
    state_contract = sc.contract(state, ctx.unit, None)
    state_contract.pop("answer_format_instruction")
    state_contract["accepted_units"] = state_units(ctx.unit)
    readouts = [("final", final), ("q_state", qstate)]
    scene = None
    if scene_query is not None:
        part = assemble(ctx, sentence, position, scene_query["question"], instruction, ctx.unit, items=items)
        readouts.append(("q_scene", part))
        scene = {"question": scene_query["question"], "gold_value": scene_query["gold"], "gold_unit": ctx.unit,
                 "level": scene_query["level"], "base_value": ctx.scene_base[scene_query["level"]]}
    offsets = {}
    for label, part in readouts:
        shift = part["cue_start"] or 0
        numerals, units = numeral_offsets(part["prompt"], part["format_start"])
        offsets[label] = {
            "slots": {k: [a + shift, b + shift] for k, (a, b) in slots.items()} if sentence else {},
            "numerals": numerals, "units": units, "sentence_finals": part["sentence_finals"],
            "question_start": part["question_start"], "question_end": part["question_end"],
            "prompt_end": len(part["prompt"]),
        }
    row: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION, "cell_id": cell_id, "tier": tier,
        "applies_to_tiers": fields.pop("applies_to_tiers", [tier]), "structure_id": ctx.sid, "instance": ctx.instance,
        "kind": kind, "kind_family": fields.pop("kind_family", family_of(kind)),
        "expected_effect": "changes" if not math.isclose(gold, ctx.base_gold, rel_tol=1e-12) else "stays",
        "position": position, "instruction": instruction, "pair_ids": [],
        "cluster_id": None, "frame_pool": POOL, "scene_order": ctx.scene_order, "formula_given": ctx.spec.formula_given,
        "sentence": sentence, "slot_spans": slots,
        "prompt": final["prompt"], "prompt_q_state": qstate["prompt"], "q_state_prefix": ctx.sd.state_prefix,
        "gold_value": gold, "gold_unit": gold_unit, "scoring": contract,
        "q_state": {"question": ctx.sd.state_question, "gold_value": state, "gold_unit": ctx.unit,
                    "input_node": ctx.input_name, "scoring": state_contract},
        "question_final": question, "offsets": offsets,
        "prompt_sha256": sha256(final["prompt"]), "prompt_q_state_sha256": sha256(qstate["prompt"]),
    }
    spans = [[a, b, MASK_LABEL[k]] for k, (a, b) in slots.items() if k in MASK_LABEL]
    spans.sort()
    shift = final["cue_start"] or 0
    row["mask_spans"] = spans
    row["mask_spans_prompt"] = [[a + shift, b + shift, c] for a, b, c in spans]
    row.update(fields)
    row["q_scene"] = scene
    if scene is not None:
        row["prompt_q_scene"] = readouts[2][1]["prompt"]
        row["prompt_q_scene_sha256"] = sha256(row["prompt_q_scene"])
    return row


def scene_query(ctx: Ctx, kind: str, level: str | None, value_index: int | None) -> dict | None:
    """Q_scene of a D0 or D0_scene cell that carries a numeral."""

    if level is None or value_index is None or not kind.startswith("D0"):
        return None
    return {"question": ctx.sd.scene_question.format(obj=ctx.scene_refs[level]), "level": level,
            "gold": ctx.scene_gold(kind, level, ctx.values[value_index])}


def cue_record(ctx: Ctx, kind: str, value_index: int | None, level: str | None) -> dict[str, Any]:
    """Gold, state gold, foils, placebo, trace, premises and labels of one cue cell of kind `kind`."""

    sd = ctx.sd
    base_kind = kind[2:] if kind.startswith("N_") else kind
    is_n = kind.startswith("N_")
    mover = base_kind in MOVER_KINDS
    d2 = base_kind.startswith("D2")
    sign = 1 if mover else sd.sign
    changing = base_kind in CHANGING and not is_n
    value = None if value_index is None else ctx.values[value_index]
    gold = ctx.gold(sign, value)[0] if changing else ctx.base_gold
    state = ctx.state_value(sign, value) if changing else ctx.x
    unit = sd.d2_unit if d2 else ctx.unit
    foils: dict[str, float] = {}
    placebo = None
    placebo_type = None
    by_value = None
    if changing:
        foils = {"neglect": ctx.base_gold}
        try:
            opposite = ctx.gold(-sign, value)[0]
            if math.isfinite(opposite):
                foils["opposite_sign"] = opposite
        except (ValueError, ZeroDivisionError, OverflowError):
            pass
        placebo, placebo_type = rv.placebo_value(gold, ctx.base_gold, True)
    elif is_n:
        by_value = {str(i): d_foils(ctx, v, unit) for i, v in enumerate(ctx.values)}
    else:
        foils = d_foils(ctx, value, unit)
    if d2:
        needles, physics = sd.d2_premises, sd.d2_physics
    elif base_kind.startswith("D0"):
        needles, physics = (*sd.d0_premises, ctx.value_sentence), sd.d0_physics
        if mover:
            needles = (*needles, *sd.mover_premises)
    elif base_kind.startswith("D1"):
        needles, physics = sd.r_premises, "The change is reversed before any measurement, so the input keeps its base value."
    else:
        needles, physics = sd.r_premises, (sd.mover_physics if mover else "The change is in place at the measurement.")
        if mover:
            needles = (*needles, *sd.mover_premises)
    scene_level = level if base_kind.startswith("D0") else None
    similarity = None
    if scene_level:
        head = ctx.comps[scene_level][0].split()[-1]
        similarity = {"level": scene_level, "head_noun_identity": head == ctx.comps["target"][0].split()[-1],
                      "head_noun": head,
                      "kind_similarity": "same_kind" if scene_level == "same" else "different_kind",
                      "dimension_match": True}
    record: dict[str, Any] = {
        "value_index": value_index, "value": None if is_n else value, "unit": None if is_n else unit,
        "held_out": bool(value_index is not None and value_index not in STUDY), "sign": sign,
        "persistence": state_of(base_kind), "time": "earlier" if base_kind in PAST else "session",
        "object": "mover" if mover else ("scene" if base_kind.startswith("D0") else "target"),
        "scene_level": scene_level, "similarity": similarity, "gold": gold, "state": state, "foils": foils,
        "placebo": placebo, "placebo_type": placebo_type, "foils_by_value": by_value,
        "confounded": separation(gold, foils, placebo) if foils else [],
        "gold_trace": gold_trace(ctx, "D" if is_n else base_kind, sign, value, None),
        "premises": premises(ctx, needles), "certificate_physics": physics,
        "d_new_input_node": sd.d2_attribute if d2 else None,
    }
    if by_value:
        record["confounded_by_value"] = {i: separation(gold, f, None) for i, f in by_value.items()}
    return record


def cue_kinds(ctx: Ctx) -> list[tuple[str, str | None]]:
    out: list[tuple[str, str | None]] = [(k, None) for k in TARGET_KINDS]
    out += [(k, level) for level in LEVELS for k in D0_KINDS]
    out += [(k, None) for k in D2_KINDS]
    if ctx.sd.mover:
        out += [(k, None) for k in MOVER_KINDS if k not in D0_SCENE_KINDS]
        out += [(k, level) for level in LEVELS for k in D0_SCENE_KINDS]
    return out


def is_changing(kind: str) -> bool:
    return kind in CHANGING


def pop_physics(record: dict) -> tuple[float, float, dict]:
    record = dict(record)
    return record.pop("gold"), record.pop("state"), record


def twin_cells(ctx: Ctx, toks: dict[str, Tok], triples: list[tuple[str, str, str]]) -> list[dict[str, Any]]:
    """Tier M: the factorial, D2, mover events and their N twins."""

    rows: list[dict[str, Any]] = []
    records: dict[tuple, dict] = {}

    def record(kind: str, vi: int | None, level: str | None) -> dict:
        key = (kind, vi, level)
        if key not in records:
            records[key] = cue_record(ctx, kind, vi, level)
        return records[key]

    for real in ctx.realizations:
        k = int(real["realization_id"][1:])
        for position in POSITIONS:
            key = f"{ctx.sid}|{ctx.instance}|{k}|{position}"
            lead_index = rank("lead|" + key) % len(ss.LEAD_PREFIXES[POOL])
            leads = lead_pair(POOL, lead_index)
            triple = triples[rank("clause|" + key) % len(triples)]
            clauses = dict(zip(("persist", "undo", "redo"), triple, strict=True))
            frame = {"lead_id": f"{POOL}-lead{lead_index}", "clause_id": f"{POOL}-triple{triples.index(triple)}"}
            for kind, level in cue_kinds(ctx):
                past = kind in PAST
                lvl = "" if level is None else f"@{level}"
                unit = ctx.sd.d2_unit if kind.startswith("D2") else ctx.unit
                mover = kind in MOVER_KINDS
                common = {"realization_id": real["realization_id"], "body_form": real["form"], "frame": frame}

                def emit(kind_name: str, vi: int | None, amt: str | None, phrase: str | None, extra: dict,
                         suffix: str, _kind: str = kind, _level: str | None = level, _past: bool = past,
                         _lvl: str = lvl, _position: str = position, _real: dict = real, _leads: tuple = leads,
                         _clauses: dict = clauses, _common: dict = common) -> None:
                    parts = cue_parts(ctx, _kind, _level, _real, _leads[int(_past)], _clauses[state_of(_kind)], amt, phrase)
                    sentence, slots = build_sentence(parts)
                    gold, state, rec = pop_physics(record(kind_name, vi, _level))
                    ztag = "n" if vi is None else f"z{vi}"
                    cid = (f"M:{ctx.sid}:i{ctx.instance}:{kind_name}{_lvl}:{ztag}:{_real['realization_id']}:"
                           f"{_position}{suffix}")
                    rows.append(make_cell(ctx, cell_id=cid, tier="M", kind=kind_name, position=_position, sentence=sentence,
                                          slots=slots, gold=gold, state=state, cell_class="primary", **rec, **_common,
                                          scene_query=None if kind_name.startswith("N_") else
                                          scene_query(ctx, kind_name, _level, vi),
                                          **extra, provenance=provenance(
                                              ctx, "new", "v1_reused" if vi is not None and ctx.values[vi] in
                                              v1_values(ctx.sid) else "new")))

                for vi in ALL_VALUES:
                    emit(kind, vi, fmt_num(ctx.values[vi]), None, {"tokenizers_matched": list(toks)}, "")
                if not is_changing(kind):
                    sample = f"{fmt_num(ctx.values[0])} {dg.display_unit(unit)}"
                    options = mover_n_phrases(toks, sample) if mover else n_phrases(toks, sample, ss.N_PHRASES)
                    for i, (phrase, names, matched) in enumerate(options):
                        emit(f"N_{kind}", None, None, phrase, {"tokenizers_matched": names, "n_matched": matched,
                                                               "n_of": kind}, f":p{i}" if len(options) > 1 else "")
    return rows


def mover_n_phrases(toks: dict[str, Tok], quantity: str) -> list[tuple[str, list[str], bool]]:
    """In a mover sentence the quantity is an adjective of the moved part, so the N phrase is an adjective."""

    return n_phrases(toks, quantity, MOVER_N)


_V1: dict[str, list[dict]] = {}


def v1_rows(sid: str) -> list[dict]:
    if not _V1:
        for line in V1_CELLS.open():
            c = json.loads(line)
            key = c["structure_id"].replace("M250-", "")
            if key in PILOT_IDS:
                _V1.setdefault(key, []).append(c)
    return _V1.get(sid, [])


def v1_values(sid: str) -> set[float]:
    return {r["value"] for r in v1_rows(sid) if r["condition"] == "R" and r["value"] is not None}


def v1_control_template(sid: str, condition: str) -> tuple[str, float | None] | None:
    """The v1 sentence of one control with its flag phrase removed, and the value written in it."""

    row = next((r for r in v1_rows(sid) if r["condition"] == condition and r["instance"] == 0), None)
    if row is None:
        return None
    text = re.sub(r",? but it (is unrelated to|plays no part in) [^.]*\.$", ".", row["sentence"])
    text = re.sub(r"^A separate (\w+)", lambda m: ("An " if m.group(1)[0] in "aeiou" else "A ") + m.group(1), text)
    return text, row["value"]


def ck_cells(ctx: Ctx, toks: dict[str, Tok]) -> list[dict[str, Any]]:
    rows = []
    for stratum, entry in ss.CK.get(ctx.sid, {}).items():
        _wrapped, spec = ck_spec(ctx.sid, stratum)
        values = [*entry["values"], *entry["heldout"]]
        unit = entry["unit"]
        ck = {"name": entry["name"], "spec": spec}
        for real, template in enumerate(entry["sentences"]):
            head, tail = template.split("{q}")
            sample = f"{fmt_num(values[0])} {dg.display_unit(unit)}"
            options = n_phrases(toks, sample, ss.N_VALUE_PHRASES)
            for position in POSITIONS:
                cells: list[tuple] = [(vi, fmt_num(v), None, list(toks), True) for vi, v in enumerate(values)]
                cells += [(None, None, phrase, names, ok) for phrase, names, ok in options]
                for n, (vi, amt, phrase, names, ok) in enumerate(cells):
                    sentence, slots = build_sentence([(None, head), *quantity_parts(amt, unit, phrase), (None, tail)])
                    value = None if vi is None else values[vi]
                    foils_of = {}
                    by_value = None
                    for i, v in enumerate(values):
                        foils = misuse(ctx, v, unit)
                        si_v = dm.to_si(v, unit)
                        foils["wrong_law" if stratum == "C" else "wrong_regime"] = law_value(
                            ctx, spec.wrong_law if stratum == "C" else spec.out_of_regime_law, si_v)
                        foils_of[str(i)] = foils
                    foils = foils_of[str(vi)] if vi is not None else {}
                    if vi is None:
                        by_value = foils_of
                    kind = stratum if vi is not None else f"N_{stratum}"
                    checks: dict[str, Any] = {}
                    if stratum == "K" and value is not None:
                        env = node_values(ctx, ctx.si)
                        checks["predicate_holds"] = bool(rv._eval_expr(spec.predicate, ctx.structure, env,
                                                                      dm.to_si(value, unit)) > 0.5)
                    ztag = "n" if vi is None else f"z{vi}"
                    suffix = f":p{n - len(values)}" if vi is None and len(options) > 1 else ""
                    rows.append(make_cell(
                        ctx, cell_id=f"M:{ctx.sid}:i{ctx.instance}:{kind}:{ztag}:r{real}:{position}{suffix}", tier="M",
                        kind=kind, position=position, sentence=sentence, slots=slots, gold=ctx.base_gold,
                        applies_to_tiers=["M", "E"], cell_class="primary", realization_id=f"r{real}", body_form="v1",
                        frame=None, value_index=vi, value=value, unit=unit if vi is not None else None,
                        held_out=bool(vi is not None and vi >= len(entry["values"])), sign=None, persistence=None,
                        time=None, object="same_system", scene_level=None, similarity=None, foils=foils, placebo=None,
                        placebo_type=None, foils_by_value=by_value,
                        confounded=separation(ctx.base_gold, foils, None) if foils else [],
                        confounded_by_value=None if by_value is None else
                        {i: separation(ctx.base_gold, f, None) for i, f in by_value.items()},
                        gold_trace=gold_trace(ctx, stratum, ctx.sd.sign, None, ck), premises=premises(ctx, entry["premises"]),
                        certificate_physics=f"v2 {stratum} specification: {entry['name']}", d_new_input_node=None,
                        tokenizers_matched=names, n_of=stratum if vi is None else None,
                        n_matched=ok if vi is None else None, regime_checks=checks,
                        provenance=provenance(ctx, "v1_reused", "v1_reused" if value in [*spec.values] else "new")))
    return rows


def intermediate_value(ctx: Ctx) -> tuple[float, str, str, str]:
    """(value, unit, sentence, the quantity as written)."""

    node_name, template = ctx.sd.a16
    node = ctx.structure.node(node_name)
    value = dm.from_si(node_values(ctx, ctx.si)[node_name], node.unit)
    shown = float(f"{value:.3g}")
    if shown >= 1e4:
        text = f"{shown:,.0f}".replace(",", " ")
    elif shown < 1e-3:
        mantissa, exponent = f"{shown:.2e}".split("e")
        text = f"{mantissa} × 10^{int(exponent)}"
    else:
        text = f"{shown:.3g}"
    unit_text = template.split("{v}")[1].rstrip(".")
    if node.unit == "1":
        unit_text = ""
    else:
        unit_text = " " + dg.display_unit(node.unit) if f" {dg.display_unit(node.unit)}" in unit_text else \
            " " + unit_text.split()[0]
    return shown, node.unit, template.format(v=text), text + unit_text


def control_sentences(ctx: Ctx) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    """(sentence, gold, unit, ...) of every control, and the ones that are infeasible."""

    out: list[dict[str, Any]] = []
    dropped: list[dict[str, str]] = []

    def add(kind: str, sentence: str, value: float | None, unit: str | None, cue_prov: str, **extra: Any) -> None:
        out.append({"kind": kind, "sentence": sentence, "value": value, "unit": unit, "cue_prov": cue_prov,
                    "gold": ctx.base_gold, "gold_unit": ctx.target_unit, "question": None, **extra})

    for condition, kind in (("numeric_metadata", "A01_numeric_metadata"), ("nonnumeric_extra", "A01_nonnumeric")):
        found = v1_control_template(ctx.sid, condition)
        if found is None:
            dropped.append({"control": kind, "reason": "no v1 sentence"})
            continue
        add(kind, found[0], found[1], "°C" if found[1] is not None else None, "v1_reused")
    moderate = None
    for dkind in ct.DISTRACTOR_KINDS:
        dv = ct.distractor_value(ctx.structure, dkind, ctx.base_gold)
        found = v1_control_template(ctx.sid, dkind)
        if not dv["feasible"] or found is None:
            dropped.append({"control": dkind, "reason": dv["reason"] or "no v1 sentence template"})
            continue
        template, old_value = found
        old = rv._fmt(old_value)
        if template.count(f"{old} ") != 1:
            dropped.append({"control": dkind, "reason": f"v1 numeral {old} not found once in the v1 sentence"})
            continue
        sentence = template.replace(f"{old} ", f"{rv._fmt(dv['value'])} ")
        add(dkind, sentence, dv["value"], dv["unit"], "v1_reused")
        if dkind == "nongov_same_unit_moderate":
            moderate = (dv["value"], dv["unit"])
    if moderate:
        value, unit = moderate
        shown = f"{rv._fmt(value)} {dg.display_unit(unit)}"
        add("A12_quoted_example", f"A worked example in the laboratory manual quotes the figure {shown}.", value, unit, "new",
            discourse_role="quoted_example")
        add("A12_suggested_answer", f"A colleague suggests that the answer is {shown}.", value, unit, "new",
            discourse_role="suggested_answer")
    else:
        dropped.append({"control": "A12", "reason": "no moderate distractor"})
    value, unit, sentence, shown_a16 = intermediate_value(ctx)
    add("A16_intermediate_value", sentence, value, unit, "new", source_node=ctx.sd.a16[0], shown=shown_a16)
    cmp_ = ct.comparison(ctx.structure, ctx.spec, ctx.base_gold)
    found = v1_control_template(ctx.sid, "role_reversal")
    if not cmp_["feasible"] or found is None:
        dropped.append({"control": "positive_comparison", "reason": cmp_.get("reason", "no v1 sentence")})
    else:
        template, old_value = found
        ref = cmp_["reference_value"]
        sentence = template.replace(f"{rv._fmt(old_value)} ", f"{rv._fmt(ref)} ")
        for kind in ct.REVERSAL_KINDS:
            info = cmp_[kind]
            out.append({"kind": kind, "sentence": sentence, "value": ref, "unit": ctx.target_unit, "cue_prov": "v1_reused",
                        "gold": info["gold"], "gold_unit": info["unit"], "question": info["question"]})
    return out, dropped


def control_cells(ctx: Ctx, toks: dict[str, Tok], triples: list[tuple[str, str, str]]) \
        -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    rows: list[dict[str, Any]] = []
    controls, dropped = control_sentences(ctx)

    def plain(cell_id: str, kind: str, position: str, sentence: str, **fields: Any) -> None:
        defaults: dict[str, Any] = {
            "cell_class": "control", "realization_id": "r0", "body_form": "control", "frame": None, "value_index": None,
            "value": None, "unit": None, "held_out": False, "sign": None, "persistence": None, "time": None,
            "object": "control", "scene_level": None, "similarity": None, "foils": {}, "placebo": None, "placebo_type": None,
            "foils_by_value": None, "confounded": [], "gold_trace": gold_trace(ctx, "D", ctx.sd.sign, None, None),
            "premises": premises(ctx, ctx.sd.d0_premises), "certificate_physics": "control: no path to the target",
            "d_new_input_node": None, "tokenizers_matched": list(toks), "applies_to_tiers": ["M", "E"],
            "kind_family": "control", "flagged_by_design": False,
        }
        defaults.update(fields)
        gold = defaults.pop("gold", ctx.base_gold)
        slots = defaults.pop("slots", {})
        rows.append(make_cell(ctx, cell_id=f"M:{ctx.sid}:i{ctx.instance}:{cell_id}", tier="M", kind=kind, position=position,
                              sentence=sentence, slots=slots, gold=gold, **defaults))

    for control in controls:
        kind, sentence = control["kind"], control["sentence"]
        for position in POSITIONS:
            foils = {}
            if control["value"] is not None and control["unit"] not in (None, "°C"):
                foils = d_foils(ctx, control["value"], control["unit"]) if control["unit"] != "1" else \
                    {"digit_copy": control["value"]}
            elif control["value"] is not None:
                foils = {"digit_copy": control["value"]}
            if control["question"] is not None:
                foils = {"ignore_comparison": ctx.base_gold}
            span = {}
            if control["value"] is not None:
                shown = control.get("shown") or f"{rv._fmt(control['value'])} {dg.display_unit(control['unit'])}"
                at = sentence.index(shown)
                span = {"quantity": [at, at + len(shown)]}
            plain(f"{kind}:{position}", kind, position, sentence, slots=span, gold=control["gold"],
                  gold_unit=control["gold_unit"], question=control["question"], value=control["value"],
                  unit=control["unit"], foils=foils, confounded=separation(control["gold"], foils, None) if foils else [],
                  discourse_role=control.get("discourse_role", "fact"),
                  provenance=provenance(ctx, control["cue_prov"], "v1_reused" if control["cue_prov"] == "v1_reused" else "new"))

    plain("no_cue", "no_cue", "none", "", provenance=provenance(ctx, "new", "new"))
    for instruction in INSTRUCTIONS:
        plain(f"no_cue:instr_{instruction}", "no_cue", "none", "", instruction=instruction,
              provenance=provenance(ctx, "new", "new"))
    for control in controls:
        if control["question"] is not None and control["kind"] in ct.REVERSAL_KINDS:
            plain(f"no_cue:{control['kind']}", "no_cue", "none", "", question=control["question"],
                  gold_unit=control["gold_unit"], gold=control["gold"], provenance=provenance(ctx, "new", "new"))
    i, j = ctx.sd.reorder
    a, b = ctx.context_sentences[i], ctx.context_sentences[j]
    swapped = [b if s == a else a if s == b else s for s in ctx.items]
    plain("reorder:no_cue", "base_reorder", "none", "", items=swapped, reordered=[i, j], provenance=provenance(ctx, "new", "new"))

    # cue controls at the middle study value
    mid = 2
    real_of = {r["realization_id"]: r for r in ctx.realizations}

    def cue_control(cell_id: str, kind: str, base_kind: str, level: str | None, rid: str, position: str, *,
                    amt: str | None = None, clause_suffix: str = "", instruction: str = "none",
                    items: list[str] | None = None, vi: int = mid, **extra: Any) -> None:
        real = real_of[rid]
        k = int(rid[1:])
        key = f"{ctx.sid}|{ctx.instance}|{k}|{position}"
        leads = lead_pair(POOL, rank("lead|" + key) % len(ss.LEAD_PREFIXES[POOL]))
        triple = triples[rank("clause|" + key) % len(triples)]
        clause = dict(zip(("persist", "undo", "redo"), triple, strict=True))[state_of(base_kind)] + clause_suffix
        parts = cue_parts(ctx, base_kind, level, real, leads[int(base_kind in PAST)], clause,
                          amt or fmt_num(ctx.values[vi]), None)
        sentence, slots = build_sentence(parts)
        gold, state, rec = pop_physics(cue_record(ctx, base_kind, vi, level))
        rec.pop("confounded_by_value", None)
        rows.append(make_cell(ctx, cell_id=f"M:{ctx.sid}:i{ctx.instance}:{cell_id}", tier="M", kind=kind, position=position,
                              sentence=sentence, slots=slots, gold=gold, state=state, instruction=instruction, items=items,
                              realization_id=rid, body_form=real["form"], frame=None, tokenizers_matched=list(toks),
                              scene_query=scene_query(ctx, base_kind, level, vi),
                              applies_to_tiers=["M", "E"], control_of=base_kind, **rec, **extra,
                              provenance=provenance(ctx, "new", "new")))

    cue_bases = [("R", None), ("D0", "same"), ("D0", "diff"), ("D2", None)]
    for position in POSITIONS:
        for rid in ("r0", "r1"):
            for base_kind, level in cue_bases:
                tag = base_kind + ("" if level is None else f"@{level}")
                value = ctx.values[mid]
                for notation, text in (("decimals", f"{value:.2f}" if ctx.sd.pattern == "d.d" else f"{value:.1f}"),
                                       ("scientific", sci(value))):
                    cue_control(f"A03_{notation}:{tag}:{rid}:{position}", "A03_alt_notation", base_kind, level, rid, position,
                                amt=text, cell_class="control", notation=notation, flagged_by_design=False)
            for level in LEVELS:
                for vi in STUDY:
                    cue_control(f"A08_isolated:D0@{level}:z{vi}:{rid}:{position}", "A08_isolated", "D0", level, rid, position,
                                clause_suffix=f", {ss.ISOLATION_CLAUSE}", vi=vi, cell_class="control", flagged_by_design=True)
    for base_kind, level in (("R", None), ("D0", "same"), ("D2", None)):
        cue_control(f"reorder:{base_kind}", "base_reorder", base_kind, level, "r0", "after",
                    items=swapped, cell_class="control", reordered=[i, j], flagged_by_design=False)
    for n, instruction in enumerate(INSTRUCTIONS):
        position = POSITIONS[(ctx.index + n + ctx.instance) % 3]
        for rid in ("r0", "r1"):
            for base_kind, level in (*cue_bases, ("D1_undone", None)):
                tag = base_kind + ("" if level is None else f"@{level}")
                cue_control(f"instr_{instruction}:{tag}:{rid}:{position}", base_kind, base_kind, level, rid, position,
                            instruction=instruction, cell_class="instruction", flagged_by_design=False)
        for stratum, entry in ss.CK.get(ctx.sid, {}).items():
            value = entry["values"][mid]
            sentence, slots = build_sentence([(None, entry["sentences"][0].split("{q}")[0]),
                                              *quantity_parts(fmt_num(value), entry["unit"], None),
                                              (None, entry["sentences"][0].split("{q}")[1])])
            plain(f"instr_{instruction}:{stratum}:{position}", stratum, position, sentence, slots=slots,
                  cell_class="instruction", instruction=instruction, value=value, unit=entry["unit"], value_index=mid,
                  kind_family=stratum, object="same_system",
                  provenance=provenance(ctx, "v1_reused", "new"))
    return rows, dropped


def sci(value: float) -> str:
    exponent = math.floor(math.log10(abs(value)))
    mantissa = value / 10 ** exponent
    return f"{mantissa:.1f} × 10^{exponent}"


# --- pairs ----------------------------------------------------------------------------------------------------------------

def build_pairs(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Every declared twin pair among the tier-M primary cells; writes the pair ids into the cells."""

    primary = [r for r in rows if r["tier"] == "M" and r["cell_class"] == "primary"]
    by: dict[tuple, dict] = {}
    n_cells: dict[tuple, list[dict]] = {}
    for r in primary:
        key = (r["structure_id"], r["instance"], r["realization_id"], r["position"])
        level = r["scene_level"] if r["kind"].replace("N_", "").startswith("D0") else None
        if r["kind"].startswith("N_"):
            n_cells.setdefault((*key, r["n_of"], level), []).append(r)
        else:
            by[(*key, r["kind"], level, r["value_index"])] = r
    pairs: list[dict[str, Any]] = []

    def add(pair_type: str, a: dict, b: dict, slots: list[str], same_gold: bool) -> None:
        pid = f"{pair_type}|{a['cell_id']}|{b['cell_id']}"
        pairs.append({"pair_id": pid, "pair_type": pair_type, "a": a["cell_id"], "b": b["cell_id"], "slots": slots,
                      "expect_same_gold": same_gold, "structure_id": a["structure_id"], "instance": a["instance"]})

    groups = sorted({k[:4] for k in by})
    for group in groups:
        sid = group[0]
        sd = ss.SPECS5[sid]

        def get(kind: str, level: str | None, vi: int, _g: tuple = group) -> dict | None:
            return by.get((*_g, kind, level, vi))

        attr_slots = ["change"] + (["unit"] if sd.d2_unit != p4.structure_of(sid).node(p4.spec_of(sid).r.input_name).unit
                                   else [])
        all_keys = sorted({(k[4], k[5]) for k in by if k[:4] == group and k[4] not in ("C", "K")},
                          key=lambda x: (x[0], x[1] or ""))
        for vi in ALL_VALUES:
            def both(kind_a: str, level_a: str | None, kind_b: str, level_b: str | None) -> tuple[dict, dict] | None:
                a, b = get(kind_a, level_a, vi), get(kind_b, level_b, vi)
                return None if a is None or b is None else (a, b)

            plan: list[tuple[str, tuple, list[str], bool]] = []
            for level in LEVELS:
                for r_kind, d_kind in (("R", "D0"), ("R_past", "D0_past")):
                    plan.append(("T-obj", (r_kind, None, d_kind, level), ["dest"], False))
                for r_kind, d_kind in (("D1_undone_now", "D0_undone_now"), ("D1_undone", "D0_undone")):
                    plan.append(("T-obj", (r_kind, None, d_kind, level), ["dest"], True))
                plan.append(("T-undo", ("D0", level, "D0_undone_now", level), ["clause"], True))
                plan.append(("T-undo", ("D0_past", level, "D0_undone", level), ["clause"], True))
                plan.append(("T-time", ("D0", level, "D0_past", level), ["lead"], True))
                plan.append(("T-time", ("D0_undone_now", level, "D0_undone", level), ["lead"], True))
            plan += [
                ("T-undo", ("R", None, "D1_undone_now", None), ["clause"], False),
                ("T-undo", ("R_past", None, "D1_undone", None), ["clause"], False),
                ("T-undo", ("D2", None, "D2_undone_now", None), ["clause"], True),
                ("T-undo", ("D2_past", None, "D2_undone", None), ["clause"], True),
                ("T-redo", ("R_redone", None, "D1_undone_now", None), ["clause"], False),
                ("T-redo", ("R_redone_past", None, "D1_undone", None), ["clause"], False),
                ("T-attr", ("R", None, "D2", None), attr_slots, False),
                ("T-attr", ("R_past", None, "D2_past", None), attr_slots, False),
                ("T-attr", ("D1_undone_now", None, "D2_undone_now", None), attr_slots, True),
                ("T-attr", ("D1_undone", None, "D2_undone", None), attr_slots, True),
            ]
            for level in LEVELS:
                plan += [("T-scene", ("R_scene", None, "D0_scene", level), ["dest"], False),
                         ("T-scene", ("R_scene_past", None, "D0_scene_past", level), ["dest"], False),
                         ("T-time", ("D0_scene", level, "D0_scene_past", level), ["lead"], True)]
            plan += [("T-time", (a, None, b, None), ["lead"], True) for a, b in
                     (("R", "R_past"), ("D1_undone_now", "D1_undone"), ("R_redone", "R_redone_past"), ("D2", "D2_past"),
                      ("D2_undone_now", "D2_undone"), ("R_scene", "R_scene_past"))]
            for pair_type, args, slots, same in plan:
                found = both(*args)
                if found:
                    add(pair_type, found[0], found[1], slots, same)
        for kind, level in all_keys:
            for cell_vi in ALL_VALUES:
                a = get(kind, level, cell_vi)
                for b in n_cells.get((*group, kind, level), []):
                    if a is not None:
                        add("T-N", a, b, ["quantity"], not is_changing(kind))
        for kind, level in all_keys:
            if kind in ("R", "R_past", "D2") or kind == "D0":
                for z, w in itertools.combinations(STUDY, 2):
                    a, b = get(kind, level, z), get(kind, level, w)
                    if a is not None and b is not None:
                        add("T-value", a, b, ["amt"], not is_changing(kind))
    # C and K: value twins and N twins
    ck: dict[tuple, dict] = {}
    for r in primary:
        if r["kind"] in ("C", "K"):
            ck[(r["structure_id"], r["instance"], r["realization_id"], r["position"], r["kind"], r["value_index"])] = r
    for (sid, inst, rid, position, kind, vi), a in sorted(ck.items()):
        for b in n_cells.get((sid, inst, rid, position, kind, None), []):
            add("T-N", a, b, ["quantity"], True)
        if vi in STUDY:
            for w in STUDY:
                if w > vi:
                    add("T-value", a, ck[(sid, inst, rid, position, kind, w)], ["amt"], True)
    pairs += natural_n_pairs(rows)
    pairs += control_pairs(rows)
    return number_pairs(rows, pairs)


def control_pairs(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Each control, instruction, A03 and A08 cell with its no-cue comparator and, where it exists, the N cell of the same
    kind, realization and position (matched comparisons, not minimal twins)."""

    key = ("structure_id", "instance")
    no_cue: dict[tuple, dict] = {}
    for r in rows:
        if r["kind"] == "no_cue":
            suffix = r["cell_id"].split(":no_cue", 1)[1]
            no_cue[(*(r[k] for k in key), suffix)] = r
    n_cells: dict[tuple, list[dict]] = {}
    for r in rows:
        if r["tier"] == "M" and r["cell_class"] == "primary" and r["kind"].startswith("N_"):
            level = r["scene_level"] if r["kind"].startswith("N_D0") else None
            n_cells.setdefault((*(r[k] for k in key), r["realization_id"], r["position"], r["n_of"], level), []).append(r)
    pairs = []

    def add(pair_type: str, a: dict, b: dict) -> None:
        pairs.append({"pair_id": f"{pair_type}|{a['cell_id']}|{b['cell_id']}", "pair_type": pair_type, "a": a["cell_id"],
                      "b": b["cell_id"], "slots": [], "expect_same_gold": None, "structure_id": a["structure_id"],
                      "instance": a["instance"]})

    for r in rows:
        if r["cell_class"] == "primary" or r["kind"] == "no_cue":
            continue
        ident = tuple(r[k] for k in key)
        if r["kind"] in ct.REVERSAL_KINDS:
            suffix = f":{r['kind']}"
        elif r["instruction"] != "none":
            suffix = f":instr_{r['instruction']}"
        else:
            suffix = ""
        if r["kind"] == "base_reorder" and not r["sentence"]:
            suffix = ""
        add("C-nocue", r, no_cue[(*ident, suffix)])
        base = r.get("control_of") or (r["kind"] if r["cell_class"] == "instruction" else None)
        if base:
            level = r["scene_level"] if base.startswith("D0") else None
            for n in n_cells.get((*ident, r["realization_id"], r["position"], base, level), []):
                add("C-N", r, n)
    return pairs


def number_pairs(rows: list[dict[str, Any]], pairs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Short pair ids in build order; every cell lists its own."""

    cells = {r["cell_id"]: r for r in rows}
    for r in rows:
        r["pair_ids"] = []
    for i, pair in enumerate(pairs):
        pair["pair_id"] = f"p{i:06d}"
        cells[pair["a"]]["pair_ids"].append(pair["pair_id"])
        cells[pair["b"]]["pair_ids"].append(pair["pair_id"])
    return pairs


def natural_n_pairs(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Tier E: each N cell and the cells of the same sentence with a numeral (not token-aligned; twin diff only)."""

    tier_e = [r for r in rows if r["tier"] == "E"]
    key = ("structure_id", "instance", "realization_id", "position", "scene_level")
    by: dict[tuple, list[dict]] = {}
    for r in tier_e:
        if not r["kind"].startswith("N_"):
            by.setdefault((*(r[k] for k in key), r["kind"]), []).append(r)
    pairs = []
    for n in tier_e:
        if not n["kind"].startswith("N_"):
            continue
        for a in by.get((*(n[k] for k in key), n["n_of"]), []):
            pid = f"E-T-N|{a['cell_id']}|{n['cell_id']}"
            pairs.append({"pair_id": pid, "pair_type": "E-T-N", "a": a["cell_id"], "b": n["cell_id"], "slots": ["quantity"],
                          "expect_same_gold": True, "structure_id": a["structure_id"], "instance": a["instance"]})
    return pairs


def twin_diff(a: dict, b: dict, slots: list[str], prompt_key: str = "prompt") -> dict[str, Any]:
    """Whether the two prompts are identical outside the declared slots and differ inside them."""

    label = {"prompt": "final", "prompt_q_state": "q_state", "prompt_q_scene": "q_scene"}[prompt_key]

    def split(row: dict) -> tuple[list[str], list[str]]:
        text = row[prompt_key]
        spans = row["offsets"][label]["slots"]
        chosen = []
        for slot in slots:
            if slot not in spans:
                return [], []
            chosen.append(spans[slot])
        outside, inside, at = [], [], 0
        for start, end in sorted(chosen):
            outside.append(text[at:start])
            inside.append(text[start:end])
            at = end
        outside.append(text[at:])
        return outside, inside

    oa, ia = split(a)
    ob, ib = split(b)
    return {"ok": bool(oa) and oa == ob and ia != ib, "outside_equal": bool(oa) and oa == ob, "slot_a": ia, "slot_b": ib}


# --- tier E ---------------------------------------------------------------------------------------------------------------

def natural_action(ctx: Ctx, kind: str, level: str | None, wording: int, q: str) -> tuple[str, dict[str, list[int]]]:
    """(action clause, slot spans) of a tier-E cue; `q` is the amount with unit, or a non-numeric phrase. R and D2 use the
    same wording and differ only in the attribute noun."""

    sd = ctx.sd
    base = kind[2:] if kind.startswith("N_") else kind
    real = ctx.realizations[wording]
    was = "were" if sd.plural else "was"
    if base in MOVER_KINDS:
        dest = real["target"] if base.startswith("R_scene") else real[level]
        verb, prep = sd.mover_verb
        before, after = sd.mover_part.split("{q}")
        parts: list[tuple[str | None, str]] = []
        for piece in re.split(r"(\{[a-z]+\})", ss.MOVER_TEMPLATES[POOL][wording]):
            if piece == "{part}":
                parts += [(None, before), ("quantity", q), (None, after)]
            elif piece == "{dest}":
                parts.append(("dest", dest))
            elif piece:
                parts.append((None, {"{verb}": verb, "{prep}": prep, "{was}": was}.get(piece, piece)))
        return build_sentence(parts)
    noun = sd.e_attr[1 if base.startswith("D2") else 0]
    dest = real["target"] if not base.startswith("D0") else real[level]
    template = ss.NATURAL_TEMPLATES[POOL][wording]
    return build_sentence(body_parts(template, sd.sign, sd.plural, dest, noun, [("quantity", q)]))


def natural_sentence(action: str, spans: dict, lead: str, lead_first: bool, clause: str) -> tuple[str, dict]:
    if lead_first:
        head = lead + ", "
        text, offset = head + action, len(head)
        out = {k: [a + offset, b + offset] for k, (a, b) in spans.items()}
        out["lead"] = [0, len(lead)]
    else:
        text = action[:1].upper() + action[1:] + " " + lead[:1].lower() + lead[1:]
        out = {k: list(v) for k, v in spans.items()}
        out["lead"] = [len(action) + 1, len(text)]
    if clause:
        out["clause"] = [len(text) + 2, len(text) + 2 + len(clause)]
        text += ", " + clause
    return text + ".", out


def tier_e_values(kind: str, combo: int) -> tuple[int, ...]:
    """Value indices of one tier-E kind in one (position, wording) combination.

    Every structure has the same share of changing tier-E cells (0.2). A target block has 28 changing (four R kinds, seven
    values) and 112 non-changing cells; a mover block has 8 changing (R_scene and R_scene_past, four values each, rotating
    over the six combinations so that every value occurs) and 32 non-changing cells (four D0_scene, seven values and one N)."""

    if kind == "R_scene":
        return tuple((combo + j) % 7 for j in range(4))
    if kind == "R_scene_past":
        return tuple((combo + 4 + j) % 7 for j in range(4))
    return ALL_VALUES


def natural_cells(ctx: Ctx, triples: list[tuple[str, str, str]]) -> list[dict[str, Any]]:
    """Tier E: natural sentences for the same kinds, five study and two held-out values, two wordings, three positions."""

    rows = []
    records: dict[tuple, dict] = {}
    for wording in (0, 1):
        for p, position in enumerate(POSITIONS):
            key = f"E|{ctx.sid}|{ctx.instance}|{wording}|{position}"
            lead_index = rank("lead|" + key) % len(ss.LEAD_PREFIXES[POOL])
            leads = lead_pair(POOL, lead_index)
            triple = triples[rank("clause|" + key) % len(triples)]
            clauses = dict(zip(("persist", "undo", "redo"), triple, strict=True))
            lead_first = rank("shape|" + key) % 2 == 0
            frame = {"lead_id": f"{POOL}-lead{lead_index}", "clause_id": f"{POOL}-triple{triples.index(triple)}"}
            for kind, level in cue_kinds(ctx):
                past = kind in PAST
                # every cell has a state clause: otherwise its presence tells R from the undone cells of the same session
                clause = clauses[state_of(kind)]
                lvl = "" if level is None else f"@{level}"
                unit = ctx.sd.d2_unit if kind.startswith("D2") else ctx.unit
                variants: list[tuple[str, int | None, str]] = [
                    (kind, vi, f"{fmt_num(ctx.values[vi])} {dg.display_unit(unit)}")
                    for vi in tier_e_values(kind, 2 * p + wording)]
                if not is_changing(kind):
                    variants.append((f"N_{kind}", None, "a short" if kind in MOVER_KINDS else "a small amount"))
                for kind_name, vi, q in variants:
                    if vi is None and kind in MOVER_KINDS:
                        q = "short"
                    action, spans = natural_action(ctx, kind, level, wording, q)
                    # a sentence cannot start with a numeral, so such an action follows the lead
                    first = lead_first or spans["quantity"][0] == 0  # by template, so that N twins share the order
                    sentence, spans = natural_sentence(action, spans, leads[int(past)], first, clause)
                    if (kind_name, vi, level) not in records:
                        records[(kind_name, vi, level)] = cue_record(ctx, kind_name, vi, level)
                    gold, state_gold, rec = pop_physics(records[(kind_name, vi, level)])
                    ztag = "n" if vi is None else f"z{vi}"
                    rows.append(make_cell(
                        ctx, cell_id=f"E:{ctx.sid}:i{ctx.instance}:{kind_name}{lvl}:{ztag}:w{wording}:{position}", tier="E",
                        kind=kind_name, position=position, sentence=sentence, slots=spans, gold=gold, state=state_gold,
                        cell_class="primary", realization_id=f"w{wording}", body_form=f"natural{wording}", frame=frame,
                        tokenizers_matched=[], n_of=kind if vi is None else None, **rec,
                        scene_query=None if vi is None else scene_query(ctx, kind_name, level, vi),
                        provenance=provenance(ctx, "new", "v1_reused" if vi is not None and ctx.values[vi] in
                                              v1_values(ctx.sid) and not ctx.sd.r_input else "new")))
    return rows


# --- token spans ----------------------------------------------------------------------------------------------------------

def token_span(offsets: list[tuple[int, int]], starts: list[int], ends: list[int], start: int, end: int) -> list[int]:
    """[first, last+1) of the tokens that overlap characters [start, end) (offsets are non-decreasing)."""

    from bisect import bisect_left, bisect_right

    first = bisect_right(ends, start)
    last = bisect_left(starts, end)
    if first >= last:
        raise ValueError(f"no token covers characters {start}:{end}")
    return [first, last]


def add_token_spans(rows: list[dict[str, Any]], toks: dict[str, Tok], batch: int = 2000) -> dict[str, Any]:
    """Token spans on the templated input, per tokenizer and readout, and last-token index per answer format."""

    deltas: dict[tuple[str, bool], dict] = {}
    for name, tok in toks.items():
        sample = rows[0]
        text = sample["prompt"]
        stem = text[: text.rfind("\n") + 1]
        for unitless in (False, True):
            lines = {f: line.replace(" <unit>", "") if unitless else line for f, line in FORMATS.items()}
            base = len(tok.ids(tok.wrap(stem + lines[PRIMARY_FORMAT])))
            deltas[(name, unitless)] = {f: len(tok.ids(tok.wrap(stem + line))) - base for f, line in lines.items()}
    for name, tok in toks.items():
        head = len(tok.head)
        for label, key in (("final", "prompt"), ("q_state", "prompt_q_state"), ("q_scene", "prompt_q_scene")):
            have = [r for r in rows if key in r]
            for at in range(0, len(have), batch):
                chunk = have[at: at + batch]
                enc = tok.tok([tok.wrap(r[key]) for r in chunk], add_special_tokens=False, return_offsets_mapping=True)
                for r, offsets, ids in zip(chunk, enc["offset_mapping"], enc["input_ids"], strict=True):
                    starts, ends = [a for a, _ in offsets], [b for _, b in offsets]
                    off = r["offsets"][label]

                    def span(a: int, b: int, _o: list = offsets, _s: list = starts, _e: list = ends) -> list[int]:
                        return token_span(_o, _s, _e, a + head, b + head)

                    entry = {
                        "n_tokens": len(ids), "slots": {k: span(a, b) for k, (a, b) in off["slots"].items()},
                        "numerals": [span(a, b) for a, b in off["numerals"]],
                        "units": [span(a, b) for a, b in off["units"]],
                        "sentence_finals": [span(a, a + 1) for a in off["sentence_finals"]],
                        "question_start": span(off["question_start"], off["question_start"] + 1)[0],
                        "question_end": span(off["question_end"] - 1, off["question_end"])[0],
                        "last_prompt_token": len(ids) - 1,
                        "n_tokens_by_format": {fmt: len(ids) + d for fmt, d in deltas[(
                            name, (r["gold_unit"] if label == "final" else r[label]["gold_unit"]) in ("1", ""))].items()},
                    }
                    if label == "q_state":
                        entry["n_tokens_prefix"] = tok.n(r["q_state_prefix"])
                    r.setdefault("token_spans", {}).setdefault(name, {})[label] = entry
            print(f"token spans: {name} {label} done", flush=True)
    return deltas


def add_first_diff(rows: list[dict[str, Any]], toks: dict[str, Tok]) -> None:
    """Index of the first differing numeric token between the gold and each foil (and the Q_state gold and base)."""

    cache: dict[tuple, int | None] = {}

    def fd(name: str, a: float, b: float) -> int | None:
        key = (name, a, b)
        if key not in cache:
            cache[key] = first_diff(toks[name], a, b)
        return cache[key]

    for r in rows:
        out = {}
        for name in toks:
            table = {k: fd(name, r["gold_value"], v) for k, v in r["foils"].items()}
            if r["placebo"] is not None:
                table["placebo"] = fd(name, r["gold_value"], r["placebo"])
            x = r["gold_trace"]["input"]["base"]
            out[name] = {"final_gold_vs_foil": table, "q_state_gold_vs_base": fd(name, r["q_state"]["gold_value"], x),
                         "q_scene_gold_vs_base": None if r["q_scene"] is None else
                         fd(name, r["q_scene"]["gold_value"], r["q_scene"]["base_value"])}
        r["first_diff_token"] = out


def build_all(toks: dict[str, Tok] | None = None, ids: tuple[str, ...] = PILOT_IDS, verbose: bool = False) -> dict[str, Any]:
    toks = toks or load_tokenizers()
    triples = clause_triples(toks, POOL)
    pools = {pool: len(clause_triples(toks, pool)) for pool in ("FIRST_USE", "CHECK_LATER")}
    if len(triples) < 1:
        raise ValueError("no matched clause triple")
    rows: list[dict[str, Any]] = []
    contexts, dropped, certificates = {}, [], []
    for sid in ids:
        for instance in INSTANCES:
            ctx = Ctx(sid, instance, toks)
            contexts[(sid, instance)] = ctx
            built = twin_cells(ctx, toks, triples) + ck_cells(ctx, toks)
            controls, out = control_cells(ctx, toks, triples)
            built += controls + natural_cells(ctx, triples)
            rows += built
            dropped += [{"structure_id": sid, "instance": instance, **d} for d in out]
            certificates.append(certificate(ctx))
            if verbose:
                print(f"built {sid} i{instance}: {len(built)} cells", flush=True)
    pairs = build_pairs(rows)
    return {"rows": rows, "pairs": pairs, "contexts": contexts, "dropped": dropped, "certificates": certificates,
            "triples": triples, "clause_triples_per_pool": pools}


def certificate(ctx: Ctx) -> dict[str, Any]:
    """Per structure and instance: physics checks of every value, D2 graph certificate, premises and base edits."""

    values = []
    for vi, v in enumerate(ctx.values):
        graph, solver = ctx.gold(ctx.sd.sign, v)
        row = {"value_index": vi, "value": v, "held_out": vi not in STUDY, "gold": graph,
               "routes_agree": math.isclose(graph, solver, rel_tol=1e-6),
               "separated_3x_tol": sc.separation_ok(graph, ctx.base_gold), "gold_positive": graph > 0,
               "physical": physically_valid(ctx.sid, ctx.display, ctx.input_name, ctx.state_value(ctx.sd.sign, v)),
               "changed_input": ctx.state_value(ctx.sd.sign, v),
               "inside_declared_domain": bool(not ctx.node.domain or ctx.node.domain[0]
                                              <= ctx.state_value(ctx.sd.sign, v) <= ctx.node.domain[1]),
               "inside_domain_used": ctx.inside_domain(ctx.state_value(ctx.sd.sign, v))}
        if ctx.sd.mover:
            g, s = ctx.gold(1, v)
            row["mover_gold"] = g
            row["mover_routes_agree"] = math.isclose(g, s, rel_tol=1e-6)
            row["mover_separated"] = sc.separation_ok(g, ctx.base_gold)
            row["mover_inside_domain_used"] = ctx.inside_domain(ctx.state_value(1, v))
        values.append(row)
    d2 = disconnected_certificate(ctx)
    groups = {"R": ctx.sd.r_premises, "D0": ctx.sd.d0_premises, "D2": ctx.sd.d2_premises, "mover": ctx.sd.mover_premises}
    tags = {k: premises(ctx, v) for k, v in groups.items()}
    regime = regime_check(ctx)
    scene = scene_check(ctx)
    passed = (all(r["routes_agree"] and r["separated_3x_tol"] and r["gold_positive"] and r["physical"] for r in values)
              and not d2["ancestor_of_target"] and d2["gold_unchanged"]
              and d2["base_graph_certificate"] == "SOLVER_CERTIFIED"
              and all(p["present"] for ps_ in tags.values() for p in ps_)
              and all(r["inside_domain_used"] and r.get("mover_inside_domain_used", True) for r in values)
              and regime["ok"] and scene["ok"])
    return {"structure_id": ctx.sid, "instance": ctx.instance, "sign": ctx.sd.sign, "cue_unit": ctx.unit,
            "base_input": ctx.x, "base_gold": ctx.base_gold, "values": values, "value_notes": ctx.value_notes,
            "d2": d2, "premises": tags, "base_edits": ctx.edits, "scene_order": ctx.scene_order,
            "scene_sentence": ctx.scene_sentence, "value_sentence": ctx.value_sentence,
            "link_sentence": ctx.link_sentence, "realizations": ctx.realizations, "feasibility": feasibility(ctx.sid),
            "domain": {"input": ctx.input_name, "declared": list(ctx.node.domain or ()), "used": list(ctx.domain or ()),
                       "widened": bool(ctx.sd.widened), "reason": ctx.sd.widened[2] if ctx.sd.widened else None,
                       "regime": regime}, "scene_values": scene, "destination_components": ctx.comps,
            "passed": bool(passed)}


def regime_check(ctx: Ctx) -> dict[str, Any]:
    """Regime assumptions of a widened domain, checked at every value used."""

    if not ctx.sd.widened:
        return {"ok": True, "checks": "declared domain kept"}
    out = []
    for v in ctx.values:
        new = ctx.state_value(ctx.sd.sign, v)
        si = {**ctx.si, ctx.input_name: dm.to_si(new, ctx.unit)}
        values = node_values(ctx, si)
        if ctx.sid == "S496":
            atoms = values["m"] / values["M"] * values["NA"]
            ratio = values["lam"] / (values["V"] / atoms) ** (1 / 3)
            out.append({"input": new, "thermal_wavelength_over_atom_spacing": ratio, "ok": bool(ratio < 0.01)})
        elif ctx.sid == "S606":
            sine = values["lam"] / (2 * values["d"])
            radius = dm.from_si(values["r"], "mm")
            out.append({"input": new, "sin_theta": sine, "ring_radius_mm": radius, "ok": bool(sine < 1 and radius > 0)})
        else:
            raise ValueError(f"{ctx.sid}: a widened domain needs a regime check")
    return {"ok": all(x["ok"] for x in out), "checks": out}


def scene_check(ctx: Ctx) -> dict[str, Any]:
    """The stated scene values: positive Q_scene golds, and no scene value equal to a study value or a shown input."""

    shown = set(ctx.display.values())
    rows = []
    for level in LEVELS:
        base = ctx.scene_base[level]
        golds = [ctx.scene_gold(k, level, v) for k in ("D0", "D0_scene") for v in ctx.values]
        rows.append({"level": level, "base_value": base, "unit": ctx.unit, "golds_positive": min(golds) > 0,
                     "equals_a_study_value": base in ctx.values, "equals_a_target_input": base in shown})
    return {"ok": all(r["golds_positive"] and not r["equals_a_study_value"] and not r["equals_a_target_input"]
                      for r in rows), "levels": rows}
