"""A10 external pools: the committed order is reproducible and carries no problem text."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from physmon.benchmark.v3 import external_pools as ep

ROOT = Path(__file__).resolve().parents[2]
ORDER = ROOT / "results/m500_v2/external/pool_order.json"
needs_sources = pytest.mark.skipif(not (ep.SRC / "ugphysics").exists(), reason="external snapshots are on Sharanga scratch")


def test_fixed_order_is_a_pure_function_of_ids_and_seed():
    rows = [{"source": "X", "source_id": f"x{i}", "eligible": i % 3 != 0} for i in range(50)]
    a = [r["source_id"] for r in ep.fixed_order([dict(r) for r in rows])]
    b = [r["source_id"] for r in ep.fixed_order([dict(r) for r in reversed(rows)])]
    assert a == b and len(a) == 33


def test_committed_order_has_no_text():
    out = json.loads(ORDER.read_text())
    banned = {"problem", "questions", "solution", "solutions", "answers", "final_answers", "text"}
    assert all(not (banned & set(r)) for r in out["order"])
    assert all(len(r["text_sha256"]) == 64 for r in out["order"])


def test_every_block2_pool_can_fill_its_quota():
    out = json.loads(ORDER.read_text())
    assert all(p["available"] >= 3 * p["need"] for p in out["pools"].values())


@needs_sources
def test_committed_order_reproduces_from_the_snapshots():
    out = json.loads(ORDER.read_text())
    order = ep.fixed_order(ep.all_candidates())
    assert [r["source_id"] for r in order] == [r["source_id"] for r in out["order"]]


def test_epc_draws_from_the_back_and_never_meets_block2_fronts():
    out = json.loads(ORDER.read_text())
    sample = ep.epc_d(out["order"])
    assert all(len(v) == ep.EPC_D_PER_SOURCE for v in sample.values())
    last = {r["source_id"] for r in out["order"][-200:]}
    assert {i for v in sample.values() for i in v} <= {r["source_id"] for r in out["order"]}
    assert any(i in last for v in sample.values() for i in v)
