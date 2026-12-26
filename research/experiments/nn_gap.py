"""A neural network that has only ever seen invented histories, used to fill real gaps."""
import os; os.environ['OPENBLAS_NUM_THREADS']='1'
import sys,json,time; sys.path.insert(0,'work/exp')
import numpy as np, pandas as pd, histsim, bench, regions; from dev import draw; from run_regions import cums
from multiprocessing import Pool
def feats(K,h,coords,shocks,drains):
    ys=sorted(K); a=max(y for y in ys if y<h); b=min(y for y in ys if y>h); w=(h-a)/(b-a); la,lb=np.log(K[a]),np.log(K[b]); n=len(la)
    D=histsim.dist_km(coords); W=np.exp(-D/60.)*(1-np.eye(n)); W/=W.sum(1,keepdims=True)
    S={y:cums(shocks,drains,y) for y in (a,h,b)}; nat=np.log(np.exp(lb).sum()/np.exp(la).sum()); g=lb-la
    base=la*(1-w)+lb*w; dl=la-np.log(np.exp(la).mean()); dens=la-np.log(coords['area_km2'].values.astype(float)); dens=dens-dens.mean()
    before=[y for y in ys if y<a]; after=[y for y in ys if y>b]
    pre=(la-np.log(K[before[-1]]))/(a-before[-1])*100 if before else np.zeros(n); post=(np.log(K[after[0]])-lb)/(after[0]-b)*100 if after else np.zeros(n)
    one=np.ones(n); X=np.c_[g,nat*one,W@g,dl,dens,w*one,(b-a)/300*one,(h-a)/300*one,(S[h]-S[a])*one,(S[b]-S[h])*one,(S[b]-S[a])*one,pre,post,bool(before)*one,bool(after)*one,g*w*(1-w),nat*w*(1-w)*one,(S[h]-S[a]-w*(S[b]-S[a]))*one]
    return X,base
def gen(seed):
    rg=np.random.default_rng(seed); n=int(rg.integers(15,60)); size=rg.uniform(1.5,9)
    co=pd.DataFrame(dict(lat=50+rg.uniform(0,size,n),lon=rg.uniform(0,size*1.4,n),area_km2=np.exp(rg.normal(7.5,.6,n))))
    T=int(rg.integers(100,750)); y0=1000; k=int(rg.poisson(2)); 
    act=[];giv=[]
    for _ in range(k):
        y=int(y0+rg.integers(5,T)); m=float(np.clip(np.exp(rg.normal(-2.8,1.0)),.005,.5)); act.append((y,m,.25*m,None))
        giv.append((y,float(np.clip(m*np.exp(rg.normal(0,.35)),.003,.6)),0,None))
    dr=[(y0+int(T*rg.uniform(0,.6)),y0+T,float(rg.uniform(.001,.012)),.002)] if rg.random()<.25 else []
    ys=sorted(set([y0+20]+[int(y) for y in y0+20+np.sort(rg.choice(np.arange(5,T),int(rg.integers(2,6)),replace=False))])); 
    if len(ys)<3: return None
    try: S=histsim.simulate(co,y0,ys[-1],ys,np.log(rg.uniform(3e4,2e5))*np.ones(n),act,dr,M=24,seed=seed,p=draw(rg))
    except Exception: return None
    Xs=[];Ys=[]; 
    for m in range(24):
        h=ys[int(rg.integers(1,len(ys)-1))]; kn=[y for y in ys if y!=h and (y in(ys[0],ys[-1]) or rg.random()<.6)]
        nz=rg.uniform(0,.12); K={y:np.exp(S[y][m].astype(float)+rg.normal(0,nz,n)) for y in kn}
        if min(v.min() for v in K.values())<20: continue
        X,base=feats(K,h,co,giv,dr); t=S[h][m].astype(float)-base
        if np.all(np.isfinite(X)) and np.abs(t).max()<3: Xs.append(X);Ys.append(t)
    return (np.concatenate(Xs).astype(np.float32),np.concatenate(Ys).astype(np.float32)) if Xs else None
if __name__=='__main__':
    t=time.time(); N=int(sys.argv[1])
    with Pool(2) as P: R=[r for r in P.imap_unordered(gen,range(1,N+1),chunksize=10) if r]
    X=np.concatenate([r[0] for r in R]); Y=np.concatenate([r[1] for r in R]); print('invented region-years',X.shape,'from',len(R),'worlds',round(time.time()-t),'s')
    mu,sd=X.mean(0),X.std(0)+1e-6; Z=np.clip((X-mu)/sd,-5,5)
    from sklearn.neural_network import MLPRegressor
    from sklearn.ensemble import HistGradientBoostingRegressor
    os.environ['OPENBLAS_NUM_THREADS']='2'; nets=[]
    for s in range(3):
        m=MLPRegressor(hidden_layer_sizes=(96,96,48),activation='relu',alpha=1e-4,batch_size=2048,learning_rate_init=2e-3,max_iter=25,early_stopping=True,n_iter_no_change=4,random_state=s); m.fit(Z,Y); nets.append(m); print('net',s,'R2 on invented data',round(m.best_validation_score_,3),round(time.time()-t),'s',flush=True)
    import pickle; pickle.dump((mu,sd,nets),open('work/exp/nn_gap.pkl','wb'))
    rows=[]
    for reg in (regions.england(),regions.japan(),regions.ireland(),regions.sweden(),regions.denmark()):
        D=reg['data']; sh=[(y,m,0,None) for (y,m,s,w) in reg['shocks']]; dr=reg['drains']
        for kn,h in reg['cases']:
            for lab,S_,R_ in (('network trained on invented histories',sh,dr),('same network, disasters not told',[],[])):
                x,b=feats({y:D[y].values for y in kn},h,reg['coords'],S_,R_); z=np.clip((x-mu)/sd,-5,5); p=np.exp(b+np.mean([m.predict(z) for m in nets],0)); tr=D[h]
                rows.append(dict(region=reg['name'],hidden=h,method=lab,task='A year hidden',**bench.metrics(p,tr))); rows.append(dict(region=reg['name'],hidden=h,method=lab,task='B total known',**bench.metrics(p/p.sum()*tr.sum(),tr)))
    R=pd.DataFrame(rows); R.to_csv('work/exp/nn_scores.csv',index=False)
    print(R.groupby(['region','task','method']).typical_miss.mean().unstack(['region','task']).round(1).to_string()); print(R[R.task=='A year hidden'].pivot_table(index='method',columns=['region','hidden'],values='typical_miss').round(1).to_string())
