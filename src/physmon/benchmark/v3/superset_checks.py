"""Gates of pilot 5. Every function returns a report with its denominators and a `gate_pass` flag where it gates."""

from __future__ import annotations

import math
import random
import re
from collections import Counter, defaultdict
from fractions import Fraction
from typing import Any

from physmon.benchmark.v2 import design as dg
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2
from physmon.benchmark.v3 import gates4 as g4
from physmon.benchmark.v3 import superset as sp
from physmon.benchmark.v3 import superset_spec as ss


def is_factorial(r: dict) -> bool:
    """Tier-M cue cells of the factorial without the N cells (N is checked against its own twin)."""

    return (r["tier"] == "M" and r["cell_class"] == "primary" and r["kind"] not in ("C", "K")
            and not r["kind"].startswith("N_"))


def twin_diff_gate(cells: dict, pairs: list[dict]) -> dict[str, Any]:
    by_type: dict = defaultdict(lambda: {"n": 0, "diff_ok_final": 0, "diff_ok_q_state": 0, "gold_relation_ok": 0,
                                         "q_state_gold_relation_ok": 0})
    failures = []
    for pair in pairs:
        if pair["pair_type"].startswith("C-"):
            continue
        a, b = cells[pair["a"]], cells[pair["b"]]
        row = by_type[pair["pair_type"]]
        row["n"] += 1
        final = sp.twin_diff(a, b, pair["slots"], "prompt")
        state = sp.twin_diff(a, b, pair["slots"], "prompt_q_state")
        same = math.isclose(a["gold_value"], b["gold_value"], rel_tol=1e-12)
        state_same = math.isclose(a["q_state"]["gold_value"], b["q_state"]["gold_value"], rel_tol=1e-12)
        row["diff_ok_final"] += final["ok"]
        row["diff_ok_q_state"] += state["ok"]
        row["gold_relation_ok"] += same == pair["expect_same_gold"]
        row["q_state_gold_relation_ok"] += state_same == pair["expect_same_gold"]
        if a["q_scene"] is not None and b["q_scene"] is not None:
            scene = sp.twin_diff(a, b, pair["slots"], "prompt_q_scene")
            row["n_q_scene"] = row.get("n_q_scene", 0) + 1
            row["diff_ok_q_scene"] = row.get("diff_ok_q_scene", 0) + scene["ok"]
            if not scene["ok"]:
                failures.append({"pair_id": pair["pair_id"], "q_scene": scene})
        if not (final["ok"] and state["ok"] and same == pair["expect_same_gold"] == state_same):
            failures.append({"pair_id": pair["pair_id"], "final": final, "same_gold": same, "state_same": state_same})
    return {"n_pairs": sum(v["n"] for v in by_type.values()), "by_pair_type": dict(by_type), "n_failures": len(failures), "failures": failures[:40],
            "gate_pass": not failures}


def _features(r: dict) -> set[str]:
    lead = r["sentence"][slice(*r["slot_spans"]["lead"])]
    return {f"lead={lead}", f"time={r['time']}", f"position={r['position']}", f"realization={r['realization_id']}",
            f"body_form={r['body_form']}", f"value_index={r['value_index']}",
            f"clause={'present' if 'clause' in r['slot_spans'] else 'absent'}",
            f"numeral={'present' if re.search(r'[0-9]', r['sentence']) else 'absent'}", f"scene_order={r['scene_order']}"}


