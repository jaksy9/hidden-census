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
PL_C="""Silesia | 1942063 | Lower Silesian,Opole,Silesian:.35,Lubusz:.1
Posen | 820000 | Greater Poland:.75,Kuyavian-Pomeranian:.3,Lubusz:.1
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
