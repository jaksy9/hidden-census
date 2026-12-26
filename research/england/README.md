# England around 1086, 1290 and 1377
26 December 2026. **Does our method also work across the Black Death?** People on squares of 10 km, with an 80 % range for every square.

![Nine maps: our estimate, HYDE, and HYDE against our estimate for 1086, 1290 and 1377](england_maps.png)

## What came out
| | Our estimate, millions | HYDE, millions | HYDE: people in the wrong county | HYDE: people in the wrong 10 km square | HYDE outside our range |
|---|---:|---:|---:|---:|---:|
| 1086 | 1.7 (1.4 to 2.1) | 1.9 | 25 % | 37 % | 1,060 of 1,412 squares |
| 1290 | 4.8 (4.1 to 5.5) | 4.7 | 21 % | 29 % | 743 of 1,412 |
| 1377 | 2.5 (2.2 to 2.9) | 2.1 | 16 % | 25 % | 749 of 1,412 |

- **HYDE's totals are close, its places are not.** It has the plague in the total of the country. But every county keeps exactly the same share from 1100 to 1600.
- **The counties did not lose the same.** Between 1290 and 1377 Norfolk lost about 64 % of its people, Leicestershire about 13 %. (These are historians' numbers, and 1290 is not a count.)
- **The biggest single miss is Norfolk:** 487,000 people around 1290, HYDE has 107,000.
- **In 1086 HYDE has far too many people in the north.** Domesday Book shows Yorkshire nearly empty after the war of 1069 and 1070. HYDE has 4.6 times as many people there.

## Does it work across the Black Death?
![Two tests: whole counties hidden, and the pattern inside two counties](england_tests.png)

**Yes, for whole counties.** We hid each county and estimated it.

| Hidden | From two other years | From the neighbours | The other side of the plague, unchanged | HYDE |
|---|---:|---:|---:|---:|
| 1290 | 12 % (1086 and 1377) | 10 % | 11 % (1377) | 21 % |
| 1377 | 7 % (1290 and 1600) | 10 % | 11 % (1290) | 16 % |

Share of the people in the wrong county. The plague moved 11 % of the shares between the counties. A single county filled from its neighbours is typically off by a factor of 1.2, and 8 of 10 are within 1.3 to 1.5.

**Inside a county too.** For two counties we have the taxpayers of nearly every village in 1377: all of Wiltshire (529 receipts, 44,996 people) and four hundreds of Leicestershire (197 places, 17,902 people). Every method got the right total and had to find the pattern.

| People in the wrong 10 km square | Wiltshire | Leicestershire |
|---|---:|---:|
| **our mix: a third Domesday, a third villages of today, a third even** | **11 %** | **10 %** |
| spread evenly | 13 % | 13 % |
| villages of today | 15 % | 16 % |
| Domesday Book alone | 16 % | 17 % |
| HYDE | 24 % | 20 % |

- **HYDE is worse than spreading the people evenly.** Its densest belt runs from Bristol to London. In the Middle Ages it lay in the east.
- **A count that is 291 years old does not help much alone.** Mixed with two other simple clues it does.
- With other positions of the grid the numbers are 12 to 13 % for our mix and 21 to 22 % for HYDE. All sizes are in [england_tests.csv](england_tests.csv).
- The mix was chosen after a few tries on the same two counties, so its lead over "spread evenly" may be a little too good. Its lead over HYDE is much larger than that.

## How the numbers are made
- **County totals:** [Broadberry, Campbell and van Leeuwen 2010](https://warwick.ac.uk/fac/soc/economics/seminars/seminars/conferences/venice3/programme/english_medieval_population.pdf), table 8B.
- **1086 inside a county:** the households of 10,195 places of Domesday Book, placed on the map by the [Hull Domesday Project](https://digitalcollections.hull.ac.uk/collections/3t945r28b), from the open table [domesday-destiny](https://github.com/Tristan-Hotham/domesday-destiny). 32 towns have their own number, because Domesday Book leaves out London and Winchester and counts others badly.
- **1290 and 1377 inside a county:** the mix above, plus 41 towns with known taxpayers in 1377. For 1290 they grow like the country.
- **1377 in Wiltshire and most of Leicestershire:** the taxpayers themselves.
- **Ranges:** 3,000 versions of every map with three kinds of error.

| Error (spread, in log units) | 1086 | 1290 | 1377 | Where it comes from |
|---|---:|---:|---:|---|
| whole country | 0.15 | 0.12 | 0.12 | our judgement, from how far historians' totals are apart (1377: 2.2 to 3.2 million) |
| county | 0.15 | 0.25 | 0.10 | our judgement; 0.5 in the five northern counties of 1086, 0.25 in Cheshire and Durham in 1377, where the counts are missing |
| 10 km square | 0.20 | 0.24 | 0.24 | the test in two counties; 0.1 where the villages are known |

## Limits
- **1290 is no count.** Its county shares are a historian's estimate from estates (Campbell 2008). So the test across the plague uses one real count and one estimate.
- The pattern inside counties is tested in two counties of the south and the midlands, not in the north. Villages of today include mining and factory villages there.
- In Leicestershire the lists add up to less than their part of the county total. We used their pattern, not their sum.
- Cornwall in 1290 is too low, because the tin miners are missing in the source.
- The church tax of 1291 has a value for every parish and could improve 1290. The [database](https://www.dhi.ac.uk/taxatio/) keeps programs out, but the UK Data Service holds a copy (study 3897).

## What may be passed on
| Source | Rights | What we do |
|---|---|---|
| Domesday places, Hull | CC BY-NC-SA 4.0 | used; so the two pictures here are CC BY-NC-SA 4.0 too |
| [Historic County Borders Project](https://county-borders.co.uk) | free for all uses, asks to be named | used for the borders. This page made use of data provided by the Historic County Borders Project |
| [OS Open Names](https://www.ordnancesurvey.co.uk/products/os-open-names) | Open Government Licence. Contains OS data © Crown copyright and database right 2026 | used for villages and positions |
| Victoria County History: [Wiltshire 4](https://www.british-history.ac.uk/vch/wilts/vol4/pp304-313), Leicestershire 3 | all rights reserved | village numbers used for the test and the map, not in this repo |
| county totals of 2010 | no terms stated | not in this repo. The finished table of squares contains them, so it is not here either |

## How to repeat it
Put the files named at the top of `england_ground.py` and `polltax_places.py` into one folder, set `ENGLAND` to it and `HYDE` to the HYDE maps. Then run `england_ground.py`, `polltax_places.py`, `england_maps.py`, `england_tests.py` and `draw_england.py`.