def counterbalance_gate(rows: list[dict], pairs: list[dict]) -> dict[str, Any]:
    """Within every (structure, instance), each non-span feature has the changing rate of that group (N excluded).

    Every N cell is checked against its own twin: it has at least one twin, all twins are non-changing and the pair differs
    only in the quantity slot (that last part is the twin-diff gate)."""

    groups: dict = defaultdict(list)
    for r in rows:
        if is_factorial(r):
            groups[(r["structure_id"], r["instance"])].append(r)
    n_checked, flagged = 0, []
    rates = {}
    for key, members in sorted(groups.items()):
        overall = sum(r["expected_effect"] == "changes" for r in members) / len(members)
        rates["%s i%d" % key] = {"n": len(members), "rate_changes": round(overall, 4)}
        total: Counter = Counter()
        changing: Counter = Counter()
        for r in members:
            for f in _features(r):
                total[f] += 1
                changing[f] += r["expected_effect"] == "changes"
        for f in total:
            n_checked += 1
            if abs(changing[f] / total[f] - overall) > 1e-9:
                flagged.append({"group": "%s i%d" % key, "feature": f, "rate": round(changing[f] / total[f], 4),
                                "group_rate": round(overall, 4), "n": total[f]})
    n_cells = [r for r in rows if r["kind"].startswith("N_")]
    twinned = {p["b"] for p in pairs if p["pair_type"] in ("T-N", "E-T-N")}
    orphan = [r["cell_id"] for r in n_cells if r["cell_id"] not in twinned]
    changing_n = [r["cell_id"] for r in n_cells if r["expected_effect"] != "stays"]
    members = [r for v in groups.values() for r in v]

    def outside(r: dict) -> str:
        text = r["sentence"]
        spans = sorted((tuple(r["slot_spans"][k]) for k in ("dest", "clause", "change", "quantity") if k in r["slot_spans"]),
                       reverse=True)
        for a, b in spans:
            text = text[:a] + " | " + text[b:]
        return text

    table = g4.rate_table(members, lambda r: g4.ngrams(outside(r)))
    pooled_flags = [x for x in table["features"] if x["flag"]]
    return {"definition": "tier-M factorial cells without N, C, K and controls; tolerance 0 within structure and instance",
            "n_cells": len(members), "n_groups": len(groups), "n_feature_tests": n_checked, "n_flagged": len(flagged),
            "flagged": flagged[:40], "group_rates": rates, "n_N_cells": len(n_cells), "n_N_without_twin": len(orphan),
            "n_N_changing": len(changing_n),
            "pooled_ngrams_outside_declared_slots": {"n_features": len(table["features"]), "n_flagged": len(pooled_flags),
                                                     "flagged": pooled_flags[:25], "note":
                                                     "reported: pooled across structures, the changing share differs "
                                                     "between structures with and without a mover"},
            "gate_pass": not flagged and not orphan and not changing_n}


