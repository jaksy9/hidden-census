"""Writes the open map as plain tables. Runs after all.sh. Without an argument the tables go to the work folder and nothing in open_map/ changes:
HIDDEN_CENSUS_MAP=open PYTHONPATH=research/atlas python open_map/how_it_was_made/export_open.py [folder]"""
import sys,json,re,pickle,gzip,unicodedata,numpy as np,pandas as pd
from where import B, CHINA, REPO, SRC, OPEN
assert OPEN, 'set HIDDEN_CENSUS_MAP=open'
import atlas as X, data_open as DO, data_gov as Z
from pathlib import Path
O=Path(sys.argv[1] if len(sys.argv)>1 else B+'export'); O.mkdir(exist_ok=True); C,M=X.C,X.M; INV={v:k for k,v in X.NAME.items()}
# ------------------------------------------------ regions
FIX={'Sjaælland':'Sjælland','Orebro':'Örebro','Aoste':'Aosta','Turin':'Torino','Laoighis':'Laois','Barletta-Andria Trani':'Barletta-Andria-Trani','Bozen':'Bolzano (Bozen)','Crotene':'Crotone','Sankt Gallen':'St. Gallen','Lucerne':'Luzern','Severno-Backi':'Severno-Bački','Južno-Backi':'Južno-Bački','Zapadno-Backi':'Zapadno-Bački'}
ALL={'LVA':'Latvia','MLT':'Malta','SVN':'Slovenia','MKD':'North Macedonia','MNG':'Mongolia'}
ISO=dict(l.split('=') for l in 'ENG=England,WAL=Wales,SCO=Scotland,IRL=Ireland,DNK=Denmark,FRO=Faroe Islands,SWE=Sweden,NOR=Norway,FIN=Finland,ALD=Finland,FRA=France,MCO=Monaco,BEL=Belgium,LUX=Luxembourg,NLD=Netherlands,DEU=Germany,POL=Poland,CZE=Czechia,SVK=Slovakia,CHE=Switzerland,LIE=Liechtenstein,AUT=Austria,HUN=Hungary,ROU=Romania,ESP=Spain,AND=Andorra,GIB=Gibraltar,PRT=Portugal,ITA=Italy,SMR=San Marino,VAT=Vatican,SRB=Serbia,KOS=Kosovo,BIH=Bosnia and Herzegovina,HRV=Croatia,SVN=Slovenia,MNE=Montenegro,MKD=North Macedonia,ALB=Albania,GRC=Greece,BGR=Bulgaria,TUR=Turkey,RUS=Russia,UKR=Ukraine,BLR=Belarus,LTU=Lithuania,LVA=Latvia,EST=Estonia,MDA=Moldova,ISL=Iceland,MLT=Malta,JPN=Japan,KOR=Korea,MNG=Mongolia,CNP=China,CNO=China'.split(','))
chi=pd.read_csv(CHINA+'china_map_1820.csv').set_index('id'); prov=chi.region.to_dict(); cname={i:n for i,n in chi['name'].items()}
sz=X.R[['country','region']].drop_duplicates(); BS=M.BS; rows=[]
rid=lambda b: 'CHN:'+b[4:] if b[:4] in('CNP:','CNO:') else b[:4]+FIX[b[4:]].replace('Bolzano (Bozen)','Bolzano') if b[4:] in FIX else b
for g_,b in sz.values:
    n=b[4:]; p=''
    if b[:4]=='CNP:': n=cname[int(b[4:])].replace('Suntian','Shuntian').replace('Chengdufu','Chengdu Fu').replace('Lan Zhoufu','Lanzhou Fu'); p=prov[int(b[4:])]
    elif n=='all': n=ALL[b[:3]]
    ch=b[:4] in('CNP:','CNO:'); rows.append((rid(b),{'BEL:Luxembourg':'Luxembourg (province of Belgium)','LUX:Luxembourg':'Luxembourg (district)'}.get(b,FIX.get(n,n)),g_,ISO[b[:3]],p,None if ch else round(BS['lat'][b],4),None if ch else round(BS['lon'][b],4),round(BS.l[b],1)))
