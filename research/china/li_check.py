"""The county values (li) of 1461 against real counts of prefectures: 18 around Nanjing in 1393, 8 around Beijing in 1491. Writes li_check.csv, which china_maps.py uses for the range of a single prefecture."""
import pandas as pd, numpy as np
C=pd.read_csv('counts.csv'); m=pd.read_csv('ming_counties_1820.csv')
north=['順天府','保定府','河間府','真定府','順德府','廣平府','大名府','永平府']; south=['應天府','鳳陽府','蘇州府','松江府','常州府','鎮江府','揚州府','淮安府','廬州府','安慶府','太平府','寧國府','池州府','徽州府','廣德州','徐州','滁州','和州']
m['unit']=m.ming_prefecture.where(m.chapter<=18); m['where']=m.unit.map({**{u:'Beijing 1491' for u in north},**{u:'Nanjing 1393' for u in south}}); q=m.dropna(subset=['where']).groupby(['where','unit']).li.sum().reset_index(); y=C[C.book=='明史 地理志']
q['count_']=[y[(y.unit==u)&(y.year==(1491 if w.startswith('B') else 1393))].households.iloc[0] for w,u in zip(q['where'],q.unit)]; q.to_csv('li_check.csv',index=False)
for w,x in q.groupby('where'): a,b=x.li/x.li.sum(),x.count_/x.count_.sum(); print(w,len(x),'prefectures, in the wrong place',round(50*np.abs(a-b).sum(),1),'%')
