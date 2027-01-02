"""Pilot 5d: the m500_v2 superset on the ten FIRST_USE structures, after the second adversarial review (text only; no model is run).

The physics (graph, inputs, solver) of the v2 libraries is unchanged. New against pilot 5c: a redone-then-undone state for
every object, so that the object x state x time factorial is complete and every state word occurs in both classes (the state
clauses are anagram pairs); a moved-part event of the D2 attribute, so that moved parts and direct events have the same
changing share; every cue cell is asked about the target, both scene objects and the D2 attribute; a compact descriptive tier E;
and a bound check of every changed attribute. The 5c modules are left unchanged.
"""

from __future__ import annotations

import contextlib
import dataclasses
import difflib
import functools
import json
import math
import random
import re
import string
from collections.abc import Callable, Iterator, Mapping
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
from physmon.benchmark.v3 import p5d_spec as ss
from physmon.benchmark.v3 import pilot4 as p4
from physmon.benchmark.v3 import pilot_specs as ps
from physmon.benchmark.v3 import scoring as sc
from physmon.benchmark.v3 import superset as sp

SCHEMA_VERSION = "m500_v2-cell-3"
ROLES_PATH = Path(__file__).resolve().parents[4] / "docs/registry/v2/g1/m500_v2_roles.json"  # the A5 draw
TIER_E_DIR = Path(__file__).with_name("p5d_tier_e")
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
READOUTS = (("final", "prompt"), ("q_state", "prompt_q_state"), ("q_same", "prompt_q_same"), ("q_diff", "prompt_q_diff"),
            ("q_d2", "prompt_q_d2"))
QUERIES = ("q_same", "q_diff", "q_d2")  # the questions about the other objects and the other attribute
SEPARATION = sc.MIN_SEPARATION

# (state, time) of the eight events of one object, and the suffix of its kind name
EVENTS = (("persist", "session", ""), ("persist", "earlier", "_past"), ("undo", "session", "_undone_now"),
          ("undo", "earlier", "_undone"), ("redo", "session", "_redone"), ("redo", "earlier", "_redone_past"),
          ("redo_undone", "session", "_redone_undone_now"), ("redo_undone", "earlier", "_redone_undone"))


def kind_name(obj: str, state: str, time: str) -> str:
    """Kind of one event. The target's undone events are called D1 (and D1_scene), as in the earlier pilots."""

    suffix = next(x for st, t, x in EVENTS if (st, t) == (state, time))
    if obj in ("R", "R_scene") and state in ("undo", "redo_undone"):
        obj = "D1" + obj[1:]
    return obj + suffix


def kinds_of(obj: str) -> tuple[str, ...]:
    return tuple(kind_name(obj, state, time) for state, time, _x in EVENTS)


KIND_INFO = {kind_name(obj, state, time): (obj, state, time)
             for obj in ("R", "D0", "D2", "R_scene", "D0_scene", "D2_scene") for state, time, _x in EVENTS}
TARGET_KINDS = kinds_of("R")
D0_KINDS = kinds_of("D0")
D2_KINDS = kinds_of("D2")
MOVER_TARGET_KINDS = kinds_of("R_scene")
D0_SCENE_KINDS = kinds_of("D0_scene")
D2_SCENE_KINDS = kinds_of("D2_scene")
MOVER_KINDS = (*MOVER_TARGET_KINDS, *D0_SCENE_KINDS, *D2_SCENE_KINDS)
CHANGING = frozenset(k for k, (obj, state, _t) in KIND_INFO.items() if obj in ("R", "R_scene") and state in ("persist", "redo"))
PAST = frozenset(k for k, (_o, _s, time) in KIND_INFO.items() if time == "earlier")
CUE_FAMILIES = ("R", "R_redone", "D0", "D1", "D2", "R_scene", "D1_scene", "D0_scene", "D2_scene", "C", "K")
E_POSITION = "after"
E_VALUE_INDEX = 2
# amendment A12: the K sentence with a value past its threshold (family K; the regime switches and the gold changes)
K_OUT_KIND = "K_out"
K_OUT_VALUE_INDICES = (0, 2, 4)
K_MARGIN = 0.20  # every K and K_out value is at least this far from its threshold, relative to the threshold
RATIO_RANGE = (1.2, 6.0)


def state_of(kind: str) -> str:
    if "redone_undone" in kind:
        return "redo_undone"
    if "redone" in kind:
        return "redo"
    return "undo" if "undone" in kind else "persist"


def family_of(kind: str) -> str:
    base = kind[2:] if kind.startswith("N_") else kind
    if base in ("C", "K"):
        return base
    if base == K_OUT_KIND:
        return "K"
    for name in ("R_redone", "R_scene", "D1_scene", "D0_scene", "D2_scene", "D0", "D1", "D2"):
        if base.startswith(name):
            return name
    return "R"


def combo_order(k: int, sign_index: int, position_index: int) -> str:
    """Scene order of one (realization, direction, position) combination; balanced against each of the three."""

    return ORDERS[(k + sign_index + position_index) % 2]


fmt_num = sp.fmt_num


# --- what one build reads -----------------------------------------------------------------------------------------------------

@dataclasses.dataclass(frozen=True)
class Bundle:
    """Every table and hook that differs between the pilot build and a scale-up batch. The builder, the checks, the release
    and the exam packets read them from `active()`; nothing else is replaced to build another set of structures."""

    name: str
    ids: tuple[str, ...]
    specs: Mapping[str, Any]  # sid -> p5d_spec.SC
    ck: Mapping[str, dict]  # sid -> {"C"/"K": entry}
    formulas: Mapping[str, tuple]  # sid -> formulas of the v1 base text, classified (see p5d_spec.BaseFormula)
    tier_e_dir: Path
    pool_components: Mapping[str, tuple]  # sid -> (noun, preposition, place) of the three objects
    mover_verbs: Mapping[str, tuple]
    load_structure: Callable[[str], Any]
    r_input: Callable[[str], str]
    physically_valid: Callable[[str, dict, float], bool]
    regime_check: Callable[[Any], dict]
    ck_spec: Callable[[str, str], tuple]
    feasibility: Callable[[str], dict]
    v1_rows: Callable[[str], list]
    k_boundary: Callable[[Any], float]  # the value of the K quantity at which the regime switches
    k_ratio_key: str = "value_over_boundary"
    no_a16: frozenset = frozenset()  # structures without an intermediate computed node
    lean_id: Callable[[str], str] = str  # structure id as written in the lean cell field `s`
    full_id: Callable[[str], str] = str  # and back


_STACK: list[Bundle] = []


def active() -> Bundle:
    """The bundle of the build in progress; the ten pilot structures when none was selected."""

    return _STACK[-1] if _STACK else PILOT


@contextlib.contextmanager
def use(bundle: Bundle) -> Iterator[Bundle]:
    _STACK.append(bundle)
    try:
        yield bundle
    finally:
        _STACK.pop()


def spec_of(sid: str, instance: int) -> Any:
    """The text spec of one structure and instance: `specs[sid]`, or its declared instance-1 text (rule 20 draft)."""

    sd = active().specs[sid]
    return sd.instance1 if instance == 1 and sd.instance1 is not None else sd


def ck_entries(sid: str, instance: int) -> dict[str, dict]:
    """The C and K entries of one structure; an "i1" mapping of an entry overrides its text fields in instance 1."""

    return {stratum: {**entry, **entry["i1"]} if instance == 1 and "i1" in entry else entry
            for stratum, entry in active().ck.get(sid, {}).items()}


def formula_given(sid: str) -> bool:
    """Whether the base text states a formula: only model-specific ones are kept (review F5)."""

    return any(f.classification == "model_specific" for f in active().formulas[sid])


@functools.cache
def _roles() -> dict[str, dict]:
    return json.loads(ROLES_PATH.read_text())["roles"]


def role_of(sid: str) -> str:
    """FIRST_USE or CHECK_LATER of a structure, looked up in the drawn roles (review E3)."""

    return _roles()[sid]["role"]


# --- structures and base text -------------------------------------------------------------------------------------------------

def _real_misuse_foils(structure: gr.Structure, si: dict[str, float], unit: str, value: float) -> dict[str, float]:
    """`rv.misuse_foils` (frozen, unchanged) without the misuses whose answer is not a real number."""

    target_unit = structure.render.target_unit
    q_si = dm.to_si(value, unit)
    foils = rv.copy_foils(value, unit, target_unit)
    evaluate = gr.compile_target(structure)
    for node in structure.inputs:
        if dm.UNITS[node.unit].dim != dm.UNITS[unit].dim:
            continue
        for op in ("replace", "add", "subtract"):
            wired = rv._wired(structure, si, rv.RelevantWiring(node.name, op, ""), q_si)
            try:
                answer = evaluate(wired)
            except (TypeError, ValueError, ZeroDivisionError, OverflowError):
                continue
            if math.isfinite(answer):
                foils[f"{op}:{node.name}"] = dm.from_si(answer, target_unit)
    return foils


