"""A closing period after the unit ends the sentence; it is not part of the unit (A6 feasibility check 2, 2026-12-30)."""

from physmon.benchmark.v3 import scoring as sc


def test_closing_period_is_not_part_of_the_unit():
    c = sc.contract(0.5, "A", "mA")
    assert sc.score("Answer: 0.5 A.", c)
    assert sc.score("Answer: 500 mA.", c)
    assert sc.score("Answer: 0.5 A", c)
    assert not sc.score("Answer: 0.42 A.", c)
    assert not sc.score("Answer: 0.5 V.", c)


def test_dimensionless_with_period():
    c = sc.contract(12.0, "1", None)
    assert sc.score("Answer: 12.", c)
    assert sc.score("Answer: 12", c)
