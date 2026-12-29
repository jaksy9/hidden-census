"""China by prefecture around 1102, 1393 and 1820: people, with an 80 % range for every prefecture.
Totals of circuits and provinces: Broadberry and Guan 2026 (CC BY 4.0), after the historians Wu Songdi and Cao Shuji. Inside them: the counts of the old handbooks. Prefectures without a count: neighbours and the count of 1820."""
import numpy as np, pandas as pd, os, sys
import ground
from hyde_corr import CORR
G=ground.load(); km=ground.km; C=pd.read_csv('counts.csv'); R=ground.read('ResearchArea'); rng=np.random.default_rng(1470); ND=4000; Z=1.2816
H=lambda f: (lambda v: np.where(v<0,0,v)/4)(np.nan_to_num(np.load(ground.F+f)['g'][ground.row,ground.col].astype(float)))
h1100=H('hyde32/popc_1100.npz')
def base(X,layer,hy):
    X=X.copy(); X['id']=X.PrefID.astype(int); n=int(X.id.max())+1; k=G[layer]>=0; b=lambda w: pd.Series(np.bincount(G[layer][k],w[k],n)); X['land']=X.id.map(b(km)); X['hyde']=X.id.map(b(hy)); X['c1820']=X.id.map(b(np.nan_to_num(G['c1820'])))
    c=[g.centroid for g in X.geom]; X['x'],X['y']=[p.x/1e3 for p in c],[p.y/1e3 for p in c]; return X[X.land>0].reset_index(drop=True)
def fill(D,v,clue,L=(60,120,240,480),Rn=(.1,.25,.5,1.)):
    """log density = clue + smooth pattern in space; returns estimate and spread for every row without a value, and how well hidden rows are found again"""
    ok=(D[v]>0).values; t=np.log(D[v][ok]/D.land[ok]).values; F=np.ones((len(D),1)) if clue is None else np.c_[np.ones(len(D)),(np.log(np.maximum(clue,1e-4))-np.log(np.maximum(clue[ok],1e-4)).mean())]; xy=D[['x','y']].values; d=np.hypot(xy[:,None,0]-xy[None,:,0],xy[:,None,1]-xy[None,:,1]); best=None
    for l in L:
        for r in Rn:
            K=np.exp(-d/l)+F@F.T*10; Ki=np.linalg.inv(K[np.ix_(ok,ok)]+r*np.eye(ok.sum())); e=Ki@t/np.diag(Ki); s2=np.mean(e**2*np.diag(Ki)); ll=np.sum(np.log(np.diag(Ki)/s2)/2-e**2*np.diag(Ki)/s2/2)
            if best is None or ll>best[0]: best=(ll,K,Ki,s2,r,e,np.sqrt(s2/np.diag(Ki)))
    _,K,Ki,s2,r,e,se=best; Ks=K[np.ix_(~ok,ok)]; mu=Ks@Ki@t; var=s2*(np.diag(K)[~ok]+r-np.einsum('ij,jk,ik->i',Ks,Ki,Ks)); print(f'  hidden prefectures: typical factor {np.exp(np.median(abs(e))):.2f}, 80 % within {np.exp(np.quantile(abs(e),.8)):.2f}, in the 80 % range {(abs(e)<Z*se).mean()*100:.0f} % of {len(e)}'); return ~ok,mu,np.sqrt(var)
def worlds(D,common,region):
    """people = estimate x common error x error of the region x own error (all log-normal); regions with a total keep it on average"""
    n=len(D); u=pd.factorize(D.region)[0]; c=rng.normal(0,common,(ND,1)); r=rng.normal(0,region,(ND,u.max()+1))[:,u]; o=rng.normal(0,1,(ND,n))*D.sd.values
    own=D.est.values*np.exp(o); tot=np.zeros((ND,u.max()+1)); 
    for j in range(u.max()+1): tot[:,j]=own[:,u==j].sum(1)
    want=pd.Series(D.est.values).groupby(u).sum().values; own=own*(want/tot)[:,u]; return own*np.exp(c+r)