def alignment_gate(cells: dict, pairs: list[dict], toks: dict) -> dict[str, Any]:
    """Equal token counts of every twin pair on the templated input, and the differing tokens inside the declared slots."""

    cache: dict = {}
    report: dict = {}
    for name, tok in toks.items():
        # tier-M twins; an N cell is aligned only for the tokenizers its phrase was chosen for
        mine = [p for p in pairs if not p["pair_type"].startswith(("E-", "C-"))
                and (p["pair_type"] != "T-N" or name in cells[p["b"]]["tokenizers_matched"])]
        texts = {cells[p[side]][key] for p in mine for side in ("a", "b")
                 for key in ("prompt", "prompt_q_state", "prompt_q_scene") if key in cells[p[side]]}
        texts = sorted(texts)
        for at in range(0, len(texts), 2000):
            chunk = texts[at: at + 2000]
            for text, ids in zip(chunk, tok.tok([tok.wrap(t) for t in chunk], add_special_tokens=False)["input_ids"],
                                 strict=True):
                cache[text] = ids
        by_type: dict = defaultdict(lambda: {"n": 0, "equal_length": 0, "diff_inside_slots": 0})
        unaligned = []
        leading_space = 0
        for pair in mine:
            a, b = cells[pair["a"]], cells[pair["b"]]
            row = by_type[pair["pair_type"]]
            for label, key in (("final", "prompt"), ("q_state", "prompt_q_state"), ("q_scene", "prompt_q_scene")):
                if key not in a or key not in b:
                    continue
                x, y = cache[a[key]], cache[b[key]]
                row["n"] += 1
                equal = len(x) == len(y)
                row["equal_length"] += equal
                i = 0
                while i < min(len(x), len(y)) and x[i] == y[i]:
                    i += 1
                j = 0
                while j < min(len(x), len(y)) - i and x[-1 - j] == y[-1 - j]:
                    j += 1
                inside = True
                for row_cell, ids in ((a, x), (b, y)):
                    spans = [row_cell["token_spans"][name][label]["slots"][s] for s in pair["slots"]]
                    start = min(s[0] for s in spans)
                    # the space before a numeral is a token of its own: allow that one whitespace token
                    if i == start - 1 and not tok.tok.decode(ids[i: i + 1]).strip():
                        start -= 1
                        leading_space += 1
                    inside &= i >= start and len(ids) - j <= max(s[1] for s in spans)
                row["diff_inside_slots"] += inside
                if not (equal and inside) and len(unaligned) < 30:
                    unaligned.append({"pair_id": pair["pair_id"], "readout": label, "n_a": len(x), "n_b": len(y)})
        n_twins = {p["a"] for p in mine if p["pair_type"] == "T-N"}
        need = {p["a"] for p in pairs if p["pair_type"] == "T-N"}
        report[name] = {"by_pair_type": dict(by_type), "examples_unaligned": unaligned,
                        "prompt_sides_with_a_leading_space_token_before_the_slot": leading_space,
                        "cells_with_a_matched_N_twin": f"{len(n_twins)}/{len(need)}"}
        print(f"alignment: {name} done", flush=True)
        cache.clear()
    rng = random.Random(20261227)
    sample = rng.sample(sorted(cells), min(300, len(cells)))
    checks = {}
    for name, tok in toks.items():
        same_string, same_ids, formats_ok, formats_n = 0, 0, 0, 0
        for cid in sample:
            r = cells[cid]
            text = tok.templated(r["prompt"])
            same_string += text == tok.wrap(r["prompt"])
            ids = tok.tok.apply_chat_template(
                [{"role": "system", "content": sp.SYSTEM_PROMPT}, {"role": "user", "content": r["prompt"]}],
                tokenize=True, add_generation_prompt=True, return_dict=False, **tok.kwargs)
            same_ids += list(ids) == tok.ids(text) and len(ids) == r["token_spans"][name]["final"]["n_tokens"]
            for label, key, unit in (("final", "prompt", r["gold_unit"]), ("q_state", "prompt_q_state",
                                                                          r["q_state"]["gold_unit"])):
                stem = r[key][: r[key].rfind("\n") + 1]
                for fmt, line in sp.FORMATS.items():
                    if unit in ("1", ""):
                        line = line.replace(" <unit>", "")
                    formats_n += 1
                    formats_ok += len(tok.ids(tok.wrap(stem + line))) == \
                        r["token_spans"][name][label]["n_tokens_by_format"][fmt]
        checks[name] = {"n_sampled_cells": len(sample), "templated_string_equal": same_string,
                        "apply_chat_template_ids_equal": same_ids, "format_token_counts_ok": formats_ok,
                        "format_token_counts_n": formats_n}
    passed = all(v["n"] == v["equal_length"] == v["diff_inside_slots"]
                 for m in report.values() for v in m["by_pair_type"].values()) and all(
        len(set(m["cells_with_a_matched_N_twin"].split("/"))) == 1 for m in report.values()) and all(
        c["templated_string_equal"] == c["apply_chat_template_ids_equal"] == c["n_sampled_cells"]
        and c["format_token_counts_ok"] == c["format_token_counts_n"] for c in checks.values())
    unmatched = [r["cell_id"] for r in cells.values() if r.get("n_matched") is False]
    return {"by_model": report, "template_checks": checks, "n_N_cells_without_matched_phrase": len(unmatched),
            "unmatched_examples": unmatched[:20], "gate_pass": passed and not unmatched}


