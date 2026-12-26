"""How far apart may regional counts lie? Real data, five countries, all combinations of known-hidden-known years."""
import sys,itertools; sys.path.insert(0,'work/exp'); from run_regions import *
E_=pd.read_csv('work/data/england_counties.csv',index_col=0); E_.columns=[int(c) for c in E_.columns]
R={r['name']:r for r in (regions.england(),regions.japan(),regions.ireland(),regions.sweden(),regions.denmark())}; R['England']['data']=E_.drop('Cornwall').astype(float)
rows=[]
for nm,r in R.items():
    D=r['data']; f=shockgrowth(r['shocks'],r['drains'])
    for a,h,b in itertools.combinations(D.columns,3):
        K=D[[a,b]]; t=D[h]; g=bench.m_growth(K,h,[a,b]); d=f(K,h,[a,b]); tot=t.sum()
        s=lambda p:100*np.median(np.abs(p/p.sum()*tot/t-1)); u=lambda p:100*np.median(np.abs(p/t-1)); edge=min(h-a,b-h)
        rows.append(dict(region=nm,a=a,h=h,b=b,gap=b-a,edge=edge,growth=u(g),disaster=u(d),pattern=s(g),misplaced=bench.metrics(g,t)['misplaced'],nearest=s(D[a] if h-a<b-h else D[b])))
T=pd.DataFrame(rows); T.to_csv('work/exp/gap_scores.csv',index=False); T['band']=pd.cut(T.gap,[0,15,30,50,80,120,200,300,500,800])
print(T.groupby('band',observed=True)[['growth','disaster','pattern','misplaced']].median().round(1).join(T.groupby('band',observed=True).size().rename('cases')).to_string())
print(T.pivot_table(index='band',columns='region',values='pattern',aggfunc='median',observed=True).round(1).to_string())
x=T[T.region!='England']; import numpy as np
for nm in ('Japan','Ireland','Sweden','Denmark'):
    q=T[T.region==nm]; m=np.polyfit(np.log(q.gap),np.log(q.pattern.clip(lower=.2)),1); print(nm,'pattern error at gap 25/50/100 years:',[round(float(np.exp(np.polyval(m,np.log(g)))),1) for g in (25,50,100)])
