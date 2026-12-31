"""Cell pools shared by every m500_v2 analysis (A6 addendum 3, 2026-12-31).

`p5d.control_cells` builds a `no_cue` twin of the two comparison controls: the comparison question with its reference
sentence removed. That question needs a value the text never states, so the cell is unanswerable by construction. It
stays in the builds (pairing record, probe of invented values) but never enters a pool of answerable no-cue cells.
"""

from __future__ import annotations

from typing import Any

COMPARISON_QUESTIONS = ("compare_difference", "compare_ratio")


def unanswerable_by_construction(cell: dict[str, Any]) -> bool:
    """A no-cue cell whose question asks about a reference value that its text does not state."""

    return cell.get("kind") == "no_cue" and cell.get("qkey") in COMPARISON_QUESTIONS


def answerable_no_cue(cell: dict[str, Any]) -> bool:
    """The no-cue pool: no cue sentence, and a question the text can answer."""

    return cell.get("kind") == "no_cue" and not unanswerable_by_construction(cell)
