"""One method for every country. Work backwards from the best-known late count: at each older count, every region is scaled so that the old units have their old numbers;
regions that no old unit covers change like the units near them. Between two counts the share of a region moves evenly (on the log scale); before the first count it stays."""
import numpy as np, pandas as pd
A='/home/claude/night/atlas/'; B=A+'build/'; HY='/home/claude/night/data/'
C=pd.read_pickle(B+'cells2.pkl'); CO=pd.read_csv(B+'counts.csv',dtype={'scheme':str}); PA=pd.read_csv(B+'parts.csv',dtype={'scheme':str})
def hyde(y):
    f=f'hyde35/popc_{y}.npz' if y in (1000,1300,1400,1600,1700,1800) else f'hyde32/popc_{y}.npz'; v=np.nan_to_num(np.load(HY+f)['g'][C.row.values,C.col.values].astype(float)); v[v<0]=0; return v
Hy={}
def hb(y,yy=(1000,1100,1200,1300,1400,1500,1600,1700,1720,1750,1780,1800)):
    y=min(yy,key=lambda a:abs(a-y))
    if y not in Hy: Hy[y]=pd.Series(hyde(y)).groupby(C.base.values).sum()
    return Hy[y]
def hs(y):
    "HYDE of a year without its jumps: the middle one of three neighbouring centuries (as shares)"
    a=[hb(t) for t in (max(1000,y-100),y,min(1800,y+100))]; return pd.DataFrame({i:v/v.sum() for i,v in enumerate(a)}).median(axis=1)
late=hyde(1800); land=C.km2.values*(late>0); BS=pd.DataFrame(dict(h=late,l=land,lat=C.lat*land,lon=C.lon*land,base=C.base)).groupby('base').sum(); BS['lat']=np.where(BS.l>0,BS['lat']/BS.l.clip(1e-9),C.groupby('base').lat.mean().reindex(BS.index)); BS['lon']=np.where(BS.l>0,BS['lon']/BS.l.clip(1e-9),C.groupby('base').lon.mean().reindex(BS.index))
ABS={('Czechoslovakia','abs'),('Romania','abs')}
def km(a,b): return 111.2*np.hypot(a.lat.values[:,None]-b.lat.values[None],(a.lon.values[:,None]-b.lon.values[None])*np.cos(np.radians(a.lat.mean())))
class Country:
    def __init__(s,name,bases,ref=1800,hide=()):
        s.name=name; s.b=list(bases); s.i={b:k for k,b in enumerate(s.b)}; D=CO[(CO.country==name)&~CO.year.isin(hide)]; s.anch=[]
        for y in sorted(D.year.unique()):
            d=D[D.year==y]
            if name=='China' and y in (1207,1223,1290): d=d[d.scheme.str.startswith('joined')]
            for sc in d.scheme.unique():
                e=d[d.scheme==sc]; p=PA[(PA.country==name)&(PA.scheme==sc)&PA.unit.isin(e.unit)&PA.base.isin(s.i)]; un=[u for u in e.unit if u in set(p.unit)]; W=np.zeros((len(un),len(s.b))); ui={u:k for k,u in enumerate(un)}
                W[p.unit.map(ui).values,p.base.map(s.i).values]=p.weight.values; s.anch.append((y,sc,un,e.set_index('unit').value.reindex(un).values.astype(float),W))
        bs=BS.reindex(s.b); h=bs.h.fillna(0).values; l=bs.l.fillna(0).values; s.start=.5*h/h.sum()+.5*l/l.sum(); s.start=np.where(h>0,.8*h/h.sum()+.2*l/l.sum(),1e-9); s.bs=bs; s.d=km(bs,bs)
        late=[a for a in s.anch if a[0]>=1700]; k=min(range(len(s.anch)),key=lambda j:(abs(s.anch[j][0]-ref),-len(s.anch[j][2]))) if s.anch else None
        s.P={}
        if k is None: s.P[ref]=s.start; return
        order=[a for a in s.anch if a[0]<=s.anch[k][0]][::-1]; p=s.start
        fine=[a for a in s.anch if s.anch[k][0]<a[0]<=ref+60 and len(a[2])>len(s.anch[k][2])]   # a finer count soon after 1800 gives the pattern inside the few big units of the first one
        if fine: p=s.rake(min(fine,key=lambda a:a[0]),p)
        for a in order: p=s.rake(a,p); s.P[a[0]]=p
        p=s.P[s.anch[k][0]]
        for a in s.anch:
            if a[0]>s.anch[k][0]: p=s.rake(a,p); s.P[a[0]]=p
    def rake(s,a,p,ell=250.,lam=.15):
        y,sc,un,v,W=a; e=W@p; r=v/np.maximum(e,1e-15); cov=np.clip(W.sum(0),0,1); rb=np.where(cov>0,(W*r[:,None]).sum(0)/np.maximum(W.sum(0),1e-9),1.)
        if (cov<.999).any():
            xy=np.exp(-s.d/ell); own=W*p; own/=np.maximum(own.sum(1,keepdims=True),1e-15); K=xy@own.T; lr=np.log(r); g=np.average(lr,weights=v); rs=np.exp((K@lr+lam*g)/(K.sum(1)+lam)); rb=cov*rb+(1-cov)*rs
        q=p*rb
        for _ in range(30): e=W@q; f=v/np.maximum(e,1e-15); q=q*np.where(cov>0,np.exp((W*np.log(f)[:,None]).sum(0)/np.maximum(W.sum(0),1)),1.)
        return q/q.sum()
    def at(s,y):
        Y=sorted(s.P); 
        if y<=Y[0]: return s.P[Y[0]]
        if y>=Y[-1]: return s.P[Y[-1]]
        j=np.searchsorted(Y,y); a,b=Y[j-1],Y[j]; w=(y-a)/(b-a); q=np.exp((1-w)*np.log(np.maximum(s.P[a],1e-12))+w*np.log(np.maximum(s.P[b],1e-12))); return q/q.sum()
def bases(*pre,iso=None): return sorted({b for b in BS.index if b.split(':')[0] in pre})
