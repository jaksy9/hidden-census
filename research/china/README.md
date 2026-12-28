# China by prefecture
26 December 2026, repaired on 28 December 2026 ([what was wrong](../../open_map/README.md#china-repaired-on-28-december-2026)). A search for counts below the province level, 1000 to 1820, and a first test of HYDE with them.

**Result: the counts exist, they are free, and they are good enough.** The old Chinese handbooks print a number for every prefecture. They are out of copyright, and their text is on Chinese Wikisource. We read out 1,315 values and one value for each of 1,367 Ming counties and for the land that 34 prefectures and states ruled themselves.

## What we have
| Year | Book | Values | What was counted | Weak point |
|---|---|---:|---|---|
| 1080 | 元豐九域志 | 283 prefectures | registered households | only the Song empire, without the far north |
| 1102 | 宋史 地理志 | 246, and 52 more of 1080 | registered households | persons are mostly men only, so use the households. The 52 older ones are in Guangxi, Guangdong and around Kuizhou, where the book has no newer number |
| 1207 | 金史 地理志 | 182 | registered households | the north only |
| 1290 | 元史 地理志 | 156, and 14 of other years | households and persons | **the north is much too low**: old lists of 1252 and 1270 |
| 1393, 1491, 1578 | 明史 地理志 | 18, 28, 28 | tax households | only the two capital regions; a tax list, not a count |
| 1461 | 明一統志 | **1,367 counties**, and the own land of 34 prefectures and states | li, in theory 110 households each | good for shares, not for totals. The text is a later edition: about 85 of the counties (4 % of the li) were founded after 1461 |
| 1820 | 嘉慶重修一統志 | 268, and 8 without a count | **people of all ages** | a few impossible values |

- The table is [counts.csv](counts.csv), the counties are in [ming_counties_1461.csv](ming_counties_1461.csv). Names are as in the books.
- **The gap: 1393 to 1820.** For 1393 we have real counts by province, and the county values of 1461 fill them in (see below). After that no book gives real counts for the whole empire. The historian Cao Shuji has estimates by prefecture for 1393, 1580, 1630, 1680 and 1776 ([book, 2024](https://cqh.hku.hk/?p=20439)). They are under copyright, and we found no open file.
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

**Yes, for maps with blocks of 50 km and more.** There the total of every prefecture halves HYDE's error. For single counties a fifth stays wrong.

Not in this test: errors in the prefecture totals themselves. The 110 prefectures lie mostly in the south.

## Can we bridge the years without a count?
We hid a count, estimated it from the counts before and after, and compared. The bridge moves the share of every area evenly from one year to the other.

![Share of households in the wrong place for HYDE, the bridge and the county values of 1461](bridge_test.png)

| Hidden count | Areas | HYDE | Bridge | Only the count before |
|---|---:|---:|---:|---:|
| 1207, north, from 1102 and 1820 | 106 | 36 % | 26 % | 27 % |
| 1290, south, from 1102 and 1820 | 103 | 41 % | 26 % | 25 % |
| the same with Sichuan | 110 | 46 % | 32 % | 32 % |
| 1393, Nanjing region, from 1290 and 1820 | 15 | 39 % | 16 % | 17 % |

- **The bridge beats HYDE in every test**, by 10 to 22 points (90 % intervals 5 to 14, 8 to 19 and 7 to 32).
- **It is still rough.** For a single area only 8 of 10 estimates are within a factor of about 3, and it is hardly better than the count before alone.
- **Wars break it.** The largest misses are Sichuan and the Huai front after the Mongol conquest, and the old border between Song and Jin.
- **The pattern swings back.** 1102 and 1820 are more alike (20 % apart) than 1102 and 1290 (32 %). So a long gap is not much worse than a short one.
- Two counts only 22 years apart, 1080 and 1102, already differ by 9 %. That is roughly the floor.

## The county values of 1461 are the better way
The li are household groups of the tax register. The system was set up in 1381, and the table shows that the numbers of 1461 still fit the counts of 1393.

| Check against the counts of 1393 | Areas | HYDE | li of 1461 |
|---|---:|---:|---:|
| prefectures of the Nanjing region | 15 | 39 % | **9 %** |
| provinces | 13 | 36 % | **10 %** |

So we can draw China around 1393: every province as counted in 1393, inside it the li of its counties. That is [china_1393.csv](china_1393.csv), 209 prefectures. HYDE has 46 % of the people in another prefecture than this map: far too few in Jiangxi and around Suzhou, far too many in Sichuan, Henan and the northwest.

**Limits:**
- Soldiers' families are not in the counts of 1393. That makes the north and the borders too low.
- **Every county is placed by the handbook of 1820**, which tells the history of each of its counties: 1,228 by their name and 173 by hand (7 % of the li), with volume, page and the words of the book in [ming_counties_1820.csv](ming_counties_1820.csv). Only for 霍丘縣 does the book say nothing about the Ming. Before the repair 147 were placed by a guess, beside the next county in the book, and 57 stood in a wrong prefecture.
- **Where the books do not settle it**, [china_doubt.csv](china_doubt.csv) says why, and the range is wider: a county or state without a number that can be read (靈璧縣, 上思州, 懷安縣, 羅定州, 龍州 in Sichuan, 田州), 海門縣, whose land the sea took before the rest was joined to 通州 in 1672 (its li stay with Haimen Ting, and both prefectures are marked), and prefectures with native land, garrisons or land beyond the wall, for which the book has no li. If that was half or more of the counties of 1820 (six prefectures), we use no li at all. If it was less (eleven), we keep the li and make the range wider, as if the missing parts had been as large as the others; for 茂州 the book of 1820 gives the households. [ming_place.py](ming_place.py) lists, for every prefecture that has li, the counties of 1820 without li of their own with the reason.
- About 85 counties were founded after 1461, some of them for the second time (太倉州 in 1497, 青浦縣 in 1573). The book does not say if the number of the old county was cut then. If not, a part of the li counts twice there.
- Corrected on 26 December: about 10 prefectures had the wrong counties, because places share a name (Datong and Yongping were missing). It moved 0.8 % of the households. No result changed.
- Between 1500 and 1800 nothing could be checked. From the tests we expect about a quarter of the people in the wrong place there, a fifth with the right totals for every province.
- Left out: see `SKIP` in [units.py](units.py). The main one is Kaifeng in 1207, whose number is 7 times that of 1152.

## Maps around 1102, 1393 and 1820
Every prefecture has a number of people and an 80 % range: [1102](china_map_1102.csv), [1393](china_map_1393.csv), [1820](china_map_1820.csv).

| | Prefectures | People, millions | HYDE, millions | HYDE: people in the wrong prefecture | HYDE outside our range |
|---|---:|---:|---:|---:|---:|
| around 1102, Song empire | 319 | 95 (82 to 110) | 66 | 30 % | 237 prefectures |
| around 1393, Ming empire | 255 | 72 (63 to 84) | 60 | 40 % | 159 prefectures |
| around 1820, 18 provinces | 269 | 353 (328 to 392) | 309 | 22 % | 135 prefectures |

**How the numbers are made**
- **1102:** households times 5.4 people. The totals that historians give (Wu Songdi, in [Broadberry and Guan 2026](https://doi.org/10.1016/j.eeh.2026.101753)) come to 5.45 people for each counted household, the handbook of 1820 to 5.5, and Song relief lists to 5.3 to 5.5 ([Deng 2013](https://www.lse.ac.uk/asset-library/information/wp178.pdf)).
- **1393:** the total of every province is from Broadberry and Guan, after Cao Shuji, for about 1400. Inside a province the li of 1461 decide.
- **1820:** the total of every province is from Broadberry and Guan, between their 1770 and 1850. Inside a province the handbook decides.
- **No count (26, 54 and 8 prefectures, 1 to 4 % of the people):** filled in from the neighbours and, for 1102 and 1393, from 1820. In a test with hidden prefectures the typical miss was a factor of 1.3 to 1.5, and 79 to 85 % fell into the 80 % range.
- **HYDE:** version 3.2.1 for 1100 and 1820, 3.5 for 1400. It was not used for our numbers.

**How the ranges are made.** 4,000 versions of every map, each with three kinds of error:

| Error (spread, in log units) | 1102 | 1393 | 1820 | Where it comes from |
|---|---:|---:|---:|---|
| whole empire | 0.11 | 0.10 | 0.05 | our judgement, from how far historians' totals are apart |
| province | 0.09 | 0.18 | 0.18 | historians' totals against the counts |
| prefecture | 0.18 | 0.28 | 0.19 | 1080 against 1102; li against 26 real counts; people per household in 1820 |

So a counted prefecture is known to a factor of about 1.3 (1102), 1.6 (1393) and 1.4 (1820).

**What the maps show.** Sichuan had about 11 million people around 1102, 1.6 million around 1393, after the Mongol conquest and later wars, and 22 million in 1820. HYDE has 7.6, 7.1 and 37 million there, so it misses the collapse. (1102 means the four circuits of that time, which are not exactly the later province.) HYDE is also far too low in Jiangxi: 2 instead of 8 million in 1102 and 1393, 10 instead of 21 million in 1820.

**Limits**
- The totals rest on historians' judgement. If they are all wrong in the same way, our range does not show it.
- The ranges of single prefectures come from few comparisons. No independent count tests the finished maps.
- Soldiers' families are missing in the li, but should be in the historians' province totals. They were 10 to 20 % of the registered households, more in some places ([Robinson 2017](https://doi.org/10.1017/jch.2016.36)). So prefectures with many garrisons are too low in 1393.
- Yunnan and Guizhou in 1393 have only a total each. The pattern inside is a guess, and the maps treat these prefectures as places without a count.
- No estimate, grey on the map: native lands in 1102, frontier garrisons and Taiwan in 1393.

The picture and the interactive map are drawn with the borders of Zheng and Wu, so they are not in this repo. `draw_maps.py` draws the picture for anyone who has the borders.

## What may be passed on
| Source | Rights | What we do |
|---|---|---|
| the seven old books | out of copyright; Wikisource text is CC BY-SA | numbers are in this repo |
| [Zheng and Wu 2026](https://doi.org/10.6084/m9.figshare.30518417): prefecture shapes and county tables | no licence stated | the files are not in the repo. Our tables use their list of prefectures (names, ID numbers) and add up land and HYDE inside their borders. `china_maps.py` takes the counts of 1102 and 1820 from their table; 533 of the 554 values also stand in our own reading, 21 only in theirs |
| [CHGIS V6](https://chgis.fas.harvard.edu/data/chgis/v6/): official old borders | free for research, may not be passed on | not downloaded: Harvard's archive is closed until about 4 January 2027 |
| [Song gazetteer](https://d-scholarship.pitt.edu/44108/): 980 and 1085 | two different licences are named (CC BY-ND, CC BY-NC-SA) | the site keeps programs out; download by hand |
| Cao Shuji's estimates | under copyright | not used |

**So the counts can be public, the borders not.** A public map needs borders of our own or a permission.

## How to repeat it
`fetch_books.py` gets the text, `handbook_1820_text.py`, `handbook_1820_entries.py` and `handbook_1820_numbers.py` read the book of 1820, `make_table.py` reads the others and writes the table, `ming_counties.py` writes the counties of 1461 and `handbook_1820_counties.py` those of 1820 with their history, `hyde_test.py` tests HYDE, `ming_place.py` finds the prefecture of 1820 for every county of 1461 (what the program does not find by name stands in `ming_counties_by_hand.csv`), `ming_seats.py` looks for their places in 1102, and `bridge_test.py` runs the hidden years (areas in `units.py`, scores in [bridge_scores.csv](bridge_scores.csv)). `li_check.py` compares the li with 26 real counts, `china_maps.py` makes the three maps and their ranges, and `draw_maps.py` draws them. Run them in this order in one folder. `ming_seats.py`, `china_maps.py` for 1820 and `draw_maps.py` need the borders of Zheng and Wu. They are not among our saved files, and the site refused our program, so in the repair the maps of 1102 and 1820 stayed as they were. Only the map of 1393 is new. It needs just the borders as cells (`ground.npz`, private).
