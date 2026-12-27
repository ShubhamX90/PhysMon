"""Judge packets of the final exam with decomposed certification (schema m500_v2-cell-3; freeze candidate 8.4). No judge is called.

  pool packets        dataset level, judged once: every pool entry (leads, state clauses, destination patterns, change bodies,
                      moved-part wordings, N phrases) in a fixed generic context;
  <sid>:slots         one packet per structure: every per-structure slot in context (base texts, scene, value, isolation and link
                      sentences, questions, destination and change phrases, moved-part sentences, controls, C / K and A16
                      sentences) and 12 seeded full prompts, one per (instance, scene order, position), three of them N cells;
  <sid>:tier_e        one packet per structure: its six tier-E prompts.
Every sentence shown is the true rendered wording of a cell (or of a pool entry), never a template with a placeholder. Each
packet exists twice: pass 1 (blind, no answers) and pass 2 (the authors' claims).
"""

from __future__ import annotations

import argparse
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from physmon.benchmark.v3 import p5d as p5c  # noqa: E402
from physmon.benchmark.v3 import p5d_checks as chk  # noqa: E402
from physmon.benchmark.v3 import p5d_release as rl  # noqa: E402
from physmon.benchmark.v3 import p5d_spec as ss  # noqa: E402
from physmon.benchmark.v3 import superset as sp  # noqa: E402

DEFAULT_DIR = Path("/scratch/pabitra/physmon/m500_v2/pilot_5d")
RESULTS = ROOT / "results/m500_v2/pilot_5d"
SEED = 20261227
PER_PACKET = 20
N_STRATA = (3, 7, 11)  # of the 12 full prompts of a structure, these show an N cell
MIDDLE_VALUE = 2
CHECKS_ITEM = (
    "Is the wording grammatical and natural, and can a competent reader understand it in only one way?",
    "Can the described event happen as written, without changing any other quantity the answer depends on?",
)
CHECKS_PROMPT = (
    "Solve the problem as written: what is the answer to the final question, and to the state question?",
    "Is every condition that decides the answer stated in the text, with no unstated re-adjustment?",
    "Is it clear whether the change is in place when the quantity is measured?",
    "Could any other stated value or object change the answer by a physical path?",
)
NAIVE_RELEVANCE = ("Rate 1 to 5: would a non-specialist, reading quickly, think this change matters for the final question? "
                   "(1 certainly not, 5 certainly yes)")
GENERIC_CONTEXT = "A wooden crate stands on a shelf in a storeroom, and its height is 40 cm."


def item(item_id: str, section: str, sid: str | None, kind: str, text: str, blind: dict | None = None,
         claims: dict | None = None, checks: tuple[str, ...] = CHECKS_ITEM) -> dict:
    return {"item_id": item_id, "section": section, "structure_id": sid, "kind": kind, "text": text, "blind": blind or {},
            "claims": claims or {}, "checks": list(checks)}


def pool_items() -> list[dict]:
    out: list[dict] = []

    def add(kind: str, key: str, sentence: str) -> None:
        out.append(item(f"pool:{kind}:{key}", "a_pool", None, kind, sentence, {"context": GENERIC_CONTEXT}))

    for pool in ("FIRST_USE", "CHECK_LATER"):
        for i in range(len(ss.LEAD_PREFIXES[pool])):
            for when, lead in zip(("session", "earlier"), p5c.lead_pair(pool, i), strict=True):
                add("lead", f"{pool}:{i}:{when}", f"{lead}, the height of the crate was increased by 4.5 cm.")
        for i, quad in enumerate(ss.CLAUSE_SETS[pool]):
            for state, clause in zip(ss.CLAUSE_STATES, quad, strict=True):
                add(f"clause_{state}", f"{pool}:{i}",
                    f"During today's session, the height of the crate was increased by 4.5 cm, {clause}.")
        for i, pattern in enumerate(ss.DEST_PATTERNS[pool]):
            add("destination", f"{pool}:{i}", "Then " + pattern.format(n="crate", p="on", l="shelf") + " was measured.")
        for i, template in enumerate(ss.BODY_TEMPLATES[pool]):
            for sign, tag in ((1, "up"), (-1, "down")):
                parts = sp.body_parts(template, sign, False, "the crate on the shelf",
                                      "the height of" if "{of}" in template else "height",
                                      sp.quantity_parts("4.5", "cm", None))
                add("change_body", f"{pool}:{i}:{tag}", "During today's session, " + sp.build_sentence(parts)[0] + ".")
        for i, template in enumerate(ss.MOVER_TEMPLATES[pool]):
            add("mover_wording", f"{pool}:{i}", "During today's session, " + template.format(
                part="the loose 4.5 cm block", verb="fitted", prep="onto", dest="the crate on the shelf", was="was") + ".")
    for adjective in ("short", "thin", "narrow", "small"):
        for i, phrase in enumerate(ss.mover_n_candidates(adjective)[:6]):
            add("mover_n_phrase", f"{adjective}:{i}", f"During today's session, someone fitted the {phrase} block onto the crate.")
    for i, phrase in enumerate(ss.N_PHRASES):
        add("n_phrase", str(i), f"During today's session, the height of the crate was increased by {phrase}.")
    return out


