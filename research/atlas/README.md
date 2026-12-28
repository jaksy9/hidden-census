# Europe and East Asia from 1000 to 1800

A first complete map: 1,282 regions, every century from 1000 to 1800, each number with a range.

![Maps for five centuries](atlas_maps.png)

| | 1000 | 1100 | 1200 | 1300 | 1400 | 1500 | 1600 | 1700 | 1800 |
|---|---|---|---|---|---|---|---|---|---|
| Europe, million | 36 | 44 | 57 | 81 | 61 | 76 | 99 | 113 | 185 |
| East Asia, million | 71 | 111 | 128 | 98 | 95 | 125 | 177 | 194 | 362 |

## Is it better than HYDE?

![Our rule and HYDE on hidden counts](atlas_tests.png)

We hid 40 old counts of 19 countries, one after the other, and worked them out from the other counts. The settings were chosen on the other countries only. Our rule was closer to the hidden count than HYDE in 36 of 40. Averaged over the countries, it puts 10.4 % of the people into the wrong region, HYDE 14.9 %. HYDE is as good as we are for Austria and France, for Korea in 1432 and for Poland in 1662.

![Our rule, the closest count copied, and HYDE, by country](test_by_country.png)

**Most of the gain comes from the old counts, not from our rule.** Copying the closest other count of the country, with no rule at all, gives 10.9 %. A straight line between the two nearest counts gives 10.8 %. Our rule helps where the closest count is 150 years away or more: 11.4 % against 13.1 % for the copy (12 counts). Below that they are the same: 9.3 and 9.4 % (27 counts). Drawing the countries again 20,000 times, HYDE is 2.7 to 6.5 points worse than our rule in 95 % of the draws, and the copied count 0.1 to 1.0 points.

**This was not a blind test.** The settings were chosen on other countries, but we shaped the rule while looking at these counts.

You can work out the errors of 27 of the 40 counts yourself: `python research/atlas/recompute.py` needs only pandas and [atlas_test_regions.csv](atlas_test_regions.csv).

HYDE and our map disagree on where 20 to 32 % of all people lived, depending on the century.

## How it works

1. **Country totals.** Published estimates (McEvedy and Jones, Maddison, HYDE). Where there are counts, the counts.
2. **Regions.** About 4,250 old numbers from 24 countries, and 21 series of single German territories. Every region has a long-run place in its country. A war or an epidemic moves it away, and it comes back slowly, over about 400 years. On the hidden counts of the first round this rule was a little better than a straight line between two counts (10.7 % against 11.4 % in the wrong region). How long the memory is, the counts do not say clearly: 400 and 800 years do equally well. HYDE's pattern is the background where nothing is known.
3. **Ranges.** The misses on the hidden counts set the width. For a typical region the range goes from half to double. With the countries left out, ranges of 80 % held the hidden number in 82 % of the cases (China 68 %). China needs its own, wider ranges, because its regions rose and fell much more.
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
- **Finland as a hidden count:** 1754 (four provinces and the Russian part), with 1769 hidden too, 6.5 % in the wrong place against 20.9 % for HYDE. 1800, from 1850 alone, 7.1 against 15.2 %.
- **Hidden counts:** 1702 in Bohemia, 4.6 % in the wrong region against 5.8 % for HYDE. Norway 1665: 10.6 against 12.2 %. Hungary 1495: 15.0 against 16.4 %. The gain is small here, because we have only one later count to work from.

## Russia, Ukraine, the Baltic lands, Galicia and Romania

| Lands | Count | Source |
|---|---|---|
| European Russia, Belarus, Lithuania, Ukraine, Latvia, Estonia | about 1800 by governorate (46, and two Cossack lands) | Hassel 1805 |
| the same, in eleven large areas | 1678, 1719, 1782, 1795 | Bruk and Kabuzan |
| Galicia and Bukovina (today western Ukraine, south-east Poland, a corner of Romania) | 1837 by district, brought back to 1798 with the three districts known for that year | Becher 1841, Demian 1804 |
| Bessarabia | 1817, one number | English Wikipedia |
| Moldavia and Wallachia | families in 1838 (13 districts) and 1844 (18 districts) | Neigebaur 1854 |

The tables of Hassel, Becher and Moldavia add up to their printed totals exactly. In the table of Wallachia two districts are misprinted by a thousand families. The columns show the right numbers, and with them the country sum fits. The sum of its towns is 6 families short of the printed 44,535.

- **Hassel's list is not used for the size of the large areas.** Compared with Bruk and Kabuzan it has too many people on the Black Sea and too few in Ukraine left of the Dnieper. So each large area has their number of 1795, and Hassel only divides it among the governorates.
- **HYDE has the people of Ukraine too far in the south-east.** In 1800 it has 2.2 million between the Donbas and the lower Dnieper, the counts 1.1 million. West of the Dnieper with Galicia it has 3.3 million, the counts 5.4 million.
- **Latvia** had about 950,000 people in 1800, HYDE has 440,000. **Moldova** had about 380,000, HYDE has 700,000.
- **The plain on the lower Danube** (Ialomița, Călărași, Brăila) was almost empty: 100,000 people, against 260,000 in HYDE.
- **The total was too low.** Russia and its neighbours had about 41 million people in 1800, not 34 million. The counts add up to 38.6 million around 1795. HYDE has 33 million. The total of 1700 went up from 16.6 to 19.1 million for the same reason.
- **Hidden counts:** with the list of governorates hidden, our map puts 14 % of the people into the wrong governorate or district, HYDE 27 %. For Wallachia and Moldavia the numbers are 13.0 and 13.7 %. There we knew nothing before, so both are HYDE's pattern.

