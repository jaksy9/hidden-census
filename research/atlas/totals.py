"""How many people lived in every country in every century: three published world estimates and, where there are counts, the counts"""
import numpy as np, pandas as pd, sys, re
from wikipedia_page import text,tables,rows
from method import *
CEN=[1000,1100,1200,1300,1400,1500,1600,1700,1800]
G={ # group: (today's countries or old regions, McEvedy row, Maddison row)
'England and Wales':('ENG WAL','1a.',None),'Scotland':('SCO','1b.',None),'Ireland':('IRL','1c.',None),'Denmark':('DNK FRO','2a.','Denmark'),'Sweden':('SWE','2b.','Sweden'),'Norway':('NOR','2c.','Norway'),'Finland':('FIN ALD','2d.','Finland'),'France':('FRA MCO','3.','France'),
'Belgium and Luxembourg':('BEL LUX','4a.','Belgium'),'Netherlands':('NLD','4b.','Netherlands'),'Germany':('DEU','5.','Germany'),'Poland':('POL','6.','Poland'),'Czech lands and Slovakia':('CZE SVK','8.','Czechoslovakia'),'Switzerland':('CHE LIE','9a.','Switzerland'),'Austria':('AUT','9b.','Austria'),'Hungary':('HUN','10.','Hungary'),'Romania':('ROU','11.','Romania'),
'Spain':('ESP AND GIB','12a.','Spain'),'Portugal':('PRT','12b.','Portugal'),'Italy':('ITA SMR VAT','13.','Italy'),'Former Yugoslavia':('SRB KOS BIH HRV SVN MNE MKD','14a.','Yugoslavia'),'Albania':('ALB','14b.','Albania'),'Greece':('GRC','14c.','Greece'),'Bulgaria':('BGR','14d.','Bulgaria'),'Turkey in Europe':('TUR','14e.',None),
'Russia, Ukraine, Belarus, Baltic':('RUS UKR BLR LTU LVA EST MDA','7.',None),'Iceland':('ISL','15c.',None),'Malta':('MLT','15b.',None),
'China':('CNP','4c.',None),'Korea':('KOR','5.',None),'Japan':('JPN','6.',None)}
J=text('ja','歴史上の推定地域人口'); TJ=tables(J)
def me(i,key):
    R=rows(TJ[i]); h=R[0]
    for r in R[1:]:
        o=len(r)-len(h); n=r[o if o>0 else 0]
        if n.startswith(key): return {int(h[j]):float(re.sub(r'[^\d]','',r[j+o]))*1000 for j in range(len(h)) if re.fullmatch(r'\d+',h[j]) and 900<int(h[j])<1860 and 0<=j+o<len(r) and re.sub(r'[^\d]','',r[j+o])}
