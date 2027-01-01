# The counts after 1800, part 5: eastern and south-eastern Europe near 1900

Step 2 of the [plan](../../../../docs/plan-timespan.md). [HANZE 2](../../README.md#what-hanze-really-counted) has no real counts by region here before 1920 or 1930: it moves one later census back with one growth rate. So this part goes to the printed censuses of the time: 186 numbers for 186 regions. 129 regions have a number of their own, the other 57 share an estimate for a whole province or country with their neighbours.

**These numbers are on the map since 1 January 2027** ([step 3](../../../../open_map/README.md#the-years-after-1800-since-1-january-2027)). This page is from before it, and its comparisons are with the map as it was then.

Made on 31 December 2026 and 1 January 2027 with an AI model, Claude. No historian has checked it.

## What is here

| Land | Year | Numbers | Estimates | What was printed |
|---|---|---|---|---|
| Kingdom of Romania | 1899 | 25 | 3 | 32 districts |
| Transylvania, the Banat, Vojvodina, Transcarpathia | 1900 | 26 | 14 | 63 counties and 26 towns of Hungary, and Syrmia |
| Bulgaria | 1900 | 28 | 27 | 12 departments |
| Bulgaria and Eastern Rumelia | 1881, 1880 | 28 | 28 | 14 districts and 6 departments |
| Serbia | 1900 | 17 | 7 | 81 districts (srez) and Belgrade |
| Serbia | 1854 | 13 | 13 | 17 districts and Belgrade |
| Galicia (now Poland and Ukraine) | 1900 | 6 | 1 | 80 districts |
| Austrian Silesia, its Polish part | 1900 | 1 | 0 | 12 districts, and five places in Freistadt |
| Kingdom of Poland | 1897 | 9 | 4 | 77 districts |
| Bosnia and Herzegovina | 1895 | 15 | 6 | 52 districts, 3 of them cities |
| Provinces of the Ottoman Empire | printed 1904 | 8 | 8 | one estimate for each province: Kosovo, Albania, North Macedonia, northern Greece, Thrace, Istanbul |
| Montenegro | printed 1904 | 1 | 1 | one number |
| Bukovina, Bolzano, Trento, Trieste, Gorizia | 1900 | 6 | 3 | Austrian lands, and the districts of Tyrol |
| Crete, Arta, Cyclades | 1900, 1907 | 3 | 0 | departments |

| File | Content |
|---|---|
| `printed/` | the tables as they stand in the books, with the pages, the printed totals and notes on misprints. `hungary_borders.csv` is no old table: it says how much of each old county of Hungary lies in which country of today, after the English Wikipedia |
| `counts.csv`, `places.csv` | the numbers by region, in the form of `open_map/`. `part` is the part of a region's people that a unit holds: less than 5 % counts as nothing, more than 95 % as all |
| `seats.csv` | which towns stand for which old district, with their numbers in GeoNames: 997 rows, 891 places. For 16 Serbian districts it is a landscape or a mountain instead of a town |
| `by_map.csv` | which part of each district of Galicia, Austrian Silesia and Tyrol lies in which region, by the maps of the Austrian Academy of Sciences |
| `divided.csv`, `covered.csv` | the same for all other districts, and which part of each region lay in the old land |
| `romania_villages.csv` | 8,588 villages and towns of 1930 (and one mountain district) with their county of then and now. The towns, that district, 19 villages of Herța and 34 others have their printed numbers, copied by hand. The other numbers are only weights: read by a program, then scaled |
| `serbia_places.csv`, `serbia_parts.csv` | the 81 Serbian districts: where they stand on the printed map, and which part of them lies in which region |
| `compared.csv` | every number beside HANZE 2 in 1930 and our map of 1800 |
| [`make.py`](make.py), [`old_maps.py`](../old_maps.py), [`divide.py`](divide.py), [`romania.py`](romania.py), [`serbia_map.py`](serbia_map.py), [`compare.py`](compare.py) | work out the tables above. `make.py --check` says whether they are up to date |

The sources and their licences stand in [sources.csv](../sources.csv).

## Do the tables add up?

`make.py` stops if a table misses its printed total. These fit: Romania 5,956,690, Bulgaria 3,744,283, Bosnia 1,591,036 (each of the six Kreise too, people and land), Serbia 2,492,882, Crete 310,362, Austrian Silesia 680,422 (and its land), all nine governorates of the Kingdom of Poland (8,819,340; the tenth, Suwałki, is in [part 1](../README.md)), and Hungary by its seven parts. Five tables in three books are wrong by themselves, and we read every digit of them twice:

| Table | The rows give | The book prints |
|---|---|---|
| Hungary 1900 | 16,799,300 | 16,838,255. Fiume has a dash instead of a number, that is the whole difference |
| Galicia 1900 | 7,315,489 | 7,315,939 |
| Tyrol 1900 | 852,742 | 852,712 |
| Principality of Bulgaria 1881 | 2,004,023 | 2,007,919 |
| Eastern Rumelia 1880 | 815,513 | 815,946. A footnote says that some numbers were corrected later |

The Polish districts of 1897 were read on [Demoscope](https://www.demoscope.ru/weekly/ssp/rus_gub_97.php) and compared with the print of 1905. All 77 districts and 9 totals are the same there: a program found 70 of them in the text of the scan, and we read the other 16 on the pictures of the pages.

## How the old districts were divided

There are four ways here:

- **Galicia, Austrian Silesia and Tyrol 1900, since 1 January 2027:** by the old borders of their districts in HistoGIS of the Austrian Academy of Sciences, as [part 4](../before_1870/README.md#how-the-old-districts-were-divided) explains ([`old_maps.py`](../old_maps.py)). Only the parts are here (`by_map.csv`), no border. HistoGIS has no counties of Hungary after 1876. The land of Galicia's 80 districts on the map is 4.4 % off the printed areas on average. For Tyrol we take the map of 1908 and for Silesia that of 1907, because the printed tables have the districts of these years. One district is divided by its villages instead: Freistadt (Fryštát) had its mines in the Czech part, so by the land a fifth of its people would be Polish. Its five Polish places (four municipalities and the Polish half of Marklowice) had 6,308 of its 135,115 people in 1900 (`freistadt_1900.csv`, from the Polish Wikipedia, which names the official book of places of that census; we could not open the book itself).
- **Serbia 1900:** the census has a drawing of its 81 districts. The script bends it onto the borders of today until all 51 towns that we know lie in their district, and then moves the borders until every district has its printed area.
- **Kingdom of Romania 1899:** its districts kept nearly the same borders until 1930, and the census of 1930 lists every village. We found 8,588 towns and villages and their county of today. The program misreads some numbers, so they only serve as weights, and are corrected as the next paragraph says.
- **All others:** every cell of our map goes to the district with the nearest town. A city that was counted apart first gets the cells around it, as many as its printed area fills, and its people go to its region whole. Then districts that come out too small grow and those too large shrink, until each has about its printed area. The people of a district are spread like those of HYDE 3.5 in 1800, inside Romania like those of the villages of 1930. The districts of Bulgaria in 1881 and Serbia in 1854 and the Ottoman provinces have no good areas, so there the nearest town decides alone.

**The counties of Hungary stop at the borders of today.** For 13 counties that a border cuts, the English Wikipedia says how much of their land lies in which country (`hungary_borders.csv`). Each part is treated like a district of its own: the smaller parts get this area, and the largest gets what is then left of the area printed in 1908. Wikipedia names no source, but its parts add up to the areas of 1908 within 0.7 %. All other counties stay in the one country where they lie. Before that, 24 % of the people of the county of Arad came out in Hungary, although only 4 % of its land lies there. Now it is 7 %.

Zemplén, Pest and Jász-Nagykun-Szolnok are still divided by their towns alone, because the counties around them are not in our list. They lie in Slovakia and Hungary, so they are in none of these numbers. Krassó-Szörény counts as Romanian, although two of its villages are in Serbia today.

**Two corrections with better known numbers.** HYDE's people and the villages alone were not good enough in two places:

- **Vojvodina and the Banat.** Two rivers are its borders: the Tisza towards the Bačka, and the Mureș towards the counties of Csanád and Arad. So no county of these lands gets land on the other side. The course of the Mureș is from Natural Earth, moved 1.7 km to the south, because it is drawn a little too far north: so only 3 villages lie on the wrong side instead of 11. And with HYDE's people too much of the Banat came out in Romania (662,000 in Timiș in 1900, against 560,000 in 1930) and too much of the Bačka in its south. So the counties of Temes, Torontál and Bács-Bodrog give every region in Serbia the same part of the Banat or the Bačka as the smaller districts did in 1857 ([part 4](../before_1870/README.md)). The cities that were counted apart are left aside, because we know their people in both years. Timiș now has 602,000, so it may still be too high, and the Serbian Banat too low.
- **Romania.** The villages of 1930, as the program read them, miss the people of the regions of today in 1930 by 4.3 % on average, and Satu Mare (-21 %), Maramureș (+19 %), Călărași (-17 %) and Mureș (+12 %) by more than a tenth, because some villages were missed or misread. In the first line of a district the program sometimes took a number of the whole district for the village. So it now checks every number above 3,000 against the men and women beside it, drops it where they do not fit, and 34 villages were copied by hand (`romania_villages_1930.csv`). Nine of them lie around Orșova. Until 1 January 2027 they were missing, because they are more than 115 km away from their county town, and the program looked no farther. HANZE 2 has real counts for 1930. So the villages of each county are scaled in each region until every county and every region has its number of 1930 (the largest miss left is 0.3 %). The towns, that mountain district and the villages copied by hand keep their printed numbers. Constanța is left as it was, because counties that are Bulgarian today reach into it.

**When a number is an `estimate`:** when the step with the areas changes it by more than a tenth, when less than half of it comes from districts that lie mostly inside the region, or when the book itself only estimates. That is so for 115 of the 186 numbers. With the old maps it is where the three ways of `old_maps.py` differ by more than a tenth. Bulgaria in 1900 has 12 large departments for 28 regions (26 of today's Bulgaria and 2 in Serbia), so nearly all its numbers rest on where HYDE puts the people.

## How good is it?

**One test with the right answer, for the way with towns and areas.** HANZE has a real census of 1900 for four regions of Hungary that such counties fill:

| Region | HANZE 1900 | With the areas | Only the nearest town |
|---|---|---|---|
| Hajdú-Bihar | 364,908 | +1.1 % | -9.1 % |
| Szabolcs-Szatmár-Bereg | 384,060 | -1.1 % | +9.3 % |
| Békés | 389,095 | +0.9 % | -6.1 % |
| Csongrád | 363,821 | -6.0 % | -0.2 % |
| Mean miss | | **2.3 %** | 6.2 % |

Four regions on a plain are a small test, and it is not a blind one, because we saw it each time we changed the way. With the cities set apart from their counties the mean miss was 3.3 %, with the Tisza as a border 4.4 %, with the borders of today 2.3 %, and with the Mureș 2.4 %. Since the parts of 1857 are new it is 2.3 %. So the Mureș did not make the test better. It stays, because it really was the border and the villages of 1930 confirm it. In Csongrád our way misses most, and the nearest town alone is better: 21 % of the old county of Csongrád comes out in two neighbours, where some counties get no area here. And part of the good result in Hajdú-Bihar is luck: the county of Jász-Nagykun-Szolnok, which gets no area here, gives it about 27,000 people. In the mountains, where no such number is known, the miss may be larger.

**Growth until 1930.** 73 regions or groups have a number in HANZE 2 in 1930. In the middle they grow by 0.9 % a year. Five grow by more than 1.8 %: Bucharest with Ilfov, Belgrade and Sofia as capitals, Constanța, and Lovech, which is an estimate. Timiș (-0.2 %) and Caraș-Severin (0.0 %) in the Banat did not grow. In both the numbers grew by 0.7 % a year from 1857 to 1900, so that turn is large, and part of it may be our way of dividing. Hunedoara is a similar case (215,126 people in 1857, 312,718 in 1900 and 319,925 in 1930), and Covasna the opposite one (127,031, 125,144 and 152,564). For Romania this is no test of the borders any more, because the villages were scaled to 1930.

## Read with care

- **The Ottoman provinces are estimates of the time, not counts,** and the almanac does not say of which year. Kosovo's 30 regions share one number with parts of Serbia, Montenegro, Albania, Bulgaria and North Macedonia. Which part of a region lay in which province follows the nearest town.
- **Istanbul** is the European side only. It gets the part that this side had of the province in 1927.
- **Bosnia:** the numbers include 22,944 soldiers, each in the district that counted them.
- **Bulgaria in 1881:** the 14 districts are those of 23 August 1882. The book gives them the people of 1 January 1881.
- **Serbia in 1854** is rounded in the book, and the border of then, south of Aleksinac and Kruševac, follows the nearest town.
- **Bukovina** is divided like its people in 1930, Gorizia like its people in 1857, and the Serbian part of Syrmia (without our region Vukovar, by HANZE 1900) like its people in 1857.
- **The almanac of 1902** has 888 people more for Serbia than the census book. We take the book.
- **Trieste** is the city with its land in the borders of then (178,599 people), and the villages of Görz and Istria that lie in the province of today, by their part in 1857 (16,207 people).
- **Left out,** because they are less than 5 % of the people of a region of today: 20,411 of Herța in Chernivtsi (Ukrainian today, then in the Romanian district of Dorohoi), 34,056 of the Russian strip in Subcarpathian, 5,835 of the Bulgarian strip in Blagoevgrad in 1900 and 4,077 in 1881, 1,323 in Toplicki in 1854, and 40,308 of Galicia in Lublin (around Rawa Ruska and Sokal). Near 1900 these regions have a number from another table. In 1881 and 1854 Blagoevgrad and Toplicki have none. `make.py` prints this list. Two more strips are missing: the Polish part of the Hungarian counties Szepes and Árva in Lesser Poland (about 19,000 people in 1857), and Valvestino in Brescia (about 2,500).
- **Istanbul falls** from 986,034 in 1900 to 623,186 in 1927 ([part 1](../README.md)). The first is an estimate of the almanac, not a count.
- **Bosnia has a second number** in [part 2](../hanze/README.md): HANZE's estimate of 1,657,623 for 1900, for the whole country. Take the census.
- **Three regions of Poland have a second number:** Greater Poland, Silesian and Kuyavian-Pomeranian stand in [part 2](../hanze/README.md) as a whole, with an estimate for their Russian and Austrian part. Here are printed numbers for those parts alone. Silesian has three: its parts in Galicia, in Austrian Silesia (Cieszyn and Bielsko) and in the Kingdom of Poland. The town of Bielsko shares one cell of our map with Biała in Galicia, so in `covered.csv` the part of Galicia is a little too high, and that of Austrian Silesia too low.

## What is missing

- **Near 1850:** Bulgaria (its first count here is of 1880 and 1881), southern Serbia, Kosovo, Bosnia, Albania, North Macedonia, Montenegro, northern Greece and Turkey. The Almanach de Gotha of 1855 has one rough number each for some of them. Wallachia, Moldavia and the Dobruja have numbers of 1844 on the open map already.
- **Near 1900:** with this part nine regions of Europe are left without a number between 1890 and 1911: Balıkesir, Bursa and Yalova in Turkey, Kaliningrad, four in Andorra, and Melilla. The coast of Montenegro, three quarters of our region Cetinje, was Austrian and is left out. So is Samos, a third of Voreio Aigaio.
- **Not used yet:** the [Bosnian census of 1910](https://archive.org/details/bosnienvolkszahlung1910), and the list of all places in that of 1895, with which the districts could be divided better.

## Our map of 1800 beside these counts

`compared.csv` has the open map of version 2027.1.1.2, after the two repairs of 1 January 2027. In the middle the numbers near 1900 are 2.2 times those of our map in 1800, and those of 1854 and 1881 1.5 times. [odd_1800.csv](../hanze/odd_1800.csv) gets six lines from here. For counts after 1875 it lists only what is at least 4 times 1800, or no more than 1800:

- **Probably too low in 1800:** the islands of the Aegean (6.4 times), Ialomița (4.6), Montenegro (4.1) and Brăila (4.0).
- **Probably too high in 1800:** Burgas and Smolyan. They had fewer people in 1880 than our map gives them in 1800. The war of 1877 is one more reason, and the numbers of 1880 are estimates. Belgrade is a small case of the same, and not on the list: 107,213 people in 1854 in the 89 % of the region that were Serbian, and 117,216 there on our map in 1800.

## Repeat it

```
python research/timespan/counts/eastern_1900/romania.py FOLDER_OF_THE_PRIVATE_DATA_SET
python research/timespan/counts/eastern_1900/serbia_map.py FOLDER_OF_THE_PRIVATE_DATA_SET
python research/timespan/counts/old_maps.py FOLDER_OF_THE_PRIVATE_DATA_SET
python research/timespan/counts/eastern_1900/divide.py FOLDER_OF_THE_PRIVATE_DATA_SET
python research/timespan/counts/eastern_1900/make.py
python research/timespan/counts/eastern_1900/compare.py --write
python research/timespan/counts/hanze/compare.py --odd
```

All books lie in the private data set too.

Made with: code `f5848a0c7723fc835318ecd4c9a7b76b007edbb3`, private data set `38f4dd3ba7d9c2dbf5d68b3c431ba228f9091ff0`. `serbia_parts.csv` and `serbia_places.csv`: code `2e3568bed5532daf365d5d4ebd41c9ca4ee1d439`, private data set `4feea1930a3be84b55b3b1edfdfe3910cf9406f6`.
