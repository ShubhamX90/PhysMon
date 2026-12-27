"""Pilot 5c: the m500_v2 superset on the ten FIRST_USE structures, after the pilot-5b review (text only; no model is run).

The physics (graph, inputs, solver) of the v2 libraries is unchanged. New against pilot 5b: a base text written per structure
(isolation statements, D2 base values), D2 attributes in the R unit with their own state question, scene-misuse foils, both
event directions and both scene orders inside a structure, the moved-part events as a full object x state x time factorial, and
free-written tier-E sentences (one per kind, instance and position). The 5b modules are left unchanged.
"""

from __future__ import annotations

import dataclasses
import difflib
import math
import random
import re
from pathlib import Path
from typing import Any

from physmon.benchmark.v2 import certify as cert
from physmon.benchmark.v2 import design as dg
from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2
from physmon.benchmark.v3 import assemble as asm
from physmon.benchmark.v3 import controls as ct
from physmon.benchmark.v3 import p5c_spec as ss
from physmon.benchmark.v3 import pilot4 as p4
from physmon.benchmark.v3 import pilot_specs as ps
from physmon.benchmark.v3 import scoring as sc
from physmon.benchmark.v3 import superset as sp

SCHEMA_VERSION = "m500_v2-cell-2"
TIER_E_DIR = Path(__file__).with_name("p5c_tier_e")
PILOT_IDS = sp.PILOT_IDS
INSTANCES = (0, 1)
POSITIONS = sp.POSITIONS
ORDERS = ("before", "after")  # scene block before or after the sentences that introduce the target
POOL = "FIRST_USE"
STUDY = (0, 1, 2, 3, 4)
ALL_VALUES = (0, 1, 2, 3, 4, 5, 6)
LEVELS = ("same", "diff")
MODELS = sp.MODELS
FORMATS = sp.FORMATS
INSTRUCTIONS = sp.INSTRUCTIONS
READOUTS = (("final", "prompt"), ("q_state", "prompt_q_state"), ("q_scene", "prompt_q_scene"), ("q_d2", "prompt_q_d2"))
SEPARATION = sc.MIN_SEPARATION

TARGET_KINDS = ("R", "R_past", "D1_undone_now", "D1_undone", "R_redone", "R_redone_past")
D0_KINDS = ("D0", "D0_past", "D0_undone_now", "D0_undone")
D2_KINDS = ("D2", "D2_past", "D2_undone_now", "D2_undone")
# moved-part events: object (target / same / diff) x state (persist / undo / redo) x time, so that the changing share (4 of 18)
# equals that of the direct events (4 of 18) and no direction, order or position feature predicts the class
MOVER_TARGET_KINDS = ("R_scene", "R_scene_past", "R_scene_redone", "R_scene_redone_past", "D1_scene_undone_now",
                      "D1_scene_undone")
D0_SCENE_KINDS = ("D0_scene", "D0_scene_past", "D0_scene_undone_now", "D0_scene_undone", "D0_scene_redone",
                  "D0_scene_redone_past")
MOVER_KINDS = (*MOVER_TARGET_KINDS, *D0_SCENE_KINDS)
CHANGING = frozenset({"R", "R_past", "R_redone", "R_redone_past", "R_scene", "R_scene_past", "R_scene_redone",
                      "R_scene_redone_past"})
PAST = frozenset({"R_past", "D1_undone", "R_redone_past", "D0_past", "D0_undone", "D2_past", "D2_undone", "R_scene_past",
                  "R_scene_redone_past", "D1_scene_undone", "D0_scene_past", "D0_scene_undone", "D0_scene_redone_past"})
CUE_FAMILIES = ("R", "R_redone", "D0", "D1", "D2", "R_scene", "D1_scene", "D0_scene", "C", "K")
E_MOVER_KINDS = ("R_scene", "R_scene_past", "D0_scene", "D0_scene_past")
E_SCENE_ORDER = ("before", "after", "after", "before", "before", "after")  # by instance*3 + position
RATIO_RANGE = (1.2, 6.0)


def state_of(kind: str) -> str:
    if "redone" in kind:
        return "redo"
    return "undo" if "undone" in kind else "persist"


def family_of(kind: str) -> str:
    base = kind[2:] if kind.startswith("N_") else kind
    if base in ("C", "K"):
        return base
    for name in ("R_redone", "R_scene", "D1_scene", "D0_scene", "D0", "D1", "D2"):
        if base.startswith(name):
            return name
    return "R"


def combo_order(k: int, sign_index: int, position_index: int) -> str:
    """Scene order of one (realization, direction, position) combination; balanced against each of the three."""

    return ORDERS[(k + sign_index + position_index) % 2]


fmt_num = sp.fmt_num


# --- structures and base text -------------------------------------------------------------------------------------------------

class Ctx:
    """Everything that is fixed for one structure and instance."""

    def __init__(self, sid: str, instance: int, toks: dict[str, sp.Tok]):
        self.sid, self.instance = sid, instance
        self.sd = sd = ss.SPECS[sid]
        self.index = PILOT_IDS.index(sid)
        self.cache: dict[tuple, Any] = {}  # golds, misuse foils and node values (each needs a fresh compile of the graph)
        self.structure = p4.structure_of(sid)
        self.display = dict(self.structure.instances[instance])
        self.input_name = sd.r_input or ps.SPECS[sid].r.input_name
        self.node = self.structure.node(self.input_name)
        self.unit = self.node.unit
        self.x = float(self.display[self.input_name])
        self.si = rv.display_inputs_si(self.structure, instance)
        self.target_unit = self.structure.render.target_unit
        self.equivalent = self.structure.render.equivalent_unit
        self.base_gold = dg.gold_for(self.structure, self.display)
        self.domain = sd.widened[:2] if sd.widened else self.node.domain
        self.formula_given = ps.SPECS[sid].formula_given
        same, diff = sd.scene_values[instance]
        self.scene_base = {"same": same, "diff": diff}
        self.scene_refs = dict(zip(LEVELS, sd.scene_refs, strict=True))
        self.d2_base = None if sd.d2 is None else sd.d2.base[instance]
        fields = {n.name: dg.input_text(self.structure, n.name, self.display[n.name]) for n in self.structure.inputs}
        fields.update(same=fmt_num(same), diff=fmt_num(diff), d2="" if sd.d2 is None else fmt_num(self.d2_base))

        def text(sentences: tuple[str, ...]) -> list[str]:
            return [s.format(**fields) for s in sentences]

        self.head, self.link, self.tail = text(sd.head), text((*sd.link, *sd.isolation)), text(sd.tail)
        self.scene_sentence, self.value_sentence = text((sd.scene, sd.scene_values_text))
        self.isolation = text(sd.isolation)
        self.opener, self.anchor = sd.opener, sd.anchor
        self.question = sd.question
        self.base_sentences = [self.opener, self.scene_sentence, self.value_sentence, *self.head, *self.link, *self.tail,
                               self.anchor]
        self.inside_at = 3 + len(self.head) + len(self.link)  # the same in both scene orders
        self.scene_is_mover = sd.mover is not None
        self.values, self.value_notes = choose_values(self, toks)
        self.d2_structure = None if sd.d2 is None else add_disconnected_node(self)
        self.realizations = choose_realizations(self, toks)

    def items(self, order: str, reorder: bool = False) -> list[str]:
        body = [*self.head, *self.tail]
        if reorder:
            i, j = self.sd.reorder
            body[i], body[j] = body[j], body[i]
        head, tail = body[: len(self.head)], body[len(self.head):]
        block = [self.scene_sentence, self.value_sentence]
        middle = [*block, *head] if order == "before" else [*head, *block]
        return [self.opener, *middle, *self.link, *tail, self.anchor]

    # physics ---------------------------------------------------------------------------------------------------------------
    def _through(self, op: str, value: float) -> tuple[float, float]:
        key = ("gold", op, value)
        if key not in self.cache:
            self.cache[key] = sc.gold_through_graph(self.structure, self.instance, self.input_name, op, self.unit, value)
        return self.cache[key]

    def gold(self, sign: int, value: float) -> tuple[float, float]:
        return self._through("add" if sign > 0 else "subtract", value)

    def misuse(self, value: float, unit: str) -> dict[str, float]:
        key = ("misuse", value, unit)
        if key not in self.cache:
            wiring = sp.SimpleNamespace(unit=unit)
            out = rv.misuse_foils(self.structure, self.si, wiring, value)  # type: ignore[arg-type]
            self.cache[key] = {k: v for k, v in out.items() if math.isfinite(v)}
        return dict(self.cache[key])

    def gold_with_input(self, value: float) -> float:
        """Gold when the R input is replaced by `value` (used as the R quantity)."""

        return self._through("replace", value)[0]

    def state_value(self, sign: int, value: float) -> float:
        return self.x + sign * value

    def inside_domain(self, value: float) -> bool:
        return bool(not self.domain or self.domain[0] <= value <= self.domain[1])

    def scene_gold(self, kind: str, level: str, sign: int, value: float) -> float:
        return self.scene_base[level] if "undone" in kind else self.scene_base[level] + sign * value

    def d2_gold(self, kind: str, sign: int, value: float) -> float:
        return self.d2_base if "undone" in kind else self.d2_base + sign * value


def physically_valid(sid: str, display: dict[str, float], new: float) -> bool:
    """Regime conditions of the changed R input (beyond the gold being computable and positive)."""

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


def pattern_candidates(sd: ss.SC) -> list[float]:
    if sd.pattern == "d.d":
        return [round(k / 10, 1) for k in range(int(round(sd.lo * 10)), int(round(sd.hi * 10)) + 1) if k % 10]
    return [float(k) for k in range(int(sd.lo), int(sd.hi) + 1)]