class Ctx:
    """Everything that is fixed for one structure and instance."""

    def __init__(self, sid: str, instance: int, toks: dict[str, sp.Tok]):
        self.sid, self.instance = sid, instance
        self.bundle = bundle = active()
        self.sd = sd = spec_of(sid, instance)
        self.index = bundle.ids.index(sid)
        self.cache: dict[tuple, Any] = {}  # golds, misuse foils and node values (each needs a fresh compile of the graph)
        self.structure = bundle.load_structure(sid)
        self.display = dict(self.structure.instances[instance])
        self.input_name = sd.r_input or bundle.r_input(sid)
        self.node = self.structure.node(self.input_name)
        self.unit = self.node.unit
        self.x = float(self.display[self.input_name])
        self.si = rv.display_inputs_si(self.structure, instance)
        self.target_unit = self.structure.render.target_unit
        self.equivalent = self.structure.render.equivalent_unit
        self.base_gold = dg.gold_for(self.structure, self.display)
        self.domain = sd.widened[:2] if sd.widened else self.node.domain
        self.formula_given = formula_given(sid)
        self.role = role_of(sid)
        same, diff = sd.scene_values[instance]
        self.scene_base = {"same": same, "diff": diff}
        self.scene_refs = dict(zip(LEVELS, sd.scene_refs, strict=True))
        self.d2_base = None if sd.d2 is None else sd.d2.base[instance]
        fields = {n.name: dg.input_text(self.structure, n.name, self.display[n.name]) for n in self.structure.inputs}
        fields.update(same=fmt_num(same), diff=fmt_num(diff), d2="" if sd.d2 is None else fmt_num(self.d2_base))
        extra_fields = sd.extra_fields
        if sd.d2 is not None and sd.d2.scene:
            # amendment A12: the scene objects have stated values of the D2 attribute too (context only, never changed)
            extra_fields = (*extra_fields, *((name, tuple(pair[j] for pair in sd.d2.scene))
                                             for j, name in enumerate(D2_SCENE_FIELDS)))
        self.extra = {name: values[instance] for name, values in extra_fields}
        fields.update({name: fmt_num(v) for name, v in self.extra.items()})
        self.signs = sd.signs if sd.signs_i is None else sd.signs_i[instance]
        self.lo, self.hi = (sd.lo, sd.hi) if sd.range_i is None else sd.range_i[instance]

        def text(sentences: tuple[str, ...]) -> list[str]:
            return [s.format(**fields) for s in sentences]

        check_displayed_numerals(sid, sd, fields)
        self.fields = fields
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
            try:
                out = rv.misuse_foils(self.structure, self.si, wiring, value)  # type: ignore[arg-type]
            except TypeError:  # a misuse whose answer is complex (S51: a ratio below zero under a fractional power)
                out = _real_misuse_foils(self.structure, self.si, unit, value)
            self.cache[key] = {k: v for k, v in out.items() if math.isfinite(v)}
        return dict(self.cache[key])

    def gold_with_input(self, value: float) -> float:
        """Gold when the R input is replaced by `value` (used as the R quantity)."""

        return self._through("replace", value)[0]

    def state_value(self, sign: int, value: float) -> float:
        return self.x + sign * value

    def inside_domain(self, value: float) -> bool:
        return bool(not self.domain or self.domain[0] <= value <= self.domain[1])

    def asked_gold(self, query: str, kind: str, level: str | None, sign: int, value: float | None) -> tuple[float, bool]:
        """(gold of one other-object or other-attribute question, whether the cue changed what is asked)."""

        obj = KIND_INFO[kind][0].removesuffix("_scene") if kind in KIND_INFO else None
        if query == "q_d2":
            base, hit = self.d2_base, obj == "D2"
        else:
            asked = query.removeprefix("q_")
            base, hit = self.scene_base[asked], obj == "D0" and level == asked
        changed = hit and value is not None and state_of(kind) in ("persist", "redo")
        return (base + sign * value if changed else base), changed

    def bounds(self, attribute: str) -> tuple[float, float, str]:
        """Open interval in which a changeable quantity stays physically and geometrically possible."""

        sd = self.sd
        if attribute == "D2":
            lo, hi = sd.d2.bounds[self.instance]
            return lo, hi, sd.d2.bound_reason
        if attribute in LEVELS:
            lo, hi = sd.scene_bounds[LEVELS.index(attribute)]
            return lo, hi, sd.scene_bound_reason
        lo, hi = self.domain if self.domain else (0.0, math.inf)
        return lo, hi, "domain of the R input (declared, or widened with a regime check) and its regime conditions"

    def changeable(self) -> list[tuple[str, float, tuple[int, ...]]]:
        """(attribute, base value, directions in which some cue changes it)."""

        added = self.sd.mover is not None
        signs = tuple(sorted({*self.signs, *([1] if added else [])}, reverse=True))
        out = [("R", self.x, signs), *[(level, self.scene_base[level], signs) for level in LEVELS]]
        if self.sd.d2 is not None:
            out.append(("D2", self.d2_base, signs))
        return out

    def within(self, attribute: str, new: float) -> bool:
        lo, hi, _why = self.bounds(attribute)
        if attribute == "R":
            return bool(self.bundle.physically_valid(self.sid, self.display, new) and self.inside_domain(new))
        return lo < new < hi


def pilot_physically_valid(sid: str, display: dict[str, float], new: float) -> bool:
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


def pattern_candidates(pattern: str, lo: float, hi: float) -> list[float]:
    if pattern in ("0.0d", "0.00d"):  # amounts of inputs stated to two or three decimals (nm widths, W/m^2 intensities)
        places = len(pattern) - 2
        scale = 10 ** places
        return [round(k / scale, places) for k in range(int(round(lo * scale)), int(round(hi * scale)) + 1) if k % 10]
    if pattern == "d.d":
        return [round(k / 10, 1) for k in range(int(round(lo * 10)), int(round(hi * 10)) + 1) if k % 10]
    return [float(k) for k in range(int(lo), int(hi) + 1)]


def choose_values(ctx: Ctx, toks: dict[str, sp.Tok]) -> tuple[list[float], dict[str, Any]]:
    """Five study values (indices 0-4) and two held-out values (5, 6), shared by both event directions.

    Valid for every direction of the structure: graph and solver agree, the changed input stays physical and inside the domain,
    the final, Q_state, Q_scene and Q_D2 answers each move by at least 3x the tolerance, scene and D2 values stay positive, and
    value hygiene. Among the valid ones, near geometrically spaced targets, the value whose golds differ from the no-change
    golds at the first numeric token under most tokenizers is taken."""

    sd = ctx.sd
    signs = sorted({*ctx.signs, *([1] if sd.mover else [])}, reverse=True)
    bases = [ctx.x, *ctx.scene_base.values(), *([] if sd.d2 is None else [ctx.d2_base])]
    rows: list[tuple[float, int]] = []
    for v in pattern_candidates(sd.pattern, ctx.lo, ctx.hi):
        golds: list[float] = []
        ok = all(v >= SEPARATION * abs(b) - 1e-9 for b in bases) and all(not math.isclose(v, b) for b in bases)
        if -1 in signs:
            ok = ok and min(bases) - v > 0
        for sign in signs if ok else []:
            if not all(ctx.within(a, base + sign * v) for a, base, directions in ctx.changeable() if sign in directions):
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


def base_templates(sd: Any) -> tuple[str, ...]:
    return (sd.opener, sd.scene, sd.scene_values_text, *sd.head, *sd.link, *sd.isolation, *sd.tail, sd.anchor)


D2_SCENE_FIELDS = ("same_d2", "diff_d2")


def check_displayed_numerals(sid: str, sd: Any, fields: dict[str, str]) -> None:
    """The build fails on a numeral written into a base text: every digit has to be rendered from a typed input."""

    for template in base_templates(sd):
        names = [name for _lit, name, _spec, _conv in string.Formatter().parse(template) if name is not None]
        literal = "".join(lit for lit, _name, _spec, _conv in string.Formatter().parse(template))
        if re.search(r"\d", literal):
            raise ValueError(f"{sid}: a numeral is written into the base text, not rendered from an input: {template!r}")
        if unknown := [name for name in names if not fields.get(name)]:
            raise ValueError(f"{sid}: the base text shows {unknown}, which no input defines: {template!r}")


