"""Version 2: the evidence corrects the assumptions (start, growth, disaster sizes, migration ...), then history is simulated again.
Ensemble smoother with repeated data assimilation (ES-MDA). Shared record error and record noise are included."""
import numpy as np, histsim
from histsim import dist_km, RX
def growth(x): return np.interp(x,RX[:,0],RX[:,1])
class Model:
    def __init__(s,coords,y0,ys,level,shocks,drains,p,block=25):
        s.n=len(coords); s.y0=y0; s.ys=sorted(ys); s.y1=max(ys); s.level=level; s.sh=[x[:3] for x in shocks]; s.dr=drains; s.p={**histsim.DEFAULT,**p}; s.block=block
        D=dist_km(coords); C=.8*np.exp(-D/s.p['L'])+.2*np.eye(s.n); s.Lc=np.linalg.cholesky(C+1e-6*np.eye(s.n)); W=np.exp(-D/80.)*(1-np.eye(s.n)); s.W=W/W.sum(1,keepdims=True)
        s.nb=int(np.ceil((s.y1-y0+1)/block)); n=s.n; s.k=len(s.sh); i=0; s.ix={}
        for nm,l in (('nat',5),('start',n),('x0',n),('slope',n),('shn',s.k),('shu',s.k*n),('dr',len(drains)),('rwn',s.nb),('rwu',s.nb*n)): s.ix[nm]=slice(i,i+l); i+=l
        s.dim=i
    def prior(s,M,rng): return rng.standard_normal((M,s.dim))
    def run(s,Z):
        p=s.p; M=len(Z); n=s.n; g=lambda k: Z[:,s.ix[k]]; F=lambda k,sd: (g(k)@s.Lc.T)*sd; nat=g('nat')
        lN=s.level+.4*nat[:,[0]]+F('start',p['start_sd']); x0=np.clip(p['x0'][0]+p['x0'][1]*nat[:,[1]]+F('x0',.06),.3,1.25); lK=lN-np.log(x0)
        sl=(p['k_nat_slope'][0]+p['k_nat_slope'][1]*nat[:,[2]])/100+F('slope',p['k_unit_slope'])/100; rs=np.exp(p['rmax_sd']*nat[:,[3]])
        from scipy.special import ndtr
        mu=p['mig'][0]+(p['mig'][1]-p['mig'][0])*ndtr(nat[:,[4]]); shn=g('shn'); shu=g('shu').reshape(M,s.k,n); rwn=g('rwn'); rwu=g('rwu').reshape(M,s.nb,n)
        S={}
        for j,(y,m,sd) in enumerate(s.sh):
            z=np.clip(m+sd*shn[:,[j]],0,.85); S[y]=S.get(y,0)+np.clip(np.log1p(-z)*np.exp((shu[:,j]@s.Lc.T)*p['shock_unit_sd']),-2.5,0)
        dr=[(a,b,np.clip(m+sd*g('dr')[:,[j]],0,None)) for j,(a,b,m,sd) in enumerate(s.dr)]; out={}
        for y in range(s.y0,s.y1+1):
            if y in s.ys: out[y]=lN.copy()
            x=np.exp(lN-lK); r=growth(x); r=np.where(r>0,r*rs,r)+mu*((x@s.W.T)-x)
            for a,b,d in dr:
                if a<=y<b: r=r-d*(1-(y-a)/(b-a))
            lN=lN+r
            if y in S: lN=lN+S[y]
            lK=lK+sl; b,o=divmod(y-s.y0,s.block)
            if o==0: lK=lK+rwn[:,[b]]*p['k_nat_rw']*np.sqrt(s.block/100)+(rwu[:,b]@s.Lc.T)*p['k_unit_rw']*np.sqrt(s.block/100)
        return out
def assimilate(model,data,known,sd,M=1500,steps=4,seed=0,h=None,total=None,known_units=None,shared=.05,total_sd=.02):
    rng=np.random.default_rng(seed); Z=model.prior(M,rng); val=np.concatenate([np.log(data[y].values) for y in known]+([np.log(data[h].values[known_units])] if known_units is not None else [])+([[np.log(total)]] if total is not None else []))
    n=len(data); R=[]; 
    blocks=[(n,sd[y]) for y in known]+([(len(known_units),sd[h])] if known_units is not None else [])
    m=len(val); C=np.zeros((m,m)); i=0
    for l,s_ in blocks: C[i:i+l,i:i+l]=np.eye(l)*s_**2+(shared*min(1,s_/.1))**2; i+=l
    if total is not None: C[i,i]=total_sd**2
    Lr=np.linalg.cholesky(C+1e-9*np.eye(m))
    def obs(o): return np.concatenate([o[y] for y in known]+([o[h][:,known_units]] if known_units is not None else [])+([np.log(np.exp(o[h]).sum(1,keepdims=True))] if total is not None else []),1)
    for k in range(steps):
        O=obs(model.run(Z)); a=steps; dO=O-O.mean(0); dZ=Z-Z.mean(0); K=np.linalg.solve(dO.T@dO/(M-1)+a*C,(dO.T@dZ)/(M-1)); e=val+np.sqrt(a)*rng.standard_normal((M,m))@Lr.T-O
        Z=Z+e@K
    return model.run(Z),Z
