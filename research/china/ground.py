"""Everything on small cells (2.5 minutes): which prefecture of 1102 and of 1820 a cell belongs to, its land, HYDE, and the count of 1820 spread inside every prefecture."""
import numpy as np, pandas as pd, shapefile, shapely, pyproj, os
from shapely.geometry import shape
from hyde_corr import CORR
F=''   # folder with the HYDE arrays, e.g. hyde35/popc_1800.npz
def read(n):
    r=shapefile.Reader('zw/s/'+n,encoding='utf-8',encodingErrors='replace'); d=pd.DataFrame([list(x) for x in r.records()],columns=[x[0] for x in r.fields[1:]])
    d['geom']=[shapely.make_valid(shape(s.__geo_interface__)) for s in r.shapes()]; return d
step=1/24; LO,LA=np.meshgrid(np.arange(73+step/2,136,step),np.arange(54-step/2,17,-step)); LO,LA=LO.ravel(),LA.ravel()
crs=pyproj.CRS.from_wkt(open('zw/s/ResearchArea.prj').read()); X,Y=pyproj.Transformer.from_crs('EPSG:4326',crs,always_xy=True).transform(LO,LA)
km=(111.32*step)**2*np.cos(np.radians(LA)); row,col=((90-LA)*12).astype(int),((LO+180)*12).astype(int)
def load():
    if os.path.exists('ground.npz'): z=np.load('ground.npz'); return {k:z[k] for k in z}
    tree=shapely.STRtree(shapely.points(X,Y)); R=read('ResearchArea')
    def loc(q): o=np.full(len(X),-1); a,b=tree.query(np.array(q.geom.tolist(),dtype=object),predicate='contains'); o[b]=q.PrefID.astype(int).values[a]; return o
    def hy(f): v=np.nan_to_num(np.load(F+f)['g'][row,col].astype(float)); v[v<0]=0; return v/4
    q1,q2=R[R.YEAR=='1102AD'],R[R.YEAR=='1820AD']; g=dict(p11=loc(q1),p20=loc(q2),h1000=hy('hyde35/popc_1000.npz'),h1300=hy('hyde35/popc_1300.npz'),h1400=hy('hyde35/popc_1400.npz'),h1600=hy('hyde35/popc_1600.npz'),h1800=hy('hyde35/popc_1800.npz'),h1200=hy('hyde32/popc_1200.npz'))
    pop={int(i):CORR.get(n,float(p)) for i,n,p in zip(q2.PrefID,q2.PrefNAM,q2.POP)}; n=max(pop)+1; P=np.zeros(n); 
    for i,p in pop.items(): P[i]=p
    ok=g['p20']>=0; j=g['p20'][ok]
    for nm,w in (('c1820',g['h1800']),('c1820even',km)):
        t=np.bincount(j,w[ok],n); v=np.zeros(len(X)); v[ok]=P[j]*w[ok]/np.where(t[j]>0,t[j],1); g[nm]=v
    np.savez('ground.npz',**g); return g
