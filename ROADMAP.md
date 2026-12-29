# Roadmap

**Goal.** The best open map of how many people lived where before 1800, with honest ranges, that researchers and their AI use instead of HYDE.

**What we have.** 1,282 regions of Europe and East Asia, 1000 to 1800, every number with a range and its sources. On 70 hidden counts it puts 9.3 % of the people into the wrong region, HYDE 14.2 %.

**What we do not build**
- a game, or a simulation of single people
- a new model where a simple rule does as well ([what we tried](docs/log.md))
- numbers without a source, or ranges that we did not test
- a website or an app, until researchers ask for one. The one exception is the simple viewer of task 8, one file and nothing bigger

## Tasks
Only one task is "now". Order and content are decided by jaksy9.

### 3. A version that can replace HYDE in a program (Europe first)
The same grid (5 arc minutes), units, names and file formats as HYDE 3.5, plus one file each for the low and the high end of the range.
**Done when:** the cells of every region add up to the open map (0.1 %), a script that reads HYDE's people per cell reads our files without a change, and a side-by-side check with HYDE is in the repository.
**To decide:** what stands outside Europe, HYDE's numbers or nothing.

### 7. Which theory of states fits best?
A simulation of how states and their people rise, grow and collapse, with rules and without single people. Each theory becomes a set of rules, all start from the same borders and people, and the years after 1400 stay hidden. [Plan of one page](docs/plan-states.md)
**Starts after** task 3 is done. The [mistakes in the China numbers](open_map/README.md#china-repaired-on-28-december-2026) are repaired.
**Done when:** one command repeats a table with the miss of every theory and of the simple rule in each hidden century, and one sentence says which theory is closest, or that none beats the simple rule. If the data on old borders turn out too rough for this, a note says so and the task ends.

### 2c. Older counts for Hungary and France
Printed counts by region from before 1800 that we may pass on. In these two countries the map misses the hidden counts by about as much as HYDE ([tests](open_map/tests.csv)). Before 1800 it has counts of only two years for each: 1495 and 1720 in Hungary (1720 only for three areas), 1328 and 1700 in France.
**Started** on 29 December 2026.
**Done when:** every new table adds up to its printed total, the checker has compared the numbers, and the hidden counts are shown before and after for all countries, misses too. If there is nothing we can use, a note says so.

### 8. A simple viewer for the map
One file that opens in a browser, without a server and without an app. A slider from 1000 to 1800, the regions coloured by people per km², and a switch between our map, HYDE and the difference.
**Starts after** task 3 is done, before task 7.
**Done when:** the file works without internet and lies in a release on GitHub, the script that makes it in the repository; a click on a region shows the same number, range, old counts and sources as `people` and `counts`; one view shows where the map is only a rough guess; and China is left empty and says why, because its borders may not be passed on (task 4).

### 4. China with borders that everybody may use
**Done when:** the cells of China can be published, or a note says why not.

From 8 January 2027: look in Harvard Dataverse for counts by prefecture between 1393 and 1820 (CHGIS, Skinner, Cao Shuji). Read the licence before any download.

### 5. Trust (needs jaksy9)
A fixed version with a permanent link, the write-up as a preprint, a historian who reads the method. Before that: somebody tries the one-click file in Claude Desktop with real questions, nobody has done it yet.

### Later
More of the world. Farmland last.

## Ideas
Not decided. Add one line each.
- Four hidden counts in the text of `research/atlas/README.md` differ from `atlas_tests_compare.csv` by 0.1 to 0.2 points (Finland 1754 and 1800, Norway 1665, Hungary 1495).
- Hearths of the Kingdom of Naples town by town, 1532 to 1669, and people around 1800: Giustiniani, Dizionario geografico-ragionato, 1797 to 1805 (free of rights). Much finer than the twelve provinces, and it would give every year its own parts instead of those of 1561.
- The Papal States by diocese from 1656: Corridore 1906. First find out when the author died, and so whether the book is free of rights.
- The Val Camonica belonged to the province of Bergamo in 1817 (Hassel), but the map puts the whole count into today's borders of Bergamo and Brescia. This was so before task 2b.
- A script for the list of map cells with their regions of today, and for the pictures of the full map. We have only the results.
- Three names of Chinese regions are misspelt in `research/atlas/atlas_regions_free.csv` (Chengdufu, Lan Zhoufu, Suntian Fu). `open_map/regions.csv` has them right.

- China in 1080 as a count of its own: 元豐九域志 has 283 prefectures and we have read them. Then the 45 older numbers in the count of 1102 can go there.
- The li of 靈璧縣, 上思州, 懷安縣, 瀧水縣 (later 羅定州), 龍州 (later 平武縣) and 田州, and those of the old counties that lost land after 1461, from a print of 1461 instead of the later edition on Wikisource.
- `area` and `time` stop with an error where the map has 0 people, for example `python -m hidden_census time CHN:318`. This was so before the repair of China.
- New saved copies of both maps in the private data set, so that `same_as_before.py` can end with "SAME" again.
- Fit the width of the ranges of the open map again. It is from before the older counts for Italy, Austria and Switzerland and from before Naples had its right year and borders. With these last two alone, the ends of the ranges in `all.sh open` move by up to 2.1 % outside Italy.
- The part of Frosinone in the Kingdom of Naples (.4, set by hand) looks too low. Its towns had 17 % of the hearths of Terra di Lavoro in 1561, the map gives it about 9 % of that province around 1800. The papal side has to be checked with it.
- In the estimates by state (1550 to 1750), the full map still draws the border between the Kingdom of Naples and the Papal States in another way than the open map (half of Rieti in Naples instead of .4, nothing of Latina instead of .35, and all of Benevento instead of .89). In a trial, the open map's parts move Latina by up to 11 % and other regions by up to 5 %, and the hidden counts get no better (1550 from 6.3 to 6.5 % in the wrong region).
- For 139 regions, `people` says in some century "There is no count of this region from this time or before", although an older count covers at least half of the region. In 126 of them because `_spread` in `hidden_census/openmap.py` also calls the time after the last count of a region "before the first count" (such as Dibër in 1700 with its count of 1525). In Zürich in 1700 because `_coverage` leaves out a unit with 60 % or more of a count, here that of 1678. We have not looked into the other 12. The people in `estimates.csv` do not hang on it, only the words, and for Zürich the width of the range.

## Done
- 29 December 2026: the old provinces of Naples have better borders in both maps, worked out from the towns of 1561, version 2026.12.29.2. [What was wrong and what moved](open_map/README.md#the-old-provinces-of-naples-repaired-on-29-december-2026)
- 29 December 2026: Swiss counts from before 1800 (around 1678, 1749, 1768 and 1798), version 2026.12.29.1. This ends task 2b. [What was read and how it did](open_map/README.md#swiss-counts-before-1800)
- 29 December 2026: the full map has the hearths of Naples under 1561 instead of 1595, like the open map. [What changed](docs/log.md#learned)
- 28 December 2026: the counts of China for 1102, 1290 and 1393 repaired, version 2026.12.28.3. [What was wrong and how it did](open_map/README.md#china-repaired-on-28-december-2026)
- 28 December 2026: GitHub merges pull requests of low risk by itself (task 6). [#10](https://github.com/jaksy9/hidden-census/pull/10) was merged, [#9](https://github.com/jaksy9/hidden-census/pull/9) with a changed code file stayed open. [The conditions](REVIEW.md#low-risk-merges-itself)
- 28 December 2026: older counts for Italy (1505 to 1788) and Austria (1754, 1786), version 2026.12.28.2. [What was read and how it did](open_map/README.md#older-counts-for-italy-and-austria)
- 28 December 2026: the full map can be rebuilt in a fresh cloud session, less than 0.001 % different (task 2). [How](research/atlas/README.md#work-it-out-again)
- 28 December 2026: the workplace in the cloud was checked (task 1). [What works](docs/workplace.md)
- 28 December 2026: open map, commands and server for AI, test of a simulation, great disasters between the centuries
