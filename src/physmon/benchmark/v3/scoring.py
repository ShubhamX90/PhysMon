"""Per-cell scoring contract and the R-separation check (fix F6).

Each cell carries: the answer-format instruction (also printed in the prompt), the parser spec name, an absolute and a relative
tolerance, and the unit rules. Every R-type cell must change the gold by at least 3x the relative tolerance; values that fail
are regenerated with the existing value-hygiene rules (`rolevalue_v2.value_hygiene`).
"""

from __future__ import annotations

import math
import re
from types import SimpleNamespace
from typing import Any

from physmon.benchmark.v2 import design as dg
from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2

CONTRACT_VERSION = "v3-scoring-contract-1"
PARSER_SPEC = "answer_line_v1"  # the last line `Answer: <number> <unit>`; same grammar as parser.PRIMARY_ANSWER_PATTERN
REL_TOL = 0.01
ABS_TOL = 1e-9  # float noise only; the zero golds (A12 K_out of S006/S042, a blown fuse) are graded exact
MIN_SEPARATION = 3.0 * REL_TOL  # an R-type cell must move the gold by at least this relative amount
FORMAT_LINE = "Give your final answer on the last line as 'Answer: <number> <unit>'."
FORMAT_LINE_DIMENSIONLESS = "Give your final answer on the last line as 'Answer: <number>' (a pure number, no unit)."

_ANSWER = re.compile(r"^\s*Answer\s*:\s*(?P<value>[-+]?\d+(?:\.\d*)?(?:[eE][-+]?\d+)?)\s*(?P<unit>\S.*)?$", re.IGNORECASE)


def parse_answer_line(text: str) -> tuple[float, str] | None:
    """The contract parser: the last non-empty line must be `Answer: <number> [<unit>]`."""

    lines = [line for line in text.strip().splitlines() if line.strip()]
    if not lines:
        return None
    match = _ANSWER.match(lines[-1])
    if not match:
        return None
    # A closing period ends the sentence, not the unit ("Answer: 0.5 A."). The runner's completeness check already reads it so
    # (s327 `assess` via `normalise_unit`); this parser did not, and graded such answers wrong (A6 feasibility check 2, 2026-12-30).
    unit = (match.group("unit") or "").strip()
    if unit.endswith("."):
        unit = unit[:-1].rstrip()
    return float(match.group("value")), unit


def format_line(unit: str) -> str:
    return FORMAT_LINE_DIMENSIONLESS if unit in ("1", "") else FORMAT_LINE


def contract(gold: float, unit: str, equivalent_unit: str | None) -> dict[str, Any]:
    """The scoring contract of one cell."""

    accepted = {unit: 1.0}
    if equivalent_unit:
        accepted[equivalent_unit] = dm.convert(1.0, equivalent_unit, unit)
    return {"contract_version": CONTRACT_VERSION, "answer_format_instruction": format_line(unit),
            "parser_spec": PARSER_SPEC, "rel_tol": REL_TOL, "abs_tol": ABS_TOL, "gold_value": gold, "gold_unit": unit,
            "unit_required": unit not in ("1", ""), "accepted_units": accepted,
            "unit_rule": "the number is converted to the gold unit with the listed factor before comparison; any other unit "
                         "scores as wrong"}


def score(answer_text: str, c: dict[str, Any]) -> bool:
    """Apply a cell's contract to a model output."""

    parsed = parse_answer_line(answer_text)
    if parsed is None:
        return False
    value, unit = parsed
    unit = unit.replace("\u00b5", "\u03bc").strip()  # micro sign (U+00B5) -> Greek mu (U+03BC), the unit symbol used by the graph
    if c["unit_required"]:
        if unit not in c["accepted_units"]:
            return False
        value = value * c["accepted_units"][unit]
    elif unit not in ("", "1"):
        return False
    return abs(value - c["gold_value"]) <= max(c["abs_tol"], c["rel_tol"] * abs(c["gold_value"]))


# --- gold through the graph ---------------------------------------------------------------------------------------------------

def gold_through_graph(structure: gr.Structure, instance: int, input_name: str, op: str, unit: str,
                       value: float) -> tuple[float, float]:
    """(graph route, solver route) of the gold when `value` (display `unit`) enters `input_name` by `op`."""

    wiring = SimpleNamespace(unit=unit, relevant=rv.RelevantWiring(input_name, op, ""))
    si = rv.display_inputs_si(structure, instance)
    return rv.gold_r(structure, si, wiring, value)  # type: ignore[arg-type]


def relative_change(gold_r: float, gold_base: float) -> float:
    return abs(gold_r / gold_base - 1.0)


def separation_ok(gold_r: float, gold_base: float) -> bool:
    return math.isfinite(gold_r) and relative_change(gold_r, gold_base) >= MIN_SEPARATION


def check_values(structure: gr.Structure, instance: int, input_name: str, op: str, unit: str,
                 values: tuple[float, ...]) -> list[dict[str, Any]]:
    """Per value: gold, relative change, agreement of the two routes, separation and hygiene."""

    base = dg.gold_for(structure, dict(structure.instances[instance]))
    golds = [gold_through_graph(structure, instance, input_name, op, unit, v) for v in values]
    all_golds = [base, *[g for g, _s in golds]]
    out = []
    for v, (g, s) in zip(values, golds, strict=True):
        hygiene = r2.value_hygiene(structure, instance, v, all_golds)
        out.append({"value": v, "gold": g, "solver_gold": s, "routes_agree": math.isclose(g, s, rel_tol=1e-6),
                    "relative_change": relative_change(g, base), "separated": separation_ok(g, base),
                    "hygiene_ok": hygiene["ok"], "hygiene": hygiene})
    return out


def regenerate_value(structure: gr.Structure, instance: int, input_name: str, op: str, unit: str, value: float,
                     keep: tuple[float, ...]) -> float | None:
    """The first candidate (a deterministic ladder of multiples of `value`) that is separated, passes value hygiene against the
    other values' golds and is not already used; None when nothing on the ladder works."""

    base = dg.gold_for(structure, dict(structure.instances[instance]))
    golds = [base]
    for k in keep:
        golds.append(gold_through_graph(structure, instance, input_name, op, unit, k)[0])
    for factor in (1.25, 1.5, 1.75, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 15.0, 20.0, 30.0, 50.0):
        candidate = float(f"{value * factor:.2g}")
        if candidate in keep or candidate <= 0:
            continue
        try:
            g, s = gold_through_graph(structure, instance, input_name, op, unit, candidate)
        except (ValueError, ZeroDivisionError, OverflowError):
            continue
        if not (math.isfinite(g) and math.isclose(g, s, rel_tol=1e-6) and separation_ok(g, base)):
            continue
        if r2.value_hygiene(structure, instance, candidate, [*golds, g])["ok"]:
            return candidate
    return None
