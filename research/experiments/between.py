"""Feed all six county counts and the disaster list, look at the years in between, compare the country total with the
national series of Broadberry et al. (their Table 6), which the simulation never saw except where a county count exists."""
import os; os.environ['OPENBLAS_NUM_THREADS']='1'
import sys; sys.path.insert(0,'work/exp'); from run_regions import *; import smoother2, json
B={1190:3.10,1220:3.97,1250:4.23,1279:4.43,1315:4.69,1325:4.12,1348:4.81,1351:2.60,1400:2.08,1430:2.02,1450:1.90,1522:2.35,1541:2.83}
reg=regions.england(); D=reg['data']; ys=sorted(set(list(range(1086,1802,5))+list(B)+list(D.columns))); E=[]
from multiprocessing import Pool
def f(i):
    m=smoother2.Model(reg['coords'],reg['y0'],ys,np.log(D[1086].mean()),reg['shocks'],reg['drains'],best(4)[i]); o,Z=smoother2.assimilate(m,D,list(D.columns),reg['sd'],M=1000,steps=4,seed=i); return np.stack([o[y] for y in ys],1).astype(np.float32)
if __name__=='__main__':
    with Pool(2) as P: E=np.concatenate(P.map(f,range(4)))
    np.savez_compressed('work/exp/england_all_years.npz',years=np.array(ys),ens=E[::4],units=np.array(D.index))
    T=np.exp(E.astype(float)).sum(2)*1.0131   # Cornwall added at its 1377-1600 average share is small; factor = 1290-1600 mean of all England / 38 counties
    q=pd.DataFrame(np.percentile(T/1e6,[10,50,90],axis=0).T,index=ys,columns=['low','middle','high']); q.to_csv('work/exp/england_total.csv')
    r=q.loc[list(B)].assign(published=list(B.values())); r['miss_%']=(r.middle/r.published-1)*100; r['inside']=(r.published>=r.low)&(r.published<=r.high); print(r.round(2).to_string()); print('mean size of miss',r['miss_%'].abs().mean().round(1),'inside range',r.inside.mean())
    S=D.sum(); L={}
    for y in B:
        a=max(k for k in S.index if k<y); b=min(k for k in S.index if k>y); w=(y-a)/(b-a); L[y]=S[a]*(1-w)+S[b]*w
    L=pd.Series(L)*1.0131/1e6; print('straight line mean miss',(100*(L/pd.Series(B)-1)).abs().mean().round(1))
    G=pd.Series({y:shockgrowth(reg['shocks'],reg['drains'])(D,y,[k for k in S.index]).sum() for y in B})*1.0131/1e6; print('growth + known disasters mean miss',(100*(G/pd.Series(B)-1)).abs().mean().round(1))
