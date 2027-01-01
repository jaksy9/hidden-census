# The open map

How many people lived in 1,282 regions of Europe and East Asia, every hundred years from 1000 to 1800, then 1850, 1900, 1950, 2000 and 2020. **Every number has a range, the old counts behind it, and their sources.** It uses only numbers that may be passed on, or that jaksy9 decided to use ([rights](../DATA_LICENCES.md)), so you can check and rebuild all of it from the files in this folder.

Status: first version, 28 December 2026. Made with an AI model, Claude. No historian or demographer has checked it yet.

## Ask it

```
pip install numpy pandas
python -m hidden_census people Florence 1600        # a region or a town of today
python -m hidden_census people Hangzhou 1102 --json # the same for programs
python -m hidden_census people --lat 48.2 --lon 16.4 1527
python -m hidden_census counts Yorkshire            # the counts behind a region
python -m hidden_census country France 1350
python -m hidden_census area Tuscany 1600           # several regions together, with the range of the sum
python -m hidden_census people Florence 1937        # after 1800 too
python -m hidden_census time Tuscany                # all 14 years of the map, or --years 1340 1351 1377
python -m hidden_census disasters Tuscany           # the great disasters that the map knows
python -m hidden_census regions Italy
python -m hidden_census compare Spain 1700          # our numbers beside HYDE's
```

An answer looks like this:

```
Yorkshire (England and Wales) in 1377: about 219,000 people, range 165,000 to 290,000. HYDE: 266,800.
Evidence: count within 60 years, closest count 1377.
Counts that cover this region:
  1086  Yorkshire: 8,055 heads of household named in the book [tax list] (Domesday Book 1086 ...)
  1377  Yorkshire: 131,040 taxed people over 14 [tax list] (Poll tax of 1377 ...)
  ...
```

In Python: `from hidden_census import openmap; openmap.people("Florence", 1600)`. With Claude or another AI: [docs/use-with-ai.md](../docs/use-with-ai.md).

**A number is for a whole region, town and country together.** Do not add up ranges: `area` works out the range of a sum. On hidden counts of 2 to 8 neighbouring old units it held the true number in 80 % of the cases.

## Use it in place of HYDE

For programs that read HYDE's people per cell, there are [files with the same names, grid and units](../research/hyde_format/README.md): ours in Europe, Japan, Korea and Mongolia, HYDE's own numbers everywhere else, and one folder each for the low and the high end. They go from 1000 to 1800.

## Check it

```
python -m hidden_census rebuild            # works out all 17,948 numbers again from the counts (--save writes them, after you added a count)
python -m hidden_census hide Italy 1595    # takes a count away, works it out from the others, scores it
```