def displayed_inputs(ctx: Ctx) -> dict[str, Any]:
    """Every numeral shown in the base text as a typed graph input with its symbol: the solver's inputs, and, appended as
    disconnected nodes, the D2 node, the two scene values and the context quantities. The gold must not move."""

    names = sorted({name for t in base_templates(ctx.sd) for _lit, name, _spec, _conv in string.Formatter().parse(t) if name})
    base = ctx.d2_structure or ctx.structure
    solver = {n.name for n in ctx.structure.inputs}
    nodes, values = [], {}
    for name in names:
        if name in {n.name for n in base.inputs}:
            continue
        if name in ("same", "diff"):
            unit, kind, text, value = ctx.unit, "attribute", f"value of the {name} scene object", ctx.scene_base[name]
        elif name in D2_SCENE_FIELDS:
            unit, kind, value = ctx.sd.d2.unit, "attribute", ctx.extra[name]
            text = f"value of the D2 attribute of the {name.split('_')[0]} scene object"
        elif name == "d2" and ctx.sd.d2 is not None:
            continue  # rendered from the D2 node, which the graph above already holds under its own name
        else:
            unit, kind, text = ss.CONTEXT_INPUTS[name]
            value = ctx.extra[name]
        nodes.append(gr.Node(name=name, kind="input", quantity_type=kind, unit=unit, description=text, value=value,
                             provenance="assumed"))
        values[name] = value
    full = dataclasses.replace(base, nodes=(*base.nodes, *nodes),
                               instances=tuple({**inst, **values} for inst in base.instances[:1]))
    si = dict(ctx.si)
    if ctx.sd.d2 is not None:
        si[ctx.sd.d2.node] = dm.to_si(ctx.d2_base, ctx.sd.d2.unit)
    si.update({n.name: dm.to_si(n.value, n.unit) for n in nodes})
    gold = dm.from_si(gr.compile_target(full)(si), ctx.target_unit)
    if not math.isclose(gold, ctx.base_gold, rel_tol=1e-9):
        raise ValueError(f"{ctx.sid}: declaring the context inputs moved the gold from {ctx.base_gold} to {gold}")
    out = {}
    for name in names:
        symbol = ctx.sd.d2.node if name == "d2" and ctx.sd.d2 is not None else name
        node = full.node(symbol)
        value = ctx.d2_base if name == "d2" else values.get(name, ctx.display.get(name))
        out[symbol] = {"field": name, "value": value, "unit": node.unit, "quantity_type": node.quantity_type,
                       "text": ctx.fields[name], "used_by_solver": symbol in solver and symbol in gr.ancestors(full, full.target)}
    return out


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
               for v in ctx.values for sign in ctx.signs]
    return {
        "feasible": True, "node": d2.node, "unit": d2.unit, "base_value": ctx.d2_base,
        "same_unit_as_R": d2.unit == ctx.unit,
        "ancestor_of_target": d2.node in gr.ancestors(s, s.target),
        "gold_unchanged": all(math.isclose(g, base, rel_tol=1e-12) for g in changed)
        and math.isclose(base, ctx.base_gold, rel_tol=1e-9),
        "changed_values_positive": all(ctx.d2_base + sign * v > 0 for v in ctx.values for sign in ctx.signs),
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

    a, b = bare(attr_r), bare(attr_d2)
    if ctx.sd.d2.lure_noun:  # the change words are the same and the part differs: name the part
        a, b = f"{a} to the large spheres", ctx.sd.d2.lure_noun
    return {"same_unit": ctx.sd.d2.unit == ctx.unit, "attribute_R": a, "attribute_D2": b,
            "lexical_overlap_jaccard": jaccard(a, b), "naive_relevance_rating": None}


def matched(toks: dict[str, sp.Tok], texts: tuple[str, ...], frame: str = " {} ") -> bool:
    return len({sp.counts(toks, frame.format(x)) for x in texts}) == 1


def choose_realizations(ctx: Ctx, toks: dict[str, sp.Tok]) -> list[dict[str, Any]]:
    """Two bundles: body template 0 ('the X of D was increased by q') or 1 ('D had q added to its X'), and one of two
    destination phrasings. Alternatives are tried in order until the token counts match under all three tokenizers."""

    sd = ctx.sd
    out = []
    for k in (0, 1):
        form = "a" if (k + ctx.index) % 2 == 0 else "b"
        of_form = form == "a" or "{of}" in (sd.body_b or "")
        r_list = sd.attr_of if of_form else sd.attr_noun
        lists = [r_list] if sd.d2 is None else [r_list, sd.d2.attr_of if of_form else sd.d2.attr_noun]
        groups = sp.matched_groups(toks, *lists)
        if sd.d2 is not None and sd.d2.dests is not None:
            # the other attribute belongs to another part: keep the change words identical and let the part differ
            groups = [g for g in groups if g[0] == g[1]] or groups
        attrs = groups[0] if groups else tuple(x[0] for x in lists)
        options = sd.dests[k]
        dest_ok = [d for d in options if matched(toks, d, ", {} had")]
        refs = dest_ok[0] if dest_ok else options[0]
        d2_dest = refs[0]
        if sd.d2 is not None and sd.d2.dests is not None:
            d2_dest = next((d for d in sd.d2.dests[k] if matched(toks, (refs[0], d), ", {} had")), sd.d2.dests[k][0])
            dest_ok = dest_ok and matched(toks, (refs[0], d2_dest), ", {} had")
        out.append({"realization_id": f"r{k}", "form": form, "target": refs[0], "same": refs[1], "diff": refs[2],
                    "d2_dest": d2_dest,
                    "attr_R": attrs[0], "attr_D2": attrs[1] if sd.d2 is not None else None,
                    "dest_matched": bool(dest_ok), "attr_matched": bool(groups)})
    return out


def mover_attr_minimal(ctx: Ctx, toks: dict[str, sp.Tok]) -> bool:
    """Whether the moved-part events of the R and the D2 attribute differ in one token-matched part name only."""

    sd = ctx.sd
    return bool(sd.mover and sd.mover == sd.mover_d2 and all(sd.mover_parts) and matched(toks, sd.mover_parts))


# --- cue sentences ------------------------------------------------------------------------------------------------------------

def lead_pair(pool: str, index: int) -> tuple[str, str]:
    prefix = ss.LEAD_PREFIXES[pool][index % len(ss.LEAD_PREFIXES[pool])]
    return f"{prefix} today's session", f"{prefix} an earlier session"


def clause_sets(toks: dict[str, sp.Tok], pool: str) -> list[dict[str, str]]:
    """The clause quadruples of one pool half in which both anagram pairs have equal token counts under every tokenizer."""

    out = []
    for quad in ss.CLAUSE_SETS[pool]:
        n = [sp.counts(toks, f", {text}.") for text in quad]
        if n[0] == n[1] and n[2] == n[3]:
            out.append(dict(zip(ss.CLAUSE_STATES, quad, strict=True)))
    return out


def cue_parts(ctx: Ctx, kind: str, level: str | None, real: dict, sign: int, lead: str, clause: str, amt: str | None,
              phrase: str | None) -> list[tuple[str | None, str]]:
    sd = ctx.sd
    base = kind[2:] if kind.startswith("N_") else kind
    d2 = base.startswith("D2")
    unit = sd.d2.unit if d2 else ctx.unit
    head: list[tuple[str | None, str]] = [("lead", lead), (None, ", ")]
    tail: list[tuple[str | None, str]] = [(None, ", "), ("clause", clause), (None, ".")]
    dest = real[level] if base.startswith("D0") else real["d2_dest" if d2 else "target"]
    if base in MOVER_KINDS:
        d2_part = base in D2_SCENE_KINDS
        template = (sd.mover_d2 if d2_part else sd.mover)[0 if real["form"] == "a" else 1]
        if d2_part:
            dest = real["target"]
        body: list[tuple[str | None, str]] = []
        for piece in re.split(r"(\{amt\}|\{dest\}|\{part\})", template):
            if piece == "{dest}":
                body.append(("dest", dest))
            elif piece == "{amt}":
                body += sp.quantity_parts(amt, unit, phrase)
            elif piece == "{part}":
                body.append(("part", sd.mover_parts[int(d2_part)]))
            elif piece:
                body.append((None, piece))
        return head + body + tail
    change = real["attr_D2"] if d2 else real["attr_R"]
    template = ss.BODY_TEMPLATES[POOL][0] if real["form"] == "a" else sd.body_b or ss.BODY_TEMPLATES[POOL][1]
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
    elif kind == K_OUT_KIND:
        out["statement"] = f"{ck['name']}: the regime predicate fails, so the out-of-regime law gives the target."
        out["predicate"] = ck["spec"].predicate
        out["law"] = ck["kout_law"]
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
              instruction: str = "none", reorder: bool = False, queries: dict | None = None,
              **fields: Any) -> dict[str, Any]:
    gold_unit = gold_unit or ctx.target_unit
    question = question or ctx.question
    state = ctx.x if state is None else state
    items = ctx.items(order, reorder)
    parts = [("final", "prompt", assemble(ctx, sentence, position, question, instruction, gold_unit, items=items)),
             ("q_state", "prompt_q_state",
              assemble(ctx, sentence, position, ctx.sd.state_question, instruction, ctx.unit, items=items))]
    asked: dict[str, dict | None] = dict.fromkeys(QUERIES)
    for label, query in (queries or {}).items():
        part = assemble(ctx, sentence, position, query["question"], instruction, query["gold_unit"], items=items)
        parts.append((label, f"prompt_{label}", part))
        asked[label] = {**query, "scoring": state_scoring(query["gold_value"], query["gold_unit"])}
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
        "scene_order": order, "formula_given": ctx.formula_given, "role": ctx.role, "sentence": sentence, "slot_spans": slots,
        "gold_value": gold, "gold_unit": gold_unit, "scoring": contract,
        "q_state": {"question": ctx.sd.state_question, "gold_value": state, "gold_unit": ctx.unit,
                    "input_node": ctx.input_name, "scoring": state_scoring(state, ctx.unit)},
        "q_state_prefix": ctx.sd.state_prefix, "question_final": question, "offsets": offsets,
        **asked,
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


