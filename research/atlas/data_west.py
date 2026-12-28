"""Old regional counts, written as   unit | number | places of today that make it up (share of the place that belongs to it, 1 if not given)"""
DEP="01 Ain,02 Aisne,03 Allier,04 Alpes-de-Haute-Provence,05 Hautes-Alpes,06 Alpes-Maritimes,07 Ardèche,08 Ardennes,09 Ariège,10 Aube,11 Aude,12 Aveyron,13 Bouches-du-Rhône,14 Calvados,15 Cantal,16 Charente,17 Charente-Maritime,18 Cher,19 Corrèze,2A Corse-du-Sud,2B Haute-Corse,21 Côte-d'Or,22 Côtes-d'Armor,23 Creuse,24 Dordogne,25 Doubs,26 Drôme,27 Eure,28 Eure-et-Loir,29 Finistère,30 Gard,31 Haute-Garonne,32 Gers,33 Gironde,34 Hérault,35 Ille-et-Vilaine,36 Indre,37 Indre-et-Loire,38 Isère,39 Jura,40 Landes,41 Loir-et-Cher,42 Loire,43 Haute-Loire,44 Loire-Atlantique,45 Loiret,46 Lot,47 Lot-et-Garonne,48 Lozère,49 Maine-et-Loire,50 Manche,51 Marne,52 Haute-Marne,53 Mayenne,54 Meurthe-et-Moselle,55 Meuse,56 Morbihan,57 Moselle,58 Nièvre,59 Nord,60 Oise,61 Orne,62 Pas-de-Calais,63 Puy-de-Dôme,64 Pyrénées-Atlantiques,65 Hautes-Pyrénées,66 Pyrénées-Orientales,67 Bas-Rhin,68 Haute-Rhin,69 Rhône,70 Haute-Saône,71 Saône-et-Loire,72 Sarthe,73 Savoie,74 Haute-Savoie,75 Paris,76 Seine-Maritime,77 Seien-et-Marne,78 Yvelines,79 Deux-Sèvres,80 Somme,81 Tarn,82 Tarn-et-Garonne,83 Var,84 Vaucluse,85 Vendée,86 Vienne,87 Haute-Vienne,88 Vosges,89 Yonne,90 Territoire de Belfort,91 Essonne,92 Hauts-de-Seine,93 Seine-Saint-Denis,94 Val-de-Marne,95 Val-d'Oise"
DEP=dict(x.split(' ',1) for x in DEP.split(','))
FR1328="""Normandy, Rouen and the Vexin | 307379 | 76 27 14 50 61:.5 95:.4 60:.2 78:.15
Paris | 116986 | 75 92 93 94 91:.9 78:.7 95:.45 77:.1
Senlis and Valois | 74998 | 60:.75 02:.12 95:.15
Meaux | 35479 | 77:.55
Amiens | 115716 | 80:.65 62:.7
Vermandois | 130662 | 02:.75 51:.35 08:.6 80:.35
Vitry | 55996 | 51:.5 08:.1 02:.08
Troyes and Chaumont | 83548 | 10:.95 52:.95 88:.2 55:.3 21:.1 51:.05
Sens | 153310 | 89:.8 45:.9 77:.35 58:.3 91:.1
Bourges | 119835 | 18 36:.7 03:.3 58:.4 23:.3 41:.2
Touraine | 74177 | 37 41:.6 36:.2 49:.1 86:.1
Anjou and Maine | 136141 | 49:.9 72 53 61:.2 41:.1 28:.1
Poitou, Saintonge and Limousin | 214333 | 86:.9 79 85 17 16:.5 87:.9 19:.1 23:.1
Auvergne | 118003 | 63 15 43:.5 03:.3
Macon and Lyon | 111912 | 71:.5 69 42 43:.2
Rouergue | 52823 | 12
Perigord and Quercy | 130672 | 24 46 82:.5 19:.4
Agenais, Gascony and Bigorre | 102696 | 47 32:.9 65 40:.2 82:.15
Toulouse | 153590 | 31 09:.5 81:.6 82:.35 32:.1 11:.15
Carcassonne | 84271 | 11:.85 34:.4 81:.4 09:.2 66:.15
Beaucaire and Nimes | 102268 | 30 07 48 34:.6 43:.3"""
FR1700="""Paris (city) | 720000 | 75
Paris (generality) | 856938 | 92 93 94 91:.85 78:.9 95:.9 77:.95 60:.45 89:.4 10:.1 28:.15 58:.05
Orleans | 607165 | 45 41:.85 28:.75 18:.05 58:.15
Tours | 1069616 | 37 49:.95 72 53 86:.1 36:.05
Brittany | 1655000 | 22 29 35 56 44
Normandy | 1540000 | 14 50 27 76 61:.85
Picardy | 519500 | 80 62:.2 02:.35
Artois | 211869 | 62:.8
Flanders and Hainaut | 582241 | 59
Three Bishoprics | 156599 | 57:.4 55:.3 54:.1
Champagne | 693244 | 51 10:.9 52:.95 08 55:.15 02:.05
Soissons | 611004 | 02:.6 60:.45
Burgundy with Bresse | 1266359 | 21 71 89:.5 01
Lyonnais | 363000 | 69 42
Franche-Comte | 340720 | 25 39 70 90:.3
Alsace | 245000 | 67 68 90:.7
Dauphine | 543585 | 38 26 05
Provence | 639895 | 13 83 04 06:.4 84:.2
Languedoc | 1441000 | 31:.7 81 11 34 30 07 48 43:.7 82:.1
Roussillon | 80369 | 66
Auvergne | 557068 | 63 15 43:.3
Bordeaux | 1482304 | 33 24 47 40 65 64:.35
Bearn | 241094 | 64:.65
Montauban | 788600 | 46 12 82:.9 32 09 31:.3
Limoges | 585000 | 87:.9 19 16:.7 23:.2
La Rochelle | 360000 | 17 16:.3
Poitiers | 612621 | 86:.9 79 85
Moulins | 324332 | 03 58:.75 23:.7"""
ES1528="""Galicia | 60349 | La Coruña,Lugo,Orense,Pontevedra
Leon and Zamora | 56590 | León,Zamora
Burgos and Soria | 75894 | Burgos,Soria,La Rioja,Cantabria
Palencia | 29100 | Palencia
Valladolid | 20946 | Valladolid
Segovia | 31532 | Segovia
Avila | 28474 | Ávila
Salamanca | 51769 | Salamanca
Extremadura | 71285 | Cáceres,Badajoz
New Castile | 137031 | Toledo,Madrid,Guadalajara,Cuenca,Ciudad Real,Albacete:.5
Murcia | 17878 | Murcia,Albacete:.5
Jaen | 32540 | Jaén
Cordoba | 31757 | Córdoba
Seville | 73513 | Sevilla,Huelva,Cádiz"""
ESREG={'Andalusia':'Sevilla,Huelva,Cádiz,Córdoba,Jaén,Granada,Málaga,Almería','Aragon':'Huesca,Zaragoza,Teruel','Asturias':'Asturias','Balearic Islands':'Baleares','Basque Country & Navarre':'Álava,Bizkaia,Gipuzkoa,Navarra','Catalonia':'Barcelona,Gerona,Lérida,Tarragona','Extremadura':'Cáceres,Badajoz','Galicia':'La Coruña,Lugo,Orense,Pontevedra','Murcia':'Murcia,Albacete:.5','New Castile':'Toledo,Madrid,Guadalajara,Cuenca,Ciudad Real,Albacete:.5','Old Castile & Leon':'León,Zamora,Burgos,Soria,La Rioja,Cantabria,Palencia,Valladolid,Segovia,Ávila,Salamanca','Valencia':'Valencia,Castellón,Alicante'}
PTU={'Entre Douro e Minho':'Viana do Castelo,Braga,Porto','Tras-os-Montes':'Vila Real,Bragança','Beira':'Aveiro,Viseu,Guarda,Coimbra:.8,Castelo Branco','Estremadura':'Leiria,Lisboa,Santarém,Setúbal,Coimbra:.2','Alentejo':'Portalegre,Évora,Beja','Algarve':'Faro'}
# 1527: hearths by province, Historia da Populacao Portuguesa (CEPESE, Porto 2008), p. 177
PT={1527:[55016,35629,67696,65515,48934,9918],1801:[314166+352001,129763+136089,446294+487090,336646+335534,137035+133739,None]}
AT={'Niederösterreich,Wien':[500,580,630,922,1028.2],'Oberösterreich':[335,380,450,526,626],}
ITREG={'Abruzzo & Molise':"L'Aquila,Teramo,Pescara,Chieti,Campobasso,Isernia",'Apulia':'Foggia,Barletta-Andria Trani,Bari,Brindisi,Taranto,Lecce','Basilicata':'Potenza,Matera','Calabria':'Cosenza,Crotene,Catanzaro,Vibo Valentia,Reggio Calabria','Campania':'Caserta,Benevento,Napoli,Avellino,Salerno','Emilia':'Piacenza,Parma,Reggio Emilia,Modena,Bologna,Ferrara,Ravenna,Forlì-Cesena,Rimini','Lazio':'Roma,Viterbo,Rieti,Latina,Frosinone','Liguria':'Imperia,Savona,Genova,La Spezia','Lombardy':'Varese,Como,Lecco,Sondrio,Milano,Monza e Brianza,Bergamo,Brescia,Pavia,Lodi,Cremona,Mantova','Marche':'Pesaro e Urbino,Ancona,Macerata,Fermo,Ascoli Piceno','Piedmont':'Turin,Aoste,Vercelli,Novara,Cuneo,Asti,Alessandria,Biella,Verbano-Cusio-Ossola','Sardinia':'Sassari,Nuoro,Cagliari,Oristrano,Olbia-Tempio,Ogliastra,Medio Campidano,Carbonia-Iglesias','Sicily':'Trapani,Palermo,Messina,Agrigento,Caltanissetta,Enna,Catania,Ragusa,Siracusa','Tuscany':'Massa-Carrara,Lucca,Pistoia,Firenze,Livorno,Pisa,Arezzo,Siena,Grosseto,Prato','Umbria':'Perugia,Terni','Veneto & Friuli':'Verona,Vicenza,Belluno,Treviso,Venezia,Padova,Rovigo,Pordenone,Udine'}
NLU={'Drenthe':'Drenthe','Friesland':'Friesland','Gelderland':'Gelderland','Groningen':'Groningen','Holland':'Noord-Holland,Zuid-Holland','Limburg':'Limburg','North-Brabant':'Noord-Brabant','Overijssel':'Overijssel,Flevoland','Utrecht':'Utrecht','Zeeland':'Zeeland'}