RM=rows(tables(text('en','Demographics of Europe'))[1]); MA={re.sub(r'\W+$','',r[1]):{y:float(re.sub(r'[^\d]','',r[k]))*1000 for y,k in ((1000,3),(1500,4),(1600,5),(1700,6),(1820,7)) if k<len(r) and re.sub(r'[^\d]','',r[k])} for r in RM[1:] if len(r)>7}
OWN={# Norway: 1665, 1769 and 1801 counted, 1701 estimated from a list of men; before that the usual Norwegian estimates (300-560 thousand in 1300, under 200 thousand in the 1530s)
'Norway':{1300:(400e3,300e3,560e3),1500:(190e3,150e3,300e3),1600:(290e3,230e3,400e3),1665:(440e3,410e3,480e3),1701:(504e3,470e3,560e3),1769:(724e3,715e3,750e3),1801:(883e3,875e3,900e3)},
# Finland in today's borders: 1647 and 1700 after Voutilainen, Helske and Hogmander 2020, 1800 counted; about 250 thousand in the 16th century; 1500 is the middle of McEvedy and Jones and Maddison
'Finland':{1500:(173e3,100e3,300e3),1570:(250e3,200e3,350e3),1647:(390e3,340e3,440e3),1700:(345e3,280e3,405e3),1800:(911e3,880e3,960e3)},
# Czech lands and Slovakia: 1800 from the counts of 1784-1820 with the usual correction for the people they missed; 1700 from the salt census of 1702 in Bohemia and the later size of Moravia, Silesia and Slovakia against Bohemia
'Hungary':{1495:(1.15e6,1.02e6,1.4e6),1800:(3.1e6,2.95e6,3.5e6)},   # Kubinyi 1996 for 1495 and Schwartner's table of 1805, cut to today's borders
'Czech lands and Slovakia':{1700:(3.6e6,3.1e6,4.6e6),1800:(6.68e6,6.1e6,7.0e6)},
# Russia, Ukraine, Belarus, the Baltic lands and Moldova: 1800 = the regions of 1795 in russia_1795.py (Bruk and Kabuzan's people of 1795 without those beyond the edge of our map, and the lands that they leave out), 38.14 million, grown by 0.8 % a year;
# 1700 between their numbers of 1678 and 1719 with the same addition for the lands they leave out, Bessarabia among them. `python research/atlas/russia_1795.py` shows both sums. The low end keeps close to HYDE and McEvedy and Jones, who are lower
'Russia, Ukraine, Belarus, Baltic':{1700:(19.1e6,15.5e6,22.5e6),1800:(39.7e6,36e6,42.4e6)},
# Former Yugoslavia in 1800: about 3.0 million in Slovenia, Croatia, northern Serbia and Cetinje by old counts (habsburg_1805.py), and 2.5 million in the other lands, which nobody counted: as many as before. HYDE and the two books have 4.0 to 4.75 million for all
'Former Yugoslavia':{1800:(5.5e6,4.8e6,6.3e6)},
'England and Wales':{1086:(1.75e6,1.4e6,2.2e6),1290:(5.05e6,4.3e6,5.8e6),1377:(2.65e6,2.3e6,3.1e6)},   # England from our maps of 1086, 1290, 1377 plus about 5 % for Wales
'China':{1102:(94.9e6,82e6,110e6),1393:(71.7e6,63e6,84e6),1820:(353.5e6,328e6,392e6)},
'Korea':{1400:(5.73e6,4.5e6,8e6),1500:(9.42e6,5.5e6,10.5e6),1600:(11.72e6,9e6,14e6),1700:(14.35e6,9.5e6,16e6),1750:(18.65e6,12e6,19.5e6),1790:(18.22e6,12e6,19e6)},
# Germany: Pfister and Fertig 2010 cut to today's borders with the counts of 1816 (x .861); the wide end is McEvedy and Jones. Maddison and HYDE count the borders of 1871 or more
'Germany':{1500:(7.0e6,5.6e6,9.2e6),1600:(11.0e6,9.3e6,12.6e6),1700:(9.9e6,8.9e6,13e6),1750:(13.4e6,12.4e6,15e6),1800:(16.7e6,15.9e6,18.2e6)},
'Austria':{1500:(1.42e6,1.2e6,2.0e6),1527:(1.516e6,1.3e6,1.75e6),1600:(1.805e6,1.6e6,2.0e6),1700:(2.12e6,1.95e6,2.3e6),1754:(2.728e6,2.65e6,2.8e6),1800:(3.064e6,3.0e6,3.13e6)},
'Italy':{1000:(5.2e6,3.8e6,7e6),1100:(6.5e6,4.9e6,8.5e6),1300:(12.5e6,10.3e6,14.5e6),1400:(8.0e6,6.6e6,9.6e6),1500:(9.0e6,8.0e6,10.5e6),1600:(13.27e6,12.1e6,14.0e6),1700:(13.48e6,12.6e6,14.3e6),1800:(18.09e6,17.4e6,18.8e6)},
'Japan':{900:(5.9e6,4.4e6,7.0e6),1150:(6.2e6,5.5e6,7.0e6),1280:(6.0e6,5.6e6,8.5e6),1450:(10e6,8e6,13e6),1600:(15e6,12.27e6,19e6),1700:(28.3e6,26e6,30e6),1800:(30.6e6,29e6,33e6)}}
FL={1000:.30,1100:.28,1200:.25,1300:.22,1400:.22,1500:.18,1600:.15,1700:.12,1800:.08}   # my choice: no range is narrower than this unless there are counts
def ip(d,y,gap=160):
    Y=sorted(d); 
    if y in d: return d[y]
    a=[t for t in Y if t<y]; b=[t for t in Y if t>y]
    if a and b and b[0]-a[-1]<=gap*2: w=(y-a[-1])/(b[0]-a[-1]); return float(np.exp((1-w)*np.log(d[a[-1]])+w*np.log(d[b[0]])))
    return None