OTHER={'DEU:Bayern':'Bavaria','DEU:Hessen':'Hesse','DEU:Mecklenburg-Vorpommern':'Mecklenburg-Western Pomerania','DEU:Niedersachsen':'Lower Saxony','DEU:Nordrhein-Westfalen':'North Rhine-Westphalia','DEU:Rheinland-Pfalz':'Rhineland-Palatinate','DEU:Sachsen':'Saxony','DEU:Sachsen-Anhalt':'Saxony-Anhalt','DEU:Thüringen':'Thuringia','AUT:Kärnten':'Carinthia','AUT:Niederösterreich':'Lower Austria','AUT:Oberösterreich':'Upper Austria','AUT:Steiermark':'Styria','AUT:Tirol':'Tyrol','CHE:Luzern':'Lucerne','CHE:Genève':'Geneva','CHE:Graubünden':'Grisons','CHE:Ticino':'Tessin','CHE:Zürich':'Zurich','CHN:208':'Beijing;Peking','CHN:104':'Nanjing;Nanking','CHN:215':'Shanghai','CHN:247':'Wuhan','CHN:67':'Canton;Hong Kong','CHN:294':'Kunming','CHN:218':'Soochow','ENG:Shropshire':'Salop','ENG:Hampshire':'Southampton','SWE:Skåne':'Scania','SWE:Dalarna':'Kopparberg'}
RG=pd.DataFrame(rows,columns='region_id region country state_today province_1820 lat lon land_km2'.split()).sort_values(['country','region_id']); assert RG.region_id.is_unique; assert set(OTHER)<=set(RG.region_id); RG.insert(2,'other_names',RG.region_id.map(OTHER)); RG.insert(5,'larger_region',RG.region_id.map(pd.read_csv(REPO+'open_map/how_it_was_made/larger_regions.csv').set_index('region_id').larger_region)); RG.to_csv(O/'regions.csv',index=False)
nm=RG.set_index('region_id').region; YY=[1000,1100,1200,1300,1400,1500,1600,1700,1720,1750,1780,1800]
H=pd.DataFrame({str(y):M.hb(y) for y in YY}); extra=set(H.index)-set(sz.region); print('regions in HYDE sums but not in the map:',extra); H=H[H.index.isin(sz.region)]; H.index=[rid(b) for b in H.index]; H.round(1).rename_axis('region_id').reset_index().sort_values('region_id').to_csv(O/'hyde.csv',index=False)
# ------------------------------------------------ sources
A_='https://archive.org/details/'; PD_='public domain'; BYSA='CC BY-SA 4.0'; Q_='a few numbers quoted from the book, with its name'
S={'hyde':('HYDE 3.5, baseline version, Klein Goldewijk and others; paper: https://doi.org/10.5194/essd-9-927-2017','https://public.yoda.uu.nl/geo/UU01/F45D44.html','CC BY'),
'domesday':('Domesday Book 1086, counted by Henry Ellis 1833, in F. W. Maitland, Domesday Book and Beyond, 1897, table I','https://www.gutenberg.org/ebooks/43255',PD_),
'polltax':('Poll tax of 1377, Exchequer accounts, in C. Oman, The Great Revolt of 1381, 1906, pages 163 to 165',A_+'greatrevoltof13800omanuoft',PD_),
'rickman':('J. Rickman, estimated population by county 1570 to 1750, census report of 1841','https://pastplace.org/census/GB1841ABS_1/6',PD_),
'parishes1831':('Census of 1801 by parish, in: Comparative account of the population of Great Britain in the years 1801, 1811, 1821 and 1831, London 1831, pages 367 to 404; the shires after J. G. Kyd (ed.), Scottish Population Statistics',A_+'b30450019',PD_),
'wales':('Census of 1801, Wales by county, census report of 1861, table V',A_+'b24751261_0001',PD_),
'kyd':("A. Webster, 1755, and census of 1801, in J. G. Kyd (ed.), Scottish Population Statistics, appendix I",'https://deriv.nls.uk/dcn23/1266/1377/126613778.23.pdf',Q_),
'sinclair1798':("A. Webster's count of 1755 by shire and parish, in: J. Sinclair, The Statistical Account of Scotland, volume 20, 1798, pages 587 to 621. Some parishes stand in another shire than there, as in J. G. Kyd (ed.), Scottish Population Statistics",A_+'bim_eighteenth-century_the-statistical-account-_sinclair-john-sir_1791_20',PD_),
'dobbs':("Houses 1712 and 1725: A. Dobbs, An Essay on the Trade and Improvement of Ireland, 1731; families 1732: Abstract of the Number of Protestant and Popish Families, 1736; both in Thom's Collection of Tracts, vol. 2, 1861",A_+'acollectiontrac02thomgoog',PD_),
'beaufort':('D. A. Beaufort, Memoir of a Map of Ireland, 1792',A_+'memoirofmapofire00beau',PD_),
'irecensus':('Censuses of Ireland 1821 to 1871, tables of the Central Statistics Office and NISRA','https://www.cso.ie/en/census/','CC BY 4.0'),
'wur':('Censuses 1795 to 1971 by province, Wageningen University report 429176, table 2','https://edepot.wur.nl/429176',Q_),
'map1470':('Our map of the Low Countries around 1470, made from (Re)counting the Uncounted, Stapel and others','https://doi.org/10.34894/V06QW8',BYSA),
'peuchet':('J. Peuchet, Statistique élémentaire de la France, 1805, pages 78, 79, 254 and 255',A_+'statistiquelmen00peucgoog',PD_),
'lot':("L'état des paroisses et des feux de 1328, after F. Lot 1929",'http://sourcesmedievales.unblog.fr/',PD_),
'vauban':('S. de Vauban, La dixme royale, 1707, chapter 7','http://echo.auxerre.free.fr/dossier_telechargement/Vauban/La%20dixme%20royale.pdf',PD_),
'insee':('Insee, Statistique générale de la France, Territoire et population, table T86','https://www.insee.fr/fr/statistiques/2591293','Licence Ouverte 2.0'),
'gonzalez':('T. González, Censo de población de las provincias y partidos de la Corona de Castilla en el siglo XVI, 1829, pages 387 to 390','https://ine.es/dyngs/PUB/en/index.htm?cid=1442',PD_),
'ladero':('Regions of Castile 1528 and the other kingdoms about 1490, in M. A. Ladero Quesada, Población de las ciudades en la baja Edad Media; divided with the tax households of 1528 (INE) and the hearths of Aragon in 1495 (Spanish Wikipedia)','https://chi.guimaraes.pt/actas/1CHI/vol1/1chi-vol1-007.pdf',Q_),
'spain1787':('Censo de la poblacion de España de el año de 1797, with the numbers of 1787, printed 1801, scan of the INE','https://www.ine.es/prodyser/pubweb/censo_godoy/Censo_Godoy_T1.pdf',PD_),
'rodrigues':('T. F. Rodrigues (ed.), História da População Portuguesa, 2008, page 177; 1801: census','https://www.cepese.pt/',Q_),
'mazzella':('S. Mazzella, Descrittione del Regno di Napoli, 1601, page 324',A_+'bub_gb_GeNosdvCoM0C',PD_),
'hassel':('G. Hassel, Statistischer Umriss der sämmtlichen europäischen Staaten, part 1, 1823, and part 2, 1824',A_+'10326198bsb',PD_),
'zyablovsky1807':('Ye. F. Zyablovsky, Novejshee zemleopisanie Rossijskoj imperii, part 2, 1807, pages 4 to 227: people of the governorates, by part 1, page 90 (1807) those of the revision of 1795. Divided by their districts of 1858 (Statisticheskiya tablitsy Rossijskoj imperii 2, 1863), which are divided among the regions of today after a drawing of the districts of 1897 by Altes (Wikimedia Commons, CC BY-SA 4.0, after Hellerick), by land and the people of 1800 in HYDE 3.5 (CC BY 3.0), and set to the people of 1795 in the large areas of Bruk and Kabuzan. Bialystok from his book of 1810 (Zemleopisanie, part 6) and Bessarabia of 1817 (Wikipedia), both moved back to 1795',A_+'NovejsheezemleopisanieRossijskojimperii3',PD_+' / '+BYSA+' / CC BY 3.0'),
'becher1841':('Galicia and Bukovina: S. Becher, Statistische Uebersicht der Bevoelkerung der oesterreichischen Monarchie, 1841, page 54, at the size of 1798 (J. A. Demian 1804, page 14). Divided by the districts of 1857 (Statistische Uebersichten, Vienna 1859)',A_+'bub_gb_DqUuAQAAIAAJ',PD_),
'hassel1819':('G. Hassel, Erdbeschreibung der Preussischen Monarchie, 1819: people of the districts about 1816. East Prussia: pages 542 to 568, at the size of 1795 (G. Hassel, Statistischer Umriss, part 1, 1805, page 29). Silesia: pages 229 to 286, at the size of the whole province in 1816 (Prussian provinces, German Wikipedia). Districts that a border of today cuts are divided with HYDE 3.5 (CC BY 3.0) and places of GeoNames (CC BY 4.0)',A_+'10429254bsb',PD_+' / CC BY 3.0 / CC BY 4.0'),
'wikiat':('German Wikipedia: Niederösterreich, and Demografie Österreichs','https://de.wikipedia.org/wiki/Demografie_%C3%96sterreichs',BYSA),
'scb':('Statistiska centralbyrån, Historisk statistik för Sverige, part 1, 1969, table 5','https://www.scb.se/','CC BY 4.0'),
'dst':('Danmarks Statistik, Befolkningsforholdene i Danmark i det 19. Aarhundrede, 1905, table 6','https://dst.dk/pubfile/19256/Befolk1905',PD_),
'falbe':('V. Falbe-Hansen, Stavnsbaands-løsningen og landboreformerne, vol. 1, 1888, page 126',A_+'stavnsbaandsls01falb',PD_),
'aschehoug':('T. H. Aschehoug, Statistiske studier over folkemængde og jordbrug i Norges landdistrikter, 1890, pages 8 to 14',A_+'statistiskestud00aschgoog',PD_),
'canzler':('J. G. Canzler, Mémoires pour servir à la connoissance des affaires politiques et économiques du royaume de Suède, 1776, table XVII',A_+'memoirespourserv00canz',PD_),
'ruehs':('F. Rühs, Finland und seine Bewohner, 1809, and Schweden, 1807',A_+'10452453bsb',PD_),
'finyear':('Statistical Yearbook of Finland 1972, table 12',A_+'educacion-finlandia-1991','CC BY 4.0'),
'engel':("Tax accounts of the treasurer Sigismund Ernuszt, 1494 and 1495, in J. C. Engel, Geschichte des Ungrischen Reichs und seiner Nebenländer, vol. 1, 1797, pages 20 to 39 and 130 to 149",A_+'10899302bsb',PD_),
'habsburg1805':('Austrian and Hungarian lands by printed counts of 1785 to 1817: G. Hassel, Statistischer Umriss der sämmtlichen europäischen Staaten, part 1, 1823; M. von Schwartner 1811; G. Thirring 1938. Each land divided by its districts of 1857 (Statistische Übersichten, Vienna 1859), which are divided among the regions of today with HYDE 3.5 (CC BY 3.0) and places of GeoNames (CC BY 4.0), in Croatia also with the people of 1857 by county of today (Croatian Bureau of Statistics, Naselja i stanovništvo Republike Hrvatske 1857-2001). All numbers and pages: research/atlas/habsburg_printed.csv','https://github.com/jaksy9/hidden-census/blob/main/research/atlas/habsburg_printed.csv',PD_+' / CC BY 3.0 / CC BY 4.0'),
'schwartner':('M. von Schwartner, Statistik des Königreichs Ungern, 1811, part 2, pages 519 to 521',A_+'statistikdeskon00schwgoog',PD_),
'kovacs':('Six areas in the south in 1720, after I. Acsády 1896, quoted by A. Kovács; raised to 4.3 million people in all, after Wellmann','https://real.mtak.hu/239869/1/Kovacs_Alajos_002_BMEKonyvek_.pdf',Q_),
'bohemia':('Bohemia 1820: J. E. Ponfikl 1822; Moravia 1775: F. J. Schwoy 1793 and 1794; Slovakia 1805: M. von Schwartner 1811',A_+'10010909bsb',PD_),
'salt':('Salt census of Bohemia 1702 by district, Czech Wikipedia, after Maur and Píšová','https://cs.wikipedia.org/wiki/Boleslavsk%C3%BD_kraj',BYSA),
'gus':('Główny Urząd Statystyczny, Historia Polski w liczbach, 1994, tables 5 and 9, after Gieysztorowa and Vielrose','https://statlibr.stat.gov.pl/exlibris/aleph/a22_1/apache_media/ENGE1XTELCYA9YFD3XDCTXQ37VP5F3.pdf','free reuse with the name of the source'),
'prussia':('Prussian provinces 1816 to 1819, German Wikipedia','https://de.wikipedia.org/wiki/Provinz_Schlesien',BYSA),
'bund':('States of the German Confederation in 1816, German Wikipedia','https://de.wikipedia.org/wiki/Deutscher_Bund',BYSA),
'territories':('21 series of single territories, listed with their sources in research/atlas/germany_territories.csv','https://github.com/jaksy9/hidden-census/blob/main/research/atlas/germany_territories.csv',BYSA),
'bruk':('S. I. Bruk and V. M. Kabuzan, Numbers and settlement of the Russian people 1678 to 1917','https://www.politpros.com/journal/read/?ID=431',Q_),
'neigebaur':('J. F. Neigebaur, Beschreibung der Moldau und Walachei, 1854, pages 116, 117 and 125 to 127',A_+'beschreibungdermoldauundwalachei',PD_),
'moldavia':('Census of Moldavia 1772 and 1773, Romanian Wikipedia','https://ro.wikipedia.org/wiki/Recens%C4%83m%C3%A2ntul_Moldovei_din_1772-1773',BYSA),
'barkan':('Ottoman registers of 1520 to 1535, Ö. L. Barkan as printed by N. Todorov, in a thesis of METU','https://open.metu.edu.tr/bitstream/handle/11511/15676/index.pdf',Q_),
'japan':('Surveys of the shogunate by province 1721 to 1846, Japanese Wikipedia, after Hayami Akira','https://ja.wikipedia.org/wiki/江戸時代の日本の人口統計',BYSA),
'kito':('Estimates by province for 725 to 1600, Japanese Wikipedia, after Kitō Hiroshi','https://ja.wikipedia.org/wiki/近代以前の日本の人口統計',BYSA),
'korea1432':('Households and people by province 1404 to 1432, National Institute of Korean History','https://contents.history.go.kr/mobile/nh/view.do?levelId=nh_025_0020_0010_0020',Q_),
'korea':('People by province 1648 to 1910, National Institute of Korean History','https://contents.history.go.kr/mobile/nh/view.do?levelId=nh_033_0020_0010_0020',Q_),
'songshi':('宋史 地理志, chapters 85 to 90 (History of the Song), households by prefecture','https://zh.wikisource.org/wiki/宋史/卷085',PD_),
'songshi1080':('宋史 地理志, chapters 89 and 90: households that are older than the rest: the book dates 44 to the years 元豐, 1078 to 1085, and 賀州 has no year. They are set to 1080, the year of 元豐九域志, where 25 of the 45 stand with the same number and the other 20 differ in one to three digits','https://zh.wikisource.org/wiki/宋史/卷090',PD_),
'jinshi':('金史 地理志, chapters 24 to 26 (History of the Jin), households by prefecture','https://zh.wikisource.org/wiki/金史/卷24',PD_),
'wenxian':('文獻通考, chapter 11, households by circuit','https://zh.wikisource.org/wiki/文獻通考',PD_),
'yuanshi':('元史 地理志, chapters 58 to 63 (History of the Yuan), households by prefecture','https://zh.wikisource.org/wiki/元史/卷058',PD_),
'yuanshi1330':('元史 地理志, chapter 62: the households of 湖州路. The book says that the register of 1290 is missing there and gives the tax list of the years 至順 instead. It is set to 1330, the first of these years, for which chapter 58 gives the sum of that list','https://zh.wikisource.org/wiki/元史/卷062',PD_),
'ming':('Provinces: Broadberry and Guan 2026, after Cao Shuji; inside a province the county values (li) of the handbook of 1461, 大明一統志','https://doi.org/10.1016/j.eeh.2026.101753','CC BY 4.0 / '+PD_),
'qing':('嘉慶重修一統志 (handbook of the Qing empire, state of 1820), people by prefecture','https://zh.wikisource.org/wiki/嘉慶重修一統志_(四部叢刊本)',PD_)}
# (country, count, year or None) -> source, what is counted, kind
K={('Austria','Lower Austria',None):('wikiat','people, estimated by historians','estimate'),('Austria','lands 1816',None):('hassel','people','count'),('Balkans','sancaks',None):('barkan','taxed households','tax list'),('Balkans','part 1495',None):('engel','people, worked out from taxed households','tax list'),('Balkans','part 1720',None):('kovacs','people, raised for those left out','estimate'),('Balkans','part 1800',None):('habsburg1805','people, counts of 1785 to 1817 moved to 1800, old lands divided by their districts of 1857','count'),
('Belgium','departments 1802',None):('peuchet','people','count'),('Belgium','map of 1470',None):('map1470','people, worked out from hearth lists','tax list'),('Czechoslovakia','districts 1800',None):('bohemia','people, moved to 1800','count'),('Czechoslovakia','part 1495',None):('engel','people, worked out from taxed households','tax list'),('Czechoslovakia','salt 1702',None):('salt','people, raised for children under ten','count'),
('Denmark','census of 1801',None):('dst','people','count'),('Denmark','country people by part',None):('falbe','people outside the capital','count'),('England','Domesday 1086',None):('domesday','heads of household named in the book','tax list'),('England','poll tax 1377',None):('polltax','taxed people over 14','tax list'),('England','Rickman',None):('rickman','people, estimated from church registers','estimate'),('England','Rickman',1801):('rickman','people','count'),
('Finland','old provinces',None):('canzler','people','count'),('Finland','provinces',None):('finyear','people, shared out over regions of today','count'),('Finland','provinces and landscapes',None):('ruehs','people','count'),('France','1328',None):('lot','hearths','tax list'),('France','1700',None):('vauban','people','count'),('France','1801',None):('insee','people','count'),
('Germany','states',None):('bund','people','count'),('Germany','part 1283',None):('territories','people, estimated','estimate'),('Germany','part 1353',None):('territories','people, estimated','estimate'),('Hungary','counties 1495',None):('engel','people, worked out from taxed households, shared out over counties of today','tax list'),('Hungary','counties 1805',None):('schwartner','people, shared out over counties of today','count'),('Hungary','part 1720',None):('kovacs','people, raised for those left out','estimate'),
('Ireland','counties',None):('irecensus','people','count'),('Ireland','houses',None):('dobbs','houses','tax list'),('Ireland','houses',1732):('dobbs','families','tax list'),('Ireland','houses',1790):('beaufort','houses','tax list'),('Italy','provinces 1800',None):('hassel','people, counted between 1780 and 1817, moved to 1800 with 0.3 % a year','count'),('Italy','provinces of Naples 1561',None):('mazzella','hearths','tax list'),
('Japan','kuni',None):('japan','common people registered','count'),('Korea','provinces',None):('korea','registered people','count'),('Korea','provinces',1432):('korea1432','registered people','count'),('Netherlands','census',None):('wur','people','count'),('Netherlands','map of 1470',None):('map1470','people, worked out from hearth lists','tax list'),('Norway','counties',None):('aschehoug','people','count'),
('Poland','Prussian provinces',None):('prussia','people','count'),('Poland','voivodeships',None):('gus','people, estimated by historians','estimate'),('Portugal','hearths 1700',None):('rodrigues','hearths','tax list'),('Portugal','provinces',None):('rodrigues','hearths','tax list'),('Portugal','provinces',1801):('rodrigues','people','count'),
('Romania','Moldavia 1772',None):('moldavia','households','tax list'),('Romania','districts',None):('neigebaur','people, worked out from families, shared out over regions of today','tax list'),('Romania','part 1495',None):('engel','people, worked out from taxed households','tax list'),('Romania','part 1720',None):('kovacs','people, raised for those left out','estimate'),('Romania','part 1800',None):('habsburg1805','people, counts of 1785 to 1817 moved to 1800, old lands divided by their districts of 1857','count'),
('Russia','governorates',None):('zyablovsky1807','people, old provinces divided by their districts of 1858','count'),('Russia','part 1495',None):('engel','people, worked out from taxed households','tax list'),('Russia','part 1805',None):('schwartner','people','count'),('Russia','regions',None):('bruk','people','count'),('Scotland','counties',None):('sinclair1798','people','count'),('Scotland','counties',1801):('parishes1831','people','count'),
('Spain','around 1510',None):('ladero','people, worked out from hearths','tax list'),('Spain','provinces 1594',None):('gonzalez','taxed households','tax list'),('Spain','provinces 1787',None):('gonzalez','people','count'),('Spain','regions',None):('spain1787','people','count'),('Sweden','census',None):('scb','people','count'),('Sweden','single counties',None):('scb','people','count'),('Switzerland','cantons 1822',None):('hassel','people, counts of 1808 to 1821 moved to 1822','count')}
for y in (725,800,900,1150,1600): K['Japan','kuni',y]=('kito','people, estimated by historians','estimate')
for y in (1000,1340,1650,1790): K['Poland',f'lands {y}',None]=('gus','people, density times area','estimate')
for y in (1480,1560,1620,1655,1700,1750): K['Germany',f'territories {y}',None]=('territories','people, from series of single territories','estimate')
sat=O; pd.DataFrame([(k,*v) for k,v in S.items()],columns='source_id source link licence'.split()).to_csv(O/'sources.csv',index=False)
# ------------------------------------------------ counts and places
CO,PA=X.CO,X.PA; CO=CO[(CO.country!='China')]; PA=PA[PA.country!='China']; un=lambda u: nm.get(rid(u),u) if re.match('[A-Z]{3}:',u) else u; cr,pr=[],[]
used=set()
for r in CO.itertuples(index=False):
    k=K.get((r.country,r.scheme,int(r.year))) or K[r.country,r.scheme,None]
    if r.scheme=='governorates' and r.unit in("UKR:L'viv","UKR:Ternopil'","UKR:Ivano-Frankivs'k",'UKR:Chernivtsi') or r.scheme=='Prussian provinces' and r.unit in('Subcarpathian','Lesser Poland'): k=('becher1841','people, old districts of 1837 divided by those of 1857','count')
    if r.scheme=='Prussian provinces' and r.unit[:7]=='Silesia': k=('hassel1819','people, the province divided by its districts of about 1816 and 1849','count')
    if r.scheme=='governorates' and r.unit in('RUS:Kaliningrad','LTU:Klaipedos'): k=('hassel1819','people, old districts divided among the regions of today','count')
    if r.unit[:4]=='WAL:' and r.year==1801: k=('wales','people, shared out over regions of today','count')
    used.add(k[0]); cr.append((INV[r.country],r.scheme,int(r.year),un(r.unit),round(float(r.value),1),k[1],k[2] if r.unit!='rest' else 'rest of the country total',k[0]))
