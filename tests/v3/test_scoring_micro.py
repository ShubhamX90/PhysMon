"""The micro sign and the Greek mu are one unit symbol when grading (J15.1-164)."""

from physmon.benchmark.v3 import scoring as sc


def test_micro_sign_is_read_as_mu():
    c = sc.contract(5.0, "\u03bcrad", None)
    assert sc.score("Answer: 5 \u00b5rad", c)
    assert sc.score("Answer: 5 \u03bcrad", c)
    assert not sc.score("Answer: 5 mrad", c)
