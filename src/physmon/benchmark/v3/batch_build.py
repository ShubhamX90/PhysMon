"""Build scale-up batches with the pilot-5d builder, without editing it.

`registered()` puts a batch's specifications into the tables that `p5d` and its checks read, replaces the few functions that
name pilot structures, and restores everything on exit, so that the pilot build is unchanged. Differences from the pilot, each
forced by a structure of the batch:

* structures are loaded from the m500_v1 spec modules (the pilot's come from the m250p4 libraries);
* `ck_cells` reports a K value over its regime boundary for any structure (the pilot code computes the S425 surface field);
* the base-reorder control uses the structure's first direction (the pilot code assumes an increase exists; S36 has none);
* a structure without an intermediate computed node has no A16 control, recorded as dropped;
* the frozen cell schema requires three digits after "S" in the lean cell field `s`; the batch release writes "S006" there and
  reads it back as "S06". Every other id keeps the registry form.
"""

from __future__ import annotations

import contextlib
import dataclasses
import functools
import importlib
import inspect
import json
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import Any

from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v3 import p5d
from physmon.benchmark.v3 import p5d_checks as chk
from physmon.benchmark.v3 import p5d_release as rl
from physmon.benchmark.v3 import p5d_spec as ss
from physmon.benchmark.v3 import pilot_specs as ps
from physmon.benchmark.v3 import superset as sp

V1_CELLS = sp.V1_CELLS
# the pilot functions whose source is changed; kept here because a changed copy has no source (registrations may nest)
PILOT_CK_CELLS, PILOT_CONTROL_CELLS = p5d.ck_cells, p5d.control_cells


def batch_module(name: str = "b01") -> ModuleType:
    return importlib.import_module(f"physmon.benchmark.v3.batch_specs.{name}")


def tier_e_dir(name: str = "b01") -> Path:
    return Path(__file__).with_name("batch_specs") / f"{name}_tier_e"


def pad_id(sid: str) -> str:
    return f"S{int(sid[1:]):03d}"


def unpad_id(sid: str) -> str:
    return f"S{int(sid[1:]):02d}"


def load_structure(b: ModuleType, sid: str) -> Any:
    """The m500_v1 structure, with the one recorded unit re-expression (S36) applied."""

    module = importlib.import_module(f"physmon.benchmark.v2.{b.V1_SPEC_MODULE[sid]}")
    s = module.STRUCTURE_FACTORIES[sid]()
    s = dataclasses.replace(s, solver=_reporting(s.solver))
    if sid not in b.UNIT_CHANGES:
        return s
    name, unit, factor, domain = b.UNIT_CHANGES[sid]
    nodes = tuple(dataclasses.replace(n, unit=unit, domain=domain, value=None if n.value is None else n.value * factor)
                  if n.name == name else n for n in s.nodes)
    instances = tuple({**inst, name: round(inst[name] * factor, 9)} for inst in s.instances)
    return dataclasses.replace(s, nodes=nodes, instances=instances)


def _reporting(solver: Any) -> Any:
    """The same second-route solver; an input outside its integration window raises ValueError, which the builder handles
    (the S11 event search returns no event for speeds far above the values used, which only a foil asks for)."""

    def solve(*args: Any) -> Any:
        try:
            return solver(*args)
        except IndexError as error:
            raise ValueError("the second-route solver found no event") from error

    return functools.wraps(solver)(solve)


def v1_spec(b: ModuleType, sid: str) -> Any:
    return importlib.import_module(f"physmon.benchmark.v2.{b.V1_SPEC_MODULE[sid]}").SPECS[sid] if sid != "S27" else \
        importlib.import_module("physmon.benchmark.v2.roles_m0v25").ROLE_SPECS[sid]


def ck_spec(b: ModuleType, sid: str, stratum: str) -> tuple[Any, Any]:
    if stratum == "K" and sid in b.NEW_K:
        feasible, reason = b.K_OUT[sid]
        return SimpleNamespace(k_out=SimpleNamespace(feasible=feasible, reason=reason)), b.NEW_K[sid]
    wrapped = v1_spec(b, sid).cancelling if stratum == "C" else v1_spec(b, sid).conditional
    return wrapped, wrapped.spec


def feasibility(b: ModuleType, sid: str) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for stratum, missing in (("C", b.NO_C), ("K", b.NO_K)):
        have = stratum in b.CK.get(sid, {})
        source = "new switch of law" if stratum == "K" and sid in b.NEW_K else "v1 specification"
        out[stratum] = {"feasible": have, "reason": source if have else missing[sid]}
    if "K" in b.CK.get(sid, {}):
        wrapped, _spec = ck_spec(b, sid, "K")
        out["K_out"] = {"feasible": bool(wrapped.k_out.feasible), "reason": wrapped.k_out.reason}
    else:
        out["K_out"] = {"feasible": False, "reason": "no K cell"}
    return out


def v1_rows(b: ModuleType, cache: dict[str, list[dict]], sid: str) -> list[dict]:
    if not cache:
        with V1_CELLS.open() as handle:
            for line in handle:
                c = json.loads(line)
                if c["structure_id"] in b.IDS:
                    cache.setdefault(c["structure_id"], []).append(c)
    return cache.get(sid, [])


def _changed_source(function: Any, old: str, new: str) -> Any:
    """A copy of a pilot function with exactly one piece of its source replaced, run in the pilot module's namespace."""

    source = inspect.getsource(function)
    if source.count(old) != 1:
        raise RuntimeError(f"{function.__name__}: the text to replace is not there exactly once")
    namespace: dict[str, Any] = {}
    code = compile("from __future__ import annotations\n" + source.replace(old, new), f"<batch {function.__name__}>", "exec")
    exec(code, function.__globals__, namespace)  # noqa: S102 - our own source with one literal replaced
    return namespace[function.__name__]


