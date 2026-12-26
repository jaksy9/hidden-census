
import os; os.environ['OPENBLAS_NUM_THREADS']='1'
import sys; sys.path.insert(0,'work/exp'); from run_regions import *; import smoother2
class Open(smoother2.Model):
    '''adds a surprise to yearly growth, one per 25-year block, shared by the country (sd GS per year)'''
    def __init__(s,*a,**k):
        super().__init__(*a,**k); s.base=s.dim; s.dim+=s.nb
    def run(s,Z):
        G=Z[:,s.base:]*GS; old=smoother2.growth; M=len(Z); st={'y':s.y0}
        def g(x):
            b=(st['y']-s.y0)//s.block; st['y']+=1; return old(x)+G[:,[b]]
        smoother2.growth=g
        try: return super().run(Z)
        finally: smoother2.growth=old
B={1190:3.10,1220:3.97,1250:4.23,1279:4.43,1315:4.69,1325:4.12,1348:4.81,1351:2.60,1400:2.08,1430:2.02,1450:1.90,1522:2.35,1541:2.83}
reg=regions.england(); D=reg['data']; WY=list(range(1225,1800,25)); ys=sorted(set(list(D.columns)+list(B)+WY))

W=pd.read_csv('work/data/england_real_wages.csv'); lw=np.convolve(np.pad(np.log(W.real_wage_index.astype(float).values),(1,1),mode='edge'),np.ones(3)/3,mode='valid'); mid=W.year_start.values+5.
Sx=D.sum(); allk=list(D.columns)
def wt(h,kn):
    a=max(y for y in kn if y<=h); b=min(y for y in kn if y>=h)
    if a==b: return Sx[a]
    w=(h-a)/(b-a); f=lambda y: np.interp(max(y,mid[0]),mid,lw); return float(np.exp(np.log(Sx[a])*(1-w)+np.log(Sx[b])*w-(f(h)-f(a)*(1-w)-f(b)*w)/.7))
def job(a):
    global GS
    h,tsd,shk,i=a; GS=.004; kn=[y for y in allk if y!=h]; ex=sorted(set(WY+[h])) if tsd else []
    m=Open(reg['coords'],reg['y0'],sorted(set(allk+WY+[h])),np.log(D[1086].mean()),reg['shocks'] if shk else [],reg['drains'] if shk else [],best(4)[i])
    rng=np.random.default_rng(i); M=1000; steps=4; Z=m.prior(M,rng); n=len(D); val=np.concatenate([np.log(D[y].values) for y in kn]+[[np.log(wt(y,kn)) for y in ex]]); q=len(val); C=np.zeros((q,q)); c=0
    for y in kn: s_=reg['sd'][y]; C[c:c+n,c:c+n]=np.eye(n)*s_**2+(.05*min(1,s_/.1))**2; c+=n
    for y in ex: C[c,c]=tsd**2; c+=1
    Lr=np.linalg.cholesky(C+1e-9*np.eye(q)); obs=lambda o: np.concatenate([o[y] for y in kn]+([np.stack([np.log(np.exp(o[y]).sum(1)) for y in ex],1)] if ex else []),1)
    for k in range(steps):
        O=obs(m.run(Z)); dO=O-O.mean(0); dZ=Z-Z.mean(0); K=np.linalg.solve(dO.T@dO/(M-1)+steps*C,(dO.T@dZ)/(M-1)); Z=Z+(val+np.sqrt(steps)*rng.standard_normal((M,q))@Lr.T-O)@K
    return m.run(Z)[h]
from multiprocessing import Pool
if __name__=='__main__':
    H=(1290,1377,1600,1761); L=[('no wages, disasters told',None,1),('wages 20 %, disasters told',.20,1),('wages 10 %, disasters told',.10,1),('wages 10 %, no disasters told',.10,0)]
    jobs=[(h,t,k,i) for (_,t,k) in L for h in H for i in range(4)]
    with Pool(2) as P: R=P.map(job,jobs,chunksize=1)
    rows=[]; c=0
    for (n,t,k) in L:
        for h in H:
            e=np.concatenate(R[c:c+4]); c+=4; e=e+np.random.default_rng(1).standard_normal(e.shape)*reg['sd'][h]; q=np.exp(np.percentile(e,[10,50,90],axis=0)); rows.append(dict(run=n,hidden=h,**bench.metrics(q[1],D[h].values,q[0],q[2])))
    r=pd.DataFrame(rows); r.to_csv('work/exp/sim_wages_county.csv',index=False); print(r.pivot(index='run',columns='hidden',values='typical_miss').round(1).assign(mean=lambda d:d.mean(axis=1).round(1)).to_string()); print(r.pivot(index='run',columns='hidden',values='total_miss').round(0).to_string()); print(r.groupby('run')[['covered80','width80']].mean().round(0).to_string())
