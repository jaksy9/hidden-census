# The counts after 1800, part 2: Europe from HANZE 2, and Ireland and Greece from their own censuses

Step 2 of the [plan](../../../../docs/plan-timespan.md). [Part 1](../README.md) holds the lands that HANZE leaves out. This part holds 764 regions in Europe, 737 of them for the first time. HANZE 2 is a table of the people of 1,422 units in 42 countries from 1870 to 2020 ([Paprotny and Mengel 2023](https://doi.org/10.5281/zenodo.7885990), CC BY 4.0).

**Nothing here changes the map.** `open_map/` still ends in 1800. These files wait for step 3.

Made on 31 December 2026 with an AI model, Claude. No historian has checked it.

## What is here

HANZE has a number for every unit in every year, but many of them were never counted ([which ones](../../README.md#what-hanze-really-counted)). We take only what rests on a count:

- **Regions that only share a count stay together.** Slovakia before 1960 is one number for eight regions, Milano, Lodi and Monza until 1960 one number for three. We found them by their equal growth, and by hand where a few villages come from a neighbour (`TOGETHER` in [make.py](make.py)).
- **Some numbers are put together from parts of several old lands,** each part by a fixed share. They cannot be joined, so they stay, and `counted` says so: Finland until 1950, Scotland and Wales until 1960, Bulgaria in 1930.
- **What rests on no count is left out,** such as Romania, Bulgaria, Serbia and Albania before 1930, or Kosovo before 1930. The list with the reasons stands in [make.py](make.py), `LEAVE_OUT`.

| Year | Regions with a number of their own | Regions that share a number | Why this year |
|---|---|---|---|
| 1870 | 413 | 117 | the first year of HANZE, the nearest to 1850 |
| 1900 | 416 | 125 | |
| 1930 | 225 | 201 | only in countries where 1900 has gaps or shared numbers |
| 1950 | 550 | 158 | |
| 1960 | 165 | 142 | only in countries where 1950 has gaps or shared numbers |
| 2000 and 2020 | 619 | 115 | |

| File | Content |
|---|---|
| `units.csv` | which unit of HANZE lies in which region of ours, and how we know: by code, by name or by hand ([match.py](match.py)) |
| `counts.csv`, `places.csv` | the numbers, in the form of `open_map/`. `counted` says where a number is rougher than a plain count, and `kind` is `estimate` where a part of it was not counted |
| `printed_1900.csv`, `compared.csv` | printed numbers of about 1900 and what the comparison gave |
| `odd_1800.csv` | where our map of 1800 does not seem to fit, see [below](#our-map-of-1800-beside-these-counts) |
| [`../censuses/`](../censuses/make.py) | Ireland by county from its [statistics office](https://data.cso.ie/table/FY001) (1851, 1901, 1951, 2002, 2022) and Greece in 1907 |

The numbers of HANZE are not the printed ones: it moves the censuses to the same year everywhere, for example from 1951 to 1950.

## How good is it?

**Around 1900, against printed censuses by region** ([Encyclopaedia Britannica 1911](https://en.wikisource.org/wiki/1911_Encyclopædia_Britannica)). A part of the difference is real, because the years are up to one apart.

| Country | Areas compared | Middle | Lowest and highest |
|---|---|---|---|
| France | 86 | -0.3 % | -3.8 % (Isère) and +3.0 % (Rhône) |
| Italy | 12 larger areas | -0.3 % | -1.5 % (Marches) and +0.8 % (Apulia) |
| Netherlands | 11 | +1.0 % | +0.6 % (Limburg) and +4.5 % (Utrecht) |
| Norway | 18 | +0.8 % | -1.2 % (Finnmark) and +5.3 % (Aust-Agder) |

For France we compare with the middle of 1896 and 1906. The other countries have no such test yet, so there we know only that HANZE names its censuses.

**1950, 1960, 2000 and 2020, against the [United Nations](https://population.un.org/wpp/)** (2024, CC BY 3.0 IGO, estimates and not counts): 97 of 117 totals of countries are within 2 %. In at least 10 of the 117 this is no test, because HANZE itself took its total from an older edition of the same table: Bosnia in all four years, Montenegro in 1950 and 1960, and San Marino, North Macedonia, Bulgaria and Romania in 1950. More than 4 % off are Malta in 1950 (+6 %), Montenegro in 1960 (+5 %) and 2000 (-4 %), Andorra in 1960 (-12 %) and 2020 (+7 %), and three that matter more:

- **North Macedonia in 2020: +10.5 %.** The last census that HANZE knows was in 2002. Be careful with this number.
- **Bosnia and Herzegovina in 2000: -10 %, Kosovo in 2000: +8 %.** Bosnia had no census between 1991 and 2013, Kosovo none between 1991 and 2011, so both sides are estimates.

**Greece in 1900 is wrong in HANZE.** Its units in the Greece of that time together have 2,778,000 people. The census found 2,434,000 in 1896 and 2,632,000 in 1907. We leave it out and take the census of 1907. The numbers of 1870 stay, but we have not compared them with a printed census.

## Read with care

- **Large cities lie inside the region around them,** as on our map: Vienna in Niederösterreich, Brussels in Flemish Brabant, Berlin in Brandenburg, Hamburg in Schleswig-Holstein, Bremen in Niedersachsen, Prague in Středočeský, Budapest in Pest, Bucharest in Ilfov, Athens in Stereá Elláda.
- **Scotland and Wales until 1960:** HANZE divides the old counties by their land. Seven Scottish regions, from West Dunbartonshire to the Highland, stay together because its units cut them.
- **Partly or wholly estimated,** by HANZE's own notes: Greater Poland, Kuyavian-Pomeranian and Silesian in 1870 and 1900 (the part that was Russian or Austrian), southern Jutland in Denmark and Liège in Belgium in 1870 and 1900 (the part that was German), Montenegro in 1950 and 1960, San Marino in 1950, Albania in 1950 (between the counts of 1927 and 1955), Bosnia in 1900, 2000 and 2020, Kosovo in 2000 and North Macedonia in 2020.
- **Iceland in 1870** is one number for the whole country, because HANZE lets the capital grow like the south of the island.
- **Bosnia:** the units do not fit our regions everywhere. We placed them by their main towns. Foča shares its number with Sarajevo-romanija, and Bijeljina with Vlasenica.
- **Greece in 1907:** the district of Olympia counts with the Peloponnese, but lies in Dytiki Ellada today. HANZE has 15,000 more people in Ileia in 1910 than the old department of Elis without Olympia had in 1907.
- **Flevoland** is on our map only the old islands, 209 km². The numbers of 2000 and 2020 are those of the whole new province.
- **Kosovo:** the units are the seven districts with Deçan in the district of Gjakova. Added up like this, the [people of 2011 by municipality](https://en.wikipedia.org/wiki/Municipalities_of_Kosovo) give exactly HANZE's seven numbers of its column "2011 C".

## What is missing

- **England and Portugal:** our regions are old counties and districts, and the units of HANZE cut them. Their own censuses come in a later part.
- **Around 1900:** the Baltic states have the Russian census of 1897 in part 1. No number yet have Romania, Bulgaria, Serbia, Kosovo, Albania, North Macedonia and Montenegro, six regions of Poland, the Greek regions that were still Ottoman, Bolzano, Trento, Gorizia, Trieste and Andorra. Four of the six in Poland are in the Russian census of 1897, which part 1 used only for a fifth, Podlachian.
- **Around 1850:** 1870 is the nearest year here. The censuses of 1851 to 1861 and the handbooks of 1855 and 1865 come in a later part.
- **Melilla** is not in HANZE.

## Our map of 1800 beside these counts

[odd_1800.csv](odd_1800.csv) lists the 43 numbers of 1870 that are at least 2.5 times those of our map in 1800, or at most three quarters of them. In the middle of all regions the factor is 1.5. Large cities and coal lands in it, such as Paris, Edinburgh, Basel, South Wales and the Saar, may really have grown like that. For the places in the table a fault of the map is more likely. They join the [list from Russia](../README.md#what-does-not-fit-our-map-of-1800-in-the-east-of-russia), which is repaired once all counts are there. Nobody has looked into the reasons yet.

| Where | Our map, 1800 | HANZE, 1870 | What we see |
|---|---|---|---|
| Slovenia | 388,000 | 1,134,000 | 2.9 times |
| Croatia | 1,138,000 | 2,408,000 | 2.1 times as a whole, and Lika-Senj 7.8, Karlovac and Krapina-Zagorje 4.6 times |
| Greece | Stereá Elláda with Athens 683,000, Peloponnese 170,000 | 366,000 and 491,000 | both together stay the same, so the map divides them wrongly. The Ionian Islands grow 3.8 times |
| Finland | Central Finland 16,000 | 113,000 | 6.9 times, the whole country 1.8 times |
| Sweden | Västernorrland 31,000, Västerbotten 30,000 | 131,000 and 92,000 | 4.3 and 3.0 times, the whole country 1.8 times |
| Norway | Troms 15,000, Finnmark 7,000 | 49,000 and 22,000 | 3.2 and 3.0 times, the whole country 2.0 times |
| Scotland | Glasgow 24,000, Falkirk 9,000 | 631,000 and 62,000 | 27 and 6.9 times |
| Lot in France | 388,000 | 283,000 | our own counts fall from 377,000 (1801) to 268,000 (1811). It may have become smaller in between |

## Repeat it

```
python research/timespan/counts/hanze/make.py NUTS3_database_population_land_use.xlsx
python research/timespan/counts/hanze/compare.py WPP2024_TotalPopulationBySex.csv.gz --write
python research/timespan/counts/censuses/make.py
```

All three files lie in the private data set too.

Made with: code `e68f446583cd9294a53c8f96431b8fd63f718193`, private data set `f484f2fd0df312f00da874aeabbc6d79e76d5490`.
