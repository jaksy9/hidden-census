# The Low Countries before 1700: first look

26 December 2026. The Dutch numbers of the first two parts come from the PDF of Paping's paper (appendix C), read by code. From 1500 on, cities plus countryside match the printed totals within 4,000 people. They are not in this repository, because the paper allows personal use only. `fetch` asks for the PDF.

## What HYDE 3.5 does here
From HYDE's own province table (`subpop_4apr2025`), without any borders of ours:

- **The shares stand still from 1000 to 1400, and again from 1700 to 1800.** Between 1400 and 1700 every province follows an exact straight line.
- **Holland is almost empty in 1400:** 15,600 people in the two provinces of today, 2.5 % of the country. Paping gives 218,000, about 27 %: 74,000 in towns and 144,000 in the countryside. His countryside number follows Van Bavel and Van Zanden 2004.
- From 1500 on, HYDE is much closer.

## Which years are fair to hide
**Many of the 50-year values are calculated, not counted.** For North Brabant, for example, the paper has evidence for 1526 and 1665, so its values for 1550 and 1600 lie on steady growth between them. A first comparison hid 1600 and 1700 as well and made the simple rule look far too good (0.5 % for 1600). Only years with evidence nearby in almost every province are used now: about 1500, 1650, 1750 and 1800.

| Hidden year | Known years | Provinces | Steady growth | HYDE 3.5 |
|---|---|---:|---:|---:|
| 1650 | 1500 and 1750 | 10 | 10.5 % | 15.6 % (map of 1600) |
| 1750 | 1650 and 1800 | 10 | 2.9 % | 7.0 % |

People in the wrong province. For 1500, four provinces have only a rough value, in brackets in the paper. Without them, 1650 gives 11.5 % against 18.0 %.

## Brabant and Hainaut: real counts before 1700
The collection (Re)counting the Uncounted holds 1,137 digitised lists. Two regions have several complete counts of all households in the same places, so they can be tested without any calculated values.

| Region | Hidden year | Known years | Typical miss of steady growth | Same, total given |
|---|---|---|---:|---:|
| Brabant, 51 districts | 1464 | 1437 and 1526 | 6.4 % | 4.8 % |
| | 1472 | | 12.9 % | 7.1 % |
| | 1480 | | 13.1 % | 9.4 % |
| | 1496 | | **52.8 %** | 18.6 % |
| Hainaut, 483 places | 1458 | 1444 and 1540 | 10.0 % | 11.4 % |
| | 1531 | | 32.1 % | 16.9 % |

