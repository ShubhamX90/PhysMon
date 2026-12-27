"""The lock on sealed structures (review F10, A3 rule 6)."""

from __future__ import annotations

import json
from pathlib import Path

from physmon.benchmark import seal

ROOT = Path(__file__).resolve().parents[2]


def _policy():
    return seal.load_policy()


def test_policy_before_freeze_clears_only_fixed_first_use():
    p = _policy()
    assert p.pending_redraw is False  # A5 roles drawn
    assert len(p.universe) == 502
    assert len(p.cleared) == 78  # 11 M0 + 57 UPGRADED_V1 + 10 text-pilot structures (A5 fixed FIRST_USE)
    assert "S425" in p.cleared


def test_m0_cleared_new_refused():
    p = _policy()
    assert seal.refused(["S01", "M250-S01"], p) == []  # M0, fixed FIRST_USE
    # a non-fixed structure is refused until the m500_v2 freeze, whatever its A5 role
    new_ids = sorted(p.universe - p.cleared)[:2]
    assert seal.refused(new_ids, p) == sorted(new_ids)
    assert seal.refused(["M250-" + new_ids[0]], p) == [new_ids[0]]


def test_outside_universe_not_governed():
    assert seal.refused(["X999"], _policy()) == []


def test_frozen_record_dataset_refused():
    p = _policy()
    assert seal.dataset_refused("data/v2/dataset/m500_v1", p)
    assert seal.dataset_refused("/home/pabitra/PhysMons/data/v2/dataset/m500_v1/cells.jsonl", p)
    assert not seal.dataset_refused("data/v2/dataset/v1", p)


def test_check_spec_reports_both_problems():
    p = _policy()
    new_id = sorted(p.universe - p.cleared)[0]
    problems = seal.check_spec({"dataset_dir": "data/v2/dataset/m500_v1/cells.jsonl"}, [{"structure_id": new_id}], p)
    assert len(problems) == 2
    assert seal.check_spec({"dataset_dir": "data/v2/dataset/v1"}, [{"structure_id": "S01"}], p) == []


def test_no_committed_run_touches_a_refused_structure():
    """Tamper evidence: any run directory committed under data/v2/runs must pass the lock."""

    p = _policy()
    offenders = {}
    for spec_path in sorted((ROOT / "data/v2/runs").glob("*/spec.json")):
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        rows = []
        for shard in sorted((spec_path.parent / "shards").glob("*.jsonl")):
            rows.extend(json.loads(line) for line in shard.read_text(encoding="utf-8").splitlines() if line.strip())
        problems = seal.check_spec(spec, rows, p)
        if problems:
            offenders[spec_path.parent.name] = problems
    assert offenders == {}


def test_padded_ids_are_governed_like_registry_ids():
    """The m500_v2 lean cells write "S006" for the registry id "S06": the lock must see them as the same structure."""

    p = _policy()
    assert seal.norm("S006") == seal.norm("S06") == seal.norm("M250-S06") == "S06"
    assert seal.norm("S425") == "S425" and seal.norm("S0425") == "S425"
    new_id = sorted(p.universe - p.cleared)[0]
    padded = "S" + new_id[1:].zfill(3)
    assert seal.refused([padded], p) == [new_id]
    assert seal.refused(["S006", "S010"], p) == []  # batch 1: fixed FIRST_USE