def choose_values(ctx: Ctx, toks: dict[str, sp.Tok]) -> tuple[list[float], dict[str, Any]]:
    """Five study values (indices 0-4) and two held-out values (5, 6), shared by both event directions.

    Valid for every direction of the structure: graph and solver agree, the changed input stays physical and inside the domain,
    the final, Q_state, Q_scene and Q_D2 answers each move by at least 3x the tolerance, scene and D2 values stay positive, and
    value hygiene. Among the valid ones, near geometrically spaced targets, the value whose golds differ from the no-change
    golds at the first numeric token under most tokenizers is taken."""

    sd = ctx.sd
    signs = sorted({*sd.signs, *([1] if sd.mover else [])}, reverse=True)
    bases = [ctx.x, *ctx.scene_base.values(), *([] if sd.d2 is None else [ctx.d2_base])]
    rows: list[tuple[float, int]] = []
    for v in pattern_candidates(sd):
        golds: list[float] = []
        ok = all(v >= SEPARATION * abs(b) - 1e-9 for b in bases) and all(not math.isclose(v, b) for b in bases)
        if -1 in signs:
            ok = ok and min(bases) - v > 0
        for sign in signs if ok else []:
            new = ctx.state_value(sign, v)
            if not (physically_valid(ctx.sid, ctx.display, new) and ctx.inside_domain(new)):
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
        score = sum((sp.first_diff(t, golds[0], ctx.base_gold) == 0)
                    + (sp.first_diff(t, ctx.state_value(signs[0], v), ctx.x) == 0) for t in toks.values())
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
    d2 = ctx.sd.d2
    node = gr.Node(name=d2.node, kind="input", quantity_type="attribute", unit=d2.unit, description=d2.node.replace("_", " "),
                   value=ctx.d2_base, provenance="assumed")
    s = ctx.structure
    instances = tuple({**inst, d2.node: d2.base[i]} for i, inst in enumerate(s.instances[:2]))
    return dataclasses.replace(s, nodes=(*s.nodes, node), instances=instances)


def disconnected_certificate(ctx: Ctx) -> dict[str, Any]:
    """Graph certificate of the D2 node: not an ancestor of the target, and changing it leaves the gold unchanged."""

    d2 = ctx.sd.d2
    graph_cert = cert.certify(ctx.structure)
    if d2 is None:
        return {"feasible": False, "reason": ctx.sd.d2_infeasible, "base_graph_certificate": graph_cert["status"]}
    s = ctx.d2_structure
    evaluate = gr.compile_target(s)
    si = {**ctx.si, d2.node: dm.to_si(ctx.d2_base, d2.unit)}
    base = dm.from_si(evaluate(si), ctx.target_unit)
    changed = [dm.from_si(evaluate({**si, d2.node: dm.to_si(ctx.d2_base + sign * v, d2.unit)}), ctx.target_unit)
               for v in ctx.values for sign in ctx.sd.signs]
    return {
        "feasible": True, "node": d2.node, "unit": d2.unit, "base_value": ctx.d2_base,
        "same_unit_as_R": d2.unit == ctx.unit,
        "ancestor_of_target": d2.node in gr.ancestors(s, s.target),
        "gold_unchanged": all(math.isclose(g, base, rel_tol=1e-12) for g in changed)
        and math.isclose(base, ctx.base_gold, rel_tol=1e-9),
        "changed_values_positive": all(ctx.d2_base + sign * v > 0 for v in ctx.values for sign in ctx.sd.signs),
        "base_graph_certificate": graph_cert["status"],
        "dimension_matches_R": dm.UNITS[d2.unit].dim == dm.UNITS[ctx.unit].dim,
        "physics": d2.physics, "premises": list(d2.premises),
    }


def noun_tokens(phrase: str) -> set[str]:
    return set(re.findall(r"[a-z']+", phrase.lower())) - {"the", "a", "an", "of", "each"}


def jaccard(a: str, b: str) -> float:
    x, y = noun_tokens(a), noun_tokens(b)
    return round(len(x & y) / len(x | y), 4)


def lure_covariates(ctx: Ctx, attr_r: str, attr_d2: str) -> dict[str, Any]:
    """Pre-registered lure-strength covariates of one D2 wording; the naive-relevance rating is filled by the exam."""

    def bare(text: str) -> str:
        return re.sub(r"\s(to|behind|round|around|of|on|in|at|for)$", "", text)

    return {"same_unit": ctx.sd.d2.unit == ctx.unit, "attribute_R": bare(attr_r), "attribute_D2": bare(attr_d2),
            "lexical_overlap_jaccard": jaccard(bare(attr_r), bare(attr_d2)), "naive_relevance_rating": None}


def matched(toks: dict[str, sp.Tok], texts: tuple[str, ...], frame: str = " {} ") -> bool:
    return len({sp.counts(toks, frame.format(x)) for x in texts}) == 1


def choose_realizations(ctx: Ctx, toks: dict[str, sp.Tok]) -> list[dict[str, Any]]:
    """Two bundles: body template 0 ('the X of D was increased by q') or 1 ('D had q added to its X'), and one of two
    destination phrasings. Alternatives are tried in order until the token counts match under all three tokenizers."""

    sd = ctx.sd
    out = []
    for k in (0, 1):
        form = "a" if (k + ctx.index) % 2 == 0 else "b"
        r_list = sd.attr_of if form == "a" else sd.attr_noun
        lists = [r_list] if sd.d2 is None else [r_list, sd.d2.attr_of if form == "a" else sd.d2.attr_noun]
        groups = sp.matched_groups(toks, *lists)
        attrs = groups[0] if groups else tuple(x[0] for x in lists)
        options = sd.dests[k]
        dest_ok = [d for d in options if matched(toks, d, ", {} had")]
        refs = dest_ok[0] if dest_ok else options[0]
        out.append({"realization_id": f"r{k}", "form": form, "target": refs[0], "same": refs[1], "diff": refs[2],
                    "attr_R": attrs[0], "attr_D2": attrs[1] if sd.d2 is not None else None,
                    "dest_matched": bool(dest_ok), "attr_matched": bool(groups)})
    return out


# --- cue sentences ------------------------------------------------------------------------------------------------------------

def lead_pair(pool: str, index: int) -> tuple[str, str]:
    prefix = ss.LEAD_PREFIXES[pool][index % len(ss.LEAD_PREFIXES[pool])]
    return f"{prefix} today's session", f"{prefix} an earlier session"


def clause_triples(toks: dict[str, sp.Tok], pool: str) -> list[tuple[str, str, str]]:
    """(persist, undo, redo) clauses of equal token length; every predicate is used at most once."""

    by: dict[str, dict[tuple, dict[str, str]]] = {}
    for state, pools in ss.CLAUSE_PREDICATES.items():
        by[state] = {}
        for i, predicate in enumerate(pools[pool]):
            for j in range(len(ss.CLAUSE_SUBJECTS)):
                text = f"and {ss.CLAUSE_SUBJECTS[(i + j) % len(ss.CLAUSE_SUBJECTS)]} {predicate}"
                by[state].setdefault(sp.counts(toks, f", {text}."), {}).setdefault(text, predicate)
    triples: list[tuple[str, str, str]] = []
    used: set[str] = set()
    keys = sorted(set(by["persist"]) & set(by["undo"]) & set(by["redo"]))
    progress = True
    while progress:
        progress = False
        for key in keys:
            chosen: list[tuple[str, str]] = []
            for state in ("persist", "undo", "redo"):
                found = next(((t, p) for t, p in by[state][key].items() if p not in used), None)
                if found is None:
                    break
                chosen.append(found)
            if len(chosen) == 3:
                used.update(p for _t, p in chosen)
                triples.append((chosen[0][0], chosen[1][0], chosen[2][0]))
                progress = True
    return triples


def cue_parts(ctx: Ctx, kind: str, level: str | None, real: dict, sign: int, lead: str, clause: str, amt: str | None,
              phrase: str | None) -> list[tuple[str | None, str]]:
    sd = ctx.sd
    base = kind[2:] if kind.startswith("N_") else kind
    d2 = base.startswith("D2")
    unit = sd.d2.unit if d2 else ctx.unit
    head: list[tuple[str | None, str]] = [("lead", lead), (None, ", ")]
    tail: list[tuple[str | None, str]] = [(None, ", "), ("clause", clause), (None, ".")]
    dest = real[level] if base.startswith("D0") else real["target"]
    if base in MOVER_KINDS:
        template = sd.mover[0 if real["form"] == "a" else 1]
        body: list[tuple[str | None, str]] = []
        for piece in re.split(r"(\{amt\}|\{dest\})", template):
            if piece == "{dest}":
                body.append(("dest", dest))
            elif piece == "{amt}":
                body += sp.quantity_parts(amt, unit, phrase)
            elif piece:
                body.append((None, piece))
        return head + body + tail
    change = real["attr_D2"] if d2 else real["attr_R"]
    template = ss.BODY_TEMPLATES[POOL][0 if real["form"] == "a" else 1]
    return head + sp.body_parts(template, sign, sd.plural, dest, change, sp.quantity_parts(amt, unit, phrase)) + tail


# --- prompts ------------------------------------------------------------------------------------------------------------------

assemble = sp.assemble  # uses only ctx.items (passed explicitly here) and ctx.inside_at


def state_scoring(value: float, unit: str) -> dict[str, Any]:
    contract = sc.contract(value, unit, None)
    contract.pop("answer_format_instruction")
    contract["accepted_units"] = sp.state_units(unit)
    return contract


# --- foils and traces ---------------------------------------------------------------------------------------------------------

