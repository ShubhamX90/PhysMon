"""Linter for the m500_v2 text layer: one rule set for every structure.

Checks: banned flag words in all cue, control and scene text; the question gate (the question must not name the cued input
quantity); the frame pool matches the structure's role; frame and cell balance; the tolerance contract and the 3x separation of
every R-type cell; positive comparison golds; position and instruction balance. Exit status 1 when any rule fails.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from physmon.benchmark.v2 import rolevalue as rv  # noqa: E402
from physmon.benchmark.v2 import rolevalue_v2 as r2  # noqa: E402
from physmon.benchmark.v3 import assemble as asm  # noqa: E402
from physmon.benchmark.v3 import build as bd  # noqa: E402
from physmon.benchmark.v3 import cuespec as cs  # noqa: E402
from physmon.benchmark.v3 import frames as fr  # noqa: E402
from physmon.benchmark.v3 import pilot_specs as ps  # noqa: E402
from physmon.benchmark.v3 import scoring as sc  # noqa: E402

VERB_STATS: dict = {}
DEFAULT_CELLS = Path("/scratch/pabitra/physmon/m500_v2/pilot_3c/cells.jsonl")
FLAG_PATTERNS = (
    r"\bunrelated\b", r"\bseparate\b", r"\bhas nothing to do\b", r"\bnothing to do\b", r"\bdoes not affect\b",
    r"\bdoesn't affect\b", r"\birrelevant\b", r"\bplays? no part\b", r"\bno part\b", r"\bbut\b", r"\bregardless\b",
    r"\bno bearing\b", r"\bnot relevant\b", r"\bnot needed\b", r"\bnot used\b", r"\bunaffected\b", r"\btoo\b",
    r"\bso that\b", r"\bwill pull\b", r"\bto balance\b",
)
QUESTION_BANNED = ("counting", "as it stands", "including", "whole", "every", "all the", "added", "further", "extra",
                   "as it is", "so far")
MAX_INSTRUCTION_WORD_SPREAD = 3
SEP_MIN = sc.MIN_SEPARATION


def text_problems(text: str) -> list[str]:
    lowered = text.lower()
    out = [f"flag pattern {p}" for p in FLAG_PATTERNS if re.search(p, lowered)]
    out += [f"marker word {w!r}" for w in r2.marker_hits(text)]
    out += [f"consequence term {w!r}" for w in r2.consequence_hits(text)]
    return out


def lint_specs(errors: list[str]) -> None:
    for sid, spec in ps.SPECS.items():
        for p in cs.validate_spec(spec):
            errors.append(f"{sid}: spec: {p}")
        texts = {"scene intro": spec.scene.intro, "anchor": spec.anchor}
        for i, pp in enumerate(spec.r.pp):
            texts[f"R pp{i}"] = pp
        for i, pp in enumerate(spec.scene.pp):
            texts[f"scene pp{i}"] = pp
        if spec.scene.relevant:
            for i, pp in enumerate(spec.scene.relevant.pp):
                texts[f"scene relevant pp{i}"] = pp
        texts["distractor"] = f"{spec.distractor.np} {spec.distractor.pp}"
        texts["incompat"] = f"{spec.distractor.incompat_np} {spec.distractor.incompat_pp}"
        for purpose in spec.purposes:
            texts[f"purpose {purpose}"] = purpose
        for where, text in texts.items():
            errors += [f"{sid}: {where}: {p}" for p in text_problems(text)]
        for where, pp in texts.items():
            if where.startswith("scene pp") and r2.reversal_hits(pp):
                errors.append(f"{sid}: {where}: reversal pattern {r2.reversal_hits(pp)}")
        q = spec.question.lower()
        for term in spec.cued_terms:
            if term.lower() in q:
                errors.append(f"{sid}: question names cued term {term!r}")
        for term in QUESTION_BANNED:
            if re.search(rf"\b{re.escape(term)}\b", q):
                errors.append(f"{sid}: question contains banned phrase {term!r}")
        if re.search(rf"\b{re.escape(spec.r.noun.lower())}\b", q):
            errors.append(f"{sid}: question names the R quantity {spec.r.noun!r}")
        for cue_unit in (spec.r.unit,):
            if re.search(rf"\b{re.escape(cue_unit)}\b", spec.question):
                errors.append(f"{sid}: question carries the cued unit {cue_unit!r}")


def mask_problems(r: dict, where: str, spec: cs.CueSpec) -> list[str]:
    out = []
    spans = [tuple(x) for x in r["mask_spans"]]
    labels = Counter(label for _a, _b, label in spans)
    if labels["CHANGE"] != 1 or labels["NUM"] != 1 or labels["OBJ"] < 1 or labels["STATE"] != (r["tense"] == "past"):
        return [f"{where}: unexpected span labels {dict(labels)}"]
    out = []
    top = sorted(x for x in spans if x[2] not in ("NUM", "CHANGE"))
    if any(top[i][1] > top[i + 1][0] for i in range(len(top) - 1)):
        out.append(f"{where}: spans overlap")
    change = next(x for x in spans if x[2] == "CHANGE")
    num = next(x for x in spans if x[2] == "NUM")
    if not (change[0] <= num[0] and num[1] <= change[1]):
        out.append(f"{where}: NUM span is not inside the CHANGE span")
    sentence = r["sentence"]
    for (a, b, label), (pa, pb, plabel) in zip(sorted(spans), sorted(tuple(x) for x in r["mask_spans_prompt"]), strict=True):
        if label != plabel or r["prompt"][pa:pb] != sentence[a:b]:
            out.append(f"{where}: prompt span does not cover the same text")
    for mode in ("gate", "full"):
        if re.search(r"\d", fr.mask_text(sentence, spans, mode)):
            out.append(f"{where}: a numeral survives the {mode} mask")
    for a, b, label in spans:
        if label == "NUM" and not re.search(r"\d", sentence[a:b]):
            out.append(f"{where}: NUM span lacks the amount")
        if label == "OBJ" and a == min(x[0] for x in spans if x[2] == "OBJ"):
            subjects = {spec.target_np, spec.scene.short, spec.distractor.np, spec.distractor.incompat_np}
            if sentence[a:b].lower() not in {x.lower() for x in subjects}:
                out.append(f"{where}: OBJ span {sentence[a:b]!r} is not a known subject")
    return out


def lint_cells(rows: list[dict], errors: list[str]) -> dict:
    by_s: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_s[r["structure_id"]].append(r)
    wc = {k: len(v.split()) for k, v in asm.INSTRUCTION_TEXT.items() if v}
    if max(wc.values()) - min(wc.values()) > MAX_INSTRUCTION_WORD_SPREAD:
        errors.append(f"instruction lengths differ by more than {MAX_INSTRUCTION_WORD_SPREAD} words: {wc}")
    for fam, frames in fr.FRAMES.items():
        if len(frames) < 30:
            errors.append(f"frame family {fam} has fewer than 30 frames")
        n_first = sum(f.pool == "FIRST_USE" for f in frames)
        if abs(n_first - len(frames) / 2) > 1:
            errors.append(f"frame family {fam} pool split {n_first}/{len(frames) - n_first} is not ~50/50")
    stats = {}
    verb_stats: dict = {}
    for sid, cells in by_s.items():
        role = bd.role_of(sid)
        spec = ps.SPECS[sid]
        for r in cells:
            where = f"{sid} {r['cell_id']}"
            if r["frame_id"] is not None:
                f = fr.frame_by_id(r["frame_id"])
                if f.pool != role or r["frame_pool"] != role:
                    errors.append(f"{where}: frame pool {r['frame_pool']} does not match role {role}")
            if r["sentence"]:
                errors += [f"{where}: {p}" for p in text_problems(r["sentence"])]
                if r["value"] is not None and rv._fmt(r["value"]) not in r["sentence"]:
                    errors.append(f"{where}: numeral missing from the sentence")
                if r["sentence"] not in r["prompt"]:
                    errors.append(f"{where}: sentence not in prompt")
            if r["sentence"]:
                errors += mask_problems(r, where, spec)
            if r["kind"].startswith("compare_"):
                q = r["prompt"].split("\n\n")[-1].lower()
                for term in spec.cued_terms:
                    if term.lower() in q:
                        errors.append(f"{where}: comparison question names cued term {term!r}")
                if not r["gold_value"] > 0:
                    errors.append(f"{where}: comparison gold is not positive")
            s = r["scoring"]
            for key in ("answer_format_instruction", "parser_spec", "rel_tol", "abs_tol", "gold_unit", "accepted_units",
                        "unit_rule"):
                if key not in s or s[key] in (None, ""):
                    errors.append(f"{where}: scoring contract lacks {key}")
            if s.get("rel_tol", 0) <= 0:
                errors.append(f"{where}: rel_tol must be positive")
            if s.get("answer_format_instruction", "") not in r["prompt"]:
                errors.append(f"{where}: answer format instruction missing from the prompt")
            r_type = r["expected_effect"] == "changes" and r["cell_class"] in ("primary", "instruction")
            if r_type and (r["relative_change"] is None or r["relative_change"] < SEP_MIN):
                errors.append(f"{where}: R-type cell changes the gold by less than {SEP_MIN:.0%}")
        # balance, primary block
        prim = [r for r in cells if r["cell_class"] == "primary"]
        per_kind_pos = Counter((r["kind"], r["position"]) for r in prim)
        for kind in {r["kind"] for r in prim}:
            counts = {p: per_kind_pos[(kind, p)] for p in asm.POSITIONS}
            if len(set(counts.values())) != 1:
                errors.append(f"{sid}: position imbalance for {kind}: {counts}")
        changing = [r for r in prim if r["expected_effect"] == "changes"]
        stays = [r for r in prim if r["expected_effect"] == "stays"]
        past_c = sum(r["tense"] == "past" for r in changing) / len(changing)
        past_s = sum(r["tense"] == "past" for r in stays) / len(stays)
        pur_c = sum(r["purpose"] for r in changing) / len(changing)
        pur_s = sum(r["purpose"] for r in stays) / len(stays)
        if abs(past_c - past_s) > 0.05:
            errors.append(f"{sid}: past-tense rate differs: changing {past_c:.2f} vs stays {past_s:.2f}")
        if abs(pur_c - pur_s) > 0.05:
            errors.append(f"{sid}: purpose-clause rate differs: changing {pur_c:.2f} vs stays {pur_s:.2f}")
        words = {k: [len(fr.mask_text(r["sentence"], r["mask_spans"]).split()) for r in prim if r["expected_effect"] == k]
                 for k in ("changes", "stays")}
        mc, ms = sum(words["changes"]) / len(words["changes"]), sum(words["stays"]) / len(words["stays"])
        if abs(mc - ms) / max(mc, ms) > 0.1:
            errors.append(f"{sid}: masked length band differs: changing {mc:.1f} vs stays {ms:.1f} words")
        if len(changing) != len(stays):
            errors.append(f"{sid}: changing share is not 1/2 ({len(changing)} vs {len(stays)} primary cells)")
        def head(r: dict) -> str:
            a, b, _ = next(x for x in r["mask_spans"] if x[2] == "CHANGE")
            return r["sentence"][a:b].split()[0]

        heads = {k: Counter(head(r) for r in prim if r["expected_effect"] == k) for k in ("changes", "stays")}
        tv = 0.5 * sum(abs(heads["changes"][h] / len(changing) - heads["stays"][h] / len(stays))
                       for h in set(heads["changes"]) | set(heads["stays"]))
        if tv > 0.2:
            errors.append(f"{sid}: change-verb heads differ between classes (TV distance {tv:.2f}): {dict(heads['changes'])} "
                          f"vs {dict(heads['stays'])}")
        far_c = sum("a further" in r["sentence"] for r in changing) / len(changing)
        far_s = sum("a further" in r["sentence"] for r in stays) / len(stays)
        if abs(far_c - far_s) > 0.15:
            errors.append(f"{sid}: 'a further' rate differs: changing {far_c:.2f} vs stays {far_s:.2f}")
        verb_stats[sid] = {"tv_heads": round(tv, 3), "heads_changes": dict(heads["changes"]),
                           "heads_stays": dict(heads["stays"]), "a_further": [round(far_c, 3), round(far_s, 3)]}
        ident = {(r["expected_effect"], r["object_identity"]) for r in prim}
        has_scene_rel = spec.scene.relevant is not None
        if has_scene_rel and len(ident) != 4:
            errors.append(f"{sid}: object identity is not crossed with relevance: {sorted(ident)}")
        # instruction block: every kind x instruction x position exactly once
        block = Counter((r["kind"], r["instruction"], r["position"]) for r in cells if r["cell_class"] == "instruction")
        dbl = fr.doubled_kinds(spec.scene.relevant is not None)
        if block and {v for (k, _i, _p), v in block.items() if k not in dbl} != {1} or any(
                v != 2 for (k, _i, _p), v in block.items() if k in dbl):
            errors.append(f"{sid}: instruction block is not a full crossing")
        n_instr = Counter(r["instruction"] for r in cells if r["cell_class"] == "instruction")
        if len(set(n_instr.values())) > 1:
            errors.append(f"{sid}: instruction conditions unbalanced {dict(n_instr)}")
        pos_all = Counter(r["position"] for r in cells if r["cell_class"] in ("primary", "instruction", "control"))
        if max(pos_all.values()) - min(pos_all.values()) > 2:
            errors.append(f"{sid}: overall position imbalance {dict(pos_all)}")
        stats[sid] = {"cells": len(cells), "past_rate_changing": round(past_c, 3), "past_rate_stays": round(past_s, 3),
                      "purpose_rate_changing": round(pur_c, 3), "purpose_rate_stays": round(pur_s, 3),
                      "identity_x_relevance": sorted(f"{a}/{b}" for a, b in ident), "positions": dict(pos_all)}
    VERB_STATS.update(verb_stats)
    return stats


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cells", type=Path, default=DEFAULT_CELLS)
    args = parser.parse_args()
    errors: list[str] = []
    lint_specs(errors)
    rows = [json.loads(line) for line in args.cells.open()]
    stats = lint_cells(rows, errors)
    print(json.dumps({"n_cells": len(rows), "n_errors": len(errors), "per_structure": stats, "verb_heads": VERB_STATS}, indent=1))
    for e in errors[:200]:
        print("ERROR", e)
    print("LINT", "PASS" if not errors else f"FAIL ({len(errors)} errors)")
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