ids=set(RG.region_id)
for r in PA.itertuples(index=False):
    if rid(r.base) in ids: pr.append((INV[r.country],r.scheme,un(r.unit),rid(r.base),round(float(r.weight),4)))
# China: raw counts by old unit, and the main old unit of every prefecture of 1820
cn=pd.read_csv(SRC+'china_open.csv'); W=X.PA[X.PA.country=='China']; V=X.CO[X.CO.country=='China']; per={'1207':6.36,'1290':4.46,'1223':5.4}
own={(int(y),int(i)):v for y,i,v in cn[['year','id','counted_in_book']].values}
# 宋史 dates part of its numbers to the years 1078 to 1085 and the rest to 1102: the true year of every one, from our own reading of the book
song=pd.read_csv(CHINA+'counts.csv').query("book=='宋史 地理志'"); silent=set(song[song.note.fillna('').str.contains('gives no year')].households); song=song.groupby('households').year; assert (song.nunique()[cn[cn.year==1102].counted_in_book]==1).all(); since={int(i):int(song.first()[v]) for y,i,v in cn[['year','id','counted_in_book']].values if y==1102}; m93=pd.read_csv(CHINA+'china_map_1393.csv').set_index('id'); gap=pd.read_csv(CHINA+'china_doubt.csv').dropna(subset=['doubt']).set_index('region').why
# 元史 gives a later tax list where the register of 1290 is missing. The true year of every unit of 1290; the parts of a joined unit must be of one year
yuan=pd.read_csv(CHINA+'counts.csv').query("book=='元史 地理志'").groupby('unit').year.agg(set); later={u:min(set().union(*(yuan[w] for w in u.split(' ')))) for u in V[V.scheme=='1290'].unit}; assert all(len(set().union(*(yuan[w] for w in u.split(' '))))==1 for u in later) and set(later.values())=={1290,1330}
for sc,sid,what,kind in (('1102','songshi','households','tax list'),('1207','jinshi','households','tax list'),('1223','wenxian','households','tax list'),('1290','yuanshi','households','tax list'),('1393','ming','households, provinces divided by the county values of 1461','tax list'),('1820','qing','people of all ages with the garrisons','count')):
    v=V[V.scheme==sc]
    for u,x in zip(v.unit,v.value):
        i=u.split(' ')[0]; n=own[int(sc),int(i)] if sc in('1102','1820') else x/per[sc] if sc in per else m93.counted[int(i)]
        if n!=n: continue
        if sc=='1102' and (since[int(i)]==1080 or n in silent): y_=since[int(i)]; cr.append(('China',sc,y_,u.split(' ',1)[1]+f' ({i})',round(float(n),1),'households, dated by the book to 1078 to 1085' if n not in silent else 'households; the book gives no year, the same number stands in 元豐九域志 of 1080' if y_==1080 else 'households; the book gives no year',kind,'songshi1080' if y_==1080 else sid)); used|={'songshi1080',sid}; continue
        if sc=='1290' and later[u]!=1290: cr.append(('China',sc,later[u],u,round(float(n),1),'households of a tax list; the book says that the register of 1290 is missing here',kind,f'yuanshi{later[u]}')); used.add(f'yuanshi{later[u]}'); continue
        cr.append(('China',sc,int(sc),u if sc in per else u.split(' ',1)[1]+f' ({i})',round(float(n),1),what+('; uncertain, '+gap[int(i)] if sc=='1393' and int(i) in gap.index else ''),kind,sid)); used.add(sid)
    w=W[(W.scheme==sc)].sort_values('weight',ascending=False).drop_duplicates('base'); w=w[w.weight>=.25]
    pr+=[('China',sc,u if sc in per else u.split(' ',1)[1]+f' ({u.split(" ")[0]})',rid(b),None) for u,b in zip(w.unit,w.base)]
