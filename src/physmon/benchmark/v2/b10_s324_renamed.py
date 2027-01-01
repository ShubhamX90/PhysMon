"""S324 of `roles_m250p3_acwaves` with its thick-string diameter input renamed from `d2` to `dk` (m500_v2 batch 10).

The m500_v2 text layer uses the field `d2` for the stated value of the same-object (D2) attribute, so an input of that name
cannot be printed. Only the name changes: the same graph, values, instances, solver (positional, by input order), golds and
C specification. The frozen v1 module is not edited.
"""

from __future__ import annotations

import dataclasses
import re

from physmon.benchmark.v2 import roles_m250p3_acwaves as _v1

OLD, NEW = "d2", "dk"


def _rename(text: str | None) -> str | None:
    return None if text is None else re.sub(rf"\b{OLD}\b", NEW, text)


def _factory():
    s = _v1.STRUCTURE_FACTORIES["S324"]()
    nodes = tuple(dataclasses.replace(n, name=NEW if n.name == OLD else n.name, expr=_rename(n.expr)) for n in s.nodes)
    assumptions = tuple(dataclasses.replace(a, applies_to=tuple(_rename(x) for x in a.applies_to)) for a in s.assumptions)
    instances = tuple({NEW if k == OLD else k: v for k, v in inst.items()} for inst in s.instances)
    render = dataclasses.replace(s.render, context=s.render.context.replace("{" + OLD + "}", "{" + NEW + "}"))
    return dataclasses.replace(s, nodes=nodes, assumptions=assumptions, instances=instances, render=render)


_wrapped = _v1.SPECS["S324"].cancelling
_spec = dataclasses.replace(_wrapped.spec, expr_with_q=_rename(_wrapped.spec.expr_with_q), wrong_law=_rename(_wrapped.spec.wrong_law))
STRUCTURE_FACTORIES = {"S324": _factory}
SPECS = {"S324": dataclasses.replace(_v1.SPECS["S324"], cancelling=dataclasses.replace(_wrapped, spec=_spec))}
