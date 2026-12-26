# The Low Countries around 1470: a first map of our own

26 December 2026. **How many people lived where around 1470, and how sure can we be?** Every place has a number and an 80 % range.

![Three maps: ours, HYDE, and how sure ours is](map_1470.png)

## What came out
| | Our map | HYDE 3.5 |
|---|---:|---:|
| People in all (91,300 km²) | 3.10 million (2.87 to 3.33) | 3.24 million |
| In the 7 % of the land around the 20 largest towns (10 km) | 18 % of the people | 9 % |
| Within 10 km of Ghent | 63,000 | 18,000 |

- **HYDE's total is right, its places are not.** 17 % of the people (16 to 19) are in the wrong territory, 22 % in the wrong 28 km block.
- **HYDE lies outside our range in 15 of 21 territories.** It has too few people in Flanders (-30 %), Holland (-27 %) and Brabant (-18 %), and twice as many in Luxembourg.
- 83 % of the people on our map rest on a list or a known town size. The rest was filled from the neighbours.

![Territories: our range and HYDE](territories_1470.png)

## Can a gap be filled from its neighbours?
We hid 16 territories, one whole territory at a time, and filled the countryside from the others.

| Method | Total of the hidden territory is off by a factor of | People in the wrong block inside it |
|---|---:|---:|
| neighbours + land, towns and HYDE | 1.25 | 10.5 % |
| **neighbours** | **1.26** | **9.8 %** |
| HYDE, scaled to the other territories | 1.39 | 13.7 % |
| land, towns and HYDE | 1.41 | 12.2 % |
| HYDE as it is | 1.46 | 13.7 % |
| same density everywhere | 1.46 | 12.6 % |

- **Yes, roughly.** On average the total is off by about a quarter. That is better than HYDE in 11 of 16 territories, and the pattern inside is better in 13 of 16. Over all 16 the gain in the totals is probably real (90 % interval of the difference: 3 to 31 %).
- **The ranges are honest.** 14 of 16 totals and 81 % of the single areas lie inside the 80 % range. The two misses are Namur, whose list has taxpayers only, and Utrecht.
- **Soil, towns and HYDE did not help** once the neighbours were known. So the map uses the neighbours only.
- **A mistake, found and fixed.** The first version ignored that places with much land are thinner. Its totals were too high in 13 of 16 cases, now it is 10 of 16. In the map the filled land went down by 10 %.
- The method was improved and chosen on the same 16 territories, so its lead may look a little better than it is.

Table: [hidden_territories.csv](hidden_territories.csv).

## How few counts are enough?
We took counts away from the countryside (5,514 counted places on 58,500 km²) and rebuilt the map from the rest, ten times for every step.

![Error against the number of counts that are left](thinned.png)

| What is left | People in the wrong 28 km block | |
|---|---:|---|
| HYDE | 19 % | |
| 10 district totals | 14 % | one per 77 x 77 km |
| **25 district totals** | **10 %** | one per 48 x 48 km |
| 50 district totals | 7 % | one per 34 x 34 km |
| 100 district totals | 6 % | one per 24 x 24 km |
| 50 single villages | 15 % (12 to 19) | |
| 250 single villages | 10 % | |
| 1,000 single villages | 7 % | |
| full lists for a quarter of the land | 15 % (11 to 19) | four territories |
| full lists for half of the land | 9 % (6 to 11) | eight territories |

- **District totals are worth the most.** 25 of them do the work of about 250 single villages.
- **The rule of thumb: one total per 50 x 50 km halves HYDE's error.** This holds for blocks of 28 km (10 against 19 %), 56 km (7 against 17 %) and 111 km (3 against 8 %).
- **Below that it breaks.** With 25 villages or fewer, or lists for less than a seventh of the land, the result is a gamble and often worse than HYDE.
- **Inside a district, HYDE's pattern does not help.** From five districts on, spreading people evenly is better.
- Not in this test: the towns, errors in the totals themselves, and other regions and times.

**What it means for the plan.** England's 39 counties (58 km wide on average) and Japan's 68 provinces (65 km) are about fine enough. China's 17 provinces are not: they are 480 km wide. China needs counts by prefecture. They exist: [research/china](../china/README.md). Table: [thinned.csv](thinned.csv).

