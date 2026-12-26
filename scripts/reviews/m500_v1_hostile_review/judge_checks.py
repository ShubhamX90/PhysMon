# ruff: noqa  -- recorded evidence script of the 2026-12-25 hostile review; kept as written so its outputs reproduce
"""Per-judge verdicts and repair history across all M500/M250 panels (read-only)."""
import json
from collections import Counter, defaultdict
P = '/home/pabitra/PhysMons/docs/validation/v2/llm_panel/'
order = ['m250', 'm250r1', 'm250r2', 'm250r3'] + [f'm250p3w{i}' for i in range(1, 6)] + [f'm500w{i}' for i in range(6, 27)]
ids = {l.strip() for l in open('/home/pabitra/PhysMons/docs/registry/v2/g1/m500_ready_ids.txt') if l.strip()}
hist = defaultdict(list)
judge = Counter(); pairs = Counter(); rej_reasons = Counter()
nat = Counter(); nat_by_wave = {}
for w in order:
    sub = 'score_two_judges_guard_r' if w == 'm250' else 'score_two_judges'
    d = json.load(open(f'{P}admission_{w}/runs/{sub}/admission_report.json'))
    v = d['structures']; v = list(v.values()) if isinstance(v, dict) else v
    for x in v:
        sid = x['structure_id'].replace('M250-', '')
        hist[sid].append((w, x['status'], x['ready']))
        js = x.get('judges') or x.get('verdicts') or {}
        if isinstance(js, dict):
            vs = {}
            for j, r in js.items():
                verdict = r.get('verdict') if isinstance(r, dict) else r
                vs[j] = verdict
                judge[(j, verdict)] += 1
            if len(vs) == 2:
                pairs[tuple(sorted(vs.items()))] += 1
    c = Counter()
    for s in d.get('sentences', {}).values():
        for r in s.get('ratings', {}).values():
            c[r['rating']] += 1
    nat_by_wave[w] = dict(c); nat.update(c)
first_try = sum(1 for s in ids if s in hist and hist[s][0][2])
rounds = Counter(len(hist[s]) for s in ids if s in hist)
ex = json.load(open(f'{P}admission_m500w20/runs/score_two_judges/admission_report.json'))['structures']
ex = list(ex.values())[0] if isinstance(ex, dict) else ex[0]
out = dict(example_keys=list(ex.keys()), example=str(ex)[:1500], judge_verdicts={f'{a}|{b}': c for (a, b), c in judge.items()},
           judge_pairs={str(k): v for k, v in pairs.items()}, ready_first_try=first_try, n_with_history=sum(1 for s in ids if s in hist),
           rounds=dict(rounds), naturalness_total=dict(nat), naturalness_by_wave=nat_by_wave)
json.dump(out, open('/tmp/claude-1248300607/-home-pabitra-PhysMons/6d3036bf-775d-4d18-835e-cae31293aa28/scratchpad/judge_checks.json', 'w'), indent=1)
print('done')
