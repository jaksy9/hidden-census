"""Printed counts around 1800 to 1844 for the Russian governorates (with western Ukraine and the Baltic), Galicia, Bessarabia, Wallachia and Moldavia, and the change of the Danish country people 1769-1787.
Every number was read from the page picture and the printed sums were added up again."""
# thousands; G. Hassel, Statistischer Umriss der saemtlichen europaeischen Staaten, 1805, pages 10-11 (sum printed 36,400 thousand for European Russia, 36,407 with the two Cossack lands and Jever)
GOV="""Moskwa 1283 Petersburg 685 Archangelsk 205 Astrachan 511 Wiburg 224 Grodno 546 Iaroslaw 918 Iekaterinoslaw 686 Kaluga 925 Kasan 877 Kiew 1012 Kostroma 978 Kurland 405 Kursk 1174 Minsk 890 Mohilew 795 Nikolajew 1063 Nishnij 979 Nowgorod 693 Olonez 272 Orel 1162 Pensa 775 Podolsk 1197 Poltawa 890 Pskow 694 Reval 240 Riaesan 1043 Riga 632 Saratow 749 Simbirsk 877 Slobodsk 957 Smolensk 1071 Tambow 1059 Taurien 300 Tschernigow 891 Tula 1051 Twer 1084 Wjaetka 980 Wilno 816 Witebsk 745 Wladimir 1045 Wolhynien 1158 Wologda 624 Woronesh 971 Orenburg 426 Perm 959 Don 200 BlackSea 60"""
GOV={a:float(b)*1000 for a,b in zip(GOV.split()[::2],GOV.split()[1::2])}
# people of every old governorate in 1795: Ye. F. Zyablovsky, Novejshee zemleopisanie Rossijskoj imperii, part 2, 1807 (page, people; archive.org: NovejsheezemleopisanieRossijskojimperii3, leaf = page + 2).
# Part 1, page 90 (item ...imperii92) says that the fifth revision gave 36,000,000 people "as is also shown in the description of the governorates"; these 48 with the Siberian ones make 35.8 million. Single entries name no count:
# the Don is of 1800, and some numbers are round (Petersburg "over 600,000"). Simbirsk, Kiev and Chernigov are printed without nobles and clergy, Vladimir also without people in service and retired.
# Pages are worn: Pskov can also be 633,580 and Kostroma 822,450, and the first digit of Grodno is a 6 or a 5 (6 fits the book of 1810). The names are those of GOV above
ZYAB="""Petersburg 4 600000|Moskwa 14 946784|Smolensk 26 964929|Twer 29 974000|Pskow 32 633380|Nowgorod 34 621680|Olonez 38 198584|Archangelsk 40 169400|Wologda 45 569920|Kostroma 48 822430|Iaroslaw 53 800400|Wladimir 59 896512|Kaluga 63 800000|Tula 70 904075|Riaesan 74 882475|Tambow 77 1027352
Orel 80 996720|Kursk 84 1155454|Woronesh 87 956944|Slobodsk 91 835501|Iekaterinoslaw 96 541052|Nikolajew 103 300000|Taurien 112 207000|Caucasus 117 100500|Astrachan 119 62000|Saratow 122 717124|Simbirsk 126 825722|Pensa 129 700000|Nishnij 132 846142|Kasan 136 843850|Wjaetka 141 908708|Perm 146 903376
Orenburg 150 639426|Kiew 179 1066198|Tschernigow 183 1014558|Poltawa 186 1317782|Wiburg 189 185242|Reval 192 212772|Riga 195 579291|Witebsk 199 672000|Mohilew 202 813000|Kurland 206 415300|Wilno 209 961345|Grodno 211 608182|Minsk 213 976736|Podolsk 216 1132690|Wolhynien 218 1064710|Don 227 233836"""
ZYAB={l.split()[0]:float(l.split()[2]) for l in ZYAB.replace('\n','|').split('|')}
# the same in his larger book of 1810 (Zemleopisanie Rossijskoj imperii, parts 3 to 6; part, leaf of the scan on archive.org, people). It is no new count: 37 of 48 numbers are those of 1807 times 37/30 within half a per cent (we found
# the factor, the book does not name it; part 2, pages 3 and 4, brings the people of 1795 forward to 1808). Moscow and Petersburg were not raised, and Kiev is smaller than before. It gives Bialystok, which was Prussian until 1807
ZYAB10="""Petersburg 3 161 600000|Moskwa 3 214 946784|Wladimir 3 271 1105132|Twer 3 305 1200825|Smolensk 3 336 1190000|Pskow 3 358 782000|Nowgorod 3 387 765773|Olonez 3 424 245238|Archangelsk 3 464 210000|Wologda 3 531 702900
Iaroslaw 4 7 992994|Kostroma 4 43 1013640|Wjaetka 4 70 1120190|Kasan 4 101 1049090|Nishnij 4 128 1042930|Tambow 4 162 1266700|Woronesh 4 185 1180000|Saratow 4 216 883600|Pensa 4 241 862455|Simbirsk 4 269 1017710|Orenburg 4 311 787648|Perm 4 374 1113238
Riaesan 5 132 1087790|Tula 5 153 1115000|Kaluga 5 180 986946|Orel 5 210 1228200|Kursk 5 239 1424900|Slobodsk 5 271 1030000|Iekaterinoslaw 5 306 666163|Nikolajew 5 341 370430|Taurien 5 380 254931|Caucasus 5 440 122400|Astrachan 5 478 76000
Kiew 6 7 997049|Poltawa 6 36 1625000|Tschernigow 6 69 1260000|Mohilew 6 96 1002000|Witebsk 6 118 828800|Reval 6 145 263300|Riga 6 181 715395|Wiburg 6 219 234165|Kurland 6 262 510000|Wilno 6 310 1186000|Grodno 6 327 753300|Minsk 6 346 1205200|Wolhynien 6 366 1312846|Podolsk 6 389 1397787|Don 6 430 250000|Bialystok 6 448 200000"""
ZYAB10={l.split()[0]:float(l.split()[3]) for l in ZYAB10.replace('\n','|').split('|')}
# what the books say about the place inside a governorate. Taurida: 254,931 people (1810, part 5, page 378), but "inside the peninsula they do not even count 200,000" (page 379), an upper end that we take as the number,
# and 14,500 men in the land of the Black Sea Cossacks (1807, page 115), here with as many women. Orenburg: 30,227 people in the villages of the Ural Cossacks (1807, page 153, the last digit is worn), whom we take to be among its 639,426 "of all estates"
TAURIDA={'peninsula':200000/254931,'Cossacks':2*14500/207000}
URAL=30227/639426
# East Prussia: people of the districts about 1816 (G. Hassel, Vollstaendige und neueste Erdbeschreibung der Preussischen Monarchie, 1819, pages 542 to 568; the year stands only at Memel), with the names of the list of 1867.
# His districts have the borders of 1818, those of 1867 differ by some parishes that moved on 1 April 1819
EASTP="""Königsberg Stadt 65000|Memel 32932|Fischhausen 26745|Königsberg Land 25090|Labiau 24755|Welau 22598|Friedland 22574|Preussisch Eilau 20487|Heiligenbeil 22907|Gerdauen 27650|Rastenburg 23348|Braunsberg 24173|Heilsberg 26966|Rössel 22824|Allenstein 21635|Preussisch Holland 25213|Morungen 28691|Osterode 27135|Neidenburg 20539|Ortelsburg 30932
Gumbinnen 21034|Insterburg 31104|Ragnit 21747|Tilsit 19779|Niederung 28580|Heidekrug 21896|Pillkallen 20394|Stallupönen 21790|Goldapp 20374|Darkehmen 20853|Angerburg 21172|Lötzen 19296|Sensburg 20847|Johannisburg 21171|Lyck 24146|Oletzko 19373"""
EASTP={l.rsplit(' ',1)[0]:float(l.rsplit(' ',1)[1]) for l in EASTP.replace('\n','|').split('|')}
# civilians of the same land in 1784 and 1802 (Hassel 1805, page 29); the two departments of 1802 add up to it: 555,145 + 397,889 (page 30)
EASTP_ALL={1784:853166.,1802:953034.}
# Galicia at the start of 1837 (S. Becher, Statistische Uebersicht der Bevoelkerung der oesterreichischen Monarchie, 1841, page 54; sum with 81,271 soldiers 4,599,631)
GAL="Lemberg 175601 Wadowice 336307 Bochnia 214006 Sandec 236083 Jaslo 244518 Tarnow 230926 Rzeszow 274556 Sanok 264011 Sambor 289080 Przemysl 240532 Zolkiew 210043 Zloczow 232964 Brzezan 211010 Stry 217916 Stanislawow 233932 Kolomea 205459 Tarnopol 197647 Czortkow 189712 Bukowina 314057"
GAL={a:float(b) for a,b in zip(GAL.split()[::2],GAL.split()[1::2])}
# the three western districts in 1798 (Demian 1804, page 14): 241,232 + 163,538 + 182,262 = 587,032 against 786,396 in 1837; the whole land 3,611,152 with Zamosc
G98=587032/786396
BESS=482630.   # Russian count of Bessarabia in 1817
# families: Wallachia 1844 (18 districts, country and towns) and Moldavia 1838 (13 districts; taxed + free families in the country, families in the towns). J. F. Neigebaur, Beschreibung der Moldau und Walachei, 2nd edition 1854, pages 116-117 and 125-127.
# Two district totals are misprinted by a thousand (Ramnicu Sarat 13,890 and Dambovita 23,049); the columns of the same table and the printed sum give 12,890 and 22,049.
WAL="Ramnic 12890+1410 Braila 4085+2713 Buzau 14143+1317 Saac 19039+1116 Prahova 11653+3123 Ialomita 11067+228 Ilfov 22836+20356 Dambovita 22049+875 Vlasca 21867+1068 Teleorman 23417+3048 Muscel 11164+1276 Arges 19537+1069 Olt 17184+574 Romanati 19668+1105 Valcea 24371+775 Dolj 26313+3481 Gorj 23672+282 Mehedinti 38523+713"
MOL="Iasi 14544+5857+701+207+74+19+121+8713 Dorohoi 11944+813+561+595+23+278+24 Botosani 15360+4262+3944+453+270+40+368+217+31 Baia 10240+3210+790+211 Neamt 12126+5015+1164+999+113 Roman 11354+4120+1488 Bacau 19198+5613+603+539+320+33 Putna 19349+5462+1445+377+237+193+60 Tecuci 13854+4083+372+195+77 Covurlui 8422+2584+2386+90+26 Vaslui 12537+3801+447 Falciu 10816+3705+2085+269 Tutova 11410+4380+2491+76"
fam=lambda s:{a:[int(x) for x in b.split('+')] for a,b in zip(s.split()[::2],s.split()[1::2])}
WAL,MOL=fam(WAL),fam(MOL)
P_RO="""Vrancea|Putna:.7,Ramnic:.3
Buzau|Buzau:.6,Ramnic:.3,Saac:.1
Braila|Braila:.7,Ramnic:.25,Ialomita:.05
Prahova|Prahova:.45,Saac:.55
Ialomita|Ialomita
Calarasi|Ialomita:.55,Ilfov:.45
Ilfov|Ilfov
Giurgiu|Vlasca:.75,Ilfov:.25
Dâmbovita|Dambovita:.75,Vlasca:.15,Muscel:.05,Prahova:.05
Teleorman|Teleorman:.8,Vlasca:.2
Arges|Arges:.6,Muscel:.35,Teleorman:.05
Olt|Olt:.5,Romanati:.5
Vâlcea|Valcea:.95,Arges:.05
Dolj|Dolj:.85,Mehedinti:.08,Romanati:.07
Gorj|Gorj:.95,Valcea:.05
Mehedinti|Mehedinti:.95
Iasi|Iasi:.65,Botosani:.15,Baia:.1,Roman:.05,Vaslui:.05
Botosani|Dorohoi:.5,Botosani:.5
Suceava|Bukowina:.6,Baia:.35,Neamt:.05
Neamt|Neamt:.65,Roman:.35
Bacau|Bacau:.8,Tecuci:.1,Roman:.05,Putna:.05
Galati|Covurlui:.5,Tecuci:.5
Vaslui|Vaslui:.4,Falciu:.25,Tutova:.35"""
# Danish country people by part of the country, 1769 and 1787 (Falbe-Hansen 1888, page 126)
DK={'Jutland':(321385,320393),'Zealand':(181104,196347),'Funen':(87293,96222),'Lolland-Falster':(38044,42526)}
if __name__=='__main__':
    print('East Prussia about 1816',sum(EASTP.values()),'printed for 1817: 553,101 (corrected on page 682) + 366,479'); print('governorates in 1795',len(ZYAB),sum(ZYAB.values()))
    print('1810 against 37/30 of 1807, more than 0.5 % off:',{k:round(ZYAB10[k]/v,3) for k,v in ZYAB.items() if abs(ZYAB10[k]/v*30/37-1)>.005})
    print('governorates',sum(v for k,v in GOV.items() if k not in('Orenburg','Perm','Don','BlackSea'))/1000,'printed sum 36,400 with Cossacks and Jever 275:',(sum(v for k,v in GOV.items() if k not in('Orenburg','Perm'))+15000)/1000)
    print('Galicia',sum(GAL.values())+81271,'printed 4599631; 1798/1837 in the west',round(G98,4),'whole land',round(3611152/sum(GAL.values()),3))
    print('Wallachia country',sum(v[0] for v in WAL.values()),'printed 343478; towns',sum(v[1] for v in WAL.values()),'printed 44535')
    print('Moldavia country',sum(v[0]+v[1] for v in MOL.values()),'printed 224059; towns',sum(sum(v[2:]) for v in MOL.values()),'printed 33725')
