"""How wide must the ranges be? The spread of the misses on the hidden counts, as a function of what the rule itself expects, then checked on countries left out."""
import numpy as np, pandas as pd, pickle
from scipy.optimize import minimize
X=pickle.load(open('/home/claude/night/atlas/build/gp_cases.pkl','rb')); a,tau=2.,400.
rows=[]
for c in X:
    t=np.array(c['ys'],float); k=lambda d:a+np.exp(-np.abs(d)/tau); W,v=c['W'],c['v']
    if len(t): K=k(t[:,None]-t[None])+1e-9*np.eye(len(t)); w=np.linalg.solve(K,k(t-c['y'])); p=np.exp(c['mt']+w@(c['lp']-c['mk'])); g=a+1-w@k(t-c['y'])
    else: p=np.exp(c['mt']); g=a+1.
    e=W@p; s=v/v.sum(); q=e/e.sum(); h=c['h']/c['h'].sum(); rows+=[(c['n'],c['y'],g,s_,np.log(s_/q_),np.log(s_/max(h_,1e-6))) for s_,q_,h_ in zip(s,q,h)]
D=pd.DataFrame(rows,columns='country hidden g share z zh'.split()); D['w']=1/np.sqrt(D.groupby('country').z.transform('size')); D['big']=np.log(D.share.clip(1e-4)/.02)
def sd(p,D): return np.exp(np.clip(p[2]*D.big,-1.2,1.2))*np.sqrt(np.exp(p[0])*D.g+np.exp(p[1]))
def nll(p,D): s=sd(p,D); nu=5; return (D.w*(np.log(s)+(nu+1)/2*np.log1p((D.z/s)**2/nu))).sum()
fit=lambda D: minimize(nll,[-1.5,-3.,-.1],args=(D,),method='Nelder-Mead',options=dict(maxiter=4000)).x
p=fit(D); from scipy.stats import t as st; q80=st.ppf(.9,5); print('fit: variance per unit of time law',round(np.exp(p[0]),3),'of a count',round(np.exp(p[1]),3),'effect of size',round(p[2],2)); D['cover']=False
for n in D.country.unique(): m=D.country==n; D.loc[m,'cover']=np.abs(D.z[m])<q80*sd(fit(D[~m]),D[m])
print('80 % ranges set without the country hold the hidden number in',round(100*np.average(D.cover,weights=1/D.groupby('country').z.transform('size')),1),'% (each country counts the same);',round(100*D.cover.mean(),1),'% of all',len(D),'units'); print((100*D.groupby('country').cover.mean()).round().to_dict())
for g in (.05,.2,.5,1,3): print(f'g={g}: factor for a region with 2 % of the people', round(float(np.exp(q80*sd(p,pd.DataFrame(dict(big=[0.],g=[g])))[0])),2), end='; ')
ch=D.country=='China'; po,pc=fit(D[~ch]),fit(D[ch]); best=None
for k in np.arange(1,2,.05):
    cov=[np.mean(np.abs(D.z[D.country==n])<k*q80*sd(fit(D[(D.country!=n)&~ch]),D[D.country==n])) for n in D.country.unique() if n!='China']
    if np.mean(cov)>=.8: best=k; break
print('\nwithout China: widen by',round(best,2),'so that countries left out are held in 80 %; now',round(100*np.mean(cov),1)); print('China on its own',np.round([np.exp(pc[0]),np.exp(pc[1]),pc[2]],3),round(100*np.mean(np.abs(D.z[ch])<q80*sd(pc,D[ch])),1)); p=dict(other=po,china=pc,widen=best)
pickle.dump(p,open('/home/claude/night/atlas/build/range_fit.pkl','wb')); D.to_csv('/home/claude/night/atlas/build/tests_units.csv',index=False)
