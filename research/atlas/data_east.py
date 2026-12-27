KOU={'Seoul':'Seoul','Gyeonggi':'Gyeonggi,Incheon','Chungcheong':'North Chungcheong,South Chungcheong,Daejeon,Sejong','Jeolla':'North Jeolla,South Jeolla,Gwangju,Jeju','Gyeongsang':'North Gyeongsang,South Gyeongsang,Busan,Daegu,Ulsan','Gangwon':'Gangwon,Kangwŏn-do','Hwanghae':'Hwanghae-bukto,Hwanghae-namdo','Pyeongan':"P'yŏngan-bukto,P'yŏngan-namdo,P'yŏngyang,Chagang-do",'Hamgyeong':'Hamgyŏng-bukto,Hamgyŏng-namdo,Rasŏn,Ryanggang'}
KO={1432:[None,52373+8372,100790,94248,173759,29009,71897,105444,66978],1669:[194,546,595,973,1174,186,361,720,269],1678:[167,554,714,1000,1005,271,455,707,374],1717:[238,561,974,1110,1629,282,458,1078,510],1753:[174,642,931,1193,1662,391,540,1268,498],1777:[198,607,871,1190,1569,341,550,1274,639],1789:[189,642,868,1221,1591,332,568,1296,696],1807:[205,675,893,1251,1607,336,583,1306,706]}
# Russians in thousands and their share of all people in the region, 1678 1719 1782 1795 (Bruk and Kabuzan): all people = the first divided by the second
RU={'Centre, industrial':([(3880,97.0),(4535,97.7),(5795,96.5),(6106,96.2)],"Moskva,Moskovskaya,Vladimir,Ivanovo,Kaluga,Kostroma,Nizhegorod,Tver',Yaroslavl'"),
'Centre, farming':([(1700,93.4),(2805,90.6),(4726,87.9),(5241,87.4)],"Voronezh,Belgorod,Kursk,Orel,Lipetsk,Penza,Mordovia,Ryazan',Tambov,Tula,Bryansk"),
'North':([(644,92.0),(515,92.0),(689,90.9),(739,91.3)],"Arkhangel'sk,Nenets,Vologda,Karelia,Komi,Murmansk"),
'Lakes':([(900,90.0),(1051,89.4),(1830,92.0),(1916,92.1)],"City of St. Petersburg,Leningrad,Novgorod,Pskov"),
'Middle Volga':([(462,51.3),(935,59.7),(1343,64.8),(1414,63.2)],"Tatarstan,Ul'yanovsk,Chuvash,Mariy-El"),
'Lower Volga':([None,(100,33.0),(576,62.4),(899,66.7)],"Saratov,Astrakhan',Volgograd,Samara,Kalmyk"),
'North Urals':([(270,90.0),(561,90.8),(1412,84.5),(1626,84.0)],"Kirov,Udmurt,Perm',Sverdlovsk"),
'South Urals':([None,(19,10.5),(183,40.9),(253,40.2)],"Bashkortostan,Orenburg,Chelyabinsk"),
'Belarus, Lithuania and Smolensk':([(83,4.0),(165,4.5),(433,9.4),(493,9.5)],"@BLR,@LTU,Smolensk"),
'Ukraine left of the Dnieper':([None,(40,2.2),(178,5.4),(175,5.2)],"UKR:Chernihiv,UKR:Poltava,UKR:Kharkiv,UKR:Sumy"),
'New Russia and the Don':([(27,6.7),(72,15.6),(193,22.2),(308,19.1)],"UKR:Kherson,UKR:Odessa,UKR:Mykolayiv,UKR:Kirovohrad,UKR:Dnipropetrovs'k,UKR:Zaporizhzhya,UKR:Donets'k,UKR:Luhans'k,Crimea,Sevastopol,Rostov")}
# hearths in the Ottoman registers of 1520-1535 (Barkan, as printed by Todorov)
BA="""Thrace, Macedonia and southern Bulgaria | 361661 | TUR:Edirne,TUR:Kirklareli,TUR:Tekirdag,TUR:Çanakkale:.5,BGR:Plovdiv,BGR:Pazardzhik,BGR:Haskovo,BGR:Kardzhali,BGR:Smolyan,BGR:Stara Zagora,BGR:Sliven,BGR:Yambol,BGR:Burgas:.7,BGR:Blagoevgrad,BGR:Kyustendil,@MKD:.8,GRC:Anatoliki Makedonia kai Thraki,GRC:Kentriki Makedonia,GRC:Dytiki Makedonia
Northern Bulgaria, Sofia and the Dobruja | 111500 | BGR:Vidin,BGR:Montana,BGR:Vratsa,BGR:Pleven,BGR:Lovech,BGR:Gabrovo,BGR:Veliko Tarnovo,BGR:Ruse,BGR:Razgrad,BGR:Targovishte,BGR:Shumen,BGR:Silistra,BGR:Dobrich,BGR:Varna,BGR:Sofia,BGR:Grad Sofiya,BGR:Pernik,BGR:Burgas:.3,ROU:Constanta,ROU:Tulcea
Serbia | 135868 | SRB:Borski,SRB:Branicevski,SRB:Grad Beograd,SRB:Jablanicki,SRB:Kolubarski,SRB:Macvanski,SRB:Moravicki,SRB:Nišavski,SRB:Pcinjski,SRB:Pirotski,SRB:Podunavski,SRB:Pomoravski,SRB:Raški,SRB:Toplicki,SRB:Zajecarski,SRB:Zlatiborski,SRB:Šumadijski
Kosovo and Prizren | 38355 | @KOS,ALB:Kukës
Bosnia and Herzegovina | 68985 | @BIH
Albania and Ohrid | 73081 | ALB:Shkodër,ALB:Lezhë,ALB:Dibër,ALB:Durrës,ALB:Tiranë,ALB:Elbasan,ALB:Korçë,@MNE,@MKD:.2
Epirus and Aetolia | 44112 | GRC:Ipeiros,GRC:Dytiki Ellada:.6,ALB:Gjirokastër
Thessaly and central Greece | 104124 | GRC:Thessalia,GRC:Stereá Elláda,GRC:Attiki
Morea | 50841 | GRC:Peloponnisos,GRC:Dytiki Ellada:.4"""
KU="""Hokkaidō:Ezo;Aomori,Iwate,Miyagi,Fukushima:Mutsu;Akita,Yamagata:Dewa;Ibaraki:Hitachi/Shimousa;Tochigi:Shimotsuke;Gunma:Kozuke;Saitama,Tokyo:Musashi;Chiba:Shimousa/Kazusa/Awa (Boso);Kanagawa:Sagami/Musashi;Niigata:Echigo/Sado;Toyama:Etchu;Ishikawa:Kaga/Noto;Fukui:Echizen/Wakasa;Yamanashi:Kai;Nagano:Shinano;Gifu:Mino/Hida;Shizuoka:Suruga/Totomi/Izu;Aichi:Owari/Mikawa;Mie:Ise/Iga/Shima;Shiga:Omi;Kyōto:Yamashiro/Tanba/Tango;Ōsaka:Settsu/Kawachi/Izumi;Hyōgo:Harima/Tajima/Settsu/Tanba/Awaji;Nara:Yamato;Wakayama:Kii;Tottori:Inaba/Hoki;Shimane:Izumo/Iwami/Oki;Okayama:Bizen/Bitchu/Mimasaka;Hiroshima:Aki/Bingo;Yamaguchi:Suo/Nagato;Tokushima:Awa (Shikoku);Kagawa:Sanuki;Ehime:Iyo;Kōchi:Tosa;Fukuoka:Chikuzen/Chikugo/Buzen;Saga:Hizen;Nagasaki:Hizen/Iki/Tsushima;Kumamoto:Higo;Ōita:Bungo/Buzen;Miyazaki:Hyuga;Kagoshima:Satsuma/Osumi;Okinawa:Ryukyu"""

