# ruff: noqa  -- main-session check (2026-12-27) that found the change-verb shortcut in pilot_3b; kept as written
import json,sys
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
from sklearn.metrics import roc_auc_score
rows=[json.loads(l) for l in open('/scratch/pabitra/physmon/m500_v2/pilot_3b/cells.jsonl')]
r=next(x for x in rows if x.get('mask_spans'))
print({k:(v if not isinstance(v,str) or len(v)<80 else v[:80]) for k,v in r.items() if k in('kind','cell_kind','mask_spans','sentence','changes','block','structure_id')})
kk=[k for k in r if 'kind' in k]; print('kind keys',kk)
CH={'R','R_past','R_scene','R_scene_past'}
def mask(s,spans,labels):
    for a,b,l in sorted(spans,reverse=True):
        if l in labels: s=s[:a]+'<'+l+'>'+s[b:]
        elif l=='CHANGE': s=s[:a]+' '.join('<NUM>' if any(ch.isdigit() for ch in w) else w for w in s[a:b].split())+s[b:]
    return s
cells=[x for x in rows if x.get('mask_spans') and x.get('kind')]
def auc(pos,neg,labels):
    sub=[x for x in cells if x['kind'] in pos|neg]
    X=[mask(x['sentence'],x['mask_spans'],labels) for x in sub]; y=[x['kind'] in pos for x in sub]; g=[x['structure_id'] for x in sub]
    import numpy as np; p=np.zeros(len(y))
    for tr,te in GroupKFold(5).split(X,y,g):
        v=TfidfVectorizer(ngram_range=(1,2)); m=LogisticRegression(max_iter=2000).fit(v.fit_transform([X[i] for i in tr]),[y[i] for i in tr]); p[te]=m.predict_proba(v.transform([X[i] for i in te]))[:,1]
    return round(roc_auc_score(y,p),3)
for name,labels in [('mask OBJ+CHANGE+STATE',{'OBJ','CHANGE','STATE'}),('mask OBJ+STATE, change verbs visible',{'OBJ','STATE'})]:
    print(name,'| R vs D0:',auc({'R'},{'D0'},labels),'| R_past vs D0_past:',auc({'R_past'},{'D0_past'},labels),'| changes vs stays:',auc(CH,{'D0','D0_past','D1_undone'},labels))
