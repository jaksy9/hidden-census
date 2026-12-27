"""Towns that lay in each old county or district of the Czech lands and of the old Kingdom of Hungary. A map cell belongs to the unit of its nearest town. '-' = land that the count leaves out."""
# Hungary 1805 (Schwartner). SK HU RO RS HR UA AT SI are today's countries
H05='''Pressburg | SK Bratislava, Pezinok, Trnava, Senec, Malacky, Galanta, Dunajská Streda, Šamorín, Modra, Veľký Meder
Neutra | SK Nitra, Nové Zámky, Topoľčany, Piešťany, Hlohovec, Šaľa, Senica, Skalica, Holíč, Nové Mesto nad Váhom, Myjava, Prievidza, Šurany
Trentschin | SK Trenčín, Žilina, Považská Bystrica, Púchov, Ilava, Čadca, Bánovce nad Bebravou, Bytča
Arva | SK Dolný Kubín, Námestovo, Trstená, Tvrdošín
Lipto | SK Liptovský Mikuláš, Ružomberok, Liptovský Hrádok
Thurocz | SK Martin, Turčianske Teplice, Vrútky
Bars | SK Levice, Zlaté Moravce, Nová Baňa, Kremnica, Žiar nad Hronom, Vráble, Želiezovce
Zolyom | SK Zvolen, Banská Bystrica, Brezno, Detva
Honth | SK Krupina, Banská Štiavnica, Šahy ; HU Szob
Neograd | SK Lučenec, Fiľakovo, Poltár ; HU Salgótarján, Balassagyarmat, Rétság, Szécsény
Gömör | SK Rimavská Sobota, Rožňava, Revúca, Tornaľa, Hnúšťa ; HU Putnok
Torna | SK Turňa nad Bodvou ; HU Perkupa
Abaujvar | SK Košice, Moldava nad Bodvou ; HU Gönc, Encs, Szikszó
Zemplin | SK Michalovce, Trebišov, Humenné, Vranov nad Topľou, Snina, Stropkov, Medzilaborce ; HU Sátoraljaújhely, Sárospatak, Szerencs, Tokaj
Saros | SK Prešov, Bardejov, Sabinov, Svidník, Giraltovce, Lipany
Zips | SK Levoča, Kežmarok, Poprad, Spišská Nová Ves, Gelnica, Krompachy, Stará Ľubovňa
Unghvar | UA Uzhhorod, Perechyn, Velykyy Bereznyy ; SK Sobrance, Veľké Kapušany
Beregh | UA Mukacheve, Berehove, Svalyava, Volovets ; HU Vásárosnamény
Ugocsa | UA Vynohradiv ; RO Halmeu
Marmaros | UA Khust, Tyachiv, Rakhiv, Mizhhirya ; RO Sighetu Marmaţiei, Vişeu de Sus, Borşa
Szathmar | RO Satu Mare, Carei, Baia Mare, Negreşti-Oaş ; HU Mátészalka, Fehérgyarmat
Szabolcs | HU Nyíregyháza, Kisvárda, Nyírbátor, Tiszavasvári, Nagykálló, Záhony, Püspökladány, Polgár, Nádudvar
Haiduken | HU Hajdúböszörmény, Hajdúnánás, Hajdúszoboszló, Hajdúdorog, Hajdúhadház
Borsod | HU Miskolc, Kazincbarcika, Ózd, Mezőkövesd, Edelény, Szendrő, Tiszaújváros
Heves | HU Eger, Gyöngyös, Hatvan, Heves, Füzesabony, Pásztó, Pétervására, Tiszafüred, Szolnok, Törökszentmiklós, Mezőtúr
Jazygien und Cumanien | HU Jászberény, Jászapáti, Jászárokszállás, Karcag, Kisújszállás, Túrkeve, Kunhegyes, Kiskunfélegyháza, Kiskunhalas, Kunszentmiklós, Szabadszállás, Kunszentmárton
Pest | HU Budapest, Vác, Cegléd, Nagykőrös, Kecskemét, Monor, Gödöllő, Aszód, Szentendre, Nagykáta, Ráckeve, Budaörs, Pilisvörösvár, Kalocsa, Kiskőrös, Solt, Dunavecse
Gran | HU Esztergom, Dorog ; SK Štúrovo
Komorn | HU Komárom, Tatabánya, Tata, Kisbér ; SK Komárno, Kolárovo, Hurbanovo
Raab | HU Győr, Tét, Pannonhalma
Wieselburg | HU Mosonmagyaróvár, Hegyeshalom ; AT Neusiedl am See, Gols
Oedenburg | HU Sopron, Kapuvár, Csorna ; AT Eisenstadt, Mattersburg, Oberpullendorf
Eisenburg | HU Szombathely, Kőszeg, Sárvár, Körmend, Szentgotthárd, Celldömölk, Vasvár ; AT Oberwart, Güssing, Jennersdorf ; SI Murska Sobota
Szala | HU Zalaegerszeg, Nagykanizsa, Keszthely, Lenti, Tapolca, Sümeg, Letenye, Balatonfüred ; HR Čakovec ; SI Lendava
Veszprim | HU Veszprém, Pápa, Zirc, Devecser, Ajka, Várpalota, Enying, Siófok
Stuhlweissenburg | HU Székesfehérvár, Dunaújváros, Bicske, Mór, Sárbogárd, Ercsi, Adony
Tolna | HU Szekszárd, Paks, Dombóvár, Bonyhád, Tamási, Dunaföldvár, Simontornya
Baranya | HU Pécs, Mohács, Siklós, Komló, Sásd ; HR Beli Manastir
Sümegh | HU Kaposvár, Nagyatád, Marcali, Barcs, Szigetvár, Csurgó, Lengyeltóti, Tab, Balatonboglár
Bacs | HU Baja, Bácsalmás ; RS Subotica, Sombor, Novi Sad, Apatin, Bačka Palanka, Odžaci, Kula, Vrbas, Bečej, Senta, Kanjiža, Bačka Topola, Temerin
Csongrad | HU Szeged, Szentes, Csongrád, Hódmezővásárhely, Kistelek, Mindszent
Csanad | HU Makó, Mezőkovácsháza, Battonya, Tótkomlós, Mezőhegyes ; RO Nădlac
Bekes | HU Békéscsaba, Gyula, Orosháza, Szarvas, Szeghalom, Békés, Mezőberény, Gyomaendrőd
Arad | RO Arad, Ineu, Chişineu-Criş, Pâncota, Sebiş, Curtici, Pecica
Bihar | RO Oradea, Salonta, Marghita, Beiuş, Aleşd, Valea lui Mihai, Ştei ; HU Debrecen, Berettyóújfalu, Biharkeresztes, Derecske, Létavértes, Sarkad
Temesvar | RO Timişoara, Lipova, Buziaş, Gătaia, Deta, Ciacova ; RS Vršac
Torontal | RS Zrenjanin, Kikinda, Novi Bečej, Žitište, Sečanj ; RO Sânnicolau Mare, Jimbolia
Krasso | RO Lugoj, Oraviţa, Reşiţa, Făget, Bocşa, Recaş
Verőcze | HR Osijek, Virovitica, Đakovo, Našice, Donji Miholjac, Valpovo, Slatina, Orahovica
Posega | HR Požega, Pakrac, Kutjevo, Pleternica
Sirmien | HR Vukovar, Ilok ; RS Ruma, Irig, Šid, Beočin
- | RS Pančevo, Kovin, Bela Crkva, Alibunar, Opovo, Sremska Mitrovica, Stara Pazova, Inđija, Zemun, Petrovaradin, Šabac, Beograd, Smederevo, Požarevac, Kladovo, Obrenovac, Ub, Loznica ; HR Slavonski Brod, Nova Gradiška, Novska, Vinkovci, Županja, Bjelovar, Koprivnica, Varaždin, Ludbreg, Daruvar, Garešnica, Kutina, Zagreb, Križevci ; RO Caransebeş, Orşova, Moldova Nouă, Băile Herculane, Zalău, Tăşnad, Cehu Silvaniei, Jibou, Şimleu Silvaniei, Baia de Criş, Brad, Deva, Hunedoara, Haţeg, Huedin, Cluj-Napoca, Dej, Târgu Lăpuş, Beclean, Năsăud, Câmpeni, Drobeta-Turnu Severin, Baia de Aramă, Vatra Dornei ; BA Brčko, Bijeljina, Orašje, Gradačac, Derventa, Modriča, Odžak, Prnjavor, Bosanska Gradiška, Kozarska Dubica, Prijedor ; AT Hainburg an der Donau, Gänserndorf, Marchegg, Zistersdorf, Poysdorf, Mistelbach, Vienna, Baden, Neunkirchen, Graz, Bad Radkersburg, Gleisdorf, Leibnitz, Friedberg, Bruck an der Leitha, Hartberg, Wiener Neustadt, Fürstenfeld, Feldbach ; SI Ljutomer, Ormož, Maribor, Ptuj, Celje, Rogaška Slatina, Gornja Radgona ; UA Skole, Yaremche, Verkhovyna, Turka'''
# Hungary 1495 (Kubinyi 1996): differences to 1805
X95={'Bács':'HU Baja ; RS Sombor, Subotica','Pest':'HU Vác, Cegléd, Nagykőrös, Kecskemét, Monor, Gödöllő, Aszód, Nagykáta','Pilis':'HU Budapest, Szentendre, Budaörs, Pilisvörösvár','Solt':'HU Kalocsa, Kiskőrös, Solt, Dunavecse','Fejér':'HU Székesfehérvár, Dunaújváros, Bicske, Mór, Sárbogárd, Ercsi, Adony, Ráckeve','Heves':'HU Eger, Gyöngyös, Hatvan, Heves, Füzesabony, Pásztó, Pétervására, Tiszafüred','Külső-Szolnok':'HU Szolnok, Törökszentmiklós, Mezőtúr',
'Szabolcs':'HU Nyíregyháza, Kisvárda, Nyírbátor, Tiszavasvári, Nagykálló, Záhony, Püspökladány, Polgár, Nádudvar, Hajdúböszörmény, Hajdúnánás, Hajdúszoboszló, Hajdúdorog, Hajdúhadház',
'Bodrog':'HU Bácsalmás ; RS Apatin, Sombor, Subotica','Bács':'HU Baja ; RS Novi Sad, Bačka Palanka, Odžaci, Kula, Vrbas, Bečej, Bačka Topola, Temerin','Csanád':'HU Makó, Mezőkovácsháza, Battonya, Tótkomlós, Mezőhegyes, Hódmezővásárhely ; RO Nădlac, Sânnicolau Mare ; RS Kikinda, Senta, Kanjiža','Csongrád':'HU Szeged, Szentes, Csongrád, Kistelek, Mindszent',
'Arad':'RO Arad, Lipova, Pecica, Curtici','Zaránd':'RO Ineu, Chişineu-Criş, Pâncota, Sebiş, Brad, Baia de Criş ; HU Gyula','Békés':'HU Békéscsaba, Orosháza, Szarvas, Szeghalom, Békés, Mezőberény, Gyomaendrőd',
'Közép-Szolnok':'RO Zalău, Tăşnad, Cehu Silvaniei','Kraszna':'RO Şimleu Silvaniei','Temes':'RO Timişoara, Buziaş, Gătaia, Deta, Ciacova, Jimbolia, Recaş ; RS Vršac, Sečanj','Torontál':'RS Zrenjanin, Novi Bečej, Žitište','Keve':'RS Pančevo, Kovin, Bela Crkva, Alibunar, Opovo','Krassó':'RO Oraviţa, Reşiţa, Făget, Bocşa, Moldova Nouă','Szörény':'RO Caransebeş, Lugoj, Orşova, Băile Herculane',
'Baranya':'HU Pécs, Mohács, Siklós, Komló, Sásd ; HR Beli Manastir, Valpovo, Donji Miholjac','Valkó':'HR Vukovar, Vinkovci, Đakovo, Županja, Osijek, Našice, Ilok','Szerém':'RS Ruma, Irig, Šid, Beočin, Sremska Mitrovica, Stara Pazova, Inđija, Zemun, Petrovaradin','Pozsega':'HR Požega, Kutjevo, Pleternica, Slavonski Brod, Nova Gradiška',
'Körös':'HR Križevci, Koprivnica, Bjelovar, Čazma, Garešnica, Daruvar, Slatina, Orahovica, Pakrac, Kutina, Đurđevac, Novska','Verőce':'HR Virovitica','Varasd':'HR Varaždin, Krapina, Ludbreg, Ivanec','Zágráb':'HR Zagreb, Velika Gorica, Sisak, Jastrebarsko, Samobor, Petrinja, Glina, Karlovac',
'Belső-Szolnok':'RO Dej, Beclean, Târgu Lăpuş','Doboka':'RO Gherla, Hida, Jibou','Kolozs':'RO Cluj-Napoca, Huedin, Teaca, Sărmaşu','Torda':'RO Turda, Câmpia Turzii, Reghin, Luduş','Küküllő':'RO Târnăveni, Dumbrăveni, Iernut','Fehér':'RO Alba Iulia, Aiud, Blaj, Abrud, Făgăraş, Zlatna, Câmpeni','Hunyad':'RO Deva, Hunedoara, Haţeg, Petroşani','Szászföld':'RO Sibiu, Braşov, Sighişoara, Mediaş, Bistriţa, Sebeş, Orăştie, Rupea, Cisnădie, Codlea, Agnita, Năsăud, Rodna','Székelyföld':'RO Târgu Mureş, Miercurea-Ciuc, Gheorgheni, Odorheiu Secuiesc, Sfântu Gheorghe, Târgu Secuiesc, Covasna, Sovata, Topliţa, Baraolt',
'-':'RS Šabac, Beograd, Smederevo, Požarevac, Kladovo, Obrenovac, Ub, Loznica ; HR Ogulin, Duga Resa, Dvor, Zabok ; RO Drobeta-Turnu Severin, Baia de Aramă, Vatra Dornei, Târgu Jiu, Râmnicu Vâlcea, Curtea de Argeş, Câmpulung, Sinaia, Nehoiu, Piatra Neamţ, Bicaz, Comăneşti, Oneşti, Câmpulung Moldovenesc, Focşani ; BA Brčko, Bijeljina, Orašje, Gradačac, Derventa, Modriča, Odžak, Prnjavor, Bosanska Gradiška, Kozarska Dubica, Prijedor, Velika Kladuša ; AT Hainburg an der Donau, Gänserndorf, Marchegg, Zistersdorf, Poysdorf, Mistelbach, Vienna, Baden, Neunkirchen, Graz, Bad Radkersburg, Gleisdorf, Leibnitz, Friedberg, Bruck an der Leitha, Hartberg, Wiener Neustadt, Fürstenfeld, Feldbach ; SI Ljutomer, Ormož, Maribor, Ptuj, Celje, Rogaška Slatina, Gornja Radgona, Brežice, Metlika ; UA Skole, Yaremche, Verkhovyna, Turka'}
N95={'Pressburg':'Pozsony','Neutra':'Nyitra','Trentschin':'Trencsén','Arva':'Árva','Lipto':'Liptó','Thurocz':'Turóc','Bars':'Bars','Zolyom':'Zólyom','Honth':'Hont','Neograd':'Nógrád','Gömör':'Gömör','Torna':'Torna','Abaujvar':'Abaúj','Zemplin':'Zemplén','Saros':'Sáros','Zips':'Szepes','Unghvar':'Ung','Beregh':'Bereg','Ugocsa':'Ugocsa','Marmaros':'Máramaros','Szathmar':'Szatmár','Borsod':'Borsod','Jazygien und Cumanien':'Jászkunság','Gran':'Esztergom','Komorn':'Komárom','Raab':'Győr','Wieselburg':'Moson','Oedenburg':'Sopron','Eisenburg':'Vas','Szala':'Zala','Veszprim':'Veszprém','Tolna':'Tolna','Sümegh':'Somogy','Bihar':'Bihar'}
# Bohemia 1820 (Ponfikl 1822), Moravia 1775 (Schwoy 1793/94), Austrian Silesia
B20='''Beraun | CZ Beroun, Příbram, Dobříš, Hořovice, Sedlčany, Votice, Benešov, Neveklov
Bidschow | CZ Jičín, Nový Bydžov, Hořice, Vrchlabí, Nová Paka, Chlumec nad Cidlinou, Jilemnice, Poděbrady
Budweis | CZ České Budějovice, Český Krumlov, Třeboň, Trhové Sviny, Kaplice, Týn nad Vltavou, Nové Hrady, Vyšší Brod
Bunzlau | CZ Mladá Boleslav, Liberec, Jablonec nad Nisou, Turnov, Nymburk, Mnichovo Hradiště, Frýdlant, Semily, Bělá pod Bezdězem, Benátky nad Jizerou, Mimoň
Chrudim | CZ Chrudim, Pardubice, Litomyšl, Hlinsko, Polička, Vysoké Mýto, Přelouč, Česká Třebová, Lanškroun, Ústí nad Orlicí, Skuteč
Czaslau | CZ Čáslav, Kutná Hora, Havlíčkův Brod, Golčův Jeníkov, Humpolec, Ledeč nad Sázavou, Chotěboř, Polná
Elbogen | CZ Sokolov, Karlovy Vary, Cheb, Aš, Kraslice, Nejdek, Jáchymov, Ostrov, Loket, Teplá, Františkovy Lázně
Kaurzim and Prague | CZ Prague, Kouřim, Kolín, Český Brod, Říčany, Brandýs nad Labem-Stará Boleslav, Mělník, Vlašim
Klattau | CZ Klatovy, Domažlice, Horšovský Týn, Bělá nad Radbuzou, Nýrsko, Přeštice
Königgrätz | CZ Hradec Králové, Náchod, Trutnov, Rychnov nad Kněžnou, Dobruška, Broumov, Jaroměř, Dvůr Králové nad Labem, Žamberk, Kostelec nad Orlicí, Králíky
Leitmeritz | CZ Litoměřice, Ústí nad Labem, Teplice, Děčín, Česká Lípa, Rumburk, Varnsdorf, Lovosice, Roudnice nad Labem, Bílina, Duchcov, Štětí
Pilsen | CZ Pilsen, Rokycany, Stříbro, Tachov, Kralovice, Planá, Mariánské Lázně, Nýřany
Prachin | CZ Písek, Strakonice, Sušice, Prachatice, Vimperk, Blatná, Vodňany, Horažďovice, Březnice, Volary, Rožmitál pod Třemšínem
Rakonitz | CZ Rakovník, Slaný, Kladno, Kralupy nad Vltavou, Nové Strašecí, Unhošť, Velvary
Saaz | CZ Žatec, Chomutov, Kadaň, Louny, Podbořany, Most, Jirkov
Tabor | CZ Tábor, Jindřichův Hradec, Pelhřimov, Soběslav, Kamenice nad Lipou, Mladá Vožice, Pacov, Nová Bystřice, Počátky, Bechyně
Olmütz | CZ Olomouc, Šternberk, Šumperk, Zábřeh, Moravská Třebová, Litovel, Prostějov, Uničov, Rýmařov, Mohelnice, Konice
Brünn | CZ Brno, Vyškov, Boskovice, Blansko, Slavkov u Brna, Rosice, Břeclav, Hustopeče, Mikulov, Židlochovice, Tišnov
Hradisch | CZ Uherské Hradiště, Uherský Brod, Zlín, Veselí nad Moravou, Kyjov, Hodonín, Strážnice, Napajedla, Valašské Klobouky, Vizovice
Prerau | CZ Přerov, Nový Jičín, Valašské Meziříčí, Frenštát pod Radhoštěm, Příbor, Hranice, Lipník nad Bečvou, Ostrava, Rožnov pod Radhoštěm, Kroměříž, Kopřivnice, Fulnek, Vsetín, Holešov
Znaim | CZ Znojmo, Moravský Krumlov, Moravské Budějovice, Hrotovice, Jemnice, Miroslav
Iglau | CZ Jihlava, Třebíč, Telč, Velké Meziříčí, Žďár nad Sázavou, Nové Město na Moravě, Dačice, Bystřice nad Pernštejnem
Austrian Silesia | CZ Opava, Krnov, Bruntál, Jeseník, Vidnava, Vítkov, Bílovec, Karviná, Třinec, Český Těšín, Bohumín, Jablunkov, Havířov, Orlová, Frýdek-Místek ; PL Cieszyn, Bielsko-Biala, Skoczów, Strumień
- | CZ Hlučín ; PL Wałbrzych, Kamienna Góra, Jelenia Góra, Zgorzelec, Bogatynia, Kowary, Karpacz, Szklarska Poręba, Lubań, Świeradów-Zdrój, Mieroszów, Nowa Ruda, Kudowa-Zdrój, Bystrzyca Kłodzka, Międzylesie, Lądek-Zdrój, Świdnica, Bolesławiec, Dzierżoniów, Paczków, Głuchołazy, Opole, Katowice, Rybnik, Wodzisław Śląski, Kędzierzyn-Koźle, Racibórz, Głubczyce, Prudnik, Jastrzębie Zdrój, Pszczyna, Żywiec, Oświęcim, Nysa, Kłodzko'''
# salt census of Bohemia in 1702: people over ten years old in the old districts; the districts of 1820 that make them up
S1702={'Boleslav':(95612,['Bunzlau']),'Litoměřice':(119769,['Leitmeritz']),'Žatec and Loket':(83577+23934,['Saaz','Elbogen']),'Bechyně':(124712,['Budweis','Tabor']),'Čáslav':(58931,['Czaslau']),'Chrudim':(73526,['Chrudim']),'Hradec':(164265,['Königgrätz','Bidschow']),'Rakovník and Slaný':(14741+32789,['Rakonitz']),'Podbrdsko and Vltava':(23747+16709,['Beraun']),'Plzeň':(106626,['Pilsen','Klattau']),'Kouřim':(48516,['Kaurzim'])}
BOH1820={'Beraun':146692,'Bidschow':215895,'Budweis':179319,'Bunzlau':344913,'Chrudim':261130,'Czaslau':201484,'Elbogen':200106,'Kaurzim and Prague':163847+81388,'Klattau':150308,'Königgrätz':282021,'Leitmeritz':311906,'Pilsen':177947,'Prachin':226442,'Rakonitz':143245,'Saaz':119743,'Tabor':172955}   # printed total 3,379,341
MOR1775={'Olmütz':295197,'Brünn':265590,'Hradisch':177264,'Prerau':197562,'Znaim':113781,'Iglau':85544}   # printed total 1,134,674