## What we found on the way

- **China in 1200.** The belt between the Jin and the Song, along the Huai and the Han, was almost empty. The counts of 1207 and 1223 show it, HYDE does not.
- **Sichuan** fell from about 12 million in 1200 to 1 million in 1300.
- **HYDE has a jump** in the lands of former Yugoslavia: 1.9 million in 1100, 3.6 in 1200, 2.2 in 1300. We smooth such jumps out.
- **HYDE puts 22 million people into Manchuria in 1800**, McEvedy and Jones 6 million together with Inner Mongolia. We use the lower number and keep HYDE's as the top of the range.
- **A slip in Vauban's table:** Limoges is printed as 385,000 in the copy we used. The printed total only fits with 585,000.

## What is weak

- **Before 1100 most of the map is a guess.** 87 % of the people in 1000 live in regions whose first count is later, and 7 % in regions without any old count.
- **Between 1495 and 1800 Hungary has no count.** The Turkish time is missing: the empty years around 1700 in the Banat and the Batschka do not show. A tax list of 1720 exists (Acsády 1896), but we have not found it online.
- **Finland has nothing by region before 1754.** The parish births of 1648 to 1850 behind the study of Voutilainen and others (2020) are public, but their 197 units carry only numbers, no names, and we found no key. So the famine of 1696 and 1697 and the Russian occupation after 1713 do not show by region.
- **Wales has no count by county before 1801.** Owen (1959) worked out 1550 and 1670, but the site of the journal keeps programs out.
- **Western Ukraine, Galicia, the Baltic lands and Moldova have nothing before 1795,** and Wallachia and Moldavia nothing before 1838. Earlier centuries only carry that pattern back. The wars and raids of the 17th century do not show.
- **The lists of Moldavia and Wallachia count families for the tax,** 40 years after 1800. The author himself doubts them. We use only how they divide the country.
- **Only late counts** for Denmark (1787, with the change since 1769 in the country) and Switzerland (1798). They fix the late centuries and say little about the early ones.
- **Still without any old count:** Slovenia, the Croatian coast, the Dobruja, and four regions of today's Poland, among them Upper Silesia and West Pomerania. There the pattern is HYDE's, with wide ranges (typically 3 times up or down).
- **The total of the Czech lands and Slovakia in 1700** (3.6 million) is our own estimate from the salt census. McEvedy and Jones have 4.5 million.
- **Germany before 1816** rests on single territories, not on a count of the whole country. See below.
- Old regions were placed on today's provinces by hand, with rough shares where borders cut through.
- The numbers for Austria, Poland, the Netherlands before 1795, and Japan before 1721 are estimates by researchers, not counts. HYDE may use some of the same ones.
- The Portuguese shares of 1527 come from rounded student notes and need a better source.
- The north of China has no usable count in 1290. Its level is taken between 1207 and 1393.

## Files

| File | What it is |
|---|---|
| `atlas_countries.csv` | people by country and century with range, beside HYDE |
| `atlas_regions_free.csv` | the same by region, for the countries whose sources may be shared. England, the Netherlands, Italy, Spain, Sweden and Denmark are left out because of the rights |
| `atlas_tests.csv` | the hidden counts, with the share of people in the wrong region |
| `atlas_tests_compare.csv`, `compare.py` | the same with the simpler rules, and the uncertainty of the averages |
| `atlas_test_regions.csv`, `recompute.py` | every hidden region with its share in the count, in our rule, in the closest count and in HYDE (1,890 rows, 13 countries), and a script that works out the errors again. The hidden counts of England, the Netherlands, Italy, Spain, Austria and Hungary are left out, because their sources do not allow it or say nothing about it. The table for Japan is CC BY-SA 4.0 |
| `data_west.py`, `data_east.py`, `data_more.py`, `data_gov.py`, `scotland.txt`, `kuni.txt`, `hungary1805.txt` | the old counts and where their regions lie today |
| `build.py`, `china_add.py` | put all counts into one form |
| `central.py`, `central_towns.py` | Hungary and the Czech lands: the counts, and the towns that place the old counties. The table of 1495 is not in the repo, because the article is under copyright |
| `germany.py`, `germany_territories.csv`, `germany_test.py` | the 21 German series, how they become regions, and the comparison with HYDE |
| `method.py`, `tests.py`, `gpfit.py` | the method, the list of hidden counts, and the search for the best rule |
| `ranges.py`, `totals.py`, `atlas.py`, `grid.py` | ranges, country totals, the atlas, the half-degree map. `all.sh` runs everything in order |

The code is a record of our run: it reads HYDE, the China files of [research/china](../china/README.md), the England squares and some tables that are not in this repo. Sources: [docs/sources.md](../../docs/sources.md), marked `research/atlas/README.md`. Tables from Wikipedia are CC BY-SA.
