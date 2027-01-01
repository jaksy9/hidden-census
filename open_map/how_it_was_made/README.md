# How the tables were made

You do not need these scripts to use, check or rebuild the map. `python -m hidden_census rebuild` does that from the tables alone.

They show how the old books became the tables. They run together with the code in [research/atlas](../../research/atlas), which also says how: `bash research/atlas/all.sh open`. This needs our private data set, for example for the borders of the Chinese prefectures. The new tables go to a work folder, not to `open_map/`.

| Script | What it does |
|---|---|
| `data_open.py` | the counts read for this version, with the source and the places of every old unit |
| `open_swap.py` | takes out every count that may not be passed on and puts the free ones in |
| `central.py` | places the counties of old Hungary and the districts of Bohemia by their towns |
| `older_counts.py`, `older_counts.csv`, `older_counts_tests.csv` | older counts for Italy, Austria and Switzerland: every number as printed, the places, and the hidden counts before and after. This one runs in the repository, at any time |
| `naples_towns.csv`, `naples_parts.py` | the 1,856 towns of the Kingdom of Naples in 1561, with their hearths and the province of today, and the parts of the old provinces that follow from them |
| `france_1700.py`, `france_1700.csv`, `france_hearths.csv`, `france_parishes.csv` | France in 1700: the numbers of Vauban beside those of the reports he used, the hearths of 443 tax districts, 20,725 parishes and towns that show where a district lay, and the count that follows from them (without Burgundy, for which no number holds). Runs in the repository, at any time |
| `hungary_counties.py`, `hungary_counties.csv`, `hungary_parts.csv` | Hungary in 1720 and 1787: the printed table, and how each old county is shared out over the counties of today. Only `place` needs the work folder of the full map |
| `france_hungary_tests.py`, `france_hungary_tests.csv` | all hidden counts with the map before and after these two |
| `hyde_rows.py`, `hyde_rows_tests.csv` | takes over what comes from HYDE from such a run into `open_map/`, and nothing else, and all hidden counts with the map before and after HYDE 3.5 came into all years |
| `china_add.py` | China, only from our own reading of the old books |
| `china_rows.py` | takes over China from such a run into `open_map/`, and nothing else, and works out its seven hidden counts |
| `tests.py` | the list of hidden counts |
| `export_open.py` | writes the tables of `open_map/`, except `disasters.csv`, which is written by hand, and `tests.csv`, which comes from the public code. Do not copy its output over `open_map/`: the other names of nine towns in `towns.csv` and the entry for `disasters.csv` in `datapackage.json` were added later and would be lost |
| `larger_regions.csv` | which larger region of today (such as Tuscany) a region of Italy, France or Spain lies in, from Natural Earth |

## The years after 1800

| Script | What it does |
|---|---|
| `after_1800.py` | puts the seven parts of [research/timespan/counts](../../research/timespan/counts/README.md) together and writes `counts_after_1800.csv`, `places_after_1800.csv` and `totals_after_1800.csv`. It says which numbers are left out and why, and how four tables were raised to a published total. Runs in the repository, at any time; `--check` only compares |
| `hyde_after_1800.py` | adds up HYDE 3.5 after 1800 in our regions. Needs HYDE's files and the private list of cells. It adds up 1800 again first, as a check |
| `old_rule_after_1800.py` | the same hidden numbers with the rule of the years before 1800, for comparison. Runs in the repository, 15 seconds |
| `range_after_1800.py` | fits the width of the ranges on the hidden numbers, also without each country in turn. Then it puts counted neighbours together and divides them again, for the regions that nobody counted alone. Runs in the repository, 30 seconds, writes nothing |
| `tests_after_1800.py` | hides every number after 1800 once, also from the map of 1800, and writes `tests_after_1800.csv`. Runs in the repository, one minute |

After a change: the first script, then `python -m hidden_census rebuild --save`, then `tests_after_1800.py`. The rows of `disasters.csv` are written by hand.
