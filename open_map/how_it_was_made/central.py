"""Czech lands and the old Kingdom of Hungary: places every old county by the towns that lay in it, and adds the counts of 1495, 1702, 1775, 1805 and 1820 (all numbers read from the printed tables, see central_towns.py, hungary1495.txt, hungary1805.txt)"""
import numpy as np, pandas as pd, unicodedata, geonamescache, pickle, sys
from scipy.spatial import cKDTree
import central_towns as T
from method import *
from where import TXT
cc_=('SK','HU','RO','RS','HR','UA','AT','SI','CZ','PL','BA'); ac=lambda s:unicodedata.normalize('NFD',s.replace('ş','ș').replace('ţ','ț').replace('đ','d').replace('Đ','D').replace('ł','l').replace('Ł','L')).encode('ascii','ignore').decode().lower(); ix={}
for x in geonamescache.GeonamesCache(min_city_population=500).get_cities().values():
    if x['countrycode'] in cc_:
        for r,a in [(2,x['name'])]+[(1,a) for a in x['alternatenames']]: ix.setdefault((x['countrycode'],ac(a)),[]).append((r,x['population'],x['latitude'],x['longitude']))
def towns(s): return [max(ix[g.strip()[:2],ac(n.strip())])[2:] for g in s.split(';') for n in g.strip()[3:].split(',')]
rows_=lambda t:{l.split(' | ')[0]:l.split(' | ')[1] for l in t.split('\n')}
h05=rows_(T.H05); h95={T.N95[u]:s for u,s in h05.items() if u in T.N95}; h95.update(T.X95); czs=rows_(T.B20)
pop=hyde(1800); area=C.km2.values
def place(units,isos):
    """share of every region in every unit, half by people of 1800 (HYDE), half by land"""
    p=[(u,)+t for u,s in units.items() for t in towns(s)]; k=C.iso.isin(isos).values; xy=lambda a,o:np.c_[a,np.asarray(o)*.66]; i=cKDTree(xy([q[1] for q in p],[q[2] for q in p])).query(xy(C.lat[k].values,C.lon[k].values)); d=pd.DataFrame(dict(unit=[p[j][0] if x<.9 else '-' for j,x in zip(i[1],i[0])],base=C.base[k].values,iso=C.iso[k].values,h=pop[k],l=area[k]))
    tot=d.groupby('base')[['h','l']].sum(); g=d.groupby(['unit','base','iso'])[['h','l']].sum().reset_index(); g['w']=.5*g.h/g.base.map(tot.h).clip(lower=1e-9)+.5*g.l/g.base.map(tot.l); return g
near=['HUN','SVK','ROU','SRB','HRV','UKR','AUT','SVN','BIH']; P05=place(h05,near); P95=place(h95,near); PCZ=place(czs,['CZE','POL'])
import data_open as DO   # open version: tax households of 1494 and 1495 from the printed accounts of the treasurer, not Kubinyi's table
P95=P95.assign(unit=P95.unit.replace({k:'Slavonia' for k in ('Körös','Varasd','Verőce','Zágráb')})).groupby(['unit','base','iso'])[['h','l','w']].sum().reset_index()
HH={l.rsplit(' ',2)[0]:[float(x) for x in l.rsplit(' ',2)[1:]] for l in DO.HU1495.split('\n')}; HH={u:float(np.mean([x for x in v if x])) for u,v in HH.items()}
g_=P95[P95.unit.isin(HH)&(P95.iso=='HUN')]; al_=P95[P95.iso=='HUN']; pu=P95.groupby('unit').h.sum()   # people for every tax household, so that the counted part of today's Hungary has its share of the 1,150,000 people of 1495
hh_hu=sum(HH[u]*x for u,x in (g_.groupby('unit').h.sum()/pu).dropna().items()); PER=1.15e6*(.5*g_.h.sum()/al_.h.sum()+.5*g_.l.sum()/al_.l.sum())/hh_hu; print('open version: the accounts cover',round(100*(.5*g_.h.sum()/al_.h.sum()+.5*g_.l.sum()/al_.l.sum())),'% of Hungary, people for every tax household',round(PER,1)); V95={u:v*PER for u,v in HH.items()}
V05={}
for l in open(TXT+'hungary1805.txt',encoding='utf8').read().strip().split('\n'):
    u,a,b=[x.strip() for x in l.split(' | ')]; V05[u]=eval(a)+2*float(b)   # everybody but the nobles, and the noble men with as many women
