"""A6 pilot subsample: design fields only, seeded, and every clause set covered."""

from __future__ import annotations

from physmon.benchmark.v3 import pilot_select as ps

SETS = [{"persist": f"p{i}", "undo": f"u{i}", "redo": f"r{i}", "redo_undone": f"x{i}"} for i in range(2)]
STATE_SUFFIX = {"persist": "", "undo": "_undone", "redo": "_redone", "redo_undone": "_redone_undone"}


def fake_build() -> tuple[list[dict], dict]:
    cells = []
    for sid in ps.PILOT_STRUCTURES:
        for fam in ("R", "D0", "D1", "D2"):
            for state, suf in STATE_SUFFIX.items():
                for vi in range(7):
                    for s in range(2):
                        kind = fam + suf
                        cells.append({"id": f"M:{sid}:i0:{kind}:z{vi}:s{s}", "tier": "M", "cls": "primary", "kind": kind,
                                      "vi": vi, "level": None, "role": "FIRST_USE",
                                      "sentence": f"text {SETS[s][state]} end", "gold": 1.0})
        cells.append({"id": f"M:{sid}:i0:no_cue", "tier": "M", "cls": "control", "kind": "no_cue", "vi": None,
                      "level": None, "role": "FIRST_USE", "sentence": "", "gold": 1.0})
    return cells, {"clause_sets_FIRST_USE_used": SETS}


def test_selection_is_seeded_and_ignores_outputs():
    a = ps.select([fake_build()])["ids"]
    cells, meta = fake_build()
    for c in cells:
        c["gold"] = -5.0  # an output-like field must not change the draw
    assert ps.select([(cells, meta)])["ids"] == a
    assert ps.select([fake_build()], seed=1)["ids"] != a


def test_every_structure_has_every_family_and_controls():
    out = ps.select([fake_build()])
    assert out["by_reason"]["control_no_cue"] == len(ps.PILOT_STRUCTURES)
    assert not out["short_set_states"]
    assert all(n >= ps.MIN_PER_SET_STATE for n in out["per_set_state"].values())
