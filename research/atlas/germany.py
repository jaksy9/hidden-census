"""Germany before 1816. No country-wide count exists, only tax lists, church lists and state counts of single territories. Every series says how full a territory was compared with 1800;
a region gets the weighted mean of the territories that lie in it. People of a region in an old year = its people of 1816 x that share. Runs after china_add.py and adds the years to counts.csv and parts.csv.
All people in thousands. ref = people (or density, households ...) of the same area around 1800; where the last year is earlier, it is carried on to 1800 with the growth of all Germany."""
import numpy as np, pandas as pd, sys
A='/home/claude/night/atlas/'; B=A+'build/'
# Pfister and Fertig 2010, table 1, columns 2 and 3: millions in their Germany (without the three provinces in the north-east, Schleswig and Alsace-Lorraine)
PF={1500:7.2,1520:8.3,1550:10.1,1600:12.8,1618:13.5,1650:7.9,1700:11.4,1740:14.6,1750:15.6,1755:16.1,1765:16.0,1770:16.6,1780:17.4,1790:18.4,1800:19.4,1805:20.2,1815:21.1}
nat=lambda y:float(np.exp(np.interp(y,list(PF),np.log(list(PF.values())))))
E=[ # region today, weight in the region, name of the series, {year: value}, value of 1800 (None: carry the last one on), source
('Schleswig-Holstein',1,'Schleswig, Holstein, Lauenburg',{850:230,1283:420,1353:230,1460:350,1560:420,1622:472,1660:420,1700:470,1735:524,1769:553},618.1,'Wegemann 1917 and Gudme 1819, in Beiträge zur historischen Statistik Schleswig-Holsteins 1967, p. 9'),
('Mecklenburg-Vorpommern',.75,'Mecklenburg, whole',{1496:130},341,'imperial tax lists of 1496, eMecklenburg; 1816 less Swedish Pomerania'),
('Mecklenburg-Vorpommern',.75,'Mecklenburg, countryside lists',{1703:88},243*nat(1800)/21.6,'Rudert, 88,000 in 1703 and 243,000 in 1819'),
('Mecklenburg-Vorpommern',.25,'Swedish Pomerania',{1764:82.8,1766:89.0},111,'Wikipedia, Swedish Pomerania'),
('Brandenburg',1,'Mark Brandenburg with the Neumark',{1486:308.75,1564:381,1617:418.666,1634:300,1690:413.516,1756:827.68},1131.997,'Wikipedia, Mark Brandenburg'),
('Sachsen',1,'Electorate of Saxony with Lusatia',{1630:1500,1645:1000,1683:1300,1720:1500,1755:1695,1772:1633,1790:1885},1976,'Blaschke 1967 and Schunka, in Wikipedia, Kurfürstentum Sachsen; 1683 Handwörterbuch der Staatswissenschaften'),
('Sachsen-Anhalt',.35,'Electorate of Saxony with Lusatia',{1630:1500,1645:1000,1683:1300,1720:1500,1755:1695,1772:1633,1790:1885},1976,'as Sachsen'),
('Sachsen-Anhalt',.65,'Magdeburg, Halberstadt, Hohnstein',{1713:205.745,1740:269.889,1748:287.659,1786:379.494},417.798,'Behre 1905 and Dieterici, in Handwörterbuch der Staatswissenschaften'),
('Hessen',1,'Hesse-Darmstadt, people per km2',{1629:28.3,1669:25.5,1792:53.3},None,'Fabricius 1864, in Handwörterbuch der Staatswissenschaften'),
('Bayern',.40,'Old Bavaria, countryside',{1666:519,1694:551,1794:923.734-165.355},None,'Schlögl 1988, in Pfister and Fertig 2010; 1794 Historisches Lexikon Bayerns'),
('Bayern',.40,'Bavaria, whole duchy',{1600:900},(923.734+106.898)*nat(1800)/nat(1794),'about 800,000 (Wilson) to 1,000,000 (Wikipedia); 1794 with the Innviertel'),
('Bayern',.45,'Villages of Bamberg, taxpayers',{1558:1746*347/521,1623:1746,1653:850,1672:1172,1731:2066,1750:2360},None,'Morlinghaus 1940, in Pfister and Fertig 2010'),
('Bayern',.15,'Swabian Circle',{1700:1323},2200,'Wikipedia, Schwäbischer Reichskreis'),
('Baden-Württemberg',.47,'Duchy of Württemberg',{1515:350,1598:414.4,1622:444.552,1634:414.536,1639:97.258,1645:121.1,1652:166.014,1669:218.455,1673:251.835,1679:264.616,1697:284,1707:343,1730:425.03,1750:472,1754:477.112,1759:478.979,1771:516,1794:614},660,'church and tax lists, in Handwörterbuch der Staatswissenschaften; 1515 Wikipedia'),
('Baden-Württemberg',.53,'Swabian Circle without Württemberg',{1700:1003},1540,'Wikipedia, Schwäbischer Reichskreis'),
('Rheinland-Pfalz',.5,'Duchy of Zweibrücken',{1606:10*5.2,1635:6*5.2,1661:2*5.2,1700:5.172*5.2,1719:29,1739:33,1750:56,1780:77,1795:85},None,'Heinz 2010, in the mill lexicon of E. Ref; 5.2 people to a man on the oath list, my choice to fit 1719'),
('Rheinland-Pfalz',.5,'Parishes of the deanery of Piesport',{},None,''),
('Niedersachsen',.3,'County of Oldenburg',{1662:62,1702:65.68,1769:79.071},None,'Hinrichs and Reinders 1987, in Pfister and Fertig 2010'),
('Niedersachsen',.7,'Brunswick-Wolfenbüttel with the city',{1663:80.6,1760:153.98,1788:184.708,1793:191.713},200.8,'Wikipedia, Fürstentum Braunschweig-Wolfenbüttel; the city in 1671 from Pfister 2020'),
('Nordrhein-Westfalen',.5,'Prussian lands in Westphalia, people per km2',{1710:51.8,1734:53.7,1766:50.0,1786:54.8},54.8,'Dieterici, in Handwörterbuch der Staatswissenschaften'),
('Nordrhein-Westfalen',.5,'Duchy of Westphalia and Recklinghausen',{1440:73.5},156.0,'Wikipedia, Herzogtum Westfalen and Geschichte Westfalens'),
('Nordrhein-Westfalen',.5,'Parishes of the deanery of the Ahr',{},None,''),
]
def chain(pairs):   # counts of the same parishes in pairs of years, put end to end; the last year is 1
    v={pairs[-1][2]:1.}; 
    for a,x,b,y in pairs[::-1]: v[a]=v[b]*x/y
    return dict(sorted(v.items()))