CT=pd.DataFrame(cr,columns='country count year unit number counted kind source_id'.split()); PL=pd.DataFrame(pr,columns='country count unit region_id part'.split()).drop_duplicates(); 
CT=CT.groupby(['country','count','year','unit'],as_index=False,sort=False).agg({'number':'first','counted':'first','kind':'first','source_id':'first'}) if CT.duplicated(['country','count','year','unit']).any() else CT
print('double units',CT.duplicated(['country','count','year','unit']).sum(),'sources not used',set(S)-used-{'hyde'}); CT.to_csv(O/'counts.csv',index=False); PL.to_csv(O/'places.csv',index=False)
Kc=X.Country('China',sorted(b for b in sz[sz.country=='China'].region)); cs=[]
for (y,sc,u,v,WW) in Kc.anch:
    cov=np.clip(WW.sum(0),0,1); solo=(WW*(WW@np.ones(len(Kc.b)))[:,None]).max(0); no=[int(b[4:]) for b in Kc.b]
    if y==1393: cov=np.where(m93.source.reindex(no)=='estimated',0,cov)   # without a count of its own in that year
    yr=[since[int(u[j].split(' ')[0])] for j in WW.argmax(0)] if y==1102 else [later.get(u[j].split(' ',1)[1],y) if u[j].startswith('1290 ') else y for j in WW.argmax(0)] if y==1290 else [y]*len(no); dt=m93.doubt.reindex(no).fillna(0).values if y==1393 else np.zeros(len(no))
    cs+=[(y,rid(b),float(f'{s:.6g}'),round(float(c),3),round(float(o),2),a,round(float(d),3)) for b,s,c,o,a,d in zip(Kc.b,Kc.P[y],cov,solo,yr,dt)]
