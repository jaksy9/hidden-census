"""Puts every small map cell into an old region (base) and writes all old counts in one form:  counts (country, year, unit, value)  and  parts (country, scheme, unit, base, weight)"""
import numpy as np, pandas as pd, re, sys, pyproj
from scipy.spatial import cKDTree
from where import A, B, HY, MADE, OPEN, REPO, SRC, TXT, WORK
import data_west as W, data_east as O
rd=lambda f:pd.read_csv((HY if f.startswith('local/') else REPO+'data/')+f,encoding='utf-8-sig')   # local/: tables that may not be passed on
C=pd.read_pickle(A+'C.pkl'); C['prov']=C.prov.fillna('?'); C['base']=C.iso+':'+C.prov
WALES='Anglesey,Blaenau Gwent,Bridgend,Caerphilly,Cardiff,Carmarthenshire,Ceredigion,Conwy,Denbighshire,Flintshire,Gwynedd,Merthyr Tydfil,Monmouthshire,Neath Port Talbot,Newport,Pembrokeshire,Powys,Rhondda, Cynon, Taff,Swansea,Torfaen,Vale of Glamorgan,Wrexham'.replace('Rhondda, Cynon, Taff','Rhondda; Cynon; Taff').split(','); WALES=[w.replace(';',',') for w in WALES]
SCOT='Aberdeen,Aberdeenshire,Angus,Argyll and Bute,Clackmannanshire,Dumfries and Galloway,Dundee,East Ayrshire,East Dunbartonshire,East Lothian,East Renfrewshire,Edinburgh,Eilean Siar,Falkirk,Fife,Glasgow,Highland,Inverclyde,Midlothian,Moray,North Ayshire,North Lanarkshire,Orkney,Perthshire and Kinross,Renfrewshire,Scottish Borders,Shetland Islands,South Ayrshire,South Lanarkshire,Stirling,West Dunbartonshire,West Lothian'.split(',')
NI='Antrim,Ards,Armagh,Ballymena,Ballymoney,Banbridge,Belfast,Carrickfergus,Castlereagh,Coleraine,Cookstown,Craigavon,Derry,Down,Dungannon,Fermanagh,Larne,Limavady,Lisburn,Magherafelt,Mid Ulster,Moyle,Newry and Mourne,Newtownabbey,North Down,Omagh,Strabane'.split(',')
gb=C.iso=='GBR'; eng=gb&~C.prov.isin(WALES+SCOT+NI); C.loc[gb&C.prov.isin(NI),'base']='IRL:Ulster, north-east'; C.loc[gb&C.prov.isin(WALES),'base']='WAL:'+C.prov; C.loc[gb&C.prov.isin(SCOT),'base']='SCO:'+C.prov
q=pd.read_csv(WORK+'england/work/england_squares.csv'); T=pyproj.Transformer.from_crs(4326,27700,always_xy=True); x,y=T.transform(C.lon[eng].values,C.lat[eng].values); i=cKDTree(q[['x','y']].values).query(np.c_[x,y])[1]; C.loc[eng,'base']='ENG:'+q.county.values[i].astype(object)
# Japan: the old province with the nearest centre among those of the prefecture
U=rd('units.csv'); J=U[U.country=='Japan'].set_index('unit'); 
for part in O.KU.split(';'):
    p,k=part.split(':'); k=k.split('/'); m=(C.iso=='JPN')&C.prov.isin(p.split(','))
    if not m.any(): print('no prefecture',p); continue
    if len(k)==1: C.loc[m,'base']='JPN:'+k[0]; continue
    d=np.array([np.hypot((C.lon[m]-J.lon[a])*np.cos(np.radians(C.lat[m])),C.lat[m]-J.lat[a])/np.sqrt(J.area_km2[a])**.5 for a in k]); C.loc[m,'base']=['JPN:'+k[j] for j in d.argmin(0)]
