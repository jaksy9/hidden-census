# hidden-census

**An open test for reconstructing past populations.** We hide real historical counts, let methods guess them, and score the guesses.

Status: early version, 28 December 2026.

**How it was made.** An AI model, Claude, collected most of the numbers, wrote the code and the texts. jaksy9 directed the work. No historian or demographer has checked it yet. If you find a mistake, please open an issue.

## Ask the map
**[The open map](open_map/README.md)**: how many people lived in 1,282 regions of Europe and East Asia, every hundred years from 1000 to 1800, then 1850, 1900, 1950, 2000 and 2020. Every number comes with a range, the old counts behind it and their sources. It uses only numbers that may be passed on, or that jaksy9 decided to use ([rights](DATA_LICENCES.md)), so anyone can check and rebuild it.

```
pip install -r requirements.txt
python -m hidden_census people Florence 1600      # add --json for programs
python -m hidden_census hide Italy 1595           # hide a count, work it out from the others
```

On 72 hidden counts of 24 countries it puts 9.2 % of the people into the wrong region, HYDE 14.3 %. It is closer than HYDE in 65 of them. After 1800 it is 4.4 against 10.0 % on 83 hidden counts of 25 countries, closer in 79 ([all countries, and what is weak](open_map/README.md#the-years-after-1800-since-1-january-2027)).

You can ask for any year from 1000 to 2020. Between two years of the map the numbers follow steady growth and a short list of great disasters, such as the Black Death ([how we tested this](research/simulation/README.md)).

**Do you work with HYDE's grid?** The open map also comes [in HYDE's own file format](research/hyde_format/README.md), with our numbers in Europe, Japan, Korea and Mongolia and HYDE's everywhere else. These files end in 1800.

### Look at it
The viewer is one file that opens in your browser, without internet and without installing anything: a slider from 1000 to 1800, our map, HYDE and the difference, and a view of where our number is only a rough guess. A click on a region shows its number, its range, the old counts and their sources. China stays empty, because the borders of its old prefectures may not be passed on. The file will lie in the [releases](https://github.com/jaksy9/hidden-census/releases) as soon as jaksy9 publishes it, or make it yourself in half a minute:

```
python tools/build_viewer.py viewer.html
```

### Let your AI ask it
Connect the map to Claude or another AI, and ask in your own words. It answers with the range, the old counts and their sources:

```
uv tool install git+https://github.com/jaksy9/hidden-census        # or: pip install git+https://...
claude mcp add --scope user hidden-census -- hidden-census mcp     # for Claude Code
```

Other programs, and questions to try: [docs/use-with-ai.md](docs/use-with-ai.md). Agents that work in this repository read [AGENTS.md](AGENTS.md).

## Why
Climate models, historians and ecologists use maps of how many people lived where in the past. We found no common test that shows how good these maps are. This is one.

First target: **Europe and East Asia by region, 1000 to 1800.** Since 1 January 2027 the open map goes on to 2020.

## Results so far
How many people does a guess put into the wrong region of a country? Lower is better.

| Country | Hidden years | Simple rule | HYDE 3.5 |
|---|---|---:|---:|
| England | 1290, 1377, 1600, 1761 | 5.3 % | 11.3 % |
| China | 1580, 1770 | 6.4 % | 20.0 % |
| Japan | 1750 to 1840, six years | 1.1 % | 7.1 % |
| Netherlands | 1650, 1750 | 6.7 % | 11.3 % |
| Brabant | 1464 to 1496, four years | 2.9 % | 4.4 % |
| Hainaut | 1458, 1531 | 4.8 % | 20.5 % |
| Holland | 1514, 1632 | 5.7 % | 27.7 % |
| Spain | 1752, 1787 | 2.5 % | 5.7 % |
| Sweden | 1772 to 1830, four years | 2.3 % | 7.1 % |
| Italy, after 1800 | 1821, 1841 | 1.4 % | 11.5 % |
| France, after 1800 | 1821, 1831 | 0.5 % | 0.4 % |

- The **simple rule** is steady growth between two known counts, plus a list of known disasters. It sees the counts of other years of the same country.
- **HYDE** is a widely used world map of past population, also behind climate models. It was not made from these counts, so the table is no contest. It shows how much old counts are worth.
- **France is the interesting row.** There HYDE is as good as the counts, and its French shares do move from decade to decade after 1800. In China, where the shares stand still until 1950, HYDE is far off.
- In 78 of 113 countries, HYDE keeps every province at the same share of its country from 1000 to 1900: [baselines/hyde35_province_shares.csv](baselines/hyde35_province_shares.csv). The reason is very likely missing data: its makers calculate numbers before the first source back with growth rates ([note](research/notes/why_hyde_stands_still.md)).
- For Ireland (not in the table) and Sweden, HYDE also differs from good modern counts, by about 12 % and 5 %. So part of its error there has other reasons, such as borders.
- **Brabant shows what a disaster does.** Its districts are missed by 6 to 13 % in the calm years 1464 to 1480, and by 53 % in 1496, after civil war and plague. Between 1480 and 1496 some districts lost most of their households. No disaster is listed for Brabant, because we had seen the numbers first.
- **HYDE misses Holland's towns.** In 1632 the district around Amsterdam holds 20 % of the houses, and 4 % of the people on HYDE's map of 1600. In 1477, 39,500 households were counted in Holland; HYDE's map of 1400 has 18,500 people in the same area, that of 1500 has 148,000. Details: [research/notes/low_countries.md](research/notes/low_countries.md).
- Brabant, Hainaut and Holland are counted in households or houses, and HYDE is summed over their old borders. Hainaut's 13 regions are only 350 km² on average, which is hard for any world map.
- For Spain, HYDE was summed over today's regions, which are close to the old kingdoms but not the same. For Italy it was summed over the provinces of 1911, as in the table of counts.

All scores: [results/README.md](results/README.md).

## A first map of our own
**[The Low Countries around 1470](research/map_1470/README.md)**, 9,956 places, each with a number and an 80 % range. HYDE has nearly the same total (3.2 against 3.1 million) but 17 % of the people in the wrong territory. We hid 16 whole territories to see if gaps can be filled from their neighbours: the total is then off by a factor of 1.26 on average, against 1.46 for HYDE.

**How few counts are enough?** One district total per 50 x 50 km halves HYDE's error. Totals of districts are worth far more than single villages: 25 of them do the work of about 250.

**Europe and East Asia from 1000 to 1800, the full map.** [This one](research/atlas/README.md) also uses tables that we may not pass on, so parts of it cannot be shared. The [open map](open_map/README.md) places 1 to 4 % of the people in other regions than this one. 1,282 regions, every century, each number with a range. On 51 hidden counts of 22 countries it is closer than HYDE in 46. On average it puts 10.0 % of the people into the wrong region, HYDE 15.0 %. Copying the closest other count gives 10.1 %, so the gain comes from the counts themselves and not from our rule. Germany before 1816 is built from 21 series of single territories, so the Thirty Years' War is in the data.

**England around 1086, 1290 and 1377.** [Maps on squares of 10 km, and a test across the Black Death](research/england/README.md). HYDE's totals are close, but 16 to 25 % of the people are in the wrong county, and Norfolk in 1290 has less than a quarter of its people. Hidden counties can be estimated with 7 to 12 % in the wrong place, HYDE has 16 to 21 %. Inside two counties, checked village by village for 1377, HYDE is worse than spreading the people evenly.

**China by prefecture.** The old Chinese handbooks give a count for about 280 prefectures in 1080, 1102 and 1820, for the north in 1207 and for most of China in 1290. We read them out and checked them: [research/china](research/china/README.md). HYDE has 30 % of the people in the wrong prefecture around 1100 and 24 % around 1820. Knowing the total of every prefecture halves its error on blocks of 56 km.

**Maps of China around 1102, 1393 and 1820.** Every prefecture has a number and a range: [tables and method](research/china/README.md#maps-around-1102-1393-and-1820). 95, 72 and 353 million people. HYDE puts 30, 40 and 22 % of them in the wrong prefecture, and it misses the collapse of Sichuan between 1102 and 1393.

**Can we bridge years without a count?** Roughly. We hid the counts of 1207, 1290 and 1393 and estimated them from the years around them: 16 to 32 % of the households land in the wrong place, against 36 to 46 % for HYDE. The household groups of 1,367 Ming counties do better (9 to 10 %), so they carry our map of China [around 1393](research/china/README.md#the-county-values-of-1461-are-the-better-way).

![Our map, HYDE, and how sure ours is](research/map_1470/map_1470.png)

## Run it
Needs Python 3.11 or newer.

```
pip install -r requirements.txt
python -m hidden_census fetch     # downloads the tables that may not be passed on
python -m hidden_census check     # does every table add up to its printed total?
python -m hidden_census score     # scores the baselines
```

## Test your own method
Write a function that takes a task and returns people per unit:

```python
# my_method.py
def nearest_year(task):
    year = min(task.known.columns, key=lambda y: abs(y - task.hidden))
    return task.known[year]
```

```
python -m hidden_census score my_method.py:nearest_year
```

`task` holds `country`, `hidden` (the year), `known` (units x years), `units` (region, latitude, longitude, area), `disasters` and `total`. To give an 80 % range, return a DataFrame with the columns `people`, `low` and `high`.

## Rules
1. A method may not use the hidden numbers, or tables that contain them.
2. **AI language models cannot be scored on this public data.** They know many of these tables by heart ([test](research/experiments/results/ai_recall_more.csv)). They need sealed countries, whose numbers are not in this repo and not online.
3. Choose your settings on some countries and report the score on others.
4. The disaster list is general historical knowledge with rough sizes. It was written down before the methods were scored on it.

## What is measured
| Name | Meaning |
|---|---|
| typical miss | half of the units are closer than this, in % |
| people in the wrong region | share of the people that would have to move to make the map right, in %; an error in the country's total does not count |
| in range | how often an 80 % range holds the truth |

## Data
| Country | Units | Years | In this repo | Licence |
|---|---:|---|---|---|
| England | 39 counties | 1086 to 1801 | no, `fetch` | none stated |
| China | 17 provinces | 1400, 1580, 1770, 1850 | yes | CC BY 4.0 |
| China 1776-1851 | 18 provinces | 1776, 1820, 1851 | no, `fetch` | none stated |
| Japan | 68 provinces | 1721 to 1846 | yes | CC BY-SA 4.0 |
| Sweden | 21 counties | 1749 to 1860 | yes | CC BY-NC-SA 4.0, **not for commercial use** |
| Ireland | 31 counties | 1821 to 1871 | yes | CC BY 4.0 for the numbers of the Central Statistics Office; for the six northern counties to be confirmed |
| France | 86 departments | 1801 to 1836 | yes | Licence Ouverte 2.0 |
| Spain | 12 regions | 1705, 1752, 1787, 1797 | 1787 and 1797 | none stated for 1705 and 1752 |
| Italy | 69 provinces | 1774 to 1861 | no, by hand | none stated |
| Netherlands | 10 provinces | 1500 to 1849 | no, by hand | personal use only |
| Brabant | 51 districts, households | 1437 to 1526 | yes | CC BY-SA 4.0 |
| Hainaut | 483 places, households | 1444 to 1540 | yes | CC BY-SA 4.0 |
| Holland | 145 areas, hearths and houses | 1494 to 1732 | yes | CC BY-SA 4.0 |

Two more tables are not part of the test: `england_1570_1801_rickman.csv` (England by county from 1570 to 1801 after Rickman, public domain) and `ireland_houses_noncommercial.csv` (houses in Ireland by county from 1706 to 1821, **not for commercial use**).

**Italy and the Netherlands need one step by hand.** Their papers sit on sites that keep programs out. `fetch` says where to download the PDF and where to put it. Without it, the country is skipped.

| Read more | |
|---|---|
| [data/datasets.csv](data/datasets.csv) | the source of each table and how it was checked |
| [docs/sources.md](docs/sources.md) | everything we read for this project, 707 links; as a table in [docs/sources.csv](docs/sources.csv) |
| [DATA_LICENCES.md](DATA_LICENCES.md) | what you may do with the numbers, texts and pictures, and what is left out |
| [docs/number-check.md](docs/number-check.md) | how well AI helpers copy old tables: 827 of 839 numbers right |

**The counts are not the truth.** Before 1800 most of them are estimates by historians. A perfect method would still seem to miss by several percent.

## What is in here
| Folder | Content |
|---|---|
| `open_map/` | the map of 1000 to 2020 that everybody may use, with every count behind it |
| `hidden_census/` | the test, the commands that answer questions about the open map, and the server for AI |
| `data/` | counts, regions, disasters, hidden years |
| `baselines/` | HYDE 3.5 summed over our regions |
| `results/` | scores |
| `tools/` | rebuilds the HYDE files and the Brabant, Hainaut and Holland tables |
| `research/` | notes with sources, and the experiments of 25 to 28 December 2026 |

## Not done yet
- the list of years that were really counted, province by province, for Italy
- more years before 1700, outside England, China and the Low Countries
- China between 1500 and 1800: no counts for the whole empire, and nothing to check an estimate with
- borders of the old Chinese prefectures that we may pass on
- an estimate of how uncertain the counts themselves are
- sealed countries for the final test

## Licence
Code: [MIT](LICENSE). Data, texts and pictures: [DATA_LICENCES.md](DATA_LICENCES.md). **The Swedish table is not for commercial use.**

HYDE: Klein Goldewijk and others, [version 3.5](https://public.yoda.uu.nl/geo/UU01/F45D44.html), CC BY 3.0. Region borders: Natural Earth and others.