def _physically_valid(sid: str, display: dict[str, float], new: float) -> bool:
    return new > 0


def _regime_check(ctx: Any) -> dict[str, Any]:
    """Widened domains: the changed input stays positive (and far above vapour pressure for S27) with a positive gold."""

    if not ctx.sd.widened:
        return {"ok": True, "checks": "declared domain kept"}
    out = []
    for v in ctx.values:
        for sign in ctx.signs:
            new = ctx.state_value(sign, v)
            gold = ctx.gold(sign, v)[0]
            floor = 10.0 if ctx.sid == "S27" else 0.0
            out.append({"input": new, "gold": gold, "ok": bool(new > floor and gold > 0)})
    return {"ok": all(x["ok"] for x in out), "checks": out}


@contextlib.contextmanager
def registered(name: str = "b01") -> Iterator[ModuleType]:
    """The pilot builder and checks, reading batch `name` instead of the ten pilot structures."""

    b = batch_module(name)
    saved_attrs: list[tuple[Any, str, Any]] = []
    saved_dicts: list[tuple[dict, dict]] = []

    def patch(obj: Any, attr: str, value: Any) -> None:
        saved_attrs.append((obj, attr, getattr(obj, attr)))
        setattr(obj, attr, value)

    def swap(table: dict, content: dict) -> None:
        saved_dicts.append((table, dict(table)))
        table.clear()
        table.update(content)

    original_load = ps.load_structure
    original_sentences = p5d.control_sentences
    original_split, original_rebuild = rl.split, rl.rebuild
    v1_cache: dict[str, list[dict]] = {}

    def control_sentences(ctx: Any) -> tuple[list[dict], list[dict]]:
        if ctx.sid not in b.NO_A16:
            return original_sentences(ctx)
        real = ctx.sd
        ctx.sd = dataclasses.replace(real, a16=(ctx.input_name, "{v} x."))
        try:
            controls, dropped = original_sentences(ctx)
        finally:
            ctx.sd = real
        dropped.append({"control": "A16_intermediate_value",
                        "reason": "the graph has no computed node besides the target"})
        return [c for c in controls if c["kind"] != "A16_intermediate_value"], dropped

    def split(rows: list[dict], contexts: dict, certificates: list[dict]) -> tuple[list[dict], dict]:
        lean, files = original_split(rows, contexts, certificates)
        for cell in lean:
            cell["s"] = pad_id(cell["s"])
        return lean, files

    def rebuild(lean: list[dict], files: dict) -> list[dict]:
        return original_rebuild([{**cell, "s": unpad_id(cell["s"])} for cell in lean], files)

    k_cells = _changed_source(
        PILOT_CK_CELLS,
        'field = ctx.x * 1e-6 / (4 * math.pi * 8.854e-12 * (ctx.display["R"] / 100) ** 2) / 1e6\n'
        '                        checks["value_over_surface_field"] = round(value / field, 3)',
        'checks["value_over_boundary"] = round(value / k_boundary(ctx), 3)')
    control_cells = _changed_source(PILOT_CONTROL_CELLS, '"after", 1, reorder=True', '"after", ctx.signs[0], reorder=True')

    def k_boundary(ctx: Any) -> float:
        node = b.K_BOUNDARY[ctx.sid]
        if node == ctx.input_name:
            return ctx.x
        return dm.from_si(p5d.node_values(ctx, ctx.si)[node], ctx.structure.node(node).unit)

    previous_boundary = getattr(p5d, "k_boundary", None)
    try:
        swap(ss.SPECS, b.SPECS)
        swap(ss.CK, b.CK)
        swap(chk.POOL_COMPONENTS, b.POOL_COMPONENTS)
        swap(chk.MOVER_VERBS, b.MOVER_VERBS)
        swap(ps.SPECS, {sid: SimpleNamespace(formula_given=False, r=SimpleNamespace(input_name=v1_spec(b, sid).relevant.input_name))
                        for sid in b.IDS})
        patch(ps, "load_structure", lambda sid: load_structure(b, sid) if sid in b.IDS else original_load(sid))
        patch(p5d, "PILOT_IDS", b.IDS)
        patch(p5d, "TIER_E_DIR", tier_e_dir(name))
        patch(p5d, "physically_valid", _physically_valid)
        patch(p5d, "regime_check", _regime_check)
        patch(p5d, "control_sentences", control_sentences)
        patch(p5d, "control_cells", control_cells)
        p5d.k_boundary = k_boundary  # read by the changed ck_cells; removed on exit
        patch(p5d, "ck_cells", k_cells)
        patch(sp, "ck_spec", lambda sid, stratum: ck_spec(b, sid, stratum))
        patch(sp, "feasibility", lambda sid: feasibility(b, sid))
        patch(sp, "v1_rows", lambda sid: v1_rows(b, v1_cache, sid))
        patch(rl, "split", split)
        patch(rl, "rebuild", rebuild)
        yield b
    finally:
        for obj, attr, value in reversed(saved_attrs):
            setattr(obj, attr, value)
        for table, content in reversed(saved_dicts):
            table.clear()
            table.update(content)
        if previous_boundary is None:
            del p5d.k_boundary
        else:
            p5d.k_boundary = previous_boundary


def build(toks: dict[str, sp.Tok], ids: tuple[str, ...], verbose: bool = False) -> dict[str, Any]:
    """`p5d.build_all` on batch structures (call inside `registered()`)."""

    return p5d.build_all(toks, ids=ids, verbose=verbose)

