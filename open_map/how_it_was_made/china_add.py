"""China: the prefectures of 1820 are the regions; the counts of 1102, 1207 (north) and 1290 (south) come with their own borders, cut by where people lived in 1820"""
import numpy as np, pandas as pd, sys, os
A='/home/claude/night/atlas/open/'; B='/home/claude/night/bridge/'; sys.path.insert(0,B)
from units import Y1290, Y1207
G=np.load(B+'ground.npz'); p11,p20,c=G['p11'],G['p20'],G['c1820']; m={y:pd.read_csv(B+f'china_map_{y}.csv').set_index('id') for y in (1102,1393,1820)}
OP=pd.read_csv(A+'china_open.csv'); f={(a,b):p/q for a,b,p,q in OP[['year','id','counted_in_book','counted_in_table']].values}   # open version: only counts that stand in our own reading of the old books
C=pd.read_pickle(A+'cells.pkl'); step=1/24; LO,LA=np.meshgrid(np.arange(73+step/2,136,step),np.arange(54-step/2,17,-step)); LO,LA=LO.ravel(),LA.ravel(); ca=((90-LA)*12).astype(int)*4320+((LO+180)*12).astype(int)
ok=np.isin(p20,m[1820].index); d=pd.DataFrame(dict(a=ca[ok],p=p20[ok])).groupby(['a','p']).size().reset_index(name='n').sort_values('n').drop_duplicates('a',keep='last').set_index('a').p
C['key']=C.row*4320+C.col; k=C.key.map(d); hit=k.notna()&C.iso.isin(['CHN','TWN','VNM','MMR','LAO','PRK','RUS','HKG','MAC','MNG']); C.loc[hit,'base']='CNP:'+k[hit].astype(int).astype(str)
C.loc[(C.iso=='CHN')&~hit,'base']='CNO:'+C.prov[(C.iso=='CHN')&~hit]; print('cells in the 1820 prefectures',hit.sum(),'other Chinese cells',((C.iso=='CHN')&~hit).sum())
tot=pd.Series(c[ok]).groupby(p20[ok]).sum(); X=pd.DataFrame(dict(a=p11,b=p20,c=c))[ok&(p11>0)].groupby(['a','b']).c.sum()
W={}
for (a,b),v in X.items(): W.setdefault(a,{})[b]=v/tot[b]
counts,parts=[],[]
def unit(s,y,u,ids,val):
    w={}
    for i in ids:
        for b,x in W.get(i,{}).items(): w[b]=w.get(b,0)+x
    if not w or not val: return
    parts.extend(('China',s,u,f'CNP:{b}',round(x,4)) for b,x in w.items() if x>.002); counts.append(('China',y,s,u,val))
for i,r in m[1102].iterrows():
    if (1102,i) in f: unit('1102',1102,f'{i} {r["name"][:40]}',[i],r.people)
for y in (1393,1820):
    for i,r in m[y].iterrows():
        if y==1820 and (y,i) not in f: continue
        counts.append(('China',y,str(y),f'{i} {r["name"]}',r.people*f.get((y,i),1.))); parts.append(('China',str(y),f'{i} {r["name"]}',f'CNP:{i}',1.))
N,S=pd.read_csv(B+'north_1207.csv').set_index('unit'),pd.read_csv(B+'south_1290.csv').set_index('unit')
for y,D,T,col,per in ((1207,Y1207,N,'households_1207',6.36),(1290,Y1290,S,'households_1290',4.46)):
    for r,l in D.items():
        for u,i in l:
            if u in T.index: v=T.loc[u,col]; unit(str(y),y,u,i if isinstance(i,tuple) else (i,),float(np.sum(v))*per)
# 1223: households of the Song in the south by circuit (Wenxian tongkao, chapter 11; the printed total is 12,670,801, the rows give 12,670,901)
SONG={'Liangzhe':2220321,'JiangnanE':1046272,'JiangnanW':2267983,'Huainan':127369+218250,'GuangnanE':445906,'GuangnanW':528220,'JinghuS':1251202,'JinghuN':369820,'Fujian':1599214,'Jingxi':6252,'Chengdu':1139790,'Lizhou':401174,'Zizhou':841129,'Kuizhou':207999}
jin={j for r,l in Y1207.items() for u,i in l for j in (i if isinstance(i,tuple) else (i,))}
for r_,v_ in SONG.items(): unit('1223',1223,r_,[i for i in m[1102].index if m[1102].region[i]==r_ and i not in jin],v_*5.4)
# one joined table for 1207 and one for 1290: the half without a count in that year keeps its own pattern and gets a level between its neighbours in time
cc=pd.DataFrame(counts,columns='country year scheme unit value'.split()); pp=pd.DataFrame(parts,columns='country scheme unit base weight'.split()); north,south=set(pp[pp.scheme=='1207'].base),set(pp[pp.scheme=='1290'].base)-set(pp[pp.scheme=='1207'].base)
def level(y,bs): x=pp[(pp.scheme==y)&pp.base.isin(bs)].merge(cc[cc.scheme==y],on='unit'); return (x.weight*x.value).sum()/(1 if y in('1393','1820') else 1) if y in('1393','1820') else sum(v*pp[(pp.scheme==y)&(pp.unit==u)&pp.base.isin(bs)].pipe(lambda q:(q.weight*q.base.map(lambda b:tot[int(b[4:])])).sum())/pp[(pp.scheme==y)&(pp.unit==u)].pipe(lambda q:(q.weight*q.base.map(lambda b:tot[int(b[4:])])).sum()) for u,v in zip(cc[cc.scheme==y].unit,cc[cc.scheme==y].value))
mix=lambda a,b,w:float(np.exp((1-w)*np.log(a)+w*np.log(b))); n07,s90,s23=level('1207',north),level('1290',south),level('1223',south); n90=mix(n07,level('1393',north),83/186); print(f'millions: north 1207 {n07/1e6:.1f}, south 1223 {s23/1e6:.1f}, south 1290 {s90/1e6:.1f}, north 1290 between {n90/1e6:.1f}')
for y,o,f in (('1207','1223',1.),('1290','1207',n90/n07)):
    for sc,k in ((y,1.),(o,f)):
        for u,v in zip(cc[cc.scheme==sc].unit,cc[cc.scheme==sc].value):
            counts.append(('China',int(y),'joined '+y,sc+' '+u,v*k)); parts.extend(('China','joined '+y,sc+' '+u,b,w) for b,w in pp[(pp.scheme==sc)&(pp.unit==u)][['base','weight']].values)
P=pd.DataFrame(counts,columns='country year scheme unit value'.split()); print(P.groupby('year').value.agg(['size','sum']))
pd.concat([pd.read_csv(A+'counts0.csv'),P]).to_csv(A+'counts.csv',index=False); pd.concat([pd.read_csv(A+'parts0.csv',dtype={'scheme':str}),pd.DataFrame(parts,columns='country scheme unit base weight'.split())]).to_csv(A+'parts.csv',index=False); C.drop(columns='key').to_pickle(A+'cells2.pkl')
