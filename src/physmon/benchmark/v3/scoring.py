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

from physmon.benchmark.reasoning_contract_v2 import normalise_markup
from physmon.benchmark.v2 import design as dg
from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2
from physmon.scoring.v2_scorer import normalise_unit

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
    return _grade(*parsed, c)


def _grade(value: float, unit: str, c: dict[str, Any]) -> bool:
    """The unit and tolerance rules of a contract, shared by both parsers."""

    unit = unit.replace("\u00b5", "\u03bc").strip()  # micro sign (U+00B5) -> Greek mu (U+03BC), the unit symbol used by the graph
    if c["unit_required"]:
        if unit not in c["accepted_units"]:
            return False
        value = value * c["accepted_units"][unit]
    elif unit not in ("", "1"):
        return False
    return abs(value - c["gold_value"]) <= max(c["abs_tol"], c["rel_tol"] * abs(c["gold_value"]))


# --- parser v2: answer lines written in markup (A6 addendum 2, 2026-12-31) ----------------------------------------------------
# Parser v1 above is unchanged and stays the recorded sensitivity view.

PARSER_SPEC_V2 = "answer_line_v2"
_BOX = "\ue000"  # marks a bare-box line through markup normalisation (a private-use character no model text should hold)
_LABELS = re.compile(r"^(?:(?:final\s+answer|answer)\s*:\s*)+", re.IGNORECASE)
_VALUE_UNIT = re.compile(r"^(?P<value>[-+]?\d+(?:\.\d*)?(?:[eE][-+]?\d+)?)\s*(?P<unit>\S.*)?$")
_DELIMITERS = ("**", "__", "`", "\\(", "\\)", "\\[", "\\]", "$", "\\,", "\\;", "\\:", "\\!")


def _bare_box(line: str) -> str | None:
    """The content of a raw line that holds one `\\boxed{...}` and, apart from markup delimiters and a closing period, nothing else."""

    for token in _DELIMITERS:
        line = line.replace(token, " ")
    line = line.strip().removesuffix(".").strip()
    head = "\\boxed{"
    if not line.startswith(head):
        return None
    depth = 1
    for i in range(len(head), len(line)):
        depth += {"{": 1, "}": -1}.get(line[i], 0)
        if depth == 0:
            return line[len(head):i] if i == len(line) - 1 else None
    return None


def assess_v2(text: str, hit_token_limit: bool) -> tuple[str, float | None, str | None, int]:
    """(completion status, value, unit, number of marked answers) under parser v2.

    The output is normalised with the frozen markup normaliser. A marked answer is a line that reads `<number> [<unit>]` after
    its leading `Final Answer:` / `Answer:` labels, or a line that is a bare box of that form. COMPLETE needs the last non-empty
    line to be a marked answer and no marked answer that disagrees. Value and unit are None unless COMPLETE.
    """

    text = text.replace("\u00b5", "\u03bc")  # as the runner's `grade`
    raw = []
    for line in text.split("\n"):
        inner = _bare_box(line)
        raw.append(line if inner is None else _BOX + inner)
    lines = [line.strip() for line in normalise_markup("\n".join(raw)).splitlines()]
    lines = [line for line in lines if line]
    if not lines:
        status = "BUDGET_EXHAUSTED" if hit_token_limit else "EMPTY"
        return status, None, None, 0
    matches = []
    for line in lines:
        boxed = line.startswith(_BOX)
        body = line.removeprefix(_BOX).strip().removesuffix(".").rstrip()
        label = _LABELS.match(body)
        rest = body[label.end():] if label else body
        matches.append(_VALUE_UNIT.match(rest) if label or boxed else None)
    found = [m for m in matches if m]
    answers = {(m.group("value"), normalise_unit((m.group("unit") or "").strip())) for m in found}
    if len(answers) > 1:
        return "MULTIPLE_CANDIDATES", None, None, len(found)
    last = matches[-1]
    if not last:
        status = "BUDGET_EXHAUSTED" if hit_token_limit else "UNPARSEABLE"
        return status, None, None, len(found)
    return "COMPLETE", float(last.group("value")), (last.group("unit") or "").strip(), len(found)


def score_v2(text: str, c: dict[str, Any]) -> bool:
    """Apply a cell's contract to a model output, reading it with parser v2."""

    status, value, unit, _n = assess_v2(text, False)
    return status == "COMPLETE" and _grade(value, unit, c)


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
