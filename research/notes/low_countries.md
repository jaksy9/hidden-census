# The Low Countries before 1700: first look

26 December 2026. The Dutch numbers were read by eye from the pages of Paping's paper (appendix C), and every column adds up to its printed total within 4,000 people, except the countryside in 1400 and 1450, where the paper leaves cells empty. They are not in this repository, because the paper states no terms of use.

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

## Sources
- Richard Paping 2014, General Dutch population development 1400-1850: cities and countryside, [University of Groningen](https://pure.rug.nl/ws/portalfiles/portal/15865622/articlesardinie21sep2014.pdf), appendix C. Provisional estimates by province, every 50 years. Appendix B names the evidence for each province.
- [(Re)counting the Uncounted](https://doi.org/10.34894/V06QW8), Stapel, Flens, Vaccari and Versmissen, CC BY-SA 4.0: 1,137 digitised lists of hearths, houses, communicants and people. 930 of them are older than 1800. **Not downloaded yet:** the site keeps automated programs out, so a person has to fetch it.

## A reading error, found by the totals
In the paper's countryside table, Drenthe, Friesland and Utrecht have empty cells at the left. The reading tool moved the numbers to the left. With the numbers moved back to the right, 1500, 1550 and 1600 add up (-1,000, +2,000 and 0), and the printed page confirms it. It is the same mistake as in the Chinese and Italian tables, see [number-check.md](../../docs/number-check.md).
