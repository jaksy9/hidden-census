# The counts after 1800, part 4: Europe before 1870

Step 2 of the [plan](../../../../docs/plan-timespan.md). [Part 2](../hanze/README.md) begins in 1870. This part goes nearer to 1850: 413 numbers of 1845 to 1861 for 450 regions in 22 countries, 364 of them with one number of their own.

**Nothing here changes the map.** `open_map/` still ends in 1800. These files wait for step 3.

Made on 31 December 2026 with an AI model, Claude. No historian has checked it.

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
| `divided.csv`, `covered.csv` | which part of each district lies in which region, and which part of each region lay in the old state |
| `compared.csv` | every number beside HANZE 2 in 1870 and our map of 1800 |
| [`make.py`](make.py), [`divide.py`](divide.py), [`compare.py`](compare.py) | work out the tables above. `make.py --check` says whether they are up to date |

The sources and their licences stand in [sources.csv](../sources.csv).

## Do the tables add up?

`make.py` stops if a table misses its printed total. All fit: Austria 37,129,867, Prussia 16,285,013, the Kingdom of Italy 21,777,334, France 35,783,170, Spain 15,464,340, the Kingdom of Poland 4,851,639, the Papal State 684,306. The Austrian book has six misprints: twice a wrong sum, three times a wrong number of strangers, and in the Kreis of Chrudim the districts give 2 people more than the total. The Prussian book has two. The other numbers in the row and the total show each time which one is wrong. The table of Insee has the numbers of two arrondissements swapped, which moves nobody to another department. All stand in the column `remark`.

## How the old districts were divided

