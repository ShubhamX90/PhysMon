"""Gates of pilot 5d. Every function returns a report with its denominators and a `gate_pass` flag where it gates.

Gates that did not change are taken from `superset_checks` (domain, separation, controls, tier-E share, the tier-E classifier).
"""

from __future__ import annotations

import math
import random
import re
from collections import Counter, defaultdict
from typing import Any

from sklearn.metrics import roc_auc_score

from physmon.benchmark.v2 import design as dg
from physmon.benchmark.v2 import rolevalue as rv
from physmon.benchmark.v2 import rolevalue_v2 as r2
from physmon.benchmark.v3 import gates4 as g4
from physmon.benchmark.v3 import p5d as p5c
from physmon.benchmark.v3 import p5d_spec as ss
from physmon.benchmark.v3 import superset as sp
from physmon.benchmark.v3 import superset_checks as chk

# --- wording rules (decisions of 2026-12-27; they apply to every sentence written by the generator or a writer) -----------------

BANNED_WORDING = (
    (r"\bremained in force\b", "a time-unanchored clause"),
    (r"\bput back\b", "'put back' can mean postponed"),
    (r"\brestored?\b", "'restored' is ambiguous"),
    (r"\bthe same change\b", "'the same change' needs an antecedent"),
    (r"\b(that|which) (is|are) (on|in|at|by|under) the\b", "'the X that is on the Y'"),
    (r"\bheld that way\b", "stiff unanchored clause"),
    (r"\bleft as it was\b", "can mean unchanged"),
    (r"\ballowed to stand\b", "does not fix the time of measurement"),
    (r"\bcancell?ed\b", "'cancelled' can mean a plan was dropped"),
    (r"\bcentimetre is a hundredth\b", "leftover unit note"),
)
MOVER_BANNED = r"\b(given|received|took on|taken on|ended up with|gave)\b"
MOVER_INSTALLS = (r"\b(fitted|joined|wound|installed|screwed|slotted|mounted|fixed|clamped|placed|wrapped|connected|went into|"
                  r"built up with|built up when|enlarged when|extended by fitting|lengthened by fitting|poured into)\b")
PAST_TIME = r"\b(last week|yesterday|in an earlier session|on monday|some days ago|at the previous session|last month)\b"
SESSION_TIME = r"\b(today|this morning|this afternoon)\b"
UP_WORDS = (r"\b(more|add\w*|gain\w*|climbed|rose|grew|growing|up|extra|extended|fitted|wound|joined|enlarged|lengthen\w*|"
            r"widen\w*|broaden\w*|higher|greater|farther|outward|hotter|thicken\w*|boost\w*|stretch\w*|pushed|swelled|topped|"
            r"taller|deeper|increas\w*|raise\w*|tipped|poured|fed|heaped|padded|opened|acquir\w*|supplied|applied|"
            r"put|back|away|onto|into|off|received|took|take|out|along|downstream|install\w*|charged|deliver\w*|plac\w*|"
            r"coupled|connected|entered|mounted|bound|wrapped)\b")
DOWN_WORDS = (r"\b(off|less|fewer|cut|reduc\w*|lower\w*|drew|draw\w*|drain\w*|took|taken|taking|remov\w*|shorten\w*|narrow\w*|"
              r"lost|losing|loss|shed|nearer|closer|closed|down|dropp\w*|fell|trim\w*|pared|unwound|unscrewed|strip\w*|peeled|"
              r"scraped|shaved|slimmed|collapsed|sank|slowed|throttled|eased|came out|in by|brought in|pulled|parted|bled|"
              r"relieved|gave up|sawed|planed|shallowed|dialled|unclipped|cooler|shrank|dipped|forward|ground|came|away|left|"
              r"thinned|pinched|withdr\w*)\b")


def wording_problems(text: str) -> list[str]:
    low = text.lower()
    return [f"banned wording ({why})" for pattern, why in BANNED_WORDING if re.search(pattern, low)]


def cue_sentence_problems(r: dict) -> list[str]:
    """Rules that depend on the kind of a cue sentence."""

    low = r["sentence"].lower()
    kind = r.get("control_of") or (r["kind"][2:] if r["kind"].startswith("N_") else r["kind"])
    out = []
    if r.get("object") == "mover":
        if re.search(MOVER_BANNED, low):
            out.append("a mover verb that does not state installation")
        if not re.search(MOVER_INSTALLS, low):
            out.append("a mover sentence without an installing verb")
    if r["tier"] == "M":
        out += clause_problems(r, kind)
    if r["tier"] == "E":
        if "still in place" in low or re.search(r"\bswel", low) or re.search(MOVER_BANNED, low):
            out.append("a wording the review rejected in tier E")
        past = kind in p5c.PAST
        if past and not re.search(PAST_TIME, low):
            out.append("an earlier-session kind without an earlier time")
        if not past and (not re.search(SESSION_TIME, low) or re.search(PAST_TIME, low)):
            out.append("a session kind without (only) today's time")
        if "undone" in kind and "before" not in low:
            out.append("an undone event that does not say 'before' the measurement")
        if "undone" not in kind and "redone" not in kind and re.search(
                r"before (any|anything|the measurement|measuring)", low):
            out.append("a persisting event that reads as undone")
        words = UP_WORDS if r["sign"] > 0 else DOWN_WORDS
        if not re.search(words, low):
            out.append(f"no word for the direction of the change ({p5c.direction(r['sign'])})")
    return out


MAX_CLAUSE_WORDS = 10
# register words that no state clause may use (third adversarial check of pilot 5d)
BANNED_CLAUSE_WORDS = re.compile(
    r"\b(annul\w*|roll\w*back|reissu\w*|renew\w*|retract\w*|reinstat\w*|revok\w*|revocation|regrant\w*|rescind\w*|"
    r"negation|reimpos\w*|reappli\w*|reapplication|scrapped|revived|reading|lasted|that (?:change|reversal|undoing|withdrawal))\b")
WORD = re.compile(r"[a-z]+")
# words of a destination reference that are not names of things
FUNCTION_WORDS = {"the", "a", "an", "on", "in", "by", "at", "of", "atop", "standing", "sitting", "located", "mounted", "hanging",
                  "lying", "resting", "upright", "two", "each", "s"}


def clause_problems(r: dict, kind: str) -> list[str]:
    """A tier-M state clause is one registered clause of the cell's state, at most ten words."""

    clause = r["sentence"][slice(*r["slot_spans"]["clause"])]
    clause = clause.removesuffix(f", {ss.ISOLATION_CLAUSE}")
    at = ss.CLAUSE_STATES.index(p5c.state_of(kind))
    out = []
    if clause not in {quad[at] for quad in ss.CLAUSE_SETS[p5c.POOL]}:
        out.append(f"the clause {clause!r} is not a registered {ss.CLAUSE_STATES[at]} clause")
    if len(clause.split()) > MAX_CLAUSE_WORDS:
        out.append(f"a clause of more than {MAX_CLAUSE_WORDS} words")
    if BANNED_CLAUSE_WORDS.search(clause):
        out.append(f"a register or presupposing word in the clause {clause!r}")
    return out


def unknown_names(certificates: list[dict]) -> list[str]:
    """Words of a destination or scene reference that the base text of that structure never uses."""

    out = []
    for c in certificates:
        sd = p5c.spec_of(c["structure_id"], c["instance"])
        base = c["base_sentences"]
        texts = [base["opener"], base["scene"], base["scene_values"], *base["head"], *base["link"], *base["tail"]]
        known = set(WORD.findall(" ".join(texts).lower()))
        refs = [*sd.scene_refs, *(x for real in c["realizations"] for x in
                                  (real["target"], real["same"], real["diff"], real["d2_dest"]))]
        for ref in refs:
            new = [w for w in WORD.findall(ref.lower()) if w not in known | FUNCTION_WORDS | PARTICIPLES  # G-posture checks them
                   and w.rstrip("s") not in known and w + "s" not in known]
            if new:
                out.append(f"{c['structure_id']}: {ref!r} uses {new}, which the base text never does")
    return sorted(set(out))


