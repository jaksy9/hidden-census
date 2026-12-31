# Roadmap

**Goal.** The best open map of how many people lived where from 1000 to 2020 (today it ends in 1800), with honest ranges, that researchers and their AI use instead of HYDE.

**What we have.** 1,282 regions of Europe and East Asia, 1000 to 1800, every number with a range and its sources. On 72 hidden counts it puts 9.1 % of the people into the wrong region, HYDE 14.0 %.

**What we do not build**
- a game, or a simulation of single people
- a new model where a simple rule does as well ([what we tried](docs/log.md))
- numbers without a source, or ranges that we did not test
- a website or an app, until researchers ask for one. The one exception is the simple viewer of task 8, one file and nothing bigger

## Tasks
Only one task is "now". Order and content are decided by jaksy9.

### 7. Which theory of states fits best?
A simulation of how states and their people rise, grow and collapse, with rules and without single people. Each theory becomes a set of rules, all start from the same borders and people, and the years after 1400 stay hidden. [Plan of one page](docs/plan-states.md)
**Starts after** the viewer of task 8 is built and merged. It does not wait for the release of the viewer. The [mistakes in the China numbers](open_map/README.md#china-repaired-on-28-december-2026) are repaired.
**Done when:** one command repeats a table with the miss of every theory and of the simple rule in each hidden century, and one sentence says which theory is closest, or that none beats the simple rule. If the data on old borders turn out too rough for this, a note says so and the task ends.

### 8. A simple viewer for the map
One file that opens in a browser, without a server and without an app. A slider from 1000 to 1800, the regions coloured by people per km², and a switch between our map, HYDE and the difference.
**Built** on 30 December 2026: [the script](tools/build_viewer.py) and [a check](tools/check_viewer.py) that clicks through the finished file. **Still missing:** the release on GitHub, which jaksy9 publishes once the map reaches 2020 (decided on 30 December 2026). Task 7 does not wait for it.
**Done when:** the file works without internet and lies in a release on GitHub, the script that makes it in the repository; a click on a region shows the same number, range, old counts and sources as `people` and `counts`; one view shows where the map is only a rough guess; and China is left empty and says why, because its borders may not be passed on (task 4).

### 9. The map up to 2020
Every country gets the same years: 1000 to 1800 as today, then 1850, 1900, 1950, 2000 and 2020. [Plan of one page](docs/plan-timespan.md)
**Starts after** jaksy9 has merged the plan. It may run next to task 7. The first release on GitHub, with the files in HYDE's format and the viewer, waits for this task, as jaksy9 decided on 30 December 2026. Task 7 does not wait for the release.
**Done when:** `people`, `area` and `time` answer every year from 1000 to 2020 for all 1,282 regions, with range, evidence and sources; the hidden counts after 1800 are shown beside HYDE for all countries, misses too, and the countries with too few counts for this test are named; the files in HYDE's format and the viewer reach 2020; and the numbers up to 1800 stay as they are, or a table shows what moved and why.

### 4. China with borders that everybody may use
**Done when:** the cells of China can be published, or a note says why not.

From 8 January 2027: look in Harvard Dataverse for counts by prefecture between 1393 and 1820 (CHGIS, Skinner, Cao Shuji). Read the licence before any download.

### 5. Trust (needs jaksy9)
A fixed version with a permanent link, the write-up as a preprint, a historian who reads the method. Before that: somebody tries the one-click file in Claude Desktop with real questions, nobody has done it yet.

### Later
More of the world. Farmland last.

## Ideas
Not decided. Add one line each.
- China in the years 2 and 742 as counts. Zheng and Wu 2026 ([article](https://doi.org/10.1038/s41597-026-07086-6)) start from numbers by prefecture for both years. They take them from a collection (Liang 2008) and fill gaps of 742 with modern estimates, so the old books have to be read. The map begins in 1000 in every country, so this waits until it goes further back everywhere.
- For task 4: the [official record](https://api.datacite.org/dois/10.6084/m9.figshare.30518417) of the data of Zheng and Wu 2026, with the borders of old prefectures, says CC BY 4.0. The page of the data names no licence, and `DATA_LICENCES.md` says so. By their article, the borders of 1820 come from CHGIS, which may not be passed on, and those of 2, 742 and 1102 were traced from the Historical Atlas of China. The authors were asked on 30 December 2026, and nothing is used before the rights are clear.
- Four hidden counts in the text of `research/atlas/README.md` differ from `atlas_tests_compare.csv` by 0.1 to 0.2 points (Finland 1754 and 1800, Norway 1665, Hungary 1495).
- Hearths of the Kingdom of Naples town by town, 1532 to 1669, and people around 1800: Giustiniani, Dizionario geografico-ragionato, 1797 to 1805 (free of rights). Much finer than the twelve provinces, and it would give every year its own parts instead of those of 1561.
- The Papal States by diocese from 1656: Corridore 1906. First find out when the author died, and so whether the book is free of rights.
- The Val Camonica belonged to the province of Bergamo in 1817 (Hassel), but the map puts the whole count into today's borders of Bergamo and Brescia. This was so before task 2b.
- Slovakia, the Romanian Banat and Transylvania, western Ukraine and Burgenland in 1720 and 1787: the same table of Thirring 1938 has their old counties ([hungary_counties.csv](open_map/how_it_was_made/hungary_counties.csv)). For Slovakia also 1553 and 1598 (Acsády 1889 and 1906), because the Turks never held most of it.
- The full map (`research/atlas`) still has the old numbers of Hungary in 1720 and France in 1700, and its README says that the table of 1720 by county is not openly online. Thirring 1938 prints it.
- France by tax district around 1700: the reports of 1696 to 1699 also differ from Vauban in Provence, Poitiers and the Three Bishoprics ([france_1700.csv](open_map/how_it_was_made/france_1700.csv)). Boulainvilliers 1752 (8 volumes, free of rights) prints long extracts of them, often with people by district or town. With it Flanders could be counted inside the borders of today, Soissons by its seven districts, and Burgundy perhaps too.
- A script for the list of map cells with their regions of today, and for the pictures of the full map. We have only the results.
- Three names of Chinese regions are misspelt in `research/atlas/atlas_regions_free.csv` (Chengdufu, Lan Zhoufu, Suntian Fu). `open_map/regions.csv` has them right.

- China in 1080 as a count of its own: 元豐九域志 has 283 prefectures and we have read them. Then the 45 older numbers in the count of 1102 can go there.
- The li of 靈璧縣, 上思州, 懷安縣, 瀧水縣 (later 羅定州), 龍州 (later 平武縣) and 田州, and those of the old counties that lost land after 1461, from a print of 1461 instead of the later edition on Wikisource.
- `area` and `time` stop with an error where the map has 0 people, for example `python -m hidden_census time CHN:318`. This was so before the repair of China.
- New saved copies of both maps in the private data set, so that `same_as_before.py` can end with "SAME" again.
- Fit the width of the ranges of the open map again. It is from before the older counts for Italy, Austria and Switzerland and from before Naples had its right year and borders. With these last two alone, the ends of the ranges in `all.sh open` move by up to 2.1 % outside Italy.
- The part of Frosinone in the Kingdom of Naples (.4, set by hand) looks too low. Its towns had 17 % of the hearths of Terra di Lavoro in 1561, the map gives it about 9 % of that province around 1800. The papal side has to be checked with it.
- In the estimates by state (1550 to 1750), the full map still draws the border between the Kingdom of Naples and the Papal States in another way than the open map (half of Rieti in Naples instead of .4, nothing of Latina instead of .35, and all of Benevento instead of .89). In a trial, the open map's parts move Latina by up to 11 % and other regions by up to 5 %, and the hidden counts get no better (1550 from 6.3 to 6.5 % in the wrong region).
- For 11 of the 59 regions outside China with "no old count", `people` names a closest count in the same answer. In nine of them it covers only half of the region or less, such as that of 1662 in Lubusz, and the words could say that. Constanta and Tulcea lie completely in a unit of 1525, but that count stands under "Balkans" and the two under "Romania", and the rule looks only within one country. So a count that we have is not used there.
- Between two centuries, `people` draws a line of steady growth between HYDE's two centuries, although `open_map/hyde.csv` also has HYDE for 1720, 1750 and 1780. In 1750 about one in ten regions outside China differs by more than 10 %, most of all Murmansk and Chelyabinsk (760,200 people on the line, 99,200 in HYDE). This is best looked at together with one version of HYDE for all years.
- For 139 regions, `people` says in some century "There is no count of this region from this time or before", although an older count covers at least half of the region. In 126 of them because `_spread` in `hidden_census/openmap.py` also calls the time after the last count of a region "before the first count" (such as Dibër in 1700 with its count of 1525). In Zürich in 1700 because `_coverage` leaves out a unit with 60 % or more of a count, here that of 1678. We have not looked into the other 12. The people in `estimates.csv` do not hang on it, only the words, and for Zürich the width of the range.
- **The open map mixes two versions of HYDE, and two regions of Russia jump because of it.** Its column for HYDE is version 3.5 in 1000, 1300, 1400, 1600, 1700 and 1800, and an older one in 1100, 1200, 1500, 1720, 1750 and 1780. [sources.csv](open_map/sources.csv) calls it 3.2, and the cells of 3.2.1 give the same sums in all 1,006 regions that have cells. Up to 1700 both versions have the same number of people in Russia, but in other places: Chelyabinsk in 1500 has 42,900 in 3.2.1 and 329,000 in 3.5, Murmansk 19,500 and 154,000. Our rule follows HYDE where counts are far away. So our own numbers for 1000, 1100, 1200 and 1300 are 21,600, 5,650, 7,100 and 33,000 in Chelyabinsk and 9,970, 5,210, 7,290 and 19,500 in Murmansk. HYDE's column also breaks after 1700 (Chelyabinsk 466,000 in 1700, 76,300 in 1720).
  - One version takes the jumps away. In a trial with 3.5 in all nine centuries, Chelyabinsk gets 30,300 people in 1100 and 40,000 in 1200, Murmansk 14,800 and 21,200. With 3.2.1 in all years it is 22,700 and 31,400, and 12,500 and 18,300. No other region moves by more than 9 % in either trial. We do not have 1720, 1750 and 1780 of version 3.5, so they stayed 3.2.1 in the first trial.
  - The old counts do not say which version is better, and there is none from the years with the jumps. HYDE alone, 3.2.1 first and then 3.5, has these shares of the people in the wrong old unit (map of the nearest century): 1678 23.2 and 23.3 %, 1719 23.4 and 27.2 %, 1782 16.7 and 20.5 %, 1795 20.7 and 22.2 %. For our rule it makes little difference. With each of these counts hidden alone it is 11.1, 6.7, 4.6 and 15.4 % with 3.2.1, and 11.7, 6.8, 4.5 and 14.9 % today. For Murmansk 3.2.1 is closer to the count of 1795, for Chelyabinsk today's mix is.
  - Made with code `8ceb906` and the private data set `e93c3be`, `maps/HYDE 3.2.1/` and `maps/HYDE 3.5/`.

## Done
- 30 December 2026: GitHub also merges normal and high risk when the reviews recommend it, not under the name of jaksy9. Real choices and the rules for merging stay with jaksy9. [The conditions](REVIEW.md#what-github-merges-by-itself)
- 29 December 2026: Hungary with all counties in 1720 and 1787, and France in 1700 in 112 pieces instead of 28, with Soissons and Flanders corrected and Burgundy left out, version 2026.12.29.3. This ends task 2c. [What was read and how it did](open_map/README.md#france-in-1700-and-hungary-in-1720-and-1787)
- 29 December 2026: the open map in HYDE's own files, Europe ours, HYDE's own numbers everywhere else, as jaksy9 decided (task 3, [plan](docs/plan-hyde-format.md)). [What came out](research/hyde_format/README.md)
- 29 December 2026: the old provinces of Naples have better borders in both maps, worked out from the towns of 1561, version 2026.12.29.2. [What was wrong and what moved](open_map/README.md#the-old-provinces-of-naples-repaired-on-29-december-2026)
- 29 December 2026: Swiss counts from before 1800 (around 1678, 1749, 1768 and 1798), version 2026.12.29.1. This ends task 2b. [What was read and how it did](open_map/README.md#swiss-counts-before-1800)
- 29 December 2026: the full map has the hearths of Naples under 1561 instead of 1595, like the open map. [What changed](docs/log.md#learned)
- 28 December 2026: the counts of China for 1102, 1290 and 1393 repaired, version 2026.12.28.3. [What was wrong and how it did](open_map/README.md#china-repaired-on-28-december-2026)
- 28 December 2026: GitHub merges pull requests of low risk by itself (task 6). [#10](https://github.com/jaksy9/hidden-census/pull/10) was merged, [#9](https://github.com/jaksy9/hidden-census/pull/9) with a changed code file stayed open.
- 28 December 2026: older counts for Italy (1505 to 1788) and Austria (1754, 1786), version 2026.12.28.2. [What was read and how it did](open_map/README.md#older-counts-for-italy-and-austria)
- 28 December 2026: the full map can be rebuilt in a fresh cloud session, less than 0.001 % different (task 2). [How](research/atlas/README.md#work-it-out-again)
- 28 December 2026: the workplace in the cloud was checked (task 1). [What works](docs/workplace.md)
- 28 December 2026: open map, commands and server for AI, test of a simulation, great disasters between the centuries
