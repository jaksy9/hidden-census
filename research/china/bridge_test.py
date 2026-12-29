"""Can we bridge the years between two counts? Hide 1290 (south) and 1207 (north), estimate them from 1102 and 1820, and check inside the gap with 1393 and 1461.
Needs what hyde_test.py needs, HYDE 3.5 for 1300, 1400, 1800 and HYDE 3.2.1 for 1200 (paths in ground.py), pages.db, counts.csv, ming_counties_1820.csv (from ming_place.py) and ming_placed.pkl (from ming_seats.py)."""
import os, re, numpy as np, pandas as pd, pyproj
from scipy.spatial import cKDTree
import ground
from units import Y1290, Y1207
from hyde_corr import CORR
from older_books import plain, g as page, v as val, N as NUM
G=ground.load(); km=ground.km; C=pd.read_csv('counts.csv'); R=ground.read('ResearchArea'); R11,R20=R[R.YEAR=='1102AD'],R[R.YEAR=='1820AD']
b11={int(i):float(p)/5 for i,p,r in zip(R11.PrefID,R11.POP,R11.RECORDS) if r.strip()=='Recorded'}; b11[122],b11[282]=96769,50926   # two slips of their table, see README
sh=lambda x: x/x.sum(); wrong=lambda t,e: 50*np.abs(sh(np.asarray(t,float))-sh(np.asarray(e,float))).sum()
def bridge(p,q,w): return np.exp((1-w)*np.log(sh(p))+w*np.log(sh(q)))
def table(D,book):
    T=C[C.book==book]; o=[]
    for r,l in D.items():
        for u,i in l:
            i=i if isinstance(i,tuple) else (i,); m=np.isin(G['p11'],i); o.append(dict(region=r,unit=u,count=sum(T[T.unit==x].households.iloc[0] for x in u.split()),c1102=sum(b11.get(z,0) for z in i),c1820=G['c1820'][m].sum(),land=km[m].sum(),**{h:G[h][m].sum() for h in('h1200','h1300','h1400')}))
    return pd.DataFrame(o)
S,N=table(Y1290,'元史 地理志'),table(Y1207,'金史 地理志')
out=[]
def score(test,t,E,seed=0):
    rng=np.random.default_rng(seed); t=np.asarray(t,float); B=[rng.integers(0,len(t),len(t)) for _ in range(2000)]; print(f'\n{test}: {len(t)} units')
    for n,e in E.items():
        e=np.asarray(e,float); f=np.exp(np.abs(np.log(sh(e)/sh(t)))); r=np.log(sh(t)/sh(e)); r-=np.median(r); s=[wrong(t[k],e[k]) for k in B]; lo,hi=np.percentile(s,[5,95])
        print(f'  {n:34s}{wrong(t,e):5.1f} % ({lo:.0f} to {hi:.0f})   off by more than 2 times: {(f>2).mean()*100:3.0f} %   80 % within a factor of {np.exp(np.quantile(np.abs(r),.8)):.1f}'); out.append((test,len(t),n,round(wrong(t,e),1),round(lo,1),round(hi,1),round((f>2).mean()*100),round(float(np.exp(np.quantile(np.abs(r),.8))),2)))
