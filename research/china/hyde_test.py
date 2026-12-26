"""HYDE against the counts of 1102 and 1820, and how much is still wrong when the total of every prefecture is known.

Needs the data of Zheng and Wu 2026 (https://doi.org/10.6084/m9.figshare.30518417) unpacked in ./zw: data.xlsx and, in ./zw/s, the
shapefiles ResearchArea, SimulatedCountyBoundaries and CountyPointsWithPopulation. No licence is stated there, so they are not in this repo.
Usage: python3 hyde_test.py HYDE_3.5_1800.npz HYDE_3.2.1_1100.npz   (array "g", people per 5-minute cell, north first)"""
import sys, numpy as np, pandas as pd, shapefile, shapely, pyproj
from shapely.geometry import shape
CORR={'Changzhou Fu':3895772,'Nanyang Fu':2316877,'Chaozhou Fu':2180905,'Raozhou Fu':1778171,'Anqing Fu':5463416,'Quzhou Fu':1134866}   # our reading of the book, see README
def read(n):
    r=shapefile.Reader('zw/s/'+n,encoding='utf-8',encodingErrors='replace'); d=pd.DataFrame([list(x) for x in r.records()],columns=[x[0] for x in r.fields[1:]])
    d['geom']=[shapely.make_valid(shape(s.__geo_interface__)) for s in r.shapes()]; return d
R,S,P=read('ResearchArea'),read('SimulatedCountyBoundaries'),read('CountyPointsWithPopulation')
step=1/24; LO,LA=np.meshgrid(np.arange(73+step/2,136,step),np.arange(54-step/2,17,-step)); LO,LA=LO.ravel(),LA.ravel()
X,Y=pyproj.Transformer.from_crs('EPSG:4326',pyproj.CRS.from_wkt(open('zw/s/ResearchArea.prj').read()),always_xy=True).transform(LO,LA)
tree=shapely.STRtree(shapely.points(X,Y)); km=(111.32*step)**2*np.cos(np.radians(LA)); row,col=((90-LA)*12).astype(int),((LO+180)*12).astype(int)
def locate(g): o=np.full(len(X),-1); a,b=tree.query(np.array(g,dtype=object),predicate='contains'); o[b]=a; return o
def hyde(f): v=np.nan_to_num(np.load(f)['g'][row,col].astype(float)); v[v<0]=0; return v/4
def add(i,w,n): return np.bincount(i[i>=0],w[i>=0],n)
wrong=lambda t,e: 50*np.abs(t/t.sum()-e/e.sum()).sum()
h18,h11=hyde(sys.argv[1]),hyde(sys.argv[2])
for year,h in (('1102AD',h11),('1820AD',h18)):
    q=R[(R.YEAR==year)].reset_index(drop=True); i=locate(q.geom); q['a'],q['h']=add(i,km,len(q)),add(i,h,len(q)); q['n']=[CORR.get(n,p) if year=='1820AD' else p for n,p in zip(q.PrefNAM,q.POP.astype(float))]
    if year=='1102AD': q.loc[q.PrefNAM=='E Zhou','n'],q.loc[q.PrefNAM=="Yan'an Fu",'n']=96769*5,50926*5
    if year=='1820AD': R20=q.copy()
    q=q[(q.RECORDS.str.strip()=='Recorded')&(q.n>0)&(q.a>0)&~q.ProvNAM.isin(['Xinjiang','Heilongjiang','Jilin','Shengjing'])]; g=q.groupby('ProvNAM')
    print(f'\n{year[:4]}: {len(q)} prefectures, half of them wider than {np.sqrt(q.a.median()):.0f} km. People in the wrong prefecture:')
    for k,e in {'HYDE':q.h,'HYDE, provinces set right':q.h/g.h.transform('sum')*g.n.transform('sum'),'provinces right, spread evenly':q.a/g.a.transform('sum')*g.n.transform('sum'),'spread evenly over everything':q.a}.items():
        f=np.exp(np.abs(np.log((e/e.sum())/(q.n/q.n.sum())))); print(f'  {k:32s}{wrong(q.n,e):5.1f} %   off by more than 2 times: {(f>2).mean()*100:.0f} %')
T=pd.read_excel('zw/data.xlsx',sheet_name='TestData_1820AD'); S=S[S.YEAR=='1820AD'].reset_index(drop=True); i=locate(S.geom); k=T.CountyID.map(dict(zip(S.CountyID.astype(int),range(len(S))))).values
T['a'],T['h'],T['one']=add(i,km,len(S))[k],add(i,h18,len(S))[k],1.0; P=P[P.YEAR=='1820AD']; T['terrain']=T.CountyID.map(dict(zip(P.CountyID.astype(int),P.CountyPOP_.astype(float))))
T['prov']=T.PrefID.map(dict(zip(R20.PrefID.astype(int),R20.ProvNAM))); g=T.groupby('PrefID'); G=T.groupby('prov'); t=T.POP1820.values
inside=lambda c: T[c]/g[c].transform('sum')*g.POP1820.transform('sum')
pos=dict(zip(k,range(len(k)))); s=np.isin(i,k); j=np.array([pos[z] for z in i[s]]); w=km[s]/T.a.values[j]
def block(v,deg): u,z=np.unique((np.floor(LA[s]/deg)*10000+np.floor(LO[s]/deg)).astype(int),return_inverse=True); return np.bincount(z,v[j]*w)
print(f'\nInside {T.PrefID.nunique()} prefectures with {len(T)} counted counties, about 1820. People in the wrong county | 56 km block | 111 km block:')
for n,e in {'HYDE':T.h,'province totals, spread evenly':T.a/G.a.transform('sum')*G.POP1820.transform('sum'),'province totals, HYDE inside':T.h/G.h.transform('sum')*G.POP1820.transform('sum'),'prefecture totals, spread evenly':inside('a'),
            'prefecture totals, every county the same':inside('one'),'prefecture totals, terrain (Zheng and Wu)':inside('terrain'),'prefecture totals, HYDE inside':inside('h')}.items():
    e=np.nan_to_num(np.asarray(e,float)); print(f'  {n:42s}{wrong(t,e):5.1f} | {wrong(block(t,.5),block(e,.5)):5.1f} | {wrong(block(t,1.),block(e,1.)):5.1f}')
