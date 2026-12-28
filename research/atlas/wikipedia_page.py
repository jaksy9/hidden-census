"""Tables out of three pages of Wikipedia. The pages were read as they stood in the public dump of 1 December 2026; get_private_files.py fetches the copies.
The same text without the copies: https://LANGUAGE.wikipedia.org/w/index.php?oldid=NUMBER&action=raw"""
import re,sys
from where import A
PAGE={('ja','近代以前の日本の人口統計'):104316753,('ja','歴史上の推定地域人口'):104433523,('en','Demographics of Europe'):1387513966}
def text(lang,title): return open(A+'wiki/'+lang+'_'+re.sub(r'\W+','_',title)+'.txt',encoding='utf8').read()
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
    for l,t in PAGE:
        s=text(l,t); T=tables(s); print('##',l,t,len(s),len(T),'tables')
        for i,q in enumerate(T):
            R=rows(q); y=sorted(set(re.findall(r'\b1[0-8]\d\d\b',q))); print('  ',i,len(R),'rows; years',' '.join(y)[:90],'|',' ; '.join(R[0])[:130] if R else '')