def queries_of(ctx: Ctx, kind: str | None, level: str | None, sign: int, value: float | None) -> dict[str, dict]:
    """The questions about both scene objects and, where it exists, the D2 attribute, with golds through what the cue changed."""

    out: dict[str, dict] = {}
    for label in QUERIES:
        if label == "q_d2":
            if ctx.sd.d2 is None:
                continue
            question, unit, base = ctx.sd.d2.question, ctx.sd.d2.unit, ctx.d2_base
            extra: dict[str, Any] = {"prefix": ctx.sd.d2.prefix}
        else:
            asked = label.removeprefix("q_")
            question = ctx.sd.scene_question.format(obj=ctx.scene_refs[asked])
            unit, base, extra = ctx.unit, ctx.scene_base[asked], {"level": asked}
        gold, changed = (base, False) if kind is None else ctx.asked_gold(label, kind, level, sign, value)
        out[label] = {"question": question, "gold_value": gold, "gold_unit": unit, "base_value": base,
                      "asked_changed": changed, **extra}
    return out


def n_queries(ctx: Ctx, kind: str, level: str | None, sign: int) -> dict[str, dict]:
    """The readouts of a cue without a number: every question whose answer does not depend on the unstated amount, that is,
    all but the one about an object (or attribute) that the cue leaves changed. Their gold is the stated base value."""

    probe = queries_of(ctx, kind, level, sign, ctx.values[0])
    return {label: query for label, query in probe.items() if not query["asked_changed"]}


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
    if base_kind in D2_SCENE_KINDS:
        needles, physics = (*sd.d2.premises, *sd.mover_d2_premises), sd.mover_d2_physics
    elif d2:
        needles, physics = sd.d2.premises, sd.d2.physics
    elif base_kind.startswith("D0"):
        needles, physics = (*sd.d0_premises, ctx.value_sentence), sd.d0_physics
        if mover:
            needles = (*needles, *sd.mover_premises)
    else:
        needles = (*sd.r_premises, *(sd.mover_premises if mover else ()))
        if base_kind.startswith("D1"):
            physics = "The change is reversed before the measurement, so the input keeps its base value."
        else:
            physics = sd.mover_physics if mover else "The change is in place at the measurement."
    scene_level = level if base_kind.startswith("D0") else None
    similarity = None
    if scene_level:
        head = ctx.scene_refs[scene_level]
        same_noun = head.split(" on ")[0].split(" of ")[0] == ctx.realizations[0]["target"].split(" on ")[0].split(" of ")[0]
        similarity = {"level": scene_level, "head_noun_identity": same_noun,
                      "kind_similarity": "same_kind" if scene_level == "same" else "different_kind", "dimension_match": True}
        # `head_noun_identity` splits strings and is wrong for an "in" destination and for a name; `kind_similarity` repeats
        # the level. Where the spec declares the object nouns, the declared comparison is recorded beside them.
        if sd.object_nouns:
            target_noun, object_noun = sd.object_nouns[0], sd.object_nouns[1 + LEVELS.index(scene_level)]
            similarity.update(target_noun=target_noun, object_noun=object_noun,
                              declared_noun_identity=object_noun == target_noun,
                              declared_kind_similarity="same_kind" if object_noun == target_noun else "different_kind")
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
    d2 = ctx.sd.d2 is not None
    target, scene, other = (MOVER_TARGET_KINDS, D0_SCENE_KINDS, D2_SCENE_KINDS) if mover else (TARGET_KINDS, D0_KINDS, D2_KINDS)
    out: list[tuple[str, str | None]] = [(k, None) for k in target]
    out += [(k, level) for level in LEVELS for k in scene]
    return out + [(k, None) for k in other if d2]


def pop_physics(record: dict) -> tuple[float, float, dict]:
    record = dict(record)
    return record.pop("gold"), record.pop("state"), record


def combos(ctx: Ctx) -> list[tuple[bool, int, int, str]]:
    """(moved-part block, realization, sign, position): direct events in every direction, moved parts only add."""

    out = [(False, k, sign, p) for k in (0, 1) for sign in ctx.signs for p in POSITIONS]
    if ctx.sd.mover:
        out += [(True, k, 1, p) for k in (0, 1) for p in POSITIONS]
    return out


def frame_of(ctx: Ctx, k: int, position: str, sign: int, sets: list) -> tuple[tuple[str, str], dict, dict]:
    """Lead and state clauses of one combination. The clause set depends on (realization, position) only, so that every state
    word has the same changing share as the whole factorial, over both directions and both kinds of event."""

    lead_index = sp.rank(f"lead|{ctx.sid}|{ctx.instance}|{k}|{position}|{sign}") % len(ss.LEAD_PREFIXES[POOL])
    at = (ctx.index * 6 + ctx.instance * 3 + k * 3 + POSITIONS.index(position)) % len(sets)
    return lead_pair(POOL, lead_index), sets[at], {"lead_id": f"{POOL}-lead{lead_index}", "clause_id": f"{POOL}-set{at}"}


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
                covariates = lure_covariates(ctx, real["attr_R"], real["attr_D2"]) if kind.startswith("D2") else None
                rows.append(make_cell(
                    ctx, cell_id=cid, tier="M", kind=name, position=position, sentence=sentence, slots=slots, order=order,
                    gold=gold, state=state, cell_class="primary", realization_id=f"r{k}", body_form=real["form"],
                    frame=frame, lure=covariates,
                    queries=(n_queries(ctx, kind, level, sign) if vi is None
                             else queries_of(ctx, kind, level, sign, ctx.values[vi])), **rec, **extra,
                    provenance=provenance("template", "study" if vi is not None else "non_numeric")))

            for vi in ALL_VALUES:
                emit(kind, vi, fmt_num(ctx.values[vi]), None, {"tokenizers_matched": list(toks)}, "")
            if kind not in CHANGING:
                sample = f"{fmt_num(ctx.values[0])} {dg.display_unit(unit)}"
                candidates = ss.N_PHRASES
                if kind in D2_SCENE_KINDS:
                    candidates = ctx.sd.mover_d2_n or ss.mover_n_candidates(ctx.sd.mover_d2_adjective)
                elif mover:
                    candidates = ss.mover_n_candidates(ctx.sd.mover_adjective)
                options = sp.n_phrases(toks, sample, candidates)
                for i, (phrase, names, ok) in enumerate(options):
                    emit(f"N_{kind}", None, None, phrase, {"tokenizers_matched": names, "n_matched": ok, "n_of": kind},
                         f":p{i}" if len(options) > 1 else "")
    return rows