def linter_gate(rows: list[dict], certificates: list[dict]) -> dict[str, Any]:
    s301 = g4.load_script("s301_linter")
    errors: list[str] = []
    bases = {}
    n_base = 0
    for c in certificates:
        sid = c["structure_id"]
        base = c["base_sentences"]
        for label, text in [("scene", base["scene"]), ("scene values", base["scene_values"]), ("opener", base["opener"]),
                            *[("link", t) for t in base["link"]]]:
            n_base += 1
            errors += [f"{sid} {label}: {p}" for p in (*r2.marker_hits(text), *r2.consequence_hits(text),
                                                       *g4.grammar_problems(text), *wording_problems(text))]
            if re.search(r"\bsecond\b", text):
                errors.append(f"{sid} {label}: 'second' before a first object is introduced")
        for text in (*base["head"], *base["tail"], base["anchor"]):
            n_base += 1
            # the v2 physics sentences hold formulae ("[ln(...)]", "a uniform"), so the cue-sentence grammar rules do not apply
            errors += [f"{sid} base: {p}" for p in wording_problems(text)]
            if "{" in text or "  " in text:
                errors.append(f"{sid} base: unfilled template or double space")
        if re.search(r"\d", base["scene"]):
            errors.append(f"{sid} scene sentence carries a numeral")
        if not all(c["inputs_stated"].values()):
            errors.append(f"{sid} i{c['instance']}: an input value is not stated: {c['inputs_stated']}")
        bases[(sid, c["instance"])] = c
    seen: dict = {}
    n_sentences = n_units = flagged_by_design = 0
    controls_elsewhere: dict = defaultdict(set)
    questions: set[str] = set()
    for r in rows:
        where = r["cell_id"]
        for _label, key in p5c.READOUTS:
            if key in r and ("{" in r[key] or "  " in r[key]):
                errors.append(f"{where}: unfilled template or double space in {key}")
        questions.add(r["question_final"])
        for label in ("q_state", *p5c.QUERIES):
            if r[label] is not None:
                questions.add(r[label]["question"])
        seen.setdefault((r["structure_id"], r["tier"], r["prompt_sha256"]), []).append(where)
        sentence = r["sentence"]
        if not sentence:
            continue
        if (r["kind_family"] in ("R", "R_redone", "R_scene") and r["expected_effect"] == "stays"
                and not r["kind"].startswith("N_")):
            errors.append(f"{where}: family {r['kind_family']} on a cell whose event leaves the target unchanged")
        if "in another laboratory" in sentence:
            controls_elsewhere[r["structure_id"]].add(sentence)
        if r["prompt"].count(sentence) != 1:
            errors.append(f"{where}: sentence not exactly once in the prompt")
        problems = [*g4.grammar_problems(sentence), *wording_problems(sentence)]
        if r.get("flagged_by_design"):
            flagged_by_design += 1
        else:
            problems += s301.text_problems(sentence)
        if r["cell_class"] != "control" or r.get("control_of"):
            if r["kind_family"] not in ("C", "K"):
                problems += cue_sentence_problems(r)
        n_sentences += 1
        errors += [f"{where}: {p}" for p in problems]
        if r["kind_family"] not in ("C", "K", "control") and not r["kind"].startswith("N_") and r["value"] is not None:
            n_units += 1
            c = bases[(r["structure_id"], r["instance"])]
            want = dg.display_unit(c["d2"]["unit"] if r["kind_family"].startswith("D2") else c["cue_unit"])
            got = sentence[slice(*r["slot_spans"]["quantity"])]
            if not got.endswith(" " + want):
                errors.append(f"{where}: cue quantity {got!r} is not stated in {want!r}")
    for q in sorted(questions):
        errors += [f"question {q!r}: {p}" for p in (*wording_problems(q), *([] if q.endswith("?") else ["no question mark"]))]
    errors += unknown_names(certificates)
    errors += [f"{sid}: 'in another laboratory' in {len(v)} sentences" for sid, v in controls_elsewhere.items() if len(v) > 1]
    duplicates = {str(k): v for k, v in seen.items() if len(v) > 1}
    return {"n_cells": len(rows), "n_base_sentences": n_base, "n_cue_sentences": n_sentences,
            "n_distinct_cue_sentences": len({r["sentence"] for r in rows if r["sentence"]}),
            "n_questions": len(questions), "n_flagged_by_design_A08": flagged_by_design, "n_cue_unit_checks": n_units,
            "banned_wording": [why for _p, why in BANNED_WORDING], "n_errors": len(errors), "errors": errors[:80],
            "n_duplicate_prompt_groups_within_structure_and_tier": len(duplicates),
            "duplicate_examples": dict(list(duplicates.items())[:10]), "gate_pass": not errors and not duplicates}


def formula_gate(rows: list[dict], certificates: list[dict]) -> dict[str, Any]:
    """Review F5: no standard formula in a base text, and `formula_given` exactly where a model-specific formula is kept."""

    found, wrong_flag = [], []
    n_markers = 0
    for c in certificates:
        sid = c["structure_id"]
        base = c["base_sentences"]
        text = " ".join([base["opener"], base["scene"], base["scene_values"], *base["head"], *base["link"], *base["tail"]])
        for marker in ss.STANDARD_FORMULA_MARKERS.get(sid, ()):
            n_markers += 1
            if marker in text:
                found.append(f"{sid} i{c['instance']}: {marker!r}")
    for r in rows:
        if r["formula_given"] != p5c.formula_given(r["structure_id"]):
            wrong_flag.append(r["cell_id"])
    kept = {sid: [f.text for f in p5c.active().formulas[sid] if f.classification == "model_specific"] for sid in p5c.active().ids}
    return {"n_marker_checks": n_markers, "standard_formulas_found": found, "n_cells_with_a_wrong_flag": len(wrong_flag),
            "model_specific_formulas_kept": {sid: v for sid, v in kept.items() if v}, "gate_pass": not found and not wrong_flag}


def numeral_gate(certificates: list[dict]) -> dict[str, Any]:
    """No digit of a released base text comes from anywhere but a displayed typed input (p5d.displayed_inputs)."""

    errors, n = [], 0
    for c in certificates:
        texts = sorted((x["text"] for x in c["displayed_inputs"].values()), key=len, reverse=True)
        sentences = [s for part in c["base_sentences"].values() for s in (part if isinstance(part, list) else [part])]
        for sentence in sentences:
            rest = sentence
            for text in texts:
                rest = re.sub(rf"(?<![\d.]){re.escape(text)}(?!\.?\d)", "", rest)
            n += 1
            if re.search(r"\d", rest):
                errors.append(f"{c['structure_id']} i{c['instance']}: {sentence!r}")
    return {"n_sentences": n, "n_errors": len(errors), "errors": errors[:20], "gate_pass": not errors}


def kind_gate(rows: list[dict]) -> dict[str, Any]:
    """Amendment A7: no numeral-free twin of a K sentence exists; the other numeral-free twins do."""

    kinds = Counter(r["kind"] for r in rows if r["tier"] == "M" and r["cell_class"] == "primary")
    n_of = Counter(r["kind"].split("_")[1] for r in rows if r["tier"] == "M" and r["kind"].startswith("N_"))
    need = ["D0", "D1", *(["D2"] if any(k.startswith("D2") for k in kinds) else []), *(["C"] if kinds["C"] else [])]
    return {"n_N_K_cells": kinds["N_K"], "n_N_cells_by_family": dict(sorted(n_of.items())), "families_required": need,
            "n_K_cells": kinds["K"], "gate_pass": not kinds["N_K"] and all(n_of[f] for f in need)}


# --- premises, twins, counterbalance, readouts, alignment --------------------------------------------------------------------

