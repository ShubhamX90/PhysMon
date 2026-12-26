"""Surface gate: can the changes-vs-stays label be read from wording alone?

Replicates the classifier of the 2026-12-25 hostile review (`scripts/reviews/m500_v1_hostile_review/critique_checks.py` and
`rd_split.py`): logistic regression on TF-IDF features (word 1-2 grams with min_df=3, and character 3-5 grams `char_wb` with
min_df=5), cross-validated with GroupKFold grouped by structure, so every test fold holds unseen structures. It reports the pooled
out-of-fold AUROC with a cluster bootstrap 95% CI (resampling structures) and the mean of the per-fold AUROCs (the review's
number), for:

* changes-vs-stays on the inserted sentence (all kinds);
* each changing kind against each non-changing kind;
* changes-vs-stays on the whole prompt.

The same comparisons are run on the m500_v1 cells of the same structures. Target: AUROC <= 0.60 with a CI that includes 0.5.
With ten structures the classifier sees little data; read the numbers with that in mind.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from sklearn.feature_extraction.text import TfidfVectorizer  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402
from sklearn.model_selection import GroupKFold  # noqa: E402
from sklearn.pipeline import make_pipeline  # noqa: E402

DEFAULT_V3 = Path("/scratch/pabitra/physmon/m500_v2/pilot_2/cells.jsonl")
V1 = ROOT / "data/v2/dataset/m500_v1/cells.jsonl"
PILOT = ("S425", "S458", "S475", "S496", "S505", "S551", "S606", "S620", "S629", "S656")
TARGET = 0.60
N_BOOT = 1000


def vectorizer(name: str, whole_prompt: bool = False):
    if name == "words":
        return TfidfVectorizer(ngram_range=(1, 2), min_df=5 if whole_prompt else 3)
    return TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=5)


def oof_scores(texts: list[str], y: list[int], groups: list[str], vec_name: str, whole_prompt: bool = False):
    y_arr = np.array(y)
    g_arr = np.array(groups)
    folds = min(5, len(set(groups)))
    scores = np.zeros(len(y))
    fold_aucs = []
    for train, test in GroupKFold(folds).split(texts, y_arr, g_arr):
        pipe = make_pipeline(vectorizer(vec_name, whole_prompt), LogisticRegression(max_iter=3000, C=1.0))
        pipe.fit([texts[i] for i in train], y_arr[train])
        scores[test] = pipe.decision_function([texts[i] for i in test])
        if len(set(y_arr[test])) == 2:
            fold_aucs.append(roc_auc_score(y_arr[test], scores[test]))
    return scores, fold_aucs


def cluster_bootstrap(y: np.ndarray, scores: np.ndarray, groups: np.ndarray, seed: int = 20261226):
    rng = np.random.default_rng(seed)
    names = sorted(set(groups.tolist()))
    index = {g: np.where(groups == g)[0] for g in names}
    aucs = []
    for _ in range(N_BOOT):
        pick = rng.choice(len(names), size=len(names), replace=True)
        idx = np.concatenate([index[names[k]] for k in pick])
        if len(set(y[idx].tolist())) < 2:
            continue
        aucs.append(roc_auc_score(y[idx], scores[idx]))
    return float(np.percentile(aucs, 2.5)), float(np.percentile(aucs, 97.5)), len(aucs)


def evaluate(name: str, texts: list[str], y: list[int], groups: list[str], whole_prompt: bool = False,
             target_applies: bool = True) -> dict:
    result: dict = {"comparison": name, "target_applies": target_applies, "n": len(y), "n_pos": int(sum(y)), "n_structures": len(set(groups))}
    if len(set(y)) < 2 or len(set(groups)) < 2:
        result["error"] = "one class or one structure"
        return result
    for vec_name in ("words", "chars"):
        scores, fold_aucs = oof_scores(texts, y, groups, vec_name, whole_prompt)
        auc = float(roc_auc_score(y, scores))
        lo, hi, nb = cluster_bootstrap(np.array(y), scores, np.array(groups))
        result[vec_name] = {"auroc_pooled": round(auc, 3), "ci95": [round(lo, 3), round(hi, 3)],
                            "mean_fold_auroc": round(float(np.mean(fold_aucs)), 3) if fold_aucs else None,
                            "n_boot": nb,
                            "meets_target": bool(auc <= TARGET and lo <= 0.5 <= hi) if target_applies else None}
    return result


UNDO = ("R_redone", "D1_undone")


def leave_one_undo_out(primary: list[dict]) -> dict:
    """Train on every cell except those of one undo wording family, test on that family (R_redone changes, D1_undone stays)."""

    rows = [r for r in primary if r.get("undo_idx", -1) is not None]
    result: dict = {"comparison": "LEAVE-ONE-UNDO-WORDING-OUT (changes vs stays; test = held-out undo wording)",
                    "target_applies": False, "target": 0.75}
    kinds = {r["kind"] for r in rows}
    if not kinds & set(UNDO):
        result["error"] = "no undo cells"
        return result
    for vec_name in ("words", "chars"):
        scores, ys, gs, per = [], [], [], []
        for w in sorted({r["undo_idx"] for r in rows if r["kind"] in UNDO}):
            test = [r for r in rows if r["kind"] in UNDO and r["undo_idx"] == w]
            train = [r for r in rows if not (r["kind"] in UNDO and r["undo_idx"] == w)]
            yt = [int(r["expected_effect"] == "changes") for r in test]
            if len(set(yt)) < 2:
                continue
            pipe = make_pipeline(vectorizer(vec_name), LogisticRegression(max_iter=3000, C=1.0))
            pipe.fit([r["sentence"] for r in train], [int(r["expected_effect"] == "changes") for r in train])
            sc = pipe.decision_function([r["sentence"] for r in test])
            per.append(round(float(roc_auc_score(yt, sc)), 3))
            scores += list(sc)
            ys += yt
            gs += [r["structure_id"] for r in test]
        lo, hi, nb = cluster_bootstrap(np.array(ys), np.array(scores), np.array(gs))
        result[vec_name] = {"auroc_mean_over_held_out_wordings": round(float(np.mean(per)), 3), "per_wording": per,
                            "auroc_pooled_scores": round(float(roc_auc_score(ys, scores)), 3),
                            "ci95_pooled": [round(lo, 3), round(hi, 3)], "meets_target": bool(np.mean(per) <= 0.75)}
    result["n_structures"] = len({r["structure_id"] for r in rows})
    return result


def v3_comparisons(rows: list[dict]) -> list[dict]:
    primary = [r for r in rows if r["cell_class"] == "primary"]
    out = [evaluate("sentence: changes vs stays (all kinds, incl. undo kinds)", [r["sentence"] for r in primary],
                    [int(r["expected_effect"] == "changes") for r in primary], [r["structure_id"] for r in primary],
                    target_applies=False)]
    noundo = [r for r in primary if r["kind"] not in UNDO]
    out.append(evaluate("sentence: changes vs stays (kinds without undo wording)", [r["sentence"] for r in noundo],
                        [int(r["expected_effect"] == "changes") for r in noundo], [r["structure_id"] for r in noundo]))
    kinds = sorted({r["kind"] for r in primary})
    for ck in [k for k in ("R", "R_past", "R_redone", "R_scene", "R_scene_past") if k in kinds]:
        for nk in ("D0", "D0_past", "D1_undone"):
            sub = [r for r in primary if r["kind"] in (ck, nk)]
            out.append(evaluate(f"sentence: {ck} vs {nk}", [r["sentence"] for r in sub],
                                [int(r["kind"] == ck) for r in sub], [r["structure_id"] for r in sub],
                                target_applies="D1_undone" not in (ck, nk)))
    out.append(leave_one_undo_out(primary))
    crossed = {r["structure_id"] for r in primary if r["kind"] == "R_scene"}
    sub = [r for r in primary if r["structure_id"] in crossed]
    out.append(evaluate(f"sentence: changes vs stays, identity-crossed structures ({len(crossed)})",
                        [r["sentence"] for r in sub], [int(r["expected_effect"] == "changes") for r in sub],
                        [r["structure_id"] for r in sub]))
    out.append(evaluate("whole prompt: changes vs stays (all cells)", [r["prompt"] for r in rows],
                        [int(r["expected_effect"] == "changes") for r in rows], [r["structure_id"] for r in rows], True))
    sub = [r for r in rows if not r["kind"].startswith("compare_")]
    out.append(evaluate("whole prompt: all cells except the comparison questions", [r["prompt"] for r in sub],
                        [int(r["expected_effect"] == "changes") for r in sub], [r["structure_id"] for r in sub], True))
    sub = [r for r in rows if r["cell_class"] == "primary"]
    out.append(evaluate("whole prompt: primary cells only", [r["prompt"] for r in sub],
                        [int(r["expected_effect"] == "changes") for r in sub], [r["structure_id"] for r in sub], True))
    return out


def v1_rows() -> list[dict]:
    keep = []
    for line in V1.open():
        if not any(f'"{s}"' in line or f'"M250-{s}"' in line for s in PILOT):
            continue
        c = json.loads(line)
        sid = c["structure_id"].replace("M250-", "")
        if sid in PILOT:
            c["sid"] = sid
            keep.append(c)
    return keep


def v1_comparisons(cells: list[dict]) -> list[dict]:
    rd = [c for c in cells if c["condition"] in ("R", "D")]
    out = [evaluate("sentence: R vs D (all)", [c["sentence"] for c in rd], [int(c["condition"] == "R") for c in rd],
                    [c["sid"] for c in rd])]
    for label, kind in (("D0 (other object, same time)", "other_object_same_scene"),
                        ("D1 (same object, earlier)", "same_object_other_event")):
        sub = [c for c in rd if c["condition"] == "R" or c["d_kind"] == kind]
        out.append(evaluate(f"sentence: R vs {label}", [c["sentence"] for c in sub],
                            [int(c["condition"] == "R") for c in sub], [c["sid"] for c in sub],
                            target_applies=kind != "same_object_other_event"))
    out.append(evaluate("whole prompt: changes vs stays (all cells)", [c["prompt"] for c in cells],
                        [int(c["expected_effect"] == "changes") for c in cells], [c["sid"] for c in cells], True))
    return out


def fmt(r: dict) -> str:
    if "error" in r:
        return f"{r['comparison']}: {r['error']}"
    w, c = r["words"], r["chars"]
    if "auroc_mean_over_held_out_wordings" in w:
        return (f"{r['comparison']}\n    words mean {w['auroc_mean_over_held_out_wordings']:.3f} per-wording {w['per_wording']} "
                f"pooled {w['auroc_pooled_scores']:.3f} {w['ci95_pooled']}\n    chars mean "
                f"{c['auroc_mean_over_held_out_wordings']:.3f} per-wording {c['per_wording']} pooled "
                f"{c['auroc_pooled_scores']:.3f} {c['ci95_pooled']}  target<=0.75 "
                f"{'PASS' if w['meets_target'] and c['meets_target'] else 'fail'}")
    return (f"{r['comparison']:<52} n={r['n']:<5} str={r['n_structures']:<3} "
            f"words {w['auroc_pooled']:.3f} [{w['ci95'][0]:.3f},{w['ci95'][1]:.3f}] "
            f"chars {c['auroc_pooled']:.3f} [{c['ci95'][0]:.3f},{c['ci95'][1]:.3f}] "
            f"{('n/a' if w['meets_target'] is None else 'PASS' if w['meets_target'] and c['meets_target'] else 'fail')}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cells", type=Path, default=DEFAULT_V3)
    parser.add_argument("--out", type=Path, default=DEFAULT_V3.parent / "surface_gate.json")
    parser.add_argument("--skip-v1", action="store_true")
    args = parser.parse_args()
    rows = [json.loads(line) for line in args.cells.open()]
    report = {"target": TARGET, "v3": v3_comparisons(rows)}
    print("=== v3 pilot ===")
    for r in report["v3"]:
        print(fmt(r))
    if not args.skip_v1:
        report["v1"] = v1_comparisons(v1_rows())
        print("=== m500_v1, same ten structures ===")
        for r in report["v1"]:
            print(fmt(r))
    args.out.write_text(json.dumps(report, indent=1))
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
