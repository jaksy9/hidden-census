# China by prefecture
26 December 2026. A search for counts below the province level, 1000 to 1820, and a first test of HYDE with them.

**Result: the counts exist, they are free, and they are good enough.** The old Chinese handbooks print a number for every prefecture. They are out of copyright, and their text is on Chinese Wikisource. We read out 1,315 values and one value for each of 1,362 Ming counties.

## What we have
| Year | Book | Values | What was counted | Weak point |
|---|---|---:|---|---|
| 1080 | 元豐九域志 | 283 prefectures | registered households | only the Song empire, without the far north |
| 1102 | 宋史 地理志 | 247, and 51 more of 1080 | registered households | persons are mostly men only, so use the households |
| 1207 | 金史 地理志 | 182 | registered households | the north only |
| 1290 | 元史 地理志 | 156, and 14 of other years | households and persons | **the north is much too low**: old lists of 1252 and 1270 |
| 1393, 1491, 1578 | 明史 地理志 | 18, 28, 28 | tax households | only the two capital regions; a tax list, not a count |
| 1461 | 明一統志 | **1,362 counties** | li, in theory 110 households each | tells the relative size at best |
| 1820 | 嘉慶重修一統志 | 268, and 8 without a count | **people of all ages** | a few impossible values |

- The table is [counts.csv](counts.csv), the counties are in [ming_counties_1461.csv](ming_counties_1461.csv). Names are as in the books.
- **The gap: 1300 to 1800.** No book gives real counts for the whole empire in this time. The historian Cao Shuji has estimates by prefecture for 1393, 1580, 1630, 1680 and 1776 ([book, 2024](https://cqh.hku.hk/?p=20439)). They are under copyright, and we found no open file.
- 980 (太平寰宇記) also has counts, but its text is mostly not typed on Wikisource yet.

## Are our numbers right?
| Check | Result |
|---|---|
| 1820 against another reading of the same book ([Zheng and Wu 2026](https://doi.org/10.1038/s41597-026-07086-6)) | 255 of 277 the same to the last person, most others differ in one sign |
| 1102 against their table | 282 of 292 the same |
| 1820, prefectures added up against the printed totals | 14 of 19 regions within 0.5 %, 5 of them exact |
| 1080 against 1102, 182 prefectures in both | strongly related (0.97) |
| Jinhua against [Wu and Bol](https://chinalocal.omeka.fas.harvard.edu/jinhua-population) | the same in 1102, 1290 and 1820; 0.4 % off in 1080 |

**Six values of 1820 were corrected**, each with its reason in the table. Two are mistakes of the old book itself, seen on the photos of the pages: Quzhou has 150,936 people in 166,650 households, and Anqing is 3.7 million short of its province's total. We took both from the province total, so they are estimates. For Anhui and Zhejiang the check against the total is therefore no proof.

## HYDE against these counts
Everything is compared as shares of the total. Table: people in the wrong prefecture.

| | 1102, 293 prefectures | 1820, 261 prefectures |
|---|---:|---:|
| **HYDE** | **30 %** | **24 %** |
| HYDE, with the right total for every province | 20 % | 18 % |
| right total for every province, spread evenly | 20 % | 27 % |
| spread evenly over everything | 32 % | 41 % |

- **Around 1100 HYDE is hardly better than knowing nothing** (30 against 32 %). It has far too few people in Jiangxi, Shaanxi, Fujian and around Chengdu, and far too many in the far south.
- **Around 1820 its pattern inside the provinces does help** (18 against 27 %). In the Low Countries it did not.
- HYDE 3.2.1 of 1100 and HYDE 3.5 of 1800 were used. HYDE 3.5 of 1000 and 1300 give the same 30 %.

## Are prefectures fine enough?
A test with real counts of 674 counties in 110 prefectures (from Zheng and Wu, after Cao Shuji). People in the wrong place:

| What is known | county, about 44 km | 56 km block | 111 km block |
|---|---:|---:|---:|
| HYDE | 32 % | 28 % | 25 % |
| province totals, HYDE inside | 25 % | 20 % | 17 % |
| prefecture totals, spread evenly | 25 % | 18 % | 13 % |
| **prefecture totals, HYDE inside** | **20 %** | **13 %** | **9 %** |

**Yes, for maps with blocks of 50 km and more.** There the total of every prefecture halves HYDE's error. For single counties a fifth stays wrong. The county values of 1461 may help there; that is not tested yet.

Not in this test: errors in the prefecture totals themselves. The 110 prefectures lie mostly in the south.

## What may be passed on
| Source | Rights | What we do |
|---|---|---|
| the seven old books | out of copyright; Wikisource text is CC BY-SA | numbers are in this repo |
| [Zheng and Wu 2026](https://doi.org/10.6084/m9.figshare.30518417): prefecture shapes and county tables | no licence stated | used for checks only, not in the repo |
| [CHGIS V6](https://chgis.fas.harvard.edu/data/chgis/v6/): official old borders | free for research, may not be passed on | not downloaded: Harvard's archive is closed until about 4 January 2027 |
| [Song gazetteer](https://d-scholarship.pitt.edu/44108/): 980 and 1085 | two different licences are named (CC BY-ND, CC BY-NC-SA) | the site keeps programs out; download by hand |
| Cao Shuji's estimates | under copyright | not used |

**So the counts can be public, the borders not.** A public map needs borders of our own or a permission.

## How to repeat it
`fetch_books.py` gets the text, `handbook_1820_text.py`, `handbook_1820_entries.py` and `handbook_1820_numbers.py` read the book of 1820, `make_table.py` reads the others and writes the table, `ming_counties.py` writes the counties, `hyde_test.py` runs the tests. Run them in this order in one folder.