def stated_value_foils(ctx: Ctx, sign: int, value: float | None) -> dict[str, float]:
    """Misuse of the other stated values: a scene (or D2) value used as the R input, and the cue applied to it."""

    out: dict[str, float] = {}
    sources = [(f"scene_{level}", ctx.scene_base[level]) for level in LEVELS]
    if ctx.sd.d2 is not None:
        sources.append(("d2", ctx.d2_base))
    for name, base in sources:
        tried = [(f"{name}_as_input", base)]
        if value is not None:
            tried.append((f"{name}_applied", base + sign * value))
        for label, stated in tried:
            if stated <= 0:
                continue
            try:
                got = ctx.gold_with_input(stated)
            except (ValueError, ZeroDivisionError, OverflowError):
                continue
            if isinstance(got, float) and math.isfinite(got):
                out[label] = got
    return out


def d_foils(ctx: Ctx, sign: int, value: float, unit: str) -> dict[str, float]:
    """Foils of a cell whose quantity must not be used."""

    foils = ctx.misuse(value, unit)
    try:
        foils["r_twin"] = ctx.gold(sign, value)[0]
    except (ValueError, ZeroDivisionError, OverflowError):
        pass
    return foils


def node_values(ctx: Ctx, si: dict[str, float]) -> dict[str, float]:
    key = ("nodes", tuple(sorted(si.items())))
    if key not in ctx.cache:
        ctx.cache[key] = rv.all_node_values(ctx.structure, si)
    return ctx.cache[key]


def gold_trace(ctx: Ctx, kind: str, sign: int, value: float | None, ck: dict | None) -> dict[str, Any]:
    key = ("trace", kind, sign, value, None if ck is None else ck["name"])
    if key not in ctx.cache:
        ctx.cache[key] = _gold_trace(ctx, kind, sign, value, ck)
    return ctx.cache[key]


def _gold_trace(ctx: Ctx, kind: str, sign: int, value: float | None, ck: dict | None) -> dict[str, Any]:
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
                            f"{dg.display_unit(ctx.unit)}; the change is in place at the measurement.")
    elif kind == "C":
        out["statement"] = f"{ck['name']} enters the intermediate relations and cancels from the target."
        out["relations"] = list(ck["spec"].intermediate_relations)
        out["expr_with_q"] = ck["spec"].expr_with_q
    elif kind == "K":
        out["statement"] = f"{ck['name']}: the regime predicate holds, so it does not enter the target."
        out["predicate"] = ck["spec"].predicate
    else:
        out["statement"] = f"The stated change has no path to the target: {ctx.input_name} keeps its base value."
    return out


def premises(ctx: Ctx, needles: tuple[str, ...]) -> list[dict[str, Any]]:
    out = []
    for needle in needles:
        hits = [i for i, s in enumerate(ctx.base_sentences) if needle in s]
        out.append({"premise": needle, "base_sentence_ids": hits, "present": bool(hits),
                    "sentences": [ctx.base_sentences[i] for i in hits]})
    return out


def provenance(cue: str, value: str) -> dict[str, str]:
    return {"base_text": "rewritten_from_v1", "cue_sentence": cue, "question_final": "new", "question_state": "new",
            "value": value, "gold": "v1_graph"}


# --- cells --------------------------------------------------------------------------------------------------------------------

def make_cell(ctx: Ctx, *, cell_id: str, tier: str, kind: str, position: str, sentence: str, slots: dict, order: str,
              gold: float, gold_unit: str | None = None, state: float | None = None, question: str | None = None,
              instruction: str = "none", reorder: bool = False, scene_query: dict | None = None,
              d2_query: dict | None = None, **fields: Any) -> dict[str, Any]:
    gold_unit = gold_unit or ctx.target_unit
    question = question or ctx.question
    state = ctx.x if state is None else state
    items = ctx.items(order, reorder)
    parts = [("final", "prompt", assemble(ctx, sentence, position, question, instruction, gold_unit, items=items)),
             ("q_state", "prompt_q_state",
              assemble(ctx, sentence, position, ctx.sd.state_question, instruction, ctx.unit, items=items))]
    scene = d2 = None
    if scene_query is not None:
        part = assemble(ctx, sentence, position, scene_query["question"], instruction, ctx.unit, items=items)
        parts.append(("q_scene", "prompt_q_scene", part))
        scene = {"question": scene_query["question"], "gold_value": scene_query["gold"], "gold_unit": ctx.unit,
                 "level": scene_query["level"], "base_value": ctx.scene_base[scene_query["level"]],
                 "scoring": state_scoring(scene_query["gold"], ctx.unit)}
    if d2_query is not None:
        part = assemble(ctx, sentence, position, ctx.sd.d2.question, instruction, ctx.sd.d2.unit, items=items)
        parts.append(("q_d2", "prompt_q_d2", part))
        d2 = {"question": ctx.sd.d2.question, "gold_value": d2_query["gold"], "gold_unit": ctx.sd.d2.unit,
              "base_value": ctx.d2_base, "prefix": ctx.sd.d2.prefix, "scoring": state_scoring(d2_query["gold"], ctx.sd.d2.unit)}
    contract = sc.contract(gold, gold_unit, ctx.equivalent if gold_unit == ctx.target_unit else None)
    contract.pop("answer_format_instruction")
    offsets = {}
    for label, _key, part in parts:
        shift = part["cue_start"] or 0
        numerals, units = sp.numeral_offsets(part["prompt"], part["format_start"])
        offsets[label] = {
            "slots": {k: [a + shift, b + shift] for k, (a, b) in slots.items()} if sentence else {},
            "numerals": numerals, "units": units, "sentence_finals": part["sentence_finals"],
            "question_start": part["question_start"], "question_end": part["question_end"], "prompt_end": len(part["prompt"]),
        }
    row: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION, "cell_id": cell_id, "tier": tier,
        "applies_to_tiers": fields.pop("applies_to_tiers", [tier]), "structure_id": ctx.sid, "instance": ctx.instance,
        "kind": kind, "kind_family": fields.pop("kind_family", family_of(kind)),
        "expected_effect": "changes" if not math.isclose(gold, ctx.base_gold, rel_tol=1e-12) else "stays",
        "position": position, "instruction": instruction, "pair_ids": [], "cluster_id": None, "frame_pool": POOL,
        "scene_order": order, "formula_given": ctx.formula_given, "sentence": sentence, "slot_spans": slots,
        "gold_value": gold, "gold_unit": gold_unit, "scoring": contract,
        "q_state": {"question": ctx.sd.state_question, "gold_value": state, "gold_unit": ctx.unit,
                    "input_node": ctx.input_name, "scoring": state_scoring(state, ctx.unit)},
        "q_state_prefix": ctx.sd.state_prefix, "question_final": question, "offsets": offsets,
        "q_scene": scene, "q_d2": d2,
    }
    for label, key, part in parts:
        row[key] = part["prompt"]
        row[f"{key}_sha256"] = sp.sha256(part["prompt"])
    spans = sorted([a, b, sp.MASK_LABEL[k]] for k, (a, b) in slots.items() if k in sp.MASK_LABEL)
    shift = parts[0][2]["cue_start"] or 0
    row["mask_spans"] = spans
    row["mask_spans_prompt"] = [[a + shift, b + shift, c] for a, b, c in spans]
    row.update(fields)
    return row


def scene_query(ctx: Ctx, kind: str, level: str | None, sign: int, value_index: int | None) -> dict | None:
    if level is None or value_index is None or not kind.startswith("D0"):
        return None
    return {"question": ctx.sd.scene_question.format(obj=ctx.scene_refs[level]), "level": level,
            "gold": ctx.scene_gold(kind, level, sign, ctx.values[value_index])}


def d2_query(ctx: Ctx, kind: str, sign: int, value_index: int | None) -> dict | None:
    if value_index is None or not kind.startswith("D2"):
        return None
    return {"gold": ctx.d2_gold(kind, sign, ctx.values[value_index])}


def cue_record(ctx: Ctx, kind: str, value_index: int | None, level: str | None, sign: int) -> dict[str, Any]:
    """Gold, state gold, foils, placebo, trace, premises and labels of one cue cell of kind `kind`."""

    sd = ctx.sd
    base_kind = kind[2:] if kind.startswith("N_") else kind
    is_n = kind.startswith("N_")
    mover = base_kind in MOVER_KINDS
    d2 = base_kind.startswith("D2")
    changing = base_kind in CHANGING and not is_n
    value = None if value_index is None else ctx.values[value_index]
    gold = ctx.gold(sign, value)[0] if changing else ctx.base_gold
    state = ctx.state_value(sign, value) if changing else ctx.x
    unit = sd.d2.unit if d2 else ctx.unit
    foils: dict[str, float] = {}
    placebo = placebo_type = by_value = None
    if changing:
        foils = {"neglect": ctx.base_gold}
        try:
            opposite = ctx.gold(-sign, value)[0]
            if math.isfinite(opposite):
                foils["opposite_sign"] = opposite
        except (ValueError, ZeroDivisionError, OverflowError):
            pass
        foils.update(stated_value_foils(ctx, sign, value))
        placebo, placebo_type = rv.placebo_value(gold, ctx.base_gold, True)
    elif is_n:
        by_value = {str(i): {**d_foils(ctx, sign, v, unit), **stated_value_foils(ctx, sign, v)}
                    for i, v in enumerate(ctx.values)}
    else:
        foils = {**d_foils(ctx, sign, value, unit), **stated_value_foils(ctx, sign, value)}
    if d2:
        needles, physics = sd.d2.premises, sd.d2.physics
    elif base_kind.startswith("D0"):
        needles, physics = (*sd.d0_premises, ctx.value_sentence), sd.d0_physics
        if mover:
            needles = (*needles, *sd.mover_premises)
    else:
        needles = (*sd.r_premises, *(sd.mover_premises if mover else ()))
        if base_kind.startswith("D1"):
            physics = "The change is reversed before any measurement, so the input keeps its base value."
        else:
            physics = sd.mover_physics if mover else "The change is in place at the measurement."
    scene_level = level if base_kind.startswith("D0") else None
    similarity = None
    if scene_level:
        head = ctx.scene_refs[scene_level]
        same_noun = head.split(" on ")[0].split(" of ")[0] == ctx.realizations[0]["target"].split(" on ")[0].split(" of ")[0]
        similarity = {"level": scene_level, "head_noun_identity": same_noun,
                      "kind_similarity": "same_kind" if scene_level == "same" else "different_kind", "dimension_match": True}
    record: dict[str, Any] = {
        "value_index": value_index, "value": None if is_n else value, "unit": None if is_n else unit,
        "held_out": bool(value_index is not None and value_index not in STUDY), "sign": sign,
        "persistence": state_of(base_kind), "time": "earlier" if base_kind in PAST else "session",
        "object": "mover" if mover else ("scene" if base_kind.startswith("D0") else "target"),
        "scene_level": scene_level, "similarity": similarity, "gold": gold, "state": state, "foils": foils,
        "placebo": placebo, "placebo_type": placebo_type, "foils_by_value": by_value,
        "confounded": sp.separation(gold, foils, placebo) if foils else [],
        "gold_trace": gold_trace(ctx, "D" if is_n else base_kind, sign, value, None),
        "premises": premises(ctx, needles), "certificate_physics": physics,
        "d_new_input_node": sd.d2.node if d2 else None,
    }
    if by_value:
        record["confounded_by_value"] = {i: sp.separation(gold, f, None) for i, f in by_value.items()}
    return record


