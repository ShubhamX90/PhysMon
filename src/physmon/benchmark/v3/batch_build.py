"""Build scale-up batches with the pilot-5d builder.

`bundle()` collects what the builder reads for one batch (`p5d.Bundle`): the specifications, the tables and the few hooks that
differ from the pilot. `registered()` makes it the active bundle and restores the previous one on exit. The builder itself is
the same code for the pilot and for every batch; no function is replaced and no source is changed. Differences from the pilot,
each forced by a structure of the batch:

* structures are loaded from the m500_v1 spec modules (the pilot's come from the m250p4 libraries);
* a K value is reported over the regime boundary of its own structure;
* a structure without an intermediate computed node has no A16 control, recorded as dropped;
* the frozen cell schema requires three digits after "S" in the lean cell field `s`; the batch release writes "S006" there and
  reads it back as "S06". Every other id keeps the registry form.
"""

from __future__ import annotations

import contextlib
import dataclasses
import functools
import importlib
import json
import math
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import Any

from physmon.benchmark.v2 import design as dg
from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v3 import p5d
from physmon.benchmark.v3 import superset as sp

V1_CELLS = sp.V1_CELLS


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
    if render := getattr(b, "RENDER_CHANGES", {}).get(sid):  # a target printed in another unit (batch 4)
        s = dataclasses.replace(s, render=dataclasses.replace(s.render, target_unit=render["target_unit"],
                                                              equivalent_unit=render["equivalent_unit"]))
    if sid not in b.UNIT_CHANGES:
        return _full_precision(s)
    changes = b.UNIT_CHANGES[sid]
    if isinstance(changes[0], str):  # one change (batch 1); a tuple of changes otherwise
        changes = (changes,)
    for name, unit, factor, domain in changes:  # a computed node has no instance value: only its unit changes
        nodes = tuple(dataclasses.replace(n, unit=unit, domain=domain, value=None if n.value is None else n.value * factor)
                      if n.name == name else n for n in s.nodes)
        instances = tuple({**inst, name: _scaled(inst[name], factor)} if name in inst else dict(inst)
                          for inst in s.instances)
        s = dataclasses.replace(s, nodes=nodes, instances=instances)
    return _full_precision(s)


def _scaled(value: float, factor: float) -> float:
    """A re-expressed input, rounded to nine decimals unless that would change it (batch 7: the Stefan-Boltzmann constant of
    S664 is 5.67e-8 in W/(m^2*K^4), and nine decimals leave 5.7e-8)."""

    exact = value * factor
    rounded = round(exact, 9)
    return rounded if math.isclose(rounded, exact, rel_tol=1e-9) else float(f"{exact:.12g}")


def _full_precision(s: Any) -> Any:
    """A printed given carries the figures the gold computation reads (A12 rule 19; batch 6: the silver atomic mass of S366
    and S367 was printed 107.9 while the gold read 107.87). Only an input whose text does not parse back to its value in one
    of the built instances gets a longer format; every other structure prints exactly as before."""

    formats = {}
    for node in s.inputs:
        values = [float(s.instances[i][node.name]) for i in p5d.INSTANCES]

        def exact(text: str, value: float) -> bool:
            return math.isclose(float(text), value, rel_tol=1e-9, abs_tol=1e-15)

        if not all(exact(dg.input_text(s, node.name, v), v) for v in values):
            formats[node.name] = next(f".{n}g" for n in range(1, 18) if all(exact(format(v, f".{n}g"), v) for v in values))
    if not formats:
        return s
    return dataclasses.replace(s, render=dataclasses.replace(s.render, formats={**s.render.formats, **formats}))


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
    """The v1 role specification; the M0 modules hold theirs in `ROLE_SPECS` only."""

    module = importlib.import_module(f"physmon.benchmark.v2.{b.V1_SPEC_MODULE[sid]}")
    specs = getattr(module, "SPECS", {})
    return specs[sid] if sid in specs else module.ROLE_SPECS[sid]


def ck_spec(b: ModuleType, sid: str, stratum: str) -> tuple[Any, Any]:
    if stratum == "K" and sid in b.NEW_K:
        entry = b.CK[sid]["K"]
        return SimpleNamespace(k_out=SimpleNamespace(feasible=entry["kout"] is not None, reason=entry["kout_reason"])), \
            b.NEW_K[sid]
    wrapped = v1_spec(b, sid).cancelling if stratum == "C" else v1_spec(b, sid).conditional
    return wrapped, wrapped.spec


