"""Old counts added on 28 December 2026. Every line: old unit | number | regions of today (region:part).  All from books that are out of copyright, from Wikipedia (CC BY-SA) or single numbers quoted with their source."""
# Crown of Castile in 1591 to 1594, taxed households (vecinos). Tomas Gonzalez, Censo de poblacion de las provincias y partidos de la Corona de Castilla en el siglo XVI, Madrid 1829, p. 387. The 40 printed parts add up to the printed 1 340 320.
# Aragon and Valencia: the same book, p. 388, counts of 1609. Catalonia (1553), Navarre (1553) and the Basque provinces (1558 to 1704) are left out, because their years lie too far away.
ES1594='''Galicia | 32015+13287+34456+7330+25739+12881 | La Coruña,Lugo,Orense,Pontevedra
Asturias | 33031 | Asturias
Leon and Zamora | 48364+15715+15581+20313+10624 | León,Zamora
Salamanca | 64330 | Salamanca
Burgos and Soria | 59634+25398+11134+38234 | Burgos,Soria,La Rioja,Cantabria
Palencia | 40728 | Palencia
Valladolid | 40024 | Valladolid
Segovia | 41413 | Segovia
Avila | 37756 | Ávila
Guadalajara | 37901 | Guadalajara
Cuenca | 47080+18288 | Cuenca,Albacete:.2
Madrid, Toledo and La Mancha | 31932+52030+2049+19366+34653+25908+6685+7058 | Madrid,Toledo,Ciudad Real,Albacete:.3
Extremadura | 80426+31952 | Cáceres,Badajoz
Jaen | 45757+9927 | Jaén
Cordoba | 46209 | Córdoba
Seville | 114738 | Sevilla,Huelva,Cádiz
Granada | 71904 | Granada,Málaga,Almería
Murcia | 28470 | Murcia,Albacete:.5
Aragon | 70984 | Huesca,Zaragoza,Teruel
Valencia | 97372 | Valencia,Castellón,Alicante'''
# Spain in 1787, people. The same book, p. 389. The parts add up to 100 more than the printed 10 035 957. "Castilla la Vieja" (74 669) stands where Zamora is missing and is taken as Zamora.
ES1787='''Seville | 754293 | Sevilla,Huelva,Cádiz
Avila | 115172 | Ávila
Burgos | 465410 | Burgos,Cantabria,La Rioja:.5
Zamora and Toro | 74669+92404 | Zamora
La Mancha | 206160 | Ciudad Real,Albacete:.3
Cordoba | 236016 | Córdoba
Cuenca | 266182 | Cuenca,Albacete:.2
Extremadura | 416922 | Cáceres,Badajoz
Galicia | 1345803 | La Coruña,Lugo,Orense,Pontevedra
Granada | 661661 | Granada,Málaga,Almería
Guadalajara | 114379 | Guadalajara
Jaen | 177136 | Jaén
Leon | 250134 | León
Madrid and Toledo | 58943+156672+334425+10048 | Madrid,Toledo
Murcia | 337686 | Murcia,Albacete:.5
Palencia | 112514 | Palencia
Salamanca | 210380 | Salamanca
Segovia | 167525 | Segovia
Soria | 170565 | Soria,La Rioja:.5
Valladolid | 196839 | Valladolid
Asturias | 347776 | Asturias
Navarre | 227382 | Navarra
Biscay | 116042 | Bizkaia
Gipuzkoa | 120716 | Gipuzkoa
Alava | 71399 | Álava
Aragon | 623308 | Huesca,Zaragoza,Teruel
Valencia | 783084 | Valencia,Castellón,Alicante
Catalonia | 814412 | Barcelona,Gerona,Lérida,Tarragona'''
# Aragon in 1495, hearths by district (Spanish Wikipedia, Fogaje de 1495). Only used to share the 250 000 people of Aragon around 1510 among its three provinces; the district of Daroca lay in two of them.
AR1495={'Zaragoza':9069+6732+4953+.6*4160,'Teruel':4268+3996+2720+.4*4160,'Huesca':3765+2762+1483+4480+2662}
# Kingdom of Naples in 1561, hearths. Scipione Mazzella, Descrittione del Regno di Napoli, Naples 1601, p. 324. He gives no year; Beloch 1888, pp. 9, 12 and 13, prints the same numbers for 1561 and others for 1595. The parts add up to 110 more than the printed 483 468. Terra di Lavoro (58 152) is left out, because the city of Naples and its villages are missing in it.
# The parts are those of the open map, worked out from Mazzella's lists of towns (open_map/how_it_was_made/naples_parts.py). A test compares the two.
IT1561='''Principato Citra | 47562 | Salerno,Avellino:.06,Potenza:.06,Napoli:.03
Principato Ultra | 30535 | Avellino:.87,Benevento:.52,Foggia:.04
Basilicata | 38747 | Potenza:.94,Matera:.83,Barletta-Andria Trani:.04,Cosenza:.02
Calabria Citra | 50878 | Cosenza:.98,Crotene:.41,Catanzaro:.11
Calabria Ultra | 55457 | Reggio Calabria,Vibo Valentia,Catanzaro:.89,Crotene:.59
Terra d'Otranto | 50874 | Lecce,Taranto,Brindisi:.89,Matera:.17
Terra di Bari | 39141 | Bari,Barletta-Andria Trani:.96,Brindisi:.11
Capitanata | 20804 | Foggia:.96,Campobasso:.36,Benevento:.13
Abruzzo Citra | 27046 | Chieti,Pescara:.3,L'Aquila:.2,Isernia:.17
Abruzzo Ultra | 48689 | Teramo,L'Aquila:.8,Pescara:.7,Rieti:.4
Molise | 15693 | Campobasso:.64,Isernia:.6,Benevento:.06'''
# places of the Italian states (numbers in data/local/italy_states.csv, not in the repository)
IT_ST='''Piedmont and Monferrat | Principality of Piedmont+Duchy of Monferrat | Turin,Cuneo,Asti,Vercelli,Biella,Alessandria:.5
Sardinia | Kingdom of Sardinia | Cagliari,Carbonia-Iglesias,Medio Campidano,Nuoro,Ogliastra,Olbia-Tempio,Oristrano,Sassari
Venice | Republic of Venice | Belluno,Padova,Rovigo,Treviso,Venezia,Verona,Vicenza,Udine,Pordenone,Bergamo,Brescia
Genoa | Republic of Genoa | Genova,Imperia,La Spezia,Savona
Modena | Duchy of Modena and Reggio | Modena,Reggio Emilia
Parma | Duchy of Parma and Piacenza | Parma,Piacenza
Tuscany | Grand Duchy of Tuscany+Republic of Lucca | Arezzo,Firenze,Grosseto,Livorno,Lucca,Pisa,Pistoia,Prato,Siena,Massa-Carrara:.5
Papal lands of the centre | Papal State: central Italy | Perugia,Terni,Ancona,Ascoli Piceno,Fermo,Macerata,Roma,Viterbo,Rieti:.5,Latina,Frosinone:.6,Ravenna,Forlì-Cesena,Rimini
Bologna | Papal State: Bologna | Bologna
Ferrara | Papal State: Ferrara | Ferrara
Urbino | Papal State: Urbino | Pesaro e Urbino
Naples | Kingdom of Naples | L'Aquila,Teramo,Pescara,Chieti,Campobasso,Isernia,Caserta,Benevento,Napoli,Avellino,Salerno,Foggia,Barletta-Andria Trani,Bari,Brindisi,Taranto,Lecce,Potenza,Matera,Cosenza,Crotene,Catanzaro,Vibo Valentia,Reggio Calabria,Frosinone:.4,Rieti:.5
Sicily | Kingdom of Sicily | Agrigento,Caltanissetta,Catania,Enna,Messina,Palermo,Ragusa,Siracusa,Trapani
Mantua | Duchy of Mantua | Mantova
Cremona | County of Cremona | Cremona'''
# Belgian departments of the French Republic around 1802, people. Peuchet, Statistique elementaire de la France, Paris 1805, pp. 78, 79, 254 and 255. Sambre-et-Meuse is printed as 163 192 and 169 192; its number of recruits fits 165 192.
# Meuse-Inferieure (232 662) is left out: half of it is Dutch today. Escaut also held the Dutch strip south of the Scheldt, Forets a part of today's Germany.
BE1802='''Lys | 470707 | BEL:West Flanders
Escaut | 595258 | BEL:East Flanders
Deux-Nèthes | 249376 | BEL:Antwerp
Dyle | 363956 | BEL:Flemish Brabant,BEL:Walloon Brabant
Jemmapes | 412129 | BEL:Hainaut
Sambre-et-Meuse | 165192 | BEL:Namur,BEL:Luxembourg:.3
Ourthe | 313876 | BEL:Liege
Forêts | 220549 | LUX:Diekirch,LUX:Grevenmacher,LUX:Luxembourg,BEL:Luxembourg:.7'''
# Portugal around 1700, hearths by province: Historia da Populacao Portuguesa (CEPESE, Porto 2008), p. 177, after Rodrigues, Serrao, Dias and Pinto
PT1700=[131183,59438,120586,132928,104178,16148]
# Moldavia in 1772 and 1773, households by district: Romanian Wikipedia, Recensamantul Moldovei din 1772-1773 (parts add up to the printed 90 327 less 196). Districts that lie in Ukraine and the Republic of Moldova today are left out.
MD1772='''Botosani, Dorohoi and Harlau | 2311+2550+3045 | Botosani,Iasi:.15
Iasi and Carligatura | 4269+987 | Iasi:.85
Neamt and Roman | 9445+3294 | Neamt
Suceava | 8507+1634 | Suceava
Bacau | 5074 | Bacau
Putna and Vrancea | 4384+647 | Vrancea
Covurlui and Tecuci | 2859+4099 | Galati
Falciu, Vaslui and Tutova | 2599+1749+4543 | Vaslui'''
# Hungary in 1720, people after Acsady 1896, quoted by Kovacs Alajos (REAL, Hungarian Academy of Sciences). Acsady found 2 582 000 people in all; later work says about 4.3 million (Wellmann), so every number is raised by the same factor.
HU1720=dict(factor=4.3/2.582,Fejer=20702,Tolna=13552,Bekes_Csanad_Csongrad=20179,Bacs_Bodrog=30868,Banat=45000)
# provinces of Italy in the borders of 1861 -> provinces of today (numbers in data/local/italy.csv, Mariella and others 2020, not in the repository)
IT_PR='''Campobasso | Campobasso,Isernia
Aquila | L'Aquila,Rieti:.4
Teramo | Teramo,Pescara:.5
Chieti | Chieti,Pescara:.5
Foggia | Foggia,Barletta-Andria Trani:.2
Bari | Bari,Barletta-Andria Trani:.8
Lecce | Lecce,Brindisi,Taranto
Potenza | Potenza,Matera
Reggio Calabria | Reggio Calabria
Cosenza | Cosenza
Catanzaro | Catanzaro,Crotene,Vibo Valentia
Caserta | Caserta,Frosinone:.4,Latina:.3
Salerno | Salerno
Napoli | Napoli
Benevento | Benevento
Avellino | Avellino
Bologna | Bologna
Piacenza | Piacenza
Modena | Modena
Reggio Emilia | Reggio Emilia
Ferrara | Ferrara
Parma | Parma
Forli | Forlì-Cesena,Rimini
Ravenna | Ravenna
Roma | Roma,Viterbo,Latina:.7,Frosinone:.6
Genova | Genova,Savona,La Spezia
Porto Maurizio | Imperia
Pavia | Pavia
Milano | Milano,Monza e Brianza,Lodi
Mantova | Mantova
Sondrio | Sondrio
Brescia | Brescia
Bergamo | Bergamo
Cremona | Cremona
Como | Como,Lecco,Varese
Macerata | Macerata
Pesaro | Pesaro e Urbino
Ascoli | Ascoli Piceno,Fermo
Ancona | Ancona
Torino | Turin,Aoste
Alessandria | Alessandria,Asti
Novara | Novara,Vercelli,Biella,Verbano-Cusio-Ossola
Cuneo | Cuneo
Cagliari | Cagliari,Carbonia-Iglesias,Medio Campidano,Oristrano,Ogliastra,Nuoro:.3
Sassari | Sassari,Olbia-Tempio,Nuoro:.7
Catania | Catania,Enna:.5
Siracusa | Siracusa,Ragusa
Caltanissetta | Caltanissetta,Enna:.5
Girgenti | Agrigento
Trapani | Trapani
Messina | Messina
Palermo | Palermo
Grosseto | Grosseto
Pisa | Pisa
Arezzo | Arezzo
Lucca | Lucca
Massa Carrara | Massa-Carrara
Siena | Siena
Livorno | Livorno
Firenze | Firenze,Prato,Pistoia
Perugia | Perugia,Terni,Rieti:.6
Venezia | Venezia
Udine | Udine,Pordenone
Treviso | Treviso
Padova | Padova
Rovigo | Rovigo
Verona | Verona
Belluno | Belluno
Vicenza | Vicenza'''
