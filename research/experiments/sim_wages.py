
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
def assim(model,extra,M=1000,steps=4,seed=0,tsd=.10,shared=.05):
    rng=np.random.default_rng(seed); Z=model.prior(M,rng); known=list(D.columns); n=len(D)
    val=np.concatenate([np.log(D[y].values) for y in known]+[[np.log(WT[y]*1e6/1.0131) for y in extra]]); m=len(val); C=np.zeros((m,m)); i=0
    for y in known: s_=reg['sd'][y]; C[i:i+n,i:i+n]=np.eye(n)*s_**2+(shared*min(1,s_/.1))**2; i+=n
    for y in extra: C[i,i]=tsd**2; i+=1
    Lr=np.linalg.cholesky(C+1e-9*np.eye(m)); obs=lambda o: np.concatenate([o[y] for y in known]+[np.log(np.exp(o[y]).sum(1,keepdims=True)) for y in extra],1)
    for k in range(steps):
        O=obs(model.run(Z)); dO=O-O.mean(0); dZ=Z-Z.mean(0); K=np.linalg.solve(dO.T@dO/(M-1)+steps*C,(dO.T@dZ)/(M-1)); Z=Z+(val+np.sqrt(steps)*rng.standard_normal((M,m))@Lr.T-O)@K
    return model.run(Z)
def job(a):
    global GS
    extra,i,GS,tsd,shk=a; m=Open(reg['coords'],reg['y0'],ys,np.log(D[1086].mean()),reg['shocks'] if shk else [],reg['drains'] if shk else [],best(4)[i]); o=assim(m,extra,seed=i,tsd=tsd); return np.stack([np.exp(o[y]).sum(1) for y in B],1)*1.0131/1e6
from multiprocessing import Pool

W=pd.read_csv('work/data/england_real_wages.csv'); lw=np.convolve(np.pad(np.log(W.real_wage_index.astype(float).values),(1,1),mode='edge'),np.ones(3)/3,mode='valid'); mid=W.year_start.values+5.
Sx=D.sum()*1.0131/1e6; kn=list(D.columns)
def wt(h):
    a=max(y for y in kn if y<=h); b=min(y for y in kn if y>=h)
    if a==b: return Sx[a]
    w=(h-a)/(b-a); f=lambda y: np.interp(max(y,mid[0]),mid,lw); return float(np.exp(np.log(Sx[a])*(1-w)+np.log(Sx[b])*w-(f(h)-f(a)*(1-w)-f(b)*w)/.7))
WT={y:wt(y) for y in WY}
if __name__=='__main__':
    lab=[('sim + wages (error 20 %), disasters told',WY,.004,.20,1),('sim + wages (error 10 %), disasters told',WY,.004,.10,1),('sim + wages (error 10 %), no disasters told',WY,.004,.10,0)]
    jobs=[(e,i,g,t,k) for (_,e,g,t,k) in lab for i in range(4)]
    with Pool(2) as P: R=P.map(job,jobs)
    rows=[]
    for k,(n,*_) in enumerate(lab):
        T=np.concatenate(R[4*k:4*k+4]); q=np.percentile(T,[10,50,90],axis=0)
        for j,y in enumerate(B): rows.append(dict(run=n,year=y,low=q[0,j],middle=q[1,j],high=q[2,j],published=B[y],miss=100*(q[1,j]/B[y]-1),inside=q[0,j]<=B[y]<=q[2,j]))
    r=pd.DataFrame(rows); r.to_csv('work/exp/sim_wages.csv',index=False); print(r.pivot(index='run',columns='year',values='miss').round(0).to_string())
    r['late']=np.where(r.year>=1400,'1400-1541','to 1351'); print(r.groupby(['run','late']).agg(miss=('miss',lambda v:v.abs().mean()),inside=('inside','mean')).round(2).to_string()); print(r.groupby('run').miss.agg(lambda v:v.abs().mean()).round(1).to_string())
