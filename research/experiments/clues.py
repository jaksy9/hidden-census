"""Which clue helps most? Invented histories with known truth on England's map, 1086-1801 (twin experiment).
Error sizes of the clues follow lit/evidence.md where a number exists; the others are my assumptions (marked A)."""
import os; os.environ['OPENBLAS_NUM_THREADS']='1'
import sys,json; sys.path.insert(0,'work/exp'); from run_regions import *
reg=regions.england(); D=reg['data']; co=reg['coords']; n=len(D); ys=list(range(1086,1802,5))+[1801]; ys=sorted(set(ys+[1290,1377,1600,1761]))
def ens(seed,M,shocks,drains):
    P=best(6); S=[histsim.simulate(co,1066,1801,ys,np.log(D[1086].mean())*np.ones(n),shocks,drains,M=M//6,seed=seed+i,p=p) for i,p in enumerate(P)]
    return np.stack([np.concatenate([s[y] for s in S]) for y in ys],1)   # members x years x units
real=[(1316,.10,.05,None),(1349,.42,.12,None),(1361,.15,.07,None),(1375,.12,.06,None),(1400,.08,.05,None),(1439,.08,.05,None),(1479,.08,.05,None),(1558,.06,.03,None),(1625,.03,.02,None)]
vague=[(y,.06,.10,None) for y in range(1110,1800,60)]              # no dates known: disasters may come any time, usually small (A)
yi={y:i for i,y in enumerate(ys)}; nearest=lambda y: min(ys,key=lambda t:abs(t-y))
R6=np.array([0 if la>53.6 else 1 if (lo<-2.2 and la>51.9) else 2 if (lo<-1.9) else 3 if la>52.4 else 4 if lo>-.6 else 5 for la,lo in zip(co.lat,co.lon)])
def lsum(X,ax=-1): m=X.max(ax,keepdims=True); return (np.log(np.exp(X-m).sum(ax,keepdims=True))+m).squeeze(ax)
def clue(name,X,rg):
    """returns observations (members x k) and error covariance diag, plus shared error"""
    g=lambda y: X[:,yi[nearest(y)],:]
    if name=='counts 1086, 1801': return [(np.concatenate([g(1086),g(1801)],1),np.r_[np.full(n,.15),np.full(n,.02)],0)]
    if name=='count 1377': return [(g(1377),np.full(n,.12),.05)]
    if name=='count 1600': return [(g(1600),np.full(n,.10),.05)]
    if name=='tax lists (4 extra years)': return [(g(y),np.full(n,.20),.20) for y in (1334,1525,1563,1662)]
    if name=='baptisms and burials from 1550': return [(g(y+25)-g(y),np.full(n,.06),.02) for y in range(1551,1800,25)]            # A: 6 % per 25 years, migration unknown
    if name=='building dates (6 regions)':
        L=[]; 
        for y in range(1250,1700,30): A=np.stack([lsum(g(y+30)[:,R6==r])-lsum(g(y)[:,R6==r]) for r in range(6)],1); L.append((A,np.full(6,.40),.10))
        return L
    if name=='wages (whole country)': return [(np.stack([lsum(g(y)) for y in range(1250,1801,25)],1),np.full(23,.15),.10)]
    if name=='town sizes (every 100 years)':
        k=np.arange(0,n,3); return [(g(y)[:,k],np.full(len(k),.40),.15) for y in (1200,1300,1400,1500,1600,1700)]                   # A
    if name=='pollen (every 100 years)':
        k=np.arange(1,n,2); return [(g(y+100)[:,k]-g(y)[:,k],np.full(len(k),.60),.15) for y in range(1100,1700,100)]              # A
def run(truthsim,prior,sets,NT=60):
    out={}; H=[y for y in ys if y not in(1086,1801) and y%25==1 or y in(1290,1500)]; H=[y for y in ys if 1120<=y<=1780 and (y-1086)%25==0]; hi=[yi[y] for y in H]; T=prior[:,hi,:].reshape(len(prior),-1).astype(float)
    for lab,cl in sets.items():
        O=[];C=[]; 
        for c in cl:
            for (o,s,sh) in clue(c,prior,None): O.append(o); C.append((s,sh))
        O=np.concatenate(O,1).astype(float); m=O.shape[1]; Rm=np.zeros((m,m)); i=0
        for s,sh in C: Rm[i:i+len(s),i:i+len(s)]=np.diag(s**2)+sh**2; i+=len(s)
        dO=O-O.mean(0); dT=T-T.mean(0); M=len(O); K=np.linalg.solve(dO.T@dO/(M-1)+Rm,dO.T@dT/(M-1)).T; Lr=np.linalg.cholesky(Rm); e=[];en=[];rg=np.random.default_rng(1)
        for j in range(NT):
            X=truthsim[[j]]; o=np.concatenate([a for c in cl for (a,_,_) in clue(c,X,None)],1)[0]+Lr@rg.standard_normal(m)
            p=T.mean(0)+K@(o-O.mean(0)); t=X[0][hi].reshape(-1); e.append(np.median(np.abs(np.exp(p-t)-1))*100); P=p.reshape(len(hi),n);Q=t.reshape(len(hi),n); en.append(np.median(np.abs(np.exp(lsum(P)-lsum(Q))-1))*100)
        out[lab]=(np.mean(e),np.mean(en),np.std(e)/np.sqrt(NT))
    return out
if __name__=='__main__':
    rg=np.random.default_rng(0); T=ens(900,240,real,[(1350,1500,.004,.003)])[rg.permutation(240)[:80]]; pk=ens(100,9000,real,[(1350,1500,.004,.003)]); pv=ens(300,9000,vague,[])
    b='counts 1086, 1801'; names=['count 1377','count 1600','tax lists (4 extra years)','baptisms and burials from 1550','building dates (6 regions)','wages (whole country)','town sizes (every 100 years)','pollen (every 100 years)']
    A=run(T,pv,{'only the counts of 1086 and 1801':[b],**{'+ '+x:[b,x] for x in names},'+ everything':[b]+names}); B=run(T,pk,{'only the counts of 1086 and 1801':[b],**{'+ '+x:[b,x] for x in names},'+ all without 1377/1600':[b]+names[2:],'+ everything':[b]+names})
    R=pd.DataFrame({'county, dates of disasters unknown':{k:v[0] for k,v in A.items()},'country total, unknown':{k:v[1] for k,v in A.items()},'county, dates known':{k:v[0] for k,v in B.items()},'country total, known':{k:v[1] for k,v in B.items()},'+-':{k:v[2] for k,v in B.items()}}); print(R.round(1).to_string()); R.to_csv('work/exp/clues_result.csv')
