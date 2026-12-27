"""one page of Wikipedia out of the public dump (only the needed part of the file is fetched)"""
import subprocess,bz2,re,os,html,sys,time
W=dict(l.split() for l in open('/home/claude/night/atlas/dump/which.txt')); D='/home/claude/night/atlas/dump/'
def text(lang,title,depth=0):
    f='/home/claude/night/atlas/wiki/'+lang+'_'+re.sub(r'\W+','_',title)[:90]+'.txt'
    if os.path.exists(f): return open(f).read()
    if not os.path.exists(D+lang+'.txt'): subprocess.run(f'bzip2 -dkc {D}{lang}.idx.bz2 > {D}{lang}.txt',shell=True)
    q=subprocess.run(['grep','-n','-m1','-E','^[0-9]+:[0-9]+:'+re.sub(r'([^\w\s])',r'\\\1',title)+'$',D+lang+'.txt'],capture_output=True,text=True).stdout.strip()
    if not q: return None
    ln,off,pid,_=q.split(':',3); off=int(off); nx=subprocess.run(['awk','-F:',f'NR>{ln} && $1>{off} {{print $1; exit}}',D+lang+'.txt'],capture_output=True,text=True).stdout.strip(); d=W[lang]
    b=subprocess.run(['curl','-sS','-m','90','-A','hidden-census research (private, non-commercial)','-r',f'{off}-{int(nx)-1}',f'https://dumps.wikimedia.org/{lang}wiki/{d}/{lang}wiki-{d}-pages-articles-multistream.xml.bz2'],capture_output=True).stdout; time.sleep(1); x=bz2.decompress(b).decode('utf8')
    m=re.search(r'<page>(?:(?!</page>).)*?<id>'+pid+r'</id>.*?<text[^>]*>(.*?)</text>',x,re.S); s=html.unescape(m[1]) if m else ''
    r=re.match(r'\s*#\s*\w+\s*:?\s*\[\[([^\]|#]+)',s)
    if r and depth<3: return text(lang,r[1].strip(),depth+1)
    open(f,'w').write(s); return s
def tables(s): return re.findall(r'\{\|.*?\n\|\}',s,re.S)
def clean(c): c=re.sub(r'<ref[^>]*/>|<ref.*?</ref>|<!--.*?-->','',c,flags=re.S); c=re.sub(r'\{\{(?:nts|formatnum|0|val|Hts|sort|FormatNum|unité|formatnum:)[|:]([^|}]*)(?:\|[^}]*)?\}\}',r'\1',c,flags=re.I); c=re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]',r'\1',c); c=re.sub(r"'''?|<[^>]+>|&nbsp;",' ',c); c=re.sub(r'\{\{[^}]*\}\}','',c); return re.sub(r'\s+',' ',c).strip()
def rows(t):
    out=[]
    for r in re.split(r'\n\|-[^\n]*',t):
        c=[]
        for l in r.split('\n')[(1 if r.startswith('{|') else 0):]:
            if l[:1] in '|!' and not l.startswith(('|}','|+')): c+=[clean(re.sub(r'^\s*(?:[\w-]+\s*=\s*"?[^"|]*"?\s*)+\|(?!\|)','',x)) for x in re.split(r'\|\||!!',l[1:])]
        if c: out.append(c)
    return out
if __name__=='__main__':
    for a in sys.argv[1:]:
        l,t=a.split(':',1); s=text(l,t)
        if s is None: print('##',a,'-- none'); continue
        T=tables(s); print('##',a,len(s),len(T),'tables')
        for i,q in enumerate(T):
            R=rows(q); y=sorted(set(re.findall(r'\b1[0-8]\d\d\b',q))); print('  ',i,len(R),'rows; years',' '.join(y)[:90],'|',' ; '.join(R[0])[:130] if R else '')
