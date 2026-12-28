"""No-numbers recall probes (s329): no digit in any probe body, the same text on every render, and the letter rules."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("s329", ROOT / "scripts/v3/s329_recall_probes.py")
s329 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s329)


def test_letterise():
    symbols = {"m": "m", "g": "g", "c": "c"}
    units = {"m": ("kg",), "g": ("m/s^2",), "c": ("1",)}
    assert s329.letterise("A block of mass {m} kg slides.", symbols, units) == "A block of mass m slides."
    assert s329.letterise("Take g = {g} m/s².", symbols, units) == "Take g."
    assert s329.letterise(s329.phrased("Take g = {g} m/s²."), symbols, units) == "Take g as the gravitational acceleration."
    assert s329.letterise("The factor is {c}.", symbols, units) == "The factor is c."
    with pytest.raises(s329.ProbeError, match="does not follow"):
        s329.letterise("A mass of {m} grams.", symbols, units)
    assert s329.leftover_digits("It is 45 m long. It is red.\nAnswer: <number> <unit> 1") == ["It is 45 m long."]


@pytest.fixture(scope="module")
def built():
    return s329.build_probes(s329.structures())


def test_no_digit_in_any_probe_body(built):
    probes, failures = built
    assert len(probes) == 2 * (len(s329.structures()) - len(failures))
    assert all(not s329.leftover_digits(p["prompt"]) for p in probes)
    assert len({p["probe_id"] for p in probes}) == len(probes)
    for failure in failures:  # a failure names the sentence; it is never patched
        assert all("digit left in" in problem for problem in failure["problems"])


def test_probes_are_deterministic(built):
    assert s329.build_probes(s329.structures()) == built