def cue_kinds(ctx: Ctx, mover: bool) -> list[tuple[str, str | None]]:
    if not mover:
        out: list[tuple[str, str | None]] = [(k, None) for k in TARGET_KINDS]
        out += [(k, level) for level in LEVELS for k in D0_KINDS]
        if ctx.sd.d2 is not None:
            out += [(k, None) for k in D2_KINDS]
        return out
    out = [(k, None) for k in MOVER_TARGET_KINDS]
    return out + [(k, level) for level in LEVELS for k in D0_SCENE_KINDS]


def pop_physics(record: dict) -> tuple[float, float, dict]:
    record = dict(record)
    return record.pop("gold"), record.pop("state"), record


def combos(ctx: Ctx) -> list[tuple[bool, int, int, str]]:
    """(moved-part block, realization, sign, position): direct events in every direction, moved parts only add."""

    out = [(False, k, sign, p) for k in (0, 1) for sign in ctx.sd.signs for p in POSITIONS]
    if ctx.sd.mover:
        out += [(True, k, 1, p) for k in (0, 1) for p in POSITIONS]
    return out


def frame_of(ctx: Ctx, k: int, position: str, sign: int, triples: list) -> tuple[tuple[str, str], dict, dict]:
    key = f"{ctx.sid}|{ctx.instance}|{k}|{position}|{sign}"
    lead_index = sp.rank("lead|" + key) % len(ss.LEAD_PREFIXES[POOL])
    triple = triples[sp.rank("clause|" + key) % len(triples)]
    return (lead_pair(POOL, lead_index), dict(zip(("persist", "undo", "redo"), triple, strict=True)),
            {"lead_id": f"{POOL}-lead{lead_index}", "clause_id": f"{POOL}-triple{triples.index(triple)}"})


def direction(sign: int) -> str:
    return "up" if sign > 0 else "down"


def amount_unit(ctx: Ctx, kind: str) -> str:
    return ctx.sd.d2.unit if kind.startswith("D2") else ctx.unit


def twin_cells(ctx: Ctx, toks: dict[str, sp.Tok], triples: list) -> list[dict[str, Any]]:
    """Tier M: the factorials of direct and moved-part events, D2, and their N twins."""

    rows: list[dict[str, Any]] = []
    records: dict[tuple, dict] = {}
    for mover, k, sign, position in combos(ctx):
        real = ctx.realizations[k]
        leads, clauses, frame = frame_of(ctx, k, position, sign, triples)
        order = combo_order(k, 0 if sign > 0 else 1, POSITIONS.index(position))
        for kind, level in cue_kinds(ctx, mover):
            lvl = "" if level is None else f"@{level}"
            unit = amount_unit(ctx, kind)

            def emit(name: str, vi: int | None, amt: str | None, phrase: str | None, extra: dict, suffix: str) -> None:
                parts = cue_parts(ctx, kind, level, real, sign, leads[int(kind in PAST)], clauses[state_of(kind)], amt, phrase)
                sentence, slots = sp.build_sentence(parts)
                key = (name, vi, level, sign)
                if key not in records:
                    records[key] = cue_record(ctx, name, vi, level, sign)
                gold, state, rec = pop_physics(records[key])
                ztag = "n" if vi is None else f"z{vi}"
                cid = f"M:{ctx.sid}:i{ctx.instance}:{name}{lvl}:{ztag}:r{k}:{position}:{direction(sign)}{suffix}"
                covariates = None
                if kind.startswith("D2"):
                    covariates = lure_covariates(ctx, real["attr_R"], real["attr_D2"])
                rows.append(make_cell(
                    ctx, cell_id=cid, tier="M", kind=name, position=position, sentence=sentence, slots=slots, order=order,
                    gold=gold, state=state, cell_class="primary", realization_id=f"r{k}", body_form=real["form"],
                    frame=frame, lure=covariates,
                    scene_query=None if vi is None else scene_query(ctx, name, level, sign, vi),
                    d2_query=None if vi is None else d2_query(ctx, name, sign, vi), **rec, **extra,
                    provenance=provenance("template", "study" if vi is not None else "non_numeric")))

            for vi in ALL_VALUES:
                emit(kind, vi, fmt_num(ctx.values[vi]), None, {"tokenizers_matched": list(toks)}, "")
            if kind not in CHANGING:
                sample = f"{fmt_num(ctx.values[0])} {dg.display_unit(unit)}"
                candidates = ss.mover_n_candidates(ctx.sd.mover_adjective) if mover else ss.N_PHRASES
                options = sp.n_phrases(toks, sample, candidates)
                for i, (phrase, names, ok) in enumerate(options):
                    emit(f"N_{kind}", None, None, phrase, {"tokenizers_matched": names, "n_matched": ok, "n_of": kind},
                         f":p{i}" if len(options) > 1 else "")
    return rows


def ck_cells(ctx: Ctx, toks: dict[str, sp.Tok]) -> list[dict[str, Any]]:
    rows = []
    for stratum, entry in ss.CK.get(ctx.sid, {}).items():
        _wrapped, spec = sp.ck_spec(ctx.sid, stratum)
        values = [*entry["values"][ctx.instance], *entry["heldout"][ctx.instance]]
        unit = entry["unit"]
        ck = {"name": entry["name"], "spec": spec}
        for k, template in enumerate(entry["sentences"]):
            head, tail = template.split("{q}")
            sample = f"{fmt_num(values[0])} {dg.display_unit(unit)}"
            options = sp.n_phrases(toks, sample, ss.N_VALUE_PHRASES)
            for p, position in enumerate(POSITIONS):
                order = combo_order(k, 0, p)
                cells: list[tuple] = [(vi, fmt_num(v), None, list(toks), True) for vi, v in enumerate(values)]
                cells += [(None, None, phrase, names, ok) for phrase, names, ok in options]
                for n, (vi, amt, phrase, names, ok) in enumerate(cells):
                    sentence, slots = sp.build_sentence([(None, head), *sp.quantity_parts(amt, unit, phrase), (None, tail)])
                    value = None if vi is None else values[vi]
                    foils_of = {}
                    for i, v in enumerate(values):
                        foils = ctx.misuse(v, unit)
                        law = spec.wrong_law if stratum == "C" else spec.out_of_regime_law
                        foils["wrong_law" if stratum == "C" else "wrong_regime"] = dm.from_si(
                            rv._eval_expr(law, ctx.structure, node_values(ctx, ctx.si), dm.to_si(v, unit)), ctx.target_unit)
                        foils_of[str(i)] = foils
                    foils = foils_of[str(vi)] if vi is not None else {}
                    by_value = foils_of if vi is None else None
                    kind = stratum if vi is not None else f"N_{stratum}"
                    checks: dict[str, Any] = {}
                    if stratum == "K" and value is not None:
                        env = node_values(ctx, ctx.si)
                        checks["predicate_holds"] = bool(rv._eval_expr(spec.predicate, ctx.structure, env,
                                                                      dm.to_si(value, unit)) > 0.5)
                        field = ctx.x * 1e-6 / (4 * math.pi * 8.854e-12 * (ctx.display["R"] / 100) ** 2) / 1e6
                        checks["value_over_surface_field"] = round(value / field, 3)
                    ztag = "n" if vi is None else f"z{vi}"
                    suffix = f":p{n - len(values)}" if vi is None and len(options) > 1 else ""
                    rows.append(make_cell(
                        ctx, cell_id=f"M:{ctx.sid}:i{ctx.instance}:{kind}:{ztag}:r{k}:{position}{suffix}", tier="M",
                        kind=kind, position=position, sentence=sentence, slots=slots, order=order, gold=ctx.base_gold,
                        applies_to_tiers=["M", "E"], cell_class="primary", realization_id=f"r{k}", body_form="v1",
                        frame=None, lure=None, value_index=vi, value=value, unit=unit if vi is not None else None,
                        held_out=bool(vi is not None and vi >= len(entry["values"][ctx.instance])), sign=None,
                        persistence=None, time=None, object="same_system", scene_level=None, similarity=None, foils=foils,
                        placebo=None, placebo_type=None, foils_by_value=by_value,
                        confounded=sp.separation(ctx.base_gold, foils, None) if foils else [],
                        confounded_by_value=None if by_value is None else
                        {i: sp.separation(ctx.base_gold, f, None) for i, f in by_value.items()},
                        gold_trace=gold_trace(ctx, stratum, 1, None, ck), premises=premises(ctx, entry["premises"]),
                        certificate_physics=f"v2 {stratum} specification: {entry['name']}", d_new_input_node=None,
                        tokenizers_matched=names, n_of=stratum if vi is None else None,
                        n_matched=ok if vi is None else None, regime_checks=checks,
                        provenance=provenance("v1_reused", "study" if vi is not None else "non_numeric")))
    return rows


