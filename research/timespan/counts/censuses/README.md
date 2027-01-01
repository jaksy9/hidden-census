# The counts after 1800, part 3: Great Britain and Portugal from their own censuses

Step 2 of the [plan](../../../../docs/plan-timespan.md). [Part 1](../README.md) holds the lands that HANZE leaves out, [part 2](../hanze/README.md) most of Europe from HANZE 2, [part 4](../before_1870/README.md) Europe before 1870. This part holds the 111 regions of England, Wales, Scotland and Portugal in all five years. In England our regions are the old counties, in Portugal the districts, and the units of HANZE cut both.

**These numbers are on the map since 1 January 2027** ([step 3](../../../../open_map/README.md#the-years-after-1800-since-1-january-2027)). This page is from before it, and its comparisons are with the map as it was then.

Made on 31 December 2026 with an AI model, Claude. No historian has checked it.

## What is here

| Land | Regions | Near 1850 | 1900 | 1950 | 2000 and 2020 |
|---|---|---|---|---|---|
| England | 39 old counties | 1851, printed | 1901, printed | 1951, by district | mid-2001 and mid-2020, by council |
| Wales | 22 councils of today | 1851, by 13 old counties | 1901, the same | 1951, by district | mid-2001 and mid-2020, by council |
| Scotland | 32 councils of today | 1851, by 17 groups of counties | 1901, the same | 1951, the same | mid-2001 and mid-2020, by council |
| Portugal | 18 districts | 1864, printed | 1900, printed | HANZE, divided | HANZE, divided |

| File | Content |
|---|---|
| `printed/` | the tables as they stand in the books, with their totals |
| `districts_1951.csv` | the 1,470 districts of England and Wales in 1951, in which old county and which council of today they lie, and how we know |
| `councils.csv` | the councils of today, those of England divided between the old counties |
| `counts.csv`, `places.csv` | the numbers by region, in the form of `open_map/`, also for Ireland, Greece and Sweden from part 2. `part` is the part of a region's people that a unit holds |
| [`make.py`](make.py) | works out `counts.csv` and `places.csv`, and stops if a census does not add up to its printed total |
| [`british_districts.py`](british_districts.py) | makes the two tables of districts and councils. It needs files of the private data set |
| [`../hanze/portugal.py`](../hanze/portugal.py) | divides HANZE's Portuguese units |

Every census adds up to its printed total to the last person: England and Wales 17,927,609 (1851), 32,527,843 (1901) and 43,757,888 (1951), Scotland 2,888,742, 4,472,103 and 5,095,969, the mainland of Portugal 3,829,618 (1864) and 5,016,267 (1900).

## Where the numbers come from

- **England and Wales 1851 and 1901:** [Census of 1901, Summary Tables](https://archive.org/details/cu31924030462117), table IV, which gives the old ("ancient") counties for every census since 1801.
- **England and Wales 1951:** the county reports, digitised by the Office for National Statistics, the University of Salford and [Nomis](https://www.nomisweb.co.uk/sources/census_1951).
- **Scotland 1851 and 1901:** [Census of 1901, volume 1](https://archive.org/details/op1254516-1001), table XIX. **1951:** the first result of the census, from a [written answer in Parliament](https://api.parliament.uk/historic-hansard/written-answers/1951/may/30/scotland-population-statistics). A [later table](https://api.parliament.uk/historic-hansard/written-answers/1965/mar/24/population), corrected for where people usually live, has 446 people more in the whole country.
- **2001 and 2020:** the official estimates by council for the middle of the year, from [Nomis](https://www.nomisweb.co.uk/datasets/pestsyoala).
- **Portugal 1864 and 1900:** [Census of 1911](https://archive.org/details/estatisticademog00port), table 10. It also has 1854, but says that no number before 1864 deserves trust, so 1864 is the first we use. **1950, 2000 and 2020:** [HANZE 2](https://doi.org/10.5281/zenodo.7885990).

Source: Office for National Statistics, licensed under the Open Government Licence v3.0. Contains OS data © Crown copyright and database right 2024. Contains Parliamentary information licensed under the Open Parliament Licence v3.0. All licences stand in [sources.csv](../sources.csv).

## How the old counties of England were put together again

Since 1974 the councils have other borders, and since 1889 London and many towns have been cut out of their counties. The [Index of Place Names](https://www.arcgis.com/home/item.html?id=208d9884575647c29f0dd5a1184e711a) of the statistics office says for every place in which old county it lay, in which district of 1961 and in which council it lies today. Its old counties have no islands inside another county, and neither has our map.

- **1951:** 1,083 of 1,470 districts and 32.5 million of 43.8 million people lie in a district whose places are all in one old county. The rest we divide by the names of the wards and parishes (8.1 million). A few wards that the list places wrongly or not at all are placed by hand (0.1 million, `BY_HAND` in the script, with the reasons).
- **What the names do not settle** goes to the county of the town itself: 3.1 million people, above all wards with names such as "Central". The column `doubt` says how many of them would live elsewhere if they were spread like the places of their district: 428,000, or 1.0 %. That is an estimate and not an upper limit: the ward St. Paul's in Deptford (4,751 people), for example, goes to Surrey by its name, but may lie in Kent. By county it is highest in Gloucestershire (7.4 %, the wards of Bristol), Brecknock (5.5 %), Monmouthshire (4.3 %), Cardigan (3.6 %), Norfolk (3.2 %, Great Yarmouth) and Cheshire (3.1 %, Stockport).
- **2001 and 2020:** each of the 33,755 small areas of the statistics office belongs to the old county in whose borders its centre lies. For 2001 we use the shares of 2011. This map made use of data provided by the [Historic County Borders Project](https://county-borders.co.uk).
- **Dudley** was an island of Worcestershire inside Staffordshire, and the books of 1851 and 1901 print it there. On our map it lies in Staffordshire. So the unit Worcestershire also holds 5.9 % (1851) and 3.8 % (1901) of the people of our Staffordshire.
- **Smaller islands are not corrected.** The [census of 1861](https://archive.org/details/b24751261_0001) marks more pieces of Worcestershire inside other counties. The index of places, and mostly our map too, has them in the county around them: Shipston-on-Stour, Tredington, Tidmington and Alderminster in Warwickshire (3,527 people in 1851), Blockley, Evenlode, Cutsdean and Daylesford in Gloucestershire (3,157), and Edvin Loach in Herefordshire (69). Together they are 2.4 % of the people of Worcestershire in 1851. Pieces of Derbyshire around Measham lie in our Leicestershire, and we have not measured them.

## Read with care

- **Wales in 1851 and 1901:** the councils of today cut the old counties. `part` says which part of a council lay in which county, by the people of 1951. That is rough where mines and works grew in between, such as around Merthyr Tydfil and Caerphilly.
- **Scotland until 1951:** 17 groups of whole counties for 32 regions, joined as in the counts of 1755 and 1801 in `open_map/`. Glasgow is one number with Lanarkshire, Edinburgh with Midlothian, Dundee with Angus, and Aberdeen with four counties. The four cities have a number of their own in 1951 in `printed/scotland_1951.csv`, but with older borders than our regions. The parts of Stirling, Highland and North Ayrshire are the round ones of `open_map/places.csv`.
- **2001 and 2020 are estimates of the office,** carried on from the censuses of 2001 and 2011 to 2021, so they are marked `estimate`.
- **Portugal in 1950 is marked `estimate`:** HANZE divided the 18 districts of the census into its 28 units as in 1960, and we divide them back, by the municipalities and HYDE's pattern of people. Tested on 1900, where we know the districts, this misses by -0.5 % in the middle, by -7.1 % in Beja and by +7.3 % in Porto. In 2000 and 2020 the units themselves are official numbers, and only the division is rough. How rough, the test on 1900 cannot say.
- **Setúbal** was a part of the district of Lisboa [until 1926](https://en.wikipedia.org/wiki/Setúbal_District). In 1864 and 1900 both have one number together.
- Madeira and the Azores are not on our map.

## What it changed in part 2

HANZE's numbers for Scotland and Wales are out, for all years. Until 1960 it had divided old counties by land, and around 1900 it missed Powys by up to 22 % and the Scottish Borders by 12 % ([comparison](../hanze/README.md#how-good-is-it)). They stay in `../hanze/replaced.csv`.

## Our map of 1800 beside these counts

From 1800 to 1851 the factor is 2.0 in England and Wales together, 1.9 in Scotland, and 1.4 in Portugal until 1864. No county has fewer people than on our map. At least 2.5 times as many have Lanark (3.9), Monmouthshire (3.3), Glamorgan (3.2), Lancashire (3.0) and Staffordshire (2.6): coal, iron and cotton, so this may well be true. Inside Lanark the map is wrong: it gives Glasgow 24,000 people in 1800. All are in [odd_1800.csv](../hanze/odd_1800.csv).

## Repeat it

```
python research/timespan/counts/censuses/british_districts.py TABLES
python research/timespan/counts/hanze/portugal.py NUTS3_database_population_land_use.xlsx EU-27_2010.xlsx MUNICIPALITIES HYDE_3.2.1
python research/timespan/counts/censuses/make.py
```

All files lie in the private data set too.

Made with: code `0476e6e20d513ad30670b87155ab537e838132d6`, private data set `70d1f5b4e12f7619b0f296c4b92f9182411a75b3`.