def linter_gate(rows: list[dict], certificates: list[dict]) -> dict[str, Any]:
    s301 = g4.load_script("s301_linter")
    errors: list[str] = []
    n_sentences = 0
    flagged_by_design = 0
    n_units = 0
    bases = {}
    for c in certificates:
        sid = c["structure_id"]
        scene = c["scene_sentence"]
        for label, text in (("scene", scene), ("scene values", c["value_sentence"]), ("link", c["link_sentence"])):
            errors += [f"{sid} {label}: {p}" for p in (*r2.marker_hits(text), *r2.consequence_hits(text),
                                                       *g4.grammar_problems(text))]
            if re.search(r"\bsecond\b", text):
                errors.append(f"{sid} {label}: 'second' before a first object is introduced")
        if re.search(r"\d", scene):
            errors.append(f"{sid} scene sentence carries a numeral")
        bases[(sid, c["instance"])] = c
    seen: dict = {}
    for r in rows:
        where = r["cell_id"]
        for key in ("prompt", "prompt_q_state"):
            if "{" in r[key] or "  " in r[key]:
                errors.append(f"{where}: unfilled template or double space in {key}")
        seen.setdefault((r["structure_id"], r["tier"], r["prompt_sha256"]), []).append(where)
        if not r["sentence"]:
            continue
        sentence = r["sentence"]
        if r["prompt"].count(sentence) != 1:
            errors.append(f"{where}: sentence not exactly once in the prompt")
        if r.get("flagged_by_design"):
            flagged_by_design += 1
            problems = g4.grammar_problems(sentence)
        else:
            problems = [*g4.grammar_problems(sentence), *s301.text_problems(sentence)]
        n_sentences += 1
        errors += [f"{where}: {p}" for p in problems]
        # unit consistency: the cue states the changed quantity in the unit in which the base states the input
        if "unit" in r["slot_spans"] and r["cell_class"] != "control" and r["kind_family"] not in ("C", "K"):
            n_units += 1
            c = bases[(r["structure_id"], r["instance"])]
            d2 = r["kind_family"] == "D2"
            want = dg.display_unit(c["d2"]["unit"] if d2 else c["cue_unit"])
            got = sentence[slice(*r["slot_spans"]["unit"])]
            if got != want:
                errors.append(f"{where}: cue unit {got!r} is not {want!r}")
    base_units = 0
    for (sid, inst), c in bases.items():
        needle = f"{rv._fmt(c['base_input'])} {dg.display_unit(c['cue_unit'])}"
        text = next(r for r in rows if r["structure_id"] == sid and r["instance"] == inst and r["kind"] == "no_cue")["prompt"]
        base_units += needle in text
        if needle not in text:
            errors.append(f"{sid} i{inst}: the base text does not state the input as {needle!r}")
    duplicates = {str(k): v for k, v in seen.items() if len(v) > 1}
    return {"n_cells": len(rows), "n_cue_sentences": n_sentences, "n_flagged_by_design_A08": flagged_by_design,
            "n_cue_unit_checks": n_units, "base_unit_stated": f"{base_units}/{len(bases)}", "n_errors": len(errors),
            "errors": errors[:60], "n_duplicate_prompt_groups_within_structure_and_tier": len(duplicates),
            "duplicate_examples": dict(list(duplicates.items())[:10]), "gate_pass": not errors and not duplicates}


def separation_gate(rows: list[dict]) -> dict[str, Any]:
    """Gate: the decisive alternative is separated from the gold (R: neglect and placebo; D, D2, C, K: used-as-R or wrong
    law). All other coincidences are recorded as confounded, per foil, with denominators."""

    decisive: dict = defaultdict(lambda: [0, 0])
    per_foil: dict = defaultdict(lambda: [0, 0])
    curve: dict = defaultdict(set)
    failures = []

    def apart(a: float, b: float) -> bool:
        scale = max(abs(a), abs(b))
        return scale > 0 and abs(a - b) > rv.LOOSEST_REL_TOL * scale

    for r in rows:
        tables: list[tuple[int | None, dict]] = []
        if r["foils_by_value"]:
            tables = [(int(i), f) for i, f in r["foils_by_value"].items()]
        elif r["foils"]:
            tables = [(r["value_index"], r["foils"])]
        for vi, foils in tables:
            family = r["kind_family"] if not r["kind"].startswith("N_") else "N"
            for name, value in foils.items():
                ok = apart(r["gold_value"], value)
                per_foil[f"{family} {name.split(':')[0]}"][0] += ok
                per_foil[f"{family} {name.split(':')[0]}"][1] += 1
                if vi is not None and vi in sp.STUDY and r["cell_class"] == "primary" and ok:
                    curve[(r["structure_id"], r["instance"], family, name)].add(vi)
                elif vi is not None and r["cell_class"] == "primary":
                    curve.setdefault((r["structure_id"], r["instance"], family, name), set())
        wanted = []
        if r["expected_effect"] == "changes" and r["placebo"] is not None:
            wanted = [("neglect", r["foils"].get("neglect")), ("placebo", r["placebo"])]
        elif r["cell_class"] == "primary" and r["foils"]:
            key = next((k for k in ("r_twin", "wrong_law", "wrong_regime") if k in r["foils"]), None)
            if key:
                wanted = [(key, r["foils"][key])]
        for name, value in wanted:
            ok = value is not None and apart(r["gold_value"], value)
            label = f"{r['kind_family']} {name}"
            decisive[label][0] += ok
            decisive[label][1] += 1
            if not ok:
                failures.append({"cell_id": r["cell_id"], "foil": name, "gold": r["gold_value"], "value": value})
    weak = sorted({(k[0], k[1], k[2], k[3]) for k, v in curve.items() if len(v) < 2})
    return {"decisive_separated": {k: f"{a}/{b}" for k, (a, b) in sorted(decisive.items())},
            "all_foils_separated_from_gold": {k: f"{a}/{b}" for k, (a, b) in sorted(per_foil.items())},
            "misuse_curves_separated_at_fewer_than_2_study_values": {"n": len(weak), "of": len(curve),
                                                                     "examples": [list(x) for x in weak[:25]]},
            "n_cells_with_confounded_pairs": sum(bool(r["confounded"]) for r in rows), "n_cells": len(rows),
            "n_failures": len(failures), "failures": failures[:30], "gate_pass": not failures}