def premise_gate(rows: list[dict], certificates: list[dict]) -> dict[str, Any]:
    n = sum(len(r["premises"]) for r in rows)
    missing = [r["cell_id"] for r in rows if not r["premises"] or not all(p["present"] for p in r["premises"])]
    failed = [(c["structure_id"], c["instance"]) for c in certificates if not c["passed"]]
    d2 = [c["d2"] for c in certificates]
    feasible = [d for d in d2 if d["feasible"]]
    return {"n_premise_tags": n, "n_cells_with_a_missing_premise": len(missing), "examples": missing[:15],
            "n_certificates": len(certificates), "n_certificates_passed": len(certificates) - len(failed),
            "certificates_failed": failed,
            "d2_feasible": f"{len(feasible)}/{len(d2)}",
            "d2_certificates_ok": f"{sum(not d['ancestor_of_target'] and d['gold_unchanged'] for d in feasible)}/{len(feasible)}",
            "d2_same_unit": f"{sum(d['same_unit_as_R'] for d in feasible)}/{len(feasible)}",
            "no_cue_gold_equals_v1": f"{sum(c['v1_comparison']['gold_equal'] for c in certificates if c['v1_comparison']['v1_no_cue_cell'])}"
                                     f"/{sum(c['v1_comparison']['v1_no_cue_cell'] for c in certificates)}",
            "note": "mechanical re-certification (graph, solver, premise sentence present); the physical truth of each premise "
                    "is for the judges",
            "gate_pass": not missing and not failed}


def twin_diff_gate(cells: dict, pairs: list[dict]) -> dict[str, Any]:
    by_type: dict = defaultdict(lambda: Counter())
    failures = []
    for pair in pairs:
        if pair["pair_type"].startswith("C-"):
            continue
        a, b = cells[pair["a"]], cells[pair["b"]]
        row = by_type[pair["pair_type"]]
        row["n"] += 1
        ok = True
        for label, key in p5c.READOUTS:
            if key in a and key in b:
                diff = p5c.twin_diff(a, b, pair["slots"], label)["ok"]
                row[f"n_{label}"] += 1
                row[f"diff_ok_{label}"] += diff
                ok &= diff
        same = math.isclose(a["gold_value"], b["gold_value"], rel_tol=1e-12)
        state_same = math.isclose(a["q_state"]["gold_value"], b["q_state"]["gold_value"], rel_tol=1e-12)
        if p5c.K_OUT_KIND in (a["kind"], b["kind"]):
            # past the threshold the gold changes although no input does (amendment A12): the state stays the same
            relation = same == pair["expect_same_gold"] and state_same
        else:
            relation = same == pair["expect_same_gold"] == state_same
        row["gold_relation_ok"] += relation
        if not (ok and relation):
            failures.append({"pair_id": pair["pair_id"], "a": pair["a"], "b": pair["b"], "diff_ok": ok,
                             "same_gold": same, "state_same": state_same})
    total = sum(v["n"] for v in by_type.values())
    return {"n_pairs": total, "n_ok": total - len(failures), "by_pair_type": {k: dict(v) for k, v in by_type.items()},
            "n_failures": len(failures), "failures": failures[:40], "gate_pass": not failures}


def is_factorial(r: dict) -> bool:
    return (r["tier"] == "M" and r["cell_class"] == "primary" and r["kind_family"] not in ("C", "K")
            and not r["kind"].startswith("N_"))


def _features(r: dict) -> set[str]:
    lead = r["sentence"][slice(*r["slot_spans"]["lead"])]
    return {f"lead={lead}", f"time={r['time']}", f"position={r['position']}", f"realization={r['realization_id']}",
            f"body_form={r['body_form']}", f"value_index={r['value_index']}", f"sign={r['sign']}",
            f"scene_order={r['scene_order']}",
            f"clause={'present' if 'clause' in r['slot_spans'] else 'absent'}",
            f"numeral={'present' if re.search(r'[0-9]', r['sentence']) else 'absent'}",
            f"redo_clause={'present' if r['persistence'] in ('redo', 'redo_undone') else 'absent'}",
            *(f"clause_word={w}" for w in WORD.findall(r["sentence"][slice(*r["slot_spans"]["clause"])].lower()))}


def signs_of(sid: str, instance: int) -> tuple[int, ...]:
    sd = p5c.spec_of(sid, instance)
    return sd.signs if sd.signs_i is None else sd.signs_i[instance]


def counterbalance_gate(rows: list[dict], pairs: list[dict]) -> dict[str, Any]:
    """Within every (structure, instance), each non-span feature has the changing rate of that group (N excluded); sign and
    scene order are among the features and must both occur. Every N cell has a twin and is non-changing."""

    groups: dict = defaultdict(list)
    for r in rows:
        if is_factorial(r):
            groups[(r["structure_id"], r["instance"])].append(r)
    n_checked, flagged, design, missing = 0, [], {}, []
    words: dict = defaultdict(lambda: [0, 0])  # changing / cells that carry the word, over all groups
    for key, members in sorted(groups.items()):
        name = "%s i%d" % key
        overall = sum(r["expected_effect"] == "changes" for r in members) / len(members)
        orders = Counter(r["scene_order"] for r in members)
        signs = Counter(r["sign"] for r in members)
        if len(orders) != 2 or set(signs) != set(signs_of(*key)):
            missing.append(name)
        design[name] = {"n": len(members), "rate_changes": round(overall, 4), "sign": {str(k): v for k, v in signs.items()},
                        "scene_order": dict(orders),
                        "changing_by_sign": {str(s): sum(r["expected_effect"] == "changes" and r["sign"] == s for r in members)
                                             for s in signs},
                        "sign_x_order": {f"{s}/{o}": n for (s, o), n in
                                         sorted(Counter((r["sign"], r["scene_order"]) for r in members).items())}}
        total: Counter = Counter()
        changing: Counter = Counter()
        states = Counter(r["persistence"] for r in members)
        for r in members:
            for f in _features(r):
                total[f] += 1
                changing[f] += r["expected_effect"] == "changes"
        design[name]["state"] = dict(states)
        for f in sorted(total):
            if f.startswith(("clause_word=", "redo_clause=")):
                words[f][0] += changing[f]
                words[f][1] += total[f]
            n_checked += 1
            if abs(changing[f] / total[f] - overall) > 1e-9:
                flagged.append({"group": name, "feature": f, "rate": round(changing[f] / total[f], 4),
                                "group_rate": round(overall, 4), "n": total[f]})
    n_cells = [r for r in rows if r["kind"].startswith("N_")]
    twinned = {p["b"] for p in pairs if p["pair_type"] in ("T-N", "E-T-N")}
    orphan = [r["cell_id"] for r in n_cells if r["cell_id"] not in twinned]
    changing_n = [r["cell_id"] for r in n_cells if r["expected_effect"] != "stays"]
    return {"definition": "tier-M factorial cells (direct and moved-part events) without N, C, K and controls; tolerance 0 "
                          "within structure and instance",
            "n_cells": sum(len(v) for v in groups.values()), "n_groups": len(groups), "n_feature_tests": n_checked,
            "n_flagged": len(flagged), "flagged": flagged[:40], "groups_missing_a_sign_or_order": missing, "design": design,
            "structures_with_one_sign_only": {sid: s.sign_note for sid, s in p5c.active().specs.items()
                                             if len(signs_of(sid, 0)) == 1 or len(signs_of(sid, 1)) == 1},
            "n_clause_word_and_redo_features": len(words),
            "clause_word_and_redo_changing_over_cells": {k: f"{a}/{b}" for k, (a, b) in sorted(words.items())},
            "n_N_cells": len(n_cells), "n_N_without_twin": len(orphan), "n_N_changing": len(changing_n),
            "gate_pass": not flagged and not orphan and not changing_n and not missing}


