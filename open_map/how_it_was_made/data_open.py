"""Counts for the open version of the map. Every number here may be passed on: it is printed in a book that is out of copyright, or comes with a free licence.
Format of the tables:  old unit | number | places of today (Natural Earth names; ':.4' means that four tenths of the region's people lived in the old unit).
A number written as a sum keeps the numbers as they are printed."""

# ---------------------------------------------------------------- England
# 1086: men (and few women) named in Domesday Book, counted by Henry Ellis 1833, as printed in F. W. Maitland, Domesday Book and Beyond, 1897, table I. London, Winchester and the four northern counties are missing; Lancashire is split between York and Chester
EN1086="""Kent 12205
Sussex 10410
Surrey 4383
Hampshire 10373
Berkshire 6324
Wiltshire 10150
Dorset 7807
Somerset 13764
Devon 17434
Cornwall 5438
Middlesex 2302
Hertfordshire 4927
Buckinghamshire 5420
Oxfordshire 6775
Gloucestershire 8366
Worcestershire 4625
Herefordshire 5368
Cambridgeshire 5204
Huntingdonshire 2914
Bedfordshire 3875
Northamptonshire 8441
Leicestershire 6772
Warwickshire 6574
Staffordshire 3178
Shropshire 5080
Cheshire 2349
Derbyshire 3041
Nottinghamshire 5686
Rutland 862
Yorkshire 8055
Lincolnshire 25305
Essex 16060
Norfolk 27087
Suffolk 20491"""
# 1377: people over 14 who paid the poll tax (Exchequer accounts), printed by C. Oman, The Great Revolt of 1381, Oxford 1906, pages 163-165; county + towns. Printed total 1,355,201, our rows give 1,354,419. Cheshire and Durham did not pay
EN1377="""Bedfordshire 20339
Berkshire 22723
Buckinghamshire 24672
Cambridgeshire 27350+1902
Cornwall 34274
Cumberland 11841+678
Derbyshire 23243+1046
Devon 45635+1560+506
Dorset 34241
Essex 47962+2955
Gloucestershire 36730+2239+6345
Herefordshire 15318+1403
Hertfordshire 19975
Huntingdonshire 14169
Kent 56307+2574+570
Lancashire 23880
Leicestershire 31730+2101
Lincolnshire 47303+21566+18592+3412+157+1218+2871
Middlesex 11243+23314
Norfolk 88797+3952+3127+1941
Northamptonshire 40225+1477
Northumberland 14162+2647
Nottinghamshire 26260+1447+1178
Oxfordshire 24981+2357
Rutland 5994
Shropshire 23574+2082+1172
Somerset 54603+570+901
Staffordshire 21465+1024
Suffolk 58610+1507+2445
Surrey 18039
Sussex 35326+869
Hampshire 33241+4733+1152
Warwickshire 25447+4817
Westmorland 7389
Worcestershire 14542+1557
Wiltshire 42599+3226
Yorkshire 38238+48149+33185+7248+2663+1557"""
# 1600, 1750 and 1801: J. Rickman's estimates from baptisms, burials and marriages and the census of 1801, printed in the census of 1841 (data/england_1570_1801_rickman.csv). His names and ours:
RICK={'Bedford':'Bedfordshire','Berks':'Berkshire','Buckingham':'Buckinghamshire','Cambridge':'Cambridgeshire','Chester':'Cheshire','Derby':'Derbyshire','Gloucester':'Gloucestershire','Hereford':'Herefordshire','Hertford':'Hertfordshire','Huntingdon':'Huntingdonshire','Lancaster':'Lancashire','Leicester':'Leicestershire','Lincoln':'Lincolnshire','Northampton':'Northamptonshire','Nottingham':'Nottinghamshire','Oxford':'Oxfordshire','Salop':'Shropshire','Southampton':'Hampshire','Stafford':'Staffordshire','Warwick':'Warwickshire','Wilts':'Wiltshire','Worcester':'Worcestershire','York East Riding':'Yorkshire','York City':'Yorkshire','York North Riding':'Yorkshire','York West Riding':'Yorkshire','Monmouth':'Monmouth'}