## How it was made
1. **Lists.** 28 lists from 1434 to 1541 (87 % of the counted people come from lists of 1458 to 1477), and for Flanders the estimates of Prevenier 1983 for what the list of 1469 leaves out. 5,656 counted areas, about 400,000 households. Which list speaks for a place: `PRIORITY` in [evidence.py](evidence.py).
2. **Towns.** 236 town sizes for 1450 (Stabel 2008). They are used where the list leaves the town out: Ghent, Bruges, Lille, Mons and others.
3. **People per household.** About 5 in villages and 4 in towns, as in Blockmans and Prevenier 1999. The lists that give both say the same: 4.6 in Warneton in 1470, 4.1 in Leiden in 1574, 4.8 in 29 places of Holland in 1622, 5.2 in Drenthe in 1630.
4. **Not counted.** Lists that name the poor get 0 to 6 % more households, lists that do not say get 0 to 25 %, lists of taxpayers 10 to 70 %. Where the poor are named, they are 15 to 34 % of the households.
5. **Other years.** Where the same places were counted twice, the change is known: Holland lost 12 % from 1477 to 1514, the district of Bastogne in Luxembourg 3 % from 1469 to 1541. Elsewhere the range gets wider with every year.
6. **Gaps.** A smooth pattern in space and the size of the place, learned from 5,500 counted villages, with its uncertainty. For Zeeland, Utrecht and Friesland the total of the province is known and was kept.
7. **1,000 possible worlds** draw all of this again and again. The map shows their mean and the range that holds 80 % of them.

## Checks against numbers we did not use
| | Historians | Our map |
|---|---:|---:|
| Flanders, about 1470 | 705,000 (Blockmans and Prevenier 1999), 730,000 (Thoen and Soens) | 726,000 (661,000 to 796,000) |
| Overijssel, 1500 | 55,000 (Paping 2014) | 59,000 (52,000 to 66,000) |
| Groningen, 1500 | 58,000 (Paping 2014) | 45,000 (28,000 to 65,000) |
| Brabant, about 1470 | 399,000 to 410,000 | 485,000 (439,000 to 531,000), with Mechelen, Maastricht and the small lordships inside it; the counted part alone gives about 410,000 |
| Holland, 1450 and 1500 | 254,000 and 277,000 (Paping 2014) | 290,000 (259,000 to 321,000) |

Flanders is no full check, because both use the count of 1469. For the whole region the literature gives 2.3 to 2.6 million. Our land is larger (Vermandois, Cambrai, Groningen, Drenthe and others), and we add households that the lists may have left out.

## Weak points
- **Liège was destroyed in 1468.** The list of 1470 has 667 households there, before the war it was about 20,000 people. We use about 7,000 with a very wide range (2,600 to 13,700).
- **Drenthe has no list** and Groningen and Cambrai almost none. These numbers are guesses from the neighbours.
- **The coast around Bruges:** only the total of the district is known. How it is spread over the villages is a guess.
- **Some villages look too empty,** such as Oostkamp near Bruges, because the list has only a part of them.
- **HYDE for 1470** is a value between its maps of 1400 and 1500. We have no map file for 1500: its province totals of that year were spread like its map of 1400. That does no harm, because inside each province HYDE's maps of 1400 and 1600 have the same pattern.
- The ranges cover what we know to be unsure. Errors in the old lists themselves come on top.

## Files
| File | Content |
|---|---|
| [map_1470.csv](map_1470.csv) | 9,956 areas: people, range, HYDE, source list, and the place IDs of the atlas |
| [territories_1470.csv](territories_1470.csv) | the 21 territories |
| `evidence.py`, `fill.py`, `make_map.py`, `thin.py`, `draw.py` | the five steps, in this order; the start of each file says what it needs |

The map data is **CC BY-SA 4.0**, because it is made from [(Re)counting the Uncounted](https://doi.org/10.34894/V06QW8) by Stapel, Flens, Vaccari and Versmissen and the [Historical Atlas of the Low Countries](https://doi.org/10.34894/BTKFHV) by Stapel ([paper](https://doi.org/10.1163/24523666-bja10033)). HYDE 3.5: Klein Goldewijk and others, CC BY 3.0.

## Sources for the numbers above
- Town sizes: Stabel 2008, from the list `VAR1450a`; Flanders: Prevenier 1983, from the list `FL1469b`. Both are in (Re)counting the Uncounted.
- 5 people per rural and 4 per urban household, Flanders 705,000, Brabant 399,000: Blockmans and Prevenier 1999, The Promised Lands, table 4, quoted by [the University of St Andrews](https://flemish.wp.st-andrews.ac.uk/2015/11/27/medieval-and-early-modern-migration-from-flanders/). We did not see the book itself.
- 2.5 million in all, Flanders 730,000, Brabant 410,000: [Thoen and Soens](https://core.ac.uk/download/55720065.pdf). 2.6 million, 34 % of them in towns: [Blockmans 1987](https://scholarlypublications.universiteitleiden.nl/access/item%3A2721460/view).
- Bruges, and how historians choose people per household: [Dumolyn 1999](https://core.ac.uk/download/55751019.pdf). Ypres in the 15th century, 3.2 to 4.3 people per household: [Pirenne 1903](https://orbi.uliege.be/bitstream/2268/332122/1/Pirenne_1903_Vierteljahrschrift_1.pdf).
