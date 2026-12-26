"""Step 1: get the text of the old books from the official bulk file of Chinese Wikisource, only the parts that are needed (73 MB of 13 GB).
First: curl -O https://dumps.wikimedia.org/zhwikisource/20261201/zhwikisource-20261201-pages-articles-multistream-index.txt.bz2 and bunzip2 it to idx.txt.
Then: python3 fetch_books.py go. Writes pages.db."""
import re,bz2,urllib.request,time,os,sys,sqlite3
U='https://dumps.wikimedia.org/zhwikisource/20261201/zhwikisource-20261201-pages-articles-multistream.xml.bz2'
UA={'User-Agent':'hidden-census-research/1.0 (https://github.com/jaksy9/hidden-census)'}
SIZE=13244892602
P=re.compile(r'^(元豐九域志|太平寰宇記|宋史/卷0(8[5-9]|90)|金史/卷2[4-6]$|金史/卷4[67]$|元史/卷0(5[89]|6[0-3]|93)|明史/卷(4[0-6]|77)|大明一統志|明一統志|Page:.*嘉慶重修一統志|嘉慶重修一統志|欽定大清一統志|大清一統志|清史稿/卷(5[4-9]|[67][0-9]|120)|大?明會典|皇朝文獻通考 \(四庫全書本\)/卷0?(19|2[0-9])|元和郡縣|通典/卷1[78])')
off={}; allo=[]; last=-1
for l in open('idx.txt',encoding='utf-8'):
    o,i,t=l.rstrip('\n').split(':',2); o=int(o)
    if o!=last: allo.append(o); last=o
    if P.match(t): off.setdefault(o,set()).add(t)
allo=sorted(set(allo)); nxt=dict(zip(allo,allo[1:]+[SIZE]))
need=sorted(off); tot=sum(nxt[o]-o for o in need); print(len(need),'streams',tot/1e6,'MB',sum(map(len,off.values())),'pages',flush=True)
if len(sys.argv)<2: sys.exit()
db=sqlite3.connect('pages.db'); db.execute('create table if not exists p(title text primary key,text text)'); db.execute('create table if not exists done(o integer primary key)')
done={x[0] for x in db.execute('select o from done')}
# join streams that touch
runs=[]
for o in need:
    if o in done: continue
    if runs and runs[-1][1]==o and o-runs[-1][0]<40e6: runs[-1][1]=nxt[o]; runs[-1][2].append(o)
    else: runs.append([o,nxt[o],[o]])
print(len(runs),'requests',flush=True)
import html
for a,b,os_ in runs:
    r=urllib.request.Request(U,headers={**UA,'Range':f'bytes={a}-{b-1}'}); d=urllib.request.urlopen(r,timeout=120).read(); assert len(d)==b-a
    for o in os_:
        x=bz2.decompress(d[o-a:nxt[o]-a]).decode('utf-8')
        for m in re.finditer(r'<page>\s*<title>(.*?)</title>(.*?)</page>',x,re.S):
            t=html.unescape(m[1])
            if t in off[o]:
                k=re.search(r'<text[^>]*?(?:/>|>(.*?)</text>)',m[2],re.S); db.execute('insert or replace into p values(?,?)',(t,html.unescape(k[1] or '') if k else ''))
        db.execute('insert into done values(?)',(o,))
    db.commit(); time.sleep(.4)
print('pages',db.execute('select count(*) from p').fetchone())
