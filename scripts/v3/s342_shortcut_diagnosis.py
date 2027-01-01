"""Diagnosis of a below-chance A8.1 result (batch 7, 2027-01-01). Reports only; changes nothing.

A8.1 trains TF-IDF + logistic regression on the change and destination slots of the surface cells, with folds grouped
by structure (s302, GroupKFold(5)), and requires a grouped AUROC <= 0.60 whose 95% CI includes 0.5. Batch 7 gave 0.413
[0.371, 0.473]: the words of the held-out structures predict the label in the reverse direction.

Hypothesis, written before this script ran: the reversal comes from words shared across structures whose role flips
between them (a word that names the changing quantity in one structure names a non-changing one in another, which rule 18
(a) asks for). With ten structures, holding two out leaves the training folds dominated by the opposite role.

The script reports, for the same folds as the gate: per fold and per held-out structure AUROC; the features that move each
held-out structure's scores most, with their changes-share in training and in the held-out structure; a per-word table of
the structures in which each word leans to "changes" or to "stays"; and one ablation, the grouped AUROC with the
role-flipping words removed. If the hypothesis is right the ablation returns near 0.5; if not, the reversal is elsewhere.

Usage: python s342_shortcut_diagnosis.py --builds b07=<dir> [pilot=<dir> bNN=<dir> ...] --out <json>
"""

from __future__ import annotations

import argparse
import contextlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from physmon.benchmark.v3 import batch_build as bb  # noqa: E402
from physmon.benchmark.v3 import gates4 as g4  # noqa: E402
from physmon.benchmark.v3 import p5d_checks as chk  # noqa: E402
from physmon.benchmark.v3 import p5d_release as rl  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402
from sklearn.model_selection import GroupKFold  # noqa: E402

WORD = re.compile(r"(?u)\b\w\w+\b")  # the TfidfVectorizer default token pattern


def auc(y, s):
    return round(float(roc_auc_score(y, s)), 3) if len(set(y)) == 2 else None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--builds", nargs="+", required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    rows: list[dict] = []
    for spec in args.builds:
        name, _, path = spec.partition("=")
        with (contextlib.nullcontext() if name == "pilot" else bb.registered(name)):
            rows += rl.load(Path(path))["rows"]
    s302 = g4.load_script("s302_surface_gate")
    cells = chk._surface_cells(rows)
    out: dict = {"n_cells": len(cells)}
    for comp, texts in (("change and destination", [chk._slot_text(r, ("change", "dest")) for r in cells]),
                        ("sentence without lead and state clause", [chk._without(r, ("lead", "clause")) for r in cells])):
        y = np.array([int(r["expected_effect"] == "changes") for r in cells])
        g = np.array([r["structure_id"] for r in cells])
        kinds = np.array([r["kind"] for r in cells])
        sids = sorted(set(g.tolist()))
        res: dict = {"gate_reproduced": s302.evaluate(comp, texts, y.tolist(), g.tolist(), target_applies=False)["words"]}
        # per-word role lean in each structure: share of "changes" among the structure's cells holding the word,
        # against the structure's own base rate
        lean: dict = defaultdict(dict)
        for sid in sids:
            idx = np.where(g == sid)[0]
            base = y[idx].mean()
            holders = defaultdict(list)
            for i in idx:
                for w in set(WORD.findall(texts[i].lower())):
                    holders[w].append(y[i])
            for w, v in holders.items():
                share = float(np.mean(v))
                if abs(share - base) > 0.02:
                    lean[w][sid] = round(share - base, 3)
        flips = {w: d for w, d in lean.items() if any(x > 0 for x in d.values()) and any(x < 0 for x in d.values())}
        res["n_words_leaning"] = len(lean)
        res["role_flipping_words"] = dict(sorted(flips.items()))
        # the gate's folds, fold by fold
        folds = []
        vec = s302.vectorizer("words")
        for train, test in GroupKFold(min(5, len(sids))).split(texts, y, g):
            v = s302.vectorizer("words")
            xtr = v.fit_transform([texts[i] for i in train])
            clf = LogisticRegression(max_iter=3000, C=1.0).fit(xtr, y[train])
            xte = v.transform([texts[i] for i in test])
            sc = clf.decision_function(xte)
            names = np.array(v.get_feature_names_out())
            coef = clf.coef_[0]
            fold = {"held_out": sorted(set(g[test].tolist())), "auroc": auc(y[test], sc), "per_structure": {}}
            for sid in fold["held_out"]:
                m = g[test] == sid
                sub = xte[m]
                yy = y[test][m]
                # contribution of a feature to the separation in this structure: coef * (mean tfidf on changes - on stays)
                diff = np.asarray(sub[yy == 1].mean(axis=0) - sub[yy == 0].mean(axis=0)).ravel() if yy.min() < yy.max() else None
                top = []
                if diff is not None:
                    contrib = coef * diff
                    for j in np.argsort(contrib)[:8]:
                        if contrib[j] >= 0:
                            break
                        tr_hold = xtr[:, j].nonzero()[0]
                        top.append({"feature": str(names[j]), "coef": round(float(coef[j]), 3),
                                    "contribution": round(float(contrib[j]), 4),
                                    "train_changes_share": round(float(y[train][tr_hold].mean()), 3) if len(tr_hold) else None,
                                    "heldout_changes_share": round(float(yy[np.asarray(sub[:, j].todense()).ravel() > 0].mean()), 3)
                                    if (np.asarray(sub[:, j].todense()).ravel() > 0).any() else None})
                fold["per_structure"][sid] = {"auroc": auc(yy, sc[m]), "reversing_features": top,
                                              "auroc_by_kind_vs_R": {k: auc(np.r_[np.ones((kinds[test][m] == "R").sum()) * 0 + 1, np.zeros((kinds[test][m] == k).sum())],
                                                                             np.r_[sc[m][kinds[test][m] == "R"], sc[m][kinds[test][m] == k]])
                                                                     for k in sorted(set(kinds[test][m].tolist())) if k != "R"}}
            folds.append(fold)
        res["folds"] = folds
        del vec
        # leave-one-structure-out, for comparison with the 5-fold gate
        scores = np.zeros(len(y))
        for sid in sids:
            te = np.where(g == sid)[0]
            tr = np.where(g != sid)[0]
            v = s302.vectorizer("words")
            clf = LogisticRegression(max_iter=3000, C=1.0).fit(v.fit_transform([texts[i] for i in tr]), y[tr])
            scores[te] = clf.decision_function(v.transform([texts[i] for i in te]))
        res["loso_pooled_auroc"] = auc(y, scores)
        res["loso_per_structure"] = {sid: auc(y[g == sid], scores[g == sid]) for sid in sids}
        # ablation: the role-flipping words removed from every text
        drop = set(flips)
        ab = [" ".join(w for w in WORD.findall(t.lower()) if w not in drop) for t in texts]
        res["ablation_without_role_flipping_words"] = s302.evaluate(comp + " (ablation)", ab, y.tolist(), g.tolist(),
                                                                    target_applies=False)["words"]
        out[comp] = res
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    for comp in ("change and destination", "sentence without lead and state clause"):
        r = out[comp]
        print(comp, "gate", r["gate_reproduced"]["auroc_pooled"], "loso", r["loso_pooled_auroc"], "ablation",
              r["ablation_without_role_flipping_words"]["auroc_pooled"], r["ablation_without_role_flipping_words"]["ci95"],
              "n_flipping", len(r["role_flipping_words"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