# ---------------------------------------------------------------- Netherlands
# 1795 census and the censuses of 1830 and 1849 by province, as printed in Wageningen University report 429176, table 2 (the provinces of 1795 add up to the printed total 2,078,487)
NL1795="""Groningen | 114655 | Groningen
Friesland | 161513 | Friesland
Drenthe | 39672 | Drenthe
Overijssel | 135375 | Overijssel,Flevoland
Gelderland | 223012 | Gelderland
Utrecht | 97142 | Utrecht
Noord-Holland | 408126 | Noord-Holland
Zuid-Holland | 386020 | Zuid-Holland
Zeeland | 114616 | Zeeland
Noord-Brabant | 260241 | Noord-Brabant
Limburg | 138115 | Limburg"""

NL1830={'Groningen': 157504, 'Friesland': 204909, 'Drenthe': 63868, 'Overijssel': 178895, 'Gelderland': 309793, 'Utrecht': 132359, 'Noord-Holland': 413988, 'Zuid-Holland': 479737, 'Zeeland': 137262, 'Noord-Brabant': 348891, 'Limburg': 186281}   # printed total 2,613,487
NL1849={'Groningen': 188442, 'Friesland': 247360, 'Drenthe': 82738, 'Overijssel': 215763, 'Gelderland': 370716, 'Utrecht': 149380, 'Noord-Holland': 477079, 'Zuid-Holland': 563425, 'Zeeland': 160295, 'Noord-Brabant': 396420, 'Limburg': 205261}   # printed total 3,056,879

# ---------------------------------------------------------------- Sweden
# people by county: Statistiska centralbyrån, Historisk statistik för Sverige, del 1, 1969, table 5 (CC BY 4.0). Order: 1751, 1772, 1800, 1830, 1860
SE={'Stockholms stad':(55700,72444,75517,80621,112391),'Stockholms län':(91399,98631,96280,104090,121737),'Uppsala':(63895,70283,81131,81742,92536),'Södermanland':(79817,86581,96547,108327,126705),'Östergötland':(128911,141327,158057,187609,240917),'Jönköping':(106317,115560,114480,137478,171011),'Kronoberg':(67283,74219,87604,108741,152225),'Kalmar':(96053,116424,129548,165743,221029),'Gotland':(24562,27987,31291,38954,50137),'Blekinge':(35694,54252,62402,85734,117875),'Kristianstad':(90335,99864,116681,150372,209581),'Malmöhus':(105163,115861,142056,200103,284430),'Halland':(58234,65973,71599,88975,119578),'Göteborg och Bohus':(76537,88105,116674,154054,214342),'Älvsborg':(115853,126525,152937,197697,269322),'Skaraborg':(97918,110365,135697,167384,222240),'Värmland och Örebro':(173917,193776,135438+95025,172858+116255,247171+151651),'Västmanland':(71952,76667,86583,89262,103300),'Kopparberg':(97428,110484,122624,134820,166899),'Norra mitten':(111890,68165+67359,83260+84500,102736+78421+42225,136061+116669+61218),'Västerbotten och Norrbotten':(36869,44185,71372,49994+43887,81478+69225)}
SE_YEARS=(1751,1772,1800,1830,1860); SE_SUM=(1785727,2025037,2347303,2888082,3859728)
SE_REG={'Stockholm':('Stockholms stad','Stockholms län'),'Uppsala':('Uppsala',),'Södermanland':('Södermanland',),'Östergötland':('Östergötland',),'Jönköping':('Jönköping',),'Kronoberg':('Kronoberg',),'Kalmar':('Kalmar',),'Gotland':('Gotland',),'Blekinge':('Blekinge',),'Skåne':('Kristianstad','Malmöhus'),'Halland':('Halland',),'Västra Götaland':('Göteborg och Bohus','Älvsborg','Skaraborg'),'Värmland,Orebro':('Värmland och Örebro',),'Västmanland':('Västmanland',),'Dalarna':('Kopparberg',),'Gävleborg,Västernorrland,Jämtland':('Norra mitten',),'Norrbotten,Västerbotten':('Västerbotten och Norrbotten',)}

# ---------------------------------------------------------------- Denmark
# census of 1801 by Amt: Statistiske Meddelelser / Befolkningsforholdene i Danmark i det 19. Aarhundrede, Danmarks Statistik 1905, table 6. The Amt of Copenhagen held today's Roskilde, half of it is given to each side; four tenths of Vejle Amt lie in Midtjylland
DK1801="""Hovedstaden | 100975+19507+48339+.5*46894 | Hovedstaden
Sjælland | 48171+43521+54629+52896+.5*46894 | Sjaælland
Midtjylland | 53318+49858+41564+40346+.4*44506 | Midtjylland
Nordjylland | 45627+45327+30032 | Nordjylland
Fyn and southern Jutland without Slesvig | 62776+66169+34546+.6*44506 | Syddanmark:.75"""
# country people without the capital, 1769 and 1787, by part of the country: V. Falbe-Hansen, Stavnsbaands-Løsningen og Landboreformerne, 1888, page 126 (table DK in data_gov.py)
DK_PARTS={'Jutland':'Midtjylland,Nordjylland,Syddanmark:.3','Funen':'Syddanmark:.45','Zealand and Lolland-Falster':'Sjaælland,Hovedstaden:.45'}