C.loc[C.iso.isin(['KOR','PRK']),'base']='?'
for n,v in O.KOU.items(): C.loc[C.iso.isin(['KOR','PRK'])&C.prov.isin(v.split(',')),'base']='KOR:'+n
# places of today that are only a city, or tiny communes, are no regions of the past: they join their surroundings
MG={'RUS:City of St. Petersburg':'RUS:Leningrad','RUS:Moskva':'RUS:Moskovskaya','RUS:Sevastopol':'RUS:Crimea','UKR:Kiev City':'UKR:Kiev','GRC:Attiki':'GRC:Stereá Elláda','GRC:Ayion Oros':'GRC:Kentriki Makedonia','DEU:Berlin':'DEU:Brandenburg','DEU:Hamburg':'DEU:Schleswig-Holstein','DEU:Bremen':'DEU:Niedersachsen','AUT:Wien':'AUT:Niederösterreich','BEL:Brussels':'BEL:Flemish Brabant','CZE:Prague':'CZE:Středočeský','ROU:Bucharest':'ROU:Ilfov','BGR:Grad Sofiya':'BGR:Sofia','IRL:Dublin':'IRL:Dublin'}
C['base']=C.base.replace(MG)
for i_ in ('SVN','MKD','LVA','MLT','MNG'): C.loc[C.iso==i_,'base']=i_+':all'
zz=C.groupby('base').agg(iso=('iso','first'),km2=('km2','sum'),lat=('lat','mean'),lon=('lon','mean')); 
for i_ in ('HUN','SRB','POL','CZE','SVK','ROU','BGR','LTU','EST','BLR','MDA','ALB','BIH','MNE','KOS','HRV','CHE','DNK','NOR','FIN'):
    z=zz[zz.iso==i_]; big=z[z.km2>=900]
    for b_ in z.index[z.km2<900]:
        if len(big) and i_!='CHE': t_=big.index[((big.lat-z.lat[b_])**2+((big.lon-z.lon[b_])*.7)**2).argmin()]; MG[b_]=t_
C['base']=C.base.replace(MG); print('merged',len(MG))
BASES=C.groupby('base').agg(iso=('iso','first'),km2=('km2','sum'),lat=('lat','mean'),lon=('lon','mean'))
have=set(BASES.index); counts,parts=[],[]; bad=set()
def places(iso,s,sep=','):
    out=[]
    for p in s.split(sep):
        p=p.strip(); k,_,w=p.rpartition(':') if re.search(r':\.\d+$',p) else (p,'','1')
        if k[0]=='@': out+=[(b,float(w)) for b in BASES.index[BASES.iso==k[1:]]]; continue
        b=k if re.match('[A-Z]{3}:',k) else iso+':'+k; b=MG.get(b,b)
        (out.append((b,float(w))) if b in have else bad.add(b))
    d={}
    for b,w in out: d.setdefault(b,[]).append(w)
    return [(b,max(w)) for b,w in d.items()]
def add(country,scheme,years,rows,iso):   # rows: unit -> (places, [value per year])
    for u,(pl,vals) in rows.items():
        parts.extend((country,scheme,u,b,w) for b,w in (places(iso,pl) if isinstance(pl,str) else pl))
        counts.extend((country,y,scheme,u,v) for y,v in zip(years,vals) if v and v==v)