When these numbers were made, we knew no map of the Austrian districts of 1857 that we may use. The [HistoGIS](https://arche.acdh.oeaw.ac.at/browser/metadata/105578) of the Austrian Academy of Sciences has the counties of 1850 and the districts of 1868. Its archive marks the files CC BY 4.0, but names borders of the project Mosaic among its sources, which only research without profit may use. jaksy9 decided on the evening of 31 December 2026 to use it and to name the Academy. The archive refuses AI programs, so he is asked to download the maps by hand. Then the districts are divided again. The numbers here do not rest on it yet. We know the town of each district, and tried two ways:

- **By town:** the whole district goes to the region where its town lies today.
- **By cells:** every cell of our map goes to the nearest of these towns, and the people of the district are spread like those of HYDE 3.5 in 1800.

**We take the middle of both.** Two tests, and they do not agree:

| Test | By town | By cells | Middle |
|---|---|---|---|
| Six units in Croatia, and Slovenia, against the statistics offices: mean miss | **2.8 %** | 10.0 % | 5.8 % |
| Growth until 1870 in HANZE, how far a region is from its country: Austria, 8 regions | 12.5 % | **7.3 %** | 9.6 % |
| Czechia, 13 regions | 4.1 % | 3.7 % | **3.5 %** |
| Hungary, 17 regions | 8.6 % | 6.7 % | **6.6 %** |

The first test has the right answer, but only seven numbers. The second has more regions, but real growth is in it too. We had seen these comparisons when we chose, so they are no blind test of the middle. The worst case in the first test is Šibenik-Knin with 19 % too few, then Krapina-Zagorje with 11 % too few. For both countries we use the numbers of the offices, not ours.

Only by town: Lombardy, Venetia, Tyrol, Carniola and the coast around Trieste, where the borders of today mostly follow the old districts, towns that were counted alone, and Prussian Kreise wholly in Germany. For the land around Gorizia we take the middle, because its town stayed in Italy and most of its villages did not. Only by cells: the Kreis of Ratibor, whose land of Hlučín is Czech today.

**Old state borders inside a region of today** follow the districts of today (powiat, raion), because the free drawing of 1897 is too rough there: it puts Kalisz and Konin into Prussia, by about 8 and 13 km. Where the border cuts a district, 13 communes (gmina) follow the pages about them in the Polish Wikipedia (Obrowo: only its place south of the Drwęca). This holds for Greater Poland, Kuyavian-Pomeranian, Silesian, Lesser Poland, Subcarpathian, L'viv and Ternopil. A Prussian or Austrian district town never lies in a district that we call Russian. Around Kraków the border still follows the drawing. Some small places stay on the wrong side or are not checked: the halves of Golub-Dobrzyń and Lubicz, and Gizałki, Kraszewice and Czajków in Greater Poland (together less than 1 % of that region).

**28 numbers are marked `estimate`.** In 26 of them the two ways differ by more than a tenth, above all in the Banat and the Bačka in Serbia, western Hungary, Burgenland, Mehedinți, and in Kaliningrad and Klaipėda. The other two are the governorates of Płock and Augustów, the second divided between Poland and Lithuania by the people of 1897.

## How well does it fit 1870?

338 of 381 groups of regions have a number in HANZE 2 in 1870. In the middle they grow by 0.5 % a year, and 327 of them lie between -0.75 % and +1.75 %. The other eleven:

- **Cities, so probably true:** Paris (2.0 %), Basel (2.4 %), Brandenburg with Berlin (2.3 %), Akershus with Oslo (1.9 %), Genoa with La Spezia and Livorno with Pisa (1.8 %).
- **The far north of Norway** (2.0 %). We did not look into it.
- **Burgenland (2.4 %) and Szabolcs-Szatmár-Bereg (2.1 %):** our numbers for 1857 are probably too low. In Burgenland the towns stayed in Hungary in 1921 and their villages did not. By town it has 165,000 people, by cells 217,000, and HANZE has 256,000 in 1870. So the Hungarian county of Vas next to it is probably too high: 197,000 in 1857 and 181,000 in 1870.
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
- **Podlachian and Alytus** are only partly here. Part 1 has the other part in 1858, 42 % of Podlachian and 61 % of Alytus.

## What is missing

- **Already on the open map,** so not repeated here: the Netherlands in 1849, Finland in 1850, and the 23 regions of Wallachia, Moldavia and the Dobruja in 1844, worked out from families.
- **The south-east:** Serbia in 1854 and Bulgaria in 1880 and 1881 are in [part 5](../eastern_1900/README.md). For Bosnia, Albania, Kosovo and North Macedonia we have nothing by region before 1895.
- **Iceland, Liechtenstein, Malta and San Marino:** for these 1870 is the first number we take.
- **The Greek islands and the north of Greece.** The Ionian Islands have 1870. The Cyclades had 138,621 people in 1852, but our region holds them together with the Dodecanese, which were Ottoman like Thessaly, Crete and the north.

## Our map of 1800 beside these counts

This section and `compared.csv` have the map as it was on 31 December 2026. **Since then, on 1 January 2027, the map was repaired twice: [Russia, Galicia and East Prussia](../../../../open_map/README.md#russia-galicia-and-east-prussia-divided-by-their-districts-since-1-january-2027), then [Slovenia, Croatia, Transylvania, Silesia, Scotland and Sweden](../../../../open_map/README.md#slovenia-croatia-transylvania-silesia-scotland-and-sweden-divided-by-their-own-old-districts-since-1-january-2027).** In the middle these numbers are 1.4 times those of our map in 1800. At least 2.5 times as many have Kaliningrad, Slovenia, six units in Croatia, the land around Sora in Frosinone, Bistrița-Năsăud, Chernivtsi, Zapadno-Bački, and the Lithuanian south-west and coast. 20 more groups of regions have at least twice as many ([compared.csv](compared.csv)). Less than three quarters have only Stereá Elláda and the Prussian part of Polish Silesia (362,000 people in 1849, 522,000 on our map in 1800). The Austrian part is low too (216,000 and 253,000), so the map probably has too many people in the whole region. The places with at least 2.5 times as many or less than three quarters are in [odd_1800.csv](../hanze/odd_1800.csv), for the repair that jaksy9 decided on 31 December 2026.

## Repeat it

```
python research/timespan/counts/before_1870/divide.py FOLDER_OF_THE_PRIVATE_DATA_SET
python research/timespan/counts/before_1870/make.py
python research/timespan/counts/before_1870/compare.py --write
python research/timespan/counts/hanze/compare.py --odd
```

All files lie in the private data set too.

Made with: code `d6bbe1d7b3e5fc71e4c5a33d00595f1c8ac94500`, private data set `adbb864df8b674a9ee1737392eb8231cd517a287`.
