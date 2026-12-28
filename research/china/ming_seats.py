"""Where the seats of the Ming counties of 1461 lie: by name (pinyin) among the 1,948 county seats of 1820, using the neighbours in the book to decide between equal names.
Only bridge_test.py uses this, to find the prefecture of 1102 of a county. It is too rough for the map: 58 of 1,362 counties (1.5 % of the li) came into the wrong prefecture of 1820, so the map takes that from ming_place.py.
Needs the shapes of Zheng and Wu, which may not be passed on. Writes ming_placed.pkl."""
import pandas as pd, numpy as np, re
from pypinyin import lazy_pinyin
from ground import read
MISSED=['慶雲縣','平度州','泰順縣','滑縣','建水縣','和曲州']   # read later, bridge_test.py gives them the prefecture of 1102 of their neighbours
V=str.maketrans('髙懐衞夀㤗濵亷䑓鄆䖍䕫劒逺寜寕甯徳隂靣縂鄊冝乆荘旌贑㑹㣲厯黄緜㟁塩鹻𠉀濳宻寳峯','高懷衛壽泰濱廉臺鄆虔夔劍遠寧寧寧德陰面總鄉宜久莊旌贛會微曆黃綿岸鹽鹼侯潛密寶峰')
def clean(n):
    n=str(n).translate(V); n=re.sub('^.*(領縣[一二三四五六七八九十]+|領州.*?縣[一二三四五六七八九十]*)','',n); return n
def py(n):
    n=clean(n); core=n[:-1] if len(n)>2 and n[-1] in '縣州' else n
    return ''.join(lazy_pinyin(core)).lower().replace('ü','v')
P=read('CountyPointsWithPopulation'); P=P[P.YEAR=='1820AD'].reset_index(drop=True)
def keys(s):
    s=re.sub(r"\(.*?\)",' ',str(s)); s=re.sub(r"[-'’]",'',s).strip(); w=s.split(); full=''.join(w).lower().replace('ü','v'); st=''.join(w[:-1]).lower().replace('ü','v') if len(w)>1 and w[-1].lower() in('xian','zhou','ting','fu','wei','zhilizhou') else full
    return {full,st}
FIXES={'baochi':'baodi','qingdou':'qingdu','wangdou':'wangdu','zhangzhou':'changzhou','luan':'liuan','yishi':'yishi','pishi':'yishi','huxian':'huxian','miyun':'miyun','fanzhi':'fanshi','yingyang':'xingyang','ezhou':'ezhou','pijun':'pixian','luzhou':'luzhou','qingyuan':'qingyuan','dongping':'dongping','yanling':'yanling'}
ALT=[('zhang','chang'),('le','yue'),('yue','le'),('dou','du'),('hui','kuai'),('qie','jia'),('fan','po'),('shen','chen'),('che','ju'),('xun','jun'),('ye','xie'),('chao','zhao'),('zhao','chao'),('dai','tai'),('zhong','chong'),('xing','hang'),('hao','gao'),('kan','qian'),('qi','ji'),('ji','qi'),('zha','cha'),('pi','bi'),('sha','xia'),('yu','wei'),('bao','bu'),('gong','hong'),('mi','bi'),('shan','dan')]
xy=np.array([(g.x,g.y) for g in P.geom])/1000; idx={}
for n,c in enumerate(P.CountyNAM):
    for part in str(c).split('/'):
        for k in keys(part): idx.setdefault(k,[]).append(n)
def cand(k):
    k=FIXES.get(k,k)
    if k in idx: return idx[k]
    out=[]
    for a,b in ALT:
        if a in k and k.replace(a,b,1) in idx: out+=idx[k.replace(a,b,1)]
    return out
