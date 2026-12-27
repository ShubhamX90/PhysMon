"""The lock on sealed structures (review F10, A3 rule 6).

No model output may exist on a structure that is not cleared for use. The policy lives in
`docs/registry/v2/g1/seal_policy.json` and is read here and nowhere else.

* `pending_redraw: true` (the state after the m500_v1 freeze, until amendment A5 draws the m500_v2 roles): only the
  structures fixed as FIRST_USE by A3 (M0 and UPGRADED_V1 lineage) are cleared. Every other structure in the universe of
  the active role file is refused, whatever its v1 role, because its role is not final.
* `pending_redraw: false`: structures whose role is FIRST_USE in the active role file are cleared; CHECK_LATER ones are
  refused. While `clear_only_fixed_until_freeze` is true (A5, until the m500_v2 freeze), only the fixed FIRST_USE
  structures are cleared.
* Structures outside the universe (earlier datasets that are not part of m500) are not governed by this lock.
* Any dataset path listed under `frozen_record_datasets` is refused outright: it is a record, not a dataset to run on.

Only the requested ids are looked up; the role file is never printed or iterated for display.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

REPO_ROOT = Path(__file__).resolve().parents[3]
POLICY = REPO_ROOT / "docs/registry/v2/g1/seal_policy.json"


def norm(structure_id: str) -> str:
    """The registry form of an id: "M250-S06", "S006" and "S06" are all "S06" (at least two digits, no extra zeros).

    The m500_v2 lean cell field `s` pads to three digits (frozen cell schema), so without this a padded id would fall
    outside the universe and pass the lock unchecked (found 2026-12-28, J15.1-162)."""

    sid = structure_id.replace("M250-", "").strip()
    if len(sid) > 1 and sid[0] == "S" and sid[1:].isdigit():
        return "S" + str(int(sid[1:])).zfill(2)
    return sid


@dataclass(frozen=True)
class Policy:
    roles_file: Path
    pending_redraw: bool
    frozen_record_datasets: tuple[str, ...]
    universe: frozenset[str]
    cleared: frozenset[str]


def load_policy(path: Path = POLICY) -> Policy:
    data = json.loads(path.read_text(encoding="utf-8"))
    roles_file = REPO_ROOT / data["roles_file"]
    roles = json.loads(roles_file.read_text(encoding="utf-8"))["roles"]
    pending = bool(data["pending_redraw"])
    only_fixed = pending or bool(data.get("clear_only_fixed_until_freeze", False))
    universe = frozenset(norm(k) for k in roles)

    def fixed(v: dict) -> bool:  # v1 role files record `why`, the A5 file records `fixed`
        return bool(v.get("fixed", False)) or str(v.get("why", "")).startswith("fixed")

    cleared = frozenset(norm(k) for k, v in roles.items() if v["role"] == "FIRST_USE" and (fixed(v) or not only_fixed))
    return Policy(roles_file=roles_file, pending_redraw=pending,
                  frozen_record_datasets=tuple(data.get("frozen_record_datasets", ())), universe=universe, cleared=cleared)


def refused(structure_ids: Iterable[str], policy: Policy | None = None) -> list[str]:
    """The ids among `structure_ids` that no model may run on under the current policy (sorted, unique)."""

    p = policy or load_policy()
    return sorted({norm(s) for s in structure_ids if norm(s) in p.universe and norm(s) not in p.cleared})


def dataset_refused(dataset_path: str, policy: Policy | None = None) -> bool:
    p = policy or load_policy()
    d = "/" + str(dataset_path).strip("/") + "/"
    return any(("/" + f.strip("/") + "/") in d for f in p.frozen_record_datasets)


def check_spec(spec: dict, shard_rows: Iterable[dict], policy: Policy | None = None) -> list[str]:
    """Problems that forbid registering or collecting a run (empty list when the run is allowed)."""

    p = policy or load_policy()
    problems = []
    if dataset_refused(spec.get("dataset_dir", ""), p):
        problems.append(f"dataset {spec.get('dataset_dir')} is a frozen record")
    bad = refused((r.get("structure_id", "") for r in shard_rows), p)
    if bad:
        problems.append(f"{len(bad)} sealed or not-yet-assigned structures (first: {bad[:3]})")
    return problems
