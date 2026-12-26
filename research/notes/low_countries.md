# The Low Countries before 1700: first look

26 December 2026. The Dutch numbers come from the PDF of Paping's paper (appendix C), read by code. From 1500 on, cities plus countryside match the printed totals within 4,000 people. They are not in this repository, because the paper allows personal use only. `fetch` asks for the PDF.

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

**Still missing:** the old borders. With the Historical Atlas of the Low Countries ([hdl:10622/PGFYTM](https://hdl.handle.net/10622/PGFYTM)) and its links to the lists ([hdl:10622/9ZTT0C](https://hdl.handle.net/10622/9ZTT0C)), HYDE could be compared with all of these regions. Good candidates for more tests: Luxembourg 1495, 1541 and 1552, and Holland 1494, 1514, 1622, 1632 and 1732.

## Sources
- Richard Paping 2014, General Dutch population development 1400-1850: cities and countryside, [University of Groningen](https://pure.rug.nl/ws/portalfiles/portal/15865622/articlesardinie21sep2014.pdf), appendix C. Provisional estimates by province, every 50 years. Appendix B names the evidence for each province.
- [(Re)counting the Uncounted](https://doi.org/10.34894/V06QW8), Stapel, Flens, Vaccari and Versmissen, CC BY-SA 4.0: 1,137 digitised lists of hearths, houses, communicants and people. 930 of them are older than 1800. The site keeps automated programs out, so a person has to download it. `tools/build_low_countries.py` makes our two tables from the ZIP.

## A reading error, found by the totals
In the paper's countryside table, Drenthe, Friesland and Utrecht have empty cells at the left. The reading tool moved the numbers to the left. With the numbers moved back to the right, 1500, 1550 and 1600 add up (-1,000, +2,000 and 0), and the printed page confirms it. It is the same mistake as in the Chinese and Italian tables, see [number-check.md](../../docs/number-check.md).