def country(P,V,iso):
    """the people of the old units shared out over today's regions of a country (inside a unit like the people of 1800, HYDE, and a little by land): region -> (people, [(region, part of it that the count covers)])"""
    g=P[P.unit.isin(V)].copy(); g['m']=.9*g.h/g.groupby('unit').h.transform('sum').clip(lower=1e-9)+.1*g.l/g.groupby('unit').l.transform('sum'); g['v']=g.unit.map(V)*g.m; g=g[g.iso.isin(iso)]; s=g.groupby('base')[['v','w']].sum()
    return {b[4:]:(r.v,[(b,min(1.,round(r.w,3)))]) for b,r in s.iterrows() if r.w>.05}
if __name__=='__main__':
    ar={}
    print('units without a number 1495:',sorted(set(h95)-set(V95)-{'-'}),'without a place:',sorted(set(V95)-set(h95))); print('1805:',sorted(set(h05)-set(V05)-{'-'}),sorted(set(V05)-set(h05)))
    H95=country(P95,V95,['HUN']); H05=country(P05,V05,['HUN']); print('Hungary of today 1495',round(sum(v for v,_ in H95.values())),'1805',round(sum(v for v,_ in H05.values()))); S95=country(P95,V95,['SVK']); S05=country(P05,V05,['SVK']); print('Slovakia 1495',round(sum(v for v,_ in S95.values())),'1805',round(sum(v for v,_ in S05.values())))
    # Czech lands around 1800: Bohemia 1820, Moravia 1775 and Austrian Silesia (what Moravia with Silesia had in 1784 beyond Moravia), all moved to 1800 with the growth of the whole land
    boh=2679304*np.exp(np.log(3379341/2679304)*16/36); g=np.log(1226653/1134938)/16; mor=1226653*np.exp(9*g); sil=(1510898-1134938*np.exp(9*g))*np.exp(16*g); CZ={u:v*boh/3379341 for u,v in T.BOH1820.items()}; CZ.update({u:v*mor/1134938 for u,v in T.MOR1775.items()}); CZ['Austrian Silesia']=sil
    print('1800: Bohemia',round(boh),'Moravia',round(mor),'Silesia',round(sil)); c18=country(PCZ,CZ,['CZE']); k=4.659e6/sum(v for v,_ in c18.values()); print('Czech lands of today 1800',round(sum(v for v,_ in c18.values())),'the national series says 4,659,000, so times',round(k,3)); c18={u:(v*k,q) for u,(v,q) in c18.items()}; c18.update({u:(v*np.exp(-5*.006),q) for u,(v,q) in S05.items()})
    big={x:u for u,(v,q) in T.S1702.items() for x in q}; P02=PCZ.assign(unit=PCZ.unit.map(big).fillna('-')).groupby(['unit','base','iso'])[['h','l','w']].sum().reset_index(); c02=country(P02,{u:v/.75 for u,(v,q) in T.S1702.items()},['CZE'])   # three quarters of the people were over ten years old
    c=pd.read_csv(B+'counts.csv',dtype={'scheme':str}); p=pd.read_csv(B+'parts.csv',dtype={'scheme':str}); mine={'counties 1495','counties 1805','districts 1800','salt 1702'}; bg=country(P05,V05,['AUT']); print('Burgenland 1805',{k:round(v[0]) for k,v in bg.items()}); bg=bg['Burgenland']; c=c[~c.scheme.isin(mine)]; p=p[~p.scheme.isin(mine)]; cn,pn=[],[]
    for n,y,sc,D in (('Hungary',1495,'counties 1495',H95),('Hungary',1805,'counties 1805',H05),('Czechoslovakia',1800,'districts 1800',c18),('Czechoslovakia',1702,'salt 1702',c02)):
        for u,(v,q) in D.items(): cn.append((n,y,sc,u,v)); pn+=[(n,sc,u,b,w) for b,w in q]
    cn.append(('Austria',1816,'lands 1816','Burgenland',bg[0]*np.exp(.004*11))); pn+=[('Austria','lands 1816','Burgenland',b,w) for b,w in bg[1]]
    pd.concat([c,pd.DataFrame(cn,columns=c.columns)]).to_csv(B+'counts.csv',index=False); pd.concat([p,pd.DataFrame(pn,columns=p.columns)]).to_csv(B+'parts.csv',index=False)
    # parts of a country with a known number of people; the rest of the country is added in atlas.py from the total
    part=[('Czechoslovakia',1495,S95)]
    for n,iso in (('Romania',['ROU']),('Balkans',['SRB','HRV']),('Russia',['UKR'])):
        part.append((n,1495,country(P95,V95,iso))); d=country(P05,V05,iso)
        part.append((n,1805,d))
    pickle.dump(part,open(B+'central_parts.pkl','wb')); [print(n,y,len(d),'units,',round(sum(v for v,_ in d.values())),'people') for n,y,d in part]