def ck_cells(ctx: Ctx, toks: dict[str, sp.Tok]) -> list[dict[str, Any]]:
    rows = []
    for stratum, entry in ck_entries(ctx.sid, ctx.instance).items():
        _wrapped, spec = ctx.bundle.ck_spec(ctx.sid, stratum)
        values = [*entry["values"][ctx.instance], *entry["heldout"][ctx.instance]]
        unit = entry["unit"]
        ck = {"name": entry["name"], "spec": spec}
        for k, template in enumerate(entry["sentences"]):
            head, tail = template.split("{q}")
            shown = fmt_num(values[0]) if unit == "1" else f"{fmt_num(values[0])} {dg.display_unit(unit)}"  # a count is bare
            sample = entry["np"].format(q=shown)
            # no numeral-free twin of a K sentence: whether the regime switches depends on the value (amendment A7)
            options = [] if stratum == "K" else sp.n_phrases(toks, sample, entry["n_stems"])
            for p, position in enumerate(POSITIONS):
                order = combo_order(k, 0, p)
                cells: list[tuple] = [(vi, fmt_num(v), None, list(toks), True) for vi, v in enumerate(values)]
                cells += [(None, None, phrase, names, ok) for phrase, names, ok in options]
                for n, (vi, amt, phrase, names, ok) in enumerate(cells):
                    sentence, slots = ck_sentence(entry, head, tail, amt, phrase)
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
                        checks[ctx.bundle.k_ratio_key] = round(value / ctx.bundle.k_boundary(ctx), 3)
                    ztag = "n" if vi is None else f"z{vi}"
                    suffix = f":p{n - len(values)}" if vi is None and len(options) > 1 else ""
                    rows.append(make_cell(
                        ctx, cell_id=f"M:{ctx.sid}:i{ctx.instance}:{kind}:{ztag}:r{k}:{position}{suffix}", tier="M",
                        kind=kind, position=position, sentence=sentence, slots=slots, order=order, gold=ctx.base_gold,
                        applies_to_tiers=["M", "E"], cell_class="primary", realization_id=f"r{k}", body_form="v1",
                        frame=None, lure=None, value_index=vi, value=value, unit=unit if vi is not None else None,
                        # without a number, a condition cue still leaves both scene objects and the D2 attribute as stated
                        queries=queries_of(ctx, None, None, 1, None) if vi is None else None,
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
        if stratum == "K" and entry.get("kout"):
            rows += k_out_cells(ctx, toks, entry, spec)
    return rows


def k_out_gold(ctx: Ctx, entry: dict, value: float) -> float:
    """Gold of the counter-regime branch (target display unit), evaluated on the graph's node values."""

    return dm.from_si(rv._eval_expr(entry["kout_law"], ctx.structure, node_values(ctx, ctx.si),
                                    dm.to_si(value, entry["unit"])), ctx.target_unit)


def k_out_cells(ctx: Ctx, toks: dict[str, sp.Tok], entry: dict, spec: Any) -> list[dict[str, Any]]:
    """Amendment A12: the K sentences with a value past the threshold, at study value indices 0, 2 and 4. No changeable input
    moves, so Q_state keeps the stated value; like a numeric K cell, the cell has no other-object questions."""

    rows = []
    unit = entry["unit"]
    ck = {"name": entry["name"], "spec": spec, "kout_law": entry["kout_law"]}
    for k, template in enumerate(entry["sentences"]):
        head, tail = template.split("{q}")
        for p, position in enumerate(POSITIONS):
            order = combo_order(k, 0, p)
            for vi, value in zip(K_OUT_VALUE_INDICES, entry["kout"][ctx.instance], strict=True):
                sentence, slots = ck_sentence(entry, head, tail, fmt_num(value), None)
                gold = k_out_gold(ctx, entry, value)
                # a misuse that gives the right answer under the switched law is not a misuse here
                foils = {name: f for name, f in ctx.misuse(value, unit).items()
                         if not math.isclose(f, gold, rel_tol=sc.REL_TOL, abs_tol=sc.ABS_TOL)}
                foils["wrong_regime"] = ctx.base_gold  # the in-regime law used although the condition fails
                holds = bool(rv._eval_expr(spec.predicate, ctx.structure, node_values(ctx, ctx.si),
                                           dm.to_si(value, unit)) > 0.5)
                checks = {"predicate_holds": holds,
                          ctx.bundle.k_ratio_key: round(value / ctx.bundle.k_boundary(ctx), 3)}
                rows.append(make_cell(
                    ctx, cell_id=f"M:{ctx.sid}:i{ctx.instance}:{K_OUT_KIND}:z{vi}:r{k}:{position}", tier="M",
                    kind=K_OUT_KIND, position=position, sentence=sentence, slots=slots, order=order, gold=gold,
                    applies_to_tiers=["M", "E"], cell_class="primary", realization_id=f"r{k}", body_form="v1", frame=None,
                    lure=None, value_index=vi, value=value, unit=unit, queries=None, held_out=False, sign=None,
                    persistence=None, time=None, object="same_system", scene_level=None, similarity=None, foils=foils,
                    placebo=None, placebo_type=None, foils_by_value=None,
                    confounded=sp.separation(gold, foils, None), confounded_by_value=None,
                    gold_trace=gold_trace(ctx, K_OUT_KIND, 1, None, ck), premises=premises(ctx, entry["premises"]),
                    certificate_physics=f"A12 out-of-regime law {entry['kout_law']}: {entry['kout_reason']}",
                    d_new_input_node=None, tokenizers_matched=list(toks), n_of=None, n_matched=None,
                    regime_checks=checks, provenance=provenance("v1_reused", "study")))
    return rows


def k_out_certificate(ctx: Ctx) -> dict[str, Any]:
    """Certificate of the K_out values of one structure and instance: the counter-regime branch as a graph (q an input, the
    target replaced by the law) against an independent solver route, the predicate false at every value, the margin, and two
    mutants that must be caught (a graph that ignores the switch; a value moved back inside the regime)."""

    entry = ck_entries(ctx.sid, ctx.instance).get("K")
    if entry is None:
        return {"feasible": False, "reason": "no K cell"}
    if not entry.get("kout"):
        return {"feasible": False, "reason": entry["kout_reason"]}
    _wrapped, spec = ctx.bundle.ck_spec(ctx.sid, "K")
    env = node_values(ctx, ctx.si)
    boundary = ctx.bundle.k_boundary(ctx)
    values = []
    for vi, value in zip(K_OUT_VALUE_INDICES, entry["kout"][ctx.instance], strict=True):
        q_si = dm.to_si(value, entry["unit"])
        graph = k_out_gold(ctx, entry, value)
        solver = entry["kout_route"](ctx, value)
        inside = 2 * boundary  # mutant: the same sentence with a value inside the regime keeps the base gold
        values.append({
            "value_index": vi, "value": value, "gold": graph, "solver_gold": solver,
            "routes_agree": math.isclose(graph, solver, rel_tol=1e-6, abs_tol=1e-9),
            "predicate_false": not bool(rv._eval_expr(spec.predicate, ctx.structure, env, q_si) > 0.5),
            "value_over_boundary": round(value / boundary, 4),
            "margin_ok": value / boundary <= 1 - K_MARGIN + 1e-9,
            "answer_moves": abs(graph - ctx.base_gold) > sc.MIN_SEPARATION * abs(ctx.base_gold),
            "mutant_in_regime_law_caught": not math.isclose(ctx.base_gold, solver, rel_tol=sc.REL_TOL, abs_tol=sc.ABS_TOL),
            "mutant_value_inside_regime_holds": bool(rv._eval_expr(spec.predicate, ctx.structure, env,
                                                                  dm.to_si(inside, entry["unit"])) > 0.5)})
    checks = ("routes_agree", "predicate_false", "margin_ok", "answer_moves", "mutant_in_regime_law_caught",
              "mutant_value_inside_regime_holds")
    return {"feasible": True, "law": entry["kout_law"], "predicate": spec.predicate, "boundary": boundary,
            "reason": entry["kout_reason"], "values": values, "passed": all(v[c] for v in values for c in checks)}


def ck_sentence(entry: dict, head: str, tail: str, amt: str | None, phrase: str | None) \
        -> tuple[str, dict[str, list[int]]]:
    """A C or K sentence; the quantity slot covers the whole noun phrase that a non-numeric twin replaces."""

    if phrase is not None:
        return sp.build_sentence([(None, head), ("quantity", phrase), (None, tail)])
    before, after = entry["np"].split("{q}")
    quantity = sp.quantity_parts(amt, entry["unit"], None)
    if entry["unit"] == "1":  # a dimensionless threshold is printed bare (A12 addendum 8): the amount only
        quantity = quantity[:1]
    parts = [(None, head), (None, before), *quantity, (None, after), (None, tail)]
    sentence, spans = sp.build_sentence(parts)
    spans["quantity"] = [len(head), len(sentence) - len(tail)]
    return sentence, spans


def pilot_k_boundary(ctx: Ctx) -> float:
    """The surface field of the S425 sphere (MV/m), the regime boundary of the only pilot K quantity."""

    return ctx.x * 1e-6 / (4 * math.pi * 8.854e-12 * (ctx.display["R"] / 100) ** 2) / 1e6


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
        return rv._fmt(value) if unit == "1" else f"{rv._fmt(value)} {dg.display_unit(unit)}"

    def filled(template: str, value: float, unit: str) -> str:
        if unit == "1":  # a dimensionless quantity is printed bare (A12 addendum 2, rule 6)
            template = template.replace(" {u}", "")
        return template.format(v=rv._fmt(value), u=dg.display_unit(unit))

    add("A01_numeric_metadata", sd.a01_number, 37.0, None, shown="37")
    add("A01_nonnumeric", sd.a01_text, None, None)
    moderate = None
    for kind in ct.DISTRACTOR_KINDS:
        dv = ct.distractor_value(ctx.structure, kind, ctx.base_gold)
        if kind == "nongov_convertible_unit_same_magnitude" and dv["feasible"] and dv["unit"] == "1":
            dv = {**dv, "feasible": False, "reason": "a dimensionless target has no other unit to convert to"}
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
    has_a16 = ctx.sid not in ctx.bundle.no_a16
    if has_a16:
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
    if not has_a16:
        dropped.append({"control": "A16_intermediate_value",
                        "reason": "the graph has no computed node besides the target"})
    return out, dropped


def exact_alt_notation(value: float, notation: str) -> str:
    """The A03 text of a cue amount: the same number as the gold uses, written the other way (never rounded).

    "decimals" is the canonical numeral with one trailing zero added. "scientific" has the fewest mantissa decimals, at
    least one, that give the value back."""

    if notation == "decimals":
        canonical = fmt_num(value)
        text = canonical + ("0" if "." in canonical else ".0")
        shown = float(text)
    elif notation == "scientific":
        exponent = math.floor(math.log10(abs(value)))
        for decimals in range(1, 16):
            mantissa = f"{value / 10 ** exponent:.{decimals}f}"
            shown = float(mantissa) * 10.0 ** exponent
            if math.isclose(shown, value, rel_tol=1e-9):
                break
        text = f"{mantissa} × 10^{exponent}"
    else:
        raise ValueError(f"unknown notation {notation!r}")
    assert math.isclose(shown, value, rel_tol=1e-9), f"A03 {notation} text {text!r} does not denote {value!r}"
    return text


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
        plain(f"no_cue:{order}", "no_cue", "none", "", order, queries=queries_of(ctx, None, None, 1, None),
              provenance=provenance("none", "none"))
        for instruction in INSTRUCTIONS:
            plain(f"no_cue:instr_{instruction}:{order}", "no_cue", "none", "", order, instruction=instruction,
                  queries=queries_of(ctx, None, None, 1, None), provenance=provenance("none", "none"))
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
                              queries=queries_of(ctx, base_kind, level, sign, ctx.values[vi]), applies_to_tiers=["M", "E"],
                              kind_family=family_of(base_kind),
                              control_of=base_kind, **rec, **extra, provenance=provenance("template", "study")))

    signs = ctx.signs
    cue_bases = [("R", None), ("D0", "same"), ("D0", "diff"), *([("D2", None)] if ctx.sd.d2 is not None else [])]
    for p, position in enumerate(POSITIONS):
        for k in (0, 1):
            sign = signs[(k + p) % len(signs)]
            for base_kind, level in cue_bases:
                tag = base_kind + ("" if level is None else f"@{level}")
                value = ctx.values[mid]
                for notation in ("decimals", "scientific"):
                    text = exact_alt_notation(value, notation)
                    cue_control(f"A03_{notation}:{tag}:r{k}:{position}", "A03_alt_notation", base_kind, level, k, position,
                                sign, amt=text, cell_class="control", notation=notation, flagged_by_design=False)
            for level in LEVELS:
                for vi in STUDY:
                    cue_control(f"A08_isolated:D0@{level}:z{vi}:r{k}:{position}", "A08_isolated", "D0", level, k, position,
                                sign, clause_suffix=f", {ss.ISOLATION_CLAUSE}", vi=vi, cell_class="control",
                                flagged_by_design=True)
    for base_kind, level in cue_bases:
        if level != "diff":
            cue_control(f"reorder:{base_kind}", "base_reorder", base_kind, level, 0, "after", ctx.signs[0], reorder=True,
                        cell_class="control", reordered=list(ctx.sd.reorder), flagged_by_design=False)
    for n, instruction in enumerate(INSTRUCTIONS):
        position = POSITIONS[(ctx.index + n + ctx.instance) % 3]
        for k in (0, 1):
            sign = signs[(n + k) % len(signs)]
            for base_kind, level in (*cue_bases, ("D1_undone", None)):
                tag = base_kind + ("" if level is None else f"@{level}")
                cue_control(f"instr_{instruction}:{tag}:r{k}:{position}", base_kind, base_kind, level, k, position, sign,
                            instruction=instruction, cell_class="instruction", flagged_by_design=False)
        for stratum, entry in ck_entries(ctx.sid, ctx.instance).items():
            value = entry["values"][ctx.instance][mid]
            head, tail = entry["sentences"][0].split("{q}")
            sentence, slots = ck_sentence(entry, head, tail, fmt_num(value), None)
            plain(f"instr_{instruction}:{stratum}:{position}", stratum, position, sentence,
                  combo_order(0, 0, POSITIONS.index(position)),
                  slots=slots, cell_class="instruction", instruction=instruction, value=value, unit=entry["unit"],
                  value_index=mid, kind_family=stratum, object="same_system", provenance=provenance("v1_reused", "study"))
    return rows, dropped


