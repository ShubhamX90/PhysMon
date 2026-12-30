"""Diagnosis of the pooled A8.1 result (A12 addendum 4: fold weights first). Diagnostic only; decides nothing by itself."""
import collections, contextlib, re, sys
from pathlib import Path
import numpy as np
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LogisticRegression
from physmon.benchmark.v3 import p5d_checks as chk, gates4 as g4, p5d_release as rl, batch_build as bb
s302 = g4.load_script("s302_surface_gate")
M = Path("/scratch/pabitra/physmon/m500_v2")
builds = [b for b in sys.argv[1:]]
rows, batch_of = [], {}
for spec in builds:
    name, _, d = spec.partition("=")
    with (contextlib.nullcontext() if name == "pilot" else bb.registered(name)):
        rel = rl.load(Path(d))
    for r in rel["rows"]:
        batch_of[r["structure_id"]] = name
    rows += rel["rows"]
cells = chk._surface_cells(rows)
y = np.array([int(r["expected_effect"] == "changes") for r in cells]); g = np.array([r["structure_id"] for r in cells])
print("n cells", len(cells), "positives", int(y.sum()), "structures", len(set(g)))
T = {"change and destination": [chk._slot_text(r, ("change", "dest")) for r in cells],
     "sentence without lead and state clause": [chk._without(r, ("lead", "clause")) for r in cells]}
for name, texts in T.items():
    folds = 5
    w = collections.defaultdict(float); scores = np.zeros(len(y)); contrib = collections.defaultdict(float)
    for tr, te in GroupKFold(folds).split(texts, y, g):
        pipe = make_pipeline(s302.vectorizer("words"), LogisticRegression(max_iter=3000, C=1.0))
        pipe.fit([texts[i] for i in tr], y[tr]); scores[te] = pipe.decision_function([texts[i] for i in te])
        v, lr = pipe[0], pipe[1]; names = v.get_feature_names_out()
        for f, c in zip(names, lr.coef_[0]): w[f] += c / folds
        X = v.transform([texts[i] for i in te]).multiply(lr.coef_[0]).tocsr()
        d = np.asarray(X[y[te] == 1].mean(0)).ravel() - np.asarray(X[y[te] == 0].mean(0)).ravel()
        for f, c in zip(names, d): contrib[f] += c * len(te) / len(y)
    print(f"\n## {name}\n\nAUROC (this diagnostic's folds) {roc_auc_score(y, scores):.3f}\n\n### top 20 by held-out effect\n")
    for f, c in sorted(contrib.items(), key=lambda kv: -abs(kv[1]))[:20]:
        print(f"- {f}: effect {c:+.4f}, weight {w[f]:+.2f}")
    print("\n### per batch (out-of-fold scores pooled within the batch)\n")
    for b in sorted(set(batch_of.values())):
        m = np.array([batch_of[s] == b for s in g]); print(f"- {b}: {roc_auc_score(y[m], scores[m]):.3f}")
    print("\n### per structure\n")
    for s in sorted(set(g)):
        m = g == s
        if len(set(y[m])) == 2: print(f"- {s} ({batch_of[s]}): {roc_auc_score(y[m], scores[m]):.3f}")
    top = [f for f, _ in sorted(contrib.items(), key=lambda kv: -abs(kv[1])) if " " not in f][:10]
    print("\n### ablation with the gate's own evaluate()\n")
    for k in (1, 3, 5, 10):
        words = top[:k]
        tt = [re.sub(r"\b(%s)\b" % "|".join(map(re.escape, words)), "", t) for t in texts]
        r = chk._grouped(name, cells, tt)["words"]
        print(f"- remove top {k} ({', '.join(words)}): {r['auroc_pooled']} ci {r['ci95']}", flush=True)
