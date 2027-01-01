# Roadmap

**Goal.** The best open map of how many people lived where from 1000 to 2020 (today it ends in 1800), with honest ranges, that researchers and their AI use instead of HYDE.

**What we have.** 1,282 regions of Europe and East Asia, 1000 to 1800, every number with a range and its sources. On 72 hidden counts it puts 9.2 % of the people into the wrong region, HYDE 14.3 %.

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
**State:** step 1, the [table of sources](research/timespan/README.md), is done and the file of HANZE 2 is here. Step 2, the counts, has jaksy9's OK of 31 December 2026 and comes in parts. Done are part 1, [the lands that HANZE leaves out, and the Baltic states](research/timespan/counts/README.md), part 2, [HANZE itself, with Ireland, Greece and Sweden](research/timespan/counts/hanze/README.md), part 3, [Great Britain and Portugal](research/timespan/counts/censuses/README.md), part 4, [Europe before 1870](research/timespan/counts/before_1870/README.md), part 5, [eastern and south-eastern Europe near 1900](research/timespan/counts/eastern_1900/README.md), part 6, [Japan, Korea, Mongolia and China](research/timespan/counts/east_asia/README.md), and part 7, [2000 and 2020 for the rest](research/timespan/counts/rest/README.md). Every region now has a number near 1950, 2000 and 2020, but in China the one near 1950 is only a rough grid of 1975. Austria-Hungary in 1857, and Galicia, Austrian Silesia and Tyrol in 1900, are [divided by the old maps of the Austrian Academy of Sciences](research/timespan/counts/before_1870/README.md#how-the-old-districts-were-divided). What is left is to take [WorldPop instead of GHS-POP](research/timespan/counts/rest/README.md#how-good-is-the-grid) for 2020 if its terms allow it. Better tables for China, Montenegro and other lands wait for [the answers of their owners](research/timespan/README.md#for-jaksy9-one-list). Before step 3, a thread of its own repairs the places where our map of 1800 does not fit these counts, as jaksy9 decided on 31 December 2026. **Done:** [Russia and its neighbours, Galicia, Bukovina and East Prussia](open_map/README.md#russia-galicia-and-east-prussia-divided-by-their-districts-since-1-january-2027). Then [Slovenia, Croatia, northern Serbia, Transylvania, Polish Silesia, Scotland and Sweden](open_map/README.md#slovenia-croatia-transylvania-silesia-scotland-and-sweden-divided-by-their-own-old-districts-since-1-january-2027). This ends the repair, and it changed numbers before 1800 too. **Not repaired**, because we found no count of their own near 1800: [Heilongjiang](research/timespan/counts/east_asia/README.md#our-map-of-1800-beside-these-counts) and the rest of Manchuria, Greece and the other places named at the end of that section. There the map may still jump after 1800. **Next:** step 3, the map itself, which needs jaksy9's OK. The task may run next to task 7. The first release on GitHub, with the files in HYDE's format and the viewer, waits for this task, as jaksy9 decided on 30 December 2026. Task 7 does not wait for the release.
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
- The counts of 1858 and 1897 (`research/timespan/counts/`) divide a district that a border of today cuts by HYDE alone, the map of 1800 by the middle of HYDE and land. So Chelyabinsk, Kalmykia and Nenets seem to jump between the two. Dividing both in the same way would end that, before the map goes to 2020.
- China in the years 2 and 742 as counts. Zheng and Wu 2026 ([article](https://doi.org/10.1038/s41597-026-07086-6)) start from numbers by prefecture for both years. They take them from a collection (Liang 2008) and fill gaps of 742 with modern estimates, so the old books have to be read. The map begins in 1000 in every country, so this waits until it goes further back everywhere.
- For task 4: the [official record](https://api.datacite.org/dois/10.6084/m9.figshare.30518417) of the data of Zheng and Wu 2026, with the borders of old prefectures, says CC BY 4.0. The page of the data names no licence, and `DATA_LICENCES.md` says so. By their article, the borders of 1820 come from CHGIS, which may not be passed on, and those of 2, 742 and 1102 were traced from the Historical Atlas of China. The authors were asked on 30 December 2026, and nothing is used before the rights are clear.
- Hearths of the Kingdom of Naples town by town, 1532 to 1669, and people around 1800: Giustiniani, Dizionario geografico-ragionato, 1797 to 1805 (free of rights). Much finer than the twelve provinces, and it would give every year its own parts instead of those of 1561.
- The Papal States by diocese from 1656: Corridore 1906. First find out when the author died, and so whether the book is free of rights.
- The Val Camonica belonged to the province of Bergamo in 1817 (Hassel), but the map puts the whole count into today's borders of Bergamo and Brescia. This was so before task 2b.
- Slovakia, the Romanian Banat and Transylvania, western Ukraine and Burgenland in 1720 and 1787: the same table of Thirring 1938 has their old counties ([hungary_counties.csv](open_map/how_it_was_made/hungary_counties.csv)). For Slovakia also 1553 and 1598 (Acsády 1889 and 1906), because the Turks never held most of it.
- The full map (`research/atlas`) still has the old numbers of Hungary in 1720 and France in 1700, and its README says that the table of 1720 by county is not openly online. Thirring 1938 prints it.
- France by tax district around 1700: the reports of 1696 to 1699 also differ from Vauban in Provence, Poitiers and the Three Bishoprics ([france_1700.csv](open_map/how_it_was_made/france_1700.csv)). Boulainvilliers 1752 (8 volumes, free of rights) prints long extracts of them, often with people by district or town. With it Flanders could be counted inside the borders of today, Soissons by its seven districts, and Burgundy perhaps too.
- The full map takes the Swiss cantons in 1798 from [hsso.ch](https://hsso.ch/de/impressum), which is CC BY-NC-SA. `DATA_LICENCES.md` does not name Switzerland among the numbers with a non-commercial licence in `research/atlas/`.
- `research/england/england_ground.py`, `research/china/ground.py` and `research/china/china_maps.py` read HYDE 3.2.1 from a folder `hyde32`. `get_private_files.py` no longer fetches it, because both maps have HYDE 3.5 in all years.
- The sources of the country totals (`research/atlas/totals.py`, such as Kwon and Shin 1977 for Korea) stand in [docs/sources.md](docs/sources.md), but not in `open_map/sources.csv`, which names only those of the counts. [DATA_LICENCES.md](DATA_LICENCES.md) says that every source stands there.
- A script for the list of map cells with their regions of today, and for the pictures of the full map. We have only the results.
- The borders of the old provinces of Japan on our map are rough: the district of Aira (Kokubu, 114,216 people in 1898) lies in Satsuma instead of Osumi, and the Izu islands in Musashi instead of Izu.
- Three names of Chinese regions are misspelt in `research/atlas/atlas_regions_free.csv` (Chengdufu, Lan Zhoufu, Suntian Fu). `open_map/regions.csv` has them right.

- China in 1080 as a count of its own: 元豐九域志 has 283 prefectures and we have read them. Then the 45 older numbers in the count of 1102 can go there.
- The li of 靈璧縣, 上思州, 懷安縣, 瀧水縣 (later 羅定州), 龍州 (later 平武縣) and 田州, and those of the old counties that lost land after 1461, from a print of 1461 instead of the later edition on Wikisource.
- `area` and `time` stop with an error where the map has 0 people, for example `python -m hidden_census time CHN:318`. This was so before the repair of China.
- New saved copies of both maps in the private data set, so that `same_as_before.py` can end with "SAME" again.
- Fit the width of the ranges of the open map again. It is from before the older counts for Italy, Austria and Switzerland and from before Naples had its right year and borders. With these last two alone, the ends of the ranges in `all.sh open` move by up to 2.1 % outside Italy.
- The part of Frosinone in the Kingdom of Naples (.4, set by hand) looks too low. Its towns had 17 % of the hearths of Terra di Lavoro in 1561, the map gives it about 9 % of that province around 1800. The papal side has to be checked with it.
- In the estimates by state (1550 to 1750), the full map still draws the border between the Kingdom of Naples and the Papal States in another way than the open map (half of Rieti in Naples instead of .4, nothing of Latina instead of .35, and all of Benevento instead of .89). In a trial, the open map's parts move Latina by up to 11 % and other regions by up to 5 %, and the hidden counts get no better (1550 from 6.3 to 6.5 % in the wrong region).
- For 11 of the 59 regions outside China with "no old count", `people` names a closest count in the same answer. In nine of them it covers only half of the region or less, such as that of 1662 in Lubusz, and the words could say that. Constanta and Tulcea lie completely in a unit of 1525, but that count stands under "Balkans" and the two under "Romania", and the rule looks only within one country. So a count that we have is not used there.
- Between two centuries, `people` draws a line of steady growth between HYDE's two centuries, although `open_map/hyde.csv` also has HYDE for 1720, 1750 and 1780. In 1750 about one in ten regions outside China differs by more than 10 %, most of all Örebro (43,800 people on the line, 25,600 in HYDE).
- For 139 regions, `people` says in some century "There is no count of this region from this time or before", although an older count covers at least half of the region. In 126 of them because `_spread` in `hidden_census/openmap.py` also calls the time after the last count of a region "before the first count" (such as Dibër in 1700 with its count of 1525). In Zürich in 1700 because `_coverage` leaves out a unit with 60 % or more of a count, here that of 1678. We have not looked into the other 12. The people in `estimates.csv` do not hang on it, only the words, and for Zürich the width of the range.
- Our map of 1800 still divides the lands of Austria-Hungary in 1805 by the towns alone. With the old maps 18 of 43 regions in Romania and the Balkans would move there by more than 5 %, and Suceava is probably too low, because 88 instead of 73 % of it count as Austrian ([how we know](research/timespan/counts/before_1870/README.md#our-map-of-1800-beside-these-counts)).

- **Totals of 1800 that do not fit our own counts.** The division was repaired on 1 January 2027, not the sums: Scotland has 7 % fewer people on the map than in the count of 1801 (1,497,000 and 1,608,420), Portugal 6 % fewer, Sweden 2 % fewer, Belgium 8 % more and the Netherlands 7 % more. These totals come from estimates by researchers.
- **Finland in 1800 by parish.** Our two lists do not fit each other, and Central Finland is probably far too low (16,300 people). The parish data behind Voutilainen and others (2020) could settle it, if somebody gives us the names of their units.

## Done
- 1 January 2027: Slovenia, Croatia, northern Serbia, Transylvania, Polish Silesia, Scotland and Sweden are divided by their own old districts too, version 2027.1.1.2. This ends the repair that jaksy9 decided on 31 December 2026. [What was wrong and what moved](open_map/README.md#slovenia-croatia-transylvania-silesia-scotland-and-sweden-divided-by-their-own-old-districts-since-1-january-2027)
- 1 January 2027: the old provinces of Russia, Galicia and East Prussia are divided by their own districts, version 2027.1.1.1. jaksy9 decided on 31 December 2026 that this comes before the map to 2020. [What was wrong and what moved](open_map/README.md#russia-galicia-and-east-prussia-divided-by-their-districts-since-1-january-2027)
- 31 December 2026: the files in HYDE's format also hold our numbers for Japan, Korea and Mongolia, as jaksy9 decided on 30 December, and are made from version 2026.12.31.1. China stays HYDE's. [What came out](research/hyde_format/README.md)
- 31 December 2026: HYDE 3.5 in all years of both maps, as jaksy9 decided on 30 December, version 2026.12.31.1. Two regions of Russia no longer jump. [What moved and how it did](open_map/README.md#hyde-35-in-all-years-since-31-december-2026)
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
