"""明一統志 (1461): number of li (nominally 110 households) of every county."""
import re,sqlite3,pandas as pd
from numerals import value,CH
from older_books import plain
db=sqlite3.connect('pages.db')
N='(['+CH+'有]+)'
def ming():
    out=[]
    for t,s in sorted(db.execute("select title,text from p where title like '明一統志 (四庫全書本)/卷%'").fetchall()):
        vol=int(re.search(r'卷(\d+)$',t)[1]); s=plain(s)
        pre=''
        # units look like: 名縣 (note ... 編户N里)
        raw=db.execute('select text from p where title=?',(t,)).fetchone()[0]
        raw=re.sub(r'\{\{SKchar\|\d+\}\}','□',raw); raw=re.sub(r'\{\{YL\|([^{}]*)\}\}',r'\1',raw); raw=re.sub(r'\{\{SK anchor\|([^{}]*)\}\}',r'§\1',raw)
        for m in re.finditer(r'([^\s{}§|]{1,12})?\{\{SK notes\|([^{}]*)\}\}',raw):
            for q in re.finditer('編[户戶戸民]'+N+'(?:零)?里',m[2]):
                h=raw.rfind('§',0,m.start()); x,_=value(q[1].replace('有','')); out.append(dict(vol=vol,sect=raw[h+1:h+12].split('{')[0].split('\n')[0],unit=(m[1] or '')[-6:],li=x,pos=m.start(),note=m[2][:14]))
    return pd.DataFrame(out)
if __name__=='__main__':
    pd.set_option('display.width',200); pd.set_option('display.max_rows',200)
    d=ming(); d.rename(columns={'vol':'chapter','sect':'section','unit':'county'})[['chapter','section','county','li']].to_csv('ming_counties_1461.csv',index=False); print(len(d),d.vol.nunique(),d.li.sum(),d.li.isna().sum()); print(d.head(40).to_string()); print(d.sample(40,random_state=2).sort_index().to_string()); print(d.groupby('vol').li.agg(['count','sum']).T.to_string())