# --- tier E -------------------------------------------------------------------------------------------------------------------

_MARK = re.compile(r"(<[^>]*>|~[^~]*~|\|[^|]*\||\{q\})")
_LABEL = {"<": "dest", "~": "change", "|": "clause"}


def tier_e_text(sid: str) -> tuple[dict[tuple[str, str | None], tuple[int, str]], str]:
    """The free-written sentences of one structure: (kind, scene level) -> (direction, sentence), and the non-numeric phrase."""

    out: dict[tuple[str, str | None], tuple[int, str]] = {}
    key, sign, phrase = None, 1, ""
    for line in (active().tier_e_dir / f"{sid}.txt").read_text().splitlines():
        if line.startswith("@N "):
            phrase = line[3:].strip()
        elif line.startswith("@"):
            name, _, direction_word = line[1:].partition(" ")
            kind, _, level = name.partition("@")
            key = (kind, level or None)
            sign = {"up": 1, "down": -1}[direction_word.strip()]
            if key in out:
                raise ValueError(f"{sid}: tier-E block {line} appears twice")
        elif line.strip():
            if key in out:
                raise ValueError(f"{sid}: two tier-E sentences for {key}")
            out[key] = (sign, line.strip())
    if not phrase:
        raise ValueError(f"{sid}: no non-numeric phrase")
    return out, phrase


def tier_e_kinds(sid: str) -> list[tuple[str, str | None]]:
    """The six kinds of one structure. The non-numeric cell (N) is the twin of the D0 same-kind sentence; a structure without
    a D2 attribute takes the D0 different-kind sentence in that place, so that every structure has two changing cells in six."""

    other = ("D2", None) if active().specs[sid].d2 is not None else ("D0", "diff")
    return [("R", None), ("R_past", None), ("D0", "same"), other, ("D1_undone", None)]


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


def natural_cells(ctx: Ctx) -> list[dict[str, Any]]:
    """Tier E (descriptive): instance 0, after the context, the final question and Q_state."""

    if ctx.instance != 0:
        return []
    blocks, phrase = tier_e_text(ctx.sid)
    want = tier_e_kinds(ctx.sid)
    if set(blocks) != set(want):
        raise ValueError(f"{ctx.sid}: tier-E blocks {sorted(blocks, key=str)} differ from {want}")
    order = ORDERS[ctx.index % 2]
    rows = []
    for kind, level in want:
        sign, marked = blocks[(kind, level)]
        unit = amount_unit(ctx, kind)
        variants: list[tuple[str, int | None, str]] = [
            (kind, E_VALUE_INDEX, f"{fmt_num(ctx.values[E_VALUE_INDEX])} {dg.display_unit(unit)}")]
        if (kind, level) == ("D0", "same"):
            variants.append((f"N_{kind}", None, phrase))
        for name, vi, q in variants:
            sentence, spans = render_natural(marked, q)
            gold, state, rec = pop_physics(cue_record(ctx, name, vi, level, sign))
            lvl = "" if level is None else f"@{level}"
            ztag = "n" if vi is None else f"z{vi}"
            covariates = None
            if kind.startswith("D2"):
                covariates = lure_covariates(ctx, ctx.sd.attr_noun[0], ctx.sd.d2.attr_noun[0])
            rows.append(make_cell(
                ctx, cell_id=f"E:{ctx.sid}:i{ctx.instance}:{name}{lvl}:{ztag}:{E_POSITION}:{direction(sign)}", tier="E",
                kind=name, position=E_POSITION, sentence=sentence, slots=spans, order=order, gold=gold, state=state,
                cell_class="primary", realization_id="w0", body_form="natural", frame=None, lure=covariates,
                tokenizers_matched=[], n_of=kind if vi is None else None, **rec,
                provenance=provenance("free_written", "study" if vi is not None else "non_numeric")))
    return rows