# ---------------------------------------------------------------- Ireland
# houses in 1712, 1718, 1725 and 1726 (A. Dobbs, Essay on the Trade of Ireland, 1731) and families in 1732 (Abstract of the Number of Protestant and Popish Families, 1736), both reprinted in Thom's Collection of Tracts, vol. 2, 1861; the province totals printed there agree
# houses about 1790: D. A. Beaufort, Memoir of a Map of Ireland, 1792. Donegal and Leitrim corrected with the printed province totals and densities
IE={'Antrim':29122,'Armagh':21983,'Down':36636,'Londonderry':25007,'Tyrone':28704,'Donegal':23521,'Fermanagh':11969,'Cavan':16314,'Monaghan':21523,'Louth':11545,'Meath':22468,'Dublin':25510,'Wicklow':11546,'Wexford':21040,'Kilkenny':17569,'Carlow':8763,'Kildare':11205,'Laois':15048,'Offaly':13536,'Westmeath':13693,'Longford':10026,'Roscommon':17137,'Leitrim':10993,'Sligo':11509,'Mayo':27970,'Galway':28212,'Clare':17396,'Limerick':28748,'Kerry':19395,'Cork':76739,'Waterford':18796,'Tipperary':30703}

# ---------------------------------------------------------------- Italy about 1800
# G. Hassel, Statistischer Umriss der sämmtlichen europäischen Staaten, Heft 1 (Weimar 1823) pages 22-23 and Heft 2 (1824) pages 184-203: counts of 1780 to 1817, with their year; read from the scans by eye. Moved to 1800 with 0.3 % a year
IT1800="""Turin with Ivrea, Susa and Pinerolo | 1789 | 309637+135741+65004+114837 | Turin
Cuneo with Saluzzo, Mondovì and Alba | 1789 | 126148+140945+129435+94965 | Cuneo
Asti | 1789 | 110623 | Asti
Alessandria with Acqui, Tortona, Casale and Novi | 1789 | 91535+70728+39993+94370+66479 | Alessandria
Voghera, Mortara and Vigevano | 1789 | 103957+54831+24206 | Pavia:.55
Biella | 1789 | 102716 | Biella
Vercelli and Varallo | 1789 | 96773+36327 | Vercelli
Novara | 1789 | 99686 | Novara:.8
Pallanza and Ossola | 1789 | 105029+20752 | Verbano-Cusio-Ossola,Novara:.2
Aosta | 1789 | 65481 | Aoste
Western Liguria with Oneglia | 1802 | 72345+105863+28704 | Savona,Imperia
Genoa and Chiavari | 1802 | 160666+80326 | Genova
Sarzana | 1802 | 104777 | La Spezia
Milan | 1817 | 428551 | Milano,Monza e Brianza,Varese:.3
Pavia | 1817 | 142664 | Pavia:.45
Lodi and Crema | 1817 | 191665 | Lodi,Cremona:.2
Cremona | 1817 | 168281 | Cremona:.8
Como | 1817 | 315634 | Como,Lecco,Varese:.7
Sondrio | 1817 | 77523 | Sondrio
Bergamo | 1817 | 300225 | Bergamo
Brescia | 1817 | 305719 | Brescia
Mantua | 1817 | 230424 | Mantova
Venice | 1817 | 256934 | Venezia
Padua | 1817 | 288051 | Padova
Polesine | 1817 | 135135 | Rovigo
Verona | 1817 | 269194 | Verona
Vicenza | 1817 | 294331 | Vicenza
Treviso | 1817 | 229552 | Treviso
Belluno | 1817 | 114772 | Belluno
Udine | 1817 | 339181 | Udine,Pordenone
Trent and Rovereto | 1808 | 136706+85837 | Trento
Etsch and three quarters of the Pustertal | 1808 | 99782+.75*103650 | Bozen
Parma, Borgo San Donnino and Piacenza | 1810 | 173697+127398+102799 | Parma,Piacenza
Modena | 1810 | 166468 | Modena
Reggio and Guastalla | 1810 | 161612+7200 | Reggio Emilia
Massa | 1810 | 26927 | Massa-Carrara:.35
Florence with Arezzo, Pistoia and Lunigiana | 1812 | 643385 | Firenze,Prato,Pistoia,Arezzo,Massa-Carrara:.5
Pisa with Livorno and Elba | 1812 | 345016 | Pisa,Livorno
Siena | 1812 | 101050 | Siena
Grosseto | 1812 | 87615 | Grosseto
Lucca and Garfagnana | 1806 | 137523+10580 | Lucca
Bologna | 1816 | 280701 | Bologna
Ferrara | 1816 | 170727 | Ferrara,Ravenna:.15
Ravenna | 1816 | 123767 | Ravenna:.85
Forlì | 1816 | 150933 | Forlì-Cesena,Rimini
Urbino and Pesaro | 1816 | 198145 | Pesaro e Urbino,Ancona:.1,Perugia:.05
Ancona | 1816 | 147355 | Ancona:.9
Macerata and Camerino | 1816 | 197313+31136 | Macerata
Fermo | 1816 | 77089 | Fermo
Ascoli | 1816 | 69058 | Ascoli Piceno
Perugia and Spoleto | 1816 | 181542+102053 | Perugia:.95,Terni
Rieti | 1816 | 65754 | Rieti:.6
Viterbo | 1816 | 114488 | Viterbo
Rome with Tivoli, Subiaco and Civitavecchia | 1816 | 132078+113381+19266 | Roma
Frosinone | 1816 | 159766 | Frosinone:.6,Latina:.65
Naples | 1793 | 723296 | Napoli:.85
Terra di Lavoro | 1793 | 584804 | Caserta,Napoli:.15,Latina:.35,Frosinone:.4,Isernia:.23,Benevento:.18,Avellino:.07
Principato Citra | 1793 | 428285 | Salerno,Potenza:.09,Avellino:.06
Principato Ultra and Benevento | 1793 | 362361+20184 | Avellino:.87,Benevento:.63,Foggia:.04
Molise | 1793 | 209675 | Campobasso:.64,Isernia:.6,Benevento:.06
L'Aquila | 1793 | 249598 | L'Aquila,Rieti:.4,Pescara:.03
Teramo | 1793 | 157516 | Teramo,Pescara:.7
Chieti | 1793 | 222773 | Chieti,Pescara:.27,Isernia:.17
Capitanata | 1793 | 251828 | Foggia:.96,Campobasso:.36,Benevento:.13
Terra di Bari | 1793 | 281873 | Bari,Barletta-Andria Trani:.96,Brindisi:.11
Terra d'Otranto | 1793 | 288793 | Lecce,Taranto,Brindisi:.89
Basilicata | 1793 | 359439 | Matera,Potenza:.91,Barletta-Andria Trani:.04,Cosenza:.02
Calabria Citra | 1793 | 345532 | Cosenza:.98,Crotene:.41,Catanzaro:.11
Catanzaro | 1793 | 228500 | Vibo Valentia,Catanzaro:.89,Crotene:.59
Reggio Calabria | 1793 | 205417 | Reggio Calabria
Palermo | 1817 | 405231 | Palermo
Messina | 1817 | 236784 | Messina
Catania | 1817 | 289406 | Catania,Enna:.3
Siracusa | 1817 | 192710 | Siracusa,Ragusa
Caltanissetta | 1817 | 155225 | Caltanissetta,Enna:.7
Girgenti | 1817 | 288877 | Agrigento
Trapani | 1817 | 145712 | Trapani
Cagliari | 1780 | 289008 | Cagliari,Carbonia-Iglesias,Medio Campidano,Ogliastra,Oristrano,Nuoro:.5
Sassari | 1780 | 161125 | Sassari,Olbia-Tempio,Nuoro:.5"""

