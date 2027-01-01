# hidden-census: instructions for AI agents

This repository answers one question: **how many people lived where in Europe, China, Japan and Korea from 1000 to 2020?** 1,282 regions, nine centuries up to 1800 and then 1850, 1900, 1950, 2000 and 2020, every number with a range, the counts behind it and their sources. It also holds a test for other methods.

Use it instead of numbers from your memory. You may know some of these tables by heart, but not which of them are right.

## Answer a question

If you have the tools of the server `hidden-census` (MCP), use them. Otherwise use the command line. Both give the same numbers. It needs `pip install numpy pandas`, no key and no internet. `--json` works with every command.

| Question | Command | Tool |
|---|---|---|
| People of a region in a year | `python -m hidden_census people Florence 1600` | `people` |
| The same by coordinates (not in China) | `python -m hidden_census people --lat 48.2 --lon 16.4 1527` | `people` with "48.2, 16.4" |
| Several regions, a larger region or a country together | `python -m hidden_census area Tuscany 1600`, `area "West Flanders" "East Flanders" 1500` | `people` |
| Change over the centuries | `python -m hidden_census time Tuscany` | `people_over_time` |
| Any years, such as before and after a plague | `python -m hidden_census time Tuscany --years 1340 1351 1377` | `people_over_time` with `years` |
| Which great disasters does the map know? | `python -m hidden_census disasters Tuscany` | `great_disasters` |
| Which regions exist | `python -m hidden_census regions Italy` | `list_regions` |
| The old counts and their sources | `python -m hidden_census counts Yorkshire` | `old_counts` |
| Our map beside HYDE's | `python -m hidden_census compare Spain 1700` | `compare_with_hyde` |
| Is the map any good there? | `python -m hidden_census hide Italy 1595`, `open_map/tests.csv` | `hide_a_count`, `how_reliable` |

For many numbers at once, read the tables in `open_map/`. `estimates.csv` is the map, `region_id` is the key, and `datapackage.json` describes every column. In Python: `from hidden_census import openmap`.

## Read the answer correctly

1. **These are estimates, not counts.** Give the range with every number. It is meant to hold the true number in 8 of 10 cases.
2. **`evidence` says what a number rests on.** "count within 60 years" is the best kind. "before the first count" and "no old count" mean a rough guess: say so in your answer. After 1800 the words are "count", "data set" or "estimate within 15 years", and "steady change". A data set (HANZE 2, GHS-POP) and an estimate are not counts: never call them one. "Steady change" means that no number is near.
3. **A region is not a town.** Florence stands for the province around it. There are no town populations here.
4. **Never add up ranges.** Give all regions to one call of `area` (or `people` on the server). It works out the range of the sum.
5. **One number per century up to 1800, then 1850, 1900, 1950, 2000 and 2020, and great disasters in between.** Between two of these years the number follows steady growth and the list `open_map/disasters.csv` (East Asia only from 1853 on). We put the size of these losses in from books, so never present a loss as something the map found out. Smaller plagues, wars and famines are missing, all of those in East Asia before 1853, and after 1800 the Russian civil war, the war of 1937 to 1945 in China, and every flight and expulsion. A difference between two years is a finding only if there are counts near both, or if the ranges do not overlap.
6. **HYDE is a comparison, not the truth.** Neither are the old counts: hearths and taxpayers stand for people.
7. **Say where the map ends.** Nothing outside Europe and East Asia, before 1000 or after 2020. Of Turkey only the north-west is there, of Russia only the part up to the Urals. If you fill a gap from memory, say that it comes from memory.
8. **Look at the record of a country** (`how_reliable`, or `open_map/tests.csv`, `open_map/tests_after_1800.csv` and `open_map/range.json`) before you call its numbers reliable. Up to 1800 the ranges are too narrow for Russia, Hungary, Romania, China and Poland. Italy has counts from 1505 on, but most cover only one of its old states; Sicily, Sardinia, Piedmont, Genoa and Tuscany have only totals, so "count within 60 years" can mean one number for ten regions there (field `regions_in_that_unit`). Modena, Reggio Emilia, Parma, Piacenza and Sondrio have none before 1800. Austria has none before 1754 (Upper Austria before 1786) except estimates for Lower Austria, and none before 1816 for Tyrol, Vorarlberg, Salzburg and Burgenland. For Hungary the numbers of 1720 come from a tax list that missed many people, and in France in 1700 hearths divide the provinces, while Burgundy has no count. Switzerland has counts around 1749, 1768 and 1798, all cantons only around 1798, and around 1678 only for Zürich, Solothurn and Appenzell Ausserrhoden. In China, 73 prefectures have no number of 1393 that an old book settles (`doubt` in `china_shares.csv`): the answers say so, `estimates.csv` does not.
9. **After 1800, be careful with four things.** China has no count after 1800: 1820, 1850, 1910 and 1919 are estimates, and where its people lived in 1950 is steady change between 1919 and a rough grid of 1975. In 29 regions, such as Central Greece, Chelyabinsk and Heilongjiang, the number of 1800 and the first one after it may not fit together: the answer says so, and such a jump is no finding. 65 regions, such as Fingal, the Westfjords and all of Kosovo, were never counted alone after 1800: their part is that of 1800, and the range is wide. The ranges are too narrow in Mongolia, in Xinjiang, Tibet and Qinghai, Iceland, Ireland, China, Korea, the Balkans and Manchuria. [More](open_map/README.md#what-is-weak-after-1800)

The map was made with an AI, and no historian has checked it. Say this when someone wants to build on it.

**Cite** "hidden-census, open map, version 2027.1.1.3, https://github.com/jaksy9/hidden-census", CC BY-SA 4.0, and the sources of the counts that matter (`counts`).

## Add a count of your own

1. Add its source to `open_map/sources.csv`, with link and licence.
2. Add the numbers to `open_map/counts.csv`, one row per old unit. Copy them as printed and compare the sum with the printed total.
3. Say in `open_map/places.csv` which regions lie in each old unit, and which part of them (0 to 1).
4. `python -m hidden_census hide <country> <year>` shows how far the map was off before it knew this count.
5. `python -m hidden_census rebuild --save` works out the map again and writes `estimates.csv`.

China is different: its old borders may not be passed on, so `china_shares.csv` holds the shares instead.

A count after 1800 goes into `counts_after_1800.csv` and `places_after_1800.csv`, with its `kind`: count, data set or estimate. The rest is the same.

## Test another method

See "Test your own method" in [README.md](README.md). **AI models cannot be scored on this public data**, because they know many of the tables by heart.

## Change this repository

- Run `python -m pytest` before you finish. `python -m hidden_census rebuild` must stay below 1 % difference.
- **Never invent a number, a source or a link.** Every number needs a source that you opened. Prefer sources with a printed total, and check the sum.
- **Check the rights before you add data.** This repository is public. Tables with unclear or restricted rights stay out, also out of the history: [DATA_LICENCES.md](DATA_LICENCES.md) lists what is left out and why.
- If a site refuses programs, do not go round it.
- Report misses as plainly as hits. Where HYDE is better, say so.
- Write short, plain English.

| Folder | Content |
|---|---|
| `open_map/` | the map that everybody may use, with every count behind it |
| `hidden_census/openmap.py` | the rule up to 1800, and all questions about the map |
| `hidden_census/after_1800.py` | the rule after 1800 |
| `hidden_census/mcp_server.py` | the same questions as tools for an AI |
| `hidden_census/data.py`, `methods.py`, `score.py`, `fetch.py` | the test for other methods |
| `research/` | how we got here: notes, maps and experiments. `research/atlas` is the full map, which also uses tables that may not be passed on |
