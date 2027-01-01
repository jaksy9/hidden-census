"""The atlas: people in every region and century from 1000 to 1800 = people in the country x share of the region, both with ranges"""
import numpy as np, pandas as pd, pickle
from scipy.stats import t as st
from scipy.spatial import cKDTree
import method as M
from method import *
from where import REPO, CHINA
C=pd.read_pickle(B+'cells3.pkl'); T=pd.read_csv(B+'totals.csv'); CEN=[1000,1100,1200,1300,1400,1500,1600,1700,1800]; RF=pickle.load(open(B+'range_fit.pkl','rb')); q80=st.ppf(.9,5)
# slivers of coast and border that no prefecture of 1820 covers go to the nearest one; the lands beyond the provinces get two groups with the totals of McEvedy and Jones, because HYDE puts 22 million into Manchuria by 1800
b=C.group=='China beyond the provinces'; out={'Liaoning','Jilin','Heilongjiang','Inner Mongol'}; west={'Xinjiang','Xizang','Qinghai'}; C.loc[b&C.prov.isin(out),'group']='Manchuria and Inner Mongolia'; C.loc[b&C.prov.isin(west),'group']='Xinjiang, Tibet and Qinghai'; s=C.group=='China beyond the provinces'; k=C.group=='China'; tr=cKDTree(C.loc[k,['lat','lon']].values); C.loc[s,'base']=C.base[k].values[tr.query(C.loc[s,['lat','lon']].values)[1]]; C.loc[s,'group']='China'
C.loc[C.base.str.startswith('CNO:')|C.iso.isin(['MNG']),'base']=C.base
BAL={'Bulgaria':1,'Greece':1,'Albania':1,'Former Yugoslavia':1,'Turkey in Europe':1}; C['group']=C.group.replace({k:'Balkans' for k in BAL}); C=C[(C.group!='')&(C.group!='Taiwan')].copy(); M.C=C; M.Hy.clear()
late=hyde(1800); land=C.km2.values*(late>0); X=pd.DataFrame(dict(h=late,l=land,lat=C.lat*land,lon=C.lon*land,base=C.base)).groupby('base').sum(); mm=C.groupby('base')[['lat','lon']].mean(); X['lat']=np.where(X.l>0,X['lat']/X.l.clip(1e-9),mm.lat.reindex(X.index)); X['lon']=np.where(X.l>0,X['lon']/X.l.clip(1e-9),mm.lon.reindex(X.index)); M.BS=X
tt=lambda n: pd.DataFrame([dict(year=y,people=v[0],low=v[1],high=v[2]) for y,v in n.items()]).assign(group='x')
rows=[T[~T.group.isin(list(BAL)+['Taiwan','China beyond the provinces'])][['group','year','people','low','high']]]
z=T[T.group.isin(BAL)]; u=z.groupby('year').people.sum(); r=z.groupby('year').apply(lambda d:np.sqrt(((np.log(d.high/d.low)/2*d.people)**2).sum())/d.people.sum()); r=np.maximum(r,.12); rows.append(pd.DataFrame(dict(group='Balkans',year=u.index,people=u.values,low=(u/np.exp(r)).values,high=(u*np.exp(r)).values)))
hh=pd.DataFrame({y:pd.Series(hyde(y)).groupby(C.group.values).sum() for y in CEN})
for g_,a in (('Manchuria and Inner Mongolia',{1000:4e6,1500:5e6,1800:6e6}),('Xinjiang, Tibet and Qinghai',{1000:2e6,1500:2.5e6,1800:3e6})):
    p=np.exp(np.interp(CEN,list(a),np.log(list(a.values())))); h=hh.loc[g_].values; rows.append(pd.DataFrame(dict(group=g_,year=CEN,people=p,low=np.minimum(p*.55,h),high=np.maximum(p/.55,h))))
T=pd.concat(rows).reset_index(drop=True)
# two more old counts: the Low Countries of 1470 from our map, added up by today's provinces; Slovakia and Transylvania as parts of their country's total
L=pd.read_csv(REPO+'research/map_1470/map_1470.csv'); la=[c for c in L.columns if c.lower() in('lat','latitude')]; lo=[c for c in L.columns if c.lower() in('lon','lng','longitude')]; pc=[c for c in L.columns if 'people' in c.lower()][0]
be=C.iso.isin(['BEL','LUX','NLD']); d,i=cKDTree(C.loc[be,['lat','lon']].values).query(L[[la[0],lo[0]]].values); L=L[d<.08].assign(base=C.base[be].values[i[d<.08]]); v=L.groupby('base')[pc].sum(); v=v[v.index.str[:3]!='NLD']; print('1470 by province of today:',v.round(-2).to_dict())
co,pa=[],[]   # already in the table of counts
CO=pd.concat([M.CO[M.CO.scheme!='abs'],pd.DataFrame(co,columns='country year scheme unit value'.split())]); PA=pd.concat([M.PA[M.PA.scheme!='abs'],pd.DataFrame(pa,columns='country scheme unit base weight'.split())])
def addpart(name,g_,y,units,by='part'):
    "units with a known number of people, and the rest of the country = total minus what is known"
    global CO,PA
    bs=sorted(C[C.group==g_].base.unique()); t=T[T.group==g_].set_index('year').people; tot=float(np.exp(np.interp(y,t.index,np.log(t)))); s={x:0. for x in bs}; sc=f'{by} {y}'; c,p=[],[]
    for u,(v,q) in units.items():
        c.append((name,y,sc,u,v)); p+=[(name,sc,u,b,w) for b,w in q if b in s]
        for b,w in q: 
            if b in s: s[b]+=w
    known=sum(v for v,_ in units.values()); c.append((name,y,sc,'rest',tot-known)); p+=[(name,sc,'rest',b,1-w) for b,w in s.items() if w<.98]; print(name,y,'known',round(known),'rest',round(tot-known))
    CO=pd.concat([CO,pd.DataFrame(c,columns=CO.columns)]); PA=pd.concat([PA,pd.DataFrame(p,columns=PA.columns)])
