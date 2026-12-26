# The Low Countries around 1470: a first map of our own

26 December 2026. **How many people lived where around 1470, and how sure can we be?** Every place has a number and an 80 % range.

![Three maps: ours, HYDE, and how sure ours is](map_1470.png)

## What came out
| | Our map | HYDE 3.5 |
|---|---:|---:|
| People in all (91,300 km²) | 3.16 million (2.92 to 3.40) | 3.24 million |
| In the 7 % of the land around the 20 largest towns (10 km) | 18 % of the people | 9 % |
| Within 10 km of Ghent | 63,000 | 18,000 |

- **HYDE's total is right, its places are not.** 17 % of the people (16 to 18) are in the wrong territory, 22 % in the wrong 28 km block.
- **HYDE lies outside our range in 16 of 21 territories.** It has too few people in Flanders (-30 %), Holland (-30 %) and Brabant (-19 %), and twice as many in Luxembourg.
- 82 % of the people on our map rest on a list or a known town size. The rest was filled from the neighbours.

![Territories: our range and HYDE](territories_1470.png)

## Can a gap be filled from its neighbours?
We hid 16 territories, one whole territory at a time, and filled the countryside from the others.

| Method | Total of the hidden territory is off by a factor of | People in the wrong block inside it |
|---|---:|---:|
| **neighbours only** | **1.28** | **10.9 %** |
| neighbours + land, towns and HYDE | 1.29 | 11.3 % |
| land, towns and HYDE | 1.39 | 12.2 % |
| HYDE, scaled to the other territories | 1.39 | 13.7 % |
| HYDE as it is | 1.46 | 13.7 % |
| same density everywhere | 1.46 | 12.6 % |

- **Yes, roughly.** On average the total is off by a quarter or so. That is better than HYDE, but not by much: in 10 of 16 territories. Over all 16 the gain is probably real (90 % interval of the difference: 1 to 28 %).
- **The ranges are honest.** 14 of 16 totals and 83 % of the single areas lie inside the 80 % range. The two misses are Namur, whose list has taxpayers only, and Guelders.
- **Soil, towns and HYDE did not help** once the neighbours were known. So the map uses the neighbours only.
- The method was chosen on the same 16 territories, so its lead may look a little better than it is.

Table: [hidden_territories.csv](hidden_territories.csv).

## How it was made
1. **Lists.** 28 lists from 1434 to 1541 (87 % of the counted people come from lists of 1458 to 1477), and for Flanders the estimates of Prevenier 1983 for what the list of 1469 leaves out. 5,656 counted areas, about 400,000 households. Which list speaks for a place: `PRIORITY` in [evidence.py](evidence.py).
2. **Towns.** 236 town sizes for 1450 (Stabel 2008). They are used where the list leaves the town out: Ghent, Bruges, Lille, Mons and others.
3. **People per household.** About 5 in villages and 4 in towns, as in Blockmans and Prevenier 1999. The lists that give both say the same: 4.6 in Warneton in 1470, 4.1 in Leiden in 1574, 4.8 in 29 places of Holland in 1622, 5.2 in Drenthe in 1630.
4. **Not counted.** Lists that name the poor get 0 to 6 % more households, lists that do not say get 0 to 25 %, lists of taxpayers 10 to 70 %. Where the poor are named, they are 15 to 34 % of the households.
5. **Other years.** Where the same places were counted twice, the change is known: Holland lost 12 % from 1477 to 1514, the district of Bastogne in Luxembourg 3 % from 1469 to 1541. Elsewhere the range gets wider with every year.
6. **Gaps.** A smooth pattern in space, learned from 5,500 counted villages, with its uncertainty. For Zeeland, Utrecht and Friesland the total of the province is known and was kept.
7. **1,000 possible worlds** draw all of this again and again. The map shows their mean and the range that holds 80 % of them.

## Checks against numbers we did not use
| | Historians | Our map |
|---|---:|---:|
| Flanders, about 1470 | 705,000 (Blockmans and Prevenier 1999), 730,000 (Thoen and Soens) | 725,000 (660,000 to 794,000) |
| Overijssel, 1500 | 55,000 (Paping 2014) | 59,000 (52,000 to 66,000) |
| Groningen, 1500 | 58,000 (Paping 2014) | 51,000 (30,000 to 75,000) |
| Brabant, about 1470 | 399,000 to 410,000 | 490,000 (443,000 to 536,000), with Mechelen, Maastricht and the small lordships inside it; the counted part alone gives about 410,000 |
| Holland, 1450 and 1500 | 254,000 and 277,000 (Paping 2014) | 303,000 (270,000 to 335,000) |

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
| `evidence.py`, `fill.py`, `make_map.py`, `draw.py` | the four steps, in this order; the start of each file says what it needs |

The map data is **CC BY-SA 4.0**, because it is made from [(Re)counting the Uncounted](https://doi.org/10.34894/V06QW8) by Stapel, Flens, Vaccari and Versmissen and the [Historical Atlas of the Low Countries](https://doi.org/10.34894/BTKFHV) by Stapel ([paper](https://doi.org/10.1163/24523666-bja10033)). HYDE 3.5: Klein Goldewijk and others, CC BY 3.0.

## Sources for the numbers above
- Town sizes: Stabel 2008, from the list `VAR1450a`; Flanders: Prevenier 1983, from the list `FL1469b`. Both are in (Re)counting the Uncounted.
- 5 people per rural and 4 per urban household, Flanders 705,000, Brabant 399,000: Blockmans and Prevenier 1999, The Promised Lands, table 4, quoted by [the University of St Andrews](https://flemish.wp.st-andrews.ac.uk/2015/11/27/medieval-and-early-modern-migration-from-flanders/). We did not see the book itself.
- 2.5 million in all, Flanders 730,000, Brabant 410,000: [Thoen and Soens](https://core.ac.uk/download/55720065.pdf). 2.6 million, 34 % of them in towns: [Blockmans 1987](https://scholarlypublications.universiteitleiden.nl/access/item%3A2721460/view).
- Bruges, and how historians choose people per household: [Dumolyn 1999](https://core.ac.uk/download/55751019.pdf). Ypres in the 15th century, 3.2 to 4.3 people per household: [Pirenne 1903](https://orbi.uliege.be/bitstream/2268/332122/1/Pirenne_1903_Vierteljahrschrift_1.pdf).
