import sys; sys.path.insert(0,'work/exp'); from run_regions import *
r=regions.england(); D=r['data']; out=[]
for L in (0,.15,.25,.35,.45,.55,.65):
    sh=[(y,(L if y==1349 else m),s,w) for (y,m,s,w) in r['shocks']]; f=shockgrowth(sh,r['drains']); d=dict(assumed_loss_1349=L)
    for kn,h in r['cases'][:3]: p=f(D[kn],h,kn); d[f'typical {h}']=bench.metrics(p,D[h])['typical_miss']; d[f'total {h}']=bench.metrics(p,D[h])['total_miss']
    out.append(d)
print('all later waves kept'); print(pd.DataFrame(out).round(1).to_string(index=False)); out=[]
for yr in (1300,1325,1349,1370,1390):
    sh=[((yr if y==1349 else y),m,s,w) for (y,m,s,w) in r['shocks']]; f=shockgrowth(sh,r['drains']); d=dict(assumed_year=yr)
    for kn,h in r['cases'][:3]: p=f(D[kn],h,kn); d[f'typical {h}']=bench.metrics(p,D[h])['typical_miss']
    out.append(d)
print(pd.DataFrame(out).round(1).to_string(index=False))
one=[x for x in r['shocks'] if x[0]==1349]; f=shockgrowth(one,[]); print('only the 1349 plague, no later waves:',{h:round(bench.metrics(f(D[kn],h,kn),D[h])['typical_miss'],1) for kn,h in r['cases']})
