"""Read every population entry of the 1820 handbook (嘉慶重修一統志) out of the Wikisource text."""
import re,sqlite3,bisect,pickle,time
db=sqlite3.connect('pages.db')
pg=[]
for t,s in db.execute("select title,text from p where title like 'Page:%嘉慶重修一統志%'"):
    m=re.search(r'-200-(\d+)\.djvu/(\d+)$',t); pg.append((int(m[1]),int(m[2]),s))
pg.sort()
inner=re.compile(r'\{\{([^{}]*)\}\}')
def rep(m):
    a=m[1].split('|')
    if a[0]=='雙行註文': return '<'+''.join(a[1:])+'>'
    if a[0]=='SKchar': return '□'
    if a[0].startswith('SKQS'): return ''
    return a[-1] if len(a)>1 else ''
def clean(s):
    i=s.find('<noinclude>')
    while i>=0:
        j=s.find('</noinclude>',i); s=s[:i]+(s[j+12:] if j>=0 else ''); i=s.find('<noinclude>')
    for _ in range(4):
        n=inner.sub(rep,s)
        if n==s: break
        s=n
    return s
out=[]; mark=[]; n=0
for v,p,s in pg:
    c=clean(s)+'\n'; mark.append((n,v,p)); out.append(c); n+=len(c)
flat=''.join(out)
if __name__=='__main__':
    t0=time.time(); pickle.dump((flat,mark),open('yi1820.pkl','wb')); print(len(pg),len(flat),'pages with text',sum(len(x)>20 for x in out))