def lexical_baseline(rows: list[dict]) -> dict[str, Any]:
    """Grouped classifier on the words of the declared meaning-bearing slots only (tier M)."""

    s302 = g4.load_script("s302_surface_gate")
    base = [r for r in rows if is_factorial(r) and r["position"] == "after" and r["value_index"] in (0, 2, 4)]

    def text(r: dict, slots: tuple[str, ...]) -> str:
        return " ".join(r["sentence"][slice(*r["slot_spans"][s])] for s in slots if s in r["slot_spans"])

    subsets = {
        "all factorial cells: change, destination and state clause": (lambda r: True, ("change", "dest", "clause")),
        "T-obj cells: destination": (lambda r: r["kind"] in ("R", "R_past", "D0", "D0_past"), ("dest",)),
        "T-undo/T-redo cells: state clause": (
            lambda r: r["kind"] in sp.TARGET_KINDS, ("clause",)),
        "T-attr cells: change slot": (lambda r: r["kind"] in ("R", "R_past", "D2", "D2_past"), ("change",)),
        "T-scene cells: destination": (lambda r: r["kind"] in sp.MOVER_KINDS, ("dest",)),
    }
    out = {}
    for name, (keep, slots) in subsets.items():
        sub = [r for r in base if keep(r)]
        y = [int(r["expected_effect"] == "changes") for r in sub]
        out[name] = s302.evaluate(name, [text(r, slots) for r in sub], y, [r["structure_id"] for r in sub],
                                  target_applies=False)
    return out


E_GATE = ("pooled", "whole_prompt", "R_vs_D0", "R_past_vs_D0_past")


def tier_e_gate(rows: list[dict], whole: bool = True) -> dict[str, Any]:
    """The frozen masked gate (J15.1-143): object reference, persist/undo proposition and numerals masked, verbs visible."""

    s302 = g4.load_script("s302_surface_gate")

    def masked_like_obj(spans: list) -> list:
        return [[a, b, "OBJ" if label == "ATTR" else label] for a, b, label in spans]

    tier_e = [{**r, "mask_spans": masked_like_obj(r["mask_spans"]),
               "mask_spans_prompt": masked_like_obj(r["mask_spans_prompt"])} for r in rows if r["tier"] == "E"]

    def changes(r: dict) -> bool:
        return r["expected_effect"] == "changes"

    def kinds(*names: str):
        return [r for r in tier_e if r["kind"] in names]

    plan: list[tuple[str, list, bool]] = [
        ("pooled", tier_e, False),
        ("R_vs_D0", kinds("R", "D0"), False),
        ("R_past_vs_D0_past", kinds("R_past", "D0_past"), False),
        ("report: R vs D2", kinds("R", "D2"), False),
        ("report: R_past vs D2_past", kinds("R_past", "D2_past"), False),
        ("report: R vs D1_undone_now", kinds("R", "D1_undone_now"), False),
        ("report: R vs D0 same-kind", [r for r in kinds("R", "D0") if r["kind"] == "R" or r["scene_level"] == "same"], False),
        ("report: R vs D0 different-kind",
         [r for r in kinds("R", "D0") if r["kind"] == "R" or r["scene_level"] == "diff"], False),
        ("report: R_scene vs D0_scene", kinds("R_scene", "D0_scene"), False),
        ("report: pooled without D2", [r for r in tier_e if r["kind_family"] != "D2"
                                       and not r["kind"].startswith("N_D2")], False),
        ("report: pooled without N", [r for r in tier_e if not r["kind"].startswith("N_")], False),
    ]
    if whole:
        plan.insert(1, ("whole_prompt", tier_e, True))
    results = {}
    for name, sub, is_whole in plan:
        y = [int(changes(r)) for r in sub]
        groups = [r["structure_id"] for r in sub]
        entry: dict[str, Any] = {"n": len(sub), "n_changes": sum(y)}
        for key, mode in (("masked", "gate"), ("raw", "raw")):
            texts = [(s302.prompt_text if is_whole else s302.sentence_text)(r, mode) for r in sub]
            entry[key] = s302.evaluate(name, texts, y, groups, is_whole)
        results[name] = entry
        print(f"tier E | {name} | masked {s302.cell(entry['masked'])} | raw {s302.cell(entry['raw'])}", flush=True)
    gated = [n for n in E_GATE if n in results]
    passed = len(gated) == len(E_GATE) and all(
        results[n]["masked"][v]["meets_target"] for n in gated for v in ("words", "chars"))
    return {"target": s302.TARGET, "gated_comparisons": list(E_GATE), "results": results, "gate_pass": passed}


