"""Score simple methods and the group simulation on all regions. Simulation settings were chosen on England only."""
import os; os.environ['OPENBLAS_NUM_THREADS']='2'
import sys, json; sys.path.insert(0,'work/exp')
import numpy as np, pandas as pd, histsim, bench, regions; from dev import crps_ens
FR=.25; SEEDS=6
def cums(sh,dr,t):
    s=sum(np.log(1-m) for (y,m,sd,w) in sh if y<t)
    for (a,b,m,sd) in dr:
        e=min(max(t-a,0),b-a); s-=m*(e-e*e/(2*(b-a)))
    return s
def shockgrowth(sh,dr):
    def f(D,h,known,total=None):
        a,b=bench.neighbours_in_time(known,h); S={y:cums(sh,dr,y) for y in (a,b,h)}
        g=(np.log(D[b]/D[a])-(S[b]-S[a]))/(b-a); p=D[a]*np.exp(g*(h-a)+S[h]-S[a]); return p if total is None else p/p.sum()*total
    return f
def patch(n,s): 
    k=np.sort(np.random.default_rng(100+s).choice(n,max(3,int(round(FR*n))),replace=False)); return k,np.setdiff1d(np.arange(n),k)
def simple(reg):
    D=reg['data']; rows=[]; M=dict(bench.SIMPLE); M['growth + known disasters']=shockgrowth(reg['shocks'],reg['drains'])
    for known,h in reg['cases']:
        for k,f in M.items():
            K=D[known]; t=D[h]
            rows.append(dict(region=reg['name'],hidden=h,task='A year hidden',method=k,**bench.metrics(f(K,h,known),t)))
            rows.append(dict(region=reg['name'],hidden=h,task='B total known',method=k,**bench.metrics(f(K,h,known,t.sum()),t)))
            for s in range(SEEDS):
                q,u=patch(len(D),s); p=f(K,h,known).values; p=p*np.exp(np.mean(np.log(t.values[q]/p[q])))
                rows.append(dict(region=reg['name'],hidden=h,task='C quarter known',method=k,**bench.metrics(p[u],t.values[u])))
    return pd.DataFrame(rows)
def makesim(reg,plist,M=1000,seed=5,shocks=None,drains=None):
    D=reg['data']; ys=sorted({y for k,h in reg['cases'] for y in k+[h]}); st=np.log(D[ys[0]].mean())*np.ones(len(D))
    S=[histsim.simulate(reg['coords'],reg['y0'],max(ys),ys,st,reg['shocks'] if shocks is None else shocks,reg['drains'] if drains is None else drains,M=M,seed=seed+i,p=p) for i,p in enumerate(plist)]
    return {y:np.concatenate([s[y] for s in S]) for y in ys}
def simscore(reg,sim,label,infl=1.0):
    D=reg['data']; rows=[]
    for known,h in reg['cases']:
        t=D[h]; l=np.log(t.values); 
        def add(task,q,lo,hi,ens,u=slice(None)):
            rows.append(dict(region=reg['name'],hidden=h,task=task,method=label,crps=crps_ens(ens[:,u],l[u]),**bench.metrics(q[u],t.values[u],lo[u],hi[u])))
        add('A year hidden',*histsim.estimate(sim,D,h,known,reg['sd']))
        q,lo,hi,e=histsim.estimate(sim,D,h,known,reg['sd'],total=t.sum()); c=t.sum()/q.sum(); add('B total known',q*c,lo*c,hi*c,e+np.log(c))
        for s in range(SEEDS):
            k,u=patch(len(D),s); q,lo,hi,e=histsim.estimate(sim,D,h,known,reg['sd'],known_units=k); add('C quarter known',q,lo,hi,e,u)
    return pd.DataFrame(rows)
def best(n=12):
    T=json.load(open('work/exp/tune_england.json')); T.sort(key=lambda r:r['crps']); return [t['p'] for t in T[:n]]
if __name__=='__main__':
    out=[]
    for reg in (regions.england(),regions.japan(),regions.ireland()):
        out+= [simple(reg), simscore(reg,makesim(reg,best()),'group simulation')]
        ns=[] ; out.append(simscore(reg,makesim(reg,best(),shocks=[],drains=[]),'group simulation, no disasters given'))
    R=pd.concat(out); R.to_csv('work/exp/regions_scores.csv',index=False)
    g=R.groupby(['region','task','method','hidden']).typical_miss.mean().groupby(['region','task','method']).mean().unstack('method').round(1)
    pd.set_option('display.width',250); print(g.T.to_string())
    print(R[R.method.str.startswith('group')].groupby(['region','task','method'])[['covered80','width80','crps','total_miss']].mean().round(2).to_string())
    print(R[R.task=='A year hidden'].pivot_table(index=['region','method'],columns='hidden',values='typical_miss').round(1).to_string())
