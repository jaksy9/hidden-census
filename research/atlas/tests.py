"""Hide a whole count, work out its regional shares from the other counts of the country, and compare with the hidden numbers. HYDE and an even spread get the same units."""
import numpy as np, pandas as pd
from method import *
NAME={'France':('FRA',),'Spain':('ESP',),'Portugal':('PRT',),'Austria':('AUT',),'Netherlands':('NLD',),'England':('ENG',),'Korea':('KOR',),'Japan':('JPN',),'Russia':('RUS','UKR','BLR','LTU','LVA','EST','MDA'),'Romania':('ROU',),'Finland':('FIN','ALD'),'Belgium':('BEL','LUX'),'China':('CNP',),'Italy':('ITA',),'Sweden':('SWE',),'Ireland':('IRL',),'Scotland':('SCO',),'Poland':('POL',),'Norway':('NOR',),'Hungary':('HUN',),'Czechoslovakia':('CZE','SVK'),'Balkans':('BGR','GRC','SRB','KOS','ALB','MKD','BIH','MNE','TUR','ROU')}
T=[('France',1328,()),('France',1328,(1700,)),('France',1700,()),('Spain',1510,()),('Spain',1705,(1752,)),('Portugal',1527,()),('Austria',1527,(1600,1700)),('Austria',1700,(1527,1600,1754)),('Netherlands',1500,(1550,1600,1650)),('Netherlands',1650,(1500,1550,1600,1700)),
('England',1086,()),('England',1290,()),('England',1377,()),('England',1377,(1086,1290,1600)),('England',1600,()),('England',1761,()),('Korea',1432,()),('Korea',1669,(1678,1717,1432)),('Korea',1717,(1753,)),('Japan',1150,(725,800,900)),('Japan',1600,(725,800,900,1150)),('Japan',1600,()),
('Russia',1678,(1719,)),('Russia',1719,(1678,)),('China',1102,()),('China',1207,(1290,)),('China',1223,(1207,1290)),('China',1290,(1207,)),('China',1393,()),('China',1102,(1207,1290,1393)),('China',1393,(1102,1207,1290)),('Italy',1774,(1750,1782,1791)),('Italy',1550,(1595,1600,1650,1700,1750)),('Italy',1595,()),('Italy',1650,()),('Spain',1594,()),('Portugal',1700,()),('Sweden',1571,(1620,1699)),('Sweden',1699,(1571,1620)),('Ireland',1706,(1725,1753,1791)),('Ireland',1753,()),('Belgium',1470,()),('Romania',1772,()),('Balkans',1525,()),('Scotland',1755,()),('Poland',1000,(1340,)),('Poland',1340,(1000,)),('Poland',1578,()),('Poland',1662,(1650,)),('Norway',1665,()),('Hungary',1495,()),('Czechoslovakia',1702,()),('Russia',1795,()),('Romania',1844,(1772,)),('Finland',1754,(1769,)),('Finland',1800,(1754,1769))]
import pickle; OLD=pickle.load(open(B+'gov_raw.pkl','rb'))   # the old units themselves, where the build hands their people on to today's regions
def raw_count(n,y,bs):
    if n in OLD and OLD[n][0]==y:
        q=OLD[n][1]; ix={b:k for k,b in enumerate(bs)}; W=np.zeros((len(q),len(bs))); un=list(q)
        for i,u in enumerate(un):
            for b,w in q[u][1]:
                if b in ix: W[i,ix[b]]=w
        return W,np.array([q[u][0] for u in un],float),un
    d=CO[(CO.country==n)&(CO.year==y)&~CO.scheme.str.startswith('joined')]; p=PA[(PA.country==n)&PA.scheme.isin(d.scheme)&PA.unit.isin(d.unit)&PA.base.isin(bs)]; un=[u for u in d.unit if u in set(p.unit)]; W=np.zeros((len(un),len(bs))); W[p.unit.map({u:k for k,u in enumerate(un)}).values,p.base.map({b:k for k,b in enumerate(bs)}).values]=p.weight.values; return W,d.set_index('unit').value.reindex(un).values.astype(float),un
sh=lambda x:np.asarray(x,float)/np.sum(x); wrong=lambda t,e:50*np.abs(sh(t)-sh(e)).sum(); out,raw=[],[]
for n,y,more in T:
    bs=bases(*NAME[n]); hide=(y,)+more; M=Country(n,bs,hide=hide); full=Country(n,bs); a=raw_count(n,y,bs); W,v,un=a
    e=W@M.at(y); h=W@hb(y).reindex(bs).fillna(0).values; ev=W@M.bs.l.fillna(0).values; later=[t for t in M.P if t>=y] or list(M.P); c=W@M.P[min(later)]; K=sorted(M.P); before=max([t for t in K if t<y and M.anch] or [0]); after=min([t for t in K if t>y] or [0])
    rng=np.random.default_rng(0); dif=[wrong(v[k],e[k])-wrong(v[k],h[k]) for k in (rng.integers(0,len(v),len(v)) for _ in range(1000))]
    out.append(dict(country=n,hidden=y,units=len(v),count_before=before or None,count_after=after if M.anch else None,method=wrong(v,e),later_count_unchanged=wrong(v,c),HYDE=wrong(v,h),blend=wrong(v,np.sqrt(sh(e)*np.maximum(sh(h),1e-6))),even=wrong(v,ev),gap_to_HYDE_low=np.percentile(dif,5),gap_to_HYDE_high=np.percentile(dif,95)))
    z=np.log(sh(v)/np.maximum(sh(e),1e-6)); zh=np.log(sh(v)/np.maximum(sh(h),1e-6)); raw+=[(n,y,before,after if M.anch else 0,u,s,q,r) for u,s,q,r in zip(un,sh(v),z,zh)]
o=pd.DataFrame(out).round(1); o.to_csv(B+'tests.csv',index=False); pd.DataFrame(raw,columns='country hidden before after unit share z zh'.split()).to_csv(B+'tests_units.csv',index=False); print(o.to_string(index=False)); q=o[o.country!='Balkans']; print(q[['method','later_count_unchanged','HYDE','blend','even']].mean().round(1).to_dict(),'better than HYDE in',(q.method<q.HYDE).sum(),'of',len(q))
