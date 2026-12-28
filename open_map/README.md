# The open map

How many people lived in 1,282 regions of Europe and East Asia, every hundred years from 1000 to 1800. **Every number has a range, the old counts behind it, and their sources.** It uses only counts that may be passed on, so you can check and rebuild all of it from the files in this folder.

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
python -m hidden_census time Tuscany                # every century, or --years 1340 1351 1377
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

## Check it

```
python -m hidden_census rebuild            # works out all 11,538 numbers again from the counts (--save writes them, after you added a count)
python -m hidden_census hide Italy 1595    # takes a count away, works it out from the others, scores it
```

We hid 48 counts of 23 countries like this ([tests.csv](tests.csv)). **On average the open map puts 9.6 % of the people into the wrong region, HYDE 14.3 %.** It is closer than HYDE in 44 of 48. HYDE is as good or better for France in 1700, the Netherlands in 1795, Korea in 1432 and Poland in 1662. Copying the closest other count gives 10.2 %, so most of the gain comes from the counts and not from our rule. The rule was fixed before the old books of this version were read, but it was shaped on similar counts, so this is not a blind test. You can repeat all tests except the seven of China.

## Files

| File | Content |
|---|---|
| `estimates.csv` | **the map**: people by region and century, low, high, HYDE's number, evidence, distance to the closest count |
| `regions.csv` | the regions: name, country, larger region, centre, inhabited land |
| `countries.csv` | the country totals that are divided among the regions |
| `counts.csv` | the 4,121 old numbers that the map uses, with what was counted and the source (and 17 rests of country totals) |
| `places.csv` | which regions of today lie in which old unit |
| `disasters.csv` | 50 rows: the great disasters of Europe from 1315 to 1741, with the share of people lost, low, high and source |
| `sources.csv` | 54 sources with links and licences |
| `tests.csv` | the hidden counts and how far each method was off |
| `printed_counts.csv` | 468 numbers read from old books for this version, as printed, among them the tax households of the Kingdom of Hungary by county in 1494 and 1495 |
| `hyde.csv`, `china_shares.csv`, `range.json`, `cells.csv.gz`, `towns.csv` | what the code needs: HYDE by region, the shares of China's prefectures, the width of the ranges, a map of cells, towns to find a region by name |
| `datapackage.json` | describes every column for programs ([Data Package](https://datapackage.org)) |

## What `evidence` means

| Value | Meaning |
|---|---|
| count within 60 years | a count of this region is close |
| between counts | there are counts before and after |
| before the first count | the number carries a later pattern back. **A rough guess** |
| no old count | only HYDE's pattern and the country total. **A rough guess** |

87 % of the people in 1000 live in regions of the third kind. In 1800, 95 % live in regions of the first.

## How it differs from the full map

The [full map](../research/atlas/README.md) also uses tables that we may not pass on. In the open map these are replaced by old books: England 1086 and 1377, the Netherlands 1795, Sweden from 1751, Denmark 1801, Ireland 1712 to 1790, Italy, Austria and Switzerland around 1800, Hungary 1494 and 1495.

- The two maps place 1 to 4 % of the people in different regions, depending on the century.
- 98 % of the open numbers lie inside the range of the full map. The ranges are about as wide.
- The largest differences are in Denmark, the Netherlands, Hungary, Italy, Romania, England and Sweden, up to 10 to 14 % of the people of the country.

## What is weak

- **Italy has only three counts:** the south in 1561 and 1595, and all of it around 1800. The plagues of 1630 and 1656 come from the list of disasters, not from counts.
- **Austria and Switzerland** have no real count before 1800. For Austria, only Lower Austria has older numbers, estimates by historians.
- **Hungary in 1495** lacks the south and the lands of the Saxons and Székelys. They kept their tax and are not in the accounts.
- **The ranges are too narrow** for Russia, Hungary, China and Poland. There they held only 58 to 65 % of the hidden numbers instead of 80 %.
- **Between two centuries** the numbers follow steady growth and the [great disasters](disasters.csv). The losses are rough numbers from books, one for a whole area. Where they do not fit the people at the two ends of the century, the map takes a smaller or larger loss; `people` shows both numbers. Smaller plagues, wars and famines are missing, and all of those in East Asia. This brings totals closer to published ones (north and centre of Italy by decade 6.7 % off instead of 8.6 %, Germany 4.1 % instead of 5.4 %), but it does not change where people lived for the better or the worse. [How we tested it](../research/simulation/README.md)
- **Counts are not the truth.** Hearths, taxpayers and communicants stand for people, and we take the same number of people per hearth everywhere in a country.
- Old units were placed on today's regions by hand, with rough shares where borders cut through.
- **China:** the borders of the old prefectures may not be passed on. So there are no coordinates and no cells for China, and `china_shares.csv` gives the result of the counts instead of the overlaps.

More about the method: [research/atlas](../research/atlas/README.md).

## Licence

Data: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), because parts come from Wikipedia and from the lists of the Low Countries. Name "hidden-census, open map" and HYDE (Klein Goldewijk and others). Code: MIT. Borders: Natural Earth, and the Historic County Borders Project for England. Towns: GeoNames, CC BY 4.0. Each source has its own line in `sources.csv`.
