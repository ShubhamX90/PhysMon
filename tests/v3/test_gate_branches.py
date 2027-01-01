"""The two gate readings of A12 addendum 14, on synthetic rows (no build, no tokenizer).

* `margin_gate`: a K predicate that holds below its boundary (q < r, S422) is read on that side, with the same 20 % margin;
  structures whose K holds above are read exactly as before.
* `role_flipping_words`: the words that lean to "changes" in one structure and to "stays" in another, the words the
  below-chance branch of A8.1 removes before reading again.
"""

from __future__ import annotations

from physmon.benchmark.v3 import p5d as p5c
from physmon.benchmark.v3 import p5d_checks as chk

KEY = p5c.active().k_ratio_key


def row(sid: str, kind: str, ratio: float, holds: bool, n: int = 0) -> dict:
    return {"structure_id": sid, "kind": kind, "value": ratio, "instance": 0, "cell_class": "primary",
            "cell_id": f"{sid}:{kind}:{n}:{ratio}", "regime_checks": {KEY: ratio, "predicate_holds": holds}}


def test_above_side_is_read_as_before():
    assert chk.margin_gate([row("A", "K", 1.25, True), row("A", p5c.K_OUT_KIND, 0.7, False)])["gate_pass"]
    assert not chk.margin_gate([row("A", "K", 1.1, True)])["gate_pass"]            # too close
    assert not chk.margin_gate([row("A", "K", 1.5, False)])["gate_pass"]           # predicate false
    assert not chk.margin_gate([row("A", p5c.K_OUT_KIND, 0.9, False)])["gate_pass"]
    assert "k_holds_below_boundary" not in chk.margin_gate([row("A", "K", 1.25, True)])


def test_below_side_keeps_the_same_margin():
    gate = chk.margin_gate([row("B", "K", 0.21, True), row("B", "K", 0.62, True, 1)])
    assert gate["gate_pass"] and gate["k_holds_below_boundary"] == ["B"]
    assert gate["nearest_value_over_threshold"]["B K"] == 0.62                     # the value nearest the boundary
    assert not chk.margin_gate([row("B", "K", 0.5, True), row("B", "K", 0.9, True, 1)])["gate_pass"]
    assert chk.margin_gate([row("B", "K", 0.5, True), row("B", p5c.K_OUT_KIND, 1.3, False)])["gate_pass"]
    assert not chk.margin_gate([row("B", "K", 0.5, True), row("B", p5c.K_OUT_KIND, 0.7, False)])["gate_pass"]


def test_k_values_on_both_sides_fail():
    # a structure cannot pass by putting some K values on each side: it is read as "above" and the low value fails
    assert not chk.margin_gate([row("C", "K", 1.3, True), row("C", "K", 0.5, True, 1)])["gate_pass"]


def cells(sid: str, changing_word: str, staying_word: str) -> tuple[list[dict], list[str]]:
    rows, texts = [], []
    for i in range(8):
        changes = i < 2
        rows.append({"structure_id": sid, "expected_effect": "changes" if changes else "stays"})
        texts.append(f"the {changing_word if changes else staying_word} of the rod")
    return rows, texts


def test_role_flipping_words():
    r1, t1 = cells("S1", "length", "distance")     # length names the changing quantity in S1
    r2, t2 = cells("S2", "distance", "length")     # and the staying one in S2
    r3, t3 = cells("S3", "angle", "width")
    flips = chk.role_flipping_words(r1 + r2 + r3, t1 + t2 + t3)
    assert set(flips) == {"length", "distance"}
    assert flips["length"]["S1"] > 0 > flips["length"]["S2"]
    assert "rod" not in flips and "angle" not in flips                            # one structure only, or no lean
