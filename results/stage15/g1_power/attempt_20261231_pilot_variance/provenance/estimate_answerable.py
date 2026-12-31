import gzip,json,math,collections,sys,statistics as st
import numpy as np
import re
PLAIN=re.compile(r':no_cue:(before|after|instr_[a-z0-9]+:(before|after))$')
R='/home/pabitra/PhysMons/results/m500_v2/paradigm_pilot/'
out={}
for m,run in (('qwen7b','m500v2_pp_qwen7b_20261228'),('llama8b','m500v2_pp_llama8b_20261228')):
    cells=collections.defaultdict(dict); seeds=[]; byidx=collections.defaultdict(lambda:[0,0]); unp=[0,0]
    for l in gzip.open(R+run+'/graded_records_v2.jsonl.gz','rt'):
        r=json.loads(l)
        if r['format']!='reason_w0' or r['readout']!='final' or r['kind']!='no_cue' or not PLAIN.search(r['cell_id']): continue
        c=cells[(r['structure_id'],r['cell_id'])]
        assert r['sample_index'] not in c
        c[r['sample_index']]=int(bool(r['correct']))
        seeds.append(r['seed']); byidx[r['sample_index']][0]+=int(bool(r['correct'])); byidx[r['sample_index']][1]+=1
        unp[0]+=r['correctness'] not in('correct','wrong'); unp[1]+=1
    S=collections.defaultdict(list)
    for (s,c),v in cells.items(): assert len(v)==8; S[s].append(v)
    per={}
    for s,cs in sorted(S.items()):
        tot=lambda idx:(sum(v[i] for v in cs for i in idx), len(cs)*len(idx))
        sel=tot(range(4)); est=tot(range(4,8)); al=tot(range(8))
        # between-cell overdispersion (all 8 samples): observed var of cell shares minus binomial expectation
        ps=[sum(v.values())/8 for v in cs]
        within=np.mean([p*(1-p)*8/7/8 for p in ps])
        tau2=max(0.0,float(np.var(ps,ddof=1))-float(within)) if len(ps)>1 else None
        pbar=float(np.mean(ps))
        per[s]=dict(n_cells=len(cs),sel=sel,est=est,all=al,sel_share=sel[0]/sel[1],in_band=0.30<=sel[0]/sel[1]<=0.85,
                    cell_prob_sd=None if tau2 is None else math.sqrt(tau2),
                    cell_logit_sd_delta=None if tau2 is None or not 0<pbar<1 else math.sqrt(tau2)/(pbar*(1-pbar)))
    def inputs(ids,key):
        L=[math.log((s+.5)/(n-s+.5)) for s,n in (per[i][key] for i in ids)]
        V=[1/(s+.5)+1/(n-s+.5) for s,n in (per[i][key] for i in ids)]
        mu=float(np.mean(L)); raw=float(np.std(L,ddof=1)); adj=math.sqrt(max(0,raw**2-float(np.mean(V))))
        return dict(J=len(ids),base_p=1/(1+math.exp(-mu)),sd_structure=adj,sd_unadjusted=raw,mean_logit=mu)
    band=[s for s in per if per[s]['in_band']]
    chi=None
    p=sum(v[0] for v in byidx.values())/sum(v[1] for v in byidx.values())
    chi=sum((v[0]-v[1]*p)**2/(v[1]*p*(1-p)) for v in byidx.values())
    from scipy import stats
    out[m]=dict(n_structures=len(per),in_band=band,out_of_band={s:per[s]['sel_share'] for s in per if s not in band},
      inband=inputs(band,'est'),all20=inputs(list(per),'est'),inband_all8=inputs(band,'all'),all20_all8=inputs(list(per),'all'),
      cell_logit_sd_median_inband=st.median([per[s]['cell_logit_sd_delta'] for s in band if per[s]['cell_logit_sd_delta'] is not None]),
      cell_prob_sd_median_inband=st.median([per[s]['cell_prob_sd'] for s in band]),
      n_cells_per_structure=sorted({per[s]['n_cells'] for s in per}),
      seeds=(len(seeds),len(set(seeds))), rate_by_sample_index={k:v[0]/v[1] for k,v in sorted(byidx.items())},
      sample_index_chi2=chi, sample_index_p=float(stats.chi2.sf(chi,7)), unparsed_share=unp[0]/unp[1], per_structure=per)
json.dump(out,open('/scratch/pabitra/physmon/m500_v2/p3/pilot_inputs_answerable.json','w'),indent=1)
for m,d in out.items():
    print(m,{k:v for k,v in d.items() if k not in('per_structure',)})
    print({s:(round(v['sel_share'],3),v['n_cells']) for s,v in d['per_structure'].items()})