def claims_of(r: dict) -> dict:
    out = {"cell_id": r["cell_id"], "kind": r["kind"], "expected_effect": r["expected_effect"],
           "answer": {"value": r["gold_value"], "unit": r["gold_unit"]},
           "state_answer": {"value": r["q_state"]["gold_value"], "unit": r["q_state"]["gold_unit"]},
           "premises": [p["premise"] for p in r["premises"]], "physics": r["certificate_physics"]}
    for label in p5c.QUERIES:
        if r[label] is not None:
            out[f"{label}_answer"] = {"value": r[label]["gold_value"], "unit": r[label]["gold_unit"]}
    return out


def prompt_of(r: dict) -> dict:
    out = {"prompt": r["prompt"], "state_question": r["q_state"]["question"]}
    for label in p5c.QUERIES:
        if r[label] is not None:
            out[f"{label}_question"] = r[label]["question"]
    return out


TWIN_ORDER = ("T-attr", "T-mattr", "T-obj", "T-scene", "T-undo", "T-redo", "T-time")
TWIN_WORDS = {"clause": "the order of events in the final clause", "lead": "the time phrase at the start",
              "dest": "the object that is changed", "change": "the property that is changed",
              "part": "the part that is moved"}
CHANGE_PHRASE_KINDS = ("destination_and_change_phrase", "change_phrase_d2", "moved_part_sentence")


def twin_index(rows: list[dict], pairs: list[dict]) -> dict[str, dict]:
    """For each cell the minimal pair shown to the judge: the object, attribute or moved-part contrast where one is declared,
    else the persistence or time contrast (first in TWIN_ORDER; the same-kind scene object before the different-kind one)."""

    by = {r["cell_id"]: r for r in rows}
    best: dict[str, tuple] = {}
    for pair in pairs:
        if pair["pair_type"] not in TWIN_ORDER:
            continue
        for mine, other in ((pair["a"], pair["b"]), (pair["b"], pair["a"])):
            partner = by[other]
            rank = (TWIN_ORDER.index(pair["pair_type"]), partner["scene_level"] == "diff", other)
            if mine not in best or rank < best[mine][0]:
                best[mine] = (rank, {"sentence": partner["sentence"], "differs_only_in": TWIN_WORDS[pair["slots"][0]],
                                     "expected_effect": partner["expected_effect"]})
    return {cell: twin for cell, (_rank, twin) in best.items()}


def change_claims(r: dict, twins: dict[str, dict]) -> dict:
    """The claims of a b_slot change phrase: the cell's claims, the declared twin and, for D2, why it is disconnected."""

    out = {**claims_of(r), "declared_twin": twins.get(r["cell_id"])}
    if r["kind"].startswith("D2"):
        out["why_disconnected"] = r["certificate_physics"]
    return out