def finish(D,W,year,name):
    D['people']=D.est; D['low'],D['high']=np.quantile(W,[.1,.9],axis=0); T=W.sum(1); print(f'{name}: {len(D)} prefectures, {D.est.sum()/1e6:.1f} million (80 % range {np.quantile(T,.1)/1e6:.0f} to {np.quantile(T,.9)/1e6:.0f}); counted {D.est[D.source=="counted"].sum()/D.est.sum()*100:.0f} % of the people; HYDE {D.hyde.sum()/1e6:.1f} million')
    sh=lambda x:x/x.sum(-1,keepdims=True); hs=sh(D.hyde.values); w=50*np.abs(sh(W)-hs).sum(1); out=(D.hyde<D.low)|(D.hyde>D.high); hs2=D.hyde*D.est.sum()/D.hyde.sum(); out2=(hs2<D.low)|(hs2>D.high)
    print(f'   HYDE: {50*np.abs(sh(D.est.values)-hs).sum():.0f} % of the people in the wrong prefecture (80 % range {np.quantile(w,.1):.0f} to {np.quantile(w,.9):.0f}); outside our range in {out.sum()} of {len(D)}, with the same total in {out2.sum()}; median range x{np.exp((np.log(D.high/D.low)/2).median()):.2f}')
    g=D.groupby('region')[['est','hyde']].sum(); f=pd.factorize(D.region); print('   regions, million, low-high, HYDE:',' | '.join(f"{r} {D.est[D.region==r].sum()/1e6:.1f} ({np.quantile(W[:,D.region==r].sum(1),.1)/1e6:.1f}-{np.quantile(W[:,D.region==r].sum(1),.9)/1e6:.1f}) {D.hyde[D.region==r].sum()/1e6:.1f}" for r in f[1]))
    q=D[['id','region','name','source','counted','what','people','low','high','hyde','land']].copy(); q=q.rename(columns={'land':'land_km2','hyde':'hyde_people'}); q['year']=year
    if 'doubt' in D: q['doubt']=D.doubt.round(3)   # how much wider the 80 % range of this prefecture is because no count or no book settles it (logarithm)
    for c in('people','low','high','hyde_people','land_km2'): q[c]=q[c].round(-2 if c!='land_km2' else 0).astype(int)
    q.to_csv(f'china_map_{year}.csv',index=False); np.save(f'worlds_{year}.npy',W.astype('float32')); return q
