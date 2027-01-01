# The counts after 1800, part 2: Europe from HANZE 2, and Ireland, Greece and Sweden from their own censuses

Step 2 of the [plan](../../../../docs/plan-timespan.md). [Part 1](../README.md) holds the lands that HANZE leaves out. This part holds 710 regions in Europe outside Great Britain and Portugal, 683 of them for the first time. [Part 3](../censuses/README.md) holds Great Britain and Portugal, [part 4](../before_1870/README.md) the counts of Europe before 1870. HANZE 2 is a table of the people of 1,422 units in 42 countries from 1870 to 2020 ([Paprotny and Mengel 2023](https://doi.org/10.5281/zenodo.7885990), CC BY 4.0).

**These numbers are on the map since 1 January 2027** ([step 3](../../../../open_map/README.md#the-years-after-1800-since-1-january-2027)). This page is from before it, and its comparisons are with the map as it was then.

Made on 31 December 2026 with an AI model, Claude. No historian has checked it.

## What is here

HANZE has a number for every unit in every year, but many of them were never counted ([which ones](../../README.md#what-hanze-really-counted)). We take only what rests on a count:

- **Regions that only share a count stay together.** Slovakia before 1960 is one number for eight regions, Milano, Lodi and Monza until 1960 one number for three. We found them by their equal growth, and by hand where a few villages come from a neighbour (`TOGETHER` in [make.py](make.py)).
- **Some numbers are put together from parts of several old lands,** each part by a fixed share. They cannot be joined, so they stay, and `counted` says so: Finland until 1950, Bulgaria in 1930 and Portugal in 1950.
- **Borders that differ are written down.** 12 of our regions have older borders than the units of HANZE: Heby lies in Västmanland on our map, but HANZE counts it in Uppsala. There `part` in `places.csv` says which part of a region's people a unit holds ([below](#where-the-borders-differ)).
- **What rests on no count is left out,** such as Romania, Bulgaria, Serbia and Albania before 1930, or Kosovo before 1930. The list with the reasons stands in [make.py](make.py), `LEAVE_OUT`.

| Year | Regions with a number of their own | Regions that share a number | Why this year |
|---|---|---|---|
| 1870 | 376 | 79 | the first year of HANZE, the nearest to 1850 |
| 1900 | 379 | 87 | |
| 1930 | 209 | 163 | only in countries where 1900 has gaps or shared numbers |
| 1950 | 513 | 120 | |
| 1960 | 149 | 104 | only in countries where 1950 has gaps or shared numbers |
| 2000 and 2020 | 603 | 77 | |

The table is without Portugal. Only two of its 18 districts, Viana do Castelo and Faro, are units of HANZE. The others are cut by its borders ([portugal.py](portugal.py), [part 3](../censuses/README.md)).

| File | Content |
|---|---|
| `units.csv` | which unit of HANZE lies in which region of ours, and how we know: by code, by name or by hand ([match.py](match.py)) |
| `counts.csv`, `places.csv` | the numbers, in the form of `open_map/`. `part` is the part of a region's people that the unit holds, `counted` says where a number is rougher than a plain count, and `kind` is `estimate` where a part of it was not counted |
| `printed_1900.csv`, `compared.csv` | printed numbers of about 1900 and what the comparison gave |
| `replaced.csv` | HANZE's numbers for Sweden (1870 to 1950), Greece (1900), and Scotland and Wales (all years), which we did not take |
| `cuts.csv`, `portugal.csv` | the 15 pieces of our regions that HANZE counts next door ([cuts.py](cuts.py)), and which part of each Portuguese district lies in which unit |
| `odd_1800.csv` | where our map of 1800 does not seem to fit, see [below](#our-map-of-1800-beside-these-counts) |
| [`../censuses/`](../censuses/make.py) | Ireland by county from its [statistics office](https://data.cso.ie/table/FY001) (1851, 1901, 1951, 2002, 2022), Sweden by county from its own (1850, 1900, 1950), and Greece in 1907. Great Britain and Portugal are [part 3](../censuses/README.md) |

The numbers of HANZE are not the printed ones: it moves the censuses to the same year everywhere, for example from 1951 to 1950.

## How good is it?

**Around 1900, against printed censuses by region** ([Encyclopaedia Britannica 1911](https://en.wikisource.org/wiki/1911_Encyclopædia_Britannica), Sweden from its statistics office). A part of the difference is real, because the years are up to one apart.

| Country | Areas compared | Middle | Lowest and highest |
|---|---|---|---|
| France | 86 | -0.3 % | -3.8 % (Isère) and +3.0 % (Rhône) |
| Italy | 12 larger areas | -0.3 % | -1.5 % (Marches) and +0.8 % (Apulia) |
| Netherlands | 11 | +1.0 % | +0.6 % (Limburg) and +4.5 % (Utrecht) |
| Norway | 18 | +0.8 % | -1.2 % (Finnmark) and +5.3 % (Aust-Agder) |
| Spain | 48 | 0.0 % | +0.4 % (Lugo) and -2.9 % (Cádiz, printed with Ceuta) |
| Austria | 3 | -0.3 % | -0.7 % (Lower Austria with Vienna) and +0.1 % (Upper Austria) |
| **Scotland**, not taken | 6 areas of whole counties | -0.6 % | **-11.6 % (Scottish Borders)** and +0.1 % |
| **Wales**, not taken | 4 areas of whole counties | -3.9 % | **-21.8 % (Powys)** and -1.9 % (Anglesey) |
| **Sweden**, not taken | 21 | 0.0 % | **-7.5 % (Västmanland) and +19.2 % (Uppsala)** |
| Portugal, divided by us, not taken | 17 districts | -0.5 % | -7.1 % (Beja) and +7.3 % (Porto) |

For France we compare with the middle of 1896 and 1906. In Spain all other provinces are equal to the last person, and Lugo looks like a misprint in the encyclopaedia, because its own sum for Galicia is 2,000 higher and then fits. In Austria we compare only the three lands whose borders hardly changed. The other countries have no such test, so there we know only that HANZE names its censuses: the encyclopaedia has the provinces of Belgium and Finland only for 1904, and those of Finland are not our regions.

**1950, 1960, 2000 and 2020, against the [United Nations](https://population.un.org/wpp/)** (2024, CC BY 3.0 IGO, estimates and not counts): 96 of 116 totals of countries are within 2 %. In at least 10 of the 116 this is no test, because HANZE itself took its total from an older edition of the same table: Bosnia in all four years, Montenegro in 1950 and 1960, and San Marino, North Macedonia, Bulgaria and Romania in 1950. More than 4 % off are Malta in 1950 (+6 %), Montenegro in 1960 (+5 %) and 2000 (-4 %), Andorra in 1960 (-12 %) and 2020 (+7 %), and three that matter more:

- **North Macedonia in 2020: +10.5 %.** The last census that HANZE knows was in 2002. Be careful with this number.
- **Bosnia and Herzegovina in 2000: -10 %, Kosovo in 2000: +8 %.** Bosnia had no census between 1991 and 2013, Kosovo none between 1991 and 2011, so both sides are estimates.

**Sweden is wrong by county.** HANZE has the right total, but it moved the old counties to the borders of today, and gives Uppsala 19 % too many people and Västmanland 7 % too few in 1870, 1900 and 1950. The piece around Heby, which lies in Uppsala today, explains only about half of that. So we take the counties themselves from the [statistics office](../censuses/printed/sweden.csv) (Historisk statistik för Sverige 1, 1969, table 5), and HANZE only for 2000 and 2020. They do not fit our regions exactly either: until the 1970s [Knivsta](https://sv.wikipedia.org/wiki/Knivsta_landskommun) belonged to Stockholm's county and not to Uppsala's, [Bro and Kungsängen](https://sv.wikipedia.org/wiki/Upplands-Bro_kommun) the other way round, and [Hyltebruk](https://sv.wikipedia.org/wiki/Hylte_kommun) to Jönköping's and not to Halland's. We have not measured how many people that moves. The numbers of 1950 have the borders of 1952.

**Scotland and Wales are rough by region until 1960.** By its notes HANZE carries the census of 1961 back with the numbers of the old counties, divides them by land and not by people, and fits them to the totals of the time. Which of these steps goes wrong we have not found out. In 1900 it gives Powys 108,013 people, but Brecknock, Montgomery and Radnor had 138,089 in 1901. A part of Brecknock lies outside Powys today, so the true gap is smaller. The Scottish Borders have 104,377 instead of 118,050, and the four northern counties of Wales together 5.4 % too few. So the counties and councils now come from the [censuses themselves](../censuses/README.md), in all years.

**Greece in 1900 is wrong in HANZE.** Its units in the Greece of that time together have 2,778,000 people. The census found 2,434,000 in 1896 and 2,632,000 in 1907. We leave it out and take the census of 1907. The numbers of 1870 stay, but we have not compared them with a printed census.

## Read with care

- **Large cities lie inside the region around them,** as on our map: Vienna in Niederösterreich, Brussels in Flemish Brabant, Berlin in Brandenburg, Hamburg in Schleswig-Holstein, Bremen in Niedersachsen, Prague in Středočeský, Budapest in Pest, Bucharest in Ilfov, Athens in Stereá Elláda.
- **2000 and 2020** are mostly official yearly numbers out of registers or carried on from a census, not censuses. We mark as `estimate` only where HANZE's notes show that the last census is far away or that only a part was counted.
- **Partly or wholly estimated,** by HANZE's own notes: Greater Poland, Kuyavian-Pomeranian and Silesian in 1870 and 1900 (the part that was Russian or Austrian), southern Jutland in Denmark and Liège in Belgium in 1870 and 1900 (the part that was German), Montenegro in 1950 and 1960, San Marino in 1950, Albania in 1950 (between the counts of 1927 and 1955), Bosnia in 1900, 2000 and 2020, Kosovo in 2000 and 2020, and North Macedonia in 2020.
- **Iceland in 1870** is one number for the whole country, because HANZE lets the capital grow like the south of the island.
- **Bosnia:** the units do not fit our regions everywhere. We placed them by their main towns. Foča shares its number with Sarajevo-romanija, and Bijeljina with Vlasenica.
- **Greece in 1907:** the district of Olympia counts with the Peloponnese, but lies in Dytiki Ellada today. HANZE has 15,000 more people in Ileia in 1910 than the old department of Elis without Olympia had in 1907. Thessaly is without Elassona, which was [Ottoman until 1912](https://en.wikipedia.org/wiki/Elassona). We have no free number of its people.
- **Flevoland** is on our map only the old islands, 209 km². The numbers of 2000 and 2020 are those of the whole new province.
- **Kosovo:** the units are the seven districts with Deçan in the district of Gjakova. Added up like this, the [people of 2011 by municipality](https://en.wikipedia.org/wiki/Municipalities_of_Kosovo) give exactly HANZE's seven numbers of its column "2011 C".

## Where the borders differ

Our regions have the borders of a map that is older than HANZE's units. We laid the cells of our map over the provinces of today and found 15 pieces in Croatia, Bulgaria, Sweden, Hungary and Lithuania with at least 5 % of the people of one of the two regions. A piece counts only if at least two cells of about 9 by 6 km lie wholly in the other unit, because the edge of a cell says little. The largest: a sixth of the people of Zadar (1870) is counted in Lika-Senj and another sixth in Šibenik-Knin, 27 % of Yambol (1950) in Haskovo and Burgas, 25 % of Sisak-Moslavina (1870) in Zagreb and Karlovac, 15 % of Razgrad in Ruse and 14 % of Vratsa in Pleven (both 1950).

- **The numbers are HANZE's,** only the parts are ours. They follow HYDE's pattern of people inside a region, so they are rough. [Statistics Sweden](https://api.scb.se/OV0104/v1/doris/en/ssd/BE/BE0101/BE0101A/BefolkningNy) lets us check two: in Heby they put 13,900 people in 2000, where 13,653 lived, but in Habo and Mullsjö 21,200, where 16,649 lived, 27 % too many.
- **Not marked:** pieces of about 5 % or less, such as in Pirkanmaa in Finland and Masovian in Poland, and strips without two whole cells. Some of these strips would hold more by our coarse cells, such as 12 % of Călărași in Ialomița and 12 % of La Rioja in Navarra. We cannot say whether the borders really differ there.
- **Not looked at with borders:** Albania, Andorra, Bosnia, Kosovo, San Marino and Serbia, which the borders of 2010 do not have.
- The provinces are from [geoBoundaries](https://www.geoboundaries.org/): Croatia (World Bank Group), Lithuania (State Enterprise Centre of Registers) and Hungary (based on geospatial data provided by Lechner Knowledge Center, modified by geoBoundaries) CC BY 4.0, Sweden (Erik Frohne) CC BY 3.0, Bulgaria public domain. The pattern is from HYDE 3.2.1, Klein Goldewijk and others, CC BY 3.0. To find the countries we also looked at the NUTS regions of 2010 (© EuroGeographics for the administrative boundaries), but no number here comes from them.

## What is missing

- **Around 1900:** the Baltic states have the Russian census of 1897 in part 1. No number yet have Romania, Bulgaria, Serbia, Kosovo, Albania, North Macedonia and Montenegro, six regions of Poland, the Greek regions that were still Ottoman, Bolzano, Trento, Gorizia, Trieste and Andorra. Four of the six in Poland are in the Russian census of 1897, which part 1 used only for a fifth, Podlachian.
- **Around 1850:** 1870 is the nearest year here. [Part 4](../before_1870/README.md) has the counts of 1845 to 1861.
- **Melilla** is not in HANZE.

## Our map of 1800 beside these counts

[odd_1800.csv](odd_1800.csv) lists 28 numbers. Before the two repairs of 1 January 2027 there were 43. Kaliningrad, Klaipėda and the south-west of Lithuania left the list with the [repair of Russia, Galicia and East Prussia](../../../../open_map/README.md#russia-galicia-and-east-prussia-divided-by-their-districts-since-1-january-2027). Slovenia, all of Croatia, Zapadno-Bački, Bistrița-Năsăud, Jämtland, Västernorrland, the Prussian part of Silesian and the Outer Hebrides left it with [the second repair](../../../../open_map/README.md#slovenia-croatia-transylvania-silesia-scotland-and-sweden-divided-by-their-own-old-districts-since-1-january-2027). Since the [old maps of Austria-Hungary](../before_1870/README.md#how-the-old-districts-were-divided) divide the counts of 1857, Chernivtsi (2.6 times) is on the list and the once Austrian part of Silesian is not. Both are close to the limit, and the map of 1800 still uses the older division.

22 of the 28 are at least 2.5 times those of our map in 1800, or at most three quarters of them. The other six are of 1880 to 1904 from [part 5](../eastern_1900/README.md#our-map-of-1800-beside-these-counts), and there it takes only what is at least 4 times our map, or no more than it. For every region it takes the oldest count we have: of 1845 to 1861 from [part 4](../before_1870/README.md), of 1850, 1851 or 1864 in Sweden, Great Britain, Ireland and Portugal, and of 1870 only where there is nothing older, and of 1854 to 1904 from part 5 where even that is missing. For Scotland and Wales it also has the 12 numbers of HANZE that we did not take, because they are finer than the old counties. "(17 %)" behind a region means that only this part of its people was counted. In the middle the factor was 1.4 until the counts around 1850 and 1.5 until 1870, with the map before the repairs.

What is still there, and what was repaired:

| Where | Our map, 1800, before | and now | Count | What we see |
|---|---|---|---|---|
| Slovenia | 388,000 | 805,000 | 1,102,000 in 1857 | repaired, 1.4 times |
| Croatia | 1,138,000 | 1,598,000 | 2,181,000 in 1857 | repaired, 1.4 times |
| Romania | Bistrița-Năsăud 50,000 | 128,000 | 152,000 in 1857 | repaired, 1.2 times |
| Sweden | Västernorrland 31,000, Jämtland 75,000 | 55,500 and 29,600 | 100,000 and 52,000 in 1850 | repaired, 1.8 times both |
| Scotland | Glasgow 24,000, Falkirk 9,000 | 83,400 and 24,300 | 631,000 and 62,000 in 1870, by HANZE | repaired, 7.6 and 2.5 times. The rest is real: the county of Lanark had 148,000 people in 1801 and 530,000 in 1851. By the same count of 1801 two others fit worse than before: North Lanarkshire (42,600 before, 20,700 now) goes from 2.8 to 5.8 times, and West Lothian (16,800, 13,500) is new on the list with 3.0 times |
| Silesian in Poland, the part that was Austrian, just outside the list | 253,000 | 82,600 | 202,000 in 1857 | 0.8 times before, 2.4 times now. We have no count of this part near 1800, it follows from the rest of the region. So it may be too low now |
| Greece | Stereá Elláda with Athens 683,000, Peloponnese 170,000 | 672,000 and 167,000 | 234,000 and 413,000 in 1852 | 0.3 and 2.5 times, so the map divides them wrongly. The Ionian Islands have 55,000 on our map and 212,000 in 1870. No count near 1800 found |
| Finland | Central Finland 16,000 | as before | 113,000 in 1870 | 6.9 times, the whole country 1.8 times. A repair made hidden counts worse, see the [log](../../../../docs/log.md) |
| Lot in France, just outside the list | 388,000 | as before | 296,000 in 1851 | our own counts fall from 377,000 (1801) to 268,000 (1811). It may have become smaller in between |

Large cities and coal lands, such as Edinburgh, Lancashire and South Wales, may really have grown like that.

## Repeat it

```
python research/timespan/counts/hanze/cuts.py PROVINCES HYDE_3.2.1
python research/timespan/counts/hanze/portugal.py NUTS3_database_population_land_use.xlsx EU-27_2010.xlsx MUNICIPALITIES HYDE_3.2.1
python research/timespan/counts/hanze/make.py NUTS3_database_population_land_use.xlsx
python research/timespan/counts/hanze/compare.py WPP2024_TotalPopulationBySex.csv.gz --write
python research/timespan/counts/hanze/compare.py --odd
python research/timespan/counts/censuses/make.py
```

All files lie in the private data set too.

Made with: code `0476e6e20d513ad30670b87155ab537e838132d6`, private data set `70d1f5b4e12f7619b0f296c4b92f9182411a75b3`. `odd_1800.csv`: code `f5848a0c7723fc835318ecd4c9a7b76b007edbb3` with the map of version 2027.1.1.2, private data set not used.