def feasibility(b: ModuleType, sid: str) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for stratum, missing in (("C", b.NO_C), ("K", b.NO_K)):
        have = stratum in b.CK.get(sid, {})
        source = "new switch of law" if stratum == "K" and sid in b.NEW_K else "v1 specification"
        out[stratum] = {"feasible": have, "reason": source if have else missing[sid]}
    if "K" in b.CK.get(sid, {}):
        entry = b.CK[sid]["K"]
        out["K_out"] = {"feasible": entry["kout"] is not None, "reason": entry["kout_reason"]}
    else:
        out["K_out"] = {"feasible": False, "reason": "no K cell"}
    return out


def v1_rows(b: ModuleType, cache: dict[str, list[dict]], sid: str) -> list[dict]:
    if not cache:
        with V1_CELLS.open() as handle:
            for line in handle:
                c = json.loads(line)
                if c["structure_id"] in b.IDS:
                    if render := getattr(b, "RENDER_CHANGES", {}).get(c["structure_id"]):  # the v1 gold in the new unit
                        c = {**c, "gold_value": c["gold_value"] * render["factor"]}
                    cache.setdefault(c["structure_id"], []).append(c)
    return cache.get(sid, [])


def physically_valid(sid: str, display: dict[str, float], new: float) -> bool:
    return new > 0


def regime_check(ctx: Any) -> dict[str, Any]:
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


def k_boundary(b: ModuleType, ctx: Any) -> float:
    """The value of the K quantity at which the regime switches: an input, a computed node or an expression of the inputs (in
    SI units, which is the stated unit where an expression is used)."""

    node = b.K_BOUNDARY[ctx.sid]
    if node == ctx.input_name:
        return ctx.x
    if node not in {n.name for n in ctx.structure.nodes}:
        return float(rv._eval_expr(node, ctx.structure, p5d.node_values(ctx, ctx.si), 0.0))
    return dm.from_si(p5d.node_values(ctx, ctx.si)[node], ctx.structure.node(node).unit)


def display_unit_problems(b: ModuleType) -> list[str]:
    """A12 addendum 2, rule 6: "1" is never a display unit. A dimensionless output is printed bare; a stated amount, a D2
    value or a C/K quantity must have a unit."""

    out = []
    for sid in b.IDS:
        declared = [("C/K " + stratum, e["unit"]) for stratum, e in b.CK.get(sid, {}).items()]
        sd = b.SPECS.get(sid)
        if sd is not None and sd.d2 is not None:
            declared.append(("D2", sd.d2.unit))
        changes = b.UNIT_CHANGES.get(sid, ())
        for change in ((changes,) if changes and isinstance(changes[0], str) else changes):
            declared.append(("re-expressed " + change[0], change[1]))
        # a dimensionless K threshold or C count is a quantity without a unit and is printed bare (A12 addendum 2, rule 6;
        # addendum 8; batch 6: the turn number of S47)
        out += [f"{sid} {what}: display unit '1'" for what, unit in declared if unit == "1" and what not in ("C/K K", "C/K C")]
    return out


def bundle(name: str = "b01") -> p5d.Bundle:
    b = batch_module(name)
    if problems := display_unit_problems(b):
        raise ValueError(f"{name}: {problems}")
    cache: dict[str, list[dict]] = {}
    return p5d.Bundle(
        name=b.BATCH_ID, ids=b.IDS, specs=b.SPECS, ck=b.CK, formulas=b.FORMULAS, tier_e_dir=tier_e_dir(name),
        pool_components=b.POOL_COMPONENTS, mover_verbs=b.MOVER_VERBS,
        load_structure=functools.partial(load_structure, b), r_input=lambda sid: v1_spec(b, sid).relevant.input_name,
        physically_valid=physically_valid, regime_check=regime_check, ck_spec=functools.partial(ck_spec, b),
        feasibility=functools.partial(feasibility, b), v1_rows=functools.partial(v1_rows, b, cache),
        k_boundary=functools.partial(k_boundary, b), no_a16=frozenset(b.NO_A16), lean_id=pad_id, full_id=unpad_id)


@contextlib.contextmanager
def registered(name: str = "b01") -> Iterator[ModuleType]:
    """The pilot builder and checks, reading batch `name` instead of the ten pilot structures."""

    with p5d.use(bundle(name)):
        yield batch_module(name)


def build(toks: dict[str, sp.Tok], ids: tuple[str, ...], verbose: bool = False) -> dict[str, Any]:
    """`p5d.build_all` on batch structures (call inside `registered()`)."""

    return p5d.build_all(toks, ids=ids, verbose=verbose)
