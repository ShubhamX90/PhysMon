import json,glob,os
O='/home/pabitra/PhysMons/results/stage15/g1_power/attempt_20261231_pilot_variance'
KS=(8,12,16,24,32,40)
def row(g,J,k,om=0.2):
    r={x['world']:x['rules']['B'] for x in g if x['J']==J and x['k']==k and x['omega']==om and x['omega_ph']==0}
    fd=max(r[w]['p_any_disagree'] for w in ('W0','W1','W3','W5'))
    return (r['W0']['p_correct'],r['W2']['p_correct'],r['W4']['p_correct'],r['W2']['p_demonstrated_relevant'],r['W4']['p_demonstrated_relevant'],fd)
def mink(g,J,om,dem=False):
    for k in KS:
        c0,f2,f4,d2,d4,fd=row(g,J,k,om)
        a,b=(d2,d4) if dem else (f2,f4)
        if c0>=.8 and a>=.8 and b>=.8 and fd<=.05: return k
old=json.load(open('/home/pabitra/PhysMons/results/stage15/g1_power/attempt_20261114/summary.json'))['grid']
runs=[('OLD 0.58/sd1.0',[x for x in old if x['baseline']=='default_0.58'])]
runs+=[(os.path.basename(os.path.dirname(p)),json.load(open(p))['grid']) for p in sorted(glob.glob(O+'/*/summary.json'))]
for n,g in runs:
    c=g[0]
    print(f"\n== {n} base_p={c['baseline_p']:.3f}")
    print(' smallest k (flag/demonstrated) at omega .2: '+'; '.join(f"J={J}: {mink(g,J,.2)}/{mink(g,J,.2,True)}" for J in (24,30,40,60)))
    print(' omega .1, J=40:',mink(g,40,.1),mink(g,40,.1,True))
    print('  J=40 k: corrW0 flagW2 flagW4 demW2 demW4 falseDis')
    for k in KS: print('  %2d '%k+' '.join('%.3f'%v for v in row(g,40,k)))
    print('  J=30 k=24:',' '.join('%.3f'%v for v in row(g,30,24)))