PI=chain([(1606,7527,1669,7304),(1669,10183,1684,10541),(1684,9645,1715,12219),(1715,10202,1773,16430)]); AH=chain([(1665,3100,1684,2650),(1684,2110,1715,2312),(1715,4961,1732,4410),(1732,18041,1743,20694)]); SL='communicants, own research of Schlöder in Pfister and Fertig 2010'
E=[e[:3]+(PI if 'Piesport' in e[2] else AH if 'Ahr' in e[2] else e[3],)+(e[4],e[5] or SL) for e in E]; E+=[('Saarland',)+e[1:] for e in E if e[0]=='Rheinland-Pfalz']
YEARS={1480:45,1560:40,1620:22,1655:20,1700:17,1750:16}   # year of the map: how far a series may be from it
def value(v,ref,y,tol):   # level of 1800 = 1; between two years of a series on a straight line (log), else the nearest year within tol
    t=sorted(v); r=ref or v[t[-1]]*nat(1800)/nat(t[-1])
    if y in v: return v[y]/r
    a=[k for k in t if k<y]; b=[k for k in t if k>y]
    if a and b and (b[0]-a[-1]<=100 or min(y-a[-1],b[0]-y)<=tol): w=(y-a[-1])/(b[0]-a[-1]); x=np.exp((1-w)*np.log(v[a[-1]])+w*np.log(v[b[0]]))
    else:
        k=min(t,key=lambda k:abs(k-y)); 
        if abs(k-y)>tol: return None
        x=v[k]
    return x/r
FRANZ={'Nordrhein-Westfalen':.05,'Niedersachsen':.05}   # no series before the war; Franz 1979 puts the losses of the north-west under 10 %
def table():
    out={}; det=[]
    for y,tol in YEARS.items():
        for reg in dict.fromkeys(e[0] for e in E):
            z=[(e[1],value(e[3],e[4],y,tol),e[2]) for e in E if e[0]==reg]; z=[q for q in z if q[1]]
            if z: out[reg,y]=float(np.exp(sum(w*np.log(x) for w,x,_ in z)/sum(w for w,_,_ in z))); det+=[(y,reg,n,round(x,3),w) for w,x,n in z]
    for r,l in FRANZ.items(): out[r,1620]=out[r,1655]/(1-l); det.append((1620,r,'level of 1655 and a small loss in the war (Franz 1979)',round(out[r,1620],3),1))
    return pd.Series(out).unstack(),pd.DataFrame(det,columns='year region series level_1800_is_1 weight'.split())
if __name__=='__main__':
    from method import *
    I,D=table(); I=I[sorted(I.columns)]; print(I.round(2).to_string()); D.to_csv(B+'germany_series.csv',index=False)
    bs=bases('DEU'); M=Country('Germany',bs,hide=tuple(YEARS)); s=pd.Series(M.P[1816],[b[4:] for b in bs]); N1800=16.7e3; print('share of 1816',(100*s).round(1).to_dict())
    c=pd.read_csv(B+'counts.csv',dtype={'scheme':str}); p=pd.read_csv(B+'parts.csv',dtype={'scheme':str}); c=c[~c.scheme.str.startswith('territories')]; p=p[~p.scheme.str.startswith('territories')]; new=[]; npa=[]
    for y in I.columns:
        for r,v in I[y].dropna().items(): new.append(('Germany',y,f'territories {y}',r,s[r]*N1800*v*1000)); npa.append(('Germany',f'territories {y}',r,'DEU:'+r,1.))
        cov=s[I[y].dropna().index].sum(); print(y,'regions with a series hold',round(100*cov),'% of the people of 1816; their mean level',round((s*I[y]).sum()/cov,3),'-> all Germany, if the rest was the same:',round(16.7*(s*I[y]).sum()/cov,1),'million; Pfister and Fertig in today\'s borders',round(nat(y)*16.7/19.4,1) if y>=1500 else '')
    pd.concat([c,pd.DataFrame(new,columns=c.columns)]).to_csv(B+'counts.csv',index=False); pd.concat([p,pd.DataFrame(npa,columns=p.columns)]).to_csv(B+'parts.csv',index=False)
