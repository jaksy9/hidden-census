"""England around 1086, 1290 and 1377: people on squares of 10 km inside the old counties, with an 80 % range for every square.
County totals: Broadberry, Campbell and van Leeuwen 2010, table 8B (Domesday Book, estates of 1290, poll tax of 1377). Inside a county: Domesday households (1086); a mix of Domesday households, today's villages and even spread, plus the known towns (1290, 1377); the poll tax itself in Wiltshire and most of Leicestershire (1377).
Inputs are made by england_ground.py and polltax_places.py. Writes england_squares.csv (pieces: square of the National Grid x county) and worlds_YEAR.npy."""
import os, numpy as np, pandas as pd, pickle
from scipy.spatial import cKDTree
D=os.environ.get('ENGLAND','./'); E=pd.read_pickle(D+'E.pkl'); P=pd.read_pickle(D+'P.pkl'); OA=pd.read_pickle(D+'OA.pkl'); M=pd.read_pickle(D+'m.pkl'); WW=pd.read_pickle(D+'WW.pkl'); LW=pd.read_pickle(D+'LW.pkl'); CT=pickle.load(open(D+'counties.pkl','rb')); import shapely
rng=np.random.default_rng(1377); ND=3000; NORTH=['Northumberland','Durham','Cumberland','Westmorland','Lancashire']; COV=['Framland','East Goscote','West Goscote','Sparkenhoe']
def leics_places(P,LW):
    """places of 1377 with their hundred, and the places of 1086 that the lists of 1377 miss (nearly all in Gartree and Guthlaxton)"""
    p=P[(P.countyName=='Leicestershire')&(P.households1086>0)]; d=cKDTree(LW[['x','y']].values).query(p[['x','y']].values)[0]; return pd.concat([LW[['x','y','hundred']],p[d>1800][['x','y','hundred']].replace({'Goscote':'East Goscote'})],ignore_index=True)