def four(d,y,h): return {'bridge':bridge(d.c1102,d.c1820,(y-1102)/718),'first count, nothing changes':d.c1102,'only 1820':d.c1820,'HYDE':d[h],'spread evenly':d.land}
score('1290, south',S['count'],four(S,1290,'h1300')); Z=S[S.region!='Sichuan']; score('1290, south without Sichuan',Z['count'],four(Z,1290,'h1300')); score('1207, north',N['count'],four(N,1207,'h1200'))
# --- 1461: li of every county, in its prefecture of 1820 (ming_place.py) and in that of 1102. The latter follows from where its seat lies (ming_placed.pkl from ming_seats.py), if the seat was found by its name and in the right prefecture of 1820. The others go with most of the li of their prefecture of 1820
M=pd.read_csv('ming_counties_1820.csv'); M['p20']=M.PrefID; seat=pd.read_pickle('ming_placed.pkl'); seat=seat[seat.name!='汾陽縣'].reset_index(drop=True); found=(M.kind=='county')&~M.county.isin(['慶雲縣','平度州','泰順縣','滑縣','建水縣','和曲州'])   # an earlier reading of the book had missed these six and all land that a prefecture ruled itself
assert (M.li[found].values==seat.li.values).all() and (M.chapter[found].values==seat.chapter.values).all()
def at(layer):
    X,Y=pyproj.Transformer.from_crs('EPSG:4497' if not os.path.exists('zw/s/CountyPointsWithPopulation.prj') else pyproj.CRS.from_wkt(open('zw/s/CountyPointsWithPopulation.prj').read()),ground.crs,always_xy=True).transform(seat.x.fillna(0).values,seat.y.fillna(0).values)
    c=np.flatnonzero(G[layer]>=0); d,i=cKDTree(np.c_[ground.X,ground.Y][c]).query(np.nan_to_num(np.c_[X,Y],posinf=0,neginf=0)); return np.where((d<30000)&(seat.how=='name'),G[layer][c[i]],-1)
M.loc[found,'p11'],M.loc[found,'s20']=at('p11'),at('p20'); M.loc[M.s20!=M.p20,'p11']=np.nan; most=M.dropna(subset=['p11']).groupby(['p20','p11']).li.sum().reset_index().sort_values('li').drop_duplicates('p20',keep='last').set_index('p20').p11; M['p11']=M.p11.fillna(M.p20.map(most)).fillna(-1).astype(int)
P={'北直隸':(1,5),'南直隸':(6,18),'山西':(19,21),'山東':(22,25),'河南':(26,31),'陝西':(32,37),'浙江':(38,48),'江西':(49,58),'湖廣':(59,66),'四川':(67,73),'福建':(74,78),'廣東':(79,82),'廣西':(83,85),'雲南':(86,87),'貴州':(88,88)}
M['prov']=M.chapter.map({c:p for p,(a,b) in P.items() for c in range(a,b+1)}); li=M.groupby('prov').li.sum()
# --- 1393: real counts, southern capital region by prefecture, the rest by province
Lf=M[M.chapter<=18].groupby('ming_prefecture').li.sum(); m93=C[(C.book=='明史 地理志')&(C.year==1393)].set_index('unit').households; s=S.set_index('unit')
U={'應天府':'集慶路','鳳陽府':'安豐路','蘇州府':'平江路','常州府':'常州路 江陰州','鎮江府':'鎮江路','揚州府':'揚州路','淮安府':'淮安路','廬州府':'廬州路','安慶府':'安慶路','太平府':'太平路','寧國府':'寧國路','池州府':'池州路','徽州府':'徽州路','廣德州':'廣德路'}
A=pd.DataFrame([dict(unit=u,count=m93[u],c1290=s['count'][w],c1820=s.c1820[w],h1400=s.h1400[w],land=s.land[w],li=Lf[u]) for u,w in U.items()]); m=G['p20']==int(R20[R20.PrefNAM=='Songjiang Fu'].PrefID.iloc[0]); A.loc[len(A)]=['松江府',m93['松江府'],163931,G['c1820'][m].sum(),G['h1400'][m].sum(),km[m].sum(),Lf['松江府']]
w=103/530; score('1393, southern capital region',A['count'],{'bridge':bridge(A.c1290,A.c1820,w),'first count, nothing changes':A.c1290,'only 1820':A.c1820,'HYDE':A.h1400,'spread evenly':A.land,'county values of 1461':A.li})
K={'南直隸':int(m93.sum())}
for ch in range(40,47):
    for x in re.finditer('洪武二十六年?[，]?年?編戶'+NUM+'(?:有奇)?[，]口'+NUM,plain(page(f'明史/卷{ch}'))): K.setdefault(ch,[]).append(val(x[1])[0])