L=lambda t:[x.split(' | ') for x in t.split('\n')]; dep=lambda s:','.join(W.DEP[p.partition(':')[0]]+(':'+p.partition(':')[2] if ':' in p else '') for p in s.split())
F=rd('france.csv').pivot(index='unit',columns='year',values='people'); FM={'Seine':'75 92 93 94','Seine-et-Oise':'78 91 95','Corse':'2A 2B','Haut-Rhin':'68 90','Meurthe':'54','Moselle':'57'}; import unicodedata; ac=lambda x:unicodedata.normalize('NFD',x).encode('ascii','ignore').decode().lower(); NM0={ac(v):k for k,v in W.DEP.items()}; NM0.update({'seine-et-marne':'77','bas-rhin':'67','basses-alpes':'04','basses-pyrenees':'64','charente-inferieure':'17','cotes-du-nord':'22','loire-inferieure':'44','seine-inferieure':'76'}); NM={u:NM0[ac(u)] for u in F.index if ac(u) in NM0}
fr={u:(dep(FM.get(u) or NM[u]),F.loc[u].tolist()) for u in F.index if u in FM or u in NM}; print('France 1801 not placed:',[u for u in F.index if u not in fr])
add('France','1801',F.columns.tolist(),fr,'FRA'); add('France','1700',[1700],{a:(dep(c),[int(b)]) for a,b,c in L(W.FR1700)},'FRA'); add('France','1328',[1328],{a:(dep(c),[int(b)]) for a,b,c in L(W.FR1328)},'FRA')
S=rd('local/spain.csv').pivot(index='unit',columns='year',values='people'); add('Spain','regions',S.columns.tolist(),{u:(W.ESREG[u],S.loc[u].tolist()) for u in S.index},'ESP'); 0
add('Portugal','provinces',[1527,1801],{u:(c,[W.PT[y][i] for y in (1527,1801)]) for i,(u,c) in enumerate(W.PTU.items())},'PRT')
AUT={'Niederösterreich':[500,580,630,922,1028.2],'Oberösterreich':[335,380,450,526,626]}
import html
for f,n in (('steiermark','Steiermark'),('kaernten','Kärnten'),('salzburg','Salzburg'),('tirol','Tirol'),('vorarlberg','Vorarlberg'),('burgenland','Burgenland')):
    s=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',open(SRC+f'at_{f}.html',encoding='utf8',errors='replace').read()))); AUT[n]=[float((re.search(r'\b'+str(y)+r'(?:-\d\d-\d\d)? ?: (\d{2,3} \d{3})',s) or [0,'0'])[1].replace(' ',''))/1000 for y in (1527,1600,1700,1754,1800)]
print(AUT,[round(sum(v[i] for v in AUT.values())) for i in range(5)]); AB=set(C[C.iso=='AUT'].prov); add('Austria','Länder',[1527,1600,1700,1754,1800],{n:(n+(',Wien' if n[0]=='N' else ''),v) for n,v in AUT.items()},'AUT'); 
import data_new as W2; I=rd('local/italy.csv').pivot(index='unit',columns='year',values='people'); add('Italy','provinces',I.columns.tolist(),{u:(c,I.loc[u].tolist()) for u,c in L(W2.IT_PR)},'ITA'); print('Italy, provinces without a place',set(I.index)-{u for u,_ in L(W2.IT_PR)})
N=rd('local/netherlands.csv').pivot(index='unit',columns='year',values='people'); add('Netherlands','provinces',N.columns.tolist(),{u:(W.NLU[u],N.loc[u].tolist()) for u in N.index},'NLD')
Q=rd('local/england.csv').pivot(index='unit',columns='year',values='people'); add('England','counties',Q.columns.tolist(),{u:([('ENG:'+u,1.)],Q.loc[u].tolist()) for u in Q.index if 'ENG:'+u in have},'ENG'); print('England not placed',[u for u in Q.index if 'ENG:'+u not in have])
R=[k for k in O.KOU]; add('Korea','provinces',list(O.KO),{u:([('KOR:'+u,1.)],[v[i] for v in O.KO.values()]) for i,u in enumerate(R)},'KOR')
add('Balkans','sancaks',[1525],{a:(c,[int(b)]) for a,b,c in L(O.BA)},'BGR')
from wikipedia_page import text,tables,rows
R=rows(tables(text('ja','近代以前の日本の人口統計'))[4]); num=lambda x:float(re.sub(r'[^\d.]','',x) or 0); JK={a:b.replace('_',' ') for a,b in (l.split() for l in open(TXT+'kuni.txt',encoding='utf8'))}; jr={}
for r in R[1:]:
    if len(r)>=15 and r[1] in JK: jr[r[1]]=[num(r[i]) for i in (8,11,12,13,14)]
E1=rd('japan.csv').pivot(index='unit',columns='year',values='people'); ja={}
for k,u in JK.items():
    if 'JPN:'+u in have and u in E1.index: ja[u]=([('JPN:'+u,1.)],jr.get(k,[0]*5)+E1.loc[u].tolist())