def readout_separation_gate(rows: list[dict]) -> dict[str, Any]:
    """Where a readout's gold differs from its no-change value, it differs by at least 3x the tolerance."""

    counts: dict = {name: [0, 0] for name in ("final", "q_state", *p5c.QUERIES)}
    unchanged: dict = {name: [0, 0] for name in p5c.QUERIES}  # gold equals the stated value where the asked thing is not changed
    smallest: dict = {name: math.inf for name in counts}
    failures = []
    for r in rows:
        base = r["gold_trace"]["input"]["base"]
        table = [("q_state", r["q_state"]["gold_value"], base)]
        if r["cell_class"] != "control" or r.get("control_of"):
            # comparison questions ask for another quantity and are not changes of the target
            table.append(("final", r["gold_value"], None))
        for label in p5c.QUERIES:
            query = r[label]
            if query is None:
                continue
            table.append((label, query["gold_value"], query["base_value"]))
            same = math.isclose(query["gold_value"], query["base_value"], rel_tol=1e-12)
            if not query["asked_changed"]:
                unchanged[label][1] += 1
                unchanged[label][0] += same
            if query["asked_changed"] == same:
                failures.append({"cell_id": r["cell_id"], "readout": label, "gold": query["gold_value"],
                                 "reference": query["base_value"], "asked_changed": query["asked_changed"]})
        for label, gold, reference in table:
            if label == "final":
                neglect = r["foils"].get("neglect")
                if r["expected_effect"] != "changes" or neglect is None:
                    continue
                reference = neglect
            elif math.isclose(gold, reference, rel_tol=1e-12):
                continue
            change = abs(gold - reference) / abs(reference)
            counts[label][1] += 1
            counts[label][0] += change >= p5c.SEPARATION - 1e-9
            smallest[label] = min(smallest[label], change)
            if change < p5c.SEPARATION - 1e-9:
                failures.append({"cell_id": r["cell_id"], "readout": label, "gold": gold, "reference": reference})
    return {"minimum_relative_change": p5c.SEPARATION, "separated": {k: f"{a}/{b}" for k, (a, b) in counts.items()},
            "smallest_relative_change": {k: round(v, 4) for k, v in smallest.items() if math.isfinite(v)},
            "unchanged_question_gold_equals_stated_value": {k: f"{a}/{b}" for k, (a, b) in unchanged.items()},
            "n_failures": len(failures), "failures": failures[:30], "gate_pass": not failures}


def bound_gate(rows: list[dict], certificates: list[dict]) -> dict[str, Any]:
    """The declared-domain gate of the R input, plus a bound check of every changed quantity: every value (held-out
    included), direction and instance in the certificates, and every state gold of every cell."""

    report = chk.domain_gate(certificates)
    checks: dict = defaultdict(lambda: [0, 0])
    failures = []
    table = {}
    for c in certificates:
        sid, i = c["structure_id"], c["instance"]
        for b in c["bound_checks"]:
            checks[b["attribute"]][1] += 1
            checks[b["attribute"]][0] += b["ok"]
            table[(sid, i, b["attribute"])] = (b["lo"], b["hi"])
            if not b["ok"]:
                failures.append({"structure_id": sid, "instance": i, **b})
    cells: dict = defaultdict(lambda: [0, 0])
    for r in rows:
        sid, i = r["structure_id"], r["instance"]
        asked = [("R", r["q_state"]["gold_value"])]
        asked += [(a, r[label]["gold_value"]) for label, a in (("q_same", "same"), ("q_diff", "diff"), ("q_d2", "D2"))
                  if r[label] is not None]
        for attribute, value in asked:
            lo, hi = table[(sid, i, attribute)]
            # the R input's domain is closed (checked above); every other bound is open
            ok = (value >= lo if attribute == "R" else value > lo) and (hi is None or (value <= hi if attribute == "R" else value < hi))
            cells[attribute][1] += 1
            cells[attribute][0] += ok
            if not ok and len(failures) < 40:
                failures.append({"cell_id": r["cell_id"], "attribute": attribute, "value": value, "lo": lo, "hi": hi})
    bounds = {"%s i%d %s" % key: list(v) for key, v in sorted(table.items())}
    report.update(bound_checks={k: f"{a}/{b}" for k, (a, b) in sorted(checks.items())},
                  state_golds_of_cells_inside_bounds={k: f"{a}/{b}" for k, (a, b) in sorted(cells.items())},
                  bounds=bounds, n_bound_failures=len(failures), bound_failures=failures[:40],
                  gate_pass=bool(report["gate_pass"] and not failures))
    return report


def foil_report(rows: list[dict]) -> dict[str, Any]:
    """The frozen foil-separation gate, with the scene-misuse and D2-misuse foils counted separately."""

    report = chk.separation_gate(rows)
    report["scene_and_d2_misuse_foils_separated"] = {
        k: v for k, v in report["all_foils_separated_from_gold"].items() if " scene_" in k or " d2_" in k}
    cue = [r for r in rows if r["kind_family"] not in ("control", "C", "K") and not r["kind"].startswith("N_")]
    report["cue_cells_with_a_scene_misuse_foil"] = f"{sum(any(k.startswith('scene_') for k in r['foils']) for r in cue)}/{len(cue)}"
    return report


def alignment_gate(cells: dict, pairs: list[dict], toks: dict) -> dict[str, Any]:
    """Equal token counts of every twin pair on the templated input, and the differing tokens inside the declared slots."""

    report: dict = {}
    for name, tok in toks.items():
        mine = [p for p in pairs if not p["pair_type"].startswith(("E-", "C-"))
                and (p["pair_type"] != "T-N" or name in cells[p["b"]]["tokenizers_matched"])]
        texts = sorted({cells[p[side]][key] for p in mine for side in ("a", "b") for _l, key in p5c.READOUTS
                        if key in cells[p[side]]})
        cache: dict = {}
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
            for label, key in p5c.READOUTS:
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
                for cell, ids in ((a, x), (b, y)):
                    spans = [cell["token_spans"][name][label]["slots"][s] for s in pair["slots"]]
                    start = min(s[0] for s in spans)
                    # the space before a numeral is a token of its own: allow that one whitespace token
                    if i == start - 1 and not tok.tok.decode(ids[i: i + 1]).strip():
                        start -= 1
                        leading_space += 1
                    inside &= i >= start and len(ids) - j <= max(s[1] for s in spans)
                row["diff_inside_slots"] += inside
                if not (equal and inside) and len(unaligned) < 30:
                    unaligned.append({"pair_id": pair["pair_id"], "a": pair["a"], "b": pair["b"], "readout": label,
                                      "n_a": len(x), "n_b": len(y)})
        n_twins = {p["a"] for p in mine if p["pair_type"] == "T-N"}
        need = {p["a"] for p in pairs if p["pair_type"] == "T-N"}
        report[name] = {"by_pair_type": dict(by_type), "examples_unaligned": unaligned,
                        "prompt_sides_with_a_leading_space_token_before_the_slot": leading_space,
                        "cells_with_a_matched_N_twin": f"{len(n_twins)}/{len(need)}"}
        print(f"alignment: {name} done", flush=True)
    rng = random.Random(20261227)
    sample = rng.sample(sorted(cells), min(300, len(cells)))
    checks = {}
    for name, tok in toks.items():
        same_string = same_ids = formats_ok = formats_n = 0
        for cid in sample:
            r = cells[cid]
            text = tok.templated(r["prompt"])
            same_string += text == tok.wrap(r["prompt"])
            ids = tok.tok.apply_chat_template(
                [{"role": "system", "content": sp.SYSTEM_PROMPT}, {"role": "user", "content": r["prompt"]}],
                tokenize=True, add_generation_prompt=True, return_dict=False, **tok.kwargs)
            same_ids += list(ids) == tok.ids(text) and len(ids) == r["token_spans"][name]["final"]["n_tokens"]
            for label, key, unit in (("final", "prompt", r["gold_unit"]),
                                     ("q_state", "prompt_q_state", r["q_state"]["gold_unit"])):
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
    totals = {name: {k: sum(v[k] for v in m["by_pair_type"].values()) for k in ("n", "equal_length", "diff_inside_slots")}
              for name, m in report.items()}
    unmatched = [r["cell_id"] for r in cells.values() if r.get("n_matched") is False]
    passed = all(t["n"] == t["equal_length"] == t["diff_inside_slots"] for t in totals.values()) and all(
        len(set(m["cells_with_a_matched_N_twin"].split("/"))) == 1 for m in report.values()) and all(
        c["templated_string_equal"] == c["apply_chat_template_ids_equal"] == c["n_sampled_cells"]
        and c["format_token_counts_ok"] == c["format_token_counts_n"] for c in checks.values())
    return {"totals": totals, "by_model": report, "template_checks": checks,
            "n_N_cells_without_matched_phrase": len(unmatched), "unmatched_examples": unmatched[:20],
            "gate_pass": passed and not unmatched}


# --- pools, reports -------------------------------------------------------------------------------------------------------------