K.update({'北直隸':K[40][0],'山東':K[41][0],'山西':K[41][1],'河南':K[42][0],'陝西':K[42][1],'四川':K[43][0],'江西':K[43][1],'湖廣':K[44][0],'浙江':K[44][1],'福建':K[45][0],'廣東':K[45][1],'廣西':K[45][2]}); K={k:v for k,v in K.items() if isinstance(k,str)}
Q={'北直隸':['Zhili'],'南直隸':['Jiangsu','Anhui'],'山東':['Shandong'],'山西':['Shanxi'],'河南':['Henan'],'陝西':['Shaanxi','Gansu'],'四川':['Sichuan'],'江西':['Jiangxi'],'湖廣':['Hubei','Hunan'],'浙江':['Zhejiang'],'福建':['Fujian'],'廣東':['Guangdong'],'廣西':['Guangxi']}
D=[]; own={}
for p,l in Q.items():
    ids=R20[R20.ProvNAM.isin([x+' Prov.' for x in l])].PrefID.astype(int).tolist(); own.update({i:p for i in ids}); m=np.isin(G['p20'],ids); D.append((p,K[p],li[p],G['c1820'][m].sum(),G['h1400'][m].sum(),km[m].sum()))
D=pd.DataFrame(D,columns=['unit','count','li','c1820','h1400','land']); score('1393, 13 provinces',D['count'],{'only 1820':D.c1820,'HYDE':D.h1400,'spread evenly':D.land,'county values of 1461':D.li})
u11={z:u for l in Y1290.values() for u,i in l for z in (i if isinstance(i,tuple) else (i,))}; M['u']=M.p11.map(u11); S['li']=S.unit.map(M.groupby('u').li.sum()); S['prov']=S.unit.map(M.dropna(subset=['u']).groupby('u').prov.agg(lambda x:x.mode()[0]))
S['y1393']=S.li/S.prov.map(li)*S.prov.map(K); print('\nno county value:',S.unit[S.y1393.isna()].tolist()); T=S.dropna(subset=['y1393']).reset_index(drop=True); score('1393, south, against the county values',T.y1393,{'bridge':bridge(T['count'],T.c1820,101/530),'first count, nothing changes':T['count'],'only 1820':T.c1820,'HYDE':T.h1400,'spread evenly':T.land})
# --- a picture of about 1393: provinces as counted in 1393, inside them the county values of 1461
M['hh']=M.li/M.prov.map(li)*M.prov.map(K); O=R20[['PrefID','ProvNAM','PrefNAM']].copy(); O['PrefID']=O.PrefID.astype(int); O['households_1393']=O.PrefID.map(M.dropna(subset=['hh']).groupby('p20').hh.sum()); n=int(max(O.PrefID))+1; k=G['p20']>=0
O['land_km2']=O.PrefID.map(pd.Series(np.bincount(G['p20'][k],km[k],n))); O['hyde_1400']=O.PrefID.map(pd.Series(np.bincount(G['p20'][k],G['h1400'][k],n))); O=O[O.PrefID.isin(own)&(O.land_km2>0)]; O.round(1).to_csv('china_1393.csv',index=False); q=O.dropna(); print('\nabout 1393:',len(q),'prefectures of 1820,',round(q.households_1393.sum()/1e6,2),'million households; HYDE 1400 in the wrong prefecture',round(wrong(q.households_1393,q.hyde_1400),1),'%')
pd.DataFrame(out,columns=['test','units','method','wrong_place_percent','low','high','off_by_more_than_2_percent','factor_80']).to_csv('bridge_scores.csv',index=False)
S.rename(columns={'count':'households_1290','c1102':'households_1102','c1820':'people_1820','y1393':'households_1393'}).drop(columns=['h1200']).round(1).to_csv('south_1290.csv',index=False); N.rename(columns={'count':'households_1207','c1102':'households_1102','c1820':'people_1820'}).drop(columns=['h1300','h1400']).round(1).to_csv('north_1207.csv',index=False)
