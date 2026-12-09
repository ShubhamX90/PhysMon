"""Synthetic tests for scripts/v2/s208_assign_a3_roles.py (no real dataset is read, so no real role is revealed)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts/v2/s208_assign_a3_roles.py"
DOMAINS = ["mechanics", "optics", "fluids", "waves"]


def make_dataset(root: Path, name: str, sids: list[str], kinds: dict[str, str], clusters: dict[str, str]) -> Path:
    d = root / name
    (d / "admission").mkdir(parents=True)
    lines = []
    for i, sid in enumerate(sids):
        rec = {"structure_id": sid, "status": "MACHINE_ADMITTED", "lineage": {"kind": kinds.get(sid, "NEW")},
               "summary": {"domain": DOMAINS[i % 4], "level": ["introductory", "upper_university"][i % 2],
                           "has_c": i % 3 == 0, "has_k": i % 5 == 0}}
        (d / "admission" / f"{sid}.json").write_text(json.dumps(rec))
        for j in range(2):
            lines.append(json.dumps({"structure_id": sid, "template_cluster_id": clusters.get(sid, f"V2C-{sid}"), "j": j}))
    (d / "cells.jsonl").write_text("\n".join(lines) + "\n")
    return d


def run(*args: str) -> dict:
    out = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def test_fixed_clusters_and_totals(tmp_path: Path) -> None:
    sids = [f"S{i}" for i in range(1, 201)]
    kinds = {f"S{i}": "M0" for i in range(1, 11)} | {f"S{i}": "UPGRADED_V1" for i in range(11, 31)}
    clusters = {"S31": "V2C-S11", "S40": "V2C-S41"}  # S31 shares a cluster with a fixed structure; S40 with a NEW one
    d = make_dataset(tmp_path, "ds", sids, kinds, clusters)
    ready = tmp_path / "ready.txt"
    ready.write_text(",".join(sids))
    out = tmp_path / "roles.json"
    run("--dataset", str(d), "--ready", str(ready), "--block", "1", "--out", str(out))
    doc = json.loads(out.read_text())
    roles = doc["roles"]
    assert all(roles[s]["role"] == "FIRST_USE" for s in kinds)
    assert roles["S31"]["role"] == "FIRST_USE"
    assert roles["S40"]["role"] == roles["S41"]["role"]
    p = 250 / (500 - 30)
    n_random = doc["counts"]["randomized"]
    assert abs(doc["counts"]["check_later"] - p * n_random) <= 1
    assert doc["check_later_seal_list"] == sorted((s for s in roles if roles[s]["role"] == "CHECK_LATER"),
                                                  key=lambda s: (len(s), s))
    assert all(r["level"] in {"intro_university", "upper_university"} for r in roles.values())
    # deterministic
    out2 = tmp_path / "roles2.json"
    run("--dataset", str(d), "--ready", str(ready), "--block", "1", "--out", str(out2))
    assert json.loads(out2.read_text())["roles"] == roles


def test_second_block_keeps_prior_roles(tmp_path: Path) -> None:
    sids1 = [f"S{i}" for i in range(1, 101)]
    kinds = {f"S{i}": "M0" for i in range(1, 6)}
    d1 = make_dataset(tmp_path, "ds1", sids1, kinds, {})
    r1 = tmp_path / "r1.txt"
    r1.write_text(" ".join(sids1))
    o1 = tmp_path / "b1.json"
    run("--dataset", str(d1), "--ready", str(r1), "--block", "1", "--out", str(o1))
    sids2 = sids1 + [f"S{i}" for i in range(101, 181)]
    d2 = make_dataset(tmp_path, "ds2", sids2, kinds, {})
    r2 = tmp_path / "r2.txt"
    r2.write_text(" ".join(sids2))
    o2 = tmp_path / "b2.json"
    run("--dataset", str(d2), "--ready", str(r2), "--block", "2", "--prior", str(o1), "--out", str(o2))
    b2 = json.loads(o2.read_text())
    assert set(b2["roles"]) == {f"S{i}" for i in range(101, 181)}
    assert b2["counts"]["kept_from_prior_blocks"] == 100
    assert b2["n_fixed_used_for_p"] == 5


def test_unknown_ready_id_fails(tmp_path: Path) -> None:
    d = make_dataset(tmp_path, "ds", ["S1", "S2"], {}, {})
    ready = tmp_path / "ready.txt"
    ready.write_text("S1 S9")
    res = subprocess.run([sys.executable, str(SCRIPT), "--dataset", str(d), "--ready", str(ready), "--block", "1",
                          "--out", str(tmp_path / "o.json")], capture_output=True, text=True)
    assert res.returncode != 0 and "S9" in res.stderr
