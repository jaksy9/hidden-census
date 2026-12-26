
"""Statistical map model (Gaussian process on log population) as a rival. Known disasters are taken out first, as in the simple rule.
Settings are fitted per case on the known counts only, with weak priors. Nothing is taken from the hidden year (task A)."""
import os; os.environ['OPENBLAS_NUM_THREADS']='2'
import sys; sys.path.insert(0,'work/exp')
from run_regions import *; from scipy.optimize import minimize; from scipy.linalg import cho_factor,cho_solve
MU=np.log([.002,120,.10,120,.10,.002]); SG=np.array([1,.7,.7,.7,.7,1.])   # regional trend sd per year, distance scale km, regional wiggle, time scale years, country wiggle, trend of single regions
def mat32(d,T): u=np.sqrt(3)*d/T; return (1+u)*np.exp(-u)
def K(p,i,t,j,s,D,t0):
    tau,L,sw,T,sn,te=np.exp(p); d=np.exp(-D[np.ix_(i,j)]/L); same=(i[:,None]==j[None,:]); tt=np.outer((t-t0),(s-t0)); m=mat32(np.abs(t[:,None]-s[None,:]),T)
    return 9.+2.25*same+(1.*d*.5)+(.02**2+tau**2*d+te**2*same)*tt+m*(sn**2+sw**2*(.7*d+.3*same))
def fit(D,i,t,y,n2,t0,sub=None):
    if sub is not None: k=np.isin(i,sub); i,t,y,n2=i[k],t[k],y[k],n2[k]
    def f(p):
        C=K(p,i,t,i,t,D,t0)+np.diag(n2)
        try: c=cho_factor(C,lower=True)
        except Exception: return 1e6
        return .5*y@cho_solve(c,y)+np.log(np.diag(c[0])).sum()+.5*(((p-MU)/SG)**2).sum()
    return minimize(f,MU,method='L-BFGS-B',options=dict(maxiter=25)).x
def pred(p,D,i,t,y,n2,j,h,t0,sdh):
    c=cho_factor(K(p,i,t,i,t,D,t0)+np.diag(n2),lower=True); s=np.full(len(j),float(h)); ks=K(p,i,t,j,s,D,t0); m=ks.T@cho_solve(c,y); V=K(p,j,s,j,s,D,t0)-ks.T@cho_solve(c,ks); return m,V+np.eye(len(j))*sdh**2
rows=[]
for reg in (regions.england(),regions.japan(),regions.ireland(),regions.sweden(),regions.denmark()):
    D=reg['data']; n=len(D); dist=histsim.dist_km(reg['coords']) ; sh,dr=reg['shocks'],reg['drains']; rng=np.random.default_rng(0)
    for known,h in reg['cases']:
        t0=np.mean(known); i=np.tile(np.arange(n),len(known)); t=np.repeat(np.array(known,float),n); y=np.concatenate([np.log(D[k].values)-cums(sh,dr,k) for k in known]); mu=y.mean(); y=y-mu; n2=np.repeat([reg['sd'][k]**2 for k in known],n).astype(float); off=mu+cums(sh,dr,h); j=np.arange(n); tr=D[h].values
        sub=rng.choice(n,300,replace=False) if n>400 else None; p=fit(dist,i,t,y,n2,t0,sub); m,V=pred(p,dist,i,t,y,n2,j,h,t0,reg['sd'][h]); m=m+off; sd=np.sqrt(np.diag(V)); q=np.exp(m)
        rows.append(dict(region=reg['name'],hidden=h,task='A year hidden',**bench.metrics(q,tr,q*np.exp(-1.2816*sd),q*np.exp(1.2816*sd))))
        w=q/q.sum(); g=np.eye(n)-np.outer(np.ones(n),w); s2=np.sqrt(np.clip(np.einsum('ij,jk,ik->i',g,V,g),0,None)); b=q/q.sum()*tr.sum(); rows.append(dict(region=reg['name'],hidden=h,task='B total known',**bench.metrics(b,tr,b*np.exp(-1.2816*s2),b*np.exp(1.2816*s2))))
        for s in range(SEEDS if n<400 else 2):
            k,u=patch(n,s); ii=np.r_[i,k]; tt=np.r_[t,np.full(len(k),float(h))]; yy=np.r_[y,np.log(tr[k])-off]; nn=np.r_[n2,np.full(len(k),reg['sd'][h]**2)]; m2,V2=pred(p,dist,ii,tt,yy,nn,u,h,t0,reg['sd'][h]); z=np.exp(m2+off); e=np.sqrt(np.diag(V2)); rows.append(dict(region=reg['name'],hidden=h,task='C quarter known',**bench.metrics(z,tr[u],z*np.exp(-1.2816*e),z*np.exp(1.2816*e))))
    print(reg['name'],'done',np.exp(p).round(4),flush=True)
R=pd.DataFrame(rows); R.to_csv('work/exp/gp_scores.csv',index=False)
print(R.groupby(['region','task','hidden'])[['typical_miss','covered80','width80']].mean().groupby(['region','task']).mean().round(1).to_string()); print(R[R.task=='A year hidden'].pivot(index='region',columns='hidden',values='typical_miss').round(1).to_string())