# county seats that sit in a prefecture town are listed under the name of the prefecture in 1820; and names that changed
SEAT=dict(x.split(':') for x in '''大興縣:beijing 宛平縣:wanping 河間縣:hejian 真定縣:zhengding 井陘縣:jingxing 大名縣:daming 盧龍縣:yongping 灤州:luan 上元縣:jiangning 江寧縣:jiangning 吳縣:wu 長洲縣:changzhou 華亭縣:songjiang 武進縣:wujin 江都縣:yangzhou 儀真縣:yizheng 蒲州:puzhou
大同縣:datong 武定州:wuding 曹州:caozhou 沂州:yizhou 祥符縣:kaifeng 陳州:chenzhou 汝陽縣:runing 真陽縣:zhengyang 咸寧縣:xian 同州:tongzhou 鳳翔縣:fengxiang 南鄭縣:hanzhong 興安州:xingan 平凉縣:pingliang 安化縣:qingyang 膚施縣:yanan 錢塘縣:qiantang 仁和縣:renhe 嘉興縣:jiaxing 秀水縣:jiaxing 崇德縣:shimen 烏程縣:wucheng 歸安縣:guian
山陰縣:shanyin 會稽縣:kuaiji 鄞縣:ningbo 南昌縣:nanchang 新建縣:nanchang 寧州:yining 沔陽州:mianyang 江陵縣:jingzhou 夷陵州:yichang 長沙縣:changsha 善化縣:changsha 衡陽縣:hengzhou 沅陵縣:chenzhou 沅州:yuanzhou 零陵縣:yongzhou 成都縣:chengdu 閬中縣:baoning 達州:suiding 侯官縣:fuzhou 甌寧縣:jianning 寧德縣:ningde 番禺縣:guangzhou 高要縣:zhaoqing 茂名縣:gaozhou
桂林縣:guilin 保昌縣:nanxiong 程鄉縣:jiaying 潁州:yingzhou 臨淮縣:linhuai 昌黎縣:changli 遷安縣:qianan 撫寧縣:funing 樂亭縣:laoting 崑山縣:kunshan 常熟縣:changshu 吳江縣:wujiang 太倉州:taicang 無錫縣:wuxi 宜興縣:yixing 蘭州:lanzhou 寶雞縣:baoji 乾州:qianzhou 碭山縣:dangshan 江夏縣:wuchang 南海縣:guangzhou 閩縣:fuzhou 建安縣:jianning 蘄水縣:qishui 黃陂縣:huangpi 臨胊縣:linqu 興寧縣:xingning 壺闗縣:huguan 將樂縣:jiangle'''.split())
def place():
    m=pd.read_csv('ming_counties_1461.csv'); m=m[(m.kind=='county')&~m.county.isin(MISSED)].reset_index(drop=True); m['name']=m.county.map(clean).map(lambda n: n[-3:] if len(n)>3 else n); m['k']=m.county.map(py); m['c']=[cand(k) or (idx.get(SEAT.get(n,''),[])) for k,n in zip(m.k,m.name)]; m['c']=[(c or [])+[z for z in idx.get(SEAT.get(n,''),[]) if z not in (c or [])] for c,n in zip(m.c,m.name)]
    # a county must lie in the right province of 1820 (or within 150 km of the middle of its chapter); among equal names the one closest to the counties of the same chapter wins
    PR={'Zhili':(1,5),'Jiangsu Anhui':(6,18),'Shanxi':(19,21),'Shandong':(22,25),'Henan':(26,31),'Shaanxi Gansu':(32,37),'Zhejiang':(38,48),'Jiangxi':(49,58),'Hubei Hunan':(59,66),'Sichuan':(67,73),'Fujian':(74,78),'Guangdong':(79,82),'Guangxi':(83,85),'Yunnan':(86,87),'Gui':(88,88)}
    prov={c:p.split() for p,(a,b) in PR.items() for c in range(a,b+1)}; pn=P.ProvNAM.astype(str).values
    right=lambda ch,k: any(pn[k].startswith(x) for x in prov[ch])
    pos=np.full((len(m),2),np.nan); pick=np.full(len(m),-1); far=np.full(len(m),np.nan)
    c1=[[k for k in c if right(ch,k)] for c,ch in zip(m.c,m.chapter)]
    for i in range(len(m)):
        if len(c1[i])==1: pos[i]=xy[c1[i][0]]; pick[i]=c1[i][0]
    for _ in range(6):
        for i in range(len(m)):
            near=[j for j in range(max(0,i-7),min(len(m),i+8)) if j!=i and m.chapter[j]==m.chapter[i] and not np.isnan(pos[j,0])]
            if not near or not m.c[i]: continue
            w=np.median(pos[near],0); c=c1[i] or [k for k in m.c[i] if np.hypot(*(xy[k]-w))<150]
            if not c: continue
            d=np.hypot(*(xy[c]-w).T); k=int(np.argmin(d)); far[i]=d[k]
            if d[k]<400: pos[i]=xy[c[k]]; pick[i]=c[k]
            else: pos[i]=np.nan; pick[i]=-1
    m['pick']=pick; m['far']=far; m['how']=np.where(pick>=0,'name','next'); p=m.pick.where(m.pick>=0).astype(float)
    # the rest: same place as the next county of the chapter that has one (in the book the seat of a prefecture comes first)
    m['pick']=p.groupby(m.chapter).bfill().fillna(p.groupby(m.chapter).ffill()); return m
if __name__=='__main__':
    m=place(); print(len(m),'names found',(m.c.map(len)>0).sum(),'placed',(m.how=='name').sum(),'li placed',m.li[m.how=='name'].sum()/m.li.sum(),'without place',m.pick.isna().sum(),'seat used twice',m.pick[m.pick>=0].duplicated().sum())
    q=m[(m.how=='next')&(m.li>=20)]; print(' '.join(f'{a}{b}:{d}' for a,b,d in zip(q.chapter,q.name,q.li))); m['x']=[P.geom[int(z)].x if z==z else np.nan for z in m.pick]; m['y']=[P.geom[int(z)].y if z==z else np.nan for z in m.pick]; m.drop(columns='c').to_pickle('ming_placed.pkl')