- **1496 is the test case for a disaster.** Brabant fell from 85,862 to 74,877 households after 1480 and stood at 104,595 in 1526. The loss was very uneven: Heverlee went from 369 to 61 households, while the district of Antwerp grew from 5,479 to 6,586.
- **These are households, not people.** That does not matter for shares and growth as long as households keep their size.
- **Check against the literature:** for 1472 a study gives about 17,000 houses in the district of Brussels, about 6,700 of them in the city ([PDF](https://pure.uva.nl/ws/files/15604356/The_knighthood_in_and_around_late_medieval_Brussels.pdf)). The lists give 16,707 and 6,731.
- **Weak point in Hainaut:** the total rises by 37 % in nine years, from 1531 to 1540. The later count was probably more complete.
- No disaster was added to our list for these two regions, because we had seen the numbers first.

## Holland, 1494 to 1732
Four lists cover the same ground: hearths in 1494, houses in 1514, 1632 and 1732. The places were joined until every area is covered by all four, which leaves 145 areas in 11 districts and 22,738, 25,991, 69,596 and 93,702 hearths or houses.

| Hidden year | Known years | Typical miss of steady growth | Same, total given |
|---|---|---:|---:|
| 1514 | 1494 and 1732 | 14.1 % | 12.1 % |
| 1632 | 1494 and 1732 | 31.5 % | 31.1 % |

- **1632 falls in the boom.** Steady growth expects 31 % too few houses, because Holland grew most before 1632. Amsterdam and what is counted with it: 1,999, 2,622, 16,053 and 26,375.
- **Not in the test:** Leiden and Dordrecht (missing in 1494), Delft and Rotterdam (no number for Rotterdam in 1514).
- A house in a town held more people than a house in a village, so the towns are rather too small in these numbers.

## HYDE on the old borders
The [Historical Atlas of the Low Countries](https://doi.org/10.34894/BTKFHV) draws the borders of 1500, and [a table](https://doi.org/10.34894/5LRQHF) links the lists to it. So HYDE can be summed over the very places that were counted.

**Ten territories around 1470, against HYDE's map of 1500:**

| Territory | Year | Households | HYDE, people | People per household | Share counted | Share in HYDE |
|---|---:|---:|---:|---:|---:|---:|
| Brabant | 1464 | 91,352 | 358,600 | 3.9 | 30.0 % | 20.1 % |
| Flanders, part | 1469 | 58,623 | 340,800 | 5.8 | 19.2 % | 19.1 % |
| Holland | 1477 | 39,500 | 148,100 | 3.7 | 13.0 % | 8.3 % |
| Hainaut | 1458 | 27,602 | 261,600 | 9.5 | 9.1 % | 14.6 % |
| Artois | 1469 | 26,991 | 194,500 | 7.2 | 8.9 % | 10.9 % |
| Liège | 1470 | 24,365 | 174,100 | 7.1 | 8.0 % | 9.7 % |
| Amiens | 1469 | 12,215 | 145,000 | 11.9 | 4.0 % | 8.1 % |
| Vermandois | 1469 | 11,270 | 101,400 | 9.0 | 3.7 % | 5.7 % |
| Boulogne | 1469 | 6,395 | 38,100 | 6.0 | 2.1 % | 2.1 % |
| Ponthieu | 1469 | 6,255 | 24,500 | 3.9 | 2.1 % | 1.4 % |

- **15.5 % of the people are in the wrong territory,** 20.2 % with HYDE's map of 1400. If a household held between 4 and 6 people, different from territory to territory, it is 13 to 20 %.
- A household had about four to five people. So 9 to 12 people per household (Hainaut, Amiens, Vermandois) mean that HYDE has far too many people there, or that the lists missed many.
- **The biggest towns are missing from most lists of the south:** Ghent, Bruges, Ypres, Lille, Arras, Amiens, Mons, Valenciennes and others, and Leiden and Dordrecht in Holland. Their places are left out of HYDE's sum too. HYDE's grid could still spill some of their people into the villages around them, so we repeated the comparison without everything within 8 and 12 km of 36 missing towns: 15.7 and 16.1 %. The districts of Hainaut (19.5 to 20.5 %) and Holland (25 to 28 %) hardly change either.
- **Holland in 1400 is almost empty on HYDE's map:** 18,500 people in the area where 39,500 households were counted in 1477. In 1500 it has 148,100.

HYDE's numbers for 1500 are its province totals of that year, spread like its map of 1400. There is no map file for 1500 here. Inside each province its maps of 1400 and 1600 have the same pattern, so the file would change nothing.

More on this: [our own map of 1470](../map_1470/README.md).

**Inside the three regions, people in the wrong district:**

| Region | Steady growth | HYDE 3.5 |
|---|---:|---:|
| Brabant, 4 quarters, 1464 to 1496 | 2.9 % | 4.4 % |
| Hainaut, 13 provostships, 1458 and 1531 | 4.8 % | 20.5 % |
| Holland, 11 districts, 1514 and 1632 | 5.7 % | 27.7 % |

- **Is Holland's 28 % real?** The test leaves out four towns, so it was repeated with complete lists. 1477 and 1494, same kind of districts: 26 %. 1514, 1632 and 1732, by the 32 to 47 districts of the atlas: 23, 34 and 33 %. The gaps are not the reason.
- **Equal blocks of land,** so that the size of the districts plays no part. Complete lists, five positions of the grid:

| List | 28 x 28 km | 56 x 56 km |
|---|---:|---:|
| Holland 1514, 1632, 1732 | 21, 29, 29 % | 12, 21, 19 % |
| Brabant 1464, 1526 | 15, 15 % | 9, 7 % |
| Hainaut 1458, 1540 | 22, 18 % | 19, 15 % |

- **The main reason in Holland is the towns.** Around Amsterdam and the Gooi: 20 % of the houses in 1632, 4 % of HYDE's people in 1600. Kennemerland and Rijnland get too many.
- 38 of Hainaut's 483 places are not in the atlas and were left out here.

**Next candidate:** Luxembourg 1495, 1541 and 1552. Only 1541 is linked to the atlas so far, so a test over time needs the other two matched by name.

## Sources
- Richard Paping 2014, General Dutch population development 1400-1850: cities and countryside, [University of Groningen](https://pure.rug.nl/ws/portalfiles/portal/15865622/articlesardinie21sep2014.pdf), appendix C. Provisional estimates by province, every 50 years. Appendix B names the evidence for each province.
- [(Re)counting the Uncounted](https://doi.org/10.34894/V06QW8), Stapel, Flens, Vaccari and Versmissen, CC BY-SA 4.0: 1,137 digitised lists of hearths, houses, communicants and people. 930 of them are older than 1800. The site keeps automated programs out, so a person has to download it. `tools/build_low_countries.py` makes our three tables from this ZIP and the two below.
- [Links between the lists and the atlas](https://doi.org/10.34894/5LRQHF) and [Historical Atlas of the Low Countries, 1350-1800](https://doi.org/10.34894/BTKFHV), also downloaded by hand, both CC BY-SA 4.0. The atlas is by Rombert Stapel, who asks to cite his paper: [Stapel 2023](https://doi.org/10.1163/24523666-bja10033).

## A reading error, found by the totals
In the paper's countryside table, Drenthe, Friesland and Utrecht have empty cells at the left. The reading tool moved the numbers to the left. With the numbers moved back to the right, 1500, 1550 and 1600 add up (-1,000, +2,000 and 0), and the printed page confirms it. It is the same mistake as in the Chinese and Italian tables, see [number-check.md](../../docs/number-check.md).