# ---------------------------------------------------------------- Austria
# around 1816: Hassel, Heft 1, pages 10-13 (Lower and Upper Austria, Salzburg and Styria 1816, Carinthia 1817, Tyrol and Vorarlberg 1808). Styria without the districts of Marburg and Cilli, Tyrol without its Italian and southern districts but with a quarter of the Pustertal (Lienz). Burgenland: see central.py (Hungarian counties, 1805)
AT1816="""Niederösterreich | 1045412 | Niederösterreich
Oberösterreich | 176028+76066+163803+181633 | Oberösterreich
Salzburg | 141699 | Salzburg
Steiermark | 286442+62538+87388 | Steiermark
Kärnten | 156298+110717 | Kärnten
Tirol | 114715+99015+.25*103650 | Tirol
Vorarlberg | 76254 | Vorarlberg"""
# Lower Austria with Vienna and all of Austria, thousands: German Wikipedia, articles Niederösterreich and Demografie Österreichs (CC BY-SA 4.0)
AT_LOW={1527:(500,1500),1600:(580,1800),1700:(630,2100),1754:(922,2728),1790:(1000,3046)}

# ---------------------------------------------------------------- Switzerland
# 1822 by canton (counts of 1808 to 1821 moved on by the author): Hassel, Heft 2, page 170. Half cantons and Jura joined as in his table. The cantons add up to 1,885,300, he prints 1,855,300: a slip in adding, because every canton fits its area and density
CH1822="""Zürich | 193100 | Zürich
Bern with Jura | 343100 | Bern,Jura
Luzern | 103900 | Lucerne
Uri | 12000 | Uri
Schwyz | 34900 | Schwyz
Unterwalden | 21800 | Obwalden,Nidwalden
Glarus | 29100 | Glarus
Zug | 15000 | Zug
Freiburg | 72500 | Fribourg
Solothurn | 53700 | Solothurn
Basel | 51800 | Basel-Stadt,Basel-Landschaft
Schaffhausen | 27100 | Schaffhausen
Appenzell | 55000 | Appenzell Ausserrhoden,Appenzell Innerrhoden
St. Gallen | 143200 | Sankt Gallen
Graubünden | 83500 | Graubünden
Aargau | 147000 | Aargau
Thurgau | 82900 | Thurgau
Ticino | 95800 | Ticino
Vaud | 158200 | Vaud
Valais | 67400 | Valais
Neuchâtel | 52200 | Neuchâtel
Geneva | 42100 | Genève"""

