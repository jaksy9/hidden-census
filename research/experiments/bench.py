
"""Test bench: hide one known year, guess it from the other years, score the guess."""
import numpy as np, pandas as pd
def neighbours_in_time(years,h):
    a=max([y for y in years if y<h],default=None); b=min([y for y in years if y>h],default=None); return a,b
def metrics(pred,true,lo=None,hi=None):
    p,t=np.asarray(pred,float),np.asarray(true,float); r=np.log(p/t)
    out=dict(typical_miss=np.median(np.abs(p/t-1))*100, rmsle=np.sqrt(np.mean(r**2)), total_miss=(p.sum()/t.sum()-1)*100,
             misplaced=50*np.abs(p/p.sum()-t/t.sum()).sum(), n=len(t))
    if lo is not None: out['covered80']=100*np.mean((t>=lo)&(t<=hi)); out['width80']=100*np.median(hi/lo-1)
    return out
def m_line(D,h,known,total=None):
    a,b=neighbours_in_time(known,h)
    if a is None: p=D[b].copy()
    elif b is None: p=D[a].copy()
    else: w=(h-a)/(b-a); p=D[a]*(1-w)+D[b]*w
    return p if total is None else p/p.sum()*total
def m_growth(D,h,known,total=None):
    a,b=neighbours_in_time(known,h)
    if a is None: p=D[b].copy()
    elif b is None: p=D[a].copy()
    else: w=(h-a)/(b-a); p=np.exp(np.log(D[a])*(1-w)+np.log(D[b])*w)
    return p if total is None else p/p.sum()*total
def m_nearest(D,h,known,total=None):
    a,b=neighbours_in_time(known,h)
    c=b if a is None else a if b is None else (a if h-a<=b-h else b)
    p=D[c].copy(); return p if total is None else p/p.sum()*total
SIMPLE={'straight line':m_line,'steady growth':m_growth,'nearest year':m_nearest}
def run(D,methods,hide=None,inner_only=True):
    """D: units x years, no gaps. returns one row per hidden year, method, total known or not"""
    ys=list(D.columns); rows=[]
    for h in (hide or ys):
        known=[y for y in ys if y!=h]
        if inner_only and (h==min(ys) or h==max(ys)): continue
        for k,f in methods.items():
            for tk in (False,True):
                r=f(D[known],h,known,D[h].sum() if tk else None)
                rows.append(dict(hidden=h,method=k,total_known=tk,**metrics(r,D[h])))
    return pd.DataFrame(rows)
