"""The A03 amount is the gold's amount in another notation: no rounding (p5d.exact_alt_notation)."""

from __future__ import annotations

import math

import pytest

from physmon.benchmark.v3 import p5d


@pytest.mark.parametrize(("value", "text"), [(14.0, "14.0"), (2.5, "2.50"), (0.08, "0.080"), (0.25, "0.250"),
                                             (216.0, "216.0")])
def test_decimals_adds_one_zero_to_the_canonical_numeral(value, text):
    assert p5d.exact_alt_notation(value, "decimals") == text


@pytest.mark.parametrize(("value", "text"), [(216.0, "2.16 × 10^2"), (14.1, "1.41 × 10^1"), (0.08, "8.0 × 10^-2"),
                                             (40.0, "4.0 × 10^1"), (1234.0, "1.234 × 10^3")])
def test_scientific_keeps_as_many_mantissa_decimals_as_the_value_needs(value, text):
    assert p5d.exact_alt_notation(value, "scientific") == text


def test_both_notations_denote_the_value():
    for value in [k / 100 for k in range(1, 1000)] + [float(k) for k in range(1, 1000)]:
        assert math.isclose(float(p5d.exact_alt_notation(value, "decimals")), value, rel_tol=1e-9)
        mantissa, exponent = p5d.exact_alt_notation(value, "scientific").split(" × 10^")
        assert math.isclose(float(mantissa) * 10.0 ** int(exponent), value, rel_tol=1e-9)


def test_a_value_the_canonical_numeral_would_round_is_refused():
    with pytest.raises(AssertionError):
        p5d.exact_alt_notation(1.23456, "decimals")
