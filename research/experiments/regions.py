"""Test regions. Disaster dates and rough sizes are general historical knowledge, given to every method that can use them;
sizes are broad on purpose and were written down before the test regions were scored."""
import numpy as np, pandas as pd
from where import DATA
def _r(f):
    d=pd.read_csv(DATA+f,index_col=0); return d
def england():
    d=_r('england_counties.csv'); d.columns=[int(c) for c in d.columns]; d=d[[1086,1290,1377,1600,1761,1801]].drop('Cornwall').astype(float)
    co=_r('england_coords.csv').loc[d.index]
    sh=[(1316,.10,.05,None),(1349,.45,.10,None),(1361,.15,.07,None),(1369,.08,.05,None),(1375,.08,.05,None),(1390,.06,.04,None),(1400,.05,.04,None),(1413,.04,.03,None),(1434,.05,.03,None),(1439,.05,.03,None),(1464,.04,.03,None),(1479,.08,.05,None),(1558,.06,.03,None)]
    dr=[(1350,1500,.004,.003)]
    return dict(name='England',data=d,coords=co,y0=1066,shocks=sh,drains=dr,sd={1086:.15,1290:.15,1377:.12,1600:.10,1761:.05,1801:.02},
        cases=[([y for y in d.columns if y!=h],h) for h in (1290,1377,1600,1761)])
def japan():
    d=_r('japan_provinces.csv').drop(columns='circuit').drop(['Hokkaido','Ryukyu']); d.columns=[int(c) for c in d.columns]; d=d.drop(columns=1873).astype(float)
    co=_r('japan_coords.csv').loc[d.index]
    sh=[(1732,.03,.03,None),(1756,.015,.015,None),(1784,.04,.03,None),(1787,.02,.02,None),(1837,.04,.03,None)]
    return dict(name='Japan',data=d,coords=co,y0=1700,shocks=sh,drains=[],sd={y:.04 for y in d.columns},
        cases=[([1721,1846],h) for h in (1750,1786,1792,1804,1828,1840)])
def ireland():
    d=_r('ireland_counties.csv').drop(columns='province'); d.columns=[int(c) for c in d.columns]
    d.loc['Antrim & Down']=d.loc[['Antrim','Down','Belfast']].sum(); d=d.drop(['Antrim','Down','Belfast']).astype(float)
    co=_r('ireland_coords.csv'); a=co.loc['Antrim']; b=co.loc['Down']; co.loc['Antrim & Down']=[(a['lat']+b['lat'])/2,(a['lon']+b['lon'])/2,a.iloc[2]+b.iloc[2]]
    co=co.loc[d.index]
    sh=[(1848,.20,.08,None)]; dr=[(1851,1911,.012,.006)]
    return dict(name='Ireland',data=d,coords=co,y0=1800,shocks=sh,drains=dr,sd={y:.015 for y in d.columns},
        cases=[([1821,1871],h) for h in (1831,1841,1851,1861)])
def sweden():
    d=_r('sweden_counties.csv'); d.columns=[int(c) for c in d.columns]; d=d.astype(float); co=_r('sweden_coords.csv').loc[d.index]
    return dict(name='Sweden',data=d,coords=co,y0=1720,shocks=[(1773,.03,.02,None),(1809,.03,.02,None)],drains=[],sd={y:.02 for y in d.columns},cases=[([1749,1860],h) for h in (1772,1795,1810,1830)])
def denmark():
    d=_r('denmark_parishes.csv'); d.columns=[int(c) for c in d.columns]; d=d.astype(float); co=_r('denmark_coords.csv').loc[d.index]
    return dict(name='Denmark',data=d,coords=co,y0=1760,shocks=[],drains=[],sd={y:.03 for y in d.columns},cases=[([1787,1901],h) for h in (1801,1834,1860,1880)])