CP={(n,y):d for n,y,d in pickle.load(open(B+'central_parts.pkl','rb'))}
addpart('Czechoslovakia','Czech lands and Slovakia',1495,CP['Czechoslovakia',1495]); addpart('Romania','Romania',1495,CP['Romania',1495])
import habsburg_1805 as HAB; HU={n:{u.replace('Bački','Backi'):(v,[(b.replace('Bački','Backi'),w) for b,w in q]) for u,(v,q) in d.items()} for n,d in HAB.units(HAB.counties_1805()).items()}; assert all(u in set(C.base) for d in HU.values() for u in d)   # Slovenia, Croatia, northern Serbia, Transylvania and the Banat around 1805, every old land by its districts of 1857
for n_ in ('Romania','Balkans'): addpart(n_,n_,1800,{u:(v*np.exp(-.03),q) for u,(v,q) in HU[n_].items()})   # from 1805 to 1800 with 0.6 % a year
addpart('Balkans','Balkans',1495,CP['Balkans',1495]); addpart('Russia','Russia, Ukraine, Belarus, Baltic',1495,CP['Russia',1495]); addpart('Russia','Russia, Ukraine, Belarus, Baltic',1805,CP['Russia',1805])
for y,v0 in {1283:420/618.1*.0400*16.7e6,1353:230/618.1*.0400*16.7e6}.items(): addpart('Germany','Germany',y,{'Schleswig-Holstein':(v0,[('DEU:Schleswig-Holstein',1.)])})
import data_new as W2; h_=W2.HU1720; f_=h_['factor']   # the empty south after the Turkish wars
addpart('Hungary','Hungary',1720,{'Fejér':(h_['Fejer']*f_,[('HUN:Fejér',1.)]),'Tolna':(h_['Tolna']*f_,[('HUN:Tolna',1.)]),'Békés and Csongrád':(h_['Bekes_Csanad_Csongrad']*f_,[('HUN:Békés',1.),('HUN:Csongrád',1.)])})
addpart('Romania','Romania',1720,{'Banat':(h_['Banat']*f_*.65,[('ROU:Timis',1.),('ROU:Caras-Severin',1.)])}); addpart('Balkans','Balkans',1720,{'Bačka':(h_['Bacs_Bodrog']*f_*.8,[('SRB:Južno-Backi',1.),('SRB:Severno-Backi',1.),('SRB:Zapadno-Backi',1.)]),'Serbian Banat':(h_['Banat']*f_*.35,[('SRB:Južno-Banatski',1.),('SRB:Severno-Banatski',1.),('SRB:Srednje-Banatski',1.)])})
# Balkans, Russia and others: the places of the old units must lie inside the group
M.CO,M.PA=CO,PA; pickle.dump((CO,PA),open(B+'final_counts.pkl','wb')); NAME={'Scotland':'Scotland','Poland':'Poland','Germany':'Germany','Norway':'Norway','Denmark':'Denmark','Switzerland':'Switzerland','France':'France','Spain':'Spain','Portugal':'Portugal','Austria':'Austria','Netherlands':'Netherlands','England and Wales':'England','Korea':'Korea','Japan':'Japan','China':'China','Italy':'Italy','Sweden':'Sweden','Ireland':'Ireland','Balkans':'Balkans','Russia, Ukraine, Belarus, Baltic':'Russia','Czech lands and Slovakia':'Czechoslovakia','Hungary':'Hungary','Finland':'Finland','Romania':'Romania','Belgium and Luxembourg':'Belgium'}
x_=T.groupby('group').year.nunique(); print('incomplete',x_[x_<9].to_dict(),T.columns.tolist()); print('groups without a total:',sorted(set(C.group)-set(T.group)),'sizes',C[~C.group.isin(T.group)].iso.value_counts().to_dict(),C[~C.group.isin(T.group)].prov.value_counts().head(5).to_dict()); C=C[C.group.isin(T.group)]
# China in 1393: a prefecture without a count of its own there does not count as covered, and where no book settles its number the range gets wider (research/china/china_doubt.csv)
m93=pd.read_csv(CHINA+'china_map_1393.csv'); m93.index='CNP:'+m93.id.astype(str); doubt=m93.doubt; guess=m93.source=='estimated'
a,tau=2.,400.; k_=lambda d:a+np.exp(-np.abs(d)/tau); res=[]
for g_ in sorted(C.group.unique()):
    bs=sorted(C[C.group==g_].base.unique()); K=Country(NAME.get(g_,'-'),bs); l=K.bs.l.fillna(0).values; l=l/max(l.sum(),1e-9); ys=sorted(K.P) if K.anch else []
    def pr(t): h=hs(t).reindex(bs).fillna(0).values; return np.log(.8*h/max(h.sum(),1e-9)+.2*l+1e-9) if h.sum()>0 else np.log(l+1e-9)
    lp=np.array([np.log(np.maximum(K.P[t],1e-9)) for t in ys]).reshape(len(ys),len(bs)); mk=np.array([pr(t) for t in ys]).reshape(len(ys),len(bs)); t=np.array(ys,float); p=RF['china' if g_=='China' else 'other']; wd=1 if g_=='China' else RF['widen']
    known=lambda A_:np.array([u!='rest' and v<.6*A_[3].sum() for u,v in zip(A_[2],A_[3])])[:,None]   # the rest of a country, or a unit with most of its people, says nothing about one region
    cov=[np.clip((A_[4]*known(A_)).sum(0),0,1) for A_ in K.anch] if K.anch else []; ay=[A_[0] for A_ in K.anch] if K.anch else []; cov=[np.where(guess.reindex(bs,fill_value=False),0,v_) if g_=='China' and y_==1393 else v_ for v_,y_ in zip(cov,ay)]; solo=[ (A_[4]*(A_[4]@np.ones(len(bs)))[:,None]).max(0) for A_ in K.anch] if K.anch else []
    for y in CEN:
        r_=T[(T.group==g_)&(T.year==y)].iloc[0]; m=pr(y)
        if ys: KK=k_(t[:,None]-t[None])+1e-9*np.eye(len(t)); w=np.linalg.solve(KK,k_(t-y)); m=m+w@(lp-mk)
        q=np.exp(m); q/=q.sum(); V=np.empty(len(bs)); dd=abs(w[ys.index(1393)])*doubt.reindex(bs).fillna(0).values if g_=='China' else 0
        for j in range(len(bs)):   # what is known about this very region: the counts that cover it
            c=[i for i in range(len(ay)) if cov[i][j]>.5]
            if c: tj=np.array(sorted({ay[i] for i in c}),float); Kj=k_(tj[:,None]-tj[None])+1e-9*np.eye(len(tj)); g=a+1-k_(tj-y)@np.linalg.solve(Kj,k_(tj-y)); near=min(c,key=lambda i:abs(ay[i]-y)); V[j]=np.exp(p[0])*g+np.exp(p[1])*(.5+.5*min(1,g))+(.06 if solo[near][j]>2.5 else .03 if solo[near][j]>1.5 else 0)
            else: V[j]=np.exp(p[0])*(a+1)+np.exp(p[1])
        s=wd*np.exp(np.clip(p[2]*np.log(np.clip(q,1e-4,1)/.02),-1.2,1.2))*np.sqrt(V)*(1-q); sT=np.log(r_.high/r_.low)/2; e=np.sqrt((q80*s)**2+sT**2+dd**2); h=hb(y).reindex(bs).fillna(0).values; counted=max([1e9]+[] if not ay else [0]) 
        for j,b_ in enumerate(bs):
            c=[ay[i] for i in range(len(ay)) if cov[i][j]>.5]; dist=min([abs(x-y) for x in c],default=9999); ins=bool(c) and min(c)-25<=y<=max(c)+25; ev='count within 60 years' if dist<=60 else 'between counts' if ins else 'before the first count' if c else 'no old count'
            res.append((g_,b_,y,r_.people*q[j],r_.people*q[j]/np.exp(e[j]),r_.people*q[j]*np.exp(e[j]),h[j],ev,l[j]))
R=pd.DataFrame(res,columns='country region year people low high hyde evidence land'.split()); R.to_pickle(B+'atlas.pkl'); C.to_pickle(B+'cells4.pkl'); T.to_csv(B+'totals_used.csv',index=False)
P=R.groupby('year')[['people','hyde']].sum()/1e6; P['wrong_vs_hyde']=[50*np.abs(d.people/d.people.sum()-d.hyde/d.hyde.sum()).sum() for _,d in R.groupby('year')]; print(P.round(1).T.to_string()); print(R.region.nunique(),'regions'); print(R.assign(w=R.people).groupby(['year','evidence']).w.sum().unstack().pipe(lambda d:(100*d.div(d.sum(1),axis=0)).round()).to_string())
f=lambda g_,k: print(g_,R[(R.country==g_)].pivot(index='region',columns='year',values='people').loc[k].div(1e6).round(2).to_string())
f('Balkans',['TUR:Istanbul','GRC:Peloponnisos','BIH:'+C[C.iso=='BIH'].prov.iloc[0]]); f('France',['FRA:Paris','FRA:Nord','FRA:Finistère','FRA:Bouches-du-Rhône'])