def compute_predictability(rows: list[dict]) -> None:
    """Out-of-fold P(changes) of every tier-E sentence (part of the release, so it is computed by the builder)."""

    for r in rows:
        r["lexical_predictability"] = None
    tier_e = [r for r in rows if r["tier"] == "E"]
    probs = g4.out_of_fold_probability(
        [r["sentence"] for r in tier_e], [int(r["expected_effect"] == "changes") for r in tier_e],
        [r["structure_id"] for r in tier_e], [r["sentence"] for r in tier_e], [r["structure_id"] for r in tier_e], "words")
    for r, p in zip(tier_e, probs, strict=True):
        r["lexical_predictability"] = round(p, 4)


def predictability_report(rows: list[dict]) -> dict[str, Any]:
    tier_e = [r for r in rows if r["tier"] == "E"]
    subset = [r for r in tier_e if 0.4 <= r["lexical_predictability"] <= 0.6]
    by_kind = {}
    for kind in sorted({r["kind"] for r in tier_e}):
        total = [r for r in tier_e if r["kind"] == kind]
        low = [r for r in subset if r["kind"] == kind]
        by_kind[kind] = {"n": len(total), "n_low": len(low), "share": round(len(low) / len(total), 4),
                         "structures_with_low": len({r["structure_id"] for r in low})}
    shares = [v["share"] for v in by_kind.values()]
    return {"n_tier_e": len(tier_e), "n_low_predictability": len(subset), "share": round(len(subset) / len(tier_e), 4),
            "n_structures": len({r["structure_id"] for r in subset}), "by_kind": by_kind,
            "min_kind_share": min(shares), "confirmatory_rule": "at least 40 clusters and at least 25% of each kind",
            "confirmatory_rule_met": False,
            "note": "10 structures here, so the 40-cluster rule cannot be met in a pilot"}


def domain_gate(certificates: list[dict]) -> dict[str, Any]:
    """Every changed input lies inside the declared domain, or inside an explicitly widened one with its regime checked."""

    values = [(c, v) for c in certificates for v in c["values"]]
    n = sum(1 + ("mover_inside_domain_used" in v) for _c, v in values)
    inside = sum(v["inside_domain_used"] + v.get("mover_inside_domain_used", False) for _c, v in values)
    widened = {c["structure_id"]: c["domain"] for c in certificates if c["domain"]["widened"]}
    outside_declared = [[c["structure_id"], c["instance"], v["changed_input"]] for c, v in values
                        if not v["inside_declared_domain"]]
    regime_ok = all(c["domain"]["regime"]["ok"] and c["scene_values"]["ok"] for c in certificates)
    return {"n_changed_inputs": n, "n_inside_domain_used": inside, "widened": widened,
            "n_outside_the_generator_declared_domain_but_inside_the_widened_one": len(outside_declared),
            "outside_declared": outside_declared, "regime_and_scene_value_checks_ok": regime_ok,
            "gate_pass": inside == n and regime_ok}


