import re,pandas as pd
from numerals import value,CH
d=pd.read_pickle('raw1820.pkl')
fix={0:'直隸*',2:'保定府',9:'大名府',10:'宣化府',18:'盛京*',19:'興京',20:'奉天府',22:'吉林',23:'黑龍江',24:'江蘇*',25:'江寧府',26:'蘇州府',31:'揚州府',37:'安徽*',38:'安慶府',51:'山西*',52:'太原府',58:'大同府',72:'山東*',75:'東昌府',85:'河南*',86:'開封府',99:'陝西*',100:'西安府',103:'漢中府',112:'甘肅*',116:'慶陽府',128:'浙江*',129:'杭州府',140:'玉環廳',141:'江西*',142:'南昌府',156:'湖北*',157:'武昌府',163:'襄陽府',165:'宜昌府',168:'湖南*',169:'長沙府',177:'永順府',186:'四川*',187:'成都府',188:'重慶府',213:'福建*',214:'福州府',226:'廣東*',227:'廣州府',242:'廣西*',243:'桂林府',245:'慶遠府',251:'南寧府',252:'太平府',255:'雲南*',256:'雲南府',258:'臨安府',263:'曲靖府',264:'麗江府',266:'永昌府',269:'昭通府',276:'永北直隸廳',278:'貴州*',279:'貴陽府',281:'都勻府',287:'大定府',288:'興義府'}
d['name']=[fix.get(i,h.replace('32隸','直隸').replace('㕔','廳').replace('寕','寧').replace('逺','遠').replace('閒','間')) for i,h in enumerate(d['head'])]
prov=[];cur=None
for n in d.name:
    if n.endswith('*'): cur=n[:-1]
    prov.append(cur)
d['prov']=prov; d.loc[294:,'prov']='新疆'
# the last three sub-numbers of 直隸 stay with 直隸, 盛京 etc.
N='((?:['+CH+'白有□]|32)+)'
def nums(s):
    s0=s
    k=max(s.find('滋生'),s.find('滋主')); s=s[k:] if k>=0 else s
    pe=[];hh=[];flag=[]
    for m in re.finditer(N+'(名口|名囗|名\\b|口|[户戶戸])',s):
        t=m[1].replace('白','百').replace('有','')
        v,r=value(t)
        if v is None: flag.append('unread:'+m[0]); continue
        if r: flag.append('repaired:'+m[0])
        (hh if m[2] in '户戶戸' else pe).append(v)
    o=re.search(r'原.{0,6}?丁(?:口|共)?'+N,s0); q=value(o[1].replace('白','百').replace('有',''))[0] if o else None
    return sum(pe),sum(hh),len(pe),q,';'.join(flag)
R=[nums(s) for s in d.text]; d['people'],d['hh'],d['parts'],d['tax'],d['flag']=zip(*R)
if __name__=='__main__':
    pd.set_option('display.width',220); pd.set_option('display.max_rows',400); pd.set_option('display.max_colwidth',90)
    d['size']=(d.people/d.hh.where(d.hh>0)).round(2)
    print('no people read:'); print(d[d.people==0][['name','prov','text']].to_string())
    print('flags'); print(d[d.flag!=''][['name','prov','people','flag']].to_string())
    print('odd household size'); print(d[(d['size']<2.8)|(d['size']>8)][['name','prov','people','hh','size','text']].to_string())
    out=[]
    for p,g in d.groupby('prov',sort=False):
        t=g[g.name.str.endswith('*')]; u=g[~g.name.str.endswith('*')]
        out.append((p,len(u),u.people.sum(),t.people.sum(),u.hh.sum(),t.hh.sum()))
    o=pd.DataFrame(out,columns=['prov','units','sum','printed','hh_sum','hh_printed']); o['diff%']=((o['sum']/o.printed-1)*100).round(2); print(o.to_string()); print(o[['units','sum','printed']].sum())
    d.to_pickle('d1820.pkl')