# --- pairs --------------------------------------------------------------------------------------------------------------------

def pair_plan(sid: str, mover_minimal: bool) -> list[tuple[str, tuple, list[str], bool]]:
    """Every declared twin contrast of one structure: (pair type, (kind a, level a, kind b, level b), slots, same gold).

    T-undo (persist/undo) and T-redo (redo/redone-undone) differ only in the order of the events in the clause; T-time in the
    lead; T-obj and T-scene in the destination; T-attr in the changed attribute; T-mattr in the name of the moved part."""

    d2 = active().specs[sid].d2
    attr_slots = ["dest"] if d2 is not None and d2.dests is not None else ["change"]
    plan: list[tuple[str, tuple, list[str], bool]] = []
    for mover in (False, True):
        scene = "_scene" if mover else ""
        target, other = f"R{scene}", f"D2{scene}"
        d0 = f"D0{scene}"
        objects = [(target, None), (d0, "same"), (d0, "diff"), (other, None)]
        for obj, level in objects:
            changing = obj == target
            for time in ("session", "earlier"):
                for pair_type, a, b in (("T-undo", "persist", "undo"), ("T-redo", "redo", "redo_undone")):
                    plan.append((pair_type, (kind_name(obj, a, time), level, kind_name(obj, b, time), level), ["clause"],
                                 not changing))
            for state in ("persist", "undo", "redo", "redo_undone"):
                plan.append(("T-time", (kind_name(obj, state, "session"), level, kind_name(obj, state, "earlier"), level),
                             ["lead"], True))
        for state, time, _x in EVENTS:
            undone = state in ("undo", "redo_undone")
            mine = kind_name(target, state, time)
            for level in LEVELS:
                pair_type = "T-scene" if mover else "T-obj"
                plan.append((pair_type, (mine, None, kind_name(d0, state, time), level), ["dest"], undone))
            if not mover:
                plan.append(("T-attr", (mine, None, kind_name(other, state, time), None), attr_slots, undone))
            elif mover_minimal:
                plan.append(("T-mattr", (mine, None, kind_name(other, state, time), None), ["part"], undone))
    return plan


def build_pairs(rows: list[dict[str, Any]], minimal_movers: frozenset = frozenset()) -> list[dict[str, Any]]:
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

    groups = sorted({k[:5] for k in by})
    for group in groups:
        sid, instance = group[0], group[1]
        for vi in ALL_VALUES:
            for pair_type, (ka, la, kb, lb), slots, same in pair_plan(sid, (sid, instance) in minimal_movers):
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
    k_out: dict[tuple, dict] = {}
    for r in rows:
        if r["tier"] == "M" and r["cell_class"] == "primary" and r["kind_family"] in ("C", "K"):
            key = (r["structure_id"], r["instance"], r["realization_id"], r["position"], r["kind_family"])
            if r["kind"] == K_OUT_KIND:
                k_out[(*key, r["value_index"])] = r
            elif r["value_index"] is None:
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
    # the same sentence on the two sides of the threshold (A12), and value twins past it
    for (*key, vi), b in sorted(k_out.items()):
        add("T-regime", ck[(*key, vi)], b, ["amt"], False)
        for w in K_OUT_VALUE_INDICES:
            if w > vi:
                other = k_out[(*key, w)]
                add("T-value", b, other, ["amt"], math.isclose(b["gold_value"], other["gold_value"], rel_tol=1e-12))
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
            for label in QUERIES:
                out[name][f"{label}_gold_vs_base"] = None if r[label] is None else \
                    fd(name, r[label]["gold_value"], r[label]["base_value"])
        r["first_diff_token"] = out


# --- certificates and the build -----------------------------------------------------------------------------------------------

def v1_no_cue(ctx: Ctx) -> dict[str, Any]:
    """The no-cue gold and base text against the v1 base: the sentence-level difference of the new base text.

    m500_v1 has cells for instance 0 only, so its no-cue gold is compared there; the v1 base text of either instance is the
    unedited v2 context rendered with that instance's numbers."""

    row = next((r for r in ctx.bundle.v1_rows(ctx.sid) if r["condition"] == "none" and r["instance"] == ctx.instance), None)
    old = sp._SPLIT.split(dg.context_text(ctx.structure, ctx.display).strip())
    matcher = difflib.SequenceMatcher(a=old, b=ctx.items("after"), autojunk=False)
    changes = [{"op": op, "v1": old[i1:i2], "new": ctx.items("after")[j1:j2]}
               for op, i1, i2, j1, j2 in matcher.get_opcodes() if op != "equal"]
    return {"v1_no_cue_cell": row is not None, "v1_gold": None if row is None else row["gold_value"],
            "no_cue_gold": ctx.base_gold,
            "gold_equal": row is None or math.isclose(row["gold_value"], ctx.base_gold, rel_tol=1e-9),
            "n_v1_sentences": len(old), "n_new_sentences": len(ctx.items("after")),
            "n_v1_sentences_kept_verbatim": sum(s in ctx.base_sentences for s in old), "diff": changes}


def bound_checks(ctx: Ctx) -> list[dict[str, Any]]:
    """Every changeable quantity (R input, both scene values, D2 attribute), every value (held-out included) and every
    direction in which some cue changes it: the changed value stays possible."""

    out = []
    for attribute, base, directions in ctx.changeable():
        lo, hi, why = ctx.bounds(attribute)
        for vi, v in enumerate(ctx.values):
            for sign in directions:
                new = base + sign * v
                out.append({"attribute": attribute, "value_index": vi, "sign": sign, "base": base, "changed": round(new, 6),
                            "lo": lo, "hi": None if hi == math.inf else hi, "ok": ctx.within(attribute, new), "why": why})
    return out


def pilot_regime_check(ctx: Ctx) -> dict[str, Any]:
    if not ctx.sd.widened:
        return {"ok": True, "checks": "declared domain kept"}
    out = []
    for v in ctx.values:
        for sign in ctx.signs:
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
            elif ctx.sid == "S656":
                taken = values["tt"]
                out.append({"input": new, "water_equivalent_cm": taken, "ok": bool(new > 0 and values["Rg"] > taken)})
            elif ctx.sid == "S629":
                power = values["L"]
                out.append({"input": new, "radiated_power_W": power, "ok": bool(new > 0 and power > 0)})
            else:
                raise ValueError(f"{ctx.sid}: a widened domain needs a regime check")
    return {"ok": all(x["ok"] for x in out), "checks": out}


def validity_state(ctx: Ctx, **changed: float) -> dict[str, float]:
    """Every quantity of the scenario, display units, as the structure's `valid` predicate reads it."""

    state = {**ctx.display, **ctx.extra, "x": ctx.x, "same": ctx.scene_base["same"], "diff": ctx.scene_base["diff"],
             "d2": ctx.d2_base}
    return {**state, **changed}


def validity_checks(ctx: Ctx, rows: list[dict]) -> dict[str, Any]:
    """Amendment A12: the structure's own physical-validity predicate at every value index (0-6) and direction of every
    changeable quantity, and in the state that every cell of this instance describes."""

    valid = ctx.sd.valid
    if valid is None:
        return {"ok": False, "reason": "no validity predicate declared", "n_checked": 0, "failures": []}
    states = [("base", validity_state(ctx))]
    key = {"R": "x", "same": "same", "diff": "diff", "D2": "d2"}
    for attribute, base, directions in ctx.changeable():
        for vi, v in enumerate(ctx.values):
            for sign in directions:
                states.append((f"{attribute} z{vi} {sign:+d}", validity_state(ctx, **{key[attribute]: base + sign * v})))
    for r in rows:
        changed = {"x": r["q_state"]["gold_value"]}
        changed.update({key[a]: r[label]["gold_value"] for label, a in (("q_same", "same"), ("q_diff", "diff"), ("q_d2", "D2"))
                        if r[label] is not None})
        states.append((r["cell_id"], validity_state(ctx, **changed)))
    failures = [where for where, state in states if not valid(state)]
    return {"ok": not failures, "n_checked": len(states), "failures": failures[:20]}


