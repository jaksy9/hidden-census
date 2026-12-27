"""Printed counts around 1800 to 1844 for the Russian governorates (with western Ukraine and the Baltic), Galicia, Bessarabia, Wallachia and Moldavia, and the change of the Danish country people 1769-1787.
Every number was read from the page picture and the printed sums were added up again."""
# thousands; G. Hassel, Statistischer Umriss der saemtlichen europaeischen Staaten, 1805, pages 10-11 (sum printed 36,400 thousand for European Russia, 36,407 with the two Cossack lands and Jever)
GOV="""Moskwa 1283 Petersburg 685 Archangelsk 205 Astrachan 511 Wiburg 224 Grodno 546 Iaroslaw 918 Iekaterinoslaw 686 Kaluga 925 Kasan 877 Kiew 1012 Kostroma 978 Kurland 405 Kursk 1174 Minsk 890 Mohilew 795 Nikolajew 1063 Nishnij 979 Nowgorod 693 Olonez 272 Orel 1162 Pensa 775 Podolsk 1197 Poltawa 890 Pskow 694 Reval 240 Riaesan 1043 Riga 632 Saratow 749 Simbirsk 877 Slobodsk 957 Smolensk 1071 Tambow 1059 Taurien 300 Tschernigow 891 Tula 1051 Twer 1084 Wjaetka 980 Wilno 816 Witebsk 745 Wladimir 1045 Wolhynien 1158 Wologda 624 Woronesh 971 Orenburg 426 Perm 959 Don 200 BlackSea 60"""
GOV={a:float(b)*1000 for a,b in zip(GOV.split()[::2],GOV.split()[1::2])}
# the large areas of Bruk and Kabuzan, made of governorates; their numbers of 1795 are taken for each area, Hassel's list only divides them
BIG={k:v.split() for k,v in {'Centre, industrial':'Moskwa Wladimir Kaluga Kostroma Nishnij Twer Iaroslaw','Centre, farming':'Woronesh Kursk Orel Riaesan Tambow Tula','North':'Archangelsk Wologda Olonez','Lakes':'Petersburg Nowgorod Pskow','Middle Volga':'Kasan Pensa Simbirsk','Lower Volga':'Saratow Astrachan','North Urals':'Wjaetka Perm','South Urals':'Orenburg',"Belarus, Lithuania and Smolensk":'Witebsk Mohilew Minsk Grodno Wilno Smolensk','Ukraine left of the Dnieper':'Tschernigow Poltawa Slobodsk','New Russia and the Don':'Iekaterinoslaw Nikolajew Taurien Don BlackSea'}.items()}
# Galicia at the start of 1837 (S. Becher, Statistische Uebersicht der Bevoelkerung der oesterreichischen Monarchie, 1841, page 54; sum with 81,271 soldiers 4,599,631)
GAL="Lemberg 175601 Wadowice 336307 Bochnia 214006 Sandec 236083 Jaslo 244518 Tarnow 230926 Rzeszow 274556 Sanok 264011 Sambor 289080 Przemysl 240532 Zolkiew 210043 Zloczow 232964 Brzezan 211010 Stry 217916 Stanislawow 233932 Kolomea 205459 Tarnopol 197647 Czortkow 189712 Bukowina 314057"
GAL={a:float(b) for a,b in zip(GAL.split()[::2],GAL.split()[1::2])}
# the three western districts in 1798 (Demian 1804, page 14): 241,232 + 163,538 + 182,262 = 587,032 against 786,396 in 1837; the whole land 3,611,152 with Zamosc
G98=587032/786396
BESS=482630.   # Russian count of Bessarabia in 1817
# which part of a region of today lay in which old unit (my reading of the old borders; rough)
P_RU="""Moskovskaya|Moskwa:.93,Riaesan:.04,Tula:.03
Leningrad|Petersburg:.8,Nowgorod:.1,Olonez:.05,Wiburg:.05
Arkhangel'sk|Archangelsk:.57,Wologda:.35,Olonez:.08
Nenets|Archangelsk
Murmansk|Archangelsk
Karelia|Olonez:.7,Archangelsk:.2,Wiburg:.1
Komi|Wologda:.8,Archangelsk:.2
Vologda|Wologda:.6,Nowgorod:.4
Novgorod|Nowgorod:.9,Pskow:.1
Pskov|Pskow:.75,Witebsk:.25
Tver'|Twer:.93,Pskow:.07
Yaroslavl'|Iaroslaw
Kostroma|Kostroma:.95,Wologda:.05
Ivanovo|Wladimir:.55,Kostroma:.45
Vladimir|Wladimir
Nizhegorod|Nishnij:.85,Kostroma:.08,Tambow:.04,Simbirsk:.03
Kaluga|Kaluga:.94,Smolensk:.04,Orel:.02
Tula|Tula:.96,Riaesan:.02,Orel:.02
Ryazan'|Riaesan:.85,Tambow:.13,Wladimir:.02
Smolensk|Smolensk:.93,Mohilew:.07
Bryansk|Orel:.65,Tschernigow:.3,Kaluga:.05
Orel|Orel:.95,Tula:.05
Lipetsk|Tambow:.4,Orel:.3,Woronesh:.2,Riaesan:.1
Tambov|Tambow
Penza|Pensa:.85,Saratow:.15
Mordovia|Pensa:.55,Tambow:.2,Simbirsk:.15,Nishnij:.1
Chuvash|Kasan:.75,Simbirsk:.25
Mariy-El|Kasan:.7,Wjaetka:.25,Kostroma:.05
Tatarstan|Kasan:.7,Orenburg:.2,Wjaetka:.05,Simbirsk:.05
Ul'yanovsk|Simbirsk:.9,Kasan:.05,Pensa:.05
Samara|Simbirsk:.4,Orenburg:.3,Saratow:.3
Saratov|Saratow:.95,Pensa:.05
Volgograd|Saratow:.45,Don:.45,Astrachan:.1
Astrakhan'|Astrachan
Kalmyk|Astrachan
Stavropol'|Astrachan
Krasnodar|BlackSea:.7
Rostov|Don:.85,Iekaterinoslaw:.15
Voronezh|Woronesh:.93,Tambow:.04,Don:.03
Belgorod|Kursk:.7,Woronesh:.3
Kursk|Kursk
Kirov|Wjaetka:.95,Wologda:.05
Udmurt|Wjaetka
Perm'|Perm
Sverdlovsk|Perm
Chelyabinsk|Orenburg:.8,Perm:.2
Bashkortostan|Orenburg:.97,Perm:.03
Orenburg|Orenburg
Crimea|Taurien
UKR:Chernihiv|Tschernigow
UKR:Sumy|Tschernigow:.3,Slobodsk:.35,Poltawa:.2,Kursk:.15
UKR:Poltava|Poltawa:.97,Slobodsk:.03
UKR:Kharkiv|Slobodsk:.93,Poltawa:.07
UKR:Luhans'k|Slobodsk:.35,Iekaterinoslaw:.4,Woronesh:.1,Don:.15
UKR:Donets'k|Iekaterinoslaw:.75,Slobodsk:.1,Don:.15
UKR:Dnipropetrovs'k|Iekaterinoslaw:.75,Nikolajew:.2,Poltawa:.05
UKR:Zaporizhzhya|Taurien:.65,Iekaterinoslaw:.35
UKR:Kherson|Nikolajew:.4,Taurien:.6
UKR:Mykolayiv|Nikolajew
UKR:Kirovohrad|Nikolajew:.9,Kiew:.05,Podolsk:.05
UKR:Odessa|Nikolajew:.5,Podolsk:.2,Bessarabia:.3
UKR:Cherkasy|Kiew:.8,Poltawa:.2
UKR:Kiev|Kiew:.8,Poltawa:.12,Tschernigow:.08
UKR:Zhytomyr|Wolhynien:.8,Kiew:.2
UKR:Vinnytsya|Podolsk:.8,Kiew:.2
UKR:Khmel'nyts'kyy|Podolsk:.6,Wolhynien:.4
UKR:Rivne|Wolhynien:.9,Minsk:.1
UKR:Volyn|Wolhynien:.9,Grodno:.1
UKR:Ternopil'|Wolhynien:.17,Zloczow:.15,Brzezan:.15,Tarnopol:.25,Czortkow:.25,Stanislawow:.03
UKR:L'viv|Lemberg:.1,Zolkiew:.2,Zloczow:.15,Przemysl:.12,Sambor:.2,Stry:.13,Brzezan:.1
UKR:Ivano-Frankivs'k|Stanislawow:.4,Kolomea:.3,Stry:.2,Brzezan:.1
UKR:Chernivtsi|Bukowina:.6,Bessarabia:.35,Dorohoi:.05
BLR:Brest|Grodno:.65,Minsk:.35
BLR:Grodno|Grodno:.65,Wilno:.3,Minsk:.05
BLR:Minsk|Minsk:.85,Wilno:.1,Mohilew:.05
BLR:Gomel|Minsk:.55,Mohilew:.45
BLR:Mogilev|Mohilew:.85,Minsk:.15
BLR:Vitebsk|Witebsk:.65,Mohilew:.15,Minsk:.1,Wilno:.1
LTU:Alytaus|Wilno:.6
LTU:Kauno|Wilno:.95
LTU:Klaipedos|Wilno:.5,Kurland:.05
LTU:Panevezio|Wilno
LTU:Taurages|Wilno:.8
LTU:Telšiai|Wilno
LTU:Utenos|Wilno
LTU:Vilniaus|Wilno
LTU:Šiauliai|Wilno
LVA:all|Kurland:.42,Riga:.35,Witebsk:.23
EST:Harju|Reval
EST:Hiiu|Reval
EST:Ida-Viru|Reval:.8,Petersburg:.2
EST:Järva|Reval
EST:Lääne|Reval
EST:Lääne-Viru|Reval
EST:Rapla|Reval
EST:Jõgeva|Riga:.9,Reval:.1
EST:Pärnu|Riga
EST:Põlva|Riga
EST:Saare|Riga
EST:Tartu|Riga
EST:Valga|Riga
EST:Viljandi|Riga
EST:Võru|Riga
MDA:*|Bessarabia
POL:Subcarpathian|Rzeszow:.3,Jaslo:.15,Sanok:.2,Przemysl:.1,Tarnow:.1,Zolkiew:.04
POL:Lesser Poland|Wadowice:.25,Bochnia:.17,Sandec:.2,Tarnow:.08,Jaslo:.08
POL:Silesian|Wadowice:.1"""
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
    print('governorates',sum(v for k,v in GOV.items() if k not in('Orenburg','Perm','Don','BlackSea'))/1000,'printed sum 36,400 with Cossacks and Jever 275:',(sum(v for k,v in GOV.items() if k not in('Orenburg','Perm'))+15000)/1000)
    print('Galicia',sum(GAL.values())+81271,'printed 4599631; 1798/1837 in the west',round(G98,4),'whole land',round(3611152/sum(GAL.values()),3))
    print('Wallachia country',sum(v[0] for v in WAL.values()),'printed 343478; towns',sum(v[1] for v in WAL.values()),'printed 44535')
    print('Moldavia country',sum(v[0]+v[1] for v in MOL.values()),'printed 224059; towns',sum(sum(v[2:]) for v in MOL.values()),'printed 33725')
