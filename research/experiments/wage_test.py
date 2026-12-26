
"""Real test of one clue: English real wages (Clark, by decade) correct the country total between the county counts. No disaster is told.
Strength fixed beforehand from the literature: wages fall about 0.7 % when there are 1 % more people (Bouscasse, Nakamura, Steinsson)."""
import sys; sys.path.insert(0,'work/exp'); from run_regions import *
B={1190:3.10,1220:3.97,1250:4.23,1279:4.43,1315:4.69,1325:4.12,1348:4.81,1351:2.60,1400:2.08,1430:2.02,1450:1.90,1522:2.35,1541:2.83}
reg=regions.england(); D=reg['data']; S=D.sum()*1.0131/1e6; ys=list(S.index)
W=pd.read_csv('work/data/england_real_wages.csv'); W['real_wage_index']=pd.to_numeric(W.real_wage_index,errors='coerce'); W=W.dropna(subset=['real_wage_index']); mid=(W.year_start+5).values.astype(float); lw=np.log(W.real_wage_index.values)
def wage(y,k=1):
    s=np.convolve(np.pad(lw,(k,k),mode='edge'),np.ones(2*k+1)/(2*k+1),mode='valid') if k else lw
    return np.interp(y,mid,s)
def guess(known,h,el,k=1):
    a=max(y for y in known if y<h); b=min(y for y in known if y>h); w=(h-a)/(b-a); wa=max(a,mid[0]); line=np.log(S[a])*(1-w)+np.log(S[b])*w; return np.exp(line-(wage(h,k)-(wage(wa,k)*(1-w)+wage(b,k)*w))/el)
R=pd.DataFrame({'published':B})
for nm,el,k in (('wages, 0.7 (literature)',.7,1),('wages, 0.7, no smoothing',.7,0),('wages, 1.0',1.,1),('wages, 0.5',.5,1)): R[nm]=[guess(ys,y,el,k) for y in B]
f=shockgrowth(reg['shocks'],reg['drains']); R['simple rule']=[f(D,y,ys).sum()*1.0131/1e6 for y in B]
def line(y): a=max(k for k in ys if k<y); b=min(k for k in ys if k>y); w=(y-a)/(b-a); return S[a]*(1-w)+S[b]*w
R['straight line']=[line(y) for y in B]; R['growth line']=[np.exp(np.interp(y,ys,np.log(S))) for y in B]; R['simulation']=pd.read_csv('work/exp/england_total.csv',index_col=0).middle.reindex(R.index)
M=(R.drop(columns='published').div(R.published,axis=0)-1)*100; print(M.round(0).T.to_string()); print(pd.DataFrame({'all':M.abs().mean(),'to 1351':M.abs().loc[:1351].mean(),'1400-1541':M.abs().loc[1400:].mean()}).round(1).to_string()); M.to_csv('work/exp/wage_test.csv')
# only 1086 and 1801 known
print('only 1086 and 1801 known:'); g=[guess([1086,1801],y,.7) for y in B]; l=[np.exp(np.interp(y,[1086,1801],np.log(S[[1086,1801]]))) for y in B]; print('wages',round(np.mean([abs(a/b-1) for a,b in zip(g,B.values())])*100,1),'growth line',round(np.mean([abs(a/b-1) for a,b in zip(l,B.values())])*100,1))
# the hidden county years: total from wages, regional pattern from the neighbouring counts
for h in (1290,1377,1600,1761):
    kn=[y for y in ys if y!=h]; print(h,'true %.2f'%S[h],'wages %.2f'%guess(kn,h,.7),'growth %.2f'%np.exp(np.interp(h,kn,np.log(S[kn]))),'rule %.2f'%(f(D,h,kn).sum()*1.0131/1e6))
    gg=shockgrowth([],[])(D,h,kn); p=gg/gg.sum()*guess(kn,h,.7)/1.0131*1e6; q=f(D,h,kn); print('   county miss: wages %.1f, rule with disasters %.1f, steady growth %.1f'%tuple(bench.metrics(z,D[h])['typical_miss'] for z in (p,q,gg)))