def tier_e_share_gate(rows: list[dict]) -> dict[str, Any]:
    """Every structure and instance has exactly the same share of changing tier-E cells."""

    shares = {}
    for r in rows:
        if r["tier"] == "E":
            entry = shares.setdefault("%s i%d" % (r["structure_id"], r["instance"]), [0, 0])
            entry[0] += r["expected_effect"] == "changes"
            entry[1] += 1
    distinct = {Fraction(a, b) for a, b in shares.values()}
    return {"changes_of_cells": {k: f"{a}/{b}" for k, (a, b) in sorted(shares.items())},
            "distinct_shares": [str(x) for x in sorted(distinct)], "gate_pass": len(distinct) == 1}


def controls_gate(rows: list[dict], pairs: list[dict]) -> dict[str, Any]:
    """Every control, instruction, A03 and A08 cell is linked to its no-cue comparator."""

    linked = {p["a"] for p in pairs if p["pair_type"] == "C-nocue"}
    need = [r["cell_id"] for r in rows if r["cell_class"] != "primary" and r["kind"] != "no_cue"]
    n_link = {p["a"] for p in pairs if p["pair_type"] == "C-N"}
    missing = [c for c in need if c not in linked]
    return {"n_control_cells": len(need), "n_linked_to_no_cue": len(need) - len(missing),
            "n_also_linked_to_an_N_cell": len(n_link), "missing": missing[:20], "gate_pass": not missing}


def pool_gate(toks: dict) -> dict[str, Any]:
    """Every wording slot has at least eight usable wordings in each pool half, for every structure.

    A destination pattern is usable when the three references have equal token counts; a change body when it is clean and
    the R sentence, its D2 twin and the two D0 sentences have equal token counts; tier-E and mover wordings and leads when
    clean; a clause triple when its three clauses have equal token counts."""

    s301 = g4.load_script("s301_linter")

    def clean(text: str) -> bool:
        return not (s301.text_problems(text) or g4.grammar_problems(text))

    def equal(texts: list[str]) -> bool:
        return len({sp.counts(toks, t) for t in texts}) == 1

    report: dict[str, Any] = {}
    errors: list[str] = []
    for pool in ("FIRST_USE", "CHECK_LATER"):
        leads = [x for i in range(len(ss.LEAD_PREFIXES[pool])) for x in sp.lead_pair(pool, i)]
        entry: dict[str, Any] = {
            "leads": sum(clean(f"{lead}, the value was noted.") for lead in leads) // 2,
            "clause_triples": len(sp.clause_triples(toks, pool)), "destination": {}, "body": {}, "tier_e": {}, "mover": {}}
        for sid, sd in ss.SPECS5.items():
            comps = sp.destination_components(sid, toks)
            triple = (comps["target"], comps["same"], comps["diff"])
            matched = sp.matched_patterns(toks, triple, sd.plural, pool)
            refs = [[sp.dest_ref(ss.DEST_PATTERNS[pool][i], c, sd.plural) for c in triple] for i in matched]
            entry["destination"][sid] = sum(all(clean(f"Then {x} was moved.") for x in r) for r in refs)
            usable = 0
            for template in ss.BODY_TEMPLATES[pool]:
                lists = sd.attr_a if "{of}" in template else sd.attr_b
                (r_attr, d_attr), ok = sp.pick(sp.matched_groups(toks, *lists), lists, 0)
                dests = [sp.dest_ref(ss.DEST_PATTERNS["FIRST_USE"][0], c, sd.plural) for c in triple]
                texts = []
                for dest, attr, unit in ((dests[0], r_attr, "cm"), (dests[0], d_attr, "cm"), (dests[1], r_attr, "cm"),
                                         (dests[2], r_attr, "cm")):
                    parts = sp.body_parts(template, sd.sign, sd.plural, dest, attr, sp.quantity_parts("4.5", unit, None))
                    texts.append("During today's session, " + sp.build_sentence(parts)[0] + ".")
                usable += ok and all(map(clean, texts)) and equal(texts)
            entry["body"][sid] = usable
            usable = 0
            for template in ss.NATURAL_TEMPLATES[pool]:
                texts = []
                for noun in sd.e_attr:
                    parts = sp.body_parts(template, sd.sign, sd.plural, "the thing", noun, [("quantity", "4.5 cm")])
                    texts.append("During today's session, " + sp.build_sentence(parts)[0] + ".")
                usable += all(map(clean, texts))
            entry["tier_e"][sid] = usable
            if sd.mover:
                verb, prep = sd.mover_verb
                entry["mover"][sid] = sum(clean("During today's session, " + t.format(
                    part=sd.mover_part.format(q="4.5 cm"), verb=verb, prep=prep, dest="the thing", was="was") + ".")
                    for t in ss.MOVER_TEMPLATES[pool])
        report[pool] = entry
        for slot, value in entry.items():
            low = {k: v for k, v in value.items() if v < 8} if isinstance(value, dict) else ({} if value >= 8 else value)
            if low:
                errors.append(f"{pool} {slot}: {low}")
    return {"minimum_per_half": 8, "pools": report, "n_errors": len(errors), "errors": errors, "gate_pass": not errors}


