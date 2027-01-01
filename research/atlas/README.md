# Europe and East Asia from 1000 to 1800

A first complete map: 1,282 regions, every century from 1000 to 1800, each number with a range.

**To use the numbers, take the [open map](../../open_map/README.md).** It rests only on counts that may be passed on, covers all countries and can be rebuilt by anyone. This page describes the full map, which also uses tables that we may not share.

![Maps for five centuries](atlas_maps.png)

The pictures on this page are of 28 December 2026, so the repairs of 1 January 2027 ([Russia](../../open_map/README.md#russia-galicia-and-east-prussia-divided-by-their-districts-since-1-january-2027), [Slovenia to Sweden](../../open_map/README.md#slovenia-croatia-transylvania-silesia-scotland-and-sweden-divided-by-their-own-old-districts-since-1-january-2027)) are not in them.

| | 1000 | 1100 | 1200 | 1300 | 1400 | 1500 | 1600 | 1700 | 1800 |
|---|---|---|---|---|---|---|---|---|---|
| Europe, million | 36 | 44 | 57 | 81 | 61 | 75 | 99 | 114 | 185 |
| East Asia, million | 71 | 111 | 128 | 98 | 95 | 125 | 177 | 194 | 362 |

## Is it better than HYDE?

![Our rule and HYDE on hidden counts](atlas_tests.png)

We hid 51 old counts of 22 countries, one after the other, and worked them out from the other counts. The settings were chosen on the other countries only. Our rule was closer to the hidden count than HYDE in 47 of 51. Averaged over the countries, it puts 9.7 % of the people into the wrong region, HYDE 15.2 %. HYDE is as good as we are, or better, for France and Austria in 1700, Korea in 1432 and Romania in 1772. (Worked out again on 1 January 2027. The pictures are older.) Before the second repair of that day it was 10.0 % and 45 of 51. **Nearly all of this gain is not from the repair.** The setting for a country is the one that does best on all others, and with the new numbers another setting wins for two countries without any new count: the Netherlands go from 15.2 to 7.2 % in 1500 and from 6.6 to 9.0 % in 1650, Austria from 4.4 to 3.3 % in 1527 and from 5.5 to 1.4 % in 1700. With the old values for these two it would still be 10.0 %.

![Our rule, the closest count copied, and HYDE, by country](test_by_country.png)

**Most of the gain comes from the old counts, not from our rule.** Copying the closest other count of the country, with no rule at all, gives 10.2 %. A straight line between the two nearest counts gives 10.0 %. Drawing the countries again 20,000 times, HYDE is 3.7 to 7.3 points worse than our rule in 95 % of the draws. For the copied count the range is from no difference to 1.0 points worse, and for the straight line from 0.2 points better to 0.8 points worse, so **we cannot show that our rule beats a plain copy**. With 40 hidden counts it still looked a little better (0.1 to 1.0 points). It may help where the closest count is 150 years away or more: 9.4 % against 11.0 % for the copy (14 counts). Below that they are the same: 9.1 and 9.3 % (36 counts).

**This was not a blind test.** The settings were chosen on other countries, but we shaped the rule while looking at the first 40 of these counts. The other 11 came after the rule was fixed. There our rule is closer than HYDE in 10 of 11, not in Romania in 1772 (8.2 against 14.0 % on average), and a plain copy of the closest count does as well (8.0 %).

You can work out the errors of 32 of the 51 counts yourself: `python research/atlas/recompute.py` needs only pandas and [atlas_test_regions.csv](atlas_test_regions.csv).

HYDE and our map disagree on where 20 to 32 % of all people lived, depending on the century.

## How it works

1. **Country totals.** Published estimates (McEvedy and Jones, Maddison, HYDE). Where there are counts, the counts.
2. **Regions.** About 5,000 old numbers from 25 countries, and 21 series of single German territories. Every region has a long-run place in its country. A war or an epidemic moves it away, and it comes back slowly, over about 400 years. On the hidden counts of the first round this rule was a little better than a straight line between two counts (10.7 % against 11.4 % in the wrong region). How long the memory is, the counts do not say clearly: 400 and 800 years do equally well. HYDE's pattern is the background where nothing is known.
3. **Ranges.** The misses on the hidden counts set the width. For a typical region the range goes from half to double. With the countries left out, ranges of 80 % held the hidden number in 81 % of the cases when every country counts the same (China 60 %, Russia 46 %), and in 70 % of all 2,453 hidden regions. So **the ranges are too narrow for China, Russia, Romania, Hungary and Poland**. China already has its own, wider ranges, because its regions rose and fell much more.
4. **Inside a region** people are spread mostly evenly. In England this was better than HYDE's pattern.

## Germany

![Germany in 1618, 1650, 1700 and 1800](germany_1618_1800.png)

Germany had no count of the whole country before 1816, but many of its territories made tax lists, church lists and counts of their own. We collected 21 such series, from Holstein to Württemberg ([germany_territories.csv](germany_territories.csv)). Each one says how full a territory was compared with 1800. A region takes the level of the territories in it.

- **The Thirty Years' War is now in the data.** The territories together fall from 10.8 to 7.9 million. Württemberg had only 37 % of its people of 1622 left in 1652. Schleswig and Holstein lost about a tenth. A national estimate by Pfister and Fertig (2010), cut to the same borders, falls from 11.6 to 6.8 million.
- **HYDE has too many people in Germany.** For 1800 it has 22.8 million. The state counts of 1816 add up to 17.6 million, without a few small states. HYDE and Maddison seem to use the borders of 1871, which were much larger. Our first version had the same mistake, and it is corrected now: 16.7 million in 1800.
- **HYDE has twice the people of 1816 in Westphalia** and 1.7 times those in Saxony.
- **How much the old lists change:** with the count of 1816 alone, 4 to 13 % of the people would sit in another region than the territories say. For HYDE it is 6 to 19 %. In 1655 HYDE is closer than the count of 1816 alone.
- **What is weak here:** the series cover a part of each region, and we take the rest to have moved the same way. Thuringia has no series. Mecklenburg has none for the years of the war. The list after the war is of 1669 for Hesse, so its loss looks too small. Lower Saxony and the Rhine have no list from before the war, so we used the small losses that Franz (1979) gives for the north-west. The estimate of 200,000 people in Brandenburg in 1320 is left out, because it would mean that the Black Death brought growth. These estimates start from the count of 1816, so they are not a fair test against HYDE and are not among the hidden counts.

## Hungary, the Czech lands, Wales, Finland and Norway

These had no old count by region, or a single rough one. Now they have:

| Country | Count | Source |
|---|---|---|
| Kingdom of Hungary (today Hungary, Slovakia, Transylvania and the Banat, parts of Serbia, Croatia and Ukraine) | 1495 by county | Kubinyi 1996, from the tax accounts of the king's treasurer |
| the same, without Transylvania and most of Croatia | 1805 by county | Schwartner 1811 |
| Slovenia, Croatia, northern Serbia, Transylvania and the Banat | 1785 to 1817 by old land, set to 1805 (those of 1816 and 1817 unchanged), moved to 1800 by 0.6 % a year and divided by their districts of 1857 ([habsburg_1805.py](habsburg_1805.py)) | Hassel 1823, Thirring 1938, Schwartner 1811; the numbers and pages: [habsburg_printed.csv](habsburg_printed.csv) |
| Bohemia | 1702 by district (salt census, people over ten years old); 1820 by district | Czech Wikipedia after Maur and Píšová 1994; Ponfikl 1822 |
| Moravia | 1775 by district | Schwoy 1793 and 1794 |
| Wales | 1801 by county, and all of Wales in 1292, 1536, 1620 and 1770 | census report of 1861, Demography of Wales |
| Finland | 1754 and 1769 by province (4); 1800 by province (6) and by old landscape (8); 1850 by province; the south-east that was Russian in 1755 and 1802 | Canzler 1776, Rühs 1809 and 1807, Statistical Yearbook 1972, Swedish Wikipedia |
| Norway | 1665 and 1769 by county | Aschehoug 1890 |

The tables of Hungary 1495, Norway 1665 and 1769, Wales 1801 and Bohemia 1820 add up to their printed totals exactly. The table of 1805 fits once the Croatian counties are added that it leaves out. The six districts of Moravia miss the printed total by 264 people. The old counties of Hungary and the districts of the Czech lands were placed by the towns that lay in them.

- **Hungary turned around.** In 1495 the hills of the south-west were full: Baranya and Tolna had about twice the people that HYDE gives them. After the Turkish wars the south never got this place back. HYDE does not show it.
- **Slovakia held about 15 % of the people of the Czech lands and Slovakia in 1500, and 30 % in 1800.**
- **Finland:** in 1800 HYDE puts almost twice as many people into the region of Helsinki as the counts, half as many into the region of Turku, and a third as many into Southern Savonia. The Åland islands have a fifth of their people in HYDE.
- **The Finnish numbers.** The column of 1769 adds up to its printed total exactly, the one of 1754 is 100 people short. The Swedish half of the same table differs from the Swedish series we had by 1 to 2 %. For 1800 Rühs prints people per square mile. Multiplied by the area they give 838,000, his total is 837,000. His numbers by landscape are rounded to ten thousands. The two lists of 1800 do not fit each other exactly, so the map takes a middle way: it is within 6 % of the provinces and of the landscapes.
- **Finland as a hidden count:** 1754 (four provinces and the Russian part), with 1769 hidden too, 6.3 % in the wrong place against 20.9 % for HYDE. 1800, from 1850 alone, 7.2 against 15.2 %.
- **Hidden counts:** 1702 in Bohemia, 4.6 % in the wrong region against 5.8 % for HYDE. Norway 1665: 10.4 against 12.2 %. Hungary 1495: 14.9 against 16.4 %. The gain is small here, because we have only one later count to work from.

## Russia, Ukraine, the Baltic lands, Galicia and Romania

| Lands | Count | Source |
|---|---|---|
| European Russia, Belarus, Lithuania, Ukraine, Latvia, Estonia | 1795 by governorate (47, and the Don), divided by their districts of 1858 | Zyablovsky 1807, book of the count of 1858 (printed 1863) |
| the same, in eleven large areas | 1678, 1719, 1782, 1795 | Bruk and Kabuzan |
| Galicia and Bukovina (today western Ukraine, south-east Poland, a corner of Romania) | 1837 by district, brought back to 1798 with the three districts known for that year | Becher 1841, Demian 1804 |
| East Prussia | about 1816 by district, at the size of 1795 | Hassel 1819 and 1805 |
| Bessarabia | 1817, one number | English Wikipedia |
| Moldavia and Wallachia | families in 1838 (13 districts) and 1844 (18 districts) | Neigebaur 1854 |

The tables of Becher and Moldavia add up to their printed totals exactly. In the table of Wallachia two districts are misprinted by a thousand families. The columns show the right numbers, and with them the country sum fits. The sum of its towns is 6 families short of the printed 44,535.

- **Since 1 January 2027 every old province is divided by its own districts.** HYDE only helps where a border of today cuts a district ([russia_1795.py](russia_1795.py), [what was wrong and what moved](../../open_map/README.md#russia-galicia-and-east-prussia-divided-by-their-districts-since-1-january-2027)). Each large area of Bruk and Kabuzan keeps their number of 1795, and the governorates only divide it.
- **Hassel's list of 1805, which we used before, does not fit.** Compared with Bruk and Kabuzan it has too many people on the Black Sea and too few in Ukraine left of the Dnieper and in the southern Urals. Zyablovsky's list fits every large area within 11 %, only the southern Urals have 33 % more in Bruk and Kabuzan.
- **HYDE has the people of Ukraine too far in the south-east.** In 1800 it has 2.3 million in the regions of Donetsk, Luhansk, Zaporizhzhya, Dnipro and Kherson, our map 0.8 million. West of the Dnieper with Galicia (Kiev and Cherkasy to Lviv and Chernivtsi) it has 3.3 million, our map 5.4 million.
- **Latvia** had about 990,000 people in 1800, HYDE has 440,000. **Moldova** had about 340,000, HYDE has 700,000.
- **The plain on the lower Danube** (Ialomița, Călărași, Brăila) was almost empty: 100,000 people, against 260,000 in HYDE.
- **The total was too low.** Russia and its neighbours had about 40 million people in 1800, not 34 million. The counts add up to 38.1 million around 1795. HYDE has 33 million. The total of 1700 went up from 16.6 to 19.1 million for the same reason.
- **Hidden counts:** with the list of governorates hidden, our map puts 13 % of the people into the wrong governorate or district, HYDE 27 %. For Wallachia and Moldavia the numbers are 13.0 and 13.7 %. There we knew nothing before, so both are HYDE's pattern. For Moldavia in 1772, HYDE is closer than we are since the repair (13.0 and 14.4 %).

## Spain, Italy, Ireland, Sweden, Portugal, Belgium and Moldavia

These had gaps of 100 to 250 years. The counts below fill some of them.

| Lands | Count | Source |
|---|---|---|
| Spain | 1591 to 1594 by province, taxed households (Castile); 1609 Aragon and Valencia; 1787 by province | González 1829, pages 387 to 389 |
| Aragon | 1495 by district, hearths | Spanish Wikipedia, Fogaje de 1495 |
| Kingdom of Naples | 1561 by province, hearths | Mazzella 1601, page 324; he gives no year, 1561 is from Beloch 1888, pages 9, 12 and 13. The places come from his lists of towns, see the [open map](../../open_map/README.md#the-old-provinces-of-naples-repaired-on-29-december-2026) |
| Italy by state | 1550 to 1750, estimates | Felloni, after Beloch (numbers not in this repo) |
| Ireland | houses by county, 1706, 1725, 1753 and 1791 | Dickson, Ó Gráda and Daultrey 1982 |
| Sweden by county | 1571, 1620 and 1699, estimates | Palm (numbers not in this repo) |
| Portugal | 1527 and about 1700 by province, hearths | História da População Portuguesa 2008, page 177 |
| Belgium and Luxembourg | about 1802 by department, and our own map of 1470 | Peuchet 1805; [map of 1470](../map_1470/README.md) |
| Moldavia | 1772 and 1773 by district, households | Romanian Wikipedia |
| The south of old Hungary (four counties, the Banat, the Bačka) | 1720 | Acsády 1896, quoted by Kovács; raised to 4.3 million people in all, after Wellmann |

The table of Castile adds up to its printed total exactly. The one of Spain in 1787 is 100 people off, Naples 110 hearths, Moldavia 196 households. The Irish houses add up to the published totals.

- **The new counts as a test.** We hid them too. In the wrong region, our rule against HYDE: Spain 1594 7.5 against 20.7 %, Ireland 1753 3.9 against 15.9 %, Sweden 1699 4.9 against 13.3 %, Portugal 1700 8.9 against 13.7 %, Naples 1561 7.9 against 15.6 %, Belgium 1470 10.2 against 12.5 %, Moldavia 1772 14.4 against 13.0 % (12.2 before the repair of 1 January 2027).
- **They also help older years.** With the count of 1594, the miss for Spain in 1510 falls from 20 to 11 % (HYDE 23 %).
- **The empty south of Hungary now shows.** After the Turkish wars Fejér, Tolna, Békés and Csongrád had about 90,000 people around 1700. The old version of the map said 263,000. The Romanian Banat goes down from 214,000 to 48,000.
- **Parma and Piacenza** had about 440,000 people around 1700. HYDE has 166,000.
- **Looked at and not used:** the household lists of Castile in 1646 (published by the Spanish statistics office): Guadalajara is missing and other provinces are only partly there. England by county from 1570 to 1801 after Rickman ([data/england_1570_1801_rickman.csv](../../data/england_1570_1801_rickman.csv)): close to our English counts for 1600 and 1750, but with far too many people in Middlesex in 1700.

## What we found on the way

- **China in 1200.** The belt between the Jin and the Song, along the Huai and the Han, was almost empty. The counts of 1207 and 1223 show it, HYDE does not.
- **Sichuan** fell from about 12 million in 1200 to 1 million in 1300.
- **HYDE has a jump** in the lands of former Yugoslavia: 1.9 million in 1100, 3.6 in 1200, 2.2 in 1300. We smooth such jumps out.
- **HYDE puts 22 million people into Manchuria in 1800**, McEvedy and Jones 6 million together with Inner Mongolia. We use the lower number and keep HYDE's as the top of the range.
- **A mistake of ours, corrected:** Austria had 2.0 million people in 1500 and 1.5 million in 1527. Now it has 1.4 million in 1500, carried back from 1527. The pictures on this page still show the old number.
- **A slip in Vauban's table:** Limoges is printed as 385,000 in the copy we used. The printed total only fits with 585,000.

## What is weak

- **Before 1100 most of the map is a guess.** 88 % of the people in 1000 live in regions whose first count is later, and 7 % in regions without any old count.
- **Between 1495 and 1800 Hungary has numbers only for its south, in 1720.** The full table by county (Acsády 1896) is not openly online. A group in Budapest has the list of 1720 village by village ([Demeter 2024](https://real.mtak.hu/199502/)), but we found no table to download and no terms of use. So the Turkish time does not show in the middle of the country.
- **Finland has nothing by region before 1754.** The parish births of 1648 to 1850 behind the study of Voutilainen and others (2020) are public, but their 197 units carry only numbers, no names, and we found no key. So the famine of 1696 and 1697 and the Russian occupation after 1713 do not show by region.
- **Wales has no count by county before 1801.** Owen (1959) worked out 1550 and 1670. We found only his totals, because the site of the journal keeps programs out.
- **Western Ukraine, Galicia, the Baltic lands and Moldova have nothing before 1795,** Moldavia nothing before 1772, and Wallachia nothing before 1838. Earlier centuries only carry that pattern back. The wars and raids of the 17th century do not show.
- **The lists of Moldavia and Wallachia count families for the tax,** 40 years after 1800. The author himself doubts them. We use only how they divide the country.
- **Only late counts** for Denmark (1787, with the change since 1769 in the country) and Switzerland (1798). They fix the late centuries and say little about the early ones.
- **Still without any old count in these countries:** the Dobruja and West Pomerania. Three more regions of today's Poland, Silesian, Lubusz and Warmian-Masurian, have one only for a smaller part. There the pattern is HYDE's, with wide ranges (typically 2.4 times up or down).
- **The total of the Czech lands and Slovakia in 1700** (3.6 million) is our own estimate from the salt census. McEvedy and Jones have 4.5 million.
- **Germany before 1816** rests on single territories, not on a count of the whole country. See below.
- Old regions were placed on today's provinces by hand, with rough shares where borders cut through.
- The numbers for Austria, Poland, the Netherlands before 1795, Japan before 1721, Sweden before 1749, and the Italian states before 1770 are estimates by researchers, not counts. HYDE may use some of the same ones. Without them our rule misses 10.2 % and HYDE 16.1 % (30 counts, 15 countries).
- The north of China has no usable count in 1290. Its level is taken between 1207 and 1393.

## Files

| File | What it is |
|---|---|
| `atlas_countries.csv` | people by country and century with range, beside HYDE |
| `atlas_regions_free.csv` | the same by region (this table, the next one and the tables of tests were worked out again on 1 January 2027, after both repairs of that day, code `fb59a02d5c48783fc18f059181d09db529144ec5` and the private data set at `acebf945fe2839611fca5a568634226f2df9abfe`; the pictures on this page are older: they show China, Russia and its neighbours and the lands of the [second repair](../../open_map/README.md#slovenia-croatia-transylvania-silesia-scotland-and-sweden-divided-by-their-own-old-districts-since-1-january-2027) before their repair, the hearths of Naples of 1561 as "Italy 1595" and on wrong borders, and the older HYDE 3.2.1 in 1100, 1200, 1500, 1720, 1750 and 1780), for the countries whose sources may be shared. England, the Netherlands, Italy, Spain, Sweden and Denmark are left out because of the rights |
| `atlas_regions_ireland_noncommercial.csv` | the same for Ireland. **Not for commercial use** (CC BY-NC-SA), because of the houses by county |
| `russia_1795.py`, `habsburg_1805.py`, `scotland.py`, `silesia_1817.py` with their tables | old provinces divided by their own districts. They run without private files |
| `atlas_tests.csv` | the hidden counts, with the share of people in the wrong region |
| `atlas_tests_compare.csv`, `compare.py` | the same with the simpler rules, and the uncertainty of the averages |
| `atlas_test_regions.csv`, `recompute.py` | every hidden region with its share in the count, in our rule, in the closest count and in HYDE (1,971 rows, 15 countries), and a script that works out the errors again. The hidden counts of England, the Netherlands, Italy, Ireland, Sweden, Austria and Hungary, and Spain in 1705, are left out, because their sources do not allow it or say nothing about it. The table for Japan is CC BY-SA 4.0 |
| `data_west.py`, `data_east.py`, `data_more.py`, `data_gov.py`, `data_new.py`, `scotland.txt`, `kuni.txt`, `hungary1805.txt` | the old counts and where their regions lie today |
| `build.py`, `china_add.py` | put all counts into one form |
| `central.py`, `central_towns.py` | Hungary and the Czech lands: the counts, and the towns that place the old counties. The table of 1495 is not in the repo, because the article is under copyright |
| `germany.py`, `germany_territories.csv`, `germany_test.py` | the 21 German series, how they become regions, and the comparison with HYDE |
| `method.py`, `tests.py`, `gpfit.py` | the method, the list of hidden counts, and the search for the best rule |
| `ranges.py`, `totals.py`, `atlas.py`, `grid.py` | ranges, country totals, the atlas, the half-degree map |
| `where.py`, `get_private_files.py`, `all.sh`, `same_as_before.py`, `save_tables.py`, `requirements.txt` | where the files lie, how to fetch the private ones, the run from start to end, the comparison with the map before, and the script that writes the tables of this page after a run of the full map |

## Work it out again

This needs our private data set, because some tables may not be passed on. The [open map](../../open_map/README.md) needs nothing.

```
pip install -r research/atlas/requirements.txt
python research/atlas/get_private_files.py NAME    # NAME of the private data set, and a commit of it if you do not want the newest; 77 files go to data/local/work/, which git ignores
bash research/atlas/all.sh full                    # the map of this page
bash research/atlas/all.sh open                    # the open map, with its tables
python research/atlas/save_tables.py               # after a run of the full map: writes the tables of this page
```

Each run starts from nothing, takes under a minute and ends with a comparison, which is an error from 0.001 % difference. On 28 December 2026, before the repair of China, both maps came out the same as our saved copies: all 11,538 numbers and both ends of their ranges, with a largest difference below 0.001 %. Against the published `open_map/estimates.csv`, 94 of the 34,614 numbers are one person higher, all of them below 100 people: the published table cut off their decimals. Made with code `20cbe899e14e8ed615ada6e95bc434a708d23b73` and the private data set at `ebdddb89b889152a96023d754250c0dbf0b35833`. Nothing in `open_map/` is changed by a run. **Since the repair of China the comparison ends with "NOT THE SAME"** and names the countries. In the column `people` these are right: China and Italy against the saved copies (since 29 December 2026 the hearths of Naples have their right year, 1561 instead of 1595, and its old provinces have better borders, which together changes a region of Italy by up to 60 % in the full map and 100 % in the open one, both in Isernia), since 31 December 2026 also most other countries, because all years are HYDE 3.5 (Norway by up to 2.6 %, the Balkans by 1.2 %, all others by at most 0.4 %), since 1 January 2027 Russia with its neighbours, Romania, Poland, the Balkans, Scotland and Sweden, because their old provinces are divided in another way (Russia and its neighbours from 91 % fewer people, Stavropol in 1800, to 4.2 times as many, Bashkortostan in 1700; the Balkans from 50 % fewer, Zagreb county in 1800, to 4.0 times as many, Lika-Senj in 1500; Romania from 27 % fewer, Caraș-Severin, to 2.6 times as many, Bistrița-Năsăud, both in 1800; Poland from 67 % fewer, Silesian in 1800, to 1.5 times as many, Lesser Poland in 1400; Scotland from 75 % fewer, East Renfrewshire, to 4.8 times as many, Dundee; Sweden from 61 % fewer, Jämtland, to 1.8 times as many, Västernorrland, all four in 1800), and Italy, Austria, Switzerland, France and Hungary against `open_map/estimates.csv`, because their older counts are not in this run. Anything else there is a fault. The words, such as `evidence`, differ in the same countries for the same reasons. In `low` and `high` it names nearly every country, because the width of the ranges is fitted on the hidden counts of all countries but China together, and Naples and the countries of the two repairs are among them. Outside China, Italy and the countries named above the ends differ from the saved copies by up to 2.9 % in the full map (Encamp in Andorra) and 7.9 % in the open one (Sant Julià de Lòria in Andorra). `open_map/estimates.csv` keeps its old widths. It holds whole people, so there a very small region can differ by more (Ordino in Andorra by 6.1 %, two people).

Taken as they are, not worked out again: the list of map cells with their region of today, the borders of the Chinese prefectures as cells (`research/china/ground.py`), the England squares, the Danish parishes with their places, and the map of 1470. The pictures on this page have no script here.

Sources: [docs/sources.md](../../docs/sources.md), marked `research/atlas/README.md`. Tables from Wikipedia are CC BY-SA.