print('Japan',len(ja),'missing',[u for u in E1.index if u not in ja][:8],[k for k in jr if JK[k] not in ja],[round(sum(v[1][i] for v in ja.values())/1e6,2) for i in range(5)]); ja['Ezo']=([('JPN:Ezo',1.)],[0,0,0,0,7100]+[{1721:18700,1750:26200,1756:27200,1786:31600,1792:32900,1798:34500,1804:54500,1822:74300,1828:78000,1834:81400,1840:77200,1846:85100}.get(y,0) for y in E1.columns]); add('Japan','kuni',[725,800,900,1150,1600]+E1.columns.tolist(),ja,'JPN')
C_=0
SW=rd('sweden_noncommercial.csv').pivot(index='unit',columns='year',values='people'); g=SW.groupby([O.SWS.get(u,u) for u in SW.index]).sum(); add('Sweden','counties',g.columns.tolist(),{u:(O.SWU.get(u,u),g.loc[u].tolist()) for u in g.index},'SWE')
import data_more as N; add('Sweden','single counties',[1805],{u:(u,[v]) for u,v in N.SE1805.items()},'SWE')   # the first count of every single county
IR=rd('ireland.csv').pivot(index='unit',columns='year',values='people'); g=IR.groupby([O.IRS.get(u,u) for u in IR.index]).sum(); add('Ireland','counties',g.columns.tolist(),{u:([('IRL:Ulster, north-east',1.)] if u[:3]=='Uls' else O.IRU.get(u,u),g.loc[u].tolist()) for u in g.index},'IRL'); add('Czechoslovakia','abs',[1495,1787],O.HU1,'SVK'); add('Romania','abs',[1495,1787],O.HU2,'ROU')
import data_more as N, openpyxl
import scotland as SCOT_; add('Scotland','counties',[1755,1801],{u:([('SCO:'+b,w) for b,w in q],v) for u,(q,v) in SCOT_.units().items()},'SCO')   # by parish where a shire holds several regions of today
add('Poland','voivodeships',[1578,1662],{a:(c,[float(v)*1000 for v in b.split()]) for a,b,c in L(N.PL_A)},'POL')
for i,y in enumerate((1000,1340,1650,1790)): add('Poland',f'lands {y}',[y],{a:(c,[float(b.split()[i])*float(k)*1000]) for a,b,k,c in L(N.PL_B)},'POL')
add('Germany','states',[1816],{a:(c,[float(b)*1000]) for a,b,c in L(N.DE)},'DEU'); tw=[eval(b.split()[2]) for a,b,c in L(N.NO_AMT)]; t65=[x-(8086 if x==12528 else 0) for x in tw]; add('Norway','counties',[1665,1769],{a:(c,[int(b.split()[0])+30000*q/sum(t65),int(b.split()[1])+x]) for (a,b,c),x,q in zip(L(N.NO_AMT),tw,t65)},'NOR'); import data_new as W2; ar=sum(W2.AR1495.values()); add('Spain','around 1510',[1510],{**{a:(c,[float(b)*1000]) for a,b,c in L(N.ES) if a!='Aragon'},**{k:(k,[250000*v/ar]) for k,v in W2.AR1495.items()}},'ESP')
w_=[r for r in openpyxl.load_workbook(SRC+'hsso1a.xlsx',data_only=True).active.iter_rows(values_only=True) if r[0]]; h_=[r for r in w_ if r[0]=='Jahr'][0]; v_=[r for r in w_ if str(r[0]).startswith('1798')][0]; add('Switzerland','cantons',[1798],{k:(N.CH[k],[v]) for k,v in zip(h_,v_) if k in N.CH},'CHE')
dk=pd.read_csv(HY+'denmark_parishes.csv').merge(pd.read_csv(HY+'denmark_coords.csv'),on='parish'); k_=C[C.iso=='DNK']; dk['b']=k_.base.values[cKDTree(k_[['lat','lon']].values).query(dk[['lat','lon']].values)[1]]; g=dk.groupby('b')['1787'].sum(); import data_gov as Z
dr=lambda b,v: (lambda r: r['Jutland'] if b.endswith('jylland') else ((v-Z.DK['Funen'][1])*r['Jutland']+Z.DK['Funen'][0])/v if b.endswith('Syddanmark') else sum(Z.DK[k][0] for k in('Zealand','Lolland-Falster'))/sum(Z.DK[k][1] for k in('Zealand','Lolland-Falster')))({k:a/c for k,(a,c) in Z.DK.items()}); print('Denmark 1769 against 1787',{b:round(dr(b,v),3) for b,v in g.items()})
add('Denmark','country parishes',[1769,1787],{b:([(b,.8 if b.endswith('Syddanmark') else 1.)],[v*dr(b,v),int(v)]) for b,v in g.items() if not b.endswith('Hovedstaden')},'DNK')
h18=np.nan_to_num(np.load(HY+'hyde35/popc_1800.npz')['g'][C.row.values,C.col.values].astype(float)).clip(0); mb=(.8*pd.Series(h18).groupby(C.base.values).sum()/h18.sum()+.2*BASES.km2/BASES.km2.sum())
def shared(units):
    "old units that cut through today's regions: their people go to the regions like HYDE's people of 1800 and a little like the land; region -> people"
    out={}
    for v,q in units:
        m=[(b,w*mb[b]) for b,w in q]; t=sum(x for _,x in m)
        for b,x in m: out[b]=out.get(b,0)+v*x/t
    return out
