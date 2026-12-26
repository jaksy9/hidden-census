
import os; os.environ['OPENBLAS_NUM_THREADS']='1'
import sys, json; sys.path.insert(0,'work/exp'); from dev import *; from multiprocessing import Pool
E=pd.read_csv('work/data/england_counties.csv',index_col=0); E.columns=[int(c) for c in E.columns]
EN=E[[1086,1290,1377,1600,1761,1801]].drop('Cornwall'); co=pd.read_csv('work/data/england_coords.csv',index_col=0).loc[EN.index]
SH=[(1316,.10,.05,None),(1349,.45,.10,None),(1361,.15,.07,None),(1369,.08,.05,None),(1375,.08,.05,None),(1390,.06,.04,None),(1400,.05,.04,None),(1413,.04,.03,None),(1434,.05,.03,None),(1439,.05,.03,None),(1464,.04,.03,None),(1479,.08,.05,None),(1558,.06,.03,None)]
DR=[(1350,1500,.004,.003)]; sd={1086:.15,1290:.15,1377:.12,1600:.10,1761:.05,1801:.02}
def f(i):
    p=draw(np.random.default_rng(i)) if i>0 else histsim.DEFAULT
    r=score_region(EN,co,1066,1801,SH,DR,sd,[1290,1377,1600,1761],p,M=1200)
    g=r.groupby(['task','hidden']).mean(numeric_only=True).reset_index()
    return dict(i=i,p=p,crps=float(g.crps.mean()),miss=float(g.typical_miss.mean()),cov=float(g.covered80.mean()),T1=float(g[g.task=='T1'].typical_miss.mean()),T2=float(g[g.task=='T2'].typical_miss.mean()),T3=float(g[g.task=='T3'].typical_miss.mean()))
if __name__=='__main__':
    with Pool(2) as P: R=P.map(f,range(0,140),chunksize=2)
    json.dump(R,open('work/exp/tune_england.json','w'))
    R.sort(key=lambda r:r['crps'])
    for r in R[:8]+[x for x in R if x['i']==0]: print(r['i'],{k:round(v,3) for k,v in r.items() if k not in('i','p')},{k:(tuple(round(float(a),2) for a in v) if isinstance(v,tuple) else round(float(v),2)) for k,v in r['p'].items()})
