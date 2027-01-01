# The counts after 1800, part 1: the lands that HANZE leaves out

Step 2 of the [plan](../../../docs/plan-timespan.md): old counts by region for the years nearest to 1850, 1900 and 1950. This part holds Russia, Ukraine, Belarus, Moldova, the north-west of Turkey and the Faroe Islands, 104 regions. HANZE 2 has none of them ([why that matters](../README.md)). The Baltic states and one region of Poland come with it, because the same Russian tables have them.

[Part 2](hanze/README.md) holds most of the rest of Europe: HANZE 2, with Ireland, Greece and Sweden from their own censuses. [Part 3](censuses/README.md) holds Great Britain and Portugal. [Part 4](before_1870/README.md) holds Europe before 1870. [Part 5](eastern_1900/README.md) holds eastern and south-eastern Europe near 1900. [Part 6](east_asia/README.md) holds Japan, Korea, Mongolia and China. [Part 7](rest/README.md) holds 2000 and 2020 for every region that the other parts leave open.

**These numbers are on the map since 1 January 2027** ([step 3](../../../open_map/README.md#the-years-after-1800-since-1-january-2027)). This page is from before it, and its comparisons are with the map as it was then.

Made on 31 December 2026 with an AI model, Claude. No historian has checked it.

## What is here

| Count | Year | Regions with a number of their own | What was printed |
|---|---|---|---|
| Russia, "present people" | 1858 | 115 | 504 districts in 52 governorates |
| Russia, first census | 1897 | 118 | 541 districts in 56 governorates |
| Soviet Union, [volume of 1975](https://istmat.org/node/31648) | 1926, 1939, 1959, 1970 | 64, 72, 74, 74 | oblasts, in thousands. 1974 is there too, but worked out by the office and not counted |
| Romania | 1930 | 16 | 37 rural districts and 17 towns of Bessarabia |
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

- **1897:** men and women give the people in all rows. The districts give the printed total in 54 of 56 governorates. In the other two the difference is printed apart: the towns of Sevastopol and Kerch (we add them to Crimea) and 47,780 nomads near Stavropol (left out). All numbers were read on Demoscope. The print of 1905 has only the people, not men, women and area, and there we compared the people.
- **1858:** 14 rows have a misprint. In 13 of them row and column miss by the same number, so it is clear which cell is wrong. In one (Сорокскій) two cells are wrong. In six rows it is the number of people itself; there we use men plus women. After that 50 of 52 governorates add up. Arkhangelsk misses 100 people, and nobody says why. In Tobolsk 36,865 Siberian Cossacks stand only in the total.
- **1926 to 1974, 1927, 1930, 1950:** every sum of people is right. Town and country alone miss by 220,000 in one part of Russia in 1959 and by 1 in Çanakkale in 1927. We do not use them.
- **Not checked by a printed total:** the districts of East Prussia in 1846, the Faroe Islands.

`make.py` stops when a sum misses its printed total by anything else than these differences.

## How the old districts were placed

The borders of the districts of 1897 come from a [free drawing](https://commons.wikimedia.org/wiki/File:Subdivisions_of_the_Russian_Empire_in_1897_(uyezd_level).svg) by Altes (Wikimedia Commons, CC BY-SA 4.0, after a drawing by Hellerick). It names all districts, but it is rough and has no coordinates. We fitted it to the coast (3 km off in the middle). A second map, the governorates of [Sablin and others](https://doi.org/10.11588/data/10064) (CC BY 4.0), has coordinates but no districts, and is about as rough. Where the two disagree, the border runs in the middle. Old borders that still stand are kept: Kovno and Courland end at the border between Lithuania and Latvia, Vilna at the border of Latvia too, Bessarabia at the Dniester, Grodno and Volhynia at the Bug, and the district of Werro at the borders of Latvia and Russia. Then each district grows or shrinks until it has the area that the census prints. 502 of 541 come within 5 % of it, 29 miss it by more than 10 %, many of them on a coast.

Many cells on the coast have people but no region on our map, because they are mostly water. Their people go to the nearest region. A district that a border of today cuts is divided by the people of 1800 in HYDE 3.5. For the small regions of Moldova we divide by the villages of 1930 instead. The districts of 1858 were linked to those of 1897 by name.

**So the numbers of 1858 and 1897 are not exact: 61 % of the people of 1897 live in districts that are cut.** Two tests:

- **Whole countries.** The volume of 1975 prints the people of 1897 inside the later borders. These numbers went into no step, but we had seen them before we corrected the borders, so this is not a blind test. Without the corrections, Lithuania missed by 8 % and Latvia had 4 % too many, because people of Lithuania had landed in Latvia, and Estonia missed by 2 to 4 %, because the people on its coast were lost.

| 1897 | Volume of 1975 | Our regions together | Difference |
|---|---|---|---|
| Belarus | 6,673,000 | 6,440,000 | -3.5 % |
| Lithuania | 2,536,000 | 2,471,000 | -2.6 %, but the land around Klaipėda was German and is missing in ours |
| Latvia | 1,929,000 | 1,918,000 | -0.6 % |
| Estonia | 975,000 | 980,000 | +0.5 % |
| Moldova | 1,615,000 | 1,617,000 | +0.1 % |

- **Small regions.** In Bessarabia we know where the villages of 1930 lie. Divided with the drawing and HYDE, as everywhere else, 11 % of its people would be in the wrong region of today (13 % before we corrected the borders, 10 % in one version between). Dividing by land is about as good.

A single region can be further off than that, above all the small ones in Estonia and Lithuania and those with much steppe or tundra. There HYDE's people of 1800 stand far from the empty land: more than half of the people of the district of Orsk go to Chelyabinsk with only 7 % of its land.

## What does not fit: our map of 1800 in the east of Russia

**Repaired on 1 January 2027** ([what was wrong and what moved](../../../open_map/README.md#russia-galicia-and-east-prussia-divided-by-their-districts-since-1-january-2027)). Beside the numbers of 1858 the map of 1800 looked wrong in these regions. Where only a part of a region was counted, the numbers of 1800 are that part too.

| Region | Our map of 1800 before | and now | 1858 | 1897 |
|---|---|---|---|---|
| Bashkortostan | 164,000 | 317,000 | 951,000 | 1,819,000 |
| Orenburg (77 % of it) | 80,000 | 143,000 | 430,000 | 858,000 |
| Chelyabinsk (the part on our map) | 581,000 | 83,000 | 321,000 | 594,000 |
| Sverdlovsk (the part on our map) | 419,000 | 102,000 | 155,000 | 232,000 |
| Komi (the part on our map) | 285,000 | 73,000 | 99,000 | 132,000 |
| Karelia (78 %, the rest was Finnish) | 234,000 | 106,000 | 153,000 | 186,000 |
| Murmansk | 52,000 | 6,000 | 9,000 | 12,000 |
| Nenets | 37,000 | 5,000 | 3,000 | 4,000 |
| Khanty-Mansiysk (a corner) | 3,000 | 1,700 | 100 | 100 |
| Kalmykia (84 %, in 1897 93 %) | 126,000 | 44,000 | 32,000 | 71,000 |
| Kaliningrad, Prussian | 187,000 | 438,000 | 630,000 in 1846 | |

The guess was that the old governorates of 1795 were divided wrongly. It was right, and people beyond the edge of our map had been pushed inside it. Bashkortostan, Orenburg and Chelyabinsk together now have 543,000 people in 1800 and 1,702,000 in 1858. That is three times as many, like the whole southern Urals in Bruk and Kabuzan (629,000 in 1795, 2,036,000 in 1858). The map of 1800 divides a district that a border of today cuts by the middle of HYDE and land, the numbers of 1858 and 1897 here still by HYDE alone. That is why Chelyabinsk seems to grow more than its neighbours and Nenets and Kalmykia to shrink. Divided in the same way, the three have 240,000, 7,000 and 49,000 people in 1858. The districts of 1858 divide the old provinces now, so the two years cannot test each other. In the south the numbers of 1858 are 2 (Crimea), 2.8 (Rostov) and 4.5 times (Zaporizhzhya) those of 1800, but there settlers came. The corner of Khanty-Mansiysk has no count, its number comes from its land and is a rough guess.

## What is missing

- **Near 1850:** the Turkish regions, Stavropol (its districts of 1858 cannot be placed safely), Cahul in Moldova (not Russian in 1858). The regions of Ukraine that were Austrian (Lviv, Ivano-Frankivsk, Transcarpathia, and most of Ternopil and Chernivtsi) are in [part 4](before_1870/README.md).
- **Near 1900:** Kaliningrad, and Balıkesir, Bursa and Yalova. The other Turkish regions and those that were Austrian or Hungarian are in [part 5](eastern_1900/README.md). German Wikipedia has its districts in 1900, but after a private site whose terms we could not open.
- **Near 1950:** Moldova by region. Chelyabinsk, Sverdlovsk, Krasnodar, Stavropol, Kalmykia, Komi and the corner of Khanty-Mansiysk: our map cuts these oblasts, so their part comes from a grid of people, in [part 7](rest/README.md). It also cuts a little of Orenburg and Nenets, where hardly anybody lives; they have the whole number. Istanbul and Çanakkale in 1950 are in part 7 too, by district.
- **Three tiny pieces of Turkey** (Balıkesir, Bursa, Yalova) have only estimates, from 1950 on, in part 7.
- **2000 and 2020** are in [part 7](rest/README.md).

## Read with care

- 1858 is not a census: the book lists the "people present" (наличное населеніе) by district, and the first census came in 1897. 638,843 people of the governorate of Stavropol and of the Ural Cossacks were left out, because their land cannot be placed. The 133,795 nomads of the Inner Horde, on the lower Volga, stand only in a footnote and are left out too; in 1897 they are in.
- 1926 and 1939 are printed inside the borders of those years. So parts of Minsk, Vitebsk and Odessa (1926) and of Leningrad, Karelia and Pskov (both years) are missing (`part` below 1). For Pskov that is about 6 %, by the people of [Petseri](https://en.wikipedia.org/wiki/Petseri_County) and [Abrene](https://en.wikipedia.org/wiki/Abrene_District). For the lands joined in 1939 and 1940 the number of 1939 is an estimate of the office.
- The book does not say inside which borders its oblasts are. All years have one list, so probably those of about 1974.
- [Part 4](before_1870/README.md) has a newer number for Kaliningrad, 682,000 in 1849, from a printed book. Kaliningrad in 1846 is the sum of eleven whole districts, and of seven that are cut today, by their land. For 1933 we have only the city and an even part of the land around it. Both are rough. The areas are those of 1939 on the pages of the German Wikipedia for [Gumbinnen](https://de.wikipedia.org/wiki/Regierungsbezirk_Gumbinnen) and [Königsberg](https://de.wikipedia.org/wiki/Regierungsbezirk_Königsberg), read on 31 December 2026, and of 1910 for Tilsit and Ragnit.
- In Bessarabia we found 595 of 639 villages. Of the rural districts of Hotin (9 of 19) and Cotiugenii-Mari (12 of 16) too few are found for a good division.
- The numbers of the Faroe Islands stand in Wikipedia with "ca." and without a source. The statistics office there refuses programs.

## Pages of the German Wikipedia for East Prussia in 1846

[Kreis Gumbinnen](https://de.wikipedia.org/w/index.php?oldid=271327617), [Kreis Goldap](https://de.wikipedia.org/w/index.php?oldid=266288863), [Kreis Preußisch Eylau](https://de.wikipedia.org/w/index.php?oldid=272401746), [Kreis Pillkallen](https://de.wikipedia.org/w/index.php?oldid=267396488), [Kreis Heiligenbeil](https://de.wikipedia.org/w/index.php?oldid=271413729), [Landkreis Elchniederung](https://de.wikipedia.org/w/index.php?oldid=272094584), [Kreis Stallupönen](https://de.wikipedia.org/w/index.php?oldid=267608365), [Kreis Darkehmen](https://de.wikipedia.org/w/index.php?oldid=268124697), [Landkreis Insterburg](https://de.wikipedia.org/w/index.php?oldid=273128800), [Kreis Gerdauen](https://de.wikipedia.org/w/index.php?oldid=271780772), [Kreis Labiau](https://de.wikipedia.org/w/index.php?oldid=266289211), [Kreis Wehlau](https://de.wikipedia.org/w/index.php?oldid=266307763), [Kreis Samland](https://de.wikipedia.org/w/index.php?oldid=271022797), [Kreis Fischhausen](https://de.wikipedia.org/w/index.php?oldid=271806863), [Landkreis Tilsit](https://de.wikipedia.org/w/index.php?oldid=273406206), [Kreis Ragnit](https://de.wikipedia.org/w/index.php?oldid=266307651), [Königsberg (Preußen)](https://de.wikipedia.org/w/index.php?oldid=272698974), [Landkreis Königsberg i. Pr.](https://de.wikipedia.org/w/index.php?oldid=266288698), [Kreis Bartenstein](https://de.wikipedia.org/w/index.php?oldid=271613623) (Friedland in 1846). All of them name the Mittheilungen des Statistischen Bureau's in Berlin, volume 2, page 304 or 307; for the city of Königsberg A. Schlott, Topographisch-statistische Uebersicht, 1861.

## Repeat it

```
python research/timespan/counts/make.py
```

Made with: code `f805acdfd92532b44e33a57823b8e5f9d326d107`, private data set `03c7dcf746f9a509674a817af4ef6e011377e6fb` (`c1d3b197300b5f16dcc6012dc0e84db8ba927b5b` before we saved the drawing of 1897, the lists of GeoNames and the pages of Wikipedia there).