SWU={'Far North':'Norrbotten,Västerbotten','Middle North':'Gävleborg,Västernorrland,Jämtland','Western Götaland':'Västra Götaland','Skåne':'Skåne','Stockholm':'Stockholm','Värmland & Örebro':'Värmland,Orebro'}
SWS={'Göteborgs och Bohus':'Western Götaland','Skaraborg':'Western Götaland','Älvsborg':'Western Götaland','Kristianstad':'Skåne','Malmöhus':'Skåne','Stockholms stad':'Stockholm'}
IRS={'Antrim & Down':'Ulster, north-east','Armagh':'Ulster, north-east','Fermanagh':'Ulster, north-east','Londonderry':'Ulster, north-east','Tyrone':'Ulster, north-east'}
IRU={'Laois':'Laoighis','Tipperary':'North Tipperary,South Tipperary','Dublin':'Dublin,Fingal,South Dublin,Dún Laoghaire–Rathdown'}
# people counted or worked out by Hungarian researchers for old parts of the kingdom of Hungary (thousands): 1495, 1787
HU1={'Upper Hungary':('@SVK',[413.5,1974.483])}
HU2={'Transylvania':('ROU:Alba,ROU:Bistrita-Nasaud,ROU:Brasov,ROU:Cluj,ROU:Covasna,ROU:Harghita,ROU:Hunedoara,ROU:Mures,ROU:Sibiu,ROU:Salaj:.5',[454,1440.986])}
