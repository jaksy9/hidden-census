"""One table with every count: year, book, province or circuit, prefecture, households, people, what was counted, notes."""
import pandas as pd, re, numpy as np
from older_books import song,jin,yuan,yuanfeng_named
from numerals import value
rows=[]
W='https://zh.wikisource.org/wiki/'
# --- 1820
d=pd.read_pickle('d1820.pkl')
note={ '安慶府':'the book has 1,760,094; the total of the province is 3.70 million higher than its parts, so the value here is the total minus the other prefectures',
 '衢州府':'the book has 150,936 people in 166,650 households, which cannot be; value from the total of the province',
 '南陽府':'the text on Wikisource has 3,316,877; the total of the province calls for 2,316,877',
 '嘉定府':'one sign is misread on Wikisource (禹 for 萬)','雜谷直隸廳':'the word for persons is missing in the text',
 '荊州府':'one sign is misread on Wikisource; read from the photo of the page','荆州府':'one sign is misread on Wikisource; read from the photo of the page'}
val={'荊州府':3838377+317826,'荆州府':3838377+317826,'安慶府':5463416,'衢州府':1134866,'嘉定府':2065421,'雜谷直隸廳':261437}
for i,r in d.iterrows():
    n=r['name']; tot=n.endswith('*'); p=val.get(n,r.people)
    if n=='南陽府': p=r.people-1000000
    if r.prov=='新疆': continue
    rows.append(dict(year=1820,book='嘉慶重修一統志',region=r.prov,unit=(n[:-1]+' (printed total)') if tot else n,households=r.hh or None,people=p or None,counted='people of all ages, garrisons included',status='printed total' if tot else ('corrected' if n in val or n=='南陽府' else ('no count' if not p else 'as printed')),note=note.get(n,''),place=f'volume {r.vol}, page {r.page} of the scan'))
rows.append(dict(year=1820,book='嘉慶重修一統志',region='貴州',unit='黎平府',households=None,people=272898,counted='people of all ages, garrisons included',status='as printed',note='without the garrison of Guzhou',place='text search'))
s=song(); yf=yuanfeng_named()
for i,r in s.iterrows():
    if pd.isna(r.hh) or r['name']=='京城': continue
    c=r['name'].endswith('路'); y={'崇甯':1102,'崇寧':1102,'元豐':1080,'紹興':1162,'淳熙':1175}.get(r.year,1102)
    dated=pd.notna(r.year) and r.year; same=not dated and ((yf['name']==r['name'])&(yf.zhu+yf.ke==r.hh)).any()   # no year in the book, but the very number of 1080
    if same: y=1080
    rows.append(dict(year=y,book='宋史 地理志',region=r.lu,unit=r['name']+(' (printed total)' if c else ''),households=int(r.hh),people=None,counted='registered households (the persons in the book are mostly men only: '+(f'{int(r.persons):,}' if pd.notna(r.persons) and r.persons>100 else 'none')+')',status='printed total' if c else 'as printed',note='' if dated else 'the book gives no year; the same number stands in 元豐九域志' if same else 'the book gives no year',place=f'chapter {r.vol}'))
for i,r in yf.iterrows(): rows.append(dict(year=1080,book='元豐九域志',region=r.lu,unit=r['name'],households=r.zhu+r.ke,people=None,counted=f'registered households, resident {r.zhu:,} and guest {r.ke:,}',status='as printed',note='',place=f'chapter {r.vol}'))
j=jin()
for i,r in j.iterrows():
    if r['name'].endswith('路') or r.hh<500 and r['name']!='桓州': continue
    if r.year=='天德四年': continue
    rows.append(dict(year=1207,book='金史 地理志',region=r.lu,unit=r['name'],households=int(r.hh),people=None,counted='registered households',status='as printed',note='value of the last years of Taihe; the other prefectures may be of other years' if r.year=='泰和末' else '',place=f'chapter {r.vol}'))
u=yuan()
for i,r in u.iterrows():
    if r.hh<100: continue
    b=r.base; yy=1252 if b in('壬子年','憲宗') else 1270 if b=='至元七年' else 1330 if b=='至順' else 1290
    rows.append(dict(year=yy,book='元史 地理志',region=r.prov.split('，')[0],unit=r['name'],households=int(r.hh),people=int(r.persons) if pd.notna(r.persons) else None,counted='registered households and persons',status='as printed',note='' if b else 'year not given; the south is 1290',place=f'chapter {r.vol}'))
# --- Ming: only the two capital regions are given by prefecture
from older_books import plain,g,v,N,CH
sm=plain(g('明史/卷40')); h=[(m.start(),m[1]) for m in re.finditer(r'^=+\s*([^=\n]*?[府州])\s*=+\s*$',sm,re.M)]
Y={'洪武二十六年':1393,'弘治四年':1491,'萬曆六年':1578}
for m in re.finditer('(洪武二十六年|弘治四年|萬曆六年)[，]?(?:編)?[戶户]'+N+'(?:有奇)?[，]口'+N,sm):
    c=[n for a,n in h if a<m.start()]; a,b=v(m[2])[0],v(m[3])[0]
    k=sm.rfind('\n\n',0,m.start()); nm=re.match('\\s*([^，。\\s元唐宋]{1,5}?[府州])',sm[k:k+20]); 
    rows.append(dict(year=Y[m[1]],book='明史 地理志',region='南直隸' if m.start()>sm.find('===應天府') else '北直隸',unit=c[-1] if c else (nm[1] if nm else '?'),households=a,people=b,counted='tax households and persons (kept as a tax list, not a count)',status='as printed',note='',place='chapter 40'))
t=pd.DataFrame(rows); t.to_pickle('final.pkl'); t.to_csv('counts.csv',index=False)
mt=t[t.book=='明史 地理志']; print(mt.pivot_table(index=['region','unit'],columns='year',values='households',aggfunc='first').to_string())
print(t.groupby(['book','year','status'],sort=False).agg(n=('unit','size'),hh=('households','sum'),people=('people','sum')).to_string())
x=t[(t.year==1820)]; a=x[x.status!='printed total'].groupby('region',sort=False).people.sum(); b=x[x.status=='printed total'].groupby('region',sort=False).people.sum(); k=pd.DataFrame({'sum':a,'printed':b}); k['diff']=k['sum']-k.printed; k['pct']=(k['diff']/k.printed*100).round(2); print(k.to_string()); print(k[['sum','printed']].sum(), (k.pct.abs()<=.5).sum())