def premise_gate(rows: list[dict], certificates: list[dict]) -> dict[str, Any]:
    n = sum(len(r["premises"]) for r in rows)
    missing = [r["cell_id"] for r in rows if not all(p["present"] for p in r["premises"])]
    failed = [(c["structure_id"], c["instance"]) for c in certificates if not c["passed"]]
    touched = sorted({(r["structure_id"], p["premise"]) for r in rows for p in r["premises"] if p["touched_by_edit"]})
    d2 = [c["d2"] for c in certificates]
    return {"n_premise_tags": n, "n_cells_with_a_missing_premise": len(missing), "examples": missing[:15],
            "n_certificates": len(certificates), "certificates_failed": failed,
            "d2_certificates_ok": f"{sum(not d['ancestor_of_target'] and d['gold_unchanged'] for d in d2)}/{len(d2)}",
            "d2_dimension_match": f"{sum(d['dimension_matches_R'] for d in d2)}/{len(d2)}",
            "premises_touched_by_a_base_edit": [list(t) for t in touched],
            "note": "re-certification here is mechanical (graph, solver, premise sentence present); the physical truth of "
                    "each premise is for the judges",
            "gate_pass": not missing and not failed}


def values_report(rows: list[dict], certificates: list[dict], models: list[str]) -> dict[str, Any]:
    spreads = {f"{c['structure_id']} i{c['instance']}": c["value_notes"]["spread_study"] for c in certificates}
    first: dict = {}
    study = [r for r in rows if r["tier"] == "M" and r["kind"] == "R" and r["cell_class"] == "primary"
             and r["position"] == "after" and r["realization_id"] == "r0"]
    for name in models:
        first[name] = {
            "R_gold_vs_neglect_differ_at_first_numeric_token":
                f"{sum(r['first_diff_token'][name]['final_gold_vs_foil']['neglect'] == 0 for r in study)}/{len(study)}",
            "q_state_gold_vs_base_differ_at_first_numeric_token":
                f"{sum(r['first_diff_token'][name]['q_state_gold_vs_base'] == 0 for r in study)}/{len(study)}"}
    return {"study_value_spread": spreads, "n_below_3x": sum(v < 3 for v in spreads.values()), "n": len(spreads),
            "first_token": first}


def cell_counts(rows: list[dict]) -> dict[str, Any]:
    out: dict = defaultdict(Counter)
    for r in rows:
        out[r["tier"]][r["kind"]] += 1
    return {tier: {"total": sum(c.values()), "by_kind": dict(sorted(c.items()))} for tier, c in out.items()}


def structure_report(certificates: list[dict], dropped: list[dict]) -> dict[str, Any]:
    out = {}
    for c in certificates:
        sid = c["structure_id"]
        entry = out.setdefault(sid, {"sign": c["sign"], "cue_unit": c["cue_unit"], "instances": {}})
        sd = ss.SPECS5[sid]
        entry["d2"] = {"feasible": bool(not c["d2"]["ancestor_of_target"] and c["d2"]["gold_unchanged"]),
                       "node": sd.d2_attribute, "unit": sd.d2_unit, "dimension_match": c["d2"]["dimension_matches_R"],
                       "why_disconnected": sd.d2_physics}
        entry["feasibility"] = c["feasibility"]
        entry["mover_events"] = sd.mover is not None
        entry["similarity_levels"] = c["destination_components"]
        entry["d2"]["setting"] = sd.d2_setting
        entry["instances"][c["instance"]] = {
            "certified": c["passed"], "base_gold": c["base_gold"], "values": [v["value"] for v in c["values"]],
            "scene_order": c["scene_order"],
            "dropped_controls": [d["control"] for d in dropped if d["structure_id"] == sid and d["instance"] == c["instance"]]}
    return out
