"""Mechanical checks of pilot 4: counterbalance, linter, token alignment and the grouped text classifiers.

The classifier is the one of `scripts/v3/s302_surface_gate.py` (same vectorizers, folds, cluster bootstrap), loaded from that
script so that the two gates cannot drift apart.
"""

from __future__ import annotations

import importlib.util
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline

from physmon.benchmark.v2 import rolevalue_v2 as r2
from physmon.benchmark.v3 import frames as fr
from physmon.benchmark.v3 import twins as tw

ROOT = Path(__file__).resolve().parents[4]
MAX_DEVIATION = 0.10
MIN_SHARE = 0.05


def load_script(name: str):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts/v3" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


# --- counterbalance -----------------------------------------------------------------------------------------------------------

GENERIC_PHRASES = (
    "on the bench", "bench", "shelf", "table", "floor", "stand", "store", "cupboard", "roll", "coil", "pile", "spare", "second",
    "other", "another", "far", "new", "empty", "further", "same", "today's", "earlier", "on the", "in the", "by the", "of the",
    "from the", "to the", "onto the",
)


def features(row: dict[str, Any]) -> set[str]:
    """The declared non-span features of one tier-M cell."""

    low = row["sentence"].lower()
    lead_a, lead_b = row["slot_spans"]["lead"]
    out = {f"lead={row['sentence'][lead_a:lead_b]}", f"time={row['tense']}", f"verb={row['verb_head']}",
           f"position={row['position']}", "state_clause=present" if "clause" in row["slot_spans"] else "state_clause=absent",
           "numeral=present" if re.search(r"\d", low) else "numeral=absent"}
    out |= {f"phrase={p}" for p in GENERIC_PHRASES if re.search(rf"(?<![\w']){re.escape(p)}(?![\w'])", low)}
    return out


def ngrams(text: str) -> set[str]:
    words = re.findall(r"[a-zμ']+", text.lower())
    return set(words) | {f"{a} {b}" for a, b in zip(words, words[1:], strict=False)}


def rate_table(rows: list[dict[str, Any]], feats) -> dict[str, Any]:
    pooled = sum(r["expected_effect"] == "changes" for r in rows) / len(rows)
    total: Counter = Counter()
    changing: Counter = Counter()
    structures: dict[str, set[str]] = {}
    for r in rows:
        for f in feats(r):
            structures.setdefault(f, set()).add(r["structure_id"])
            total[f] += 1
            changing[f] += r["expected_effect"] == "changes"
    table = []
    for f in sorted(total):
        share, rate = total[f] / len(rows), changing[f] / total[f]
        table.append({"feature": f, "n_structures": len(structures[f]), "n": total[f], "share": round(share, 4), "n_changes": changing[f],
                      "rate_changes": round(rate, 4), "deviation": round(rate - pooled, 4),
                      "flag": bool(share >= MIN_SHARE and abs(rate - pooled) > MAX_DEVIATION)})
    return {"n_cells": len(rows), "pooled_rate_changes": round(pooled, 4), "max_deviation": MAX_DEVIATION,
            "min_share": MIN_SHARE, "n_flagged": sum(x["flag"] for x in table),
            "n_flagged_cross_structure": sum(x["flag"] and x["n_structures"] > 1 for x in table), "features": table}


def outside_slot_text(row: dict[str, Any], slot_names: tuple[str, ...] = ("dest", "clause")) -> str:
    """The sentence with the meaning-bearing slots removed (the words that must not predict the class)."""

    text = row["sentence"]
    spans = sorted((tuple(row["slot_spans"][k]) for k in slot_names), reverse=True)
    for a, b in spans:
        text = text[:a] + " | " + text[b:]
    return text


def counterbalance(rows: list[dict[str, Any]]) -> dict[str, Any]:
    no_n = [r for r in rows if r["kind"] not in tw.N_KINDS]
    per_structure = {}
    for sid in sorted({r["structure_id"] for r in rows}):
        sub = [r for r in rows if r["structure_id"] == sid]
        rates = {}
        for label, cls in (("changes", "changes"), ("stays", "stays")):
            members = [r for r in sub if r["expected_effect"] == cls]
            rates[label] = {"n": len(members), "past_share": round(sum(r["tense"] == "past" for r in members) / len(members), 4),
                            "positions": dict(Counter(r["position"] for r in members))}
        per_structure[sid] = rates
    return {
        "declared_features": rate_table(rows, features),
        "declared_features_without_N_cells": rate_table(no_n, features),
        "all_ngrams_of_the_whole_sentence": rate_table(rows, lambda r: ngrams(r["sentence"])),
        "ngrams_outside_dest_and_clause": rate_table(rows, lambda r: ngrams(outside_slot_text(r))),
        "per_structure": per_structure,
    }