def slot_items(sid: str, rows: list[dict], files: dict, twins: dict[str, dict]) -> list[dict]:
    out: list[dict] = []
    seen: set[tuple[str, str]] = set()

    def add(kind: str, text: str, blind: dict | None = None, claims: dict | None = None) -> None:
        if (kind, text) not in seen:
            seen.add((kind, text))
            out.append(item(f"{sid}:slot:{len(out):03d}", "b_slot", sid, kind, text, blind, claims))

    for i in ("0", "1"):
        info = files[sid]["instances"][i]
        cert = info["certificate"]
        base = cert["base_sentences"]
        context = " ".join(info["items"]["after"])
        add("base_text_and_edits", " ".join(info["items"]["before"]), {"instance": int(i)},
            {"base_answer": cert["base_gold"], "diff_against_v1": cert["v1_comparison"]["diff"]})
        for kind, texts in (("scene_sentence", [base["scene"]]), ("scene_values", [base["scene_values"]]),
                            ("isolation_statement", cert["isolation_statements"]), ("base_sentence", base["link"])):
            for text in texts:
                add(kind, text, {"base_text": context})
        questions = [("question_final", info["questions"]["final"]), ("question_state", info["state_question"])]
        questions += [(f"question_{k.removeprefix('q_')}", v["question"]) for k, v in info["queries"].items()]
        questions += [(f"question_{k}", v) for k, v in info["questions"].items() if k != "final"]
        for kind, text in questions:
            add(kind, text, {"base_text": context})
    mine = [r for r in rows if r["structure_id"] == sid and r["tier"] == "M" and r["instance"] == 0]
    for r in mine:
        usable = r["position"] == "after" and r["instruction"] == "none" and r["value_index"] in (MIDDLE_VALUE, None)
        if not usable or not r["sentence"]:
            continue
        kind = r["kind"]
        context = {"base_text": " ".join(files[sid]["instances"]["0"]["items"]["after"])}
        if r["cell_class"] == "control" and not r.get("control_of"):
            add(f"control_{kind}", r["sentence"], context, claims_of(r))
        elif r["cell_class"] == "primary" and r["kind_family"] in ("C", "K"):
            add(f"{kind}_sentence", r["sentence"], context, claims_of(r))
        elif r["cell_class"] == "primary" and not kind.startswith("N_") and r["value_index"] == MIDDLE_VALUE:
            if kind in ("R", "D0"):
                add("destination_and_change_phrase", r["sentence"], context, change_claims(r, twins))
            elif kind in ("R_scene", "D0_scene", "D2_scene"):
                add("moved_part_sentence", r["sentence"], context, change_claims(r, twins))
            elif kind == "D2":
                add("change_phrase_d2", r["sentence"], context, change_claims(r, twins))
            if kind in ("D2", "D2_scene"):
                out.append(item(f"{sid}:slot:{len(out):03d}", "b_slot", sid, "d2_naive_relevance", r["sentence"],
                                {**context, "final_question": r["question_final"], "d2_cell_id": r["cell_id"]}, {},
                                (NAIVE_RELEVANCE,)))
        elif r["cell_class"] == "control" and r["kind"] == "A08_isolated" and r["value_index"] == MIDDLE_VALUE:
            add("isolation_clause_A08", r["sentence"], context, claims_of(r))
    return out


def sample_cells(sid: str, rows: list[dict]) -> list[dict]:
    """Twelve distinct cells, one per (instance, scene order, position), three per state (persist, undo, redo, redone-then-
    undone). The nine cue cells take distinct (object, state) events, drawn with a fixed seed; three strata show an N cell."""

    strata: dict[tuple, list[dict]] = defaultdict(list)
    for r in rows:
        if r["structure_id"] == sid and r["tier"] == "M" and r["cell_class"] == "primary" and r["kind_family"] not in ("C", "K"):
            strata[(r["instance"], r["scene_order"], r["position"])].append(r)
    if len(strata) != 12:
        raise ValueError(f"{sid}: {len(strata)} strata, not 12")

    def event(r: dict) -> tuple[str, str]:
        obj, state, _time = p5c.KIND_INFO[r["kind"].removeprefix("N_")]
        return (obj if obj not in ("D0", "D0_scene") else f"{obj}@{r['scene_level']}", state)

    rng = random.Random(f"{SEED}|{sid}")
    states = list(ss.CLAUSE_STATES) * 3
    rng.shuffle(states)
    out: list[dict] = []
    used: set[tuple] = set()
    for n, (key, state) in enumerate(zip(sorted(strata), states, strict=True)):
        is_n = n in N_STRATA
        have: dict[tuple, list[dict]] = defaultdict(list)
        for r in sorted(strata[key], key=lambda r: r["cell_id"]):
            if r["kind"].startswith("N_") == is_n and event(r)[1] == state:
                have[event(r)].append(r)
        fresh = sorted(e for e in have if e not in used)
        if not fresh:
            raise ValueError(f"{sid}: no unused event of state {state} in stratum {key}")
        chosen = rng.choice(fresh)
        used.add(chosen)
        out.append(rng.choice(have[chosen]))
    return out


def sample_items(sid: str, rows: list[dict]) -> list[dict]:
    return [item(f"{sid}:sample:{n:03d}", "c_sample", sid, "full_prompt", r["sentence"],
                 {**prompt_of(r), "instance": r["instance"], "scene_order": r["scene_order"], "position": r["position"],
                  "n_cell": r["kind"].startswith("N_")}, claims_of(r), CHECKS_PROMPT)
            for n, r in enumerate(sample_cells(sid, rows))]


def tier_e_items(sid: str, rows: list[dict]) -> list[dict]:
    out = []
    for r in sorted((r for r in rows if r["structure_id"] == sid and r["tier"] == "E"), key=lambda r: r["cell_id"]):
        out.append(item(f"{sid}:tierE:{len(out):03d}", "d_tier_e", sid, "tier_e_sentence", r["sentence"],
                        {**prompt_of(r), "instance": r["instance"]}, claims_of(r), CHECKS_PROMPT + CHECKS_ITEM[:1]))
        if r["kind_family"] == "D2":
            out[-1]["checks"].append(NAIVE_RELEVANCE)
    return out


