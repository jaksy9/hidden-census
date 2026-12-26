"""Households (and persons) by prefecture in the older books: 宋史 1102, 元豐九域志 1080, 金史 1207, 元史 1290."""
import re,sqlite3,pandas as pd
from numerals import value,CH
db=sqlite3.connect('pages.db'); g=lambda t:(db.execute('select text from p where title=?',(t,)).fetchone() or [''])[0]
def plain(s):
    s=re.sub(r'<ref[^>]*>.*?</ref>|<ref[^>]*/>|<!--.*?-->','',s,flags=re.S); s=re.sub(r'-\{([^{}]*)\}-',r'\1',s); s=re.sub(r'\{\{SKchar\|\d+\}\}','□',s)
    for _ in range(4):
        n=re.sub(r'\{\{([^{}]*)\}\}',lambda m:m[1].split('|')[-1] if '|' in m[1] else '',s)
        if n==s: break
        s=n
    return re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]',r'\1',s)
N='(['+CH+'有]+)'
def v(x): return value(x.replace('有','')) if x else (None,False)
def song():
    out=[]; lu=''
    for k in range(85,91):
        s=plain(g(f'宋史/卷0{k}')); heads=[(m.start(),len(m[1]),m[2].strip()) for m in re.finditer(r'^(=+)\s*(.*?)\s*=+\s*$',s,re.M)]
        for i,(a,l,n) in enumerate(heads):
            b=heads[i+1][0] if i+1<len(heads) else len(s); t=s[a:b]
            if n.endswith('路'): lu=n
            body=t.split('\n',1)[1] if '\n' in t else ''
            m=re.search('(崇甯|崇寧|元豐|紹興|紹熙|嘉定|政和|淳熙|宣和|隆興|乾道|慶元|端平|寶祐|咸淳|大觀|主客)?(?:元年|[一二三四五六七八九十]+年)?[，]?[戸戶户]'+N,body)
            if m:
                q=re.search('[口]'+N,body[m.end():m.end()+60]); a1,r1=v(m[2]); a2,r2=v(q[1]) if q else (None,False)
                out.append(dict(vol=k,lu=lu,name=n,year=m[1],hh=a1,persons=a2,rep=r1 or r2,snip=body[max(0,m.start()-12):m.end()+30].replace('\n','')))
            elif l>=4 or not n.endswith('路'): out.append(dict(vol=k,lu=lu,name=n,year=None,hh=None,persons=None,rep=False,snip=body[:50].replace('\n','')))
    return pd.DataFrame(out)
if __name__=='__main__':
    pd.set_option('display.width',230); pd.set_option('display.max_rows',500); pd.set_option('display.max_colwidth',70)
    d=song(); print(len(d),d.hh.notna().sum(),d.hh.sum(),d.persons.sum(),d.year.value_counts().to_dict()); print(d[d.hh.isna()|d.rep|d.year.isna()].to_string())
    print(d.groupby('lu',sort=False).agg(n=('hh','count'),hh=('hh','sum')).to_string())
def paras(s): return [p.strip() for p in s.split('\n') if p.strip()]
def jin():
    out=[]; lu=''; last=None
    for k in (24,25,26):
        for p in paras(plain(g(f'金史/卷{k}'))):
            if re.match(r'^[^，。]{2,6}路[，。]',p) and '戶' not in p[:200]: lu=re.match(r'^([^，。]{2,6}路)',p)[1]
            m=re.match(r'^([^，。\s]{1,7}?[府州軍路])[，。]',p)
            if not m: continue
            for q in re.finditer('(天德[一二三四元]+年|泰和末|大定[一二三四五六七八九十]+年|貞祐)?[^。]{0,3}[戶户]'+N,p):
                x,r=v(q[2]); out.append(dict(vol=k,lu=lu,name=m[1],year=q[1],hh=x,rep=r,snip=p[max(0,q.start()-14):q.end()+12])) if x and x>400 else None
    return pd.DataFrame(out)
def yuan():
    out=[]; prov=''
    for k in range(58,64):
        for p in paras(plain(g(f'元史/卷0{k}'))):
            m=re.match(r'^[:：]*([^，。、\s]{1,9}?(?:路|府|州|軍|司|寨))[，。]',p)
            q=re.search('[戶户]'+N+'(?:有奇)?[，]口'+N,p) or re.search('[戶户]'+N+'()',p)
            if re.search('行中書省|中書省',p[:14]): prov=p[:12]
            if m and q:
                a,r1=v(q[1]); b,r2=v(q[2]) if q[2] else (None,False)
                n=re.search('(至元七年|壬子年|至順|至元二十七年|憲宗)[^。]{0,8}數',p)
                out.append(dict(vol=k,prov=prov,name=m[1],hh=a,persons=b,rep=r1 or r2,base=n[1] if n else None,sub=p[0] in ':：',snip=p[max(0,q.start()-14):q.end()+25]))
    return pd.DataFrame(out)
