"""Which memory do regional shares have? Try many rules on the hidden counts: how strongly a region goes back to its long-run place, how long a shock lasts, how much a single count can be off."""
import numpy as np, pandas as pd, itertools, pickle
from method import *
from where import MADE
import re
src=open(MADE+'tests.py',encoding='utf8').read(); exec(src[src.index('NAME='):src.index("sh=lambda")])
sh=lambda x:np.asarray(x,float)/np.sum(x); wrong=lambda t,e:50*np.abs(sh(t)-sh(e)).sum()
X=[]
for n,y,more in T:
    bs=bases(*NAME[n]); M=Country(n,bs,hide=(y,)+more); W,v,un=raw_count(n,y,bs); l=M.bs.l.fillna(0).values; l=l/l.sum()
    def pr(t): h=hs(t).reindex(bs).fillna(0).values; return np.log(.8*h/h.sum()+.2*l+1e-9)
    ys=[t for t in sorted(M.P)] if M.anch else []; X.append(dict(n=n,y=y,W=W,v=v,ys=ys,lp=np.array([np.log(np.maximum(M.P[t],1e-9)) for t in ys]).reshape(len(ys),len(bs)),m0=np.log(M.start+1e-9),mt=pr(y),mk=np.array([pr(t) for t in ys]).reshape(len(ys),len(bs)),h=W@hb(y).reindex(bs).fillna(0).values,units=un))
pickle.dump(X,open(B+'gp_cases.pkl','wb'))
def pred(c,a,tau,e,mode):
    if not c['ys']: return c['mt'] if mode else c['m0']
    t=np.array(c['ys'],float); k=lambda d:a+np.exp(-np.abs(d)/tau); K=k(t[:,None]-t[None])+e*np.eye(len(t)); w=np.linalg.solve(K,k(t-c['y'])); r=c['lp']-(c['mk'] if mode else c['m0']); return (c['mt'] if mode else c['m0'])+w@r
G=list(itertools.product((0,.5,1,2,4),(50,100,200,400,800,1600),(0,.05,.1,.2,.4),(0,1))); S=np.array([[wrong(c['v'],c['W']@np.exp(pred(c,*g))) for c in X] for g in G]); names=np.array([c['n'] for c in X]); keep=names!='Balkans'
base=np.array([wrong(c['v'],c['h']) for c in X]); w=np.array([1/np.sum(names==x) for x in names])*keep; score=(S*w).sum(1)/w.sum(); o=np.argsort(score)[:6]
print('best rules (long-run weight, years of memory, error of a count, HYDE as background of the year):'); [print('  ',G[i],round(score[i],2)) for i in o]; print('HYDE',round((base*w).sum()/w.sum(),2))
lo=np.zeros(len(X)); 
for n in set(names): k=w*(names!=n); i=np.argmin((S*k).sum(1)/k.sum()); lo[names==n]=S[i][names==n]; print(n,G[i],end='; ')
print('\nrule chosen without the country itself:',round((lo*w).sum()/w.sum(),2)); print(pd.DataFrame(dict(country=names,hidden=[c['y'] for c in X],rule=lo.round(1),best=S[o[0]].round(1),HYDE=base.round(1))).to_string(index=False))
