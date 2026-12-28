# How the tables were made

You do not need these scripts to use, check or rebuild the map. `python -m hidden_census rebuild` does that from the tables alone.

They show how the old books became the tables. They run in our working folder, together with the code in [research/atlas](../../research/atlas).

| Script | What it does |
|---|---|
| `data_open.py` | the counts read for this version, with the source and the places of every old unit |
| `open_swap.py` | takes out every count that may not be passed on and puts the free ones in |
| `central.py` | places the counties of old Hungary and the districts of Bohemia by their towns |
| `older_counts.py`, `older_counts.csv`, `older_counts_tests.csv` | older counts for Italy and Austria: every number as printed, the places, and the hidden counts before and after. This one runs in the repository, at any time |
| `china_add.py` | China, only from our own reading of the old books |
| `tests.py` | the list of hidden counts |
| `export_open.py` | writes the tables of this folder |
| `larger_regions.csv` | which larger region of today (such as Tuscany) a region of Italy, France or Spain lies in, from Natural Earth |
