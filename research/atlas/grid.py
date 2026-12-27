"""Spread every region over the map: mostly even over its habitable land, more like HYDE where a region is very large; then add up by half degree"""
import numpy as np, pandas as pd, method as M
from method import *
R=pd.read_pickle(B+'atlas.pkl'); C=pd.read_pickle(B+'cells4.pkl'); C=C[C.group.isin(R.country.unique())].copy(); M.C=C; CEN=[1000,1100,1200,1300,1400,1500,1600,1700,1800]
ok=hyde(1800)>0; bi=C.base.values; lk=pd.Series(C.km2.values*ok).groupby(bi).transform('sum').values; w=np.clip(.2+.6*(np.log10(np.maximum(lk,1))-4),.1,.8); C['gl']=np.floor(C.lat*2).astype(int); C['gk']=np.floor(C.lon*2).astype(int); out=[]
P=R.pivot_table(index='region',columns='year',values='people',aggfunc='sum')
for y in CEN:
    h=hyde(y); hs=pd.Series(h).groupby(bi).transform('sum').values; e=np.where(lk>0,C.km2.values*ok/np.maximum(lk,1e-9),0); s=np.where(hs>0,(1-w)*e+w*h/np.maximum(hs,1e-9),e); v=s*pd.Series(bi).map(P[y]).values
    d=pd.DataFrame(dict(area=C.area.values,i=C.gl.values,j=C.gk.values,p=v,h=h,k=C.km2.values)).groupby(['area','i','j']).sum().reset_index(); d['year']=y; out.append(d)
G=pd.concat(out); G.to_pickle(B+'grid.pkl'); print(G.groupby('year')[['p','h']].sum().div(1e6).round(1).T.to_string()); print(len(G)//9,'half-degree cells')
