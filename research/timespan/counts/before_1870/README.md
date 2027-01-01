# The counts after 1800, part 4: Europe before 1870

Step 2 of the [plan](../../../../docs/plan-timespan.md). [Part 2](../hanze/README.md) begins in 1870. This part goes nearer to 1850: 413 numbers of 1845 to 1861 for 450 regions in 22 countries, 364 of them with one number of their own.

**These numbers are on the map since 1 January 2027** ([step 3](../../../../open_map/README.md#the-years-after-1800-since-1-january-2027)). This page is from before it, and its comparisons are with the map as it was then.

Made on 31 December 2026 and 1 January 2027 with an AI model, Claude. No historian has checked it.

## What is here

| Land | Year | Numbers | Regions | What was printed |
|---|---|---|---|---|
| Austria, Hungary, Czechia, Slovakia, and parts of Italy, Poland, Romania, Serbia and Ukraine | 1857 | 106 | 106 | 1,562 districts and towns in the whole empire |
| Croatia, Slovenia | 1857 | 19 | 19 | the same census, moved to the borders of today by the statistics offices |
| Prussia east of the Oder, with the land of Hlučín | 1849 | 12 | 12 | 179 of the 335 districts (Kreise) |
| Germany | 1849 to 1853 | 13 | 13 | the other Kreise of Prussia, 30 other states, and Holstein and Lauenburg |
| Kingdom of Poland | 1851 | 4 | 11 | 5 governorates and Warsaw |
| Italy | 1861, Papal State 1853 | 65 | 86 | 193 districts and 5 delegations |
| France | 1851, Savoy and Nice 1861 | 89 | 96 | departments and arrondissements |
| Spain | 1857 | 48 | 48 | provinces |
| Switzerland, Belgium, Luxembourg | 1849 to 1851 | 35 | 39 | cantons and provinces |
| Norway, Denmark | 1845, 1850 | 19 | 23 | counties, and six parts of Denmark |
| Greece | 1852 | 3 | 3 | 9 of 10 departments, without the Cyclades |

| File | Content |
|---|---|
| `printed/` | the tables as they stand in the books, with the pages, the printed totals and notes on misprints |
| `counts.csv`, `places.csv` | the numbers by region, in the form of `open_map/`. `part` is the part of a region's people that a unit holds: less than 5 % counts as nothing and more than 95 % as all, `covered.csv` has the exact parts. `kind` is `estimate` where the borders of today cut the old districts so that the number is rough |
| `seats.csv` | the town of every Austrian and eastern Prussian district, its number in GeoNames and its region |
| `by_map.csv` | which part of each Austrian and Hungarian district lies in which region, by the maps of the Austrian Academy of Sciences |
| `divided.csv`, `covered.csv` | the same by the towns alone, for Prussia, Lombardy, Venetia and the single towns, and which part of each region lay in the old state |
| `compared.csv` | every number beside HANZE 2 in 1870 and our map of 1800 |
| [`make.py`](make.py), [`divide.py`](divide.py), [`compare.py`](compare.py), [`old_maps.py`](../old_maps.py), [`shares.py`](../shares.py) | work out the tables above. `make.py --check` says whether they are up to date |

The sources and their licences stand in [sources.csv](../sources.csv).

## Do the tables add up?

`make.py` stops if a table misses its printed total. All fit: Austria 37,129,867, Prussia 16,285,013, the Kingdom of Italy 21,777,334, France 35,783,170, Spain 15,464,340, the Kingdom of Poland 4,851,639, the Papal State 684,306. The Austrian book has six misprints: twice a wrong sum, three times a wrong number of strangers, and in the Kreis of Chrudim the districts give 2 people more than the total. The Prussian book has two. The other numbers in the row and the total show each time which one is wrong. The table of Insee has the numbers of two arrondissements swapped, which moves nobody to another department. All stand in the column `remark`.

## How the old districts were divided

**Austria-Hungary by old maps, since 1 January 2027.** [HistoGIS](https://hdl.handle.net/21.11115/0000-000C-E12A-7) of the Austrian Academy of Sciences (edited by Dückelmann, Marckhgott-Sanabria and Piechl, 2021, CC BY 4.0) has the borders of the Austrian districts of 1868 and of the Hungarian counties of 1835. It names its own sources: for the districts the data of Peter Teibenbacher's project on Austria's demographic transition (Austrian Science Fund, P 21157) and borders of the project Mosaic, which only research without profit may use, for the counties Anton Floder's map of 1835 from the Woldan Collection and, as a base map, © OpenStreetMap contributors. So jaksy9 decided on 31 December 2026 that we name the Academy, publish no border, only the part of each district in each region (`by_map.csv`), and take these parts out again if Mosaic objects. On 1 January 2027 he decided that we also use the counties and name OpenStreetMap, whose own licence (ODbL) is stricter than that of the Academy. The same holds if it objects. The archive refuses AI programs, so he downloaded the files himself. [`old_maps.py`](../old_maps.py) does the work:

1. Every cell of our map is cut into 25 points. A point lies in the region of today of the nearest place in GeoNames. In Hungary the place takes its county from the borders in geoBoundaries, because GeoNames still has an old county for some places, for example around Keszthely. The borders of Natural Earth, from which our map has its regions, are too rough for this: they put half of the villages of Šibenik-Knin into Zadar.
2. The districts of 1857 were smaller than those of the maps. So inside each old border a point goes to the nearest district town of 1857, in the Hungarian lands to the nearest town of the Kreise that have a town in this county.
3. The people of a district are spread over its points in three ways, and we take the middle: evenly over the land, like the people of HYDE 3.5 in 1800, and like the places in GeoNames. A place counts for as much land as there is for each place of its country, because the lists of some countries are longer. Inside Romania the people are spread like those of the villages of 1930.

The Academy warns that some borders of the counties were very difficult to find, for example in the east of Galicia and in parts of Transylvania. We take the counties only for the Hungarian lands.

The villages of Romania with their people of 1930 decided about step 3, because they have nothing to do with the tests below (`old_maps.py --test`):

| Way | People of a district in the wrong region | A region is off on average | At worst |
|---|---|---|---|
| Evenly over the land | 4.3 % | 3.6 % | 12 % |
| Like the people of HYDE | **3.6 %** | 3.6 % | **11 %** |
| Like the places of GeoNames | 3.8 % | 3.8 % | 18 % |
| The middle of the three, **used** | 3.7 % | **3.4 %** | 13 % |

HYDE alone is as good as the middle here. We take the middle, because HYDE is the map that ours shall be compared with, and because three ways show where a number is not safe.

**Before, we knew only the town of each district** ([`divide.py`](divide.py)). `divided.csv` still has these two ways: by town, where the whole district goes to the region of its town, and by cells, where every cell goes to the nearest town. We mostly took the middle of both. The new way beside them:

| Test | Old maps, **used now** | By town | By cells | Used before |
|---|---|---|---|---|
| Six units in Croatia, and Slovenia, against the statistics offices: mean miss (worst) | 4.0 % (8.9 %) | **2.8 %** (6.3 %) | 10.0 % (32.8 %) | 5.5 % (19.0 %) |
| Growth until 1870 in HANZE, how far a region is from its country: Austria, 8 regions | 8.3 % (13 %) | 12.5 % (37 %) | **7.3 %** (12 %) | 10.0 % (21 %) |
| Czechia, 13 regions | **2.9 %** (8 %) | 4.1 % (12 %) | 3.7 % (11 %) | 3.5 % (12 %) |
| Hungary, 17 regions | **5.1 %** (14 %) | 8.6 % (28 %) | 6.7 % (17 %) | 6.9 % (19 %) |

The maps are better than what we used before in all four tests, but not the best in each: in the first, the town alone is still closer. Only this test has the right answer, and it has seven numbers. In the others real growth is in it too. They are no blind tests: we saw them while we worked. The rule for places of different countries came last, after Bukovina and the Banat had looked wrong beside 1930. It made the first test a little worse (3.7 % before), and we kept it, because the reason for it is a good one. For Croatia and Slovenia we use the numbers of the offices, not ours.

87 of the 106 numbers of 1857 changed, 39 of them by more than 5 %, the most in Mehedinți (-32 %), Zala (+26 %), Severno-Bački (+20 %), Zapadno-Bački (-15 %), Severno-Banatski (-14 %) and Veszprém (-14 %). **Two places by hand:** Belgrade's land north of the Danube gets nobody, because it was [marsh with hardly any people until 1945](https://en.wikipedia.org/wiki/Pan%C4%8Deva%C4%8Dki_Rit), and a town that the map puts up to 4.4 km behind the border of its own land stays with its land (nine towns). **Not mended:** between large villages the nearest place can lie across a river. So 8 % of the district of Neu-Becse in the Banat (about 2,500 people) comes out in Južno-Bački, west of the Tisza.

**Only by town** are still Lombardy and Venetia, where the maps have only whole provinces, towns that were counted alone, and Prussian Kreise wholly in Germany. The Prussian Kreise east of the Oder take the middle of town and cells. Only by cells: the Kreis of Ratibor, whose land of Hlučín is Czech today.

**Old state borders inside a region of today** follow the districts of today (powiat, raion), because the free drawing of 1897 is too rough there: it puts Kalisz and Konin into Prussia, by about 8 and 13 km. Where the border cuts a district, 13 communes (gmina) follow the pages about them in the Polish Wikipedia (Obrowo: only its place south of the Drwęca). This holds for Greater Poland, Kuyavian-Pomeranian, Silesian, Lesser Poland, Subcarpathian, L'viv and Ternopil. A Prussian or Austrian district town never lies in a district that we call Russian. Around Kraków the border still follows the drawing. Some small places stay on the wrong side or are not checked: the halves of Golub-Dobrzyń and Lubicz, and Gizałki, Kraszewice and Czajków in Greater Poland (together less than 1 % of that region).

**16 numbers are marked `estimate`.** In 14 of them the ways, or the villages of 1930 and the ways, differ by more than a tenth: four regions of the Banat, the Bačka and Syrmia in Serbia, Belgrade, Mehedinți, Harghita, Bistrița-Năsăud, Burgenland, Trieste, Bratislava, and on the Prussian side Kaliningrad and Klaipėda, and Moravskoslezský with Hlučín. The other two are the governorates of Płock and Augustów, the second divided between Poland and Lithuania by the people of 1897.

## How well does it fit 1870?

338 of 381 groups of regions have a number in HANZE 2 in 1870. In the middle they grow by 0.5 % a year, and 327 of them lie between -0.75 % and +1.75 %. The other eleven:

- **Cities, so probably true:** Paris (2.0 %), Basel (2.4 %), Brandenburg with Berlin (2.3 %), Akershus with Oslo (1.9 %), Genoa with La Spezia and Livorno with Pisa (1.8 %), and Pest with Budapest (1.8 %).
- **The far north of Norway** (2.0 %). We did not look into it.
- **Burgenland (1.8 %):** our number for 1857 may still be too low: 202,000, with 256,000 in HANZE in 1870. Before the old maps it was 187,000 (2.4 % a year). Szabolcs-Szatmár-Bereg, which stood here with 2.1 %, now grows by 1.4 %, and the county of Vas no longer falls.
- **Stereá Elláda with Athens (2.5 %).** Not looked into.
- **Lubusz in Poland falls** from 628,000 in 1849 to 477,000 in 1870.

**HANZE looks doubtful in some German lands in 1870.** Beside Lubusz, Rheinland-Pfalz and Saarland have 1,795,000 people there, but 1,919,000 already around 1850 in the printed tables. A printed census of 1871 by district could settle it. We have not looked for one. Step 3 should give the older count more weight there.

## Read with care

- **Not the same kind of people everywhere.** Austria counts the civil people who were present, without soldiers. Prussia counts soldiers too, but 46,174 soldiers and members of their families outside the country are left out. Croatia's office counts residents.
- **Germany:** the borders of the small states are not those of today. Schaumburg and Schmalkalden stay in Hesse, only the parts Hachenburg and Nassau of the duchy of Nassau go to Rheinland-Pfalz, and Hohenzollern is missing in Baden-Württemberg. The year of Hamburg's number is not printed, Holstein is of 1845. The town of Forst (4,200 people) belonged to the Kreis of Sorau, so it is counted in Lubusz and not in Brandenburg. Lubusz also gets 63 % of the Kreis of Fraustadt. The part around the town had only 28,150 people in 1890, after the east with Lissa had become a Kreis of its own, and the whole 62,286 in 1871 ([German Wikipedia](https://de.wikipedia.org/wiki/Kreis_Fraustadt)). So Lubusz may be about 10,000 people too high.
- **Schleswig** (363,000 people) was one duchy on both sides of the border of today and is left out. So Schleswig-Holstein is counted to 77 %, and Syddanmark to 75 %.
- **Eupen and Malmedy** (53,356 people, Prussian then, Belgian now) are left out, so Liège is counted to 90 %.
- **Italy:** where a province of today cuts a district of 1861, the provinces share one number, for example Milano has its own but Genova and La Spezia do not. The land around San Miniato counts for Florence, a part of it lies in Pisa today.
- **The coast of Montenegro** (Kreis Cattaro, 31,209 people) was Austrian and is left out. Our region Cetinje holds it together with land of the principality around the town, which nobody counted then.
- **Kaliningrad** has 682,000 people here in 1849 and 630,000 in [part 1](../README.md) in 1846. Both are divided by us, in different ways. The new number rests on the printed book, the older one on pages of Wikipedia, so take the new one.
- **A strip of Galicia in Lublin** (Bełz, Uhnów and Rawa, about 24,000 people) is left out, because it is less than 5 % of Lublin. The Polish strips of the old counties Szepes and Árva (about 19,000) are in Lesser Poland, and Valvestino, then a part of Tyrol, is in Brescia.
- **Podlachian and Alytus** are only partly here. Part 1 has the other part in 1858, 42 % of Podlachian and 61 % of Alytus.

## What is missing

- **Already on the open map,** so not repeated here: the Netherlands in 1849, Finland in 1850, and the 23 regions of Wallachia, Moldavia and the Dobruja in 1844, worked out from families.
- **The south-east:** Serbia in 1854 and Bulgaria in 1880 and 1881 are in [part 5](../eastern_1900/README.md). For Bosnia, Albania, Kosovo and North Macedonia we have nothing by region before 1895.
- **Iceland, Liechtenstein, Malta and San Marino:** for these 1870 is the first number we take.
- **The Greek islands and the north of Greece.** The Ionian Islands have 1870. The Cyclades had 138,621 people in 1852, but our region holds them together with the Dodecanese, which were Ottoman like Thessaly, Crete and the north.

## Our map of 1800 beside these counts

`compared.csv` has the open map of version 2027.1.1.2, after the two repairs of 1 January 2027 ([the first](../../../../open_map/README.md#russia-galicia-and-east-prussia-divided-by-their-districts-since-1-january-2027), [the second](../../../../open_map/README.md#slovenia-croatia-transylvania-silesia-scotland-and-sweden-divided-by-their-own-old-districts-since-1-january-2027)). In the middle these numbers are 1.4 times those of our map in 1800. At least 2.5 times as many has only Chernivtsi, and 11 more groups of regions have at least twice as many ([compared.csv](compared.csv)). Less than three quarters has only Stereá Elláda.

**The map of 1800 still uses the older division.** Inside Austria-Hungary the repairs divide the old lands by `divided.csv`, the middle of town and cells. With `by_map.csv` 18 of 43 regions in Romania and the Balkans would move by more than 5 % around 1805, and four by more than a tenth: Severno-Bački (+20 %), Zapadno-Bački (-15 %), Severno-Banatski (-13 %) and Ličko-Senjska (+11 %). `compare.py --1805` prints them. Galicia, Bukovina and the Austrian part of Silesian would move too. The first repair also takes 88 % of the people of Suceava as Austrian (Bukovina), by HYDE. The villages of 1930 say 73 %, and `places.csv` has this now. So Suceava may be too low on our map of 1800. Nothing here changes the map, so this is left for a task of its own.

## Repeat it

```
python research/timespan/counts/before_1870/divide.py FOLDER_OF_THE_PRIVATE_DATA_SET
python research/timespan/counts/old_maps.py FOLDER_OF_THE_PRIVATE_DATA_SET
python research/timespan/counts/before_1870/make.py
python research/timespan/counts/before_1870/compare.py --write
python research/timespan/counts/hanze/compare.py --odd
```

All files lie in the private data set too.

Made with: code `f5848a0c7723fc835318ecd4c9a7b76b007edbb3`, private data set `38f4dd3ba7d9c2dbf5d68b3c431ba228f9091ff0`. `divided.csv`, `covered.csv` and `seats.csv`: code `d6bbe1d7b3e5fc71e4c5a33d00595f1c8ac94500`, private data set `adbb864df8b674a9ee1737392eb8231cd517a287`.
