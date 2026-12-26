# ruff: noqa  -- recorded evidence script of the 2026-12-25 hostile review; kept as written so its outputs reproduce
"""Read-only checks on m500_v1 for the hostile critique. Writes a JSON summary."""
import json
import re
import sys
import statistics as st
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path('/home/pabitra/PhysMons')
OUT = Path(sys.argv[1])
ids = {l.strip() for l in open(ROOT / 'docs/registry/v2/g1/m500_ready_ids.txt') if l.strip()}
roles = json.load(open(ROOT / 'docs/registry/v2/g1/m500_roles_v1.json'))['roles']
n = lambda s: s.replace('M250-', '')
res = {}

cells = [c for c in map(json.loads, open(ROOT / 'data/v2/dataset/m500_v1/cells.jsonl')) if n(c['structure_id']) in ids]
by_s = defaultdict(list)
for c in cells:
    by_s[n(c['structure_id'])].append(c)

# 1. scoring fields
res['tolerance_status'] = Counter(str(c['tolerance_status']) for c in cells).most_common(6)
res['data_role_field'] = Counter(c['data_role'] for c in cells)
res['position'] = Counter(c['position'] for c in cells)
res['instruction_field'] = Counter(str(c['instruction'])[:40] for c in cells).most_common(5)

# 2. leakage of gold into prompt
def digits(x):
    return re.sub(r'[^0-9]', '', x)
leak = Counter()
for c in cells:
    g = float(c['gold_value'])
    for sig in (3, 4):
        s = f'{g:.{sig}g}'
        if 'e' in s:
            continue
        d = digits(s).lstrip('0')
        if len(d) >= 3 and re.search(r'(?<![0-9.])' + re.escape(s) + r'(?![0-9])', c['prompt']):
            leak[(c['condition'], sig)] += 1
res['gold_string_in_prompt'] = {f'{k[0]}|{k[1]}sig': v for k, v in leak.items()}
res['cue_equals_gold'] = Counter(str(c['cue_equals_gold']) for c in cells)
res['digit_overlap_with_gold'] = Counter(str(c['digit_overlap_with_gold']) for c in cells).most_common(6)

# 3. R vs D surface statistics
def wc(s):
    return len((s or '').split())
rd = defaultdict(list)
for c in cells:
    if c['condition'] in ('R', 'D', 'N', 'C', 'K'):
        rd[c['condition']].append(wc(c['sentence']))
res['sentence_words'] = {k: (round(st.mean(v), 2), st.median(v), min(v), max(v)) for k, v in rd.items()}
res['pair_token_difference'] = Counter(str(c['pair_token_difference']) for c in cells if c['condition'] in ('R', 'D')).most_common(8)
res['marker_free'] = Counter((c['condition'], str(c['marker_free'])) for c in cells if c['condition'] in ('R', 'D'))

# 4. words that separate R from D (log-odds, top)
tok = lambda s: re.findall(r"[a-z]+", (s or '').lower())
cr, cd = Counter(), Counter()
for c in cells:
    if c['condition'] == 'R':
        cr.update(set(tok(c['sentence'])))
    elif c['condition'] == 'D':
        cd.update(set(tok(c['sentence'])))
NR = sum(1 for c in cells if c['condition'] == 'R'); ND = sum(1 for c in cells if c['condition'] == 'D')
import math
lo = []
for w in set(cr) | set(cd):
    a, b = cr[w] + 1, cd[w] + 1
    if a + b < 60:
        continue
    lo.append((round(math.log((a / NR) / (b / ND)), 2), w, cr[w], cd[w]))
lo.sort()
res['words_favouring_D'] = lo[:15]
res['words_favouring_R'] = lo[-15:]

# 5. text-only shortcut classifier: R vs D from the inserted sentence alone, grouped CV by structure
try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import GroupKFold, cross_val_score
    X = [c['sentence'] for c in cells if c['condition'] in ('R', 'D')]
    y = [1 if c['condition'] == 'R' else 0 for c in cells if c['condition'] in ('R', 'D')]
    g = [n(c['structure_id']) for c in cells if c['condition'] in ('R', 'D')]
    for name, vec in [('words', TfidfVectorizer(ngram_range=(1, 2), min_df=3)), ('chars', TfidfVectorizer(analyzer='char_wb', ngram_range=(3, 5), min_df=5))]:
        from sklearn.pipeline import make_pipeline
        p = make_pipeline(vec, LogisticRegression(max_iter=2000, C=1.0))
        s = cross_val_score(p, X, y, groups=g, cv=GroupKFold(5), scoring='roc_auc')
        res[f'shortcut_RvsD_{name}_auroc'] = (round(float(s.mean()), 3), [round(float(x), 3) for x in s])
    # whole prompt changes-vs-invariant on all cells
    X2 = [c['prompt'] for c in cells]; y2 = [1 if c['expected_effect'] == 'changes' else 0 for c in cells]; g2 = [n(c['structure_id']) for c in cells]
    p = make_pipeline(TfidfVectorizer(ngram_range=(1, 2), min_df=5), LogisticRegression(max_iter=2000))
    s = cross_val_score(p, X2, y2, groups=g2, cv=GroupKFold(5), scoring='roc_auc')
    res['shortcut_changes_vs_invariant_prompt_auroc'] = round(float(s.mean()), 3)