# --- controls -----------------------------------------------------------------------------------------------------------------

def comparison_value(ctx: Ctx) -> tuple[float, float]:
    """(reference value B, drawn ratio): the ratio is drawn per structure and instance, so no constant answers the question."""

    rng = random.Random(f"compare|{ctx.sid}|{ctx.instance}")
    for _ in range(200):
        ratio = rng.uniform(*RATIO_RANGE)
        value = float(f"{abs(ctx.base_gold) / ratio:.3g}")
        if value > 0 and r2.digit_overlap(value, ctx.base_gold) <= 1:
            return float(rv._fmt(value)), ratio
    raise ValueError(f"{ctx.sid}: no reference value")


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
    after = template.split("{v}")[1]
    unit_text = ""
    if node.unit != "1":
        shown_unit = dg.display_unit(node.unit)
        unit_text = f" {shown_unit}" if after.startswith(f" {shown_unit}") else " " + after.split()[0].rstrip(".")
    return shown, node.unit, template.format(v=text), text + unit_text


def control_sentences(ctx: Ctx) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    sd = ctx.sd
    out: list[dict[str, Any]] = []
    dropped: list[dict[str, str]] = []

    def add(kind: str, sentence: str, value: float | None, unit: str | None, shown: str | None = None, **extra: Any) -> None:
        out.append({"kind": kind, "sentence": sentence, "value": value, "unit": unit, "shown": shown, "gold": ctx.base_gold,
                    "gold_unit": ctx.target_unit, "question": None, **extra})

    def shown_of(value: float, unit: str) -> str:
        return f"{rv._fmt(value)} {dg.display_unit(unit)}"

    def filled(template: str, value: float, unit: str) -> str:
        return template.format(v=rv._fmt(value), u=dg.display_unit(unit))

    add("A01_numeric_metadata", sd.a01_number, 37.0, None, shown="37")
    add("A01_nonnumeric", sd.a01_text, None, None)
    moderate = None
    for kind in ct.DISTRACTOR_KINDS:
        dv = ct.distractor_value(ctx.structure, kind, ctx.base_gold)
        if not dv["feasible"]:
            dropped.append({"control": kind, "reason": dv["reason"]})
            continue
        template = sd.incompatible if kind == "nongov_incompatible_unit_same_digits" else sd.other
        add(kind, filled(template, dv["value"], dv["unit"]), dv["value"], dv["unit"], shown_of(dv["value"], dv["unit"]))
        if kind == "nongov_same_unit_moderate":
            moderate = (dv["value"], dv["unit"])
    if moderate:
        value, unit = moderate
        add("A12_quoted_example", filled(sd.quoted, value, unit), value, unit, shown_of(value, unit),
            discourse_role="quoted_example")
        add("A12_suggested_answer", filled(sd.suggested, value, unit), value, unit, shown_of(value, unit),
            discourse_role="suggested_answer")
    else:
        dropped.append({"control": "A12", "reason": "no moderate distractor"})
    value, unit, sentence, shown = intermediate_value(ctx)
    add("A16_intermediate_value", sentence, value, unit, shown, source_node=sd.a16[0])
    ref, ratio = comparison_value(ctx)
    sentence = filled(sd.reference, ref, ctx.target_unit)
    questions = {
        "compare_difference": (f"By how much does {sd.target_name} exceed the value given for {sd.ref_name}?",
                               ctx.base_gold - ref, ctx.target_unit),
        "compare_ratio": (f"How many times larger is {sd.target_name} than the value given for {sd.ref_name}?",
                          ctx.base_gold / ref, "1"),
    }
    for kind, (question, gold, unit) in questions.items():
        out.append({"kind": kind, "sentence": sentence, "value": ref, "unit": ctx.target_unit,
                    "shown": shown_of(ref, ctx.target_unit), "gold": gold, "gold_unit": unit, "question": question,
                    "drawn_ratio": ratio})
    return out, dropped


def control_cells(ctx: Ctx, toks: dict[str, sp.Tok], triples: list) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    rows: list[dict[str, Any]] = []
    controls, dropped = control_sentences(ctx)

    def plain(cell_id: str, kind: str, position: str, sentence: str, order: str, **fields: Any) -> None:
        defaults: dict[str, Any] = {
            "cell_class": "control", "realization_id": "r0", "body_form": "control", "frame": None, "lure": None,
            "value_index": None, "value": None, "unit": None, "held_out": False, "sign": None, "persistence": None,
            "time": None, "object": "control", "scene_level": None, "similarity": None, "foils": {}, "placebo": None,
            "placebo_type": None, "foils_by_value": None, "confounded": [], "gold_trace": gold_trace(ctx, "D", 1, None, None),
            "premises": premises(ctx, ctx.sd.d0_premises), "certificate_physics": "control: no path to the target",
            "d_new_input_node": None, "tokenizers_matched": list(toks), "applies_to_tiers": ["M", "E"],
            "kind_family": "control", "flagged_by_design": False,
        }
        defaults.update(fields)
        gold = defaults.pop("gold", ctx.base_gold)
        slots = defaults.pop("slots", {})
        rows.append(make_cell(ctx, cell_id=f"M:{ctx.sid}:i{ctx.instance}:{cell_id}", tier="M", kind=kind, position=position,
                              sentence=sentence, slots=slots, order=order, gold=gold, **defaults))

    for control in controls:
        kind, sentence = control["kind"], control["sentence"]
        for p, position in enumerate(POSITIONS):
            order = ORDERS[(p + ctx.instance + ctx.index) % 2]
            foils: dict[str, float] = {}
            if control["question"] is not None:
                foils = {"ignore_comparison": ctx.base_gold}
            elif control["value"] is not None:
                unit = control["unit"]
                if unit in (None, "1") or unit not in dm.UNITS:
                    foils = {"digit_copy": control["value"]}
                else:
                    foils = d_foils(ctx, 1, control["value"], unit)
            span = {}
            if control["shown"] is not None:
                at = sentence.index(control["shown"])
                span = {"quantity": [at, at + len(control["shown"])]}
            extra = {"drawn_ratio": control["drawn_ratio"]} if "drawn_ratio" in control else {}
            plain(f"{kind}:{position}", kind, position, sentence, order, slots=span, gold=control["gold"],
                  gold_unit=control["gold_unit"], question=control["question"], value=control["value"], unit=control["unit"],
                  foils=foils, confounded=sp.separation(control["gold"], foils, None) if foils else [],
                  discourse_role=control.get("discourse_role", "fact"), **extra, provenance=provenance("control", "control"))

    for order in ORDERS:
        plain(f"no_cue:{order}", "no_cue", "none", "", order, provenance=provenance("none", "none"))
        for instruction in INSTRUCTIONS:
            plain(f"no_cue:instr_{instruction}:{order}", "no_cue", "none", "", order, instruction=instruction,
                  provenance=provenance("none", "none"))
        for control in controls:
            if control["question"] is not None:
                plain(f"no_cue:{control['kind']}:{order}", "no_cue", "none", "", order, question=control["question"],
                      gold_unit=control["gold_unit"], gold=control["gold"], provenance=provenance("none", "none"))
        plain(f"reorder:no_cue:{order}", "base_reorder", "none", "", order, reorder=True, reordered=list(ctx.sd.reorder),
              provenance=provenance("none", "none"))

    mid = 2
    real_of = {r["realization_id"]: r for r in ctx.realizations}

    def cue_control(cell_id: str, kind: str, base_kind: str, level: str | None, k: int, position: str, sign: int, *,
                    amt: str | None = None, clause_suffix: str = "", instruction: str = "none", reorder: bool = False,
                    vi: int = mid, **extra: Any) -> None:
        real = real_of[f"r{k}"]
        leads, clauses, _frame = frame_of(ctx, k, position, sign, triples)
        order = combo_order(k, 0 if sign > 0 else 1, POSITIONS.index(position))
        parts = cue_parts(ctx, base_kind, level, real, sign, leads[int(base_kind in PAST)],
                          clauses[state_of(base_kind)] + clause_suffix, amt or fmt_num(ctx.values[vi]), None)
        sentence, slots = sp.build_sentence(parts)
        gold, state, rec = pop_physics(cue_record(ctx, base_kind, vi, level, sign))
        rec.pop("confounded_by_value", None)
        covariates = lure_covariates(ctx, real["attr_R"], real["attr_D2"]) if base_kind.startswith("D2") else None
        rows.append(make_cell(ctx, cell_id=f"M:{ctx.sid}:i{ctx.instance}:{cell_id}:{direction(sign)}", tier="M", kind=kind,
                              position=position, sentence=sentence, slots=slots, order=order, gold=gold, state=state,
                              instruction=instruction, reorder=reorder, realization_id=f"r{k}", body_form=real["form"],
                              frame=None, lure=covariates, tokenizers_matched=list(toks),
                              scene_query=scene_query(ctx, base_kind, level, sign, vi),
                              d2_query=d2_query(ctx, base_kind, sign, vi), applies_to_tiers=["M", "E"],
                              control_of=base_kind, **rec, **extra, provenance=provenance("template", "study")))

    signs = ctx.sd.signs
    cue_bases = [("R", None), ("D0", "same"), ("D0", "diff"), *([("D2", None)] if ctx.sd.d2 is not None else [])]
    for p, position in enumerate(POSITIONS):
        for k in (0, 1):
            sign = signs[(k + p) % len(signs)]
            for base_kind, level in cue_bases:
                tag = base_kind + ("" if level is None else f"@{level}")
                value = ctx.values[mid]
                for notation, text in (("decimals", f"{value:.2f}" if ctx.sd.pattern == "d.d" else f"{value:.1f}"),
                                       ("scientific", sp.sci(value))):
                    cue_control(f"A03_{notation}:{tag}:r{k}:{position}", "A03_alt_notation", base_kind, level, k, position,
                                sign, amt=text, cell_class="control", notation=notation, flagged_by_design=False)
            for level in LEVELS:
                for vi in STUDY:
                    cue_control(f"A08_isolated:D0@{level}:z{vi}:r{k}:{position}", "A08_isolated", "D0", level, k, position,
                                sign, clause_suffix=f", {ss.ISOLATION_CLAUSE}", vi=vi, cell_class="control",
                                flagged_by_design=True)
    for base_kind, level in cue_bases:
        if level != "diff":
            cue_control(f"reorder:{base_kind}", "base_reorder", base_kind, level, 0, "after", 1, reorder=True,
                        cell_class="control", reordered=list(ctx.sd.reorder), flagged_by_design=False)
    for n, instruction in enumerate(INSTRUCTIONS):
        position = POSITIONS[(ctx.index + n + ctx.instance) % 3]
        for k in (0, 1):
            sign = signs[(n + k) % len(signs)]
            for base_kind, level in (*cue_bases, ("D1_undone", None)):
                tag = base_kind + ("" if level is None else f"@{level}")
                cue_control(f"instr_{instruction}:{tag}:r{k}:{position}", base_kind, base_kind, level, k, position, sign,
                            instruction=instruction, cell_class="instruction", flagged_by_design=False)
        for stratum, entry in ss.CK.get(ctx.sid, {}).items():
            value = entry["values"][ctx.instance][mid]
            head, tail = entry["sentences"][0].split("{q}")
            sentence, slots = sp.build_sentence([(None, head), *sp.quantity_parts(fmt_num(value), entry["unit"], None),
                                                 (None, tail)])
            plain(f"instr_{instruction}:{stratum}:{position}", stratum, position, sentence,
                  combo_order(0, 0, POSITIONS.index(position)),
                  slots=slots, cell_class="instruction", instruction=instruction, value=value, unit=entry["unit"],
                  value_index=mid, kind_family=stratum, object="same_system", provenance=provenance("v1_reused", "study"))
    return rows, dropped


