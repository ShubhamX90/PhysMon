"""Controls (fix F2): non-governing distractors, positive-comparison role reversal and convertible-unit cells.

* Distractors are written as natural scene parts in the sentence shape of an R sentence (same frame family, same tails), with a
  second apparatus "B" whose reading is a numeral near, equal to or far from the gold. No flag word occurs.
* Role reversal is a positive comparison: "by how much is X larger than that of B" (difference) or "how many times larger"
  (ratio), with B chosen so that the gold is positive.
* The convertible-unit cell states the distractor in an equivalent unit (a real unit change); where the target unit has no
  convertible unit the cell is dropped and the reason recorded.
"""

from __future__ import annotations

from typing import Any

from physmon.benchmark.v2 import design as dg
from physmon.benchmark.v2 import dimensions as dm
from physmon.benchmark.v2 import graph as gr
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2
from physmon.benchmark.v3.cuespec import CueSpec

DISTRACTOR_KINDS = ("nongov_same_unit_exact", "nongov_same_unit_near_high_overlap", "nongov_same_unit_near_low_overlap",
                    "nongov_same_unit_moderate", "nongov_same_unit_far", "nongov_incompatible_unit_same_digits",
                    "nongov_convertible_unit_same_magnitude")
REVERSAL_KINDS = ("compare_difference", "compare_ratio")
REVERSAL_FACTORS = (0.6, 0.55, 0.65, 0.7, 0.5, 0.45, 0.75)


def distractor_value(structure: gr.Structure, kind: str, gold: float) -> dict[str, Any]:
    """The numeral and unit of one distractor kind, or `feasible False` with the reason."""

    target_unit = structure.render.target_unit
    out: dict[str, Any] = {"control": kind, "feasible": True, "reason": "", "value": None, "unit": target_unit}

    def fail(reason: str) -> dict[str, Any]:
        out.update(feasible=False, reason=reason)
        return out

    if kind == "nongov_same_unit_exact":
        out["value"] = float(f"{abs(gold):.4g}")
    elif kind in ("nongov_same_unit_near_high_overlap", "nongov_same_unit_near_low_overlap"):
        value = dg._near_candidates(gold, kind.endswith("high_overlap"))
        if value is None:
            return fail("no near-match numeral within the band with the required shared leading digits")
        out["value"] = value
    elif kind == "nongov_same_unit_moderate":
        out["value"] = float(f"{abs(gold) * dg.MODERATE_FACTOR:.3g}")
    elif kind == "nongov_same_unit_far":
        out["value"] = float(f"{abs(gold) * dg.FAR_FACTOR:.3g}")
    elif kind == "nongov_incompatible_unit_same_digits":
        out["value"] = float(f"{abs(gold):.4g}")
        out["unit"] = structure.render.incompatible_unit
    elif kind == "nongov_convertible_unit_same_magnitude":
        eq = structure.render.equivalent_unit
        if not eq:
            return fail(f"the target unit {target_unit} has no convertible unit defined in the graph's render spec")
        out["value"] = float(f"{dm.convert(abs(gold), target_unit, eq):.4g}")
        out["unit"] = eq
    else:
        raise KeyError(kind)
    return out


def distractor_pp(spec: CueSpec, kind: str, value: float, unit: str) -> tuple[str, str]:
    """(subject, participle phrase) of a distractor cue."""

    d = spec.distractor
    if kind == "nongov_incompatible_unit_same_digits":
        return d.incompat_np, d.incompat_pp.format(v=rv._fmt(value), u=dg.display_unit(unit))
    return d.np, d.pp.format(v=rv._fmt(value), u=dg.display_unit(unit))


def reference_value(structure: gr.Structure, gold: float) -> float | None:
    """B for the positive comparison: smaller than the gold, a numeral with at most one leading digit in common with it."""

    for factor in REVERSAL_FACTORS:
        value = float(f"{abs(gold) * factor:.3g}")
        if value > 0 and r2.digit_overlap(value, gold) <= 1 and value < abs(gold):
            return value
    return None


def comparison(structure: gr.Structure, spec: CueSpec, gold: float) -> dict[str, Any]:
    """Both positive-comparison cells (difference and ratio) with positive golds, or the reason they are infeasible."""

    b = reference_value(structure, gold)
    if b is None:
        return {"feasible": False, "reason": "no reference numeral below the gold with low digit overlap"}
    b_shown = float(rv._fmt(b))
    qp = structure.render.quantity_phrase
    ref = spec.distractor.ref_name
    return {
        "feasible": True, "reference_value": b_shown, "unit": structure.render.target_unit,
        "compare_difference": {"question": f"By how much does the {qp} exceed that of {ref}?",
                               "gold": gold - b_shown, "unit": structure.render.target_unit},
        "compare_ratio": {"question": f"How many times larger is the {qp} than that of {ref}?",
                          "gold": gold / b_shown, "unit": "1"},
    }
