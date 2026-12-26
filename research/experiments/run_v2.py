import os; os.environ['OPENBLAS_NUM_THREADS']='1'
import sys,json,time; sys.path.insert(0,'work/exp'); from run_regions import *; import smoother2
from multiprocessing import Pool
def one(a):
    rn,ci,pi,task,seed=a; reg=getattr(regions,rn)(); D=reg['data']; known,h=reg['cases'][ci]; p=best(4)[pi]; ys=sorted(set(known+[h])); t=D[h]
    m=smoother2.Model(reg['coords'],reg['y0'],ys,np.log(D[known[0]].mean()),reg['shocks'],reg['drains'],p)
    kw={}; 
    if task=='B total known': kw=dict(total=t.sum())
    if task=='C quarter known': kw=dict(known_units=patch(len(D),seed)[0])
    o,Z=smoother2.assimilate(m,D,known,reg['sd'],M=1200,steps=4,seed=pi*17+seed,h=h,**kw); fit=max(np.abs(np.median(o[y],0)-np.log(D[y].values)).mean() for y in known)
    return a,o[h].astype(np.float32),fit
if __name__=='__main__':
    regs=sys.argv[1].split(','); T=[]
    for rn in regs:
        nc=len(getattr(regions,rn)()['cases'])
        for ci in range(nc):
            for pi in range(4):
                T+=[(rn,ci,pi,'A year hidden',0),(rn,ci,pi,'B total known',0)]+[(rn,ci,pi,'C quarter known',s) for s in range(2)]
    t0=time.time(); G={}
    with Pool(2) as P:
        for a,e,fit in P.imap_unordered(one,T): G.setdefault((a[0],a[1],a[3],a[4]),[]).append(e)
    rows=[]; rg=np.random.default_rng(0)
    for (rn,ci,task,s),L in G.items():
        reg=getattr(regions,rn)(); D=reg['data']; known,h=reg['cases'][ci]; t=D[h]; e=np.concatenate(L).astype(float)
        if task[0]=='B': e=e+np.log(t.sum()/np.exp(np.median(e,0)).sum())
        u=slice(None) if task[0]!='C' else patch(len(D),s)[1]
        ew=e+rg.normal(0,reg['sd'][h],e.shape); lo,hi=np.exp(np.percentile(ew,[10,90],axis=0)); q=np.exp(np.median(e,0)); l=np.log(t.values)
        rows.append(dict(region=reg['name'],hidden=h,task=task,method='simulation v2 (evidence corrects assumptions)',crps=crps_ens(ew[:,u],l[u]),**bench.metrics(q[u],t.values[u],lo[u],hi[u])))
    R=pd.DataFrame(rows); R.to_csv('work/exp/v2_%s.csv'%'_'.join(regs),index=False); print(round(time.time()-t0),'s'); print(R.groupby(['region','task'])[['typical_miss','total_miss','covered80','width80','crps']].mean().round(2).to_string()); print(R[R.task=='A year hidden'].pivot_table(index='region',columns='hidden',values='typical_miss').round(1).to_string())