pd.DataFrame(cs,columns='year region_id share covered regions_in_unit count_year doubt'.split()).to_csv(O/'china_shares.csv',index=False)
rf=X.RF; held=eval([l for l in open(B+'log_ranges.txt') if l.startswith('{')][0]); json.dump({'held_percent':{INV[k]:int(v) for k,v in held.items()},**{k:dict(time=float(np.exp(p[0])),count=float(np.exp(p[1])),size=float(p[2]),widen=float(w)) for k,p,w in (('other',rf['other'],rf['widen']),('China',rf['china'],1.))}},open(O/'range.json','w'),indent=1)
# ------------------------------------------------ country totals, cells, towns
T=X.T[X.T.group.isin(sz.country)][['group','year','people','low','high']].rename(columns={'group':'country'}); hh=X.R.groupby(['country','year']).hyde.sum(); T['hyde_people']=[hh[a,b] for a,b in T[['country','year']].values]
sig=lambda v,n: float(f'{v:.{n}g}'); 
for c in ('people','low','high','hyde_people'): T[c]=[int(sig(v,5)) for v in T[c]]
T.sort_values(['country','year']).to_csv(O/'countries.csv',index=False)
c=C[~C.base.str[:3].isin(['CNP','CNO'])][['row','col','base']].sort_values(['row','col']); br=(c.row.diff()!=0)|(c.col.diff()!=1)|(c.base!=c.base.shift()); q=c.groupby(br.cumsum()).agg(row=('row','first'),first_col=('col','first'),last_col=('col','last'),region_id=('base','first')); q['region_id']=q.region_id.map(rid); q.to_csv(O/'cells.csv.gz',index=False,compression=dict(method='gzip',mtime=0)); print(len(c),'cells in',len(q),'runs')
import geonamescache; from scipy.spatial import cKDTree
g=pd.DataFrame(geonamescache.GeonamesCache(min_city_population=15000).get_cities().values()); g=g[(g.population>=20000)&g.countrycode.isin(set(C.iso.map({'ENG':'GB'}))|set('AT AL BA BE BG BY CH CZ DE DK EE ES FI FR GB GR HR HU IE IS IT JP KP KR LT LU LV MD ME MK MT NL NO PL PT RO RS RU SE SI SK TR UA XK'.split()))]
cc=C[~C.base.str[:3].isin(['CNP','CNO'])]; d,i=cKDTree(cc[['lat','lon']].values).query(g[['latitude','longitude']].values); g=g.assign(region_id=[rid(b) for b in cc.base.values[i]])[d<.25]
def alt(r):
    out=[]
    for a in r.alternatenames:
        if re.fullmatch(r"[A-Za-zÀ-ž' .-]{3,30}",a) and a.lower()!=r['name'].lower() and not re.search(r"['ʼ]",a) and a not in out: out.append(a)
    return ';'.join(out[:14])
