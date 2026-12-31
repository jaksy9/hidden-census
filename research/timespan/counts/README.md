# The counts after 1800, part 1: the lands that HANZE leaves out

Step 2 of the [plan](../../../docs/plan-timespan.md): old counts by region for the years nearest to 1850, 1900 and 1950. This part holds Russia, Ukraine, Belarus, Moldova, the north-west of Turkey and the Faroe Islands, 104 regions. HANZE 2 has none of them ([why that matters](../README.md)). The Baltic states and one region of Poland come with it, because the same Russian tables have them.

**Nothing here changes the map.** `open_map/` still ends in 1800. These files wait for step 3.

Made on 31 December 2026 with an AI model, Claude. No historian has checked it.

## What is here

| Count | Year | Regions with a number of their own | What was printed |
|---|---|---|---|
| Russia, "present people" | 1858 | 115 | 504 districts in 52 governorates |
| Russia, first census | 1897 | 118 | 541 districts in 56 governorates |
| Soviet Union, [volume of 1975](https://istmat.org/node/31648) | 1926, 1939, 1959, 1970 | 64, 72, 74, 74 | oblasts, in thousands. 1974 is there too, but worked out by the office and not counted |
| Romania | 1930 | 16 | 37 rural districts and 18 towns of Bessarabia |
| Turkey | 1927 and 1950 | 5 and 3 | districts in 1927, provinces in 1950 |
| Prussia | 1846 and 1933 | 1 (Kaliningrad) | districts in 1846, two larger districts in 1933 |
| Faroe Islands | 1850, 1900, 1950 | 1 | one total |

Of the 104 regions, 91 have a number near 1850, 92 near 1900 and 78 near 1950. For Moldova, Latvia, Lithuania and Estonia the volume of 1975 has only totals.

| File | Content |
|---|---|
| `printed/` | the tables as they stand in the books, with misprints, and notes on two of them |
| `counts.csv`, `places.csv`, `sources.csv` | the same numbers by region of today, in the form of `open_map/`. `part` in `places.csv` is the part of a region that was counted. The extra column `cut` in `counts.csv` says which part of the number comes from old districts that a border of today cuts |
| `tables.csv` | every printed total beside our sum |
| `districts_1897.csv`, `districts_1858.csv`, `plase_1930.csv` | which part of each old district lies in which region |
| `make.py` | works out the first four from `printed/`. `make.py --check` says whether they are up to date |
| `place_districts.py`, `place_plase.py` | place the old districts. They need files of the private data set |

## How well do the tables add up?

- **1897:** men and women give the people in all rows. The districts give the printed total in 54 of 56 governorates. In the other two the difference is printed apart: the towns of Sevastopol and Kerch (we add them to Crimea) and 47,780 nomads near Stavropol (left out). All numbers were read on Demoscope and compared with the print of 1905.
- **1858:** 14 rows have a misprint. Row and column miss by the same number, so it is clear which cell is wrong. Six of these cells are the number of people itself; there we use men plus women. After that 50 of 52 governorates add up. Arkhangelsk misses 100 people, and nobody says why. In Tobolsk 36,865 Siberian Cossacks stand only in the total.
- **1926 to 1974, 1927, 1930, 1950:** every sum is right.
- **Not checked by a printed total:** the districts of East Prussia in 1846, the Faroe Islands.

## How the old districts were placed

The borders of the districts of 1897 come from a [free drawing](https://commons.wikimedia.org/wiki/File:Subdivisions_of_the_Russian_Empire_in_1897_(uyezd_level).svg) by Altes (Wikimedia Commons, CC BY-SA 4.0). It names all districts, but it is rough and has no coordinates. We fitted it to the coast (3 km off in the middle) and let each district grow or shrink until it has the area that the census prints. 499 of 541 come within 5 % of it. A district that a border of today cuts is divided by the people of 1800 in HYDE 3.5. For the small regions of Moldova we divide by the villages of 1930 instead. The districts of 1858 were linked to those of 1897 by name.

**So the numbers of 1858 and 1897 are not exact, and most of them rest on cut districts.** A test with numbers that we did not use: the volume of 1975 prints the people of 1897 inside the later borders.

| 1897 | Volume of 1975 | Our regions together | Difference |
|---|---|---|---|
| Belarus | 6,673,000 | 6,433,000 | -3.6 % |
| Latvia | 1,929,000 | 1,999,000 | +3.6 % |
| Moldova | 1,615,000 | 1,578,000 | -2.3 % |
| Estonia | 975,000 | 951,000 | -2.4 % |

These are whole countries. A single region can be further off, above all the small ones in Estonia, Lithuania and Moldova.

## What does not fit: our map of 1800 in the east of Russia

Beside the numbers of 1858 the map of 1800 looks wrong in these regions. The map is not changed here.

| Region | Our map, 1800 | 1858 | 1897 |
|---|---|---|---|
| Bashkortostan | 164,000 | 941,000 | 1,797,000 |
| Orenburg | 104,000 | 446,000 | 888,000 |
| Chelyabinsk (the part on our map) | 581,000 | 302,000 | 559,000 |
| Sverdlovsk (the part on our map) | 419,000 | 160,000 | 242,000 |
| Komi | 285,000 | 95,000 | 127,000 |
| Karelia (without the Finnish part) | 299,000 | 138,000 | 167,000 |
| Murmansk | 52,000 | 17,000 | 24,000 |

Bashkortostan, Orenburg and Chelyabinsk together had 849,000 people in our map of 1800 and 1,689,000 in 1858, which is possible. So the likely fault is how the old governorates of 1795 were divided, not how many people they had. This is a guess; nobody has looked into it yet.

## What is missing

- **Near 1850:** the Turkish regions, the four regions of Ukraine that were Austrian (only a tenth of Ternopil was Russian), Stavropol (its districts of 1858 cannot be placed safely), Cahul in Moldova (not Russian in 1858).
- **Near 1900:** the Turkish regions and the Austrian ones again, and Kaliningrad. German Wikipedia has its districts in 1900, but after a private site whose terms we could not open.
- **Near 1950:** Moldova by region. Chelyabinsk, Sverdlovsk, Krasnodar, Stavropol, Kalmykia, Komi and the corner of Khanty-Mansiysk: our map cuts these oblasts, and their part has to come from a grid of people (GHS-POP). Istanbul and Çanakkale in 1950: only the whole province is printed, and it reaches into Asia.
- **Three tiny pieces of Turkey** (Balıkesir, Bursa, Yalova) have no number at all.
- **2000 and 2020** come for all countries together from GHS-POP.

## Read with care

- 1858 is not a census: the book lists the "people present" (наличное населеніе) by district, and the first census came in 1897. 748,362 people of the governorate of Stavropol and of the Ural Cossacks were left out, because their land cannot be placed.
- 1926 and 1939 are printed inside the borders of those years. So parts of Minsk, Vitebsk, Odessa, Leningrad and Karelia are missing (`part` below 1). For the lands joined in 1939 and 1940 the number of 1939 is an estimate of the office.
- The book does not say inside which borders its oblasts are. All years have one list, so probably those of about 1974.
- Kaliningrad in 1846 is the sum of eleven whole districts, and of six that are cut today, by their land. For 1933 we have only the city and an even part of the land around it. Both are rough.
- The numbers of the Faroe Islands stand in Wikipedia without a source. The statistics office there refuses programs.

## Pages of the German Wikipedia for East Prussia in 1846

[Kreis Gumbinnen](https://de.wikipedia.org/w/index.php?oldid=271327617), [Kreis Goldap](https://de.wikipedia.org/w/index.php?oldid=266288863), [Kreis Preußisch Eylau](https://de.wikipedia.org/w/index.php?oldid=272401746), [Kreis Pillkallen](https://de.wikipedia.org/w/index.php?oldid=267396488), [Kreis Heiligenbeil](https://de.wikipedia.org/w/index.php?oldid=271413729), [Landkreis Elchniederung](https://de.wikipedia.org/w/index.php?oldid=272094584), [Kreis Stallupönen](https://de.wikipedia.org/w/index.php?oldid=267608365), [Kreis Darkehmen](https://de.wikipedia.org/w/index.php?oldid=268124697), [Landkreis Insterburg](https://de.wikipedia.org/w/index.php?oldid=273128800), [Kreis Gerdauen](https://de.wikipedia.org/w/index.php?oldid=271780772), [Kreis Labiau](https://de.wikipedia.org/w/index.php?oldid=266289211), [Kreis Wehlau](https://de.wikipedia.org/w/index.php?oldid=266307763), [Kreis Samland](https://de.wikipedia.org/w/index.php?oldid=271022797), [Kreis Fischhausen](https://de.wikipedia.org/w/index.php?oldid=271806863), [Landkreis Tilsit](https://de.wikipedia.org/w/index.php?oldid=273406206), [Kreis Ragnit](https://de.wikipedia.org/w/index.php?oldid=266307651), [Königsberg (Preußen)](https://de.wikipedia.org/w/index.php?oldid=272698974), [Landkreis Königsberg i. Pr.](https://de.wikipedia.org/w/index.php?oldid=266288698). All of them name the Mittheilungen des Statistischen Bureau's in Berlin, volume 2, page 304 or 307; for the city of Königsberg A. Schlott, Topographisch-statistische Uebersicht, 1861.

## Repeat it

```
python research/timespan/counts/make.py
```

Made with: code `b2967ecbe17540e051fe3c437c9ba03c9b657d41`, private data set `03c7dcf746f9a509674a817af4ef6e011377e6fb` (`c1d3b197300b5f16dcc6012dc0e84db8ba927b5b` before we saved the drawing of 1897, the lists of GeoNames and the pages of Wikipedia there).
