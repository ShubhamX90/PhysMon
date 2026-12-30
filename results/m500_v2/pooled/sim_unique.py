"""Diagnostic only: what the pooled A8.1/A8.2 would be if reused content words were unique to their structure.
A word used by 2 or more structures but by at most FRAC of them is suffixed with the structure id. Gate functions unchanged."""
import collections, contextlib, json, re, sys
from pathlib import Path
from physmon.benchmark.v3 import p5d_checks as chk, p5d_release as rl, batch_build as bb
rows = []
for spec in sys.argv[1:]:
    name, _, d = spec.partition("=")
    with (contextlib.nullcontext() if name == "pilot" else bb.registered(name)):
        rows += rl.load(Path(d))["rows"]
cells = chk._surface_cells(rows)
n_s = len({r["structure_id"] for r in cells})
W = re.compile(r"[A-Za-z]+")
T = {"A8.1 change and destination": [chk._slot_text(r, ("change", "dest")) for r in cells],
     "A8.1 sentence without lead and state clause": [chk._without(r, ("lead", "clause")) for r in cells],
     "A8.2 change, destination and state clause": [chk._slot_text(r, ("change", "dest", "clause")) for r in cells],
     "A8.2 raw sentence": [r["sentence"] for r in cells]}
out = {"n_structures": n_s, "state_oracle": chk.state_oracle(cells)}
for frac in (0.2, 0.4):
    for name, texts in T.items():
        users = collections.defaultdict(set)
        for r, t in zip(cells, texts):
            for w in set(W.findall(t.lower())):
                users[w].add(r["structure_id"])
        reused = {w for w, s in users.items() if 2 <= len(s) <= frac * n_s}
        tt = [W.sub(lambda m: m.group(0) + "_" + r["structure_id"] if m.group(0).lower() in reused else m.group(0), t)
              for r, t in zip(cells, texts)]
        e = chk._grouped(name, cells, tt)["words"]
        out[f"{frac} {name}"] = {"n_reused_words": len(reused), "auroc": e["auroc_pooled"], "ci95": e["ci95"]}
        print(frac, name, len(reused), e["auroc_pooled"], e["ci95"], flush=True)
Path("/scratch/pabitra/physmon/m500_v2/pooled/sim_unique_first_50.json").write_text(json.dumps(out, indent=1))