q80=lambda r: np.quantile(np.abs(r-np.median(r)),.8)/Z
if __name__=='__main__':
    # ---------- 1102: households x 5.4
    A=base(R[R.YEAR=='1102AD'],'p11',h1100); A['hh']=np.where(A.RECORDS.str.strip()=='Recorded',A.POP.astype(float)/5,np.nan); A.loc[A.id==122,'hh'],A.loc[A.id==282,'hh']=96769,50926
    native=[21,33,34,43,55,63,72,80,82,125]; m=A.id==68; m2=A.id==52   # Wugang was cut out of Shaozhou after the count: one area
    A.loc[m,['land','hyde','c1820']]=A.loc[m,['land','hyde','c1820']].values+A.loc[m2,['land','hyde','c1820']].values; A=A[~A.id.isin(native+[52])].reset_index(drop=True)
    BG=dict(Shaanxi=7.7,Kaifeng=1.3,Jingxi=5.0,Hedong=3.3,Jingdong=8.1,Hebei=7.0,Huainan=7.7,JiangnanE=6.4,Liangzhe=10.1,JinghuN=3.7,JinghuS=5.0,JiangnanW=7.3,GuangnanW=1.4,GuangnanE=3.3,Fujian=5.9,Chengdu=4.9,Zizhou=2.7,Lizhou=2.1,Kuizhou=1.4)
    cir={'Yongxingjun':'Shaanxi','Qinfeng':'Shaanxi','Jingji':'Kaifeng','Jingxi South':'Jingxi','Jingxi North':'Jingxi','Hedong':'Hedong','Jingdong East':'Jingdong','Jingdong West':'Jingdong','Hebei East':'Hebei','Hebei West':'Hebei','Huainan East':'Huainan','Huainan West':'Huainan','Jiangnan East':'JiangnanE','Liangzhe':'Liangzhe','Jinghu North':'JinghuN','Jinghu South':'JinghuS','Jiangnan West':'JiangnanW','Guangnanxi':'GuangnanW','Guangnan East':'GuangnanE','Fujian':'Fujian','Chengdufu':'Chengdu','Zizhou':'Zizhou','Lizhou':'Lizhou','Kuizhou':'Kuizhou'}
    A['region']=A.ProvNAM.str.replace(' Lu','').map(cir); print('1102'); no,mu,sd=fill(A,'hh',(A.c1820/A.land).values)
    s=A.groupby('region').hh.sum(); size=pd.Series(BG)*1e6/s; big=s>4e5; cs=np.log(size[big]).std(); print('  persons per household implied by the historians: all',round(sum(BG.values())*1e6/s.sum(),2),'spread between circuits',round(cs,2))
    a=C[C.book=='元豐九域志']; b=C[(C.book=='宋史 地理志')&(C.year==1102)&(C.status=='as printed')]; v=str.maketrans('髙徳鳯懐衞夀㤗濵亷温䑓鄆䖍䕫劒逺寜寕甯靑眞鎭','高德鳳懷衛壽泰濱廉溫臺鄆虔夔劍遠寧寧寧青真鎮'); a,b=[x.assign(k=x.unit.map(lambda z:str(z).translate(v))).drop_duplicates('k',keep=False).set_index('k').households for x in (a,b)]; j=pd.concat([a.rename('a'),b.rename('b')],axis=1).dropna(); own=q80(np.log(j.b/j.a).values)/np.sqrt(2); print('  two counts 22 years apart,',len(j),'prefectures: spread of one count',round(own,2))
    A['est']=A.hh*5.4; A['sd']=own; A['source']='counted'; A.loc[no,'est']=np.exp(mu)*A.land[no]*5.4; A.loc[no,'sd']=sd; A.loc[no,'source']='estimated'; A['counted']=A.hh; A['what']='households'; A['name']=A.PrefNAM
    WA=worlds(A,.11,cs); QA=finish(A,WA,1102,'around 1102')
    # ---------- the areas of 1820
    B=R[(R.YEAR=='1820AD')&R.ProvNAM.str.contains('Prov|Gui Zhou')&~R.PrefNAM.str.contains('Island')]; pv=lambda s: s.replace(' Prov.','').replace('Gui Zhou','Guizhou')
    # ---------- 1393: province totals of about 1400, inside them the county values of 1461
    print('1393'); D=base(B,'p20',G['h1400']); D['region']=D.ProvNAM.map(pv); O=pd.read_csv('china_1393.csv').set_index('PrefID').households_1393; D['li']=D.id.map(O); out=['Chengde Fu','Taiwan Fu','Koubei Santing','Guisui Liuting','Xining Fu','Liangzhou Fu','Ganzhou Fu','Su Zhou','Anxi Zhou','Ningxia Fu','Maogong Ting','Songpan Ting','Zagu Ting','Xuanhua Fu','Zhenxi Fu','Dihua Zhou']
    # frontier land without counties in the Ming book; the region is checked too, because Ganzhou in Jiangxi has the same name as Ganzhou in Gansu
    U=pd.read_csv('china_doubt.csv').query('year==1393').set_index('region').doubt; D.loc[D.region.isin(['Yunnan','Guizhou'])|D.id.isin(U.index[U.isna()]),'li']=np.nan; D=D[~(D.PrefNAM.isin(out)&D.region.isin(['Gansu','Shaanxi','Zhili','Shanxi','Sichuan','Fujian']))].reset_index(drop=True); bg=dict(Shaanxi=3.1,Henan=3.4,Shanxi=4.4,Shandong=6.4,Zhili=3.1,Anhui=3.7,Jiangsu=9.3,Zhejiang=11.6,Hubei=2.1,Hunan=3.0,Jiangxi=8.4,Guangxi=1.6,Guangdong=4.0,Fujian=4.1,Sichuan=1.6,Guizhou=.7,Yunnan=1.2)
    D['region']=D.region.replace({'Gansu':'Shaanxi'}); no,mu,sd=fill(D,'li',(D.c1820/D.land).values); D['raw']=D.li; D.loc[no,'raw']=np.exp(mu)*D.land[no]
    li=pd.concat([pd.read_csv('li_check.csv')]); own=q80(np.concatenate([np.log(x.count_/x.li).values-np.log(x.count_.sum()/x.li.sum()) for _,x in li.groupby('where')])); print('  county values against real counts,',len(li),'prefectures: spread',round(own,2))
    kou={'北直隸':1926595,'南直隸':10755938,'山東':5255876,'山西':4072127,'河南':1912542,'陝西':2316569,'四川':1466778,'江西':8982482,'湖廣':4702660,'浙江':10487567,'福建':3916806,'廣東':3007932,'廣西':1482671}; two={'北直隸':3.1,'南直隸':13.0,'山東':6.4,'山西':4.4,'河南':3.4,'陝西':3.1,'四川':1.6,'江西':8.4,'湖廣':5.1,'浙江':11.6,'福建':4.1,'廣東':4.0,'廣西':1.6}; r=np.log(pd.Series(two)*1e6/pd.Series(kou)); print('  historians against the count of 1393:',round(sum(two.values()),1),'against',round(sum(kou.values())/1e6,1),'million; spread between provinces',round(r.std(),2)); ps=r.std()
    # china_doubt.csv: wider where the books do not settle the number
    D['est']=D.raw/D.groupby('region').raw.transform('sum')*D.region.map(bg)*1e6; D['doubt']=D.id.map(U).fillna(0); D['sd']=np.hypot(own,D.doubt/Z); D['source']='counted'; D.loc[no,'sd']=sd; D.loc[no,'doubt']=sd*Z; D.loc[no,'source']='estimated'; D['counted']=D.li.round(); D['what']='households, provinces of 1393 split by the county values of 1461'; D['name']=D.PrefNAM; D.loc[D.region.isin(['Yunnan','Guizhou']),'sd']=np.maximum(D.sd,.5)
    WD=worlds(D,.10,ps); QD=finish(D,WD,1393,'around 1393')
    # ---------- 1820: province totals after Cao (between 1770 and 1850), inside them the handbook
    if not os.path.exists(ground.F+'hyde32/popc_1820.npz'): sys.exit('1820 left out: HYDE 3.2.1 for 1820 is not here')
    print('1820'); E=base(B,'p20',H('hyde32/popc_1820.npz'))   # HYDE's own map of 1820; for 1800 its versions 3.2.1 and 3.5 are the same in China
    E['region']=E.ProvNAM.map(pv).replace({'Gansu':'Shaanxi and Gansu','Shaanxi':'Shaanxi and Gansu'}); E['v']=[CORR.get(n,float(p)) if x.strip()=='Recorded' else np.nan for n,p,x in zip(E.PrefNAM,E.POP,E.RECORDS)]; no,mu,sd=fill(E,'v',None); E['raw']=E.v; E.loc[no,'raw']=np.exp(mu)*E.land[no]
    P=pd.read_csv(next(f for f in ('china_provinces.csv','../../data/china.csv') if os.path.exists(f))).pivot(index='unit',columns='year',values='people'); P.index=P.index.str.replace('Shaanxi & Gansu','Shaanxi and Gansu'); w=(1820-1770)/80; t=np.exp((1-w)*np.log(P[1770])+w*np.log(P[1850])); book=E.groupby('region').v.sum(); r=np.log(t/book); print('  historians against the handbook:',round(t.sum()/1e6,1),'against',round(book.sum()/1e6,1),'million; spread between provinces',round(r.std(),2)); ps=r.std()/np.sqrt(2)
    z=C[(C.year==1820)&(C.status=='as printed')&(C.households>0)&(C.people>0)]; l=np.log(z.people/z.households); own=q80((l-l.groupby(z.region).transform('median')).values); print('  persons per household inside provinces: spread',round(own,2))
    E['est']=E.raw/E.groupby('region').raw.transform('sum')*E.region.map(t); E['sd']=own; E['source']='counted'; E.loc[no,'sd']=sd; E.loc[no,'source']='estimated'; E['counted']=E.v; E['what']='people'; E['name']=E.PrefNAM; E.loc[E.PrefNAM.isin(['Anqing Fu','Quzhou Fu']),'sd']=.3
    WE=worlds(E,.05,ps); QE=finish(E,WE,1820,'around 1820')
