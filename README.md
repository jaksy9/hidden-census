# hidden-census

**An open test for reconstructing past populations.** We hide real historical counts, let methods guess them, and score the guesses.

Status: early version, 26 December 2026. Private for now.

## Why
Climate models, historians and ecologists use maps of how many people lived where in the past. We found no common test that shows how good these maps are. This is one.

First target: **Europe and East Asia, 1000 to 1800, by region.**

## Results so far
How many people does a guess put into the wrong region of a country? Lower is better.

| Country | Hidden years | Simple rule | HYDE 3.5 |
|---|---|---:|---:|
| England | 1290, 1377, 1600, 1761 | 5.3 % | 11.3 % |
| China | 1580, 1770 | 6.4 % | 20.0 % |
| Japan | 1750 to 1840, six years | 1.1 % | 7.1 % |
| Sweden | 1772 to 1830, four years | 2.3 % | 7.1 % |
| France, after 1800 | 1821, 1831 | 0.5 % | 0.4 % |

- The **simple rule** is steady growth between two known counts, plus a list of known disasters. It sees the counts of other years of the same country.
- **HYDE** is a widely used world map of past population, also behind climate models. It was not made from these counts, so the table is no contest. It shows how much old counts are worth.
- **France is the interesting row.** There HYDE is as good as the counts, and its French shares do move from decade to decade after 1800. In China, where the shares stand still until 1950, HYDE is far off.
- In 78 of 113 countries, HYDE keeps every province at the same share of its country from 1000 to 1900: [baselines/hyde35_province_shares.csv](baselines/hyde35_province_shares.csv).
- For Ireland (not in the table) and Sweden, HYDE also differs from good modern counts, by about 12 % and 5 %. So part of its error there has other reasons, such as borders.

All scores: [results/README.md](results/README.md).

## Run it
Needs Python 3.10 or newer.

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
| Ireland | 31 counties | 1821 to 1871 | yes | to be confirmed |
| France | 86 departments | 1801 to 1836 | yes | Licence Ouverte 2.0 |

Sources and how each table was checked: [data/datasets.csv](data/datasets.csv). How well AI helpers copy such tables: [docs/number-check.md](docs/number-check.md).

**The counts are not the truth.** Before 1800 most of them are estimates by historians. A perfect method would still seem to miss by several percent.

## What is in here
| Folder | Content |
|---|---|
| `hidden_census/` | the test |
| `data/` | counts, regions, disasters, hidden years |
| `baselines/` | HYDE 3.5 summed over our regions |
| `results/` | scores |
| `tools/` | rebuilds the HYDE files |
| `research/` | notes with sources, and the experiments of 25 and 26 December 2026 |

## Not done yet
- Italy 1774 to 1841 and Spain 1705 to 1797 are collected, but not checked against the printed tables
- years before 1700 outside England and China
- an estimate of how uncertain the counts themselves are
- sealed countries for the final test
- a licence for the code

HYDE: Klein Goldewijk and others, [version 3.5](https://public.yoda.uu.nl/geo/UU01/F45D44.html), CC BY 3.0. Region borders: Natural Earth and others.
