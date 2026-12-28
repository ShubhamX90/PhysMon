"""Paradigm-pilot subsample (amendment A6), from design fields only.

Population: the 20 fixed FIRST_USE structures (pilot 5d and batch 1). The selection reads only the lean cells' design
fields (structure, instance, kind, value index, position, realisation, order, level, tier, class) and the clause-set id,
which is recovered from the sentence text against the build's own list of FIRST_USE clause sets. It never reads an
output, a gold value, or a foil.

Rules (A6):
1. every tier-E cell;
2. every no-cue control cell (the P2 baseline), and every base-reorder cell;
3. for every structure, every primary tier-M kind (R, D0, D1, D2 and their scene and timing variants, C, K and the
   N twins) and every similarity level (same, diff, none), one cell at each value index in {0, 2, 4} (N twins have no
   value index: one cell), drawn by seed. A family the build does not have for a structure (S425 has no D2; C and K
   exist only where the physics allows) is reported in ``families_by_structure``, never filled;
4. top-up: every FIRST_USE clause set has at least ``MIN_PER_SET_STATE`` selected cells in each of its four states;
   missing cells are drawn by seed from that set and state at value indices {0, 2, 4} or from N twins.
Randomness: one ``random.Random(SEED)``, consumed in sorted key order.
"""

from __future__ import annotations

import collections
import gzip
import json
import random
from pathlib import Path

from physmon.benchmark.v3.p5d import state_of

SEED = 20261207
VALUE_INDICES = (0, 2, 4)
MIN_PER_SET_STATE = 40
PILOT_STRUCTURES = ("S425", "S458", "S475", "S496", "S505", "S551", "S606", "S620", "S629", "S656",
                    "S06", "S10", "S11", "S14", "S16", "S25", "S27", "S36", "S42", "S62")
PRIMARY_FAMILIES = ("R", "D0", "D1", "D2", "C", "K")


def load_lean(build: Path) -> tuple[list[dict], dict]:
    cells = [json.loads(line) for line in gzip.open(build / "cells.jsonl.gz", "rt", encoding="utf8")]
    meta = json.loads(gzip.open(build / "meta.json.gz", "rt", encoding="utf8").read())
    return cells, meta


def structure_of(cell: dict) -> str:
    return cell["id"].split(":")[1]


def base_family(kind: str) -> str | None:
    k = kind[2:] if kind.startswith("N_") else kind
    head = k.split("_")[0]
    return head if head in PRIMARY_FAMILIES else None


def clause_set(cell: dict, sets: list[dict]) -> int | None:
    """Index of the FIRST_USE clause set whose clause for this cell's state occurs in its sentence (None if no clause)."""
    if cell["tier"] != "M" or base_family(cell["kind"]) in (None, "C", "K"):
        return None
    state = state_of(cell["kind"])
    hits = [i for i, s in enumerate(sets) if s[state] in cell["sentence"]]
    if len(hits) > 1:
        raise ValueError(f"{cell['id']}: clause matches several sets {hits}")
    return hits[0] if hits else None


def select(builds: list[tuple[list[dict], dict]], seed: int = SEED) -> dict:
    rng = random.Random(seed)
    chosen: dict[str, dict] = {}
    groups: dict[tuple, list[dict]] = collections.defaultdict(list)
    by_set_state: dict[tuple, list[dict]] = collections.defaultdict(list)
    sets_seen: list[dict] | None = None
    for cells, meta in builds:
        sets = meta["clause_sets_FIRST_USE_used"]
        if sets_seen is not None and sets != sets_seen:
            raise ValueError("the builds use different FIRST_USE clause sets")
        sets_seen = sets
        for c in cells:
            sid = structure_of(c)
            if sid not in PILOT_STRUCTURES or c.get("role") != "FIRST_USE":
                raise ValueError(f"{c['id']}: outside the pilot population")
            if c["tier"] == "E":
                chosen[c["id"]] = {"cell": c, "why": "tier_e"}
                continue
            if c["cls"] == "control" and c["kind"] in ("no_cue", "base_reorder"):
                chosen[c["id"]] = {"cell": c, "why": "control_" + c["kind"]}
                continue
            if c["cls"] != "primary" or base_family(c["kind"]) is None:
                continue
            is_n = c["kind"].startswith("N_")
            if not is_n and c["vi"] not in VALUE_INDICES:
                continue
            cs = clause_set(c, sets)
            c["_set"] = cs
            groups[(sid, c["kind"], str(c.get("level")), "N" if is_n else c["vi"])].append(c)
            if cs is not None:
                by_set_state[(cs, state_of(c["kind"]))].append(c)
    for key in sorted(groups):
        pool = sorted(groups[key], key=lambda c: c["id"])
        c = pool[rng.randrange(len(pool))]
        chosen[c["id"]] = {"cell": c, "why": "kind_value"}
    topped = 0
    for key in sorted(by_set_state):
        have = [c for c in by_set_state[key] if c["id"] in chosen]
        rest = sorted((c for c in by_set_state[key] if c["id"] not in chosen), key=lambda c: c["id"])
        need = max(0, MIN_PER_SET_STATE - len(have))
        for c in rng.sample(rest, min(need, len(rest))):
            chosen[c["id"]] = {"cell": c, "why": "clause_set_topup"}
            topped += 1
    counts = collections.Counter((v["cell"]["_set"] if "_set" in v["cell"] else None, state_of(v["cell"]["kind"]))
                                 for v in chosen.values() if v["cell"].get("_set") is not None)
    short = {f"set{s}:{st}": n for (s, st), n in counts.items() if n < MIN_PER_SET_STATE}
    built = collections.defaultdict(set)
    for sid, kind, _level, _vi in groups:
        built[sid].add(base_family(kind))
    for sid in PILOT_STRUCTURES:
        fams = {base_family(v["cell"]["kind"]) for v in chosen.values() if structure_of(v["cell"]) == sid}
        missing = built[sid] - fams
        if missing:
            raise ValueError(f"{sid}: no selected cell of {sorted(missing)}")
    ids = sorted(chosen)
    return {
        "amendment": "A6", "seed": seed, "value_indices": list(VALUE_INDICES), "min_per_set_state": MIN_PER_SET_STATE,
        "n_cells": len(ids), "n_topup": topped,
        "by_reason": dict(collections.Counter(v["why"] for v in chosen.values())),
        "by_structure": dict(sorted(collections.Counter(structure_of(v["cell"]) for v in chosen.values()).items())),
        "per_set_state": {f"set{s}:{st}": n for (s, st), n in sorted(counts.items())},
        "short_set_states": short,
        "families_by_structure": {s: sorted(f for f in built[s] if f) for s in PILOT_STRUCTURES},
        "ids": ids,
    }
