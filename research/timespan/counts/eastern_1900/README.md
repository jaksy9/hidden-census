# The counts after 1800, part 5: eastern and south-eastern Europe near 1900

Step 2 of the [plan](../../../../docs/plan-timespan.md). [HANZE 2](../../README.md#what-hanze-really-counted) has no real counts by region here before 1920 or 1930: it moves one later census back with one growth rate. So this part goes to the printed censuses of the time: 184 numbers for 186 regions. 129 regions have a number of their own, the other 57 share an estimate for a whole province or country with their neighbours.

**Nothing here changes the map.** `open_map/` still ends in 1800. These files wait for step 3.

Made on 31 December 2026 with an AI model, Claude. No historian has checked it.

## What is here

| Land | Year | Numbers | Estimates | What was printed |
|---|---|---|---|---|
| Kingdom of Romania | 1899 | 25 | 0 | 32 districts |
| Transylvania, the Banat, Vojvodina, Transcarpathia | 1900 | 25 | 14 | 63 counties and 26 towns of Hungary, and Syrmia |
| Bulgaria | 1900 | 28 | 27 | 12 departments |
| Bulgaria and Eastern Rumelia | 1881, 1880 | 28 | 28 | 14 districts and 6 departments |
| Serbia | 1900 | 17 | 7 | 81 districts (srez) and Belgrade |
| Serbia | 1854 | 13 | 13 | 17 districts and Belgrade |
| Galicia (now Poland and Ukraine) | 1900 | 6 | 1 | 80 districts |
| Kingdom of Poland | 1897 | 9 | 4 | 77 districts |
| Bosnia and Herzegovina | 1895 | 15 | 6 | 52 districts, 3 of them cities |
| Provinces of the Ottoman Empire | printed 1904 | 8 | 8 | one estimate for each province: Kosovo, Albania, North Macedonia, northern Greece, Thrace, Istanbul |
| Montenegro | printed 1904 | 1 | 1 | one number |
| Bukovina, Bolzano, Trento, Trieste, Gorizia | 1900 | 6 | 3 | Austrian lands, and the districts of Tyrol |
| Crete, Arta, Cyclades | 1900, 1907 | 3 | 0 | departments |

| File | Content |
|---|---|
| `printed/` | the tables as they stand in the books, with the pages, the printed totals and notes on misprints |
| `counts.csv`, `places.csv` | the numbers by region, in the form of `open_map/`. `part` is the part of a region's people that a unit holds: less than 5 % counts as nothing, more than 95 % as all |
| `seats.csv` | which towns stand for which old district, with their numbers in GeoNames: 997 rows, 891 places. For 16 Serbian districts it is a landscape or a mountain instead of a town |
| `divided.csv`, `covered.csv` | which part of each district lies in which region, and which part of each region lay in the old land |
| `romania_villages.csv` | 8,597 villages and towns of 1930 with their county of then and now, only as weights |
| `serbia_places.csv`, `serbia_parts.csv` | the 81 Serbian districts: where they stand on the printed map, and which part of them lies in which region |
| `compared.csv` | every number beside HANZE 2 in 1930 and our map of 1800 |
| [`make.py`](make.py), [`divide.py`](divide.py), [`romania.py`](romania.py), [`serbia_map.py`](serbia_map.py), [`compare.py`](compare.py) | work out the tables above. `make.py --check` says whether they are up to date |

The sources and their licences stand in [sources.csv](../sources.csv).

## Do the tables add up?

`make.py` stops if a table misses its printed total. These fit: Romania 5,956,690, Bulgaria 3,744,283, Bosnia 1,591,036 (each of the six Kreise too, people and land), Serbia 2,492,882, Crete 310,362, all nine governorates of the Kingdom of Poland (8,819,340; the tenth, Suwałki, is in [part 1](../README.md)), and Hungary by its seven parts. Five tables in three books are wrong by themselves, and we read every digit of them twice:

| Table | The rows give | The book prints |
|---|---|---|
| Hungary 1900 | 16,799,300 | 16,838,255. Fiume has a dash instead of a number, that is the whole difference |
| Galicia 1900 | 7,315,489 | 7,315,939 |
| Tyrol 1900 | 852,742 | 852,712 |
| Principality of Bulgaria 1881 | 2,004,023 | 2,007,919 |
| Eastern Rumelia 1880 | 815,513 | 815,946. A footnote says that some numbers were corrected later |

The Polish districts of 1897 were read on [Demoscope](https://www.demoscope.ru/weekly/ssp/rus_gub_97.php) and compared with the print of 1905. All 77 districts and 9 totals are the same there: a program found 70 of them in the text of the scan, and we read the other 16 on the pictures of the pages.

## How the old districts were divided

We found no map of these districts that we may use, only a small printed one of Serbia. So there are three ways:

- **Serbia 1900:** the census has a drawing of its 81 districts. The script bends it onto the borders of today until all 51 towns that we know lie in their district, and then moves the borders until every district has its printed area.
- **Kingdom of Romania 1899:** its districts kept nearly the same borders until 1930, and the census of 1930 lists every village. We found 8,597 of them and their county of today. The program misreads some numbers, so they only serve as weights.
- **All others:** every cell of our map goes to the district with the nearest town. A city that was counted apart first gets the cells around it, as many as its printed area fills, and its people go to its region whole. Then districts that come out too small grow and those too large shrink, until each has about its printed area. The people of a district are spread like those of HYDE 3.5 in 1800, inside Romania like those of the villages of 1930. The districts of Bulgaria in 1881 and Serbia in 1854 and the Ottoman provinces have no good areas, so there the nearest town decides alone.

**The Banat needed two corrections.** The Tisza is its border: its counties give nothing to the regions west of the river, and the county of Bács-Bodrog gives nothing to those east of it (but Severno-Banatski, which lies on both sides). And with HYDE's people too much of it came out on the Romanian side: 634,000 in Timiș in 1900, against 560,000 in 1930. So the counties of Temes and Torontál now give Serbia the same part of the Banat as in 1857 (35.8 %, [part 4](../before_1870/README.md)). Timiș has 568,000 with that.

**When a number is an `estimate`:** when the step with the areas changes it by more than a tenth, when less than half of it comes from districts that lie mostly inside the region, or when the book itself only estimates. That is so for 112 of the 184 numbers. Bulgaria in 1900 has 12 large departments for 28 regions (26 of today's Bulgaria and 2 in Serbia), so nearly all its numbers rest on where HYDE puts the people.

## How good is it?

**One test with the right answer, for the way with towns and areas.** HANZE has a real census of 1900 for three regions of Hungary that such counties fill:

| Region | HANZE 1900 | With the areas | Only the nearest town |
|---|---|---|---|
| Hajdú-Bihar | 364,908 | +3.1 % | -9.2 % |
| Szabolcs-Szatmár-Bereg | 384,060 | -3.8 % | +9.5 % |
| Békés | 389,095 | +5.4 % | -7.7 % |
| Mean miss | | **4.1 %** | 8.8 % |

Three regions on a plain are a small test, and we had seen it when we chose the way with the areas. In the mountains it may be worse.

**Growth until 1930.** 73 regions or groups have a number in HANZE 2 in 1930. In the middle they grow by 1.0 % a year. Seven lie outside 0 to 1.8 %: Bucharest with Ilfov, Belgrade and Sofia grew fast as capitals, Constanța and Călărași lie in the south-eastern plain that was settled late, Lovech is an estimate, and Caraș-Severin shrank a little. It lies in the Banat like Timiș, which did not grow either.

## Read with care

- **The Ottoman provinces are estimates of the time, not counts,** and the almanac does not say of which year. Kosovo's 30 regions share one number with parts of Serbia, Montenegro, Albania, Bulgaria and North Macedonia. Which part of a region lay in which province follows the nearest town.
- **Istanbul** is the European side only. It gets the part that this side had of the province in 1927.
- **Bosnia:** the numbers include 22,944 soldiers, each in the district that counted them.
- **Bulgaria in 1881:** the 14 districts are those of 23 August 1882. The book gives them the people of 1 January 1881.
- **Serbia in 1854** is rounded in the book, and the border of then, south of Aleksinac and Kruševac, follows the nearest town.
- **Bukovina** is divided like its people in 1930, Gorizia like its people in 1857, and the Serbian part of Syrmia (without our region Vukovar, by HANZE 1900) like its people in 1857.
- **The almanac of 1902** has 888 people more for Serbia than the census book. We take the book.
- **Trieste** is the city with its land in the borders of then. The province of today is a little different.
- **Left out,** because they are less than 5 % of the people of a region of today, and that region has its number from another table: at least 13,714 people of Herța in Chernivtsi (Ukrainian today, then in the Romanian district of Dorohoi; we did not find all its villages), 34,056 of the Russian strip in Subcarpathian, 13,290 around Orșova in Mehedinți (then Hungarian), 5,835 of the Bulgarian strip in Blagoevgrad in 1900 and 4,077 in 1881, and 1,323 in Toplicki in 1854. `make.py` prints this list.
- **Numbers that fall where people should grow in number.** Istanbul has 986,034 in 1900 and 623,186 in 1927: the first is an estimate of the almanac, not a count. Satu Mare has 196,055 in 1857 and 188,000 in 1900, Srednje-Banatski 167,002 and 157,025, Zapadno-Bački 149,180 and 146,769. There the old districts were divided in two different ways, so do not read it as a loss.
- **Bosnia has a second number** in [part 2](../hanze/README.md): HANZE's estimate of 1,657,623 for 1900, for the whole country. Take the census.
- **Three regions of Poland have a second number:** Greater Poland, Silesian and Kuyavian-Pomeranian stand in [part 2](../hanze/README.md) as a whole, with an estimate for their Russian and Austrian part. Here are printed numbers for those parts alone.

## What is missing

- **Near 1850:** Bulgaria (its first count here is of 1880 and 1881), southern Serbia, Kosovo, Bosnia, Albania, North Macedonia, Montenegro, northern Greece and Turkey. The Almanach de Gotha of 1855 has one rough number each for some of them. Wallachia, Moldavia and the Dobruja have numbers of 1844 on the open map already.
- **Near 1900:** with this part nine regions of Europe are left without a number between 1890 and 1911: Balıkesir, Bursa and Yalova in Turkey, Kaliningrad, four in Andorra, and Melilla. The coast of Montenegro, three quarters of our region Cetinje, was Austrian and is left out. So is Samos, a third of Voreio Aigaio.
- **Not used yet:** the [Bosnian census of 1910](https://archive.org/details/bosnienvolkszahlung1910), and the list of all places in that of 1895, with which the districts could be divided better.

## Our map of 1800 beside these counts

In the middle the numbers near 1900 are 2.3 times those of our map in 1800, and those of 1854 and 1881 1.5 times. [odd_1800.csv](../hanze/odd_1800.csv) gets five more lines, for the repair that jaksy9 decided on 31 December 2026. For counts after 1875 it lists only what is at least 4 times 1800, or no more than 1800:

- **Probably too low in 1800:** the islands of the Aegean (6.3 times), Ialomița (5.3), Montenegro (4.7).
- **Probably too high in 1800:** Burgas and Smolyan. They had fewer people in 1880 than our map gives them in 1800. The war of 1877 is one more reason, and the numbers of 1880 are estimates. Belgrade is a small case of the same: 107,213 people in 1854 in the 89 % of the region that were Serbian, and 120,768 there on our map in 1800.

## Repeat it

```
python research/timespan/counts/eastern_1900/romania.py FOLDER_OF_THE_PRIVATE_DATA_SET
python research/timespan/counts/eastern_1900/serbia_map.py FOLDER_OF_THE_PRIVATE_DATA_SET
python research/timespan/counts/eastern_1900/divide.py FOLDER_OF_THE_PRIVATE_DATA_SET
python research/timespan/counts/eastern_1900/make.py
python research/timespan/counts/eastern_1900/compare.py --write
python research/timespan/counts/hanze/compare.py --odd
```

All books lie in the private data set too.

Made with: code `b7d68c141d1dce14f4428c3ddadea47e7c65bea5`, private data set `eb9a2318c932f505d96d1056852ecb8b75d8afb5`.
