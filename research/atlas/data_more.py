"""Counts found on 27 December 2026, second round.  unit | number(s) | places of today (share if not whole)"""
SCOT="""North-east | Aberdeen,Banff,Kincardine,Moray | Aberdeen,Aberdeenshire,Moray
Angus | Angus | Angus,Dundee
Argyll and Bute | Argyll,Bute | Argyll and Bute,Highland:.05,North Ayshire:.05
Ayr | Ayr | East Ayrshire,North Ayshire:.95,South Ayrshire
Highlands | Caithness,Inverness,Nairn,Ross_and_Cromarty,Sutherland | Highland:.95,Eilean Siar
Orkney | Orkney | Orkney
Shetland | Zetland | Shetland Islands
Perth and Kinross | Perth,Kinross | Perthshire and Kinross,Stirling:.3
Stirling, Clackmannan and Dunbarton | Stirling,Clackmannan,Dunbarton | Stirling:.7,Falkirk,Clackmannanshire,West Dunbartonshire,East Dunbartonshire
Fife | Fife | Fife
Lanark | Lanark | Glasgow,North Lanarkshire,South Lanarkshire
Renfrew | Renfrew | Renfrewshire,East Renfrewshire,Inverclyde
East Lothian | East_Lothian | East Lothian
Midlothian | Midlothian | Edinburgh,Midlothian
West Lothian | West_Lothian | West Lothian
Borders | Berwick,Peebles,Roxburgh,Selkirk | Scottish Borders
Dumfries and Galloway | Dumfries,Kirkcudbright,Wigtown | Dumfries and Galloway"""
# Poland: about 1578 and 1662 by old voivodeship, thousands (Vielrose, printed in Historia Polski w liczbach, table 9)
PL_A="""Poznan and Kalisz | 591.5 475.3 | Greater Poland:.95,Lubusz:.1,Kuyavian-Pomeranian:.1
Sieradz and Leczyca | 363.8 265.0 | Łódź:.8,Greater Poland:.05,Silesian:.05
Kuyavia and Dobrzyn | 219.9 86.9 | Kuyavian-Pomeranian:.45
Krakow | 476.4 497.3 | Lesser Poland:.95,Silesian:.35,Świętokrzyskie:.15,Subcarpathian:.05
Sandomierz | 517.1 437.0 | Świętokrzyskie:.85,Masovian:.15,Subcarpathian:.3,Lesser Poland:.05,Łódź:.08
Lublin | 184.1 122.4 | Lublin:.65
Mazovia | 799.6 365.6 | Masovian:.8,Podlachian:.25,Łódź:.12
Podlasie | 203.6 125.3 | Podlachian:.6,Lublin:.1,Masovian:.05
Royal Prussia | 297.2 0 | Pomeranian:.8,Kuyavian-Pomeranian:.35,Warmian-Masurian:.1"""
# the three central lands: people per km2 (table 5, Gieysztorowa) x their area (57.9, 55.9 and 31.8 thousand km2), for 1000, 1340, 1650, 1790
PL_B="""Greater Poland | 5 10 26 22 | 57.9 | Greater Poland,Lubusz:.1,Kuyavian-Pomeranian:.55,Łódź:.8,Silesian:.05
Lesser Poland | 5 8 29 36 | 55.9 | Lesser Poland,Silesian:.35,Świętokrzyskie,Subcarpathian:.35,Masovian:.15,Łódź:.08,Lublin:.65
Mazovia | 4 8 24 24 | 31.8 | Masovian:.8,Podlachian:.25,Łódź:.12"""
SILESIA=1942063   # the whole Prussian province in 1816, like the numbers of the other provinces below; silesia_1817.py divides it
PL_C="""Posen | 820000 | Greater Poland:.75,Kuyavian-Pomeranian:.3,Lubusz:.1
West Prussia | 571081 | Pomeranian:.7,Kuyavian-Pomeranian:.35,Warmian-Masurian:.15"""
# Germany 1816 (states of the German Confederation, Prussian provinces of 1816 and 1819), thousands; parts beyond today's border taken off roughly
DE="""Holstein, Schleswig and Hamburg | 697 | Schleswig-Holstein
Mecklenburg and Western Pomerania | 490 | Mecklenburg-Vorpommern
Hanover, Oldenburg, Brunswick | 1773 | Niedersachsen
Thuringia and the Province of Saxony | 1880 | Sachsen-Anhalt,Thüringen
Brandenburg | 980 | Brandenburg
Kingdom of Saxony | 1193 | Sachsen
Hesse and Nassau | 1489 | Hessen,Rheinland-Pfalz:.13
Bavaria with the Palatinate | 3560 | Bayern,Rheinland-Pfalz:.36,Saarland:.1
Baden and Württemberg | 2416 | Baden-Württemberg
Westphalia and Lippe | 1137 | Nordrhein-Westfalen:.5
Rhine Province | 1973 | Nordrhein-Westfalen:.5,Rheinland-Pfalz:.51,Saarland:.9
Rhineland-Palatinate in today's borders | 1202 | Rheinland-Pfalz
Saarland in today's borders | 147 | Saarland"""
NO="""Akershus | 315181 | Akershus,Østfold,Hedmark,Oppland,Buskerud,Vestfold,Telemark
Christiansand | 113185 | Aust-Agder,Vest-Agder,Rogaland
Bergen | 130440 | Hordaland,Sogn og Fjordane,Møre og Romsdal:.5
Trondheim | 164812 | Møre og Romsdal:.5,Sør-Trøndelag,Nord-Trøndelag,Nordland,Troms,Finnmark"""
# Spain around 1510: Castile by region (Ruiz Martin for 1528) divided further by the tax households of 1528, the other kingdoms about 1490 (Ladero Quesada), thousands
ES="""Galicia | 327.8 | La Coruña,Lugo,Orense,Pontevedra
Asturias | 101.3 | Asturias
Leon and Zamora | 294 | León,Zamora
Salamanca | 269 | Salamanca
Basque lands and Navarre | 300 | Álava,Bizkaia,Gipuzkoa,Navarra
Burgos and Soria | 533.9 | Burgos,Soria,La Rioja,Cantabria
Palencia | 204.7 | Palencia
Valladolid | 147.4 | Valladolid
Segovia | 221.8 | Segovia
Avila | 200.3 | Ávila
New Castile | 762 | Toledo,Madrid,Guadalajara,Cuenca,Ciudad Real,Albacete:.5
Extremadura | 380.8 | Cáceres,Badajoz
Jaen | 165.3 | Jaén
Cordoba | 161.3 | Córdoba
Seville | 373.4 | Sevilla,Huelva,Cádiz
Granada | 250 | Granada,Málaga,Almería
Murcia | 92.5 | Murcia,Albacete:.5
Aragon | 250 | Huesca,Zaragoza,Teruel
Catalonia | 300 | Barcelona,Gerona,Lérida,Tarragona
Valencia | 255 | Valencia,Castellón,Alicante
Majorca | 50 | Baleares"""
CH={'ZH':'Zürich','LU':'Lucerne','UR':'Uri','SZ':'Schwyz','OW':'Obwalden','NW':'Nidwalden','GL':'Glarus','ZG':'Zug','FR':'Fribourg','SO':'Solothurn','SH':'Schaffhausen','SG':'Sankt Gallen','GR':'Graubünden','AG':'Aargau','TG':'Thurgau','TI':'Ticino','VD':'Vaud','VS':'Valais','NE':'Neuchâtel','GE':'Genève','BE (1)':'Bern','JU':'Jura','BS':'Basel-Stadt','BL':'Basel-Landschaft','AR':'Appenzell Ausserrhoden','AI':'Appenzell Innerrhoden'}
# Norway: Aschehoug 1890, p. 14, country districts by county in 1665 and 1769 (printed parts add up to 410 000 and 658 871); towns of 1769 from the census page (64 747); the 30 000 townspeople of 1665 are shared out like those of 1769 without the mining town Kongsberg
NO_AMT='''Akershus | 22360 47684 7496 | Akershus
Smaalenene | 21300 36712 6405 | Østfold
Hedemarken | 19760 48389 0 | Hedmark
Kristians | 26120 56258 0 | Oppland
Buskerud | 17820 43870 4442+8086 | Buskerud
Jarlsberg and Larvik | 16980 27001 4393 | Vestfold
Bratsberg | 15790 34869 3195 | Telemark
Nedenes | 19610 27998 2471 | Aust-Agder
Lister and Mandal | 26970 30409 3034 | Vest-Agder
Stavanger | 25050 33500 2154 | Rogaland
Søndre Bergenhus | 34780 50532 13735 | Hordaland
Nordre Bergenhus | 33860 44082 0 | Sogn og Fjordane
Romsdal | 36120 47473 1858 | Møre og Romsdal
Søndre Trondhjem | 29680 39648 7478 | Sør-Trøndelag
Nordre Trondhjem | 25050 30872 0 | Nord-Trøndelag
Nordland | 29530 40975 0 | Nordland
Tromsø | 6220 12615 0 | Troms
Finmarken | 3000 5984 0 | Finnmark'''
# Wales: census of 1801 by county, as printed in the census of 1861 (table V); Wales as a whole in 1290, 1600 and 1761 after the estimates for 1292, 1536, 1620 and 1770
WALES01={'Anglesey':(33806,{'Anglesey':1}),'Brecon':(32325,{'Powys':.35}),'Cardigan':(42956,{'Ceredigion':1}),'Carmarthen':(67317,{'Carmarthenshire':1}),'Caernarvon':(41521,{'Gwynedd':.5,'Conwy':.55}),'Denbigh':(60299,{'Denbighshire':.65,'Conwy':.45,'Wrexham':.85}),'Flint':(39469,{'Flintshire':1,'Denbighshire':.25,'Wrexham':.15}),'Glamorgan':(70879,{'Swansea':1,'Neath Port Talbot':1,'Bridgend':1,'Vale of Glamorgan':1,'Cardiff':1,'Rhondda, Cynon, Taff':1,'Merthyr Tydfil':1,'Caerphilly':.5}),'Merioneth':(29506,{'Gwynedd':.5,'Denbighshire':.1}),'Montgomery':(48184,{'Powys':.42}),'Pembroke':(56280,{'Pembrokeshire':1}),'Radnor':(19135,{'Powys':.23}),'Monmouth':(45568,{'Monmouthshire':1,'Newport':1,'Torfaen':1,'Blaenau Gwent':1,'Caerphilly':.5})}
WALES_ALL={1290:300e3,1600:338e3,1761:480e3}
# Finland: population by province in 1850 (Statistical Yearbook of Finland 1972, table 12, thousands)
FI1850={'Uusimaa':(160.3,{'Uusimaa':1,'Kymenlaakso':.3}),'Turku and Pori':(276.3,{'Finland Proper':1,'Satakunta':1,'Pirkanmaa':.45}),'Åland':(15.8,{'ALD':1}),'Häme':(152.5,{'Tavastia Proper':1,'Päijät-Häme':.6,'Pirkanmaa':.55,'Central Finland':.1}),'Viipuri':(273.0,{'South Karelia':1,'Kymenlaakso':.6}),'Mikkeli':(148.0,{'Southern Savonia':1,'Päijät-Häme':.4,'Kymenlaakso':.1}),'Kuopio':(196.2,{'Northern Savonia':1,'North Karelia':1,'Central Finland':.15}),'Vaasa':(257.8,{'Ostrobothnia':1,'Southern Ostrobothnia':1,'Central Ostrobothnia':1,'Central Finland':.75}),'Oulu':(130.0,{'Northern Ostrobothnia':1,'Kainuu':1}),'Lapland':(27.0,{'Lapland':1})}
# Finland by the provinces of the time: 1754 and 1769 (Canzler 1776, table XVII; the column of 1769 adds up to its printed total, that of 1754 is 100 short of it), 1800 (Ruehs 1809, p. 291: area times people per square mile, together 838,039 against the printed 837,152)
# and the south-east that was Russian from 1743 ("Old Finland"): 116,000 in 1755 and 195,000 in 1802; 1769 lies evenly (on the log scale) between them
FI_OLDP={'South Karelia':1,'Kymenlaakso':.6,'Southern Savonia':.25}
FI_54={'Turku and Pori with Aland':((139381,164008),{'ALD':1,'Finland Proper':1,'Satakunta':1,'Pirkanmaa':.75,'Central Finland':.1}),'Uusimaa and Hame':((110141,131113),{'Uusimaa':1,'Tavastia Proper':1,'Päijät-Häme':1,'Pirkanmaa':.25,'Central Finland':.9,'Northern Savonia':.1}),
'Kymmenegard, Savo and Karelia':((111604,138712),{'Northern Savonia':.9,'North Karelia':1,'Southern Savonia':.75,'Kymenlaakso':.4}),'Ostrobothnia':((92780,119870),{'Ostrobothnia':1,'Southern Ostrobothnia':1,'Central Ostrobothnia':1,'Northern Ostrobothnia':1,'Kainuu':1,'Lapland':.5}),'Old Finland':((116000,116000*(195/116)**(14/47)),FI_OLDP)}
FI_00={'Turku and Pori with Aland':(485*399.5,{'ALD':1,'Finland Proper':1,'Satakunta':1,'Pirkanmaa':.45}),'Uusimaa and Hame':(469*380,{'Uusimaa':.65,'Tavastia Proper':1,'Päijät-Häme':.6,'Pirkanmaa':.55,'Central Finland':.1}),'Kymmenegard':(338*335,{'Uusimaa':.35,'Kymenlaakso':.4,'Päijät-Häme':.4,'Southern Savonia':.35}),
'Vaasa':(765*176.5,{'Ostrobothnia':1,'Southern Ostrobothnia':1,'Central Ostrobothnia':1,'Central Finland':.75}),'Savo and Karelia':(939*140,{'Northern Savonia':1,'North Karelia':1,'Southern Savonia':.4,'Central Finland':.15}),'Oulu':(1570*55,{'Northern Ostrobothnia':1,'Kainuu':1,'Lapland':.5}),'Old Finland':(195000,FI_OLDP)}
# 1800 by old landscape, rounded to ten thousands (Ruehs 1809, pp. 371-403; "Schweden" 1807, pp. 103-121; Uusimaa is 100,000 in one book and 110,000 in the other)
FI_LS={'Landscape Ostrobothnia':(212000,{'Ostrobothnia':1,'Southern Ostrobothnia':1,'Central Ostrobothnia':1,'Northern Ostrobothnia':1,'Kainuu':1,'Lapland':.5}),'Landscape Savo':(100000,{'Northern Savonia':.9,'Southern Savonia':.75}),'Landscape Karelia':(60000,{'North Karelia':1}),'Landscape Häme':(120000,{'Tavastia Proper':1,'Päijät-Häme':1,'Pirkanmaa':.25,'Central Finland':.9,'Northern Savonia':.1,'Kymenlaakso':.15}),
'Landscape Uusimaa':(105000,{'Uusimaa':1,'Kymenlaakso':.25}),'Landscape Finland Proper':(130000,{'Finland Proper':1}),'Landscape Satakunta':(90000,{'Satakunta':1,'Pirkanmaa':.75,'Central Finland':.1}),'Landscape Åland':(12000,{'ALD':1}),'Russian Finland':(195000,FI_OLDP)}
# Sweden in 1805 by county: Statistiska centralbyrån, Historisk statistik för Sverige, del 1, 1969, table 5, page 49 (CC BY 4.0). Counties that lie in one region of today are added up. All together 2,412,772, the printed total
SE1805={'Stockholm':72652+99377,'Uppsala':84141,'Södermanland':98761,'Östergötland':162859,'Jönköping':117381,'Kronoberg':89631,'Kalmar':136296,'Gotland':32988,'Blekinge':67200,'Skåne':120547+149892,'Halland':73594,
'Västra Götaland':118429+156271+138410,'Värmland':140100,'Orebro':100428,'Västmanland':84808,'Dalarna':124816,'Gävleborg':84799,'Västernorrland':59684,'Jämtland':31819,'Västerbotten':33872,'Norrbotten':34017}
assert sum(SE1805.values())==2412772