pre=C.base.str.split(':').str[0]; eu=(C.area=='EU'); keep=np.ones(len(C),bool); keep&=~((C.iso=='RUS')&(C.lon>=60)); keep&=~((C.iso=='TUR')&~((C.lat>40.0)&(C.lon<29.05)&~((C.lat<40.45)&(C.lon>26.6)|(C.lat<40.25)&(C.lon>26.2)))); keep&=~((C.iso=='RUS')&(C.lat<45.5)&(C.lon>37))
C['group']=''
for g_,(p,_,_) in G.items(): C.loc[pre.isin(p.split())&keep,'group']=g_
C.loc[C.iso.isin(['MNG','TWN'])&(C.group==''),'group']='Mongolia'; C.loc[C.iso=='TWN','group']=np.where(C.group[C.iso=='TWN']=='China','China','Taiwan'); C.loc[(pre=='CNO'),'group']='China beyond the provinces'
hy={y:pd.Series(hyde(y)).groupby(C.group.values).sum() for y in CEN}; out=[]
for g_ in [x for x in C.group.unique() if x]:
    p,mk,mk2=G.get(g_,(None,None,None)); M=me(10 if g_ in('China','Korea','Japan') else 7,mk) if mk else None
    if g_=='France': M.pop(1600)     # printed as 10,500 thousand between 15,000 and 21,000: a slip in the page
    for y in CEN:
        s={'HYDE':hy[y][g_]}; 
        if M and ip(M,y): s['McEvedy']=ip(M,y)
        if mk2 in MA and ip(MA[mk2],y,260): s['Maddison']=ip(MA[mk2],y,260)
        s={k:v for k,v in s.items() if v}; f=FL[y]; o=OWN.get(g_,{}); own=None
        if o and min(o)<=y<=max(o)+20 or (g_=='China' and y==1800): c=ip({k:v[0] for k,v in o.items()},min(y,max(o)),400); own=c,ip({k:v[1] for k,v in o.items()},min(y,max(o)),400),ip({k:v[2] for k,v in o.items()},min(y,max(o)),400); near=min(abs(k-y) for k in o)
        L=list(s.values())
        if not L: print('nothing for',g_,y); L=[1.]
        if own and near<=30: c,lo,hi=own
        elif own and near<=60: c=float(np.exp(.5*np.log(own[0])+.5*np.mean(np.log(L)))); lo,hi=min(own[1],c*(1-f)),max(own[2],c/(1-f))
        else:
            if g_=='Korea': L=[L[1],L[1]*5.73/3.5] if len(L)>1 else L
            c=float(np.exp(np.median(np.log(L)))) if len(L)>2 else float(np.exp(np.mean(np.log(L)))); lo,hi=min(min(L),c*(1-f)),max(max(L),c/(1-f))
        out.append(dict(group=g_,year=y,people=c,low=lo,high=hi,**s))
t=pd.DataFrame(out)
# Former Yugoslavia before 1800: HYDE and the two books are too low in 1800 by what they miss in the Habsburg lands. Nobody counted the earlier people, so their curve keeps its shape and is raised as in 1800. Else the other Balkan lands would lose 5 to 10 %, Albania up to 11 %, without any new count
j=(t.group=='Former Yugoslavia')&(t.year<1800); z=t[(t.group=='Former Yugoslavia')&(t.year==1800)].iloc[0]; z=z.people/np.median([z.HYDE,z.McEvedy,z.Maddison]); t.loc[j,'people']*=z; t.loc[j,'high']*=z; print('Former Yugoslavia before 1800 raised by',round(z,3))
# China between the counts: the wars and epidemics make a straight line between counts wrong, so the published curve gives the shape
c=t.group=='China'; M=me(10,'4c.'); own=OWN['China']
for y in CEN:
    r=c&(t.year==y); near=min(own,key=lambda k:abs(k-y)); adj={k:own[k][0]/ip({**M,1820:373e6},k) for k in own}; a=float(np.interp(y,sorted(adj),[adj[k] for k in sorted(adj)])); v=M[y]*a; h=hy[y]['China']; f=FL[y]+(.1 if min(abs(k-y) for k in own)>50 else 0); t.loc[r,['people','low','high']]=[v,min(v*(1-f),h),max(v/(1-f),h)]
r=c&(t.year==1100); t.loc[r,['people','low','high']]=[94.5e6,82e6,110e6]; r=c&(t.year==1400); t.loc[r,['people','low','high']]=[72.5e6,63e6,85e6]
t.assign(**{k:t[k].round(-3) for k in t.columns if k not in('group','year')}).to_csv(B+'totals.csv',index=False); C.to_pickle(B+'cells3.pkl')
p=t.pivot(index='group',columns='year',values='people')/1e6; print(p.round(1).to_string()); e=[g_ for g_ in p.index if g_ not in('China','Korea','Japan','Mongolia','Taiwan','China beyond the provinces')]; print('Europe',p.loc[e].sum().round(1).tolist(),'HYDE',[round(hy[y][e].sum()/1e6,1) for y in CEN]); print('HYDE China',[round(hy[y]['China']/1e6,1) for y in CEN],'Korea',[round(hy[y]['Korea']/1e6,1) for y in CEN],'Japan',[round(hy[y]['Japan']/1e6,1) for y in CEN])
q=t[t.group.isin(['China','France','Germany','England and Wales','Japan','Korea'])&t.year.isin([1000,1200,1300,1500,1700])]; print((q.assign(r=(q.low/1e6).round(1).astype(str)+'-'+(q.high/1e6).round(1).astype(str)).pivot(index='group',columns='year',values='r')).to_string())