def pool_gate(toks: dict) -> dict[str, Any]:
    """Every generic wording slot has at least eight usable wordings in each pool half, for every structure."""

    s301 = g4.load_script("s301_linter")

    def clean(text: str) -> bool:
        return not (s301.text_problems(text) or g4.grammar_problems(text) or wording_problems(text))

    def equal(texts: list[str]) -> bool:
        return len({sp.counts(toks, t) for t in texts}) == 1

    report: dict[str, Any] = {}
    errors: list[str] = []
    for pool in ("FIRST_USE", "CHECK_LATER"):
        leads = [x for i in range(len(ss.LEAD_PREFIXES[pool])) for x in p5c.lead_pair(pool, i)]
        entry: dict[str, Any] = {
            "leads": sum(clean(f"{lead}, the value was noted.") for lead in leads) // 2,
            "clause_sets": sum(all(clean(f"Then it was changed, {text}.") and len(text.split()) <= MAX_CLAUSE_WORDS
                                   and sorted(WORD.findall(quad["persist"])) == sorted(WORD.findall(quad["undo"]))
                                   and sorted(WORD.findall(quad["redo"])) == sorted(WORD.findall(quad["redo_undone"]))
                                   for text in quad.values()) for quad in p5c.clause_sets(toks, pool)),
            "destination": {}, "body": {}, "mover": {}}
        for sid, sd in p5c.active().specs.items():
            if sd.object_names:  # the names form: "{name}'s {noun}" and its variants, in the text of each instance
                variants = [p5c.spec_of(sid, i) for i in p5c.INSTANCES]
                ref_groups = [[[pattern.format(n=n, name=name) for n, name in zip(v.object_nouns, v.object_names, strict=True)]
                               for pattern in ss.NAME_DEST_PATTERNS[pool]] for v in variants]
            else:
                variants = [sd]
                refs = [[pattern.format(n=n, p=p, l=place) for n, p, place in p5c.active().pool_components[sid]]
                        for pattern in ss.DEST_PATTERNS[pool]]
                ref_groups = [[[x.replace("that large spheres", "those large spheres") for x in group] for group in refs]]
            entry["destination"][sid] = min(sum(equal([f", {x} had" for x in r]) and all(clean(f"Then {x} was moved.")
                                                                                         for x in r) for r in refs)
                                            for refs in ref_groups)
            usable = 0
            for template in ss.BODY_TEMPLATES[pool]:
                lists = [sd.attr_of if "{of}" in template else sd.attr_noun]
                if sd.d2 is not None:
                    lists.append(sd.d2.attr_of if "{of}" in template else sd.d2.attr_noun)
                groups = sp.matched_groups(toks, *lists)
                attrs = groups[0] if groups else tuple(x[0] for x in lists)
                fits = bool(groups)
                for variant in variants:
                    triple, texts = variant.dests[0][0], []
                    for dest, attr in ((triple[0], attrs[0]), (triple[0], attrs[-1]), (triple[1], attrs[0]),
                                       (triple[2], attrs[0])):
                        parts = sp.body_parts(template, sd.signs[0], sd.plural, dest, attr,
                                              sp.quantity_parts("4.5", "cm", None))
                        texts.append("During today's session, " + sp.build_sentence(parts)[0] + ".")
                    fits = fits and all(map(clean, texts)) and equal(texts)
                usable += fits
            entry["body"][sid] = usable
            if sd.mover:
                verb, prep, part = p5c.active().mover_verbs[sid]
                entry["mover"][sid] = sum(
                    clean(text) and not re.search(MOVER_BANNED, text.lower()) for text in
                    ("During today's session, " + t.format(part=part.format(q="4.5 cm"), verb=verb, prep=prep,
                                                           dest="the thing", was="was") + "."
                     for t in ss.MOVER_TEMPLATES[pool]))
        report[pool] = entry
        for slot, value in entry.items():
            low = {k: v for k, v in value.items() if v < 8} if isinstance(value, dict) else ({} if value >= 8 else value)
            if low:
                errors.append(f"{pool} {slot}: {low}")
    return {"minimum_per_half": 8, "pools": report, "n_errors": len(errors), "errors": errors, "gate_pass": not errors}


# --- amendment A8: the tier-M surface test --------------------------------------------------------------------------------------

SHORTCUT_MAX = 0.60  # gate A8.1
ORACLE_MARGIN = 0.03  # gate A8.2


def _surface_cells(rows: list[dict]) -> list[dict]:
    """The cells of both A8 gates: factorial cells, cue after the context, value indices 0, 2 and 4."""

    return [r for r in rows if is_factorial(r) and r["position"] == "after" and r["value_index"] in (0, 2, 4)]


def _slot_text(r: dict, slots: tuple[str, ...]) -> str:
    return " ".join(r["sentence"][slice(*r["slot_spans"][s])] for s in slots if s in r["slot_spans"])


def _without(r: dict, slots: tuple[str, ...]) -> str:
    text = r["sentence"]
    for a, b in sorted((r["slot_spans"][s] for s in slots if s in r["slot_spans"]), reverse=True):
        text = text[:a] + text[b:]
    return text


def _grouped(name: str, cells: list[dict], texts: list[str]) -> dict[str, Any]:
    """TF-IDF of 1-2-grams, logistic regression, folds grouped by structure (the s302 machinery; characters are reported)."""

    s302 = g4.load_script("s302_surface_gate")
    return s302.evaluate(name, texts, [int(r["expected_effect"] == "changes") for r in cells],
                         [r["structure_id"] for r in cells], target_applies=False)


_TOKEN = re.compile(r"(?u)\b\w\w+\b")  # the TfidfVectorizer default token pattern
FLIP_LEAN = 0.02  # a word leans to a role in a structure when its changes-share differs from the structure's by more


def role_flipping_words(cells: list[dict], texts: list[str]) -> dict[str, dict[str, float]]:
    """Words that lean to "changes" in one structure and to "stays" in another (A12 addendum 14; s342's definition)."""

    lean: dict = defaultdict(dict)
    for sid in sorted({r["structure_id"] for r in cells}):
        idx = [i for i, r in enumerate(cells) if r["structure_id"] == sid]
        y = [int(cells[i]["expected_effect"] == "changes") for i in idx]
        base = sum(y) / len(y)
        holders: dict = defaultdict(list)
        for i, v in zip(idx, y, strict=True):
            for w in set(_TOKEN.findall(texts[i].lower())):
                holders[w].append(v)
        for w, v in holders.items():
            if abs(sum(v) / len(v) - base) > FLIP_LEAN:
                lean[w][sid] = round(sum(v) / len(v) - base, 3)
    return {w: d for w, d in sorted(lean.items()) if min(d.values()) < 0 < max(d.values())}


def _attribute_words() -> set[str]:
    """Every word inside the R and D2 attribute names of the active batch (the words rule 18 (a) puts in both roles)."""

    words: set[str] = set()
    for sd in p5c.active().specs.values():
        for names in (sd.attr_noun, sd.attr_of, *((sd.d2.attr_noun, sd.d2.attr_of) if sd.d2 is not None else ())):
            for name in names:
                words |= set(_TOKEN.findall(name.lower()))
    return words


