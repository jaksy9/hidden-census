"""The county values (li) of 1461 against real counts of prefectures: 15 around Nanjing in 1393, 8 around Beijing in 1491. Writes li_check.csv, which china_maps.py uses for the range of a single prefecture."""
import pandas as pd, numpy as np
C=pd.read_csv('counts.csv'); m=pd.read_pickle('ming_placed.pkl'); L=[]; cur=None; seen={}
north=dict(zip(['大興縣','清苑縣','河間縣','真定縣','邢臺縣','永年縣','元城縣','盧龍縣'],['順天府','保定府','河間府','真定府','順德府','廣平府','大名府','永平府']))   # first county of every prefecture
one={6:'應天府',7:'鳳陽府',8:'蘇州府',9:'松江府',10:'常州府',11:'鎮江府',12:'揚州府',13:'淮安府'}; two={14:('廬州府','安慶府','懷寧'),15:('太平府','寧國府','宣城'),16:('池州府','徽州府','歙'),17:('廣德州','廣德州','x')}
for r in m.itertuples():
    if r.chapter<=5: cur=north.get(r.name,cur); L.append(('Beijing 1491',cur))
    elif r.chapter in one: L.append(('Nanjing 1393',one[r.chapter]))
    elif r.chapter in two: a,b,k=two[r.chapter]; seen[r.chapter]=seen.get(r.chapter) or (b if k in r.name else None); L.append(('Nanjing 1393',seen[r.chapter] or a))
    else: L.append((None,None))
m['where'],m['unit']=zip(*L); q=m.dropna(subset=['unit']).groupby(['where','unit']).li.sum().reset_index(); y=C[C.book=='明史 地理志']
q['count_']=[y[(y.unit==u)&(y.year==(1491 if w.startswith('B') else 1393))].households.iloc[0] for w,u in zip(q['where'],q.unit)]; q.to_csv('li_check.csv',index=False)
for w,x in q.groupby('where'): a,b=x.li/x.li.sum(),x.count_/x.count_.sum(); print(w,len(x),'prefectures, in the wrong place',round(50*np.abs(a-b).sum(),1),'%')