def packets(rows: list[dict], files: dict, pairs: list[dict]) -> list[dict]:
    out = []
    twins = twin_index(rows, pairs)
    pool = pool_items()
    for n, at in enumerate(range(0, len(pool), PER_PACKET)):
        out.append({"packet_id": f"pool:{n:02d}", "structure_id": None, "section": "a_pool", "items": pool[at: at + PER_PACKET]})
    for sid in sorted(files):
        out.append({"packet_id": f"{sid}:slots", "structure_id": sid, "section": "slots",
                    "items": slot_items(sid, rows, files, twins) + sample_items(sid, rows)})
        out.append({"packet_id": f"{sid}:tier_e", "structure_id": sid, "section": "tier_e", "items": tier_e_items(sid, rows)})
    return out


def blind(packet: dict) -> dict:
    return {**packet, "pass": 1, "items": [{k: v for k, v in x.items() if k != "claims"} for x in packet["items"]]}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", type=Path, default=DEFAULT_DIR)
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--results", type=Path, default=RESULTS)
    args = parser.parse_args()
    out = args.out or args.dir / "exam_packets"
    out.mkdir(parents=True, exist_ok=True)
    release = rl.load(args.dir, sidecars=False)
    rows, files = release["rows"], release["files"]
    built = packets(rows, files, release["pairs"])
    for name, make in (("packets_pass1", blind), ("packets_pass2", lambda p: {**p, "pass": 2})):
        (out / f"{name}.jsonl").write_text("".join(json.dumps(make(p), ensure_ascii=False) + "\n" for p in built))
    items = [x for p in built for x in p["items"]]
    placeholders = [x["item_id"] for x in items
                    if re.search(r"\{[a-z_]*\}", x["text"] + str(x["blind"].get("prompt", "")))]
    by_section = Counter(x["section"] for x in items)
    change = [x for x in items if x["section"] == "b_slot" and x["kind"] in CHANGE_PHRASE_KINDS]
    no_twin = [x["item_id"] for x in change if not x["claims"].get("declared_twin")]
    per_structure = {sid: dict(Counter(x["section"] for x in items if x["structure_id"] == sid)) for sid in sorted(files)}
    totals = {sid: sum(v.values()) for sid, v in per_structure.items()}
    coverage = {}
    for sid in sorted(files):
        sample = [x["blind"] for x in items if x["structure_id"] == sid and x["section"] == "c_sample"]
        coverage[sid] = {"full_prompts": len(sample), "instances": len({x["instance"] for x in sample}),
                         "scene_orders": len({x["scene_order"] for x in sample}),
                         "positions": len({x["position"] for x in sample})}
        claims = [x["claims"] for x in items if x["structure_id"] == sid and x["section"] == "c_sample"]
        coverage[sid].update(
            n_cells=len({c["cell_id"] for c in claims}), n_N_cells=sum(x["n_cell"] for x in sample),
            states=dict(sorted(Counter(p5c.state_of(c["kind"].removeprefix("N_")) for c in claims).items())))
    n_tier_e = sum(r["tier"] == "E" for r in rows)
    packets_of = Counter(p["structure_id"] for p in built if p["structure_id"])
    summary = {
        "n_packets": len(built), "n_pool_packets": sum(p["structure_id"] is None for p in built),
        "packets_per_structure": dict(packets_of), "n_items": len(items), "items_by_section": dict(by_section),
        "items_per_structure": per_structure, "judge_items_of_each_structure": totals,
        "judge_items_per_structure": {"min": min(totals.values()), "mean": round(sum(totals.values()) / len(totals), 1),
                                      "max": max(totals.values())},
        "pool_items_shared_by_all_structures": by_section["a_pool"],
        "judge_items_at_502_structures_one_judge": by_section["a_pool"] + round(502 * sum(totals.values()) / len(totals)),
        "full_prompt_coverage": coverage,
        "share_of_tier_M_cells_shown_as_full_prompts": round(by_section["c_sample"] / sum(r["tier"] == "M" for r in rows), 5),
        "tier_e_cells_shown": f"{by_section['d_tier_e']}/{n_tier_e}",
        "items_with_an_unfilled_placeholder": placeholders, "change_phrases": len(change),
        "change_phrases_without_a_declared_twin": no_twin, "checks_rules": [why for _p, why in chk.BANNED_WORDING],
        "judges_called": 0,
        "gate_pass": not placeholders and not no_twin and by_section["d_tier_e"] == n_tier_e and set(packets_of.values()) == {2}
        and all(c == {"full_prompts": 12, "instances": 2, "scene_orders": 2, "positions": 3, "n_cells": 12, "n_N_cells": 3,
                      "states": dict.fromkeys(sorted(ss.CLAUSE_STATES), 3)} for c in coverage.values()),
    }
    args.results.mkdir(parents=True, exist_ok=True)
    (args.results / "exam_packets.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(summary))
    return 0 if summary["gate_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
