"""Two tests. 1: hide every county of 1290 or 1377 and estimate it from other years or from its neighbours. 2: give every method the county total of 1377 and let it find the pattern inside Wiltshire and four hundreds of Leicestershire, where the taxpayers of every village are known. Writes england_tests.csv."""
import os, numpy as np, pandas as pd
from scipy.spatial import cKDTree
from england_maps import leics_places, COV
D=os.environ.get('ENGLAND','./'); m=pd.read_pickle(D+'m.pkl'); E=pd.read_pickle(D+'E.pkl'); P=pd.read_pickle(D+'P.pkl'); P=P[P.x.notna()]; OA=pd.read_pickle(D+'OA.pkl'); WW=pd.read_pickle(D+'WW.pkl'); LW=pd.read_pickle(D+'LW.pkl'); rng=np.random.default_rng(11); sh=lambda v:v/v.sum()
def bridge(a,b,w): return np.exp((1-w)*np.log(sh(a))+w*np.log(sh(b)))   # shares move evenly from one year to the other
def neighbours(y):
    """leave one out: log density = level + smooth pattern in space; reach and noise from the likelihood"""
    t=np.log(m[y]/m.km2).values; n=len(t); F=np.ones((n,1)); d=np.hypot(m.x.values[:,None]-m.x.values,m.y.values[:,None]-m.y.values); best=None
    for l in (40,80,160,320):
        for r in (.02,.1,.3,1):
            Ki=np.linalg.inv(np.exp(-d/l)+10*F@F.T+r*np.eye(n)); e=Ki@t/np.diag(Ki); s2=np.mean(e**2*np.diag(Ki)); ll=np.sum(np.log(np.diag(Ki)/s2)/2)-n/2
            if best is None or ll>best[0]: best=(ll,e)
    return pd.Series(np.exp(t-best[1])*m.km2.values,m.index)
def score(real,p,N=4000):
    r,p=np.asarray(sh(real),float),np.asarray(sh(p),float); b=[]
    for _ in range(N): i=rng.integers(0,len(r),len(r)); b.append(50*abs(p[i]/p[i].sum()-r[i]/r[i].sum()).sum())
    return 50*abs(p-r).sum(),*np.quantile(b,[.05,.95])
RL=leics_places(P,LW)
def squares(county,V,hund,s=10000,town=None,off=(0,0)):
    e,d,o,v=E[E.county==county],P[P.countyName==county],OA[OA.county==county],V[V.x.notna()&(V.how!='outside')]
    if hund: t=cKDTree(RL[['x','y']].values); near=lambda q:np.isin(RL.hundred.values[t.query(q[['x','y']].values)[1]],hund); e,d,o,v=e[near(e)],d[near(d)],o[near(o)],v[v.hundred.isin(hund)]
    sq=lambda q:((q.x+off[0])//s).astype(int)*1000+((q.y+off[1])//s).astype(int); A=pd.DataFrame(dict(real=v.groupby(sq(v)).n.sum(),dom=d.groupby(sq(d)).households1086.sum(),vil=o.t.map(lambda t:.5 if t=='Hamlet' else 1.).groupby(sq(o)).sum(),even=e.groupby(sq(e)).km2.sum(),hyde=e.groupby(sq(e)).h1400.sum())).fillna(0); A=A/A.sum()
    if town:
        k=int((town[0]+off[0])//s)*1000+int((town[1]+off[1])//s)
        for c in ('dom','vil','even'): A[c]*=1-town[2]; A.loc[k,c]+=town[2]
    A['mix']=(A.dom+A.vil+A.even)/3; return A
if __name__=='__main__':
    rows=[('county',f'{y} hidden',n,*score(m[y],p)) for y,L in ((1086,[('1290 unchanged',m[1290]),('neighbours',neighbours(1086)),('HYDE 1100',m.h1100)]),(1290,[('bridge from 1086 and 1377',bridge(m[1086],m[1377],204/291)),('1377 unchanged',m[1377]),('neighbours',neighbours(1290)),('HYDE 1300',m.h1300)]),(1377,[('bridge from 1290 and 1600',bridge(m[1290],m[1600],87/310)),('1290 unchanged',m[1290]),('neighbours',neighbours(1377)),('HYDE 1400',m.h1400)])) for n,p in L]
    n=dict(mix='mix: a third each of Domesday, villages of today, even',even='spread evenly',vil='villages of today',dom='Domesday 1086',hyde='HYDE 1400')
    for c,V,h,t in (('Wiltshire',WW,None,(414500,130000,3226/43500)),('Leicestershire',LW,COV,None)):
        for s in (5000,10000,20000):
            A=squares(c,V,h,s,t); shifted=pd.concat([(50*(squares(c,V,h,s,t,(x,y))[list(n)].sub(squares(c,V,h,s,t,(x,y)).real,axis=0)).abs().sum()).rename((x,y)) for x in range(0,s,s//4) for y in range(0,s,s//4)],axis=1).mean(axis=1)
            rows+=[(f'{s//1000} km square',f'inside {c}',n[k],*score(A.real,A[k]),shifted[k]) for k in n]
    T=pd.DataFrame(rows,columns=['wrong','test','method','percent','low90','high90','mean_of_16_grids']).round(1); T.to_csv('england_tests.csv',index=False); print(T.to_string())