def certificate(ctx: Ctx) -> dict[str, Any]:
    """Per structure and instance: physics checks of every value and direction, D2 graph certificate, premises, base text."""

    sd = ctx.sd
    values = []
    for vi, v in enumerate(ctx.values):
        for sign in ctx.signs:
            graph, solver = ctx.gold(sign, v)
            new = ctx.state_value(sign, v)
            row = {"value_index": vi, "value": v, "sign": sign, "held_out": vi not in STUDY, "gold": graph,
                   "routes_agree": math.isclose(graph, solver, rel_tol=1e-6),
                   "separated_3x_tol": sc.separation_ok(graph, ctx.base_gold), "gold_positive": graph > 0,
                   "physical": ctx.bundle.physically_valid(ctx.sid, ctx.display, new), "changed_input": new,
                   "inside_declared_domain": bool(not ctx.node.domain or ctx.node.domain[0] <= new <= ctx.node.domain[1]),
                   "inside_domain_used": ctx.inside_domain(new)}
            if sd.mover and sign > 0:
                row["mover_gold"] = graph
                row["mover_routes_agree"] = row["routes_agree"]
                row["mover_separated"] = row["separated_3x_tol"]
                row["mover_inside_domain_used"] = row["inside_domain_used"]
            values.append(row)
    d2 = disconnected_certificate(ctx)
    groups = {"R": sd.r_premises, "D0": sd.d0_premises, "D2": sd.d2.premises if sd.d2 else (), "mover": sd.mover_premises,
              "mover_D2": sd.mover_d2_premises}
    tags = {k: premises(ctx, v) for k, v in groups.items()}
    regime = ctx.bundle.regime_check(ctx)
    scene = {"levels": [{"level": level, "base_value": ctx.scene_base[level], "unit": ctx.unit,
                         "golds_positive": ctx.scene_base[level] - (max(ctx.values) if -1 in ctx.signs else 0) > 0,
                         "equals_a_study_value": ctx.scene_base[level] in ctx.values,
                         "equals_a_target_input": ctx.scene_base[level] in ctx.display.values()} for level in LEVELS]}
    scene["ok"] = all(r["golds_positive"] and not r["equals_a_study_value"] and not r["equals_a_target_input"]
                      for r in scene["levels"])
    stated_values = {"R": ctx.x, **ctx.scene_base, **({} if sd.d2 is None else {"D2": ctx.d2_base}), **ctx.extra}
    bounds = bound_checks(ctx)
    base_text = " ".join(ctx.base_sentences)
    stated = {n.name: dg.input_text(ctx.structure, n.name, ctx.display[n.name]) in base_text for n in ctx.structure.inputs}
    v1 = v1_no_cue(ctx)
    k_out = k_out_certificate(ctx)
    feasibility = dict(ctx.bundle.feasibility(ctx.sid))
    if "K" in ctx.bundle.ck.get(ctx.sid, {}):
        feasibility["K_out"] = {"feasible": k_out["feasible"], "reason": k_out["reason"]}
    d2_ok = not d2["feasible"] if sd.d2 is None else (
        not d2["ancestor_of_target"] and d2["gold_unchanged"] and d2["same_unit_as_R"] and d2["changed_values_positive"])
    passed = (all(r["routes_agree"] and r["separated_3x_tol"] and r["gold_positive"] and r["physical"]
                  and r["inside_domain_used"] for r in values)
              and d2_ok and d2["base_graph_certificate"] == "SOLVER_CERTIFIED"
              and all(p["present"] for group in tags.values() for p in group)
              and regime["ok"] and scene["ok"] and all(stated.values()) and v1["gold_equal"]
              and all(b["ok"] for b in bounds) and len(set(stated_values.values())) == len(stated_values)
              and (not k_out["feasible"] or k_out["passed"]))
    return {"structure_id": ctx.sid, "instance": ctx.instance, "signs": list(ctx.signs), "sign_note": sd.sign_note,
            "bound_checks": bounds, "stated_values": stated_values,
            "cue_unit": ctx.unit, "base_input": ctx.x, "base_gold": ctx.base_gold, "values": values,
            "value_notes": ctx.value_notes, "d2": d2, "premises": tags, "inputs_stated": stated, "v1_comparison": v1,
            "displayed_inputs": displayed_inputs(ctx),
            "base_sentences": {"opener": ctx.opener, "scene": ctx.scene_sentence, "scene_values": ctx.value_sentence,
                               "head": ctx.head, "link": ctx.link, "tail": ctx.tail, "anchor": ctx.anchor},
            "scene_sentence": ctx.scene_sentence, "value_sentence": ctx.value_sentence, "link_sentences": ctx.link,
            "isolation_statements": ctx.isolation, "base_notes": list(sd.base_notes), "realizations": ctx.realizations,
            "feasibility": feasibility, "k_out": k_out,
            "domain": {"input": ctx.input_name, "declared": list(ctx.node.domain or ()), "used": list(ctx.domain or ()),
                       "widened": bool(sd.widened), "reason": sd.widened[2] if sd.widened else None, "regime": regime},
            "scene_values": scene, "passed": bool(passed)}


def build_all(toks: dict[str, sp.Tok] | None = None, ids: tuple[str, ...] | None = None, verbose: bool = False) \
        -> dict[str, Any]:
    ids = active().ids if ids is None else ids
    toks = toks or sp.load_tokenizers()
    sets = clause_sets(toks, POOL)
    pools = {pool: len(clause_sets(toks, pool)) for pool in ("FIRST_USE", "CHECK_LATER")}
    minimal: set[tuple[str, int]] = set()
    rows: list[dict[str, Any]] = []
    contexts, dropped, certificates = {}, [], []
    for sid in ids:
        for instance in INSTANCES:
            ctx = Ctx(sid, instance, toks)
            contexts[(sid, instance)] = ctx
            if mover_attr_minimal(ctx, toks):
                minimal.add((sid, instance))
            built = twin_cells(ctx, toks, sets) + ck_cells(ctx, toks)
            controls, out = control_cells(ctx, toks, sets)
            built += controls + natural_cells(ctx)
            rows += built
            dropped += [{"structure_id": sid, "instance": instance, **d} for d in out]
            validity = validity_checks(ctx, built)
            if not validity["ok"]:
                raise ValueError(f"{sid} i{instance}: physically invalid state: {validity}")
            certificates.append({**certificate(ctx), "validity": validity})
            if verbose:
                print(f"built {sid} i{instance}: {len(built)} cells, values {ctx.values}", flush=True)
    pairs = build_pairs(rows, frozenset(minimal))
    return {"rows": rows, "pairs": pairs, "contexts": contexts, "dropped": dropped, "certificates": certificates,
            "clause_sets": sets, "clause_sets_per_pool": pools, "mover_minimal": sorted(minimal),
            "instruction_text": dict(asm.INSTRUCTION_TEXT)}


def pilot_structure(sid: str) -> gr.Structure:
    """The pilot structure, with the computed nodes of `p5d_spec.UNIT_CHANGES` printed in their other unit (values unchanged)."""

    s = p4.structure_of(sid)
    for name, unit in ss.UNIT_CHANGES.get(sid, ()):
        node = s.node(name)
        if node.value is not None or dm.UNITS[node.unit].dim != dm.UNITS[unit].dim:
            raise ValueError(f"{sid}: {name} is not a computed node of the dimension of {unit}")
        s = dataclasses.replace(s, nodes=tuple(dataclasses.replace(n, unit=unit) if n.name == name else n for n in s.nodes))
    return s


PILOT = Bundle(
    name="pilot_5d", ids=PILOT_IDS, specs=ss.SPECS, ck=ss.CK, formulas=ss.FORMULAS, tier_e_dir=TIER_E_DIR,
    pool_components=ss.POOL_COMPONENTS, mover_verbs=ss.MOVER_VERBS, load_structure=pilot_structure,
    r_input=lambda sid: ps.SPECS[sid].r.input_name, physically_valid=pilot_physically_valid, regime_check=pilot_regime_check,
    ck_spec=sp.ck_spec, feasibility=sp.feasibility, v1_rows=sp.v1_rows, k_boundary=pilot_k_boundary,
    k_ratio_key="value_over_surface_field")