def shortcut_gate(rows: list[dict], below_chance_branch: bool = True) -> dict[str, Any]:
    """Gate A8.1, no shortcut in the object and change words: with the timing words removed, the grouped AUROC of changes
    against stays is at most 0.60 and its 95% bootstrap CI includes 0.5. Read two ways, both gated: the change and destination
    slots alone, and the whole sentence without its lead and state clause (which keeps the verbs and moved-part names).

    Below-chance branch (A12 addendum 14, batch level only): a reading whose AUROC is at most 0.60 but whose CI lies wholly
    below 0.5 is read again with the role-flipping words removed. It passes if every such word is an attribute-name word
    (the words rule 18 (a) puts in both roles) and the ablated AUROC is at most 0.60 with a CI that includes 0.5. A CI wholly
    above 0.5 still fails. The pooled checks (s336, binding at release) call this with the branch off."""

    cells = _surface_cells(rows)
    texts = {"change and destination": [_slot_text(r, ("change", "dest")) for r in cells],
             "sentence without lead and state clause": [_without(r, ("lead", "clause")) for r in cells]}
    results = {name: _grouped(name, cells, t) for name, t in texts.items()}

    def within(w: dict) -> bool:
        return bool(w["auroc_pooled"] <= SHORTCUT_MAX and w["ci95"][0] <= 0.5 <= w["ci95"][1])

    ok = {name: within(e["words"]) for name, e in results.items()}
    out: dict[str, Any] = {"n_cells": len(cells), "maximum_auroc": SHORTCUT_MAX, "ci_must_include": 0.5,
                           "results": results, "passed_by_text": ok}
    below = {name for name, e in results.items() if not ok[name] and e["words"]["auroc_pooled"] <= SHORTCUT_MAX
             and e["words"]["ci95"][1] < 0.5}
    if below_chance_branch and below:
        attribute_words = _attribute_words()
        branch = {}
        for name in sorted(below):
            flips = role_flipping_words(cells, texts[name])
            ablated = [" ".join(w for w in _TOKEN.findall(t.lower()) if w not in flips) for t in texts[name]]
            words = _grouped(name + " (role-flipping words removed)", cells, ablated)["words"]
            outside = sorted(set(flips) - attribute_words)
            branch[name] = {"role_flipping_words": flips, "not_attribute_words": outside, "ablated_words": words,
                            "pass": bool(flips) and not outside and within(words)}
            ok[name] = branch[name]["pass"]
        out["below_chance_branch"] = branch
        out["passed_by_text"] = ok
    out["gate_pass"] = all(ok.values())
    return out


def state_oracle(cells: list[dict]) -> float:
    """AUROC of a scorer that knows only the timing state: the empirical P(changes | state) over the same cells."""

    y = [int(r["expected_effect"] == "changes") for r in cells]
    state = [p5c.KIND_INFO[r["kind"]][1] for r in cells]
    share = {s: sum(v for v, t in zip(y, state, strict=True) if t == s) / state.count(s) for s in set(state)}
    return float(roc_auc_score(y, [share[s] for s in state]))


def state_oracle_gate(rows: list[dict]) -> dict[str, Any]:
    """Gate A8.2, no signal beyond the order of events: the grouped AUROC of the whole changed sentence is at most the state
    oracle plus 0.03. Gated on the declared slots (the "all factorial cells" comparison) and on the raw sentence."""

    cells = _surface_cells(rows)
    oracle = state_oracle(cells)
    texts = {"all factorial cells: change, destination and state clause":
             [_slot_text(r, ("change", "dest", "clause")) for r in cells],
             "raw sentence": [r["sentence"] for r in cells]}
    results = {name: _grouped(name, cells, t) for name, t in texts.items()}
    limit = oracle + ORACLE_MARGIN
    ok = {name: bool(e["words"]["auroc_pooled"] <= limit) for name, e in results.items()}
    return {"n_cells": len(cells), "state_oracle_auroc": round(oracle, 4), "maximum_auroc": round(limit, 4),
            "results": results, "passed_by_text": ok, "gate_pass": all(ok.values())}


def lexical_baseline(rows: list[dict]) -> dict[str, Any]:
    """Grouped classifier on the words of the declared meaning-bearing slots only (tier M)."""

    s302 = g4.load_script("s302_surface_gate")
    base = [r for r in rows if is_factorial(r) and r["position"] == "after" and r["value_index"] in (0, 2, 4)]
    subsets = {
        "all factorial cells: change, destination and state clause": (lambda r: True, ("change", "dest", "clause")),
        "T-obj cells: destination": (lambda r: r["kind"] in ("R", "R_past", "D0", "D0_past"), ("dest",)),
        "T-undo/T-redo cells: state clause": (lambda r: r["kind"] in p5c.TARGET_KINDS, ("clause",)),
        "T-attr cells: change slot": (lambda r: r["kind"] in ("R", "R_past", "D2", "D2_past"), ("change",)),
        "T-scene cells: destination": (lambda r: r["kind"] in p5c.MOVER_KINDS, ("dest",)),
    }
    out = {}
    for name, (keep, slots) in subsets.items():
        sub = [r for r in base if keep(r)]
        texts = [" ".join(r["sentence"][slice(*r["slot_spans"][s])] for s in slots if s in r["slot_spans"]) for r in sub]
        out[name] = s302.evaluate(name, texts, [int(r["expected_effect"] == "changes") for r in sub],
                                  [r["structure_id"] for r in sub], target_applies=False)
    return out


def tier_e_classifier(rows: list[dict]) -> dict[str, Any]:
    """The masked and raw classifier of the compact tier E: reported, never gated (decision of 2026-12-27)."""

    s302 = g4.load_script("s302_surface_gate")
    tier_e = [{**r, "mask_spans": [[a, b, "OBJ" if x == "ATTR" else x] for a, b, x in r["mask_spans"]],
               "mask_spans_prompt": [[a, b, "OBJ" if x == "ATTR" else x] for a, b, x in r["mask_spans_prompt"]]}
              for r in rows if r["tier"] == "E"]

    def kinds(*names: str) -> list[dict]:
        return [r for r in tier_e if r["kind"] in names]

    plan = [("pooled", tier_e, False), ("whole prompt", tier_e, True), ("R vs D0 same kind", kinds("R", "D0"), False),
            ("R vs D2", kinds("R", "D2"), False), ("R_past vs D1_undone", kinds("R_past", "D1_undone"), False),
            ("pooled without N", [r for r in tier_e if not r["kind"].startswith("N_")], False)]
    out = {}
    for name, sub, whole in plan:
        y = [int(r["expected_effect"] == "changes") for r in sub]
        entry: dict[str, Any] = {"n": len(sub), "n_changes": sum(y)}
        for key, mode in (("masked", "gate"), ("raw", "raw")):
            texts = [(s302.prompt_text if whole else s302.sentence_text)(r, mode) for r in sub]
            entry[key] = s302.evaluate(name, texts, y, [r["structure_id"] for r in sub], whole, target_applies=False)
        out[name] = entry
    return {"reported_not_gated": True, "n_tier_e": len(tier_e), "results": out,
            "note": "about six sentences per structure: the classifier has very little data and its intervals are wide"}


def lure_table(rows: list[dict], certificates: list[dict]) -> dict[str, Any]:
    """D2 per structure: sentences of both realizations, base value, unit, why disconnected and the lure covariates."""

    out: dict[str, Any] = {}
    for sid, sd in p5c.active().specs.items():
        if sd.d2 is None:
            out[sid] = {"feasible": False, "reason": sd.d2_infeasible}
            continue
        entry: dict[str, Any] = {"feasible": True, "unit": sd.d2.unit, "base_values": list(sd.d2.base),
                                 "why_disconnected": sd.d2.physics, "question": sd.d2.question, "realizations": {}}
        for r in rows:
            if (r["structure_id"] == sid and r["instance"] == 0 and r["kind"] == "D2" and r["tier"] == "M"
                    and r["cell_class"] == "primary" and r["position"] == "after" and r["value_index"] == 2
                    and r["sign"] == sd.signs[0]):
                entry["realizations"][r["realization_id"]] = {"sentence": r["sentence"], **r["lure"]}
        out[sid] = entry
    return out