# --- linter -------------------------------------------------------------------------------------------------------------------

_A_BEFORE_VOWEL = re.compile(r"\b[Aa] (?=(?:[aeiouAEIOU]\w|8(?:\.\d+)? |11(?:\.\d+)? |18(?:\.\d+)? ))")
_AN_BEFORE_CONSONANT = re.compile(r"\b[Aa]n (?=[bcdfgjklmnpqrstvwxyz])")


def grammar_problems(sentence: str) -> list[str]:
    out = []
    if not sentence[:1].isupper():
        out.append("no capital at the start")
    if not sentence.endswith("."):
        out.append("no full stop")
    for bad in ("  ", ",,", " ,", " .", "..", "have been each", "were each been"):
        if bad in sentence:
            out.append(f"contains {bad!r}")
    if re.search(r"\b(\w+) \1\b", sentence, re.IGNORECASE):
        out.append("repeated word")
    if _A_BEFORE_VOWEL.search(sentence) or _AN_BEFORE_CONSONANT.search(sentence):
        out.append("a/an agreement")
    if "{" in sentence or "[" in sentence:
        out.append("unfilled template")
    return out


def lint_sentence(sentence: str, purposes: tuple[str, ...]) -> list[str]:
    s301 = load_script("s301_linter")
    out = [*grammar_problems(sentence), *s301.text_problems(sentence)]
    low = sentence.lower()
    out += [f"filler tail {p!r}" for p in (*purposes, *fr.GENERIC_PURPOSES) if p.lower() in low]
    return out


def lint_rows(rows: list[dict[str, Any]], specs: dict[str, Any]) -> list[str]:
    errors = []
    intros = {sid: spec.scene.intro for sid, spec in specs.items()}
    for sid, intro in intros.items():
        errors += [f"{sid} scene sentence: {p}" for p in (*r2.marker_hits(intro), *r2.consequence_hits(intro))]
        if re.search(r"\d", intro):
            errors.append(f"{sid} scene sentence carries a numeral")
    for r in rows:
        if not r["sentence"]:
            continue
        where = r["cell_id"]
        errors += [f"{where}: {p}" for p in lint_sentence(r["sentence"], specs[r["structure_id"]].purposes)]
        if r["prompt"].count(r["sentence"]) != 1:
            errors.append(f"{where}: sentence not exactly once in the prompt")
    return errors


# --- token spans --------------------------------------------------------------------------------------------------------------

def token_span(offsets: list[tuple[int, int]], start: int, end: int) -> list[int]:
    """[first, last+1) of the tokens that overlap the characters [start, end)."""

    inside = [i for i, (a, b) in enumerate(offsets) if b > start and a < end and b > a]
    if not inside:
        raise ValueError(f"no token covers characters {start}:{end}")
    return [inside[0], inside[-1] + 1]


# --- grouped classifiers ------------------------------------------------------------------------------------------------------

def out_of_fold_probability(train_texts: list[str], y: list[int], train_groups: list[str], texts: list[str],
                            groups: list[str], vec_name: str = "words") -> list[float]:
    """P(changes) of every text from a model fitted without its structure (GroupKFold over the training structures)."""

    s302 = load_script("s302_surface_gate")
    y_arr = np.array(y)
    out = np.full(len(texts), np.nan)
    for train, test in GroupKFold(min(5, len(set(train_groups)))).split(train_texts, y_arr, train_groups):
        pipe = make_pipeline(s302.vectorizer(vec_name), LogisticRegression(max_iter=3000, C=1.0))
        pipe.fit([train_texts[i] for i in train], y_arr[train])
        held = {train_groups[i] for i in test}
        index = [i for i, g in enumerate(groups) if g in held]
        out[index] = pipe.predict_proba([texts[i] for i in index])[:, 1]
    if np.isnan(out).any():
        raise ValueError("a text belongs to a structure without a fold")
    return [float(x) for x in out]
