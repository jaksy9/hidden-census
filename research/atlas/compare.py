"""Our rule, HYDE and three simpler rules on the same hidden counts, with an uncertainty from drawing the countries again.
closest   the shares of the closest other count of the country, unchanged
line      a straight line (on the log scale) between the counts on both sides; the closest count where there is only one side
background  HYDE's shares without its jumps, mixed with a fifth of even spreading over the land; knows no count at all
Run gpfit.py first: it writes gp_cases.pkl and prints the table of our rule, whose settings are chosen without the country itself."""
import numpy as np, pandas as pd, pickle
B='/home/claude/night/atlas/build/'
X=pickle.load(open(B+'gp_cases.pkl','rb')); rule=[]; go=False
for l in open(B+'log_gpfit.txt'):
    w=l.split()
    if w[:5]==['country','hidden','rule','best','HYDE']: go=True; continue
    if go and len(w)==5: rule.append((w[0],int(w[1]),float(w[2]),float(w[4])))
assert [(c['n'],c['y']) for c in X]==[r[:2] for r in rule]
R=[]
for c,r in zip(X,rule):
    v=c['v']/c['v'].sum(); y=c['y']; ys=np.array(c['ys'],float); wr=lambda lp:50*np.abs(v-(q:=c['W']@np.exp(lp))/q.sum()).sum()
    bg=wr(c['mt']); cl=li=bg; gap=np.nan   # with no other count, nothing but the background is left
    if len(ys):
        cl=wr(c['lp'][int(np.argmin(np.abs(ys-y)))]); a,b=np.flatnonzero(ys<y),np.flatnonzero(ys>y); gap=np.abs(ys-y).min(); li=cl
        if len(a) and len(b): a,b=a[-1],b[0]; t=(y-ys[a])/(ys[b]-ys[a]); li=wr((1-t)*c['lp'][a]+t*c['lp'][b])
    assert abs(50*np.abs(v-c['h']/c['h'].sum()).sum()-r[3])<.06
    R.append((c['n'],y,len(v),(ys<y).sum(),(ys>y).sum(),gap,r[2],li,cl,bg,r[3]))
N=['our_rule','line','closest','background','HYDE']; T=pd.DataFrame(R,columns=['country','hidden_count','regions','counts_before','counts_after','years_to_closest_count']+N); T['country']=T.country.replace('Czechoslovakia','Bohemia')
T.round(1).to_csv(B+'tests_compare.csv',index=False)
Q=T.groupby(['country','hidden_count'],sort=False)[N].mean().reset_index(); G=Q.groupby('country')[N].mean()
print(len(T),'tests,',len(Q),'hidden counts,',len(G),'countries'); print('mean over countries',G.mean().round(1).to_dict()); print('mean over counts   ',Q[N].mean().round(1).to_dict())
rng=np.random.default_rng(1); I=rng.integers(0,len(G),(20000,len(G)))
for n in N[1:]:
    d=(G[n]-G.our_rule).values; b=d[I].mean(1); print(f'{n:10s} minus our rule: {d.mean():.1f} points, 95 % range {np.quantile(b,.025):.1f} to {np.quantile(b,.975):.1f}; our rule closer in {int((Q.our_rule<Q[n]).sum())} of {len(Q)} counts, in {int((G.our_rule<G[n]).sum())} of {len(G)} countries')
d=(G.HYDE-G.closest).values; b=d[I].mean(1); print(f'HYDE minus closest: {d.mean():.1f} points, {np.quantile(b,.025):.1f} to {np.quantile(b,.975):.1f}; closest better in {int((Q.closest<Q.HYDE).sum())} of {len(Q)}')
def part(name,m): q=Q[m]; g=q.groupby('country')[N].mean(); print(f'{name}: {len(q)} counts, {len(g)} countries',g.mean().round(1).to_dict(),'closer than HYDE in',int((q.our_rule<q.HYDE).sum()),'; than closest in',int((q.our_rule<q.closest).sum()))
part('hidden before 1500',Q.hidden_count<1500); part('hidden 1500 to 1699',(Q.hidden_count>=1500)&(Q.hidden_count<1700)); part('hidden from 1700',Q.hidden_count>=1700)
# the regional numbers of these countries were worked out by historians
est={'Austria','Netherlands','Poland','England'}; part('without estimates by researchers',~(Q.country.isin(est)|((Q.country=='Japan')&(Q.hidden_count<1721))|((Q.country=='Italy')&(Q.hidden_count!=1595))|((Q.country=='Sweden')&(Q.hidden_count<1749))|(Q.country=='Belgium')))
gp=T.groupby(['country','hidden_count'],sort=False).years_to_closest_count.min().values; part('closest count 150 years away or more',gp>=150); part('closest count less than 150 years away',gp<150)

# every hidden region with its share in the count, in our rule, in the closest other count and in HYDE, for the countries whose numbers may be passed on
import re
SET={n:tuple(float(x) for x in s.split(',')) for n,s in re.findall(r'([A-Z]\w+) \(([^)]*)\)',open(B+'log_gpfit.txt').read())}; NOT={'Austria','England','Netherlands','Italy','Hungary','Sweden','Ireland',('Spain',1705)}; U=[]; many={}
def pred(c,a,tau,e,mode):
    if not c['ys']: return c['mt'] if mode else c['m0']
    t=np.array(c['ys'],float); k=lambda d:a+np.exp(-np.abs(d)/tau); w=np.linalg.solve(k(t[:,None]-t[None])+e*np.eye(len(t)),k(t-c['y'])); return (c['mt'] if mode else c['m0'])+w@(c['lp']-(c['mk'] if mode else c['m0']))
for c,r in zip(X,rule):
    q=c['W']@np.exp(pred(c,*SET[c['n']])); q/=q.sum(); v=c['v']/c['v'].sum(); h=c['h']/c['h'].sum(); assert abs(50*np.abs(q-v).sum()-r[2])<.06,(r,50*np.abs(q-v).sum())
    ys=np.array(c['ys'],float); cl=c['W']@np.exp(c['lp'][int(np.argmin(np.abs(ys-c['y'])))] if len(ys) else c['mt']); cl/=cl.sum(); n=c['n'].replace('Czechoslovakia','Bohemia'); many[n,c['y']]=many.get((n,c['y']),0)+1
    if n not in NOT and (n,c['y']) not in NOT: U+=[(n,c['y'],many[n,c['y']],u,*[round(100*float(x),3) for x in z]) for u,*z in zip(c['units'],v,q,cl,h)]
U=pd.DataFrame(U,columns='country hidden_count version region counted_percent our_rule_percent closest_count_percent HYDE_percent'.split()); U.to_csv(B+'tests_regions.csv',index=False); print(len(U),'regions,',U.groupby(['country','hidden_count']).ngroups,'hidden counts,',U.country.nunique(),'countries in the open file')
