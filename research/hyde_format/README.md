# The open map in HYDE's own files

31 December 2026, open map version 2026.12.31.1. **Whoever reads HYDE's people per cell today changes the folder and nothing else, and has our people in Europe, Japan, Korea and Mongolia, with a low and a high end.**

**The files** (661 MB) are too large for this repository. They will lie in the [releases](https://github.com/jaksy9/hidden-census/releases) once the map reaches 2020, as jaksy9 decided on 30 December 2026. Until then you make them yourself in about a minute, see below. The texts and comparisons here are those of version 2026.12.31.1. The two repairs of 1 January 2027 ([Russia](../../open_map/README.md#russia-galicia-and-east-prussia-divided-by-their-districts-since-1-january-2027), [Slovenia to Sweden](../../open_map/README.md#slovenia-croatia-transylvania-silesia-scotland-and-sweden-divided-by-their-own-old-districts-since-1-january-2027)) are not in them yet, they are made again for the release.

| File | Content |
|---|---|
| `baseline.zip`, `lower.zip`, `upper.zip` | one folder each: our best number, the low end and the high end. Nine files like `1600AD_pop.zip` with `popc_1600AD.asc` (people per cell) and `popd_1600AD.asc` (people per km²), 1000 to 1800 |
| `cells.zip` | which cell is ours and which is HYDE's, and the number and name of our region for every cell |
| `README.txt` | what a user must know, with the licence |
| `SHA256SUMS.txt` | to see if a download is complete |

## Read this before you use them
- **Ours are Europe, Japan, Korea and Mongolia** (1,006 regions, 234,647 cells). **Everything else is HYDE 3.5, unchanged,** in all three folders, also China, because the old borders behind our numbers there may not be passed on. (81 cells of our regions in Korea and Mongolia count as China in HYDE. They are ours, with 78,000 people in 1800, 51,000 in HYDE.) In and near Europe HYDE's are: Turkey except for its north-west, Russia east of 60° E and south of about 45.5° N, Cyprus, the Canary Islands, Madeira, the Isle of Man and Jersey.
- **Never add up the cells of `lower` or `upper` over several regions.** For France in 1600 that gives 11.9 to 29.1 million, the right range is 15.7 to 21.8 million (`python -m hidden_census area France 1600`).
- **A single cell is a guess,** only the region rests on counts. The people of a region are spread mostly evenly over the land where HYDE has people in 1800, and more like HYDE where the region is large. There are no towns.
- **Korea has 1.3 to 2.3 times the people of HYDE** in `baseline`, see [below](#korea-has-many-more-people-than-in-hyde).
- **Mongolia has HYDE's own total** in `baseline`, rounded. It is one region without any old count. Only its people are spread a little more evenly than in HYDE.
- Not in the files: `urbc`, `rurc`, `uopp`, farmland, and the years between the centuries.

## Do they do what they should?
[check_hyde_format.py](../../tools/check_hyde_format.py) reads the 27 finished files again and takes nothing from the memory of the build.

| Question | Answer |
|---|---|
| Do the cells of every region add up to the open map? (allowed: 0.1 %) | yes, in all three folders and nine years. The largest miss is 0.000008 %. Föglö and Kumlinge in Åland are sea in HYDE. Their people are in Lumparland and are checked together with it, with the range of the sum |
| Did a cell outside of our regions change? | no, not in people and not in people per km² |
| Is a number below 0, or is low above high? | no |
| Does a program for HYDE's files read ours? | yes. [build_hyde_baseline.py](../../tools/build_hyde_baseline.py), which sums HYDE for our test, ran unchanged from start to end on a folder with our maps in place of HYDE's. It used our 1300, 1400, 1600, 1700 and 1800, and two files that we do not make and that stayed HYDE's (the general files and the table by province). Its reader opens all nine years of ours. From HYDE's folder the script gave [its old result](../../baselines/hyde35_regions.csv) again (Italy and the Netherlands were not tried, their tables are missing here). [rasterio](https://rasterio.readthedocs.io), a common library for maps, sees the same grid, the same sea and our numbers |
| Does the check find mistakes? | four planted ones, all found: a changed cell in Turkey and one in China, a wrong number in Kyoto and a hole in Paris |

**Where our regions and HYDE's land do not fit:** 6,298 cells of HYDE on coasts and between our regions lie in none of them (5.37 million people in 1800, 2.19 million of them in Japan). They went to the nearest region, or their people would count twice. 8,773 cells just as near stay HYDE's (2.56 million people), because they belong to China or to land beyond the edge of our map: Russia, Turkey, Kazakhstan and Morocco, and the Isle of Man and Jersey. By country: [edge_by_country.csv](edge_by_country.csv), cell by cell: `edge_cells.csv` in `cells.zip`. In the [plan](../../docs/plan-hyde-format.md) 56 more cells stayed HYDE's, on Greek islands near Turkey and on the Russian side of the border with Kazakhstan. Now a piece of land ends at the borders of HYDE's own countries, and these 7,200 people no longer count twice.

## Side by side with HYDE

![Both maps in 1600, the regions compared, and the totals by country](map_1600.png)

*Grey: HYDE's own number in both. Bottom left: a region with little evidence can be far off in our map too, look at `evidence` in [estimates.csv](../../open_map/estimates.csv).*

| | 1000 | 1100 | 1200 | 1300 | 1400 | 1500 | 1600 | 1700 | 1800 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Europe, ours, million | 36.0 | 43.6 | 57.0 | 80.7 | 60.6 | 74.9 | 98.8 | 113.4 | 185.2 |
| The same cells in HYDE, million | 35.8 | 43.6 | 60.3 | 81.6 | 59.1 | 76.4 | 98.9 | 112.4 | 182.9 |
| People in another region than in HYDE | 13 % | 14 % | 16 % | 15 % | 16 % | 17 % | 15 % | 16 % | 13 % |
| People in another cell than in HYDE | 19 % | 20 % | 21 % | 20 % | 21 % | 22 % | 20 % | 21 % | 23 % |

- **The totals are close, the places are not.** In Europe HYDE lies inside our range of the country in 194 of 216 cases (24 countries, nine years). It lies outside in all four years from 1500 to 1800 in Norway, and in 1500, 1600 and 1800 in Finland. All totals: [totals.csv](totals.csv), shares: [moved.csv](moved.csv). HYDE's totals are added up from HYDE's own cells here. In [countries.csv](../../open_map/countries.csv) most are lower, because the cells on the coast are not in: Malta by 18 to 19 %, Iceland, Norway, Japan, Korea, Denmark and Scotland by 5 to 12 %, the others by at most 4 %.
- This says how different the two maps are, not which one is right. For that we have the [hidden counts](../../open_map/README.md#check-it).

**How far are the cells off in the Low Countries around 1470?** 5,656 areas with 1.91 million people that stand in a list of the time, and 81 towns with 0.45 million whose size is an estimate for 1450 ([map of 1470](../map_1470/README.md)). People in the wrong place, for our files and for HYDE:

| | Ours | HYDE | Even inside every region |
|---|---:|---:|---:|
| in the wrong one of our regions | 10.8 % | 16.9 % | |
| in the wrong block of 28 km | 18.8 % | 21.7 % | |
| in the wrong cell | 31.8 % | 33.8 % | |
| only the pattern inside our regions: wrong block of 28 km | 16.9 % | **16.8 %** | 16.6 % |
| only the pattern inside our regions: wrong cell | 30.3 % | 31.4 % | 30.0 % |

- **The first three rows are no test.** The open map takes its totals of the Low Countries around 1470 from the same places.
- **Inside a region our files are hardly better than HYDE.** The last two rows give every region the right total and look only at the pattern in it. Ours is a little closer in the cells, HYDE a little closer in the blocks of 28 km, and simply spreading the people evenly beats both. So three of ten people are in the wrong cell, in our files as in HYDE's. This is no blind test either: these places already spoke for the rule.
- Both maps for 1470 are .3 of 1400 and .7 of 1500, as in the map of 1470. Table: [low_countries_1470.csv](low_countries_1470.csv).

## Korea has many more people than in HYDE

![Japan, Korea and Mongolia in 1600, and the total of Korea](east_asia_1600.png)

*Ryukyu, which is ours too, lies south of the picture.*

| | 1000 | 1100 | 1200 | 1300 | 1400 | 1500 | 1600 | 1700 | 1800 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Japan, ours, million | 5.0 | 5.9 | 6.4 | 6.4 | 9.4 | 12.6 | 15.0 | 28.3 | 30.6 |
| Japan in HYDE, million | 6.0 | 6.2 | 6.4 | 7.3 | 9.3 | 12.3 | 17.0 | 26.7 | 28.0 |
| Japan, people in another region | 22 % | 21 % | 20 % | 18 % | 17 % | 18 % | 20 % | 14 % | 13 % |
| Japan, people in another cell | 29 % | 29 % | 28 % | 27 % | 26 % | 27 % | 30 % | 25 % | 30 % |
| Korea, ours, million | 3.2 | 3.8 | 5.1 | 3.8 | 5.7 | 9.4 | 11.7 | 14.4 | 18.2 |
| Korea in HYDE, million | 2.5 | 3.0 | 4.0 | 3.0 | 3.5 | 4.0 | 5.0 | 6.3 | 12.2 |
| Korea, people in another region | 8 % | 9 % | 9 % | 10 % | 11 % | 11 % | 12 % | 12 % | 9 % |
| Korea, people in another cell | 21 % | 22 % | 22 % | 22 % | 22 % | 22 % | 23 % | 24 % | 25 % |

- **The total is another choice of source.** From 1400 on ours is the estimate of Kwon and Shin (1977), 14.35 million in 1700, and in 1800 theirs of 1790 ([table 4](https://contents.nahf.or.kr/item/level.do?levelId=edeah.d_0004_0030_0020_0030)). HYDE has 6.3 million, close to the registers of the time: 5.2 million people in 1678 and 6.8 million in 1717. A study quoted by [Park and Kim (2010, page 99)](https://accesson.kr/rks/assets/pdf/7705/journal-13-3-89.pdf) finds that only 30 to 50 % of the people stood in these registers.
- **Our tests do not show which total is right.** They hide where people lived, not how many there were. Our range is wide (9.5 to 16 million in 1700), and HYDE lies outside it from 1400 to 1700. Before 1400 our total is a rough guess.
- **Where the people lived,** in the wrong region on hidden counts, ours against HYDE: Korea 1717 5.9 and 12.8 %, 1669 8.5 and 16.3 %, 1432 8.6 and 8.5 %, so no gain there. Japan 1600 12.4 and 20.4 %, 1150 18.6 and 19.2 % ([tests.csv](../../open_map/tests.csv)).
- **Japan:** the totals are close. Only in 1800 HYDE lies outside our range, with 28.0 million against 29 to 33 million.
- **Mongolia** is not in the table: the total is HYDE's, and 8 to 9 % of the people are in another cell.

## Make them yourself
```
pip install numpy pandas scipy openpyxl rasterio shapely matplotlib
python tools/build_hyde_format.py HYDE OUT             # one minute, 1.3 GB
python tools/check_hyde_format.py HYDE OUT --save      # one minute, ends with "All good.", writes edge_by_country.csv
python research/hyde_format/compare.py HYDE OUT ATLAS  # the tables and the pictures on this page
```
`HYDE` holds the nine files `1000AD_pop.zip` to `1800AD_pop.zip` and `general_files.zip` of [HYDE 3.5](https://public.yoda.uu.nl/geo/UU01/F45D44.html), baseline. That page refuses programs, so download them by hand. The script stops if a map is not that of version 3.5, baseline. After a change of the open map, run the same three commands with a new `OUT` and correct the numbers on this page. `ATLAS`: the [Historical Atlas of the Low Countries](https://doi.org/10.34894/BTKFHV). [trial.py](trial.py) is the first trial for the plan.

## Licence
Our cells: CC BY-SA 4.0, name hidden-census and HYDE, because our cells use HYDE's land and people for the pattern inside a region. All other cells: HYDE 3.5, Klein Goldewijk and others, CC BY 3.0. More in [DATA_LICENCES.md](../../DATA_LICENCES.md).

## Made with
Code: commit `f545418983a5ae2bc3fb44f997d1584ef2331589`. Private data set: `b3dac065624d68a3eee273eda613093b5f1cafc1` (the public files of HYDE 3.5 and of the atlas, saved there).