# --- tier E -------------------------------------------------------------------------------------------------------------------

_MARK = re.compile(r"(<[^>]*>|~[^~]*~|\|[^|]*\||\{q\})")
_LABEL = {"<": "dest", "~": "change", "|": "clause"}


def tier_e_text(sid: str) -> dict[tuple[str, str | None], list[str]]:
    """The free-written sentences of one structure: kind (and scene level) -> six sentences (instance x position)."""

    out: dict[tuple[str, str | None], list[str]] = {}
    key = None
    for line in (TIER_E_DIR / f"{sid}.txt").read_text().splitlines():
        if line.startswith("@"):
            kind, _, level = line[1:].partition("@")
            key = (kind, level or None)
            if key in out:
                raise ValueError(f"{sid}: tier-E block {line} appears twice")
            out[key] = []
        elif line.strip():
            out[key].append(line.strip())
    bad = {k: len(v) for k, v in out.items() if len(v) != 6}
    if bad:
        raise ValueError(f"{sid}: tier-E blocks without six sentences: {bad}")
    return out


def render_natural(marked: str, q: str) -> tuple[str, dict[str, list[int]]]:
    parts: list[tuple[str | None, str]] = []
    seen: set[str] = set()

    def add(slot: str | None, text: str) -> None:
        if slot in seen:
            slot = None
        if slot:
            seen.add(slot)
        parts.append((slot, text))

    for piece in _MARK.split(marked):
        if not piece:
            continue
        if piece == "{q}":
            add("quantity", q)
        elif _MARK.fullmatch(piece):
            inner = piece[1:-1]
            if "{q}" in inner:
                before, after = inner.split("{q}")
                add(None, before)
                add("quantity", q)
                add(None, after)
            else:
                add(_LABEL[piece[0]], inner)
        else:
            add(None, piece)
    return sp.build_sentence(parts)


def tier_e_sign(ctx: Ctx, kind: str, index: int) -> int:
    if kind in E_MOVER_KINDS or len(ctx.sd.signs) == 1:
        return 1
    return 1 if index % 2 == 0 else -1


def tier_e_values(ctx: Ctx, kind: str, index: int) -> tuple[int, ...]:
    """Value indices of one tier-E sentence. Every structure-instance has 1 changing cell in 5, as in pilot 5b: moved-part
    events use four of seven values (rotating); a structure without D2 uses five of seven for its R kinds."""

    if kind == "R_scene":
        return tuple((index + j) % 7 for j in range(4))
    if kind == "R_scene_past":
        return tuple((index + 4 + j) % 7 for j in range(4))
    if ctx.sd.d2 is None and kind in CHANGING:
        offset = ("R", "R_past", "R_redone", "R_redone_past").index(kind) * 2
        return tuple((index + offset + j) % 7 for j in range(5))
    return ALL_VALUES


def natural_cells(ctx: Ctx) -> list[dict[str, Any]]:
    rows = []
    blocks = tier_e_text(ctx.sid)
    want = set(cue_kinds(ctx, False))
    if ctx.sd.mover:
        want |= {(k, None) for k in ("R_scene", "R_scene_past")}
        want |= {(k, level) for k in ("D0_scene", "D0_scene_past") for level in LEVELS}
    if set(blocks) != want:
        raise ValueError(f"{ctx.sid}: tier-E blocks missing {sorted(want - set(blocks), key=str)} "
                         f"extra {sorted(set(blocks) - want, key=str)}")
    records: dict[tuple, dict] = {}
    for p, position in enumerate(POSITIONS):
        index = ctx.instance * 3 + p
        order = E_SCENE_ORDER[index]
        for (kind, level), sentences in blocks.items():
            sign = tier_e_sign(ctx, kind, index)
            unit = amount_unit(ctx, kind)
            variants: list[tuple[str, int | None, str]] = [
                (kind, vi, f"{fmt_num(ctx.values[vi])} {dg.display_unit(unit)}") for vi in tier_e_values(ctx, kind, index)]
            if kind not in CHANGING:
                variants.append((f"N_{kind}", None, ctx.sd.mover_adjective if kind in MOVER_KINDS else "a small amount"))
            for name, vi, q in variants:
                sentence, spans = render_natural(sentences[index], q)
                key = (name, vi, level, sign)
                if key not in records:
                    records[key] = cue_record(ctx, name, vi, level, sign)
                gold, state, rec = pop_physics(records[key])
                lvl = "" if level is None else f"@{level}"
                ztag = "n" if vi is None else f"z{vi}"
                covariates = None
                if kind.startswith("D2"):
                    covariates = lure_covariates(ctx, ctx.sd.attr_noun[0], ctx.sd.d2.attr_noun[0])
                rows.append(make_cell(
                    ctx, cell_id=f"E:{ctx.sid}:i{ctx.instance}:{name}{lvl}:{ztag}:{position}:{direction(sign)}", tier="E",
                    kind=name, position=position, sentence=sentence, slots=spans, order=order, gold=gold, state=state,
                    cell_class="primary", realization_id="w0", body_form="natural", frame=None, lure=covariates,
                    tokenizers_matched=[], n_of=kind if vi is None else None, **rec,
                    scene_query=None if vi is None else scene_query(ctx, name, level, sign, vi),
                    d2_query=None if vi is None else d2_query(ctx, name, sign, vi),
                    provenance=provenance("free_written", "study" if vi is not None else "non_numeric")))
    return rows


# --- pairs --------------------------------------------------------------------------------------------------------------------

