# ruff: noqa  -- recorded evidence script of the 2026-12-25 hostile review; kept as written so its outputs reproduce
import json
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold, cross_val_score
from sklearn.pipeline import make_pipeline
ids={l.strip() for l in open('/home/pabitra/PhysMons/docs/registry/v2/g1/m500_ready_ids.txt') if l.strip()}
rows=[]
for l in open('/home/pabitra/PhysMons/data/v2/dataset/m500_v1/cells.jsonl'):
    if '"condition": "R"' not in l and '"condition": "D"' not in l: continue
    c=json.loads(l); s=c['structure_id'].replace('M250-','')
    if s in ids and c['condition'] in ('R','D'): rows.append((c['condition'],c['d_kind'],c['sentence'],s,c['cell_id']))
for name,keep in [('R_vs_D0_same_time_other_object',lambda r:r[0]=='R' or r[1]=='other_object_same_scene'),('R_vs_D1_same_object_earlier',lambda r:r[0]=='R' or r[1]=='same_object_other_event')]:
    R=[r for r in rows if keep(r)]
    X=[r[2] for r in R]; y=[r[0]=='R' for r in R]; g=[r[3] for r in R]
    for vn,v in [('words',TfidfVectorizer(ngram_range=(1,2),min_df=3)),('chars',TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),min_df=5))]:
        sc=cross_val_score(make_pipeline(v,LogisticRegression(max_iter=3000)),X,y,groups=g,cv=GroupKFold(5),scoring='roc_auc')
        print(name,vn,round(sc.mean(),3),len(R))
# within-structure pairing: how often does the classifier rank R above its matched D0 in the same structure