wal=[b for b in BASES.index if b[:4]=='WAL:']; f_=Q[1801].sum()/(8350859-45568); add('England','counties',list(N.WALES_ALL)+[1801],{**{'Wales':([(b,1.) for b in wal],list(N.WALES_ALL.values())+[None])},**{b:([(b,1.)],[None]*len(N.WALES_ALL)+[v]) for b,v in shared([(v*f_,[(MG.get('WAL:'+b,'WAL:'+b),w) for b,w in p.items()]) for v,p in N.WALES01.values()]).items()}},'WAL')   # the English numbers count the people the census missed; Wales gets the same addition
from pathlib import Path
ced=(C.iso=='RUS')&(((C.lat>61.2)&(C.lat<62.95)&(C.lon<32.0))|((C.lat>60.15)&(C.lat<=61.2)&(C.lon<30.4)&(C.lon>27.5))); fin=lambda P:sum(h18[(C.base=='FIN:'+b).values].sum()*w for b,w in P.items()); sv=fin({'South Karelia':1,'Kymenlaakso':.6}); sv=sv/(sv+h18[ced.values].sum()); so=fin(N.FI_OLDP); so=so/(so+h18[ced.values].sum()); print('part of the old province of Viipuri that is Finnish today',round(sv,2),'of Old Finland',round(so,2)); ald=[b for b in BASES.index if b[:4]=='ALD:']; fp=lambda p:[(x,w) for b,w in p.items() for x in (ald if b=='ALD' else ['FIN:'+b])]
add('Finland','provinces',[1850],{b:([(b,1.)],[v]) for b,v in shared([(v*1000*(sv if k=='Viipuri' else 1),fp(p)) for k,(v,p) in N.FI1850.items()]).items()},'FIN'); fb=[b for b in BASES.index if b[:4] in('FIN:','ALD:')]; add('Finland','old provinces',[1754,1769],{u:(fp(p),[x*(so if u=='Old Finland' else 1) for x in v]) for u,(v,p) in N.FI_54.items()},'FIN'); add('Finland','provinces and landscapes',[1800],{u:(fp(p),[v*(so if u in('Old Finland','Russian Finland') else 1)]) for u,(v,p) in {**N.FI_00,**N.FI_LS}.items()},'FIN')
import data_gov as Z
def olds(tab,pre):
    "old unit -> [(region of today, part of it that lay in the unit)]"
    q={}
    for l in tab.strip().split('\n'):
        a,b=l.split('|'); bs=[x for x in BASES.index if x[:4]==a[:4]] if a.endswith('*') else [a if a[3:4]==':' else pre+a]
        for x in bs:
            if x not in BASES.index: bad.add(x); continue
            for t in b.split(','): u,w=(t.split(':')+['1'])[:2]; q.setdefault(u,[]).append((x,float(w)))
    return q