g['other_names']=[alt(r) for _,r in g.iterrows()]; g[['name','other_names','latitude','longitude','population','region_id']].rename(columns={'name':'town','latitude':'lat','longitude':'lon','population':'people_today'}).round(3).sort_values('people_today',ascending=False).to_csv(O/'towns.csv',index=False); print(len(g),'towns')
# ------------------------------------------------ estimates, worked out by the public code from these tables
for f in ('disasters.csv','tests.csv'):   # not made here: written by hand, and worked out with the public code
    if not (O/f).exists(): (O/f).write_bytes(Path(REPO+'open_map/'+f).read_bytes())
X.R.assign(region_id=X.R.region.map(rid))[['region_id','year','people']].to_csv(O/'estimates.csv',index=False)   # the public code wants a first version, for the years between the centuries; replaced below
sys.path.insert(0,REPO); from hidden_census import openmap as OM; OM.DATA=O; OM.table.cache_clear(); OM._ground.cache_clear(); OM._country.cache_clear(); OM._range.cache_clear()
R=OM.rebuild(); o=X.R.assign(region_id=X.R.region.map(rid)).merge(R,on=['region_id','year'],suffixes=('_a','')); print('public code against the build: largest difference in %',{c:round(100*float((np.abs(o[c]-o[c+'_a'])/o[c+'_a']).max()),3) for c in('people','low','high')},'same evidence',round(100*(o.evidence==o.evidence_a).mean(),2))
hy=pd.read_csv(O/'hyde.csv').set_index('region_id'); R['hyde_people']=[hy.loc[a,str(b)] for a,b in zip(R.region_id,R.year)]; r3=lambda v:int(round(v,-max(0,int(np.floor(np.log10(max(v,1))))-2)))
for c in('people','low','high','hyde_people'): R[c]=[r3(v) for v in R[c]]
R['region']=R.region_id.map(nm); R['years_to_closest_count']=(R.closest_count-R.year).abs(); R[['closest_count','years_to_closest_count']]=R[['closest_count','years_to_closest_count']].astype('Int64')
R[['region_id','region','country','year','people','low','high','hyde_people','evidence','closest_count','years_to_closest_count']].sort_values(['country','region_id','year']).to_csv(O/'estimates.csv',index=False); print(len(R),'numbers,',R.region_id.nunique(),'regions,',R.country.nunique(),'countries;',len(CT),'counts;',{f.name:f.stat().st_size//1024 for f in O.iterdir()})
# ------------------------------------------------ the counts read for this version, as printed
pc=[]; P_=lambda c,y,u,e,w,s_: pc.append((c,y,u,str(e).replace('+',' + '),round(float(eval(str(e))),1),w,s_)); X_=lambda t:[x.split(' | ') for x in t.split('\n')]
for y,t,w,s_ in ((1086,DO.EN1086,'heads of household named in the book','domesday'),(1377,DO.EN1377,'taxed people over 14: county + towns','polltax')): [P_('England',y,*l.rsplit(' ',1),w,s_) for l in t.split('\n')]
for l in DO.HU1495.split('\n'):
    u,a,b=l.rsplit(' ',2); w='smokes that paid half a florin' if u=='Slavonia' else 'households that owed one florin'
    if float(a): P_('Kingdom of Hungary',1494,u,a,w,'engel')
    if u=='Pozsony': P_('Kingdom of Hungary',1494,'Pozsony and Moson','4661',w,'engel')
    P_('Kingdom of Hungary',1495,u,b,w,'engel')
for a,b,_ in X_(DO.NL1795): [P_('Netherlands',y,a,v,'people','wur') for y,v in ((1795,b),(1830,DO.NL1830[a]),(1849,DO.NL1849[a]))]
for u,v in DO.SE.items(): [P_('Sweden',y,u,x,'people','scb') for y,x in zip(DO.SE_YEARS,v)]
[P_('Denmark',1801,a,b,'people, by Amt','dst') for a,b in {'Copenhagen':100975,'København':46894,'Frederiksborg':48339,'Holbæk':48171,'Sorø':43521,'Præstø':54629,'Bornholm':19507,'Maribo':52896,'Svendborg':62776,'Odense':66169,'Vejle':44506,'Aarhus':53318,'Randers':49858,'Aalborg':45627,'Hjørring':45327,'Thisted':30032,'Viborg':41564,'Ringkøbing':40346,'Ribe':34546}.items()]
[P_('Ireland',1790,a,b,'houses','beaufort') for a,b in DO.IE.items()]; [P_('Italy',int(y),a,b,'people','hassel') for a,y,b,_ in X_(DO.IT1800)]
[P_('Austria',1808 if a in('Tirol','Vorarlberg') else 1817 if a=='Kärnten' else 1816,a,b,'people','hassel') for a,b,_ in X_(DO.AT1816)]; [P_('Switzerland',1822,a,b,'people','hassel') for a,b,_ in X_(DO.CH1822)]
pd.DataFrame(pc,columns='country year unit as_printed number counted source_id'.split()).to_csv(O/'printed_counts.csv',index=False); print(len(pc),'printed counts')
# ------------------------------------------------ description of the tables for machines
F=dict(estimates=('People by region and century: the map itself',dict(region_id='key of the region, see regions.csv',region='name of the region today; in China the prefecture of 1820',country='group of countries whose total was divided',year='1000, 1100 ... 1800',people='best estimate, three digits',low='low end of the range that should hold the true number in 8 of 10 cases',high='high end of that range',hyde_people='people of HYDE inside the same region',evidence='count within 60 years | between counts | before the first count | no old count',closest_count='year of the closest count that covers more than half of the region',years_to_closest_count='distance in years')),
regions=('The 1,282 regions',dict(region_id='key',region='name',other_names='other names, divided by semicolons',country='group of countries',state_today='state or part of a state today',larger_region='only Italy, France and Spain: region or autonomous community of today, such as Tuscany',province_1820='only China: province in 1820',lat='centre of the inhabited land; empty for China',lon='centre of the inhabited land; empty for China',land_km2='inhabited land, km2')),
countries=('People by country and century, the totals that are divided among the regions',dict(country='group of countries',year='year',people='best estimate',low='low end',high='high end',hyde_people='HYDE')),
counts=('Every old count behind the map',dict(country='group of countries',count='name of the count',year='year',unit='old unit (county, province ...); rest = the rest of the country total',number='number as used by the map',counted='what was counted',kind='count | tax list | estimate (by a historian) | rest of the country total',source_id='see sources.csv')),
places=('Which regions of today lie in an old unit',dict(country='group of countries',count='name of the count',unit='old unit',region_id='region',part='part of the region that lay in the unit, 0 to 1; empty for China, where only the main old unit is named')),
china_shares=('China: share of every prefecture in every counted year, worked out from the counts',dict(year='year of the count',region_id='region',share='share of the people of China',covered='part of the region that the count covers',regions_in_unit='how many regions share one old unit',count_year='true year of the number behind this region: 45 numbers in the count of 1102 are of about 1080, one in the count of 1290 is of about 1330',doubt='how much wider the range gets because no old book settles the number (logarithm of the factor; 0 = settled, or outside the map of 1393 if covered is 0 too)')),
hyde=('HYDE added up by region, the background of the rule',{'region_id':'region',**{str(y):f'people in {y}' for y in YY}}),
sources=('Sources, with links and licences',dict(source_id='key',source='book, table or website',link='link',licence='licence')),
tests=('Counts that were hidden and worked out from the others: percent of the people in the wrong old unit',dict(country='group of countries',hidden_year='count that was hidden',also_hidden='counts of about the same time that were hidden too',units='old units',years_to_closest_count='distance to the closest count left',our_rule='percent wrong, our rule',straight_line='percent wrong, straight line between the two counts next to it',closest_count_copied='percent wrong, closest count copied',background_only='percent wrong, no count used',HYDE='percent wrong, HYDE',can_be_repeated='can you repeat it with the files here')),
printed_counts=('Counts read for this version from old books, as printed',dict(country='country',year='year',unit='old unit',as_printed='the printed number or numbers',number='their sum',counted='what was counted',source_id='see sources.csv')),
towns=('Towns of today and the region they lie in, to find a region by name (GeoNames, CC BY 4.0)',dict(town='name',other_names='other names',lat='latitude',lon='longitude',people_today='people today',region_id='region')),
cells=('Map cells of 5 minutes: runs of cells in a row that belong to one region. Without China',dict(row='row, counted from 90 degrees north',first_col='first column, counted from 180 degrees west',last_col='last column',region_id='region')))
ty=lambda n,c: 'integer' if c in('year','people','low','high','hyde_people','closest_count','years_to_closest_count','count_year','row','first_col','last_col','units','hidden_year','people_today') else 'number' if c in('lat','lon','land_km2','number','part','share','covered','regions_in_unit','doubt','our_rule','straight_line','closest_count_copied','background_only','HYDE') or (n=='hyde' and c!='region_id') else 'string'
res=[dict(name=n,path=n+('.csv.gz' if n=='cells' else '.csv'),title=t,format='csv',encoding='utf-8',schema=dict(fields=[dict(name=c,type=ty(n,c),description=d) for c,d in f.items()],**({'primaryKey':['region_id','year']} if n=='estimates' else {'primaryKey':'region_id'} if n in('regions','hyde') else {}))) for n,(t,f) in F.items()]
json.dump(dict(name='hidden-census-open-map',title='People by region of Europe and East Asia, 1000 to 1800',description='Worked out only from counts that may be passed on. Every number has a range, the counts behind it and their sources. Read README.md for the limits.',homepage='https://github.com/jaksy9/hidden-census',version='1.0.0',licenses=[dict(name='CC-BY-SA-4.0',path='https://creativecommons.org/licenses/by-sa/4.0/')],sources=[dict(title='HYDE 3.5',path=S['hyde'][1]),dict(title='all old counts: sources.csv',path='sources.csv')],resources=res),open(O/'datapackage.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
for n,(t,f) in F.items():
    q=pd.read_csv(O/(n+('.csv.gz' if n=='cells' else '.csv')),nrows=3); assert list(q.columns)==list(f),(n,list(q.columns),list(f))
