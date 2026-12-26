"""Chinese numerals as the old books write them. Returns (value, repaired)."""
import re
D=dict(zip('〇零一二三四五六七八九',[0,0,1,2,3,4,5,6,7,8,9])); D.update({'兩':2,'两':2,'壹':1,'貳':2,'叄':3,'參':3,'肆':4,'伍':5,'陸':6,'柒':7,'捌':8,'玖':9,'亖':4})
U={'十':10,'拾':10,'百':100,'佰':100,'千':1000,'仟':1000}
CH='〇零一二三四五六七八九兩两壹貳叄肆伍陸柒捌玖十拾百佰千仟萬万億廿卅卌'
def _small(s):
    """value below 10,000; repairs the usual misprint 十 <-> 千 when the order of the units is impossible"""
    s=s.replace('廿','二十').replace('卅','三十').replace('卌','四十'); s=re.sub('[零〇]','',s)
    if not s: return 0,False
    t=re.findall(r'([一二三四五六七八九兩两壹貳叄肆伍陸柒捌玖]?)([十拾百佰千仟]?)',s); t=[(a,b) for a,b in t if a or b]
    if ''.join(a+b for a,b in t)!=s: return None,False
    un=[U.get(b,1) for a,b in t]; rep=False
    ok=lambda u: all(x>y for x,y in zip(u,u[1:]))
    if not ok(un):
        for k in range(len(un)):               # one unit misread
            for v in (1000,100,10):
                w=un[:k]+[v]+un[k+1:]
                if un[k]!=1 and v!=un[k] and ok(w): un=w; rep=True; break
            if rep: break
        if not rep: return None,False
    v=0
    for (a,b),u in zip(t,un):
        if not a and u==1: return None,False
        v+=(D[a] if a else 1)*u
    return v,rep
def value(s):
    s=s.replace('万','萬')
    if '億' in s: return None,False
    p=s.split('萬')
    if len(p)==1: return _small(p[0])
    if len(p)>2: return None,False
    a,r1=_small(p[0]); b,r2=_small(p[1])
    if a is None or b is None or a==0: return None,False
    return a*10000+b,(r1 or r2)
if __name__=='__main__':
    for x,y in [('三十九萬二十七十四',392074),('九十九百五十五',9955),('一百七萬七千五百四十',1077540),('六十八萬二百三十五',680235),('一十',10),('四百三萬六千五百七十',4036570),('一百萬三千八百三十三',1003833),('十八萬九千二十八',189028),('廿三',23),('三千',3000)]:
        print(x,value(x),y); assert value(x)[0]==y