import russia_1795 as R17   # Russia, Ukraine, Belarus, the Baltic lands, Moldova, Galicia: every old province is divided by its districts of 1857 and 1858. HYDE only helps where a border of today cuts a district
BK={u:[None if a is None else a[0]/a[1]*1e5 for a in v] for u,(v,p) in O.RU.items()}; cf=pd.Series(h18[ced.values]).groupby(C.base.values[ced.values]).sum(); w17=R17.work_out({u:v[3] for u,v in BK.items()},{b:float(n/cf.sum()*(1-so)) for b,n in cf.items() if b in('RUS:Leningrad','RUS:Karelia')})
print('Zyablovsky 1807 to Bruk and Kabuzan 1795, by large area:',{u:round(v,2) for u,v in w17['factor'].items()},'all',round(w17['general'],3)); ours=lambda b:b[:3] in R17.OURS and w17['cover'][b]>=.1
assert not [b for b in w17['whole'] if b and b not in BASES.index],'regions of the districts that the map does not know'; ru={b:v for b,v in w17['whole'].items() if ours(b)}
add('Russia','regions',[1678,1719,1782],{u:([(b,round(min(1,x),3)) for b,x in w17['big'][u][0] if ours(b) and x>=.0005],[None if x is None else x*w17['big'][u][1] for x in v[:3]]) for u,v in BK.items()},'RUS')
add('Russia','governorates',[1795],{b:([(b,1.)],[v]) for b,v in ru.items()},'RUS'); print('Russian governorates, Galicia, Bessarabia and East Prussia around 1795:',round(sum(ru.values())/1e6,2),'million in',len(ru),'regions; part of every large area inside our map',{u:round(v[1],3) for u,v in w17['big'].items()})
import silesia_1817 as SIL; g17=Z.G98**((1837-1817)/39); PL17={b:w17['whole'][b]*g17/Z.G98 for b in('POL:Subcarpathian','POL:Lesser Poland')}; print('Galician part of Poland 1817',{k:round(v) for k,v in PL17.items()}); add('Poland','Prussian provinces',[1817],{**{u:(q,[v]) for u,(v,q) in SIL.units(N.SILESIA).items()},**{a:(c,[int(b)]) for a,b,c in L(N.PL_C)},**{b[4:]:([(b,1.)],[v]) for b,v in PL17.items()}},'POL')
QR=olds(Z.P_RO,'ROU:'); VR={**{k:5.*sum(v) for k,v in {**Z.WAL,**{('Vaslui' if k=='Vaslui' else k):v for k,v in Z.MOL.items()}}.items()},'Bukowina':Z.GAL['Bukowina']}; del QR['Bukowina']; buk=VR.pop('Bukowina')*w17['galicia']['Bukowina']['ROU:Suceava']; QR['Dorohoi'].append(('UKR:Chernivtsi',.05)); assert set(QR)==set(VR),set(QR)^set(VR); ro={b:v for b,v in shared([(VR[u],q) for u,q in QR.items()]).items() if b[:3]=='ROU'}; ro['ROU:Suceava']+=buk   # Bukovina by its districts of 1857
add('Romania','districts',[1844],{b:([(b,1.)],[v]) for b,v in ro.items()},'ROU'); print('Wallachia and Moldavia',round(sum(ro.values())/1e6,2),'million in',len(ro),'regions')
raw=lambda us:{u:w17['units'][u] for u in us}
pickle_={'Russia':(1795,raw([u for u,(_,q) in w17['units'].items() if all(b[:3] in R17.OURS for b,x in q if x>.01) and u!='East Prussia'])),'Romania':(1844,{u:(VR[u],q) for u,q in QR.items() if u!='Dorohoi'}),'Poland':(1798,raw(('Wadowice','Bochnia','Sandec')))}
import pickle; pickle.dump(pickle_,open(B+'gov_raw.pkl','wb'))
import data_new as W2   # counts added on 28 December 2026
ev=lambda b: float(sum(float(x) for x in b.split('+')))
add('Spain','provinces 1594',[1594],{a:(c,[ev(b)]) for a,b,c in L(W2.ES1594)},'ESP'); add('Spain','provinces 1787',[1787],{a:(c,[ev(b)]) for a,b,c in L(W2.ES1787)},'ESP')
add('Italy','provinces of Naples 1561',[1561],{a:(c,[ev(b)]) for a,b,c in L(W2.IT1561)},'ITA'); IS=rd('local/italy_states.csv').set_index('state')
add('Italy','states',[int(y) for y in IS.columns if y!='1790'],{a:(c,[None if any(IS.loc[k,y]!=IS.loc[k,y] for k in b.split('+')) else float(sum(IS.loc[k,y] for k in b.split('+'))) for y in IS.columns if y!='1790']) for a,b,c in L(W2.IT_ST)},'ITA')
add('Portugal','hearths 1700',[1700],{u:(c,[W2.PT1700[i]]) for i,(u,c) in enumerate(W.PTU.items())},'PRT'); add('Romania','Moldavia 1772',[1772],{a:(c,[ev(b)]) for a,b,c in L(W2.MD1772)},'ROU')
SP=rd('local/sweden_palm.csv').set_index('county'); VO={'Värmland':'Värmland & Örebro','Örebro':'Värmland & Örebro','Västerbotten':'Far North','Norrbotten':'Far North','Gävleborg':'Middle North','Västernorrland':'Middle North','Jämtland':'Middle North'}; g=SP.groupby([O.SWS.get(VO.get(u,u),VO.get(u,u)) for u in SP.index]).sum(); print('Sweden, units not in the later counts:',set(g.index)-set(SW.groupby([O.SWS.get(u,u) for u in SW.index]).sum().index)); add('Sweden','estimates before 1700',[int(y) for y in g.columns],{u:(O.SWU.get(u,u),g.loc[u].tolist()) for u in g.index},'SWE')
IH=rd('ireland_houses_noncommercial.csv').set_index('county').rename(index={'Antrim':'Antrim & Down','Down':'Antrim & Down'}); IH=IH.groupby([O.IRS.get(u,u) for u in IH.index]).sum(); YI={1706:'1706',1725:'1725',1753:'1753',1791:'1791best'}; add('Ireland','houses',list(YI),{u:([('IRL:Ulster, north-east',1.)] if u[:3]=='Uls' else O.IRU.get(u,u),[float(IH.loc[u,c]) for c in YI.values()]) for u in IH.index},'IRL')
add('Belgium','departments 1802',[1802],{a:(c,[ev(b)]) for a,b,c in L(W2.BE1802)},'BEL')
be=C.iso.isin(['BEL','LUX']); lc=pd.read_csv(REPO+'research/map_1470/map_1470.csv'); al=C.iso.isin(['BEL','LUX','NLD','FRA','DEU']); d_,i_=cKDTree(C.loc[al,['lat','lon']].values).query(lc[['lat','lon']].values); lc=lc[d_<.08].assign(base=C.base[al].values[i_[d_<.08]]); g=lc.groupby('base').people.sum(); g=g[g.index.str[:3].isin(['BEL','LUX'])]; add('Belgium','map of 1470',[1470],{b:([(b,1.)],[v]) for b,v in g.items()},'BEL'); print('Belgium 1470',round(g.sum()),g.round(-2).to_dict())
print('Swiss cantons without a place',[v for v in N.CH.values() if 'CHE:'+v not in have]); print('places not found:',sorted(bad))
if OPEN: exec(open(MADE+'open_swap.py',encoding='utf8').read())   # the open map: only counts that may be passed on
pd.DataFrame(counts,columns='country year scheme unit value'.split()).to_csv(B+'counts0.csv',index=False); pd.DataFrame(parts,columns='country scheme unit base weight'.split()).to_csv(B+'parts0.csv',index=False); C.to_pickle(B+'cells.pkl'); print(len(counts),len(parts),C.base.nunique())