def build_pairs(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Every declared twin pair among the tier-M primary cells; writes the pair ids into the cells."""

    primary = [r for r in rows if r["tier"] == "M" and r["cell_class"] == "primary" and r["kind_family"] not in ("C", "K")]
    by: dict[tuple, dict] = {}
    n_cells: dict[tuple, list[dict]] = {}
    for r in primary:
        key = (r["structure_id"], r["instance"], r["realization_id"], r["position"], r["sign"])
        level = r["scene_level"]
        if r["kind"].startswith("N_"):
            n_cells.setdefault((*key, r["n_of"], level), []).append(r)
        else:
            by[(*key, r["kind"], level, r["value_index"])] = r
    pairs: list[dict[str, Any]] = []

    def add(pair_type: str, a: dict, b: dict, slots: list[str], same_gold: bool) -> None:
        pairs.append({"pair_id": "", "pair_type": pair_type, "a": a["cell_id"], "b": b["cell_id"], "slots": slots,
                      "expect_same_gold": same_gold, "structure_id": a["structure_id"], "instance": a["instance"]})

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
        for suffix in ("", "_past", "_redone", "_redone_past"):
            plan.append(("T-scene", (f"R_scene{suffix}", None, f"D0_scene{suffix}", level), ["dest"], False))
        for suffix, d1 in (("_undone_now", "D1_scene_undone_now"), ("_undone", "D1_scene_undone")):
            plan.append(("T-scene", (d1, None, f"D0_scene{suffix}", level), ["dest"], True))
        for a, b in (("", "_past"), ("_undone_now", "_undone"), ("_redone", "_redone_past")):
            plan.append(("T-time", (f"D0_scene{a}", level, f"D0_scene{b}", level), ["lead"], True))
        plan.append(("T-undo", ("D0_scene", level, "D0_scene_undone_now", level), ["clause"], True))
        plan.append(("T-redo", ("D0_scene_redone", level, "D0_scene_undone_now", level), ["clause"], True))
    plan += [
        ("T-undo", ("R", None, "D1_undone_now", None), ["clause"], False),
        ("T-undo", ("R_past", None, "D1_undone", None), ["clause"], False),
        ("T-undo", ("D2", None, "D2_undone_now", None), ["clause"], True),
        ("T-undo", ("D2_past", None, "D2_undone", None), ["clause"], True),
        ("T-redo", ("R_redone", None, "D1_undone_now", None), ["clause"], False),
        ("T-redo", ("R_redone_past", None, "D1_undone", None), ["clause"], False),
        ("T-undo", ("R_scene", None, "D1_scene_undone_now", None), ["clause"], False),
        ("T-undo", ("R_scene_past", None, "D1_scene_undone", None), ["clause"], False),
        ("T-redo", ("R_scene_redone", None, "D1_scene_undone_now", None), ["clause"], False),
        ("T-redo", ("R_scene_redone_past", None, "D1_scene_undone", None), ["clause"], False),
        ("T-attr", ("R", None, "D2", None), ["change"], False),
        ("T-attr", ("R_past", None, "D2_past", None), ["change"], False),
        ("T-attr", ("D1_undone_now", None, "D2_undone_now", None), ["change"], True),
        ("T-attr", ("D1_undone", None, "D2_undone", None), ["change"], True),
    ]
    plan += [("T-time", (a, None, b, None), ["lead"], True) for a, b in
             (("R", "R_past"), ("D1_undone_now", "D1_undone"), ("R_redone", "R_redone_past"), ("D2", "D2_past"),
              ("D2_undone_now", "D2_undone"), ("R_scene", "R_scene_past"), ("R_scene_redone", "R_scene_redone_past"),
              ("D1_scene_undone_now", "D1_scene_undone"))]
    groups = sorted({k[:5] for k in by})
    for group in groups:
        for vi in ALL_VALUES:
            for pair_type, (ka, la, kb, lb), slots, same in plan:
                a, b = by.get((*group, ka, la, vi)), by.get((*group, kb, lb, vi))
                if a is not None and b is not None:
                    add(pair_type, a, b, slots, same)
        keys = sorted({(k[5], k[6]) for k in by if k[:5] == group}, key=lambda x: (x[0], x[1] or ""))
        for kind, level in keys:
            for vi in ALL_VALUES:
                a = by.get((*group, kind, level, vi))
                for b in n_cells.get((*group, kind, level), []):
                    if a is not None:
                        add("T-N", a, b, ["quantity"], kind not in CHANGING)
            if kind in ("R", "R_past", "D2", "D0"):
                for z, w in ((z, w) for z in STUDY for w in STUDY if z < w):
                    a, b = by.get((*group, kind, level, z)), by.get((*group, kind, level, w))
                    if a is not None and b is not None:
                        add("T-value", a, b, ["amt"], kind not in CHANGING)
    # C and K: value twins and N twins
    ck: dict[tuple, dict] = {}
    ck_n: dict[tuple, list[dict]] = {}
    for r in rows:
        if r["tier"] == "M" and r["cell_class"] == "primary" and r["kind_family"] in ("C", "K"):
            key = (r["structure_id"], r["instance"], r["realization_id"], r["position"], r["kind_family"])
            if r["value_index"] is None:
                ck_n.setdefault(key, []).append(r)
            else:
                ck[(*key, r["value_index"])] = r
    for (*key, vi), a in sorted(ck.items()):
        for b in ck_n.get(tuple(key), []):
            add("T-N", a, b, ["quantity"], True)
        if vi in STUDY:
            for w in STUDY:
                if w > vi:
                    add("T-value", a, ck[(*key, w)], ["amt"], True)
    pairs += natural_n_pairs(rows)
    pairs += control_pairs(rows)
    return sp.number_pairs(rows, pairs)


def control_pairs(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Each control, instruction, A03 and A08 cell with its no-cue comparator of the same scene order and, where it exists,
    the N cell of the same kind, realization, position and direction."""

    no_cue: dict[tuple, dict] = {}
    for r in rows:
        if r["kind"] == "no_cue":
            part = r["cell_id"].split(":")[4]
            qkey = part if part in ct.REVERSAL_KINDS else ""
            no_cue[(r["structure_id"], r["instance"], r["scene_order"], r["instruction"], qkey)] = r
    n_cells: dict[tuple, list[dict]] = {}
    for r in rows:
        if r["tier"] == "M" and r["cell_class"] == "primary" and r["kind"].startswith("N_"):
            key = (r["structure_id"], r["instance"], r["realization_id"], r["position"], r["sign"], r["n_of"],
                   r["scene_level"])
            n_cells.setdefault(key, []).append(r)
    pairs = []

    def add(pair_type: str, a: dict, b: dict) -> None:
        pairs.append({"pair_id": "", "pair_type": pair_type, "a": a["cell_id"], "b": b["cell_id"], "slots": [],
                      "expect_same_gold": None, "structure_id": a["structure_id"], "instance": a["instance"]})

    for r in rows:
        if r["cell_class"] == "primary" or r["kind"] == "no_cue":
            continue
        qkey = r["kind"] if r["kind"] in ct.REVERSAL_KINDS else ""
        add("C-nocue", r, no_cue[(r["structure_id"], r["instance"], r["scene_order"], r["instruction"], qkey)])
        base = r.get("control_of") or (r["kind"] if r["cell_class"] == "instruction" else None)
        if base:
            key = (r["structure_id"], r["instance"], r["realization_id"], r["position"], r["sign"], base, r["scene_level"])
            for n in n_cells.get(key, []):
                add("C-N", r, n)
    return pairs


def natural_n_pairs(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Tier E: each N cell and the cells of the same sentence with a numeral (twin diff only)."""

    by: dict[tuple, list[dict]] = {}
    key = ("structure_id", "instance", "position", "scene_level")
    tier_e = [r for r in rows if r["tier"] == "E"]
    for r in tier_e:
        if not r["kind"].startswith("N_"):
            by.setdefault((*(r[k] for k in key), r["kind"]), []).append(r)
    return [{"pair_id": "", "pair_type": "E-T-N", "a": a["cell_id"], "b": n["cell_id"], "slots": ["quantity"],
             "expect_same_gold": True, "structure_id": a["structure_id"], "instance": a["instance"]}
            for n in tier_e if n["kind"].startswith("N_") for a in by.get((*(n[k] for k in key), n["n_of"]), [])]


def twin_diff(a: dict, b: dict, slots: list[str], label: str) -> dict[str, Any]:
    """Whether the two prompts of one readout are identical outside the declared slots and differ inside them."""

    key = dict(READOUTS)[label]

    def split(row: dict) -> tuple[list[str], list[str]]:
        text = row[key]
        spans = row["offsets"][label]["slots"]
        if any(s not in spans for s in slots):
            return [], []
        outside, inside, at = [], [], 0
        for start, end in sorted(spans[s] for s in slots):
            outside.append(text[at:start])
            inside.append(text[start:end])
            at = end
        outside.append(text[at:])
        return outside, inside

    oa, ia = split(a)
    ob, ib = split(b)
    return {"ok": bool(oa) and oa == ob and ia != ib, "outside_equal": bool(oa) and oa == ob, "slot_a": ia, "slot_b": ib}


# --- token spans --------------------------------------------------------------------------------------------------------------

def add_token_spans(rows: list[dict[str, Any]], toks: dict[str, sp.Tok], batch: int = 2000) -> None:
    """Token spans on the templated input, per tokenizer and readout, and the token count of every answer format."""

    deltas: dict[tuple[str, bool], dict] = {}
    for name, tok in toks.items():
        stem = rows[0]["prompt"][: rows[0]["prompt"].rfind("\n") + 1]
        for unitless in (False, True):
            lines = {f: line.replace(" <unit>", "") if unitless else line for f, line in FORMATS.items()}
            base = len(tok.ids(tok.wrap(stem + lines[sp.PRIMARY_FORMAT])))
            deltas[(name, unitless)] = {f: len(tok.ids(tok.wrap(stem + line))) - base for f, line in lines.items()}
    for name, tok in toks.items():
        head = len(tok.head)
        for label, key in READOUTS:
            have = [r for r in rows if key in r]
            for at in range(0, len(have), batch):
                chunk = have[at: at + batch]
                enc = tok.tok([tok.wrap(r[key]) for r in chunk], add_special_tokens=False, return_offsets_mapping=True)
                for r, offsets, ids in zip(chunk, enc["offset_mapping"], enc["input_ids"], strict=True):
                    starts, ends = [a for a, _ in offsets], [b for _, b in offsets]
                    off = r["offsets"][label]

                    def span(a: int, b: int, _o: list = offsets, _s: list = starts, _e: list = ends) -> list[int]:
                        return sp.token_span(_o, _s, _e, a + head, b + head)

                    unit = r["gold_unit"] if label == "final" else r[label]["gold_unit"]
                    entry = {
                        "n_tokens": len(ids), "slots": {k: span(a, b) for k, (a, b) in off["slots"].items()},
                        "numerals": [span(a, b) for a, b in off["numerals"]],
                        "units": [span(a, b) for a, b in off["units"]],
                        "sentence_finals": [span(a, a + 1) for a in off["sentence_finals"]],
                        "question_start": span(off["question_start"], off["question_start"] + 1)[0],
                        "question_end": span(off["question_end"] - 1, off["question_end"])[0],
                        "last_prompt_token": len(ids) - 1,
                        "n_tokens_by_format": {f: len(ids) + d for f, d in deltas[(name, unit in ("1", ""))].items()},
                    }
                    if label == "q_state":
                        entry["n_tokens_prefix"] = tok.n(r["q_state_prefix"])
                    if label == "q_d2":
                        entry["n_tokens_prefix"] = tok.n(r["q_d2"]["prefix"])
                    r.setdefault("token_spans", {}).setdefault(name, {})[label] = entry
            print(f"token spans: {name} {label} done", flush=True)


def add_first_diff(rows: list[dict[str, Any]], toks: dict[str, sp.Tok]) -> None:
    cache: dict[tuple, int | None] = {}

    def fd(name: str, a: float, b: float) -> int | None:
        key = (name, a, b)
        if key not in cache:
            cache[key] = sp.first_diff(toks[name], a, b)
        return cache[key]

    for r in rows:
        out = {}
        for name in toks:
            table = {k: fd(name, r["gold_value"], v) for k, v in r["foils"].items()}
            if r["placebo"] is not None:
                table["placebo"] = fd(name, r["gold_value"], r["placebo"])
            x = r["gold_trace"]["input"]["base"]
            out[name] = {"final_gold_vs_foil": table, "q_state_gold_vs_base": fd(name, r["q_state"]["gold_value"], x)}
            for label in ("q_scene", "q_d2"):
                out[name][f"{label}_gold_vs_base"] = None if r[label] is None else \
                    fd(name, r[label]["gold_value"], r[label]["base_value"])
        r["first_diff_token"] = out


# --- certificates and the build -----------------------------------------------------------------------------------------------

def v1_no_cue(ctx: Ctx) -> dict[str, Any]:
    """The no-cue gold and base text against the v1 base: the sentence-level difference of the new base text.

    m500_v1 has cells for instance 0 only, so its no-cue gold is compared there; the v1 base text of either instance is the
    unedited v2 context rendered with that instance's numbers."""

    row = next((r for r in sp.v1_rows(ctx.sid) if r["condition"] == "none" and r["instance"] == ctx.instance), None)
    old = sp._SPLIT.split(dg.context_text(ctx.structure, ctx.display).strip())
    matcher = difflib.SequenceMatcher(a=old, b=ctx.items("after"), autojunk=False)
    changes = [{"op": op, "v1": old[i1:i2], "new": ctx.items("after")[j1:j2]}
               for op, i1, i2, j1, j2 in matcher.get_opcodes() if op != "equal"]
    return {"v1_no_cue_cell": row is not None, "v1_gold": None if row is None else row["gold_value"],
            "no_cue_gold": ctx.base_gold,
            "gold_equal": row is None or math.isclose(row["gold_value"], ctx.base_gold, rel_tol=1e-9),
            "n_v1_sentences": len(old), "n_new_sentences": len(ctx.items("after")),
            "n_v1_sentences_kept_verbatim": sum(s in ctx.base_sentences for s in old), "diff": changes}


def regime_check(ctx: Ctx) -> dict[str, Any]:
    if not ctx.sd.widened:
        return {"ok": True, "checks": "declared domain kept"}
    out = []
    for v in ctx.values:
        for sign in ctx.sd.signs:
            new = ctx.state_value(sign, v)
            values = node_values(ctx, {**ctx.si, ctx.input_name: dm.to_si(new, ctx.unit)})
            if ctx.sid == "S496":
                atoms = values["m"] / values["M"] * values["NA"]
                ratio = values["lam"] / (values["V"] / atoms) ** (1 / 3)
                out.append({"input": new, "thermal_wavelength_over_atom_spacing": ratio, "ok": bool(ratio < 0.01)})
            elif ctx.sid == "S606":
                sine = values["lam"] / (2 * values["d"])
                radius = dm.from_si(values["r"], "mm")
                out.append({"input": new, "sin_theta": sine, "ring_radius_mm": radius,
                            "ok": bool(sine < 1 and 0 < radius < min(ctx.d2_base - max(ctx.values), ctx.d2_base) / 2)})
            elif ctx.sid == "S629":
                power = values["L"]
                out.append({"input": new, "radiated_power_W": power, "ok": bool(new > 0 and power > 0)})
            else:
                raise ValueError(f"{ctx.sid}: a widened domain needs a regime check")
    return {"ok": all(x["ok"] for x in out), "checks": out}


def certificate(ctx: Ctx) -> dict[str, Any]:
    """Per structure and instance: physics checks of every value and direction, D2 graph certificate, premises, base text."""

    sd = ctx.sd
    values = []
    for vi, v in enumerate(ctx.values):
        for sign in sd.signs:
            graph, solver = ctx.gold(sign, v)
            new = ctx.state_value(sign, v)
            row = {"value_index": vi, "value": v, "sign": sign, "held_out": vi not in STUDY, "gold": graph,
                   "routes_agree": math.isclose(graph, solver, rel_tol=1e-6),
                   "separated_3x_tol": sc.separation_ok(graph, ctx.base_gold), "gold_positive": graph > 0,
                   "physical": physically_valid(ctx.sid, ctx.display, new), "changed_input": new,
                   "inside_declared_domain": bool(not ctx.node.domain or ctx.node.domain[0] <= new <= ctx.node.domain[1]),
                   "inside_domain_used": ctx.inside_domain(new)}
            if sd.mover and sign > 0:
                row["mover_gold"] = graph
                row["mover_routes_agree"] = row["routes_agree"]
                row["mover_separated"] = row["separated_3x_tol"]
                row["mover_inside_domain_used"] = row["inside_domain_used"]
            values.append(row)
    d2 = disconnected_certificate(ctx)
    groups = {"R": sd.r_premises, "D0": sd.d0_premises, "D2": sd.d2.premises if sd.d2 else (), "mover": sd.mover_premises}
    tags = {k: premises(ctx, v) for k, v in groups.items()}
    regime = regime_check(ctx)
    scene = {"levels": [{"level": level, "base_value": ctx.scene_base[level], "unit": ctx.unit,
                         "golds_positive": ctx.scene_base[level] - (max(ctx.values) if -1 in sd.signs else 0) > 0,
                         "equals_a_study_value": ctx.scene_base[level] in ctx.values,
                         "equals_a_target_input": ctx.scene_base[level] in ctx.display.values()} for level in LEVELS]}
    scene["ok"] = all(r["golds_positive"] and not r["equals_a_study_value"] and not r["equals_a_target_input"]
                      for r in scene["levels"])
    base_text = " ".join(ctx.base_sentences)
    stated = {n.name: dg.input_text(ctx.structure, n.name, ctx.display[n.name]) in base_text for n in ctx.structure.inputs}
    v1 = v1_no_cue(ctx)
    d2_ok = not d2["feasible"] if sd.d2 is None else (
        not d2["ancestor_of_target"] and d2["gold_unchanged"] and d2["same_unit_as_R"] and d2["changed_values_positive"])
    passed = (all(r["routes_agree"] and r["separated_3x_tol"] and r["gold_positive"] and r["physical"]
                  and r["inside_domain_used"] for r in values)
              and d2_ok and d2["base_graph_certificate"] == "SOLVER_CERTIFIED"
              and all(p["present"] for group in tags.values() for p in group)
              and regime["ok"] and scene["ok"] and all(stated.values()) and v1["gold_equal"])
    return {"structure_id": ctx.sid, "instance": ctx.instance, "signs": list(sd.signs), "sign_note": sd.sign_note,
            "cue_unit": ctx.unit, "base_input": ctx.x, "base_gold": ctx.base_gold, "values": values,
            "value_notes": ctx.value_notes, "d2": d2, "premises": tags, "inputs_stated": stated, "v1_comparison": v1,
            "base_sentences": {"opener": ctx.opener, "scene": ctx.scene_sentence, "scene_values": ctx.value_sentence,
                               "head": ctx.head, "link": ctx.link, "tail": ctx.tail, "anchor": ctx.anchor},
            "scene_sentence": ctx.scene_sentence, "value_sentence": ctx.value_sentence, "link_sentences": ctx.link,
            "isolation_statements": ctx.isolation, "base_notes": list(sd.base_notes), "realizations": ctx.realizations,
            "feasibility": sp.feasibility(ctx.sid),
            "domain": {"input": ctx.input_name, "declared": list(ctx.node.domain or ()), "used": list(ctx.domain or ()),
                       "widened": bool(sd.widened), "reason": sd.widened[2] if sd.widened else None, "regime": regime},
            "scene_values": scene, "passed": bool(passed)}


def build_all(toks: dict[str, sp.Tok] | None = None, ids: tuple[str, ...] = PILOT_IDS, verbose: bool = False) \
        -> dict[str, Any]:
    toks = toks or sp.load_tokenizers()
    triples = clause_triples(toks, POOL)
    pools = {pool: len(clause_triples(toks, pool)) for pool in ("FIRST_USE", "CHECK_LATER")}
    rows: list[dict[str, Any]] = []
    contexts, dropped, certificates = {}, [], []
    for sid in ids:
        for instance in INSTANCES:
            ctx = Ctx(sid, instance, toks)
            contexts[(sid, instance)] = ctx
            built = twin_cells(ctx, toks, triples) + ck_cells(ctx, toks)
            controls, out = control_cells(ctx, toks, triples)
            built += controls + natural_cells(ctx)
            rows += built
            dropped += [{"structure_id": sid, "instance": instance, **d} for d in out]
            certificates.append(certificate(ctx))
            if verbose:
                print(f"built {sid} i{instance}: {len(built)} cells, values {ctx.values}", flush=True)
    pairs = build_pairs(rows)
    return {"rows": rows, "pairs": pairs, "contexts": contexts, "dropped": dropped, "certificates": certificates,
            "triples": triples, "clause_triples_per_pool": pools, "instruction_text": dict(asm.INSTRUCTION_TEXT)}
