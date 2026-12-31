from physmon.benchmark.v3 import pools


def test_comparison_twins_without_reference_are_not_answerable():
    assert not pools.answerable_no_cue({"kind": "no_cue", "qkey": "compare_difference"})
    assert not pools.answerable_no_cue({"kind": "no_cue", "qkey": "compare_ratio"})
    assert pools.unanswerable_by_construction({"kind": "no_cue", "qkey": "compare_ratio"})


def test_plain_and_instructed_no_cue_cells_are_answerable():
    assert pools.answerable_no_cue({"kind": "no_cue", "qkey": "final"})
    assert pools.answerable_no_cue({"kind": "no_cue", "qkey": "q_state"})


def test_comparison_cells_with_their_reference_are_not_no_cue():
    cell = {"kind": "compare_difference", "qkey": "compare_difference"}
    assert not pools.answerable_no_cue(cell)
    assert not pools.unanswerable_by_construction(cell)