def yuanfeng():
    """1080: resident (主) and guest (客) households"""
    out=[]
    for k in range(1,10):
        s=plain(g(f'元豐九域志 (四庫全書本)/卷0{k}')); L=paras(s); lu=''; name=''
        for i,p in enumerate(L):
            if re.fullmatch(r'\S{1,6}路',p): lu=p
            m=re.search('[戸戶户](?:口)?主'+N+'(?:[^客]{0,3}客'+N+')?',p)
            if m:
                # the entry starts at the closest earlier line that names rank + prefecture
                nm='?'
                for j in range(i,max(-1,i-7),-1):
                    if L[j].startswith('地里'):
                        q=re.sub('^(?:□|四京|南京|北京|西京)*(?:大都督府|中都督府|下都督府|都督府|同下州|同下|次府|[輔望雄緊上中下]州?(?=[^，]{1,3}[州軍監府]))','',L[j-1]); w=re.match('(.{1,3}?(?:州|府|軍|監))',q)
                        if w and not L[j-1].startswith('古'): nm=w[1]
                        head=L[j-1][:24]; break
                else: head=L[i-1][:24]
                a,r1=v(m[1]); b,r2=v(m[2]) if m[2] else (0,False)
                out.append(dict(vol=k,lu=lu,name=nm,zhu=a,ke=b,rep=r1 or r2,head=head,snip=p[max(0,m.start()-4):m.end()+8]))
    return pd.DataFrame(out)
NAMES80={19:'蔡州',50:'安肅軍',58:'同州',65:'虢州',131:'蘇州',132:'潤州',177:'岳州',220:'三泉縣'}   # heading lost or misprinted in the text; named by place in the order of the book
FIX80={'魚臺州':'濮州','隴安州':'成州','方州':'萬州','下階州':'階州','下文州':'文州','下施州':'施州','府慶州':'慶州','府秦州':'秦州','府渭州':'渭州','□楚州':'楚州','□夀州':'壽州','□耀州':'耀州','□邠州':'邠州','次龍徳府':'隆德府','都督洪州':'洪州'}
def yuanfeng_named():
    y=yuanfeng(); y['name']=[NAMES80.get(i,FIX80.get(n,n)) for i,n in enumerate(y.name)]; return y
def taiping():
    """c. 980: 皇朝戶 主 / 客 under every prefecture"""
    out=[]
    for k in range(1,201):
        s=plain(g(f'太平寰宇記/卷{k:03d}'))
        heads=[(m.start(),len(m[1]),m[2].strip()) for m in re.finditer(r'^(=+)\s*(.*?)\s*=+\s*$',s,re.M)]
        cur=''; dao=''
        for i,(a,l,n) in enumerate(heads):
            b=heads[i+1][0] if i+1<len(heads) else len(s)
            if n.endswith('道') : dao=n
            if re.search('(州|府|軍|監)$',n): cur=n
            if re.fullmatch('[戶户戸]口?',n):
                t=re.sub(r'\s','',s[a:b]); t=t[t.find('皇朝'):] if '皇朝' in t else (t[t.find('今'):] if '今' in t else '')
                m=re.search('主'+N,t); q=re.search('客'+N,t); w=re.search('[戶户戸][^主客]{0,4}?'+N,t)
                A=v(m[1])[0] if m else None; B=v(q[1])[0] if q else None
                if A is None and w: A=v(w[1])[0]
                out.append(dict(vol=k,dao=dao,name=cur,zhu=A,ke=B,snip=t[:60]))
    return pd.DataFrame(out)
def taiping2():
    out=[]
    for k in range(1,201):
        s=plain(g(f'太平寰宇記/卷{k:03d}')).replace("'''",'')
        h=[(m.start(),m[1].strip()) for m in re.finditer(r'^=+\s*([^=\n]*?(?:州|府|軍|監))\s*=+\s*$',s,re.M)]
        for m in re.finditer(r'皇朝[^。\n]{0,24}?[戶户戸][^主\n]{0,12}主[戶户戸：，\s]*'+N+r'[，、\s]*(?:客[戶户戸：，\s]*'+N+')?',s):
            c=[n for a,n in h if a<m.start()]
            out.append(dict(vol=k,name=c[-1] if c else '',zhu=v(m[1])[0],ke=v(m[2])[0] if m[2] else None,snip=m[0][:50].replace('\n',' ')))
    return pd.DataFrame(out)