except Exception as e:
    res['shortcut_error'] = repr(e)

# 6. near duplicates across halves on number-masked base prompts
def mask(t):
    return re.sub(r'\d+(\.\d+)?', '#', t.lower())
base = {s: mask([c for c in v if c['cell_id'] == 'no_cue'][0]['prompt']) for s, v in by_s.items()}
def sh(t, k=5):
    w = re.findall(r'[a-z#]+', t)
    return {' '.join(w[i:i + k]) for i in range(max(1, len(w) - k + 1))}
S = {s: sh(t) for s, t in base.items()}
pairs = []
keys = sorted(S)
for i, a in enumerate(keys):
    for b in keys[i + 1:]:
        A, B = S[a], S[b]
        j = len(A & B) / max(1, len(A | B))
        if j >= 0.25:
            pairs.append((round(j, 3), a, b, roles[a]['role'], roles[b]['role']))
pairs.sort(reverse=True)
res['near_dup_pairs_jaccard_ge_0.25'] = len(pairs)
res['near_dup_cross_role_ge_0.25'] = sum(1 for p in pairs if p[3] != p[4])
res['near_dup_top'] = pairs[:25]
ph = defaultdict(set)
for s, v in by_s.items():
    ph[v[0]['symbolic_program_hash']].add(s)
res['shared_program_hash_groups'] = [sorted(x) for x in ph.values() if len(x) > 1]
# same target phrase across structures
tp = defaultdict(set)
for s, v in by_s.items():
    tp[str(v[0]['target_phrases'])].add(s)
res['shared_target_phrase_groups'] = sorted([(len(x), k[:80]) for k, x in tp.items() if len(x) > 2], reverse=True)[:15]

# 7. frame reuse: most common 6-word sequences in inserted sentences, share of structures using each
fr = Counter()
for s, v in by_s.items():
    seen = set()
    for c in v:
        if c['condition'] in ('R', 'D', 'N'):
            w = tok(c['sentence'])
            for i in range(len(w) - 3):
                seen.add(' '.join(w[i:i + 4]))
    fr.update(seen)
res['common_4gram_frames_by_structures'] = fr.most_common(25)
q = Counter()
for s, v in by_s.items():
    t = [c for c in v if c['cell_id'] == 'no_cue'][0]['prompt'].lower()
    for pat in ['as it stands while', 'when the session begins', 'has not started', 'today', 'earlier in the day', 'yesterday', 'a modest amount', 'a known value', 'certified']:
        if pat in t:
            q[pat] += 1
res['base_prompt_phrases_by_structures'] = q
res['base_prompt_words'] = (lambda v: (round(st.mean(v)), min(v), max(v)))([len(c['prompt'].split()) for c in cells if c['cell_id'] == 'no_cue'])

# 8. answer magnitude/units
gu = Counter(c['gold_unit'] for c in cells if c['cell_id'] == 'no_cue')
res['n_gold_units'] = len(gu); res['top_units'] = gu.most_common(10)
# R changes magnitude
rel = []
for s, v in by_s.items():
    g0 = float([c for c in v if c['cell_id'] == 'no_cue'][0]['gold_value'])
    for c in v:
        if c['condition'] == 'R' and g0:
            rel.append(abs(float(c['gold_value']) / g0 - 1))
res['R_relative_change'] = {'min': round(min(rel), 4), 'p10': round(sorted(rel)[len(rel) // 10], 4), 'median': round(st.median(rel), 4), 'max': round(max(rel), 3), 'n_below_1pct': sum(r < 0.01 for r in rel), 'n_below_3pct': sum(r < 0.03 for r in rel)}

# 9. instr_relevance texts
res['instr_texts'] = Counter(str(c['instruction_text'])[:120] for c in cells if c['condition'] == 'instr_relevance').most_common(6)
res['d_kind'] = Counter(str(c['d_kind']) for c in cells if c['condition'] == 'D')
res['familiarity'] = Counter(str(c['textbook_familiarity']) for c in cells if c['condition'] == 'C')
def clean(o):
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(x) for x in o]
    return o
json.dump(clean(res), open(OUT, 'w'), indent=1, default=str)
print('done')
