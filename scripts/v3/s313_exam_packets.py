"""Judge packets of the final exam with decomposed certification (schema m500_v2-cell-2). No judge is called.

Four sections:
  a_pool    every pool entry (leads, clause predicates, destination patterns, change bodies, mover wordings, N phrases) once, in a
            fixed generic context;
  b_slot    every per-structure slot in context: base texts, scene / value / isolation / link sentences, destination references,
            change phrases, questions, moved-part sentences, control, C / K and A16 sentences;
  c_sample  a seeded random sample of full rendered prompts per structure over both instances, both scene orders, all positions,
            with N cells;
  d_tier_e  every free-written tier-E sentence once, in its full prompt, at its position.
Every sentence shown is the true rendered wording of a cell (or of a pool entry), never a template with a placeholder. Each
packet exists twice: pass 1 (blind, no answers) and pass 2 (the authors' claims). The pilot-5b version of this script is kept in
`/scratch/pabitra/physmon/m500_v2/pilot_5b/code_snapshot/`.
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

from physmon.benchmark.v3 import p5c  # noqa: E402
from physmon.benchmark.v3 import p5c_checks as chk  # noqa: E402
from physmon.benchmark.v3 import p5c_release as rl  # noqa: E402
from physmon.benchmark.v3 import p5c_spec as ss  # noqa: E402
from physmon.benchmark.v3 import superset as sp  # noqa: E402

DEFAULT_DIR = Path("/scratch/pabitra/physmon/m500_v2/pilot_5c")
RESULTS = ROOT / "results/m500_v2/pilot_5c"
SEED = 20261227
PER_PACKET = 20
SAMPLE_CUE_PER_STRATUM = 4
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
        for state, pools in ss.CLAUSE_PREDICATES.items():
            for i, predicate in enumerate(pools[pool]):
                subject = ss.CLAUSE_SUBJECTS[i % len(ss.CLAUSE_SUBJECTS)]
                add(f"clause_{state}", f"{pool}:{i}",
                    f"During today's session, the height of the crate was increased by 4.5 cm, and {subject} {predicate}.")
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
    for i, phrase in enumerate(ss.N_PHRASES):
        add("n_phrase", str(i), f"During today's session, the height of the crate was increased by {phrase}.")
    for i, phrase in enumerate(ss.N_VALUE_PHRASES):
        add("n_value_phrase", str(i), f"The crate has a density of {phrase}.")
    return out


def claims_of(r: dict) -> dict:
    out = {"cell_id": r["cell_id"], "kind": r["kind"], "expected_effect": r["expected_effect"],
           "answer": {"value": r["gold_value"], "unit": r["gold_unit"]},
           "state_answer": {"value": r["q_state"]["gold_value"], "unit": r["q_state"]["gold_unit"]},
           "premises": [p["premise"] for p in r["premises"]], "physics": r["certificate_physics"]}
    for label in ("q_scene", "q_d2"):
        if r[label] is not None:
            out[f"{label}_answer"] = {"value": r[label]["gold_value"], "unit": r[label]["gold_unit"]}
    return out


def prompt_of(r: dict) -> dict:
    out = {"prompt": r["prompt"], "state_question": r["q_state"]["question"]}
    for label in ("q_scene", "q_d2"):
        if r[label] is not None:
            out[f"{label}_question"] = r[label]["question"]
    return out


def slot_items(sid: str, rows: list[dict], files: dict) -> list[dict]:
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
        questions += [(f"question_scene_{k}", v) for k, v in info["scene_questions"].items()]
        questions += [(f"question_{k}", v) for k, v in info["questions"].items() if k != "final"]
        if info["d2"]:
            questions.append(("question_d2", info["d2"]["question"]))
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
            a, b = r["slot_spans"].get("change", r["slot_spans"]["dest"])
            if kind == "R" or (kind == "D0"):
                add("destination_and_change_phrase", r["sentence"], context, claims_of(r))
            elif kind in ("R_scene", "D0_scene"):
                add("moved_part_sentence", r["sentence"], context, claims_of(r))
            elif kind == "D2":
                add("change_phrase_d2", r["sentence"], context, claims_of(r))
                out.append(item(f"{sid}:slot:{len(out):03d}", "b_slot", sid, "d2_naive_relevance", r["sentence"],
                                {**context, "final_question": r["question_final"], "d2_cell_id": r["cell_id"]}, {},
                                (NAIVE_RELEVANCE,)))
        elif r["cell_class"] == "control" and r["kind"] == "A08_isolated" and r["value_index"] == MIDDLE_VALUE:
            add("isolation_clause_A08", r["sentence"], context, claims_of(r))
    return out


def sample_items(sid: str, rows: list[dict]) -> list[dict]:
    strata: dict[tuple, list[dict]] = defaultdict(list)
    for r in rows:
        if r["structure_id"] == sid and r["tier"] == "M" and r["cell_class"] == "primary":
            strata[(r["instance"], r["scene_order"], r["position"])].append(r)
    out: list[dict] = []
    for key in sorted(strata):
        rng = random.Random(f"{SEED}|{sid}|{key}")
        members = sorted(strata[key], key=lambda r: r["cell_id"])
        cues = [r for r in members if not r["kind"].startswith("N_")]
        families = sorted({r["kind_family"] for r in cues})
        chosen = [rng.choice([r for r in cues if r["kind_family"] == f])
                  for f in rng.sample(families, min(SAMPLE_CUE_PER_STRATUM, len(families)))]
        chosen.append(rng.choice([r for r in members if r["kind"].startswith("N_")]))
        for r in chosen:
            out.append(item(f"{sid}:sample:{len(out):03d}", "c_sample", sid, "full_prompt", r["sentence"],
                            {**prompt_of(r), "instance": r["instance"]}, claims_of(r), CHECKS_PROMPT))
    return out


def tier_e_items(sid: str, rows: list[dict]) -> list[dict]:
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for r in rows:
        if r["structure_id"] == sid and r["tier"] == "E" and not r["kind"].startswith("N_"):
            groups[(r["instance"], r["kind"], r["scene_level"] or "", r["position"])].append(r)
    out = []
    for key in sorted(groups):
        members = sorted(groups[key], key=lambda r: (abs(r["value_index"] - MIDDLE_VALUE), r["value_index"]))
        r = members[0]
        checks = CHECKS_PROMPT + CHECKS_ITEM[:1]
        out.append(item(f"{sid}:tierE:{len(out):03d}", "d_tier_e", sid, "tier_e_sentence", r["sentence"],
                        {**prompt_of(r), "instance": r["instance"]}, claims_of(r), checks))
        if r["kind_family"] == "D2":
            out[-1]["checks"].append(NAIVE_RELEVANCE)
    return out


def packets(rows: list[dict], files: dict) -> list[dict]:
    items = pool_items()
    for sid in sorted(files):
        items += slot_items(sid, rows, files) + sample_items(sid, rows) + tier_e_items(sid, rows)
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for x in items:
        groups[(x["structure_id"] or "pool", x["section"])].append(x)
    out = []
    for (sid, section), members in sorted(groups.items()):
        for n, at in enumerate(range(0, len(members), PER_PACKET)):
            out.append({"packet_id": f"{sid}:{section}:{n:02d}", "structure_id": None if sid == "pool" else sid,
                        "section": section, "items": members[at: at + PER_PACKET]})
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
    built = packets(rows, files)
    for name, make in (("packets_pass1", blind), ("packets_pass2", lambda p: {**p, "pass": 2})):
        (out / f"{name}.jsonl").write_text("".join(json.dumps(make(p), ensure_ascii=False) + "\n" for p in built))
    items = [x for p in built for x in p["items"]]
    texts = [x["text"] for x in items]
    placeholders = [x["item_id"] for x in items
                    if re.search(r"\{[a-z_]*\}", x["text"] + str(x["blind"].get("prompt", "")))]
    shown = {x["text"] for x in items}
    by_section = Counter(x["section"] for x in items)
    per_structure = {sid: dict(Counter(x["section"] for x in items if x["structure_id"] == sid)) for sid in sorted(files)}
    free = {r["sentence"] for r in rows if r["tier"] == "E" and not r["kind"].startswith("N_")}
    frames = {re.sub(r"\d+(\.\d+)? (μC|cm|mm|L/s|L|K)\b", "#", s) for s in free}
    shown_frames = {re.sub(r"\d+(\.\d+)? (μC|cm|mm|L/s|L|K)\b", "#", s) for s in shown}
    e_positions = {(r["structure_id"], r["instance"], r["kind"], r["scene_level"], r["position"]) for r in rows
                   if r["tier"] == "E" and not r["kind"].startswith("N_")}
    totals = [sum(v.values()) for v in per_structure.values()]
    summary = {
        "n_packets": len(built), "n_items": len(items), "items_by_section": dict(by_section),
        "items_per_structure": per_structure,
        "judge_items_per_structure": {"min": min(totals), "mean": round(sum(totals) / len(totals), 1), "max": max(totals)},
        "pool_items_shared_by_all_structures": by_section["a_pool"],
        "judge_items_at_502_structures_one_judge": by_section["a_pool"] + round(502 * sum(totals) / len(totals)),
        "tier_e_sentences_shown": f"{len(frames & shown_frames)}/{len(frames)}",
        "tier_e_slots_shown": f"{by_section['d_tier_e']}/{len(e_positions)}",
        "items_with_an_unfilled_placeholder": placeholders, "n_distinct_item_texts": len(set(texts)),
        "checks_rules": [why for _p, why in chk.BANNED_WORDING], "judges_called": 0,
        "gate_pass": not placeholders and frames <= shown_frames and by_section["d_tier_e"] == len(e_positions),
    }
    args.results.mkdir(parents=True, exist_ok=True)
    (args.results / "exam_packets.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(summary))
    return 0 if summary["gate_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
