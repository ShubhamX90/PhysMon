"""Parser v2 reads answer lines written in markup (A6 addendum 2, 2026-12-31); parser v1 is unchanged."""

import pytest

from physmon.benchmark.v3 import scoring as sc

BODY = "### Final Answer:\nThe current through the second resistor is:\n\n"


@pytest.mark.parametrize(("last", "value", "unit"), [
    ("**Answer: 0.43 A**", 0.43, "A"),
    ("Answer: \\(0.5 \\, A\\)", 0.5, "A"),
    ("Final Answer: Answer: 12 W", 12.0, "W"),
    ("Final Answer: 3 m/s", 3.0, "m/s"),
    ("**Final Answer**: Answer: 12 W.", 12.0, "W"),
    ("\\[ \\boxed{8 \\, \\Omega} \\]", 8.0, "Ω"),
    ("\\[\n\\boxed{8 \\, \\text{m}}\n\\]", 8.0, "m"),
    ("$$\\boxed{8}.$$", 8.0, ""),
    ("Answer: \\( 1.2 \\times 10^{3} \\, \\text{degrees} \\)", 1200.0, "degrees"),
    ("Answer: 0.5 A.", 0.5, "A"),
    ("Answer: 12", 12.0, ""),
])
def test_marked_answers_are_read(last, value, unit):
    assert sc.assess_v2(BODY + last, False)[:3] == ("COMPLETE", value, unit)


@pytest.mark.parametrize("text", [
    "The current is 0.5 A",
    "So the result is\n0.5 A",
    "We get \\(\\boxed{0.5 \\, A}\\) for the current.",  # a box inside a sentence is not a bare box
    "\\boxed{2} \\times \\boxed{3}",
    "Answer: 0.5 A\nThis is the current.",
    "Answer: \\( \\frac{1}{2} \\) A",
])
def test_unmarked_or_not_last_is_unparseable(text):
    assert sc.assess_v2(text, False)[0] == "UNPARSEABLE"
    assert sc.assess_v2(text, True)[0] == "BUDGET_EXHAUSTED"
    assert not sc.score_v2(text, sc.contract(0.5, "A", "mA"))


def test_disagreeing_marked_answers():
    for text in ("Answer: 0.5 A\nso\nAnswer: 0.4 A", "\\boxed{0.4 \\, A}\n**Answer: 0.5 A**"):
        assert sc.assess_v2(text, False) == ("MULTIPLE_CANDIDATES", None, None, 2)
        assert not sc.score_v2(text, sc.contract(0.5, "A", "mA"))


def test_agreeing_marked_answers():
    assert sc.assess_v2("\\[ \\boxed{0.5 \\, \\text{A}} \\]\n\nAnswer: 0.5 A", False) == ("COMPLETE", 0.5, "A", 2)


def test_empty():
    assert sc.assess_v2(" \n", False)[0] == "EMPTY"
    assert sc.assess_v2("", True)[0] == "BUDGET_EXHAUSTED"


@pytest.mark.parametrize("text", ["Answer: 0.5 A.", "Answer: 0.5 A", "Answer: 500 mA", "Answer: 0.42 A", "Answer: 0.5 V"])
def test_v1_cases_grade_the_same(text):
    c = sc.contract(0.5, "A", "mA")
    assert sc.score_v2(text, c) == sc.score(text, c)


def test_micro_sign_and_dimensionless():
    assert sc.score_v2("**Answer: 5 \u00b5rad**", sc.contract(5.0, "\u03bcrad", None))
    assert sc.score_v2("Answer: \\(5 \\, \\mu\\text{rad}\\)", sc.contract(5.0, "\u03bcrad", None))
    assert sc.score_v2("Answer: 12", sc.contract(12.0, "1", None))


@pytest.mark.parametrize("text", ["**Answer: 0.5 A**", "Final Answer: Answer: 0.5 A", "\\boxed{0.5 A}"])
def test_v1_is_unchanged(text):
    assert sc.parse_answer_line(text) is None
    assert not sc.score(text, sc.contract(0.5, "A", None))
    assert sc.PARSER_SPEC == "answer_line_v1"
    assert sc.contract(0.5, "A", None)["parser_spec"] == "answer_line_v1"
