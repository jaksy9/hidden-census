import pickle,re,bisect,json,collections,sys
import pandas as pd
from numerals import value,CH
flat,mark=pickle.load(open('yi1820.pkl','rb')); st=[m[0] for m in mark]
def where(i): k=bisect.bisect(st,i)-1; return mark[k][1],mark[k][2]
# unit headings:  開化府<在雲南省治東南七百一十里...   and  XX統部
H=[(m.start(),m[1]) for m in re.finditer(r'(?:^|\n)[ \u3000]*([^\s<>︹︺]{1,8}?[府州廳㕔部城旗衞])[ \u3000]*<(?=在|東西距|為|領)',flat)]
T=[(m.start(),m[1]) for m in re.finditer(r'(?:^|\n)[ \u3000]*([^\s<>︹︺]{1,6}統部)',flat)]
def join(s): return re.sub(r'[\s<>\u3000]','',s)
N='['+CH+']+'
rows=[]
for m in re.finditer(r'︹\s*[户戶戸]\s*口\s*︺',flat):
    e=flat.find('︹',m.end()); s=join(flat[m.end():e]); v,p=where(m.start())
    h=[x for x in H if x[0]<m.start()]; t=[x for x in T if x[0]<m.start()]
    h=h[-1] if h else (0,'?'); t=t[-1] if t else (0,'?')
    rows.append(dict(vol=v,page=p,head=h[1],dist_h=m.start()-h[0],tong=t[1],dist_t=m.start()-t[0],text=s))
d=pd.DataFrame(rows)
if __name__=='__main__':
    d.to_pickle('raw1820.pkl'); print(len(d),len(H),len(T)); pd.set_option('display.width',250); pd.set_option('display.max_rows',400); pd.set_option('display.max_colwidth',60)
    print(d[['vol','page','head','dist_h','tong','dist_t','text']].to_string())