def structure_report(certificates: list[dict], dropped: list[dict]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for c in certificates:
        sid = c["structure_id"]
        sd = p5c.active().specs[sid]
        entry = out.setdefault(sid, {"signs": c["signs"], "sign_note": c["sign_note"], "cue_unit": c["cue_unit"],
                                     "isolation_statements": c["isolation_statements"], "mover_events": sd.mover is not None,
                                     "feasibility": c["feasibility"], "base_notes": c["base_notes"], "instances": {}})
        golds = [v["gold"] for v in c["values"]]
        entry["instances"][c["instance"]] = {
            "certified": c["passed"], "base_gold": c["base_gold"], "values": sorted({v["value"] for v in c["values"]}),
            "study_spread": c["value_notes"]["spread_study"], "gold_range": [min(golds), max(golds)],
            "dropped_controls": [d["control"] for d in dropped if d["structure_id"] == sid and d["instance"] == c["instance"]]}
        if c["domain"]["widened"] and sid == "S606":
            radii = [x["ring_radius_mm"] for x in c["domain"]["regime"]["checks"]]
            entry["instances"][c["instance"]]["ring_radius_mm_range"] = [round(min(radii), 2), round(max(radii), 2)]
    return out


def v1_report(certificates: list[dict]) -> dict[str, Any]:
    return {"%s i%d" % (c["structure_id"], c["instance"]): c["v1_comparison"] for c in certificates}


def values_report(rows: list[dict], certificates: list[dict], models: list[str]) -> dict[str, Any]:
    out = chk.values_report(rows, certificates, models)
    study = [r for r in rows if r["tier"] == "M" and r["kind"] == "R" and r["cell_class"] == "primary"
             and r["position"] == "after" and r["realization_id"] == "r0"]
    out["compare_ratio_gold"] = sorted({(r["structure_id"], r["instance"], round(r["gold_value"], 3))
                                        for r in rows if r["kind"] == "compare_ratio"})
    ratio = p5c.active().k_ratio_key
    out["k_values_" + ratio.removeprefix("value_")] = sorted({(r["instance"], r["value"], r["regime_checks"][ratio],
                                                  r["regime_checks"]["predicate_holds"])
                                                 for r in rows if r["kind"] == "K" and r["value"] is not None
                                                 and r["cell_class"] == "primary"})
    out["n_study_R_cells"] = len(study)
    return out


# --- amendment A12: slot, count, posture, margin, D2-owner and validity gates ----------------------------------------------------

SLOT_MARGIN = 0.01  # G-slot
COUNT_MARGIN = 0.03  # G-count
PARTICIPLES = frozenset(w for words in ss.POSTURE_WORDS.values() for w in words)


def _dest_text(r: dict) -> str:
    return r["sentence"][slice(*r["slot_spans"]["dest"])].lower()


def _plain_dest(text: str) -> str:
    return " ".join(w for w in text.split() if w not in PARTICIPLES)


def slot_features(r: dict) -> dict[str, str]:
    """The categorical slot features of one factorial cell (G-slot)."""

    dest = _dest_text(r)
    preps = re.findall(r"\b(on|in|by|of|at|under|inside)\b", dest)
    return {"preposition": preps[-1] if preps else "none", "place_noun": dest.split()[-1],
            "participle": next((w for w in dest.split() if w in PARTICIPLES), "none"), "body_frame": r["body_form"],
            "lead": r["sentence"][slice(*r["slot_spans"]["lead"])], "scene_order": r["scene_order"]}


def _rates(keys: list, y: list[int]) -> dict:
    total: Counter = Counter(keys)
    pos: Counter = Counter()
    for k, v in zip(keys, y, strict=True):
        pos[k] += v
    return {k: pos[k] / total[k] for k in total}


def slot_gate(rows: list[dict]) -> dict[str, Any]:
    """G-slot: for each categorical slot feature alone, the timing oracle plus that feature has an AUROC at most the
    oracle's plus 0.01. Read two ways, both gated: grouped by structure (each structure predicted from the others), and pooled
    over all structures with the values that occur in one structure only put together (no classifier can carry such a value
    from one structure to another); the second is exact where the first can be optimistic under exact balance."""

    cells = [r for r in rows if is_factorial(r)]
    y = [int(r["expected_effect"] == "changes") for r in cells]
    state = [p5c.KIND_INFO[r["kind"]][1] for r in cells]
    group = [r["structure_id"] for r in cells]
    features = [slot_features(r) for r in cells]
    oracle = float(roc_auc_score(y, [_rates(state, y)[s] for s in state]))
    out: dict[str, Any] = {}
    for name in features[0]:
        value = [f[name] for f in features]
        owners: dict = defaultdict(set)
        for v, g in zip(value, group, strict=True):
            owners[v].add(g)
        pooled_value = [v if len(owners[v]) > 1 else "(one structure only)" for v in value]
        keys = list(zip(state, pooled_value, strict=True))
        table = _rates(keys, y)
        pooled = float(roc_auc_score(y, [table[k] for k in keys]))
        predicted = [0.0] * len(cells)
        for held in sorted(set(group)):
            train = [i for i, g in enumerate(group) if g != held]
            by_state = _rates([state[i] for i in train], [y[i] for i in train])
            by_value = _rates([(state[i], value[i]) for i in train], [y[i] for i in train])
            for i, g in enumerate(group):
                if g == held:
                    predicted[i] = by_value.get((state[i], value[i]), by_state.get(state[i], 0.5))
        grouped = float(roc_auc_score(y, predicted))
        out[name] = {"n_values": len(owners), "n_values_in_several_structures": sum(len(v) > 1 for v in owners.values()),
                     "auroc_grouped": round(grouped, 4), "auroc_pooled": round(pooled, 4),
                     "pass": max(grouped, pooled) <= oracle + SLOT_MARGIN}
    # how often each preposition and place noun names a target and a scene object
    roles: dict = {"preposition": defaultdict(Counter), "place_noun": defaultdict(Counter)}
    for r, f in zip(cells, features, strict=True):
        obj = p5c.KIND_INFO[r["kind"]][0]
        if obj in ("R", "D0"):
            for name in roles:
                roles[name][f[name]]["target" if obj == "R" else "scene"] += 1
    return {"n_cells": len(cells), "oracle_auroc": round(oracle, 4), "maximum_auroc": round(oracle + SLOT_MARGIN, 4),
            "features": out, "cells_by_role": {k: {w: dict(c) for w, c in sorted(v.items())} for k, v in roles.items()},
            "gate_pass": all(x["pass"] for x in out.values())}


def count_nouns(sd: Any) -> tuple[str, str]:
    return sd.count_noun or sd.attr_noun[0], (sd.d2.count_noun or sd.d2.attr_noun[0]) if sd.d2 is not None else ""


def count_gate(rows: list[dict], certificates: list[dict]) -> dict[str, Any]:
    """G-count: the rule timing x most-mentioned attribute scores at most the timing oracle plus 0.03, and each structure
    names the D2 attribute as often as the R attribute. The object part of the rule is reported, not gated."""

    bases, counts, refs = {}, {}, {}
    for c in certificates:
        sid, i = c["structure_id"], c["instance"]
        sd = p5c.spec_of(sid, i)
        base = " ".join(s for part in c["base_sentences"].values() for s in ([part] if isinstance(part, str) else part)).lower()
        bases[(sid, i)] = base
        refs[(sid, i)] = sd.dests[0][0]
        if sd.d2 is not None:
            counts[(sid, i)] = tuple(base.count(noun.lower()) for noun in count_nouns(sd))
    y, active, attr, obj, both = [], [], [], [], []
    for r in rows:
        key = (r["structure_id"], r["instance"])
        kind = r.get("kind", "")
        if r["tier"] != "M" or kind.startswith("N_") or key not in counts or r["kind_family"] in ("C", "K", "control"):
            continue
        if "dest" not in r["slot_spans"]:
            continue
        d2 = r["kind_family"].startswith("D2")
        on = int(p5c.state_of(r.get("control_of") or kind) in ("persist", "redo"))
        most_attr = int(counts[key][int(d2)] == max(counts[key]))
        dest = _plain_dest(_dest_text(r))
        base = bases[key]
        most_obj = int(base.count(dest) == max(base.count(x.lower()) for x in refs[key]))
        y.append(int(r["expected_effect"] == "changes"))
        active.append(on)
        attr.append(on * most_attr)
        obj.append(on * most_obj)
        both.append(on * most_attr * most_obj)
    if not y:  # no structure here has a D2 value: nothing to count
        return {"n_cells": 0, "structures_with_unequal_mentions": [], "gate_pass": True}
    oracle = float(roc_auc_score(y, active))
    scores = {name: float(roc_auc_score(y, x)) for name, x in (("attribute", attr), ("object", obj), ("object_and_attribute", both))}
    unequal = sorted({sid for (sid, _i), (a, b) in counts.items() if a != b})
    return {"n_cells": len(y), "oracle_auroc": round(oracle, 4), "maximum_auroc": round(oracle + COUNT_MARGIN, 4),
            "auroc": {k: round(v, 4) for k, v in scores.items()},
            "accuracy_of_the_full_rule": round(sum(a == b for a, b in zip(both, y, strict=True)) / len(y), 4),
            "mentions_R_and_D2": {f"{sid} i{i}": list(v) for (sid, i), v in sorted(counts.items())},
            "counted_as": {sid: list(count_nouns(p5c.active().specs[sid])) for sid, _i in sorted(counts)},
            "structures_with_unequal_mentions": unequal,
            "gate_pass": scores["attribute"] <= oracle + COUNT_MARGIN and not unequal}


def posture_problems(sid: str, base: str, instance: int = 0) -> list[str]:
    """The declared posture of each object against the words of the base text that are said to support it."""

    sd = p5c.spec_of(sid, instance)
    out = []
    if len(sd.posture) != 3:
        return [f"{sid}: no posture for the three objects"]
    for name, (posture, evidence) in zip(("target", "same", "diff"), sd.posture, strict=True):
        if posture not in ss.POSTURE_WORDS:
            out.append(f"{sid} {name}: unknown posture {posture!r}")
        elif evidence and evidence not in base:
            out.append(f"{sid} {name}: {evidence!r} is not in the base text")
        else:
            admitted = [v for pattern, v in ss.POSTURE_EVIDENCE.items() if re.search(pattern, evidence)]
            if any(posture not in v for v in admitted) and posture != "located":
                out.append(f"{sid} {name}: {posture!r} does not fit {evidence!r}")
            if not admitted and posture not in ss.UNSTATED_POSTURE:
                out.append(f"{sid} {name}: {posture!r} is not stated by {evidence!r}")
    return out


def posture_gate(rows: list[dict], certificates: list[dict]) -> dict[str, Any]:
    """G-posture: every participle of a destination is one of the declared posture of that object, and the declared posture
    fits the verb of the object's sentence."""

    errors: list[str] = []
    refs: dict = {}
    for c in certificates:
        sid = c["structure_id"]
        base = " ".join(s for part in c["base_sentences"].values() for s in ([part] if isinstance(part, str) else part))
        errors += posture_problems(sid, base, c["instance"])
        for real in c["realizations"]:
            for at, key in enumerate(("target", "same", "diff")):
                refs.setdefault(sid, {})[_plain_dest(real[key].lower())] = at
    n, used = 0, Counter()
    for r in rows:
        if "dest" not in r["slot_spans"]:
            continue
        sid, dest = r["structure_id"], _dest_text(r)
        words = [w for w in dest.split() if w in PARTICIPLES]
        if not words:
            continue
        n += 1
        used.update(words)
        at = refs[sid].get(_plain_dest(dest))
        sd = p5c.spec_of(sid, r["instance"])
        if at is None or len(sd.posture) != 3 or any(w not in ss.POSTURE_WORDS[sd.posture[at][0]] for w in words):
            errors.append(f"{r['cell_id']}: {dest!r} does not carry the participle of its posture")
    return {"n_cells_with_a_participle": n, "participles": dict(sorted(used.items())), "n_errors": len(errors),
            "errors": errors[:30], "gate_pass": not errors}


def margin_gate(rows: list[dict]) -> dict[str, Any]:
    """G-margin: every K and K_out value is at least 20 % from its threshold, on the right side of the condition."""

    key = p5c.active().k_ratio_key
    picked = [r for r in rows if r["kind"] in ("K", p5c.K_OUT_KIND) and r["value"] is not None
              and r["cell_class"] == "primary"]
    # A12 addendum 14: the side of the boundary on which a structure's K predicate holds. "Above" (K ratio > 1) is every
    # structure up to batch 6 and is read exactly as before. "Below" is a predicate such as q < r (S422): a structure
    # whose K values all have ratio < 1. K must then be at least 20 % below the boundary and K_out at least 20 % above it.
    k_sids = {r["structure_id"] for r in picked if r["kind"] == "K"}
    below = {sid for sid in k_sids
             if all(r["regime_checks"][key] < 1 for r in picked if r["structure_id"] == sid and r["kind"] == "K")}
    seen: dict = {}
    failures = []
    for r in picked:
        ratio, holds = r["regime_checks"][key], r["regime_checks"]["predicate_holds"]
        far_above, far_below = ratio >= 1 + p5c.K_MARGIN - 1e-9, ratio <= 1 - p5c.K_MARGIN + 1e-9
        k_side, out_side = (far_below, far_above) if r["structure_id"] in below else (far_above, far_below)
        ok = (holds and k_side) if r["kind"] == "K" else (not holds and out_side)
        seen[(r["structure_id"], r["instance"], r["kind"], r["value"])] = ratio
        if not ok:
            failures.append({"cell_id": r["cell_id"], "ratio": ratio, "predicate_holds": holds})
    nearest = {}
    for (sid, _i, kind, _v), ratio in seen.items():
        entry = nearest.setdefault(f"{sid} {kind}", ratio)
        nearest[f"{sid} {kind}"] = min(entry, ratio) if (kind == "K") != (sid in below) else max(entry, ratio)
    out = {"margin": p5c.K_MARGIN, "n_values": len(seen), "nearest_value_over_threshold": dict(sorted(nearest.items())),
           "n_failures": len(failures), "failures": failures[:20], "gate_pass": not failures}
    if below:
        out["k_holds_below_boundary"] = sorted(below)
    return out


def d2_object_gate(certificates: list[dict]) -> dict[str, Any]:
    """G-d2-same-object: the D2 event is stated at the target (the same place as the R event), and the D2 question asks
    about it."""

    errors, n = [], 0
    for c in certificates:
        sd = p5c.spec_of(c["structure_id"], c["instance"])
        if sd.d2 is None:
            continue
        n += 1
        # the target's own name, without its place: "long pipe" of "the long pipe on the rack"
        names = {re.split(r" (?:on|in|by|at|under) ", _plain_dest(real["target"].lower()))[0].removeprefix("the ")
                 for real in c["realizations"]}
        # "the large spheres of the pendulum": the pendulum is the system whose end stops D2 moves
        names |= {m.group(1) for real in c["realizations"] if (m := re.search(r" of the (\w+)$", real["target"]))}
        for real in c["realizations"]:
            if real["d2_dest"].split()[-1] != real["target"].split()[-1]:
                errors.append(f"{c['structure_id']}: D2 is changed at {real['d2_dest']!r}, the target is {real['target']!r}")
        if not any(re.search(rf"\b{re.escape(x)}\b", sd.d2.question.lower()) for x in names):
            errors.append(f"{c['structure_id']}: the D2 question does not name the target: {sd.d2.question!r}")
    return {"n_certificates_with_d2": n, "n_errors": len(errors), "errors": errors[:20], "gate_pass": not errors}


def validity_gate(certificates: list[dict]) -> dict[str, Any]:
    """Each structure's own physical-validity predicate at every value index, direction and cell state."""

    failed = [{"structure_id": c["structure_id"], "instance": c["instance"], "failures": c["validity"]["failures"]}
              for c in certificates if not c["validity"]["ok"]]
    return {"n_certificates": len(certificates), "n_states_checked": sum(c["validity"]["n_checked"] for c in certificates),
            "failed": failed[:20], "gate_pass": not failed}


def k_out_report(rows: list[dict], certificates: list[dict]) -> dict[str, Any]:
    cells = Counter(r["structure_id"] for r in rows if r["kind"] == p5c.K_OUT_KIND)
    out = {}
    for c in certificates:
        entry = out.setdefault(c["structure_id"], {"feasible": c["k_out"]["feasible"], "reason": c["k_out"]["reason"],
                                                   "n_cells": cells[c["structure_id"]], "instances": {}})
        if c["k_out"]["feasible"]:
            entry["instances"][str(c["instance"])] = [(v["value"], v["gold"]) for v in c["k_out"]["values"]]
    passed = all(c["k_out"]["passed"] for c in certificates if c["k_out"]["feasible"])
    return {"structures": out, "n_structures_with_k_out": sum(v["feasible"] for v in out.values()),
            "n_cells": sum(cells.values()), "gate_pass": passed}


__all__ = ["rv"]