def main():
    global P
    sq=lambda q:(q.x//10000).astype(int)*1000+(q.y//10000).astype(int)
    def county_of(q): i,j=shapely.STRtree([CT['UK'][n] for n in CT['ENG']]).query(shapely.points(q.x,q.y),predicate='intersects'); s=pd.Series(None,index=range(len(q)),dtype=object); s.iloc[i]=np.array(CT['ENG'])[j]; return s.values
    E['sq']=sq(E); P=P[P.x.notna()].reset_index(drop=True); P['cn']=county_of(P); P['cn']=P.cn.where(P.cn.notna(),P.countyName)
    # towns: place, people around 1086 (Darby 1977; Russell 1948 where Darby has none), people around 1377 (Russell's taxpayers x 1.5), both as listed on Wikipedia
    TW='''London 532500 181200 10000 34971|Winchester 448000 129500 6750 2160|Norwich 623000 308500 4750 5928|York 460300 451800 5000 10872|Lincoln 497500 371500 4500 5354|Thetford 587000 283000 4000 0|Bristol 358900 173000 2310 9518|Gloucester 383200 218600 2750 3358|Wallingford 460700 189500 2750 0|Hereford 351000 240000 1689 2854|Stamford 503000 307000 3000 1827|Bury St Edmunds 585500 264200 3000 3668|Canterbury 615000 157800 2500 3861|Oxford 451300 206200 2500 3536|Hastings 582500 109500 2000 0|Dunwich 647500 270500 2000 0|Dover 632000 141500 2000 0|Lewes 541500 110000 2000 0|Chester 340500 366300 1500 0|Cambridge 544800 258500 1500 2853|Sandwich 633000 158000 2000 0|Exeter 292000 92500 2000 2340|Leicester 458500 304500 2000 3152|Colchester 599500 225200 1452 4432|Nottingham 457300 339800 2000 2170|Hythe 616000 134800 1000 0|Huntingdon 523900 271800 1500 0|Northampton 475400 260500 1500 2216|Ipswich 616300 244500 1500 2260|Bath 375000 164800 1000 0|Shaftesbury 386200 122900 1000 0|Chichester 486000 104800 1000 0|Plymouth 248000 54400 0 7256|Coventry 433500 279000 0 7226|Salisbury 414500 130000 0 4839|Kings Lynn 561700 320000 0 4691|Boston 532700 344100 0 4307|Beverley 503500 439500 0 3994|Newcastle 424900 564200 0 3970|Shrewsbury 349200 312500 0 3123|Great Yarmouth 652300 307500 0 2912|Ely 554000 280300 0 2583|Hull 510000 428500 0 2336|Worcester 385000 254800 0 2336|Scarborough 504500 488800 0 2090|Newark 479900 353900 0 1767|Ludlow 351200 274600 0 1758|Southampton 442000 111500 0 1728|Pontefract 445500 422000 0 1628|Reading 471500 173500 0 1575|Derby 435300 336200 0 1569|Lichfield 411800 309600 0 1536|Newbury 447200 167000 0 1500|Wells 354900 145700 0 1352'''
    TW=pd.DataFrame([(' '.join(t.split()[:-4]),*map(int,t.split()[-4:])) for t in TW.split('|')],columns=['town','x','y','p1086','p1377']); TW['cn']=county_of(TW); assert TW.cn.notna().all()
    G=E.groupby(['county','sq']).agg(x=('x','mean'),y=('y','mean'),km2=('km2','sum'),h1086=('h1100','sum'),h1290=('h1300','sum'),h1377=('h1400','sum')).reset_index(); KEY={(c,s):i for i,(c,s) in enumerate(zip(G.county,G.sq))}; TR={c:(cKDTree(g[['x','y']].values),g.index.values) for c,g in G.groupby('county')}
    def bin_(c,q,w):
        """put points into the pieces square x county (a point just outside goes to the nearest piece of its county)"""
        o=np.zeros(len(G)); s=sq(q).values
        for cc,ss,xx,yy,ww in zip(c,s,q.x,q.y,w):
            i=KEY.get((cc,ss)); i=TR[cc][1][TR[cc][0].query([xx,yy])[1]] if i is None else i; o[i]+=ww
        return o
    sh=lambda v: v/G.county.map(pd.Series(v).groupby(G.county).sum()).replace(0,np.nan).values
    G['dom']=bin_(P.cn,P,P.households1086.fillna(0)); isT=pd.Series(False,index=P.index)
    for t in TW.itertuples(): isT|=(np.hypot(P.x-t.x,P.y-t.y)<2500)&(P['name'].str.split().str[0].str.lower().str[:5]==t.town.split()[-1 if t.town=='Kings Lynn' else 0].lower()[:5])&(t.p1086>0)
    print('towns found among the Domesday places:',P[isT].groupby('name').households1086.sum().to_dict()); G['domr']=bin_(P.cn[~isT],P[~isT],P.households1086[~isT].fillna(0)); G['vil']=bin_(OA.county,OA,np.where(OA.t=='Hamlet',.5,1.)); D1,V1,A1=sh(G.domr.values),sh(G.vil.values),sh(G.km2.values)
    north=G.county.isin(NORTH).values; third=np.where(north,(V1+A1)/2,(np.nan_to_num(D1)+V1+A1)/3); T86=bin_(TW.cn,TW,TW.p1086); T77=bin_(TW.cn,TW,TW.p1377*2.5e6/1417380/1.5)
    tot={y:G.county.map(M[y]).values for y in (1086,1290,1377)}; csum=lambda v:G.county.map(pd.Series(v).groupby(G.county).sum()).values
    G['p1086']=T86+(tot[1086]-csum(T86))*np.where(north,third,.95*np.nan_to_num(D1)+.05*A1)   # 1 of 20 households could not be placed: spread evenly
    G['p1377']=T77+(tot[1377]-csum(T77))*third; T90=np.minimum(T77*M[1290].sum()/M[1377].sum(),.8*tot[1290]*T77/np.maximum(csum(T77),1)); G['p1290']=T90+(tot[1290]-csum(T90))*third; pat=G.p1377.values.copy()   # towns grow like the country, at most 80 % of their county
    # real numbers of 1377 where we have them
    v=WW[WW.x.notna()&(WW.how!='outside')]; w=bin_(['Wiltshire']*len(v),v,v.n); k=(G.county=='Wiltshire').values; G.loc[k,'p1377']=w[k]/w[k].sum()*M[1377]['Wiltshire']; real=k.copy()
    v=LW[LW.hundred.isin(COV)]; R=leics_places(P,LW); t=cKDTree(R[['x','y']].values); e=E[E.county=='Leicestershire']; cov=np.isin(R.hundred.values[t.query(e[['x','y']].values)[1]],COV); r=bin_(['Leicestershire']*len(v),v,v.n); a=bin_(e.county[cov],e[cov],e.km2[cov]); k=(G.county=='Leicestershire').values; fr=np.where(k,np.clip(1-a/G.km2,0,1),0); inC=(1-fr)*(pat-T77)*k; G.loc[k,'p1377']=(r*inC.sum()/r.sum()+fr*(pat-T77)+T77)[k]   # the four complete hundreds keep the total that the pattern gives them: their lists add up to less than their part of the county total
    print('Leicestershire: people per listed taxpayer',round(inC.sum()/r.sum(),2),'against',round(M[1377]['Leicestershire']/33831,2)); real|=(k&(fr<.3)); G.loc[real,'p1377']=.97*G.p1377[real]+.03*pat[real]; G['real1377']=real   # a square without a listed place is not empty
    # how good is the pattern inside a county? against the poll tax
    inn=(G.county=='Wiltshire')|((G.county=='Leicestershire')&(fr<.05)); q=G[inn&(G.km2>50)]; l=np.log(pat[q.index]/q.p1377)-np.log(pat[q.index].sum()/q.p1377.sum()); SD=np.quantile(abs(l),.8)/1.2816; print('pattern against the poll tax,',len(q),'squares: 80 % within a factor of',round(np.exp(np.quantile(abs(l),.8)),2),'spread',round(SD,2)); cc=pd.factorize(G.county)[0]
    nat={1086:.15,1290:.12,1377:.12}; cou={1086:.15,1290:.25,1377:.10}; small=np.sqrt(np.clip(100/G.km2.values,1,16))
    out=G[['county','sq','x','y','km2']].copy(); S={}
    for y in (1086,1290,1377):
        p=G[f'p{y}'].values; sdc=np.where(np.isin(G.county,NORTH if y==1086 else ['Cheshire','Durham'] if y==1377 else []),.5 if y==1086 else .25,cou[y]); s0=np.where(north,SD,.2) if y==1086 else np.where(real,.1,SD) if y==1377 else np.full(len(G),SD); s0=s0*np.where(small>1,np.minimum(small,2),1)
        W=p*np.exp(rng.normal(0,1,(ND,len(G)))*s0); cs=np.zeros((ND,cc.max()+1)); 
        for j in range(cc.max()+1): cs[:,j]=W[:,cc==j].sum(1)
        want=pd.Series(p).groupby(cc).sum().values; W=W*(want/cs)[:,cc]*np.exp(rng.normal(0,1,(ND,cc.max()+1))[:,cc]*sdc); W=W*(p.sum()/W.sum(1))[:,None]*np.exp(rng.normal(0,nat[y],(ND,1)))
        lo,hi=np.quantile(W,[.1,.9],axis=0); out[f'people_{y}'],out[f'low_{y}'],out[f'high_{y}'],out[f'hyde_{y}']=p,lo,hi,G[f'h{y}'].values; h=G[f'h{y}'].values; f=lambda v:v/v.sum(); big=G.km2.values>30; o=((h<lo)|(h>hi))&big
        by=lambda v:pd.Series(v).groupby(G.county.values).sum(); s_=lambda v,sz:pd.Series(v).groupby([(G.x//sz).astype(int),(G.y//sz).astype(int)]).sum()
        print(f'\n{y}: {p.sum()/1e6:.2f} million ({np.quantile(W.sum(1),.1)/1e6:.2f} to {np.quantile(W.sum(1),.9)/1e6:.2f}), HYDE {h.sum()/1e6:.2f}; HYDE in the wrong county {50*abs(f(by(p))-f(by(h))).sum():.1f} %, wrong 10 km square {50*abs(f(p)-f(h)).sum():.1f} % (over our versions {np.quantile(50*abs(W/W.sum(1,keepdims=True)-f(h)).sum(1),.1):.0f} to {np.quantile(50*abs(W/W.sum(1,keepdims=True)-f(h)).sum(1),.9):.0f}), 50 km {50*abs(f(s_(p,5e4))-f(s_(h,5e4))).sum():.1f} %; outside our range {o.sum()} of {big.sum()} squares; median range x{np.exp(np.median(np.log(hi/lo)[big])/2):.2f}')
        np.save(f'worlds_{y}.npy',W.astype('float32'))
    out['counted_1377']=real; out['towns']=''
    for t in TW.itertuples(): i=KEY.get((t.cn,int(t.x//10000)*1000+int(t.y//10000))); out.loc[i,'towns']=(out.towns[i]+', '+t.town).strip(', ')
    c=['people','low','high','hyde']; 
    for y in (1086,1290,1377):
        for a in c: out[f'{a}_{y}']=out[f'{a}_{y}'].round(-1).astype(int)
    out[['x','y','km2']]=out[['x','y','km2']].round(0).astype(int); out.to_csv('england_squares.csv',index=False); print('\n',len(out),'pieces,',out.sq.nunique(),'squares'); print(out.sort_values('people_1290',ascending=False)[['county','towns','km2','people_1086','people_1290','people_1377','hyde_1086','hyde_1290','hyde_1377']].head(12).to_string())
if __name__=='__main__': main()
