"""EPC-D screening records (amendment A10, development set): reproducibility, certification, agreement and reason codes."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

from physmon.benchmark.v2 import certify as ce
from physmon.benchmark.v3 import epc_d_specs as specs
from physmon.benchmark.v3 import external_pools as ep

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("s331", ROOT / "scripts/v3/s331_epc_d_screen.py")
s331 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s331)

RECORDS = json.loads(s331.OUT.read_text(encoding="utf8"))["records"]
ACCEPTED = [r for r in RECORDS if r["decision"] == "ACCEPTED"]


@pytest.mark.skipif(not ep.SRC.exists(), reason="the external source snapshots are on scratch only")
def test_records_reproduce_byte_identically():
    assert s331.serialise(s331.build_records()) == s331.OUT.read_text(encoding="utf8")


def test_every_sampled_candidate_is_decided_once_and_in_order():
    sample = json.loads(s331.SAMPLE.read_text())["sample"]
    assert [(r["source"], r["source_id"]) for r in RECORDS] == [(s, i) for s, ids in sample.items() for i in ids]


def test_every_decision_has_a_valid_reason_code():
    for r in RECORDS:
        assert r["decision"] in ("ACCEPTED", "REJECTED"), r["item_id"]
        if r["decision"] == "ACCEPTED":
            assert r["reason"] is None, r["item_id"]
        else:
            assert r["reason"] in s331.CODES and r["note"], r["item_id"]


@pytest.mark.parametrize("record", ACCEPTED, ids=lambda r: r["item_id"])
def test_every_accepted_item_certifies_and_kills_every_planted_error(record):
    (item,) = [i for i in specs.ITEMS if i.item_id == record["item_id"]]
    summary, certified = s331.certificate(item.structure)
    assert certified, summary
    assert record["mutation_kill_rate"] == 1.0
    assert ce.certify(item.structure)["status"] == "SOLVER_CERTIFIED"


@pytest.mark.parametrize("record", ACCEPTED, ids=lambda r: r["item_id"])
def test_agreement_holds_where_a_source_answer_exists(record):
    if record["source_answer"] is None:
        assert record["agreement"] == "not_applicable"
    else:
        assert record["agreement"] == "agrees"
