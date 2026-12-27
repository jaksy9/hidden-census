
from method import *
import germany as G, json
I,D=G.table(); bs=bases('DEU'); nm=[b[4:] for b in bs]; full=Country('Germany',bs); one=Country('Germany',bs,hide=tuple(G.YEARS)); sh=lambda x:np.asarray(x,float)/np.sum(x); wr=lambda t,e:50*np.abs(sh(t)-sh(e)).sum(); N=16.7
a_,tau=2.,400.; k_=lambda d:a_+np.exp(-np.abs(d)/tau)
def rule(K,y):
    l=K.bs.l.fillna(0).values; l=l/l.sum(); pr=lambda t:(lambda h:np.log(.8*h/h.sum()+.2*l+1e-9))(hs(t).reindex(bs).fillna(0).values); ys=np.array(sorted(K.P),float); lp=np.array([np.log(K.P[int(t)]) for t in ys]); mk=np.array([pr(int(t)) for t in ys]); w=np.linalg.solve(k_(ys[:,None]-ys[None])+1e-9*np.eye(len(ys)),k_(ys-y)); q=np.exp(pr(y)+w@(lp-mk)); return q/q.sum()
out=[]
for y in sorted(I.columns):
    r=I[y].dropna().index; i=[nm.index(x) for x in r]; t=one.P[1816][i]*I[y].reindex(r).values; rest=Country('Germany',bs,hide=(y,)); h=hb(y).reindex(bs).fillna(0).values[i]
    out.append((y,len(i),wr(t,rule(one,y)[i]),wr(t,rule(rest,y)[i]),wr(t,h)))
print(pd.DataFrame(out,columns=['year','regions','rule with only 1816','rule with 1816 and the other years','HYDE']).round(1).to_string(index=False))
c=CO[(CO.country=='Germany')&(CO.year==1816)].set_index('unit').value; W,v,un=None,None,None
p=PA[(PA.country=='Germany')&(PA.scheme=='states')]; h=(p.weight*p.base.map(hb(1800))).groupby(p.unit).sum(); print('1816 counts sum',c.sum()/1e6,'HYDE 1800',h.sum()/1e6); print((h/c).round(2).to_dict()); print('HYDE wrong region vs 1816',round(wr(c.values,h.reindex(c.index).values),1))
tot={1618:10.8,1650:7.9,1700:9.9,1800:16.7}   # what the territories themselves give (log_germany.txt); Pfister and Fertig: 11.6, 6.8, 9.8
pic={y:(rule(full,y0)*tot[y]).tolist() for y,y0 in ((1618,1620),(1650,1655),(1700,1700),(1800,1800))}; km2=C[C.iso=='DEU'].groupby('base').km2.sum().reindex(bs).values
T=pd.DataFrame(pic,index=nm); print(T.round(2).to_string(),T.sum().round(1).to_dict()); print((T.mul(1e6).div(km2,axis=0)).round(0).to_string()); print('left in 1650 of 1618',(100*T[1650]/T[1618]).round().to_dict()); T.assign(km2=km2).to_csv(B+'germany_war.csv')