Up to 1800 we hid 72 counts of 24 countries like this ([tests.csv](tests.csv)). **On average the open map puts 9.2 % of the people into the wrong region, HYDE 14.3 %.** It is closer than HYDE in 65 of 72. HYDE is as good or better for France in 1328 and 1700, Hungary in 1495, the Netherlands in 1795, Korea in 1432, Romania in 1772 and the Venetian lands around 1620. For the Kingdom of Naples in 1669 it is better too, as long as the counts around it are not hidden. Copying the closest other count gives 9.9 %, so most of the gain comes from the counts and not from our rule. The rule was fixed before the old books of this version were read, but it was shaped on similar counts, so this is not a blind test. You can repeat all tests except the seven of China. After 1800: [how good is it](#how-good-is-it).

## Files

| File | Content |
|---|---|
| `estimates.csv` | **the map**: people by region and year, low, high, HYDE's number, evidence, distance to the closest count |
| `regions.csv` | the regions: name, country, larger region, centre, inhabited land |
| `countries.csv` | the country totals that are divided among the regions |
| `counts.csv` | the 4,490 old numbers that the map up to 1800 uses (982 of them, from 1811 to 1871, also serve the years after 1800), with what was counted and the source (and 16 rests of country totals) |
| `places.csv` | which regions of today lie in which old unit |
| `counts_after_1800.csv`, `places_after_1800.csv` | the same after 1800: 6,932 counts, estimates and numbers out of data sets (column `kind`) |
| `totals_after_1800.csv` | ten published totals, for lands and years without a count |
| `disasters.csv` | 102 rows: the great disasters of Europe from 1315 to 1945 and of East Asia from 1853 to 1961, with the share of people lost, low, high and source |
| `sources.csv` | 131 sources with links and licences |
| `tests.csv`, `tests_after_1800.csv` | the hidden counts and how far each method was off |
| `printed_counts.csv` | 673 numbers read from books for this version, as printed, among them the tax households of the Kingdom of Hungary by county in 1494 and 1495 |
| `hyde.csv`, `china_shares.csv`, `range.json`, `cells.csv.gz`, `towns.csv` | what the code needs: HYDE by region, the shares of China's prefectures, the width of the ranges, a map of cells, towns to find a region by name |
| `datapackage.json` | describes every column for programs ([Data Package](https://datapackage.org)) |

## What `evidence` means

| Value | Meaning |
|---|---|
| count within 60 years | a count of this region is close |
| between counts | there are counts before and after |
| before the first count | the number carries a later pattern back. **A rough guess** |
| no old count | only HYDE's pattern and the country total. **A rough guess** |

After 1800 the words are others: [see there](#the-years-after-1800-since-1-january-2027).

87 % of the people in 1000 live in regions of the third kind. In 1800, 95 % live in regions of the first.

## Older counts for Italy and Austria

Added on 28 December 2026 from three old books: Beloch 1888 for Italy (Kingdom of Naples 1505 to 1788, Papal States 1656 to 1769, Venice 1548 to 1766, Milan 1542 to 1773, Tuscany 1745 and 1766, the states around 1550 and eight of them around 1715), Mazzella 1601 for Naples in 1561, and Goehlert 1854 for Austria (1754 and 1786). [older_counts.csv](how_it_was_made/older_counts.csv) holds the tables as printed, also the rows that we do not use, and says why. Not copied: Milan in 1800, because the map already has a count of that time, and Tuscany by province around 1562, because it is rough and has no printed total. Every table on the map adds up to its printed total. The one exception is Naples in 1561, where the parts give 110 hearths more, as Beloch himself says.

How well did the map do before it knew them, and how well now? People in the wrong region:

| Hidden counts | Map before | Map now | HYDE |
|---|---:|---:|---:|
| the 47 counts that the map had before, mean of 23 countries | 9.7 % | 9.6 % | 14.5 % |
| Italy, mean of 17 new counts | 5.4 % | 4.8 % | 15.7 % |
| Austria 1754 (new) | 1.4 % | 1.2 % | 3.4 % |
| Austria 1786 (new) | 0.9 % | 1.0 % | 2.1 % |

- The rows with new counts are a real test of the old map: it did not know them. Two are less strict. For Naples in 1595 it held the hearths of 1561 under that year (4.3 % wrong, without them 8.7 %, HYDE 12.3 %), and for Austria in 1754 an estimate of Lower Austria (without it 1.1 %). It was closer than HYDE in 17 of 19, with a tie for Venice in 1548 and a miss for Venice around 1620. Its ranges held 78 to 100 % of the numbers of each count. Many of the old units are large, which makes them easier to hit.
- "Map now" knows other counts of nearby years, so it has an easier task. For Austria in 1754 only the three lands of the new count are scored here; `tests.csv` scores all five numbers of that year, so its percentages are lower. Both maps are scored on the same borders.
- **Better:** Venice 1548 (12.3 to 5.0 %), Naples 1561 (8.3 to 4.3 %), Milan 1542 (16.6 to 12.8 %), the Papal States 1736 (4.4 to 1.8 %), the states around 1550 (5.1 to 3.2 %), all of Italy around 1800 (14.5 to 13.4 %).
- **Worse:** Naples 1669 (8.8 to 14.0 %, HYDE 12.7 %), 1505 (6.5 to 6.8 %) and 1788 (2.0 to 2.2 %), the Papal States 1656 (2.2 to 2.9 %), 1701 (0.9 to 1.6 %) and 1769 (3.1 to 3.2 %), the states around 1715 (7.4 to 7.6 %), Austria 1527 (2.1 to 3.0 %) and 1786 (0.9 to 1.0 %). For Venice around 1620, HYDE is better than both (8.3 against 9.7 and 9.0 %).
- The other 44 of the 47 counts do not change, because each country is worked out on its own.
- **Milan in 1725 is on the map, but not among the tests.** We first placed three districts that Piedmont got later as if they were whole, saw a bad result, compared them with the count of 1789, and left them out. A test that we have used like this is no test any more.
- **Changed after the first test, because of what the books say, not because of the score.** Left out: Milan and Como in 1542 (Beloch calls the list incomplete or wrong, at least for the duchy of Milan; this test got worse, from 8.1 to 12.8 %) and Upper Austria in 1754 (the Innviertel was still Bavarian; from 1.6 to 1.1 % in `tests.csv`), and Modena, Parma, Piacenza and the Valtellina around 1550 (Beloch had no count and guessed; from 3.3 to 3.2 %, HYDE from 8.3 to 7.6 %). Moved: border lands of the old states and provinces, namely Alessandria, Novi and the Valsesia (Milan, Piedmont, Genoa), the Garfagnana and Massa (Tuscany, Lucca), Rovigo (Venice, the Pope), Benevento and Rieti (Naples). The script names the book for each. These moves changed no score of our map by more than half a point, but in Naples in 1669 HYDE went from 12.2 to 11.0 %, so it is now the better one there. These are the numbers of 28 December. The Naples borders were wrong all the same, see the next section.
- **Take Naples in 1505 with care.** Beloch says that he cannot judge the counts up to 1518. The hearths double from there to 1561, and he puts a part of that down to a stricter tax. The map takes only from it how the hearths were divided among the provinces, but that alone lowers the Terra d'Otranto in Apulia around 1500 by more than a third.

All tests: [older_counts_tests.csv](how_it_was_made/older_counts_tests.csv). To repeat them: `python open_map/how_it_was_made/older_counts.py before`.

Made with the code of commit `6776c7cbbb5741966c173648da1c9cf427d13ae7`. Private data set: `ebdddb89b889152a96023d754250c0dbf0b35833` (the scanned books, compared with the table; the script itself reads only files of this repository).

## The old provinces of Naples, repaired on 29 December 2026

The counts of the Kingdom of Naples (1505, 1561, 1595, 1669, 1788 and 1793) stood on wrong borders. We had placed the twelve old provinces by hand, and today's province of Campobasso got nothing of the old Capitanata, although Larino, Termoli and Guglionesi lay there.

- **Now the parts come from the towns.** Mazzella (1601) lists the hearths of 1561 town by town, on pages 35 to 317. We read the lists twice and looked up where each town lies today: 1,856 rows in [naples_towns.csv](how_it_was_made/naples_towns.csv), 1.1 % of the hearths not found. One page is missing in the scan. Three towns of it, which lie outside today's Salerno, come from Giustiniani (1797 to 1805). [naples_parts.py](how_it_was_made/naples_parts.py) works out the parts, and a test compares them with the map.
- **Other borders in other years.** Matera moved to Basilicata between 1648 and 1669. The count of 1793 stands on the borders after 1806, with Sulmona and Popoli in L'Aquila and Viggiano and Moliterno in Principato Citra, but still with Larino and Termoli in Capitanata.
- **What moved:** only the lands of the old kingdom. Isernia has about twice the people it had on the map before (45,200 instead of 21,100 in 1600), Campobasso 54 to 75 % more, Foggia 21 to 31 % less, Caserta 17 to 22 % less, Chieti up to 22 % less, Crotone 20 to 33 % more, and Avellino, Benevento, Catanzaro and Vibo Valentia 9 to 20 % more. In some centuries Teramo has up to 14 % more, Potenza 13 %, L'Aquila 11 %, Rieti 7 % and Matera 5 %, and Salerno up to 13 % less, Cosenza 10 %, Pescara 8 % and Lecce and Taranto 6 %. The other regions of the old kingdom move by up to 4 %, the rest of Italy by up to 1.5 % (Rome), and no other country at all.
- **The hidden counts hardly notice it.** Naples in the wrong region, before and now: 1505 6.8 and 6.8 %, 1561 4.3 and 4.3 %, 1595 4.0 and 4.0 %, 1669 14.0 and 14.0 %, 1788 2.7 and 2.2 %. All of Italy around 1800 gets worse, from 13.1 to 13.4 %. HYDE gets worse in 1505 (17.4 to 17.9 %), 1561 (13.4 to 15.6 %), 1595 (10.3 to 12.3 %) and 1669 (11.0 to 12.7 %). With all other counts within 60 years hidden too: 1505 from 9.5 to 9.4 %, 1561 from 5.6 to 6.1 %, 1595 from 4.9 to 5.0 %, 1669 from 9.5 to 9.7 % and 1788 from 8.6 to 9.0 %. When all provinces are cut wrongly in the same way in every year, one year still fits the other, so such a score cannot show it.
- **Still rough:** the parts are those of 1561, for all years up to 1793, as if all towns had grown alike. For Foggia we could check it: ten of its towns had 89,711 people in Hassel (1824, page 186) and 5,715 hearths in 1561. If the other towns of Capitanata share the rest of the 251,828 people by their hearths, the part of the province of today that lay in Capitanata had about 165,000 people in 1793. With its three towns in Principato Ultra it had about 171,000. The map has 160,000 in 1800, about 6 % less. The parts of Latina, Frosinone and Rieti are still set by hand. For Rieti the legal population in the census of 1861 fits (.42 instead of .4), the other two are not checked. Frosinone looks too low.
- **Against the census of 1861** ([Statistica d'Italia](https://ebiblio.istat.it/digibib/Censimenti%20popolazione/censpop1861/IST7875_statisticaitalia.pdf) 1867, pages 162 to 168, people present, by the districts that come closest to the provinces of today) Isernia fits better than before and Campobasso too, Foggia and Crotone fit worse. Growth from the map's 1800 to 1861, before and now: Isernia 2.31 and 1.16 times, Campobasso 1.82 and 1.07, Foggia 1.34 and 1.96, Crotone 1.02 and 0.85. In the whole of Basilicata it is 1.34 times and in Calabria Ultra II 1.44 times, so Foggia is probably too low in 1800 and Crotone too high. Most of the gap comes from the numbers of 1793 themselves: they give Molise many people and Capitanata few.

Made with the code of commit `63cf6511115afca386a97f72b2494932335659c2`. Private data set: not used. The scans are at the links in [sources.csv](sources.csv).

## Swiss counts before 1800

Added on 29 December 2026 from one book: M. Schuler, [Volkszählungen in der Schweiz vor 1850](https://statistik.admin.ch/de/asset/25105964), Bundesamt für Statistik 2023. It gives the old counts by commune (Solothurn in 1692 only by district) and adds them up to the cantons in the borders since 1996. Its web page allows free use if the source is named, its imprint only non-commercial use. Asked about this, the office wrote to jaksy9 on 29 December 2026 that data marked OPEN-BY, as this book is, may be used freely. The part of the answer that we have seen does not mention the imprint.

The cantons did not count in the same year, so four years stand for the counts around them:

| Year on the map | Cantons | Counted in |
|---|---:|---|
| 1678 | 3 (Zürich, Solothurn, Appenzell Ausserrhoden) | 1667 to 1692 |
| 1749 | 9 | 1734 to 1754 |
| 1768 | 16 | 1764 to 1779 |
| 1798 | all 26 | 1797 to 1804 |

- **The rule for choosing,** set before the first test: from each canton the count closest to that year and at most 15 years from it, of the whole canton, with at most a fifth of the people estimated, and three cantons at least. Two things were made clearer after that test: each count stands for one year only (Bern and Vaud counted in 1764, also just within 15 years of 1749), and "estimated" means by any later historian, not only by the author of the book. Rough numbers of the officials of 1798 themselves stay in. The book says that there are many of them in Appenzell and Schwyz, but not which (page 218). Where a small piece of a canton is missing in the count, the map takes that into account: Schwarzenburg in Bern in 1764 (3 % of the people), Dietikon and Rheinau in Zürich in 1671 and 1771 (1 %). The numbers stay as printed, they are not moved to the common year. [older_counts.csv](how_it_was_made/older_counts.csv) has page and year of each, and why 14 others are not used. The book has more counts that lie further from the four years.
- **Sums:** the communes or districts of every canton add up to its printed total. Two exceptions: Aargau 1764/68 is rounded in the book (98,500, its districts give 98,509), and for Solothurn in 1692 one person is missing (31,963 of 31,964). The 26 cantons around 1798 add up to 1,668,456 people. The book has 1,668,919 for the whole country in the text (page 55) and 1,669,870 in its table (page 56), whose parts add up to the smaller number.

People in the wrong canton:

| Hidden count | Map before | Map now | HYDE |
|---|---:|---:|---:|
| 1678, 3 cantons | 2.5 % | 3.7 % | 8.2 % |
| 1749, 9 cantons | 5.7 % | 1.5 % | 11.2 % |
| 1768, 16 cantons | 6.0 % | 2.5 % | 8.8 % |
| 1798, 26 cantons | 3.7 % | 2.6 % | 7.1 % |

- "Map before" knew only the Swiss count of 1822, so these four rows are a real test of it. It was closer than HYDE in all four, and its ranges held 88 to 100 % of the numbers. "Map now" knows the other counts, most of them only 19 to 30 years away, so its task is easier.
- **Worse:** 1678. The only near count is that of 1749, and Zürich and Solothurn are not in it.
- **With only far counts left it is mixed:** 1749 is 5.3 % wrong (HYDE 11.2 %) when 1768 and 1798 are hidden too, and 1768 is 6.8 % wrong (HYDE 8.8 %) without 1749, 1798 and 1822. But 1798 is 8.8 % wrong without 1749, 1768 and 1822, and HYDE 7.1 %: there HYDE is better.
- No other country changed, neither its numbers nor its tests. But the map files the two regions of Liechtenstein under Switzerland, and they fall too, without any count of their own: Triesenberg by up to 16 % (1600: 2,320 instead of 2,760 people), Eschen by up to 8 %. The total of Switzerland did not change either, only how it is divided: 3.5 % of its people moved to another canton in 1800, 5.2 % in 1700. The largest changes in 1800: Basel-Stadt has 1.9 times as many people as before, Nidwalden 1.4 times, Appenzell Innerrhoden 0.57 times. The count of 1822 had joined these three with their neighbours. Basel-Stadt changes most further back, to three times as many in 1700, but before 1768 it has no count, so that is a rough guess.
- **Four counts were taken off after the first test,** because of what the book says, not because of a score: Fribourg 1669 (without Murten, and its sums do not fit), Ticino 1683 (more than a fifth estimated), Basel-Stadt 1743 (the town was first counted in 1779) and Glarus 1777 (only the men who were citizens were counted). In that first test the four years were 6.8, 1.8, 2.7 and 2.5 % wrong (map before: 7.4, 7.1, 6.0 and 3.7 %). Without the four, the tests with only far counts left came out better: 1749 went from 7.8 to 5.3 %, 1768 from 7.9 to 6.8 %, 1798 from 10.0 to 8.8 %.
- **Take with care:** the counts of 1749, 1754 and 1768 in Luzern, Uri, Schwyz, Unterwalden, Zug and Innerrhoden come from visits of the bishop's men. They wrote the same 6,200 people for the town of Luzern in 1754 and 1768, about 2,000 too many, and Innerrhoden is probably too high as well. The book calls the numbers of Obwalden in those years doubtful, finds those of Stans in Nidwalden unlikely, and says that the counts of both cantons before 1798 hardly show how the population developed, except perhaps the first one of 1743 (pages 149 and 150). For the Jura in 1797 its author prefers the count of 1801, which leaves out people who were away; our rule takes the closest year. The book thinks that Schwyz in 1799 is about 1,400 too high. The people of Vaud, Aargau and Bern in 1764 may hold some widowed people twice.

Made with the code of commit `4eb2ff0e44a9d4418b69192616975ffc2b888091`. Private data set: `7680071cd1139e8db844ee7391fde12a055a73fe` (the book, compared with the table; the script itself reads only files of this repository). In `older_counts_tests.csv` the rows of China now also have the numbers from after their repair, the same as in `tests.csv`.

## France in 1700 and Hungary in 1720 and 1787

Added on 29 December 2026. In these two countries the map was hardly better than HYDE.

**Hungary.** [Thirring 1938](https://real-eod.mtak.hu/4196/) prints all old counties on pages 35 and 36: the census of 1787, and the tax list of 1720 as I. Acsády worked it out in 1896. For 1720 the map had only three numbers of the south (Fejér, Tolna, Békés with Csongrád) and one for all the rest. We copied the table twice, and all subtotals and totals agree ([hungary_counties.csv](how_it_was_made/hungary_counties.csv)). The old counties are placed like those of 1495 and 1805, by the towns that lay in them.

**France.** The map had 28 provinces of Vauban (1707), most of them as large as several regions of today, and Berry was missing.

- **Finer:** [Doisy 1753](https://archive.org/details/bub_gb_3KqcNV8zsykC) prints the hearths of 443 tax districts ([france_hearths.csv](how_it_was_made/france_hearths.csv)). Most totals by tax province are the same as in a list of 1720 (Levasseur 1889, pages 208 and 209) or within about 5 % of it, but Metz has 31 % and Hainaut 15 % more, and Artois 16 % less. We divide a province of 1700 by the hearths of its districts and keep its number of people. Where a district lay follows from 20,388 parishes and 337 towns of a [dictionary of 1726](https://archive.org/details/cihm_47574) that we found on a map of today ([france_parishes.csv](how_it_was_made/france_parishes.csv)). That is a little more than half of all parishes, and nearly all towns that head a district (we found no number for Aix, Agen, Niort and a few smaller ones). So 28 units become 112, without Burgundy.
- **Not divided:** Provence, Dauphiné, Montauban, Béarn and Brittany, because a "hearth" was only a share of the tax there or the number is far too low; Artois, where the hearths look like people; and Flanders, Roussillon and the Three Bishoprics.
- **The sums:** in 28 of the 33 provinces of the book the districts add up to the printed total (in Rouen and Grenoble in two columns). Alsace differs by 300, Bordeaux and Montauban by 10, Franche-Comté counts one district twice, and Aix is printed in fractions.
- **Two towns are missing:** Doisy has no hearths for Orléans and Chartres. So Loiret and Eure-et-Loir are too low, and the rest of the province a little too high. The hearths in the report of 1700 are also without Montargis and Blois (Levasseur, note 15). We do not know if Vauban's number is without these four towns too.
- **Read by a program:** the names, numbers and places of the parishes. Of 208 numbers compared by eye, 16 (8 %) were misread, most of them slightly, but some lost their first digits. Numbers under 20 are left out for that reason. The numbers of about 180 towns were read by eye, and even there a check found 7 wrong digits in 118 (mostly a 2 taken for a 1; corrected). A first check found 5 of 45 parishes in the wrong region of today. So we placed all of them again, each next to the others of its district, and 2,138 moved to another region. In later samples 6 of 100, 1 of 40 and 4 of 84 were still wrong. These are corrected, and about 190 places far from their district are left out, but about one in twenty must still be wrong. The parishes only say how a district is divided where it lies in several regions. If every parish and town counted the same, 1.4 % of the people of France would move to another region.
- **Berry** is new, with 201,232 people from the report of its intendant. That is 2.9 people to a hearth of Doisy, the lowest of all provinces. A. des Cilleuls, whose notes Levasseur prints, thinks it likely that the report worked the number out from 66,475 hearths (note 7). It may be too low.

**Two provinces corrected, one left out.** Vauban took his numbers from reports of 1696 to 1699. Levasseur (1889, [page 204](https://archive.org/details/lapopulationfran01leva)) prints what the reports say ([france_1700.csv](how_it_was_made/france_1700.csv)), and Boulainvilliers (1752, volumes [3](https://archive.org/details/etatdelafrance03boul) and [4](https://archive.org/details/etatdelafrance04boul)) prints long extracts of them. In three provinces Vauban is more than a quarter above four people to a hearth, and his report does not bear him out:

| Province | Vauban | Now | For the change | Against it |
|---|---:|---:|---|---|
| Soissons | 611,004 | 322,500 | the report says 322,500 people and 92,995 hearths; Doisy has 92,587 hearths; 1800 scaled back gives 334,000 to 400,000 | the hidden count of 1328 gets worse with it: 9.9 instead of 9.0 % |
| Flanders and Hainaut | 582,241 | 405,222 | the report has 160,937 people for Walloon Flanders, Vauban 337,956; Doisy has 91,500 hearths, times 4 to 4.5 that is 366,000 to 412,000 | 1800 scaled back gives 532,000, closer to Vauban; Levasseur finds such a list of hearths too low for Hainaut (page 213, note 2) |
| Burgundy with Bresse | 1,266,359 | left out | there is no total in the report, and Vauban seems to have worked his number out from the salt that people used (note 29); 1800 scaled back gives 913,000 to 938,000 | Levasseur (page 220) takes Vauban's number as it is, and sees in it a loss of people early in the 18th century |

"1800 scaled back" is what the people of 1800 on the map would give if all of France had grown alike since 1700, on the scale of Vauban's numbers. (The map has 11 % more people in 1700, because its total for France comes from another source.) It is a weak test: the other provinces have between 46 % (Alsace) and 126 % (Bordeaux) of it, without the city of Paris.

- **Soissons is clear.** The report, the hearths times four (370,000), the dictionary of 1726 (about 430,000) and 1800 scaled back all lie far below Vauban's 611,004. A second print of the report (Boulainvilliers, volume 3, page 179) has the same 92,995 hearths, and the people of its seven districts add up to 322,500 (pages 170 to 178). Its total of 34,700 people is a misprint. The people and the hearths of the report are one proof, not two: it worked the people out from the hearths, about 3.5 to each (Levasseur, note 28).
- **Flanders is only roughly right.** The reports count the land that France held before 1713, and a part of it lies in Belgium today. In Flemish Flanders that is the land of Ypres, Warneton, Poperinge and Furnes, 55,000 to 70,000 of 146,123 people (volume 4, pages 511 to 527). In Hainaut it is more than half of the 201,012 people, around Mons, Ath, Beaumont, Chimay, Dinant and Charleroi (pages 660 to 662; the places printed there add up to only 183,947). We take the report for Walloon Flanders, the 158,836 people that Levasseur prints for Flemish Flanders, and for Hainaut Vauban's 85,449, which seems exact to Levasseur's book (note 25). So the number still holds the Belgian part of Flemish Flanders. The hearths of Doisy, nearly all in today's France, come to about the same sum, but that is partly luck.
- **Burgundy has no number that holds.** We first took the hearths times four, 600,812. That is too low: the report counts 90,000 people in the Mâconnais (volume 4, page 192), and Doisy has 13,183 hearths there, so 6.8 people to a hearth. Levasseur also names Burgundy, "to a lesser degree", among the provinces where such a list of hearths does not fit (page 213, note 2). Vauban's number looks too high: Expilly has 1,043,375 people, and the census of 1786, held to be the best of the time before 1789, 1,105,408 (pages 219 and 220). So the count of 1700 has a gap there, and the map fills it from the provinces around and from the counts of 1801 and later. That gives about 890,000 people on the scale of Vauban's numbers (989,000 on the map). It may still be too low: with 6.8 people to every hearth of Burgundy it would be 1,025,000. We use that number only to know how much of Yonne, Aube, Haute-Marne, Jura, Nièvre and Rhône lay in Burgundy.

What each choice does to the hidden counts. The units of 1700 change with it, so HYDE changes too:

| In 1700 | France 1328 (HYDE 9.2 %) | France 1700 | HYDE 1700 |
|---|---:|---:|---:|
| Soissons and Flanders corrected, Burgundy left out (on the map) | 9.9 % | 9.5 % | 9.1 % |
| the same, but Burgundy with four people to a hearth | 9.9 % | 9.8 % | 9.5 % |
| the same, but Burgundy with Vauban's number | 9.9 % | 9.7 % | 9.4 % |
| the same, but Soissons with Vauban's number | 9.0 % | 9.8 % | 9.5 % |
| the same, but Flanders with Vauban's number | 9.9 % | 9.1 % | 8.9 % |
| all three with Vauban's numbers | 9.1 % | 9.6 % | 9.4 % |

The map before had 696,000 people in Aisne in 1700. Finer pieces alone bring that to 497,000, with only Soissons corrected it is 290,000, on the map now 298,000. In 1801 425,981 were counted. To choose otherwise, change `CORRECT` and `LEFT_OUT` in [france_1700.py](how_it_was_made/france_1700.py) (a single name needs a comma: `("Soissons",)`) and run it, `python -m hidden_census rebuild --save` and [france_hungary_tests.py](how_it_was_made/france_hungary_tests.py). The numbers on this page then have to change too.

**Is the map better now?** Near 1720 in Hungary and near 1700 in France it now holds counts that it did not know. **On the hidden counts, no.** People in the wrong old unit:

| Hidden count | Map before | Map now | HYDE |
|---|---:|---:|---:|
| France 1328 | 8.8 % | 9.9 % (all three with Vauban's numbers 9.1 %) | 9.2 % |
| France 1328, 1700 hidden too | 8.9 % | 8.9 % | 9.2 % |
| France 1700, 112 pieces | 9.5 % | 9.5 % (with Vauban's numbers 9.6 %, HYDE 9.4 %) | 9.1 % |
| Hungary 1495 | 20.4 % | 24.4 % | 20.8 % |
| Hungary 1720, 19 counties (new) | 18.6 % | 17.3 % | 19.6 % |
| Hungary 1787, 19 counties (new) | 3.1 % | 3.1 % | 11.0 % |
| Hungary 1787, 1805 hidden too | 13.1 % | 12.3 % | 11.0 % |

- **Two old counts get worse, 1328 and 1495, and HYDE is closer there now.** Both lie more than 200 years before the new ones. In Hungary the Turkish wars lie in between: the south was full in 1495 and nearly empty in 1720. The map itself holds the counts of 1328 and 1495, so its numbers near these years do not suffer.
- **The number for Soissons makes the hidden count of 1328 worse,** and HYDE is closer than our map in two of the three tests of France. So the tests do not speak for these changes, only the books do.
- All 72 hidden counts together: 9.1 % before and now, on the same counts. The mean was 9.3 % with 70 counts. It is lower only because Hungary in 1787, an easy one, came in. Before, the map was closer than HYDE in 67 of the 72, now in 65. No other country changed ([all tests](how_it_was_made/france_hungary_tests.csv)).
- **What the tests cannot show:** the 112 pieces are not 112 separate counts. Only 28 provinces were counted, and by whole province the map is 8.1 % wrong. In Hungary the counties of 1720, 1787 and 1805 are cut with the same list of towns, so a wrong cut would not show.
- **How wrong was the map before, near these years?** In 1720 it had 14.5 % of the people of Hungary in the wrong county, although it knew the three numbers of the south, and its ranges held only 8 of the 19 numbers. In 1787 it was 3.1 %.
- **What moved:** in 1700, 13.2 % of the people of Hungary and 7.4 % of those of France are in another region than before (France with Vauban's numbers 5.1 %), in 1600 6.7 and 6.5 %, in 1800 0.9 and 0.1 %. In 1700 Vas has 129,000 people instead of 70,000 and Győr-Moson-Sopron 155,000 instead of 87,500, Baranya 89,400 instead of 124,000. In France, Aisne has 0.43 times as many as before, Ain, Côte-d'Or, Saône-et-Loire, Oise and Cher about two thirds, Somme and Gers about 1.6 times as many.
- **What looks odd:** from 1700 to 1800 Hungary doubles, but Vas grows by 6 % and Győr-Moson-Sopron by 11 %. The tax list of 1720 probably missed fewer people in the west, so these two may be too high in 1700 (HYDE has 50,500 and 76,100). In France some regions have more people in 1700 than were counted there in 1801: Dordogne 509,000 (409,475 in 1801), Gironde 512,000 (502,723), Charente 335,000 (299,029), Yonne 343,000 (320,596) and Paris 802,000 (631,585 in the whole department of the Seine). Vauban has 720,000 for the city alone, HYDE 470,000. On the other side the regions of Alsace, Haute-Saône, Lot, Cher and the suburbs of Paris double or triple from 1700 to 1800. A few towns are printed with surprisingly many people (Pamiers 14,636, Amboise about 14,000); we took them as printed.
- **Not used:** the counties of Hungary around 1553 and 1598 (Acsády 1889 and 1906), because the part under Turkish rule is missing, and the numbers of people in the dictionary of 1726, because they were not counted the same way everywhere.

Made with the code of commit `ffa99d4e6de59cc930ca9b65db97c817e812b803`. Private data set: `0c5faedd1efa2ee372fcfbca25b1c683f777f66c` (the map cells that place the counties of Hungary; the scripts for France read only files of this repository), and `6b7c652b48aeb5a6f7ec9f00f19b91e874620974` after we saved the books and the reading of the dictionary there.

## China, repaired on 28 December 2026

A check of random numbers had found two mistakes in the counts of China. The repair found two more.

| Count | What was wrong | Now |
|---|---|---|
| 1102 | 45 of the 284 numbers are older. [The book](https://zh.wikisource.org/wiki/宋史/卷090) dates 44 of them to 1078 to 1085. One has no year, but the same number stands in a book of 1080 | they carry the year 1080 and their own line in `sources.csv`. Three more numbers have no year in the book and say so. The rule still works with these 45 as if they were of 1102, and with Huzhou (below) as if it were of 1290. Only the closest count and the evidence follow the true year |
| 1393 | 147 of 1,362 counties were placed by a guess, beside the next county in the book. 57 counties (1.4 % of the li, the tax units behind this count) stood in a wrong prefecture, 47 of them guesses | the handbook of 1820 tells for every county where it belonged: [1,228 by their name, 173 by hand](../research/china/ming_counties_1820.csv), with volume and page and the words of the book (at one, 霍丘縣, the book says nothing about the Ming), none by a guess. For one, Haimen, the book leaves it open: see below |
| 1393 | the land that 34 prefectures and states ruled themselves stands in another place of the book and was never read | read, 1,019 li |
| 1290 | the number of Huzhou is a tax list of about 1330, as the book says. The check below found it | it carries the year 1330 and its own line in `sources.csv` |

**Uncertain in 1393:** 73 prefectures. For 54 no old book that we have gives a usable number: 22 in Yunnan, 16 in Guizhou, 14 where half or more of the counties were native or garrison land, and Fogang and Huangzhou, which were cut out of other counties later. The other 19 have a number with a gap in it. In 13 of them a smaller part had no li: native land, garrisons or land beyond the wall. These are Datong, Gongchang, Jiezhou, Lanzhou, Long'an, Luzhou, Maozhou, Si'en, Xuzhou in Sichuan, Yan'an, Yazhou, Yichang and Yulin. We keep their number and make the range wider, for most of them as if the missing parts had been as large as the others. In Luoding only two counties founded in 1577 have li. Haimen and Tong Zhou share one gap: the sea took the old county of Haimen, its last land was joined to Tong Zhou in 1672, and the ground of the later Haimen, founded in 1768, rose from the sea, the book does not say when. We leave its 37 li with Haimen and give both a wider range. [china_doubt.csv](../research/china/china_doubt.csv) gives the reason for these 19 and for six with native or garrison land whose li we do not use. In the other 48 no county of the book lies, or, in Yunnan and Guizhou, only the province has a number. Where this makes a range wider (all 73 in 1400, 24 in 1300, 72 in 1500, 69 in 1600, 59 in 1700), every answer with the number of such a prefecture says so. The tables themselves do not: look at `doubt` in `china_shares.csv`. The typical range in 1400 is a factor of 5.6 up and down for the 54 without a number, before 2.9. For the 19 with a gap it is 2.5: the mark adds only a little (2.4 without it), because their ranges were wide already, but for Luoding it makes 5.0 out of 2.9. Another 14 prefectures, Taiwan and 13 on the northern and western border, lie outside the count of 1393. They had no number before the repair either and are filled in from their neighbours. The book of 1461 has a few li for two of them (Xuanhua 41, Zagu 11), which we do not use, because most of their ground was garrison or native land.

**How much it changed.** Of the 255 prefectures in 1393, 81 changed by more than a factor of 1.1, and 27 by more than 1.5. Zi Zhou in Sichuan, the example that led to the repair, has 6,793 households instead of 3,628. In 1400, 3.1 % of the people of China moved to another prefecture, in 1800 0.2 %. No number of people, range or test of another country changed. Only the note how often the ranges held a hidden number changed for France (89 to 87 %), Hungary (59 to 53 %) and the Netherlands (77 to 73 %), because that check fits the width on all other countries, China too.

**Is the map better now?** On the hidden counts, no: four are a little worse, two a little better, one is the same. People in the wrong prefecture:

| Hidden count of China | Before | Now | HYDE before | HYDE now |
|---|---:|---:|---:|---:|
| 1102 | 25.2 % | 25.3 % | 29.3 % | 29.3 % |
| 1207, 1290 hidden too | 25.9 % | 26.3 % | 35.5 % | 35.5 % |
| 1223, 1207 and 1290 hidden too | 21.7 % | 21.8 % | 37.3 % | 37.3 % |
| 1290, 1207 hidden too | 22.6 % | 22.5 % | 45.7 % | 45.7 % |
| 1393 | 27.8 % | 27.9 % | 40.4 % | 39.9 % |
| 1102, all but 1820 hidden | 22.7 % | 22.7 % | 29.3 % | 29.3 % |
| 1393, all but 1820 hidden | 31.5 % | 31.1 % | 40.4 % | 39.9 % |

The 86 tests of the other countries did not change. 54 of the 255 units of 1393 in this test have no count of their own (before 51), they are filled in from their neighbours and from 1820. On the counted ones alone it is 27.8 before and 28.0 % now, and with only 1820 known 30.9 and 30.5 %. The li did come closer to the real counts that we have beside them, but only a little: 9.2 instead of 9.7 % in the wrong place in 15 prefectures around Nanjing in 1393 (9.6 % with three more that can be compared now), 7.2 instead of 7.4 % in 8 around Beijing in 1491. Between 13 provinces they fit a little worse, 10.2 instead of 9.8 %. So the repair is right because of what the books say, not because of a better score.

**40 random numbers of China against their books**, drawn after the first round of the repair from the 976 rows of China in `counts.csv` of commit `aaf59e2` (fixed seed 20261228; 17 of 1102, 1 of 1207, 7 of 1290, 5 of 1393, 10 of 1820, none of the 14 of 1223): 39 were right, with their year. One was wrong: Huzhou, see the table. We then compared the year of every number of 1102, 1207 and 1290 with our reading of the books, and found no other.

Made with the code of commit `337f59bbef6c5a347d41e3de5e947a7c4bea70c9`. Private data set: `c96ac85614ea77914e5aeabc1468c27bd1dac9b4`. The tables in `research/china/` were made with `6d1dd4593ee6fd726b949a3009e4da66ef497e6d` (the maps of 1102 and 1820 there are older and did not change), `counts.csv` and `ming_counties_1461.csv` there with `51c0018e94b784f88f6e9991e99698537be97cd8`. To repeat it: [china_rows.py](how_it_was_made/china_rows.py).

## HYDE 3.5 in all years, since 31 December 2026

Where no old count is near, our rule follows HYDE's pattern, and the totals of a few countries rest on HYDE too. Up to version 2026.12.29.3 `hyde.csv` mixed two versions of HYDE: 3.5 in 1000, 1300, 1400, 1600, 1700 and 1800, and the older 3.2.1 in 1100, 1200, 1500, 1720, 1750 and 1780. They put the people of Russia in different places. So Chelyabinsk and Murmansk had a dip in 1100 and 1200 that came only from the change of version. Now all years are HYDE 3.5, as jaksy9 decided on 30 December 2026.

| People on our map | 1000 | 1100 | 1200 | 1300 | 1400 | 1500 | 1700 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Chelyabinsk, before | 21,600 | 5,650 | 7,100 | 33,000 | 24,000 | 28,300 | 61,500 |
| Chelyabinsk, now | 21,100 | 29,500 | 39,000 | 33,900 | 27,600 | 27,800 | 55,100 |
| Murmansk, before | 9,970 | 5,210 | 7,290 | 19,500 | 16,600 | 22,300 | 30,100 |
| Murmansk, now | 9,790 | 14,500 | 20,700 | 19,900 | 18,500 | 21,900 | 27,600 |

- **These are still rough guesses.** The first count of both regions is from 1678 or later, and the ranges are wide (Chelyabinsk in 1200: 16,000 to 95,300). From 1700 to 1800 Chelyabinsk grows 10.5 times, before it was 9.4 times.
- **What else moved:** Tatarstan has 8.6 % fewer people in 1300 and 6.7 % fewer in 1100, the other regions of Russia and its neighbours move by at most about 5 %. Their total is 1.8 % lower in 1100, 1200 and 1500, because it rests on HYDE there. Finnmark has up to 2.8 % more people and North Macedonia up to 1.3 % fewer. The rest moves by about 1 % at most, much of it rounding: our rule takes the share of a region in HYDE's people of the whole map, so a change in Russia reaches every country a little.
- **The hidden counts hardly notice it.** All 72 together: 9.1 % of the people in the wrong region before and now, HYDE 14.0 before and 14.1 % now. We are closer than HYDE in the same 65. A little better: Russia 1678 (1719 hidden too, 14.0 to 13.8 %) and 1795 (14.9 to 14.8 %). A little worse: Korea 1669 (1432, 1678 and 1717 hidden too, 8.4 to 8.5 %) and Italy 1788 (seven others hidden too, 9.0 to 9.1 %). Russia 1719 stays at 9.6 %, but HYDE goes from 22.9 to 26.7 % there ([all tests](how_it_was_made/hyde_rows_tests.csv)).
- **So this does not show that 3.5 is the better version.** HYDE alone fits the old counts of Russia worse in 3.5 than in 3.2.1. Share of the people in the wrong old unit, 3.2.1 first: 1678 23.2 and 23.3 %, 1719 23.4 and 27.2 %, 1782 16.7 and 20.5 %, 1795 20.7 and 22.2 % (map of the nearest century, code `8ceb906`, private data set `e93c3be`). HYDE 3.5 has 582,000 people in Murmansk in 1800, our map 51,500. The gain is one version in all years, and the one that HYDE gives out today.
- **The widths of the ranges** (`range.json`) are the same as before.

To repeat it: `bash research/atlas/all.sh open`, then [hyde_rows.py](how_it_was_made/hyde_rows.py), which says the other steps. The first step needs our private data set.

Made with the code of commit `6cd8dd153d9ecdd241d28f155717b6bd3e5fa26e`. Private data set: `a7df91297a65bc918b03930f7be342b26dcc7423` (HYDE's own files, `maps/HYDE 3.5/`).

## Russia, Galicia and East Prussia divided by their districts, since 1 January 2027

The [counts after 1800](../research/timespan/counts/README.md#what-does-not-fit-our-map-of-1800-in-the-east-of-russia) showed that the map was wrong in the east of Russia: Bashkortostan had 164,000 people in 1800 and 951,000 in 1858, and Chelyabinsk seemed to fall from 581,000 to 321,000. jaksy9 decided on 31 December 2026 to repair this before the map goes to 2020. The guess was that the old provinces were divided wrongly among the regions of today. It was right, and there were four more mistakes. The older sections of this page, such as the one above, still have the numbers from before this repair, and this one those from before [the next](#slovenia-croatia-transylvania-silesia-scotland-and-sweden-divided-by-their-own-old-districts-since-1-january-2027).

1. **The old governorates were divided by HYDE**, and HYDE has the people of the east and north in other places than the counts. Now every governorate is divided by its districts of 1858, in the borders it had around 1803 (16 districts changed their governorate in between).
2. **The large areas of Bruk and Kabuzan** (1678 to 1795) lay on a hand-made list of regions. Now they consist of their governorates.
3. **People beyond the edge of our map were pushed inside it.** About a quarter of the people of the southern and of the northern Urals lived beyond the edge (25 and 23 %), and most of the governorate of the Caucasus lay south of it.
4. **The list of governorates was a poor one.** Hassel's list of 1805 does not fit the people of 1795 in Bruk and Kabuzan's large areas: after one common factor, the areas are still 18.1 % apart. Zyablovsky's book of 1807 fits with a factor of 1.04, and the areas are 4.2 % apart. Its first part says (page 90) that the fifth revision, that of 1795, gave 36 million people, "as is also shown in the description of the governorates".
5. **Galicia, Bukovina and East Prussia** were divided by HYDE too. Now their districts do it: those of 1837 by the smaller ones of 1857, and for East Prussia those of about 1816.

**HYDE still has a part in it.** Many old districts are cut by a border of today: 59 % of the people of 1795 lived in one that has more than a twentieth of its people on the other side. We divide such a district by the middle of two ways, its land and HYDE's people of 1800, as we did for [Europe before 1870](../research/timespan/counts/before_1870/README.md). We chose this after looking at the census of 1926, which is printed by region: beside it, the people of 1897 by region are 0.14 off with the middle (spread of the logarithms, 64 regions), 0.18 with HYDE alone and 0.17 with land alone. The gain over HYDE alone comes from one place, the tundra of Nenets. Without it both are 0.14 off, and land alone 0.16. So this is no proof that the middle is better. Chelyabinsk, Sverdlovsk, Kalmykia and Komi are not among the 64, and nothing tests the choice there. With one way alone, a little more than 1 % of all people would live in another region, but Chelyabinsk would have a third more or less and Kalmykia too.

| People in 1800 | before | now | 1858, divided in the same way |
|---|---:|---:|---:|
| Bashkortostan | 164,000 | 317,000 | 1,006,000 |
| Chelyabinsk (the part on our map) | 581,000 | 83,300 | 240,000 |
| Orenburg | 104,000 | 186,000 | 509,000 (77 % of it) |
| Sverdlovsk (the part on our map) | 419,000 | 102,000 | 207,000 |
| Tatarstan | 567,000 | 791,000 | 1,539,000 |
| Komi | 285,000 | 72,600 | 108,000 |
| Karelia | 299,000 | 136,000 | 159,000 (78 % of it) |
| Arkhangelsk | 179,000 | 322,000 | 461,000 |
| Crimea | 98,700 | 163,000 | 329,000 |
| Kherson | 125,000 | 34,700 | 223,000 |
| Kaliningrad | 187,000 | 438,000 | 682,000 (1849) |
| Kiev, with the land around it | 713,000 | 542,000 | 860,000 |
| Odessa | 428,000 | 247,000 | 601,000 (69,000 of it worked back from 1897) |

- **The people of 1858 are no test of this**, because the districts of 1858 divide the old provinces. What they bring is the place inside a province. How many people a province had comes from 1795.
- **What moved in 1800:** 120 of the 121 regions of Russia, Ukraine, Belarus, the Baltic lands and Moldova, in the middle by 18 %, and 58 of them by more than a fifth. In Romania, Suceava goes from 172,000 to 138,000. The other regions of Romania and Poland move by 6 % at most. All other countries stay as they were.
- **What moved before 1800:** the same regions in all centuries, in the middle by 15 to 20 %, because the earlier numbers start from 1800. In 1700 this is large in single places. Less than half of before have Sverdlovsk, Murmansk, Kalmykia, Nenets, the corner of Stavropol, Chelyabinsk, Astrakhan, Komi, Karelia, Saratov, Samara and Fălești in Moldova. More than twice as many have Bashkortostan (12,500 to 52,100), Orenburg, Crimea, Arkhangelsk, Rostov, Kaliningrad, Vologda and Rezina in Moldova. Saratov, Samara, Volgograd, Astrakhan and Kalmykia together go from 259,000 to 134,000 people in 1700, and HYDE has 557,000 there.
- **From 1700 to 1800 the south-east grows very fast now:** Saratov 12.5 times, Astrakhan 12.1, Kalmykia 11, Samara 7.7, Orenburg 7.4, Volgograd 6.5, Bashkortostan 6.1, Chelyabinsk 5.8, Sverdlovsk, Perm and Udmurtia about 5.6, Kirov 4.7 and Rostov 3.2 times. HYDE has 2.5 to 2.9 times for all of them. That follows from Bruk and Kabuzan's people of the large areas. Before the repair Bashkortostan, Orenburg and Chelyabinsk grew 10 to 13 times, and the five on the lower Volga 4 to 7 times. In all, 57 of the 121 regions more than double.
- **Fewer people in all:** 39.7 million in Russia and its neighbours in 1800 instead of 40.7, because of the people beyond the edge. In 1700 there are 19.1 million as before.
- **The hidden counts do not get better, and two get worse.** People in the wrong old unit:

| Hidden count | map before | map now | map before, on the numbers of now | HYDE, on the numbers of now |
|---|---:|---:|---:|---:|
| Russia 1678 (1719 hidden too) | 13.8 % | 13.5 % | 14.8 % | 22.5 % |
| Russia 1719 (1678 hidden too) | 9.6 % | 9.5 % | 11.7 % | 25.8 % |
| Russia 1795, 118 regions | 14.8 % | **18.2 %** | 17.8 % | 25.2 % |
| Romania 1772 | 12.2 % | **14.4 %** | 12.2 % | 13.0 % |
| Romania 1844 (1772 hidden too) | 11.1 % | 11.0 % | 11.0 % | 11.6 % |

- **Why 1795 is further off:** the old numbers of 1795 were divided by HYDE, and so is a map that does not know them. They met too easily. On the numbers of now, the map before is nearly as far off as the map now. On the 57 old governorates themselves, without any division, it is 14.4 % with the map before and 14.7 % now. So the repair puts the numbers of 1795 in the right place, but it does not make the map better at guessing them.
- **Romania 1772 is a real miss.** The tax list of that year has more people in the north of Moldavia than the new number of Suceava lets expect, and HYDE is closer there now. We did not change anything because of it.
- All 72 hidden counts together: 9.1 % before, 9.2 % now, HYDE 14.1 % both times. We are closer than HYDE in 64 instead of 65 ([all tests](how_it_was_made/russia_rows_tests.csv)). The ranges held the hidden number in 50 % of the regions of Russia (before 58 %) and in 61 % of those of Romania (68 %), so they are even more too narrow there. Their width is the same as before.

**What stays weak:**
- **The land inside a governorate filled up between 1795 and 1858**, above all in the steppe, and we take its districts to have grown alike. Only for Taurida and for the Ural Cossacks (30,227 people, 1807, part 2, page 153) do the books say more. So Bashkortostan, the lower Volga and the coast of the Black Sea can be too high or too low.
- **Crimea and the steppe north of it.** Of the 254,931 people of the governorate of Taurida, "inside the peninsula they do not even count 200,000" (1810, part 5, pages 378 and 379). We take 200,000, so the Crimea is at its upper end and the steppe around Melitopol and Kherson at its lower end.
- **Crimea before Russia took it in 1783 is too low.** The same page says that up to half a million people were counted there before, and that more than 300,000 Tatars left. Our map has 57,800 people in 1700 (29,000 to 115,000), because there is no count of the Crimea alone before 1795. HYDE has 131,000.
- **The Kalmyks** have their number of 1858 (79,323), raised like the lower Volga. For about 1800 we have only their tents: "up to 13,155" (Zyablovsky 1807, part 2, page 119). We do not use them, because the book does not say how many people lived in a tent, and we have no source for that. The number of 1858 would be 6 people in each of these tents. With 4, Kalmykia would have 37,600 people in 1800 instead of 52,500 and Astrakhan 82,400 instead of 90,600, both inside their ranges.
- **The list is not complete.** Zyablovsky leaves out nobles and clergy in Vladimir, Simbirsk, Kiev and Chernigov. Some numbers are round, and the Don is of 1800.
- **Which governorates belong to the large areas of Bruk and Kabuzan is not printed.** We took those that fit their people of 1858. New Russia is 5 % off. The land of the Black Sea Cossacks would close that gap, but their table has the northern Caucasus as an area of its own. They say that all years are in the borders of the end of the 19th century, so Bessarabia should be in all of them. We take it out of 1678, 1719 and 1782, which is our reading and not theirs: New Russia grows from 869,000 to 1,613,000 people between 1782 and 1795, and the 180,000 settlers that they name leave a growth of 3.8 % a year. If Bessarabia is new in 1795, it is 1.4 %.
- **Bialystok and Bessarabia** came to Russia later. Their numbers of about 1808 and of 1817 are moved back with 0.8 % a year, like the growth of all large areas from 1782 to 1795 without Bessarabia.
- In the first round we used Zyablovsky's book of 1810 as a count of 1804 to 1809. The checker found that it is the list of 1807 times 37/30, but not for Moscow, Petersburg and Kiev.

To repeat it: `bash research/atlas/all.sh open`, then [russia_rows.py](how_it_was_made/russia_rows.py), which says the other steps. The first step needs our private data set. `python research/atlas/russia_1795.py` shows every step of the division, and the tests named here, from this repository alone.

Made with the code of commit `51af0e35cdd932dc9cc00e869bb5fdc481e45dd8`. Private data set: `acebf945fe2839611fca5a568634226f2df9abfe`.

## Slovenia, Croatia, Transylvania, Silesia, Scotland and Sweden divided by their own old districts, since 1 January 2027

This is the second half of the repair that jaksy9 decided on 31 December 2026. His decision names the east of Russia. Its reason, no false jumps after 1800, also holds for other places on the [list of numbers that do not fit](../research/timespan/counts/hanze/README.md#our-map-of-1800-beside-these-counts). Here we repaired those for which we found a count of their own near 1800. The sections above still have the numbers from before.

What was wrong is the same everywhere: one number stood for a large old land, or there was none at all, and HYDE divided it. Now the land is divided by its own old districts.

1. **Slovenia, Croatia, northern Serbia, Transylvania and the Banat.** Carniola, southern Styria, Istria, Dalmatia, civil Croatia and the whole Military Frontier had no count in our map. Now 34 old lands have the people of a printed count between 1785 and 1817 (Hassel 1823, Thirring 1938, Schwartner 1811), set to 1805 and then moved to 1800 by 0.6 % a year, and inside each land its districts of 1857 divide them ([habsburg_1805.py](../research/atlas/habsburg_1805.py)).
2. **Polish Silesia.** One number stood for the whole Prussian province. Now the districts of 1816 and 1817 in Hassel's book of 1819 divide it ([silesia_1817.py](../research/atlas/silesia_1817.py)).
3. **Scotland in 1755 and 1801.** The cities were only a part of an old shire. Now 126 parishes go to the council of today where most of each lies ([scotland.py](../research/atlas/scotland.py)).
4. **Sweden.** The series had joined some counties. Now there is also the count of 1805, the first with every county of today on its own.

| People in 1800 | before | now | later count |
|---|---:|---:|---:|
| Slovenia | 388,000 | 805,000 | 1,102,000 (1857) |
| Croatia | 1,138,000 | 1,598,000 | 2,181,000 (1857) |
| Lika-Senj | 21,200 | 83,400 | with a part of Zadar 155,000 (1857) |
| Zagreb county | 215,000 | 108,000 | |
| Bistrița-Năsăud | 49,700 | 128,000 | 152,000 (1857) |
| Silesian (Poland) | 1,180,000 | 386,000 | |
| Lower Silesian (Poland) | 833,000 | 1,040,000 | |
| Glasgow | 23,600 | 83,400 | |
| Dundee | 5,750 | 27,600 | |
| Edinburgh, city | 73,000 | 88,900 | |
| Midlothian | 41,800 | 17,000 | |
| Jämtland | 75,100 | 29,600 | 52,300 (1850) |
| Västernorrland | 30,500 | 55,500 | 99,600 (1850) |
| Örebro | 61,700 | 94,000 | 138,000 (1850) |

- **Slovenia has a rough test from outside.** Goehlert (1854) prints the counts of 1754 and 1786 for Styria, Carniola and Görz. For Slovenia the map does not use them. Divided like the count around 1800, and without the coast at Koper and Piran, which was Venetian, they give Slovenia 671,000 and 805,000 people. On the same ground the map now says 637,000 and 730,000, which is 5 and 9 % less. Before, it said 307,000 and 351,000. This tests the number of people, not the way we divide them, because both use the same districts of 1857. Three things explain a part of it. Old Styria had fewer people in 1816 (767,297) than in 1786 (819,449), and a map with steady growth cannot show that. And Carniola probably still held a county in Istria in 1786, so the two old numbers are a little too high. A list of places of the Austrian Academy of Sciences gives the Slovenian part of Styria 300,000 people in 1800, and there too the map has 5 % fewer. Most of that gap comes from the third thing: we set Styria to 1805 and then take five years of growth away, although it did not grow. Its count of 1801 alone would give 295,000.
- **The countries.** Scotland, Poland, Romania and Sweden have as many people as before, only in other places. The Balkans have 10.7 million in 1800 instead of 9.9. All of this comes from the lands of former Yugoslavia, which now have 5.5 million: 3.03 million in Slovenia, Croatia, northern Serbia and on the coast of Montenegro by the counts, and 2.42 million (before 2.46) in the other lands, which nobody counted.
- **Before 1800, former Yugoslavia is raised too, by 17 %.** On the finished map it comes out as 14 to 20 % more, depending on the century. Nobody counted it then. Its total came from HYDE and two books, and in 1800 these are too low. So the earlier total keeps its shape and grows by the same factor. Otherwise the other Balkan lands would lose 5 to 9 % of their people before 1800, Albania up to 13 %, without any new count. Now they move by 3 % at most, Albania by up to 5 %. The two older counts that cover a part of the Balkans, of 1495 and 1720, have a row for the rest of the country, and it moves with the total. This is a choice of ours. The test of 1754 and 1786 fits it, because without it Slovenia would be still lower then, but it does not prove it.
- **What moved before 1800.** The earlier numbers start from 1800, so the same places move in all centuries. In 1700 Slovenia goes from 250,000 to 516,000, Silesian from 677,000 to 232,000, Lower Silesian from 532,000 to 657,000, Glasgow from 6,110 to 14,800 and Bistrița-Năsăud from 26,700 to 62,000. In 1800, 11 % of the people of Scotland live in another region than before, 9 % in the Balkans and 9 % in Poland, and in 1700 5, 9 and 8 %. Since the total of Poland stays, Lesser Poland, Lower Silesian and Lubusz get most of what Silesian loses.
- **The hidden counts stay as good as they were.** People in the wrong old unit:

| Hidden count | map before | map now | map before, on the numbers of now | HYDE, on the numbers of now |
|---|---:|---:|---:|---:|
| Scotland 1755 (17 units before, 29 now) | 7.4 % | **7.6 %** | 12.1 % | 16.3 % |
| Sweden 1751 | 2.5 % | **2.7 %** | 2.5 % | 10.8 % |
| Sweden 1751 (1772 hidden too) | 4.0 % | 3.9 % | 4.0 % | 10.8 % |
| Poland 1000 (1340 hidden too) | 6.2 % | 5.8 % | 6.2 % | 7.8 % |
| Poland 1340 (1000 hidden too) | 9.0 % | 8.8 % | 9.0 % | 11.4 % |
| Poland 1578 | 8.6 % | **8.8 %** | 8.6 % | 10.9 % |
| Poland 1662 (1650 hidden too) | 9.9 % | 9.8 % | 9.9 % | 9.9 % |
| Balkans 1525 | 11.1 % | 10.9 % | 11.1 % | 12.3 % |

- Three of the eight are a little worse, five a little better. The others stay. All 72 together: 9.2 % before and now, HYDE 14.1 % before and 14.3 % now, because Scotland has finer units. We are closer than HYDE in 65 instead of 64, the new one is Poland in 1662 with a tenth of a point ([all tests](how_it_was_made/rows_1800_tests.csv)). None of the new counts of Slovenia, Croatia and Silesia is tested here, because there is no older count of theirs to hide. The ranges held the hidden number in 74 % of the regions of Poland (before 65 %), 90 % in Scotland (88 %) and 97 % in Sweden (100 %). Their width is the same as before.

**What stays weak:**
- **The dates are rough.** Carniola, Görz, Istria, Fiume, Karlstadt and Dalmatia were counted in 1816 and 1817, 1.16 million people. We use these numbers for 1805 as they are, because Styria had fewer people in 1816 than in 1801, so these years of war and hunger brought no growth there. With growth of 0.6 % a year from their real year, Slovenia would have 772,000 people in 1800 (4 % fewer), Croatia 1,559,000 (2 % fewer), and Istria and most of Dalmatia 7 % fewer. For Styria it goes the other way: the map works with 782,000 people in 1800, and the count of 1801 has 811,114.
- **We take it that the districts of one old land grew alike until 1857.** The old lands themselves grew between 1.04 and 1.98 times. The plain in the south of old Hungary filled up fastest: the Banat frontier 1.98 (its number of 1805 may also be too low, because it had 129,216 people in 1802 and 175,044 in 1815), Torontal 1.89, Bács 1.77 and the battalion of Titel 1.71 times. Inside these lands the division is least sure.
- **Old borders moved between 1805 and 1857.** We moved back what we found: the north of southern Styria (69,308 people of 1857) and Muraköz (57,121). In the first round we had missed both, and the checker found them. There may be smaller ones. That the river Mur was the northern border of southern Styria at Leibnitz is our reading of a list of offices, not printed.
- **Transylvania may be up to 4 % too high.** We add the frontier (131,942 people in 1802) to the census of 1785 and 1786. Thirring says that the census left out only about 60,000 people there, so up to 72,000 could count twice.
- **Cetinje** is the coast of Cattaro, and we take the land behind it, a quarter of the region, to be as full. Nobody counted it.
- **Silesia:** some of the 19 districts have numbers of 1803 or 1806, and the west of the province is divided by its people of 1849. Silesian still says "no old count", because less than half of its people were counted near 1800. The rest follows from the old numbers of Lesser and Greater Poland.
- **Scotland:** a parish goes to one council as a whole. For three parishes at the edge of Dundee and for Cardross we found no source for the right side. Cadder goes to North Lanarkshire as a whole (2,120 people in 1801), but a part of it, with Bishopbriggs, lies in East Dunbartonshire today. Renfrew and Lanark still have their old shape outside these parishes. The parish numbers of 1755 are Webster's, printed in 1798 (Sinclair, volume 20). Some parishes stand in another shire there than in our list, which follows Kyd, so 16 of the 33 shires differ. The total is the same.
- **Not repaired, because we found no count of their own near 1800:** Greece, Manchuria, Inner Mongolia, Xinjiang, Qinghai, Tibet, Istanbul, the south-west of Lithuania and the south of Wales inside its counties. **Finland** has two lists of 1800 that do not fit each other. Without the one by landscape, Central Finland would have 54,500 people instead of 16,300, but the hidden counts of 1754 and 1769 get worse (6.5 to 7.8 % and 6.0 to 7.4 %). So we left it.

To repeat it: `bash research/atlas/all.sh open`, then [rows_1800.py](how_it_was_made/rows_1800.py), which says the other steps. The first step needs our private data set. The three scripts named above show every step of the division from this repository alone. `habsburg_1805.py` also shows the test for Slovenia.

Made with the code of commit `718d9bb9b9d46d87859da916a59c0fd735f0a49b`. Private data set: `acebf945fe2839611fca5a568634226f2df9abfe`.

## The years after 1800, since 1 January 2027

The map now goes on to 2020: **1850, 1900, 1950, 2000 and 2020**, and every year in between, for all 1,282 regions. jaksy9 decided this on 30 December 2026 ([plan](../docs/plan-timespan.md)). **No number from 1000 to 1800 has changed.** The viewer and the files in HYDE's format still end in 1800, they come next.

**The rule** ([after_1800.py](../hidden_census/after_1800.py)) is simpler than before 1800, because nearly every region was counted:
1. Each region goes from its number of 1800 through every number after it. In between, its people change steadily, and the great disasters of the [list](disasters.csv) are steps.
2. A number for several regions together is divided by the finer numbers of these regions from other years. 65 regions have no finer number in any year after 1800, so they are divided as in 1800: 41 on the Balkans (30 of them in Kosovo), 9 in Iceland, 6 in Ireland, 4 in Andorra, 3 in Luxembourg and 2 in Liechtenstein. **Nobody counted their part,** so their ranges are wide: in 2020 the highest number is 10.5 times the lowest in the middle case. All regions of such a number together have a narrow range again.
3. Where a whole land has no table for a year, a [published total](totals_after_1800.csv) says how many people lived there, and the numbers around it say where: China in 1875, 1900, 1925 and 1950, Korea in 1850 and 1950, Russia, Ukraine, Belarus and Moldova in 1950. In China in 1900 and 1925 and in some of the others, tables of other years lie within 15 years, and the total is used all the same.
4. HYDE has no step of its own in this rule, but it is not quite out of it. It stands behind the number of 1800 wherever no count divides a land, and it helps to cut old districts at the borders of today: in Russia in 1858 and 1897, in old Austria in 1857, in other lands of the east around 1900, in Liaoning in 1919 and 1940, in Portugal in 1950, and for some numbers out of HANZE.
5. Of two numbers of a region within 3 years, only the surer one counts. A count that holds less than half of a region is not used for it. Three numbers of HANZE for 1870 are left out (Rheinland-Pfalz, Saarland and Lubusz), because they do not fit the counts of 1849 and 1900, which also stand in the test below. In China in 1820, nine prefectures with 1.4 % of the people are left out, because the handbook covers less than half of each.

**What the numbers rest on.** 6,932 numbers from 61 sources ([counts_after_1800.csv](counts_after_1800.csv)): 1,910 counts, 4,083 out of data sets and 939 estimates. How they were collected stands [here](../research/timespan/counts/README.md). Share of the people whose region has a number within 15 years, in percent:

| `evidence` | 1850 | 1900 | 1950 | 2000 | 2020 |
|---|---:|---:|---:|---:|---:|
| count within 15 years | 33.5 | 23.4 | 23.9 | 10.6 | 10.1 |
| data set within 15 years: HANZE 2 or the grid GHS-POP. **This is not a count** | 0 | 22.7 | 28.5 | 86.6 | 87.2 |
| estimate within 15 years: worked out by somebody, or a table that we raised to a published total | 62.3 | 52.9 | 4.9 | 2.7 | 2.7 |
| steady change: no number is near, the people change steadily between two other years | 4.2 | 1.0 | 42.7 | 0 | 0 |

In 1950 all regions with steady change lie in today's China.

**All people of the map beside HYDE 3.5**, in millions:

| | 1800 | 1850 | 1900 | 1950 | 2000 | 2020 |
|---|---:|---:|---:|---:|---:|---:|
| Our map | 547 | 726 | 893 | 1,190 | 2,173 | 2,368 |
| HYDE 3.5 | 510 | 726 | 841 | 1,162 | 2,115 | 2,251 |

The two differ most in Manchuria and Inner Mongolia (ours has 84 % fewer people in 1850 and 47 % fewer in 1900), in Xinjiang, Tibet and Qinghai (48 and 26 % fewer in 1850 and 1900, but 26 % more in 2020), Germany (25 and 21 % fewer), Korea (24 and 21 % more), the Balkans (21 and 20 % more), Ireland (15 and 18 % fewer), Russia and its neighbours (19 % more in 1850), China (16 % more in 1900), Malta (18 to 22 % more, 44 % in 2020), Iceland (19 to 30 % more from 1900 on) and Norway (13 to 21 % more).

### How good is it?

Each number was hidden once, together with every other number of its country and every published total within 15 years, and worked out from the rest ([tests_after_1800.csv](tests_after_1800.csv)). The map of 1800, from which the rule starts, was worked out again without the hidden counts, because some of them divide it. Only counts up to 1805 stay (that of 1801 when France in 1811 is hidden), and the totals of the countries in 1800. People in the wrong old unit, mean of the countries:

| Hidden | Our rule | The closest other number copied | HYDE | Ours is closer than HYDE | Our ranges held (should be 80 %) |
|---|---:|---:|---:|---:|---:|
| **real counts** with two units or more: 82 in 24 countries | **3.9 %** | 6.0 % | **9.5 %** | in 78 | 80 % |
| everything, with the data sets and estimates: 235 in 28 countries | 3.9 % | 5.7 % | 7.7 % | in 185, 4 ties | 81 % |
| real counts without the 7 that still help from behind | 4.0 % | 6.0 % | 9.4 % | in 71 of 75 | 81 % |

- **HYDE is better for four real counts:** the three departments that came to France in 1860, in 1861 (6.4 against 1.7 %), Austria in 1816 (3.3 against 3.1 %), and the republics of the Soviet Union in 1959 (2.6 against 1.9 %) and 1970 (2.4 against 2.2 %). Among the other numbers it is better 42 times, most often in Austria (6) and Iceland (5).
- **Seven counts still help from behind** (column `behind_1800`). Their districts of 1849, 1857, 1858 and 1897 showed how the old lands of Russia, Galicia, Transylvania, Croatia and Silesia lie in the regions of today, also for the map of 1800. So their tests are easier than they look. The third row leaves them out.
- **This is no contest.** HYDE itself was made with many of the later censuses, and between its years (1800, 1850, 1900, 1950, 2000, 2020) we took steady growth.
- **The second row says less.** A number out of HANZE is hidden there and worked out partly from other numbers out of HANZE.
- **Totals:** in the middle case the sum of a hidden real count with two units or more is 5.5 % off, HYDE 7.3 %. With everything it is 5.8 and 6.3 %. The worst real count among them is the north-west of Turkey in 1927 (50 % too many), the worst estimate Manchuria and Inner Mongolia in 1850 (79 % too many). Counts with one unit are often further off: Mongolia in 1950 (125 % too many), Melilla in 1900 (90 % too many) and Austrian Silesia in 1900 (52 % too many).
- **The great disasters do not help to say where people lived:** 3.9 % with and without them.
- **The width of the ranges was fitted on these same hidden numbers,** so that they hold 80 % is no surprise. It came out nearly the same with any one country left out, and we took it a little wider ([range_after_1800.py](how_it_was_made/range_after_1800.py)). This counts every country the same. If every number counts the same, the ranges up to 1900 hold 88 % and those after 1900 only 76 %, because China has many numbers there. The ranges are too narrow in Mongolia, in Xinjiang, Tibet and Qinghai, Iceland, Ireland, China, Korea, the Balkans and Manchuria.
- **Regions that nobody counted alone** cannot be tested themselves. So we took regions with a number of their own, put 3 or 8 neighbours together as if only their sum were known, and let the map divide it as in 1800. After 1900 the middle miss of a region is then 22 and 36 %, and the ranges hold 84 and 77 %. Their width after 1900 was set with this test.
- **The rule of the years before 1800**, which mixes in HYDE's pattern, does a little worse on the same hidden numbers outside China: 4.7 against 3.9 % on 82 real counts, and 3.9 against 3.7 % on all 228 ([old_rule_after_1800.py](how_it_was_made/old_rule_after_1800.py)).

All countries. Percent of the people in the wrong unit, mean of the tests of a country. Only numbers with two units or more are counted here: with one unit there is nothing to put in the wrong place ("-").

| Country | Real counts hidden | Ours | HYDE | All numbers hidden | Ours | HYDE | Ranges held, % |
|---|---:|---:|---:|---:|---:|---:|---:|
| Austria | 1 | 3.3 | 3.1 | 7 | 3.2 | 1.2 | 95 |
| Balkans | 8 | 8.0 | 22.5 | 24 | 5.8 | 15.3 | 70 |
| Belgium and Luxembourg | 1 | 1.6 | 2.5 | 6 | 2.2 | 2.5 | 93 |
| China | 0 | - | - | 7 | 9.7 | 11.8 | 67 |
| Czech lands and Slovakia | 1 | 3.8 | 10.0 | 7 | 3.3 | 5.5 | 90 |
| Denmark | 1 | 0.2 | 9.2 | 8 | 1.7 | 6.0 | 97 |
| England and Wales | 3 | 5.1 | 16.8 | 5 | 3.9 | 12.0 | 87 |
| Finland | 1 | 10.3 | 17.9 | 8 | 3.8 | 12.1 | 77 |
| France | 6 | 2.3 | 2.2 | 11 | 2.7 | 2.9 | 93 |
| Germany | 2 | 3.0 | 10.1 | 7 | 3.1 | 5.2 | 81 |
| Hungary | 1 | 5.9 | 7.4 | 6 | 3.8 | 4.7 | 91 |
| Iceland | 0 | - | - | 6 | 6.8 | 5.3 | 46 |
| Ireland | 11 | 2.9 | 14.7 | 11 | 2.9 | 14.7 | 57 |
| Italy | 4 | 2.4 | 12.6 | 11 | 2.5 | 10.8 | 97 |
| Japan | 5 | 3.9 | 10.9 | 10 | 3.0 | 12.2 | 85 |
| Korea | 1 | 6.8 | 7.7 | 6 | 5.1 | 6.6 | 66 |
| Malta | 0 | - | - | 0 | - | - | 80 |
| Manchuria and Inner Mongolia | 0 | - | - | 6 | 6.2 | 7.1 | 71 |
| Mongolia | 0 | - | - | 0 | - | - | 25 |
| Netherlands | 2 | 1.1 | 2.8 | 8 | 1.7 | 2.7 | 96 |
| Norway | 1 | 3.0 | 4.2 | 6 | 3.2 | 5.5 | 92 |
| Poland | 5 | 5.2 | 12.6 | 12 | 4.2 | 9.0 | 75 |
| Portugal | 2 | 3.2 | 7.5 | 5 | 3.7 | 6.4 | 85 |
| Romania | 3 | 3.2 | 4.7 | 7 | 3.1 | 3.8 | 76 |
| Russia, Ukraine, Belarus, Baltic | 12 | 4.4 | 11.7 | 22 | 4.3 | 10.3 | 75 |
| Scotland | 3 | 4.7 | 20.0 | 5 | 3.9 | 15.8 | 85 |
| Spain | 1 | 3.4 | 3.9 | 6 | 3.9 | 3.4 | 84 |
| Sweden | 5 | 2.8 | 7.1 | 7 | 2.7 | 7.3 | 89 |
| Switzerland | 2 | 2.2 | 5.4 | 7 | 2.7 | 6.4 | 89 |
| Xinjiang, Tibet and Qinghai | 0 | - | - | 4 | 6.1 | 8.0 | 38 |

**Too few real counts for a test:** Iceland, Malta, China, Mongolia, Manchuria and Inner Mongolia, and Xinjiang, Tibet and Qinghai have none. Austria, Belgium and Luxembourg, the Czech lands and Slovakia, Denmark, Finland, Hungary, Korea, Norway and Spain have one. Mongolia and Malta are one region each.

### Great disasters after 1800

[disasters.csv](disasters.csv) has 52 new rows from 1846 to 1961, among them the famine in Ireland, the Taiping war and the other wars and famines of China, the Soviet famine, both world wars and the Korean war. Where a loss does not fit the numbers before and after, the map takes a smaller or larger one, inside the range of the list. Where a book gives no range, it is ours, and the list says so.

- 33 rates by province come from two research papers: Cao Shuji 2005 for China from 1853 to 1879 and from 1959 to 1961, and Levchuk and others 2020 for the Soviet famine of 1932 to 1934. jaksy9 decided on 1 January 2027 that they go in with both papers named. If an author objects, they come out again.
- **Inside a province the losses were uneven.** Where the paper names prefectures that were spared, the dead stand on the others: Jiangsu and Anhui in the Taiping war, Gansu in the war of 1862 to 1873, Henan in the famine of 1876. Otherwise every prefecture of a province has the same rate. For Anhui, Gansu and Henan the paper also prints a rate for every prefecture (from 18 to 94 % in Anhui). We do not use them, because jaksy9 was asked for rates by province only.
- **Missing:** the Taiping war in Hunan (by the same paper about 2 million dead, 9.2 %), the provinces of China that lost less than 3.4 % from 1959 to 1961, the Russian civil war and the famine of 1921, the war of 1937 to 1945 in China, Japan's losses in 1945, and all flights and expulsions, such as those after 1945. The world wars are listed only for the Serbia and the Romania of that time (1914 to 1918), and for Poland, the western Soviet Union, Yugoslavia, Greece and Hungary (1939 to 1945). Other countries are missing, among them Germany, Austria and Turkey.

### What is weak after 1800

- **65 regions have no number of their own after 1800** (point 2 of the rule). Their part is that of the map of 1800. Where a capital drew the people of a whole country, as in Iceland, even the wide ranges can miss. A count for them would help more than any better rule.
- **China** has no count after 1800 that we may use. In 1820 the provinces follow Broadberry and Guan 2026, between their numbers of 1770 and 1850, and only inside a province the handbook of that year divides. 16 of 17 provinces are within about 6 % of the paper, but Shaanxi with Gansu is 16 % above it (31.3 against 27.0 million). Its numbers of 1850 are estimates too, and those of 1910 and 1919 are old tables that missed many people and contradict each other. So we raised both to a total (steady growth between our totals of 1900 and 1925, which are the middle of Gapminder and McEvedy and Jones 1978, less Taiwan and the lands that a table leaves out), and gave every province the middle of the two (column `raised_by`). In 1919 this takes Jiangsu, Guangxi, Fujian and Zhejiang a little below their table. The registers of Korea in 1911 and 1938 are raised in the same way, by 19 and 5 %, to totals between those of Cha and Kim 2012 for 1910, 1915, 1935 and 1940. Korea's total of 1850 is an estimate of Kwon and Shin 1977 (16.4 million). Gapminder has 14.0 million, McEvedy and Jones 9 million. Around 1950 there is only a rough grid of 1975 and the total of the United Nations, so where people lived in 1950 is steady change between 1919 and 1975. Places that grew fast before 1950 are probably too low: the prefecture with Shanghai has 2.8 million on our map in 1950, and 3.8 million in HYDE.
- **2020 in China, Ukraine, Belarus, Moldova and Korea** comes from the grid GHS-POP. In the middle case it is about 6 % away from China's own census ([how good it is](../research/timespan/counts/rest/README.md#how-good-is-the-grid)).
- **HANZE in the years before 1950** is often a later census moved back with one growth rate, above all in the Balkans, Slovakia, Lithuania and a part of Poland ([where](../research/timespan/README.md#what-hanze-really-counted)).
- **Jumps after 1800.** In 29 regions the number of 1800 and the first number after it may not fit together: there the region grows at least twice as much as its country, or at most half as much. `people` and `area` say so. In Albania: Kukës. In Greece: Central Greece, the Ionian Islands, and the islands of the north and the south Aegean. In China: Heilongjiang and Maogong. In Russia: Chelyabinsk, Kalmykia, Khanty-Mansiysk, Krasnodar, Nenets and Stavropol. In Ukraine: Kherson and Zaporizhzhia. In Turkey, where our map has only a strip of some of them: Balıkesir, Bursa, Yalova and Kırklareli. Then Ialomița, Ștefan Vodă, Świętokrzyskie, Central Finland, Melilla, North Lanarkshire, Blaenau Gwent, Caerphilly, Cardiff and Newport. In South Wales and Lanarkshire the old counties as a whole did grow fast. How their people of 1800 lay inside them is less sure. In Tibet, Istanbul and the rest of Manchuria the number of 1800 rests on no count, and Suceava is probably too low in 1800.

To repeat it: [how_it_was_made](how_it_was_made/README.md#the-years-after-1800).

Made with the code of commit `4f46da313e9118dcd9e9624a768a028a6290b004`. Private data set: HYDE's own files (`maps/HYDE 3.5/`) at `d7aff8afe52c5f52cf18f21adf7874fc94221431`. Private project files: the list of cells in the archive `2 full map, cells4.zip` (SHA-256 begins `f42544ddef753e96`), only for the column of HYDE. The counts come from the tables in [research/timespan/counts](../research/timespan/counts/README.md), which name theirs.

## How it differs from the full map

The [full map](../research/atlas/README.md) also uses tables that we may not pass on. In the open map these are replaced by old books: England 1086 and 1377, the Netherlands 1795, Sweden from 1751, Denmark 1801, Ireland 1712 to 1790, Italy from 1505, Austria from 1754, Switzerland from 1678, Hungary 1494 and 1495.

These three numbers are from before the older counts for Italy, Austria, Switzerland, France and Hungary came in, before the repair of China, before HYDE 3.5 in all years and before the two repairs of 1 January 2027:

- The two maps place 1 to 4 % of the people in different regions, depending on the century.
- 98 % of the open numbers lie inside the range of the full map. The ranges are about as wide.
- The largest differences are in Denmark, the Netherlands, Hungary, Italy, Romania, England and Sweden, up to 10 to 14 % of the people of the country.

## What is weak

Up to 1800. After it: [here](#what-is-weak-after-1800).

- **Italy:** most counts before 1800 cover one old state. "Count within 60 years" can there mean one number for a whole state, such as Tuscany: how its people divide inside still comes from 1800. `people` says how many regions share the count. Sicily, Sardinia, Piedmont, Genoa and Tuscany have only totals, for the most part estimated by Beloch from counts. Modena, Reggio Emilia, Parma, Piacenza and Sondrio have no count before 1800, so everything earlier is a rough guess there, and Trentino, South Tyrol, Trieste and Gorizia have nothing. The plagues of 1630 and 1656 come from the list of disasters. After the plague of 1656 the map does badly: hide the hearths of Naples of 1669, and 14.0 % are in the wrong place, HYDE 12.7 %.
- **Austria:** the first real count is that of 1754, for Upper Austria that of 1786. Tyrol, Vorarlberg, Salzburg and Burgenland have none before 1816. For Lower Austria there are older estimates by historians.
- **Switzerland** has all cantons only around 1798. Around 1768 there are 16, around 1749 nine and around 1678 three. Fribourg, Geneva, Glarus, Graubünden, St. Gallen, Thurgau, Ticino and Valais have none before 1798, so everything earlier is a rough guess there. How often the ranges hold in Switzerland is not in `range.json`.
- **France in 1700:** most provinces are divided by the hearths of their tax districts, the others (Brittany, Provence, Dauphiné, Montauban, Béarn, Artois, Flanders, Roussillon, the Three Bishoprics) stay whole. Burgundy has no number, because none of that time holds: the map fills it from its neighbours, and says "before the first count" for Ain, Côte-d'Or and Saône-et-Loire. Yonne says "count within 60 years", but about 40 % of its people lived in Burgundy too. Flanders is only roughly right, because its number holds 55,000 to 70,000 people of today's Belgium, and Berry may be too low. We have no hearths for the towns Orléans and Chartres. Between 1328 and 1700 there is no count.
- **Hungary in 1720** is a tax list. It has 2.6 million people for Hungary and Transylvania, without Croatia and the military border. [Other estimates](https://en.wikipedia.org/wiki/Demographics_of_Hungary) of 1720 go up to 4.5 million, and nobody knows if the list missed the same part everywhere. It probably missed fewer in the west. In the book, Szatmár includes Kővár, and Bács-Bodrog the border guard.
- **Hungary in 1495** lacks the south and the lands of the Saxons and Székelys. They kept their tax and are not in the accounts.
- **The ranges are too narrow** for Russia, Hungary, Romania, China and Poland. There they held only 50 to 74 % of the hidden numbers instead of 80 %. The numbers for Italy (89 %), Austria (100 %), France (87 %) and Hungary (53 %) in `range.json` are from before the older counts came in.
- **Between two centuries** the numbers follow steady growth and the [great disasters](disasters.csv). The losses are rough numbers from books, one for a whole area. Where they do not fit the people at the two ends of the century, the map takes a smaller or larger loss; `people` shows both numbers. Smaller plagues, wars and famines are missing, and all of those in East Asia before 1853. This brings totals closer to published ones (north and centre of Italy by decade 6.7 % off instead of 8.6 %, Germany 4.1 % instead of 5.4 %, both tested before the older counts for Italy came in), but it does not change where people lived for the better or the worse. [How we tested it](../research/simulation/README.md)
- **Counts are not the truth.** Hearths, taxpayers and communicants stand for people, and we take the same number of people per hearth everywhere in a country.
- Old units were placed on today's regions by hand, with rough shares where borders cut through.
- **China in 1393:** 87 of the 269 prefectures have no sure number. 73 are marked as uncertain (column `doubt` in `china_shares.csv`), because no old book that we have settles their number. The other 14 lie outside the count of 1393 (`covered` is 0). The ranges of the 54 without a usable number are about twice as wide as before. The text of the handbook of 1461 that we read is a later edition: about 85 of its counties (4 % of the li) were founded after 1461, some of them for the second time. It does not say if the number of the county that lost the land was cut at the same time, so a few prefectures may be a little too high.
- **China:** the borders of the old prefectures may not be passed on. So there are no coordinates and no cells for China, and `china_shares.csv` gives the result of the counts instead of the overlaps.

More about the method: [research/atlas](../research/atlas/README.md).

## Licence

Data: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), because parts come from Wikipedia and from the lists of the Low Countries. Name "hidden-census, open map" and HYDE (Klein Goldewijk and others). Code: MIT. Borders: Natural Earth, and the Historic County Borders Project for England. Towns: GeoNames, CC BY 4.0. Each source has its own line in `sources.csv`.