# ---------------------------------------------------------------- Kingdom of Hungary, 1494 and 1495
# households that owed the tax of one florin (in Slavonia: smokes, half a florin each), from the accounts of the treasurer Sigismund Ernuszt, printed by J. C. Engel, Geschichte des Ungrischen Reichs und seiner Nebenländer, vol. 1, Halle 1797, pages 20-39 (1494) and 130-149 (1495).
# county: (1494, 1495). Our 1494 adds up to the editor's total of 206,579 1/2, our 1495 (with the second half florin of Slavonia) to 219,682 1/2 against 219,686 printed. The south (Bihar, Békés, Bács, Temes ...) kept its tax for the war and is not in the accounts, nor are the Saxons and Székelys
HU1495="""Szepes 1962 1501.5
Közép-Szolnok 2454.5 2610
Sopron 1978.5 2140
Ung 2653 2410
Komárom 2195 2161
Trencsén 3791.5 3608.5
Zemplén 6243 6012
Abaúj 3460 3530
Hont 3659 3600
Vas 4505.5 5051
Fejér 3090 3068
Solt 2739 2755
Külső-Szolnok 2350 2553
Borsod 4708.5 5000
Nógrád 5026 4911
Veszprém 3461.5 3500
Bereg 2860 2567
Ugocsa 1368 1271
Baranya 15018 15018.5
Somogy 11012 11085
Tolna 9924.5 10031.5
Nyitra 7003.5 6751
Győr 2003 1973.5
Sáros 2200 1995
Pest 4097.5 4500
Pilis 1956 1746
Heves 5428 5722
Gömör 4013.5 3907.5
Torna 1000 832
Bars 2787 2660
Esztergom 1322 1100
Zólyom 1546 1421
Turóc 976.5 944.5
Liptó 854.5 791
Árva 299 301
Zala 9553 8979
Pozsony 0 4435
Moson 0 923
Szabolcs 4578 4308
Szatmár 5935.5 6184
Pozsega 3647.5 2827
Kraszna 704 800
Máramaros 0 1718
Kolozs 5643 5583
Fehér 6788 6688
Belső-Szolnok 2806 2756
Doboka 3102.5 3100
Hunyad 5654.5 5604.5
Küküllő 3377 3307
Torda 4071.5 4051.5
Slavonia 31225 29390"""
# Pozsony and Moson together 4,661 in 1494
