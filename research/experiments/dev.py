
import sys; sys.path.insert(0,'work/exp')
import numpy as np, pandas as pd, histsim, bench, os
os.environ['OPENBLAS_NUM_THREADS']='1'
def crps_ens(ens,y):   # ensemble CRPS on log population, mean over units
    e=np.sort(ens,0); M=len(e); i=np.arange(1,M+1)[:,None]
    return np.mean(np.abs(e-y).mean(0)-((2*i-M-1)*e).sum(0)/(M*M))
def score_region(D,co,y0,y1,shocks,drains,sd,hides,p,M=1500,seed=1,frac=.25,seeds=2,known_sets=None,full=False):
    ys=list(D.columns); start=np.log(D[ys[0]].mean())*np.ones(len(D))
    sim=histsim.simulate(co,y0,y1,ys,start,shocks,drains,M=M,seed=seed,p=p); rows=[]
    for h in hides:
        known=[y for y in ys if y!=h] if known_sets is None else known_sets[h]
        ly=np.log(D[h].values)
        q,lo,hi,ens=histsim.estimate(sim,D,h,known,sd); rows.append(dict(task='T1',hidden=h,crps=crps_ens(ens,ly),**bench.metrics(q,D[h],lo,hi)))
        q,lo,hi,ens=histsim.estimate(sim,D,h,known,sd,total=D[h].sum()); rows.append(dict(task='T2',hidden=h,crps=crps_ens(ens,ly),**bench.metrics(q,D[h],lo,hi)))
        for s in range(seeds):
            rg=np.random.default_rng(100+s); k=np.sort(rg.choice(len(D),max(3,int(round(frac*len(D)))),replace=False)); u=np.setdiff1d(np.arange(len(D)),k)
            q,lo,hi,ens=histsim.estimate(sim,D,h,known,sd,known_units=k); rows.append(dict(task='T3',hidden=h,crps=crps_ens(ens[:,u],ly[u]),**bench.metrics(q[u],D[h].values[u],lo[u],hi[u])))
    return pd.DataFrame(rows)
def draw(rg):
    return dict(L=float(np.exp(rg.uniform(np.log(50),np.log(400)))),k_nat_slope=(rg.uniform(0,.35),rg.uniform(.1,.35)),k_nat_rw=rg.uniform(.08,.5),k_unit_slope=rg.uniform(.04,.3),k_unit_rw=rg.uniform(.04,.4),x0=(rg.uniform(.6,1.0),.15),rmax_sd=rg.uniform(.15,.5),mig=(0.,rg.uniform(.002,.04)),shock_unit_sd=rg.uniform(.15,.8))
