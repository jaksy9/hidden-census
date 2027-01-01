# The counts after 1800, part 7: 2000 and 2020 for the rest

Step 2 of the [plan](../../../../docs/plan-timespan.md). Parts 1 to 6 left 390 of our 1,282 regions without a number near 2000 and 2020, and 284 near 1950, 273 of them in China. This part fills them: 1,070 numbers. After it every region has a number near 1950, 2000 and 2020, though near 1950 it is a very rough one for China (1975).

**These numbers are on the map since 1 January 2027** ([step 3](../../../../open_map/README.md#the-years-after-1800-since-1-january-2027)). This page is from before it, and its comparisons are with the map as it was then.

Made on 31 December 2026 with an AI model, Claude. No historian has checked it.

Made with: code `0ded1332c244643d67b450058487038b23a8c1ab`, private data set `23b22bacf1409ea8024e2110dc23243bee309733` (the pages with the last censuses: saved in `acebf945fe2839611fca5a568634226f2df9abfe`), and for China's prefectures `6 China, borders as cells (private).zip` (SHA-256 begins with `6f2b8658e3efa48e`). The grids: `6705bf60cf8cc69f` (GHS-POP 1975), `aa29e843a32a2301` (2000), `b6eec24c613d0787` (2020) and, only for the comparison, `9ee4a4a82efa30ad` (WorldPop 2020).

## What is here

| Land | Year | Numbers | Kind | What it is |
|---|---|---|---|---|
| Russia | 2002 | 50 | 43 counts, 7 estimates | census by region |
| Crimea | 2003 | 1 | estimate | number of the office of Ukraine for 1 January 2003 |
| Russia | 2021 | 51 | 44 counts, 7 estimates | census by region |
| Russia | 1959 | 7 | estimates | the oblasts that our map cuts, left open in part 1 |
| Turkey | 1950, 2000, 2020 | 5, 8, 8 | 2, 5, 5 counts, the rest estimates | censuses, and the register of 2020: provinces, and the districts of Istanbul and Çanakkale |
| Faroe Islands | 2000, 2020 | 2 | counts | register, whole country |
| Melilla | 1900, 1950, 2001, 2021 | 4 | counts | census |
| China, Korea, Ukraine, Belarus, Moldova | 2000, 2020 | 658 | estimates | GHS-POP, a grid of people |
| China | 1975 | 276 | estimates | GHS-POP |

| File | Content |
|---|---|
| `printed/` | the censuses and registers with their totals. `last_censuses.csv` is only for the comparison |
| `people.csv` | the grid added up in all 1,282 regions |
| `counts.csv`, `places.csv` | the numbers by region, in the form of `open_map/` |
| `compared.csv` | every number beside the one before it and beside our map of 1800 |
| [`add_up.py`](add_up.py), [`make.py`](make.py), [`compare.py`](compare.py) | work out the tables above. `make.py --check` says whether they are up to date |

The sources and their licences stand in [sources.csv](../sources.csv).

## Do the tables add up?

`make.py` stops if one does not. Russia fits in 2002 (145,166,731) and 2021 (147,182,123), and Turkey in 2000 (67,803,927) and 2020 (83,614,362). The districts of Çanakkale fit in all three years and those of Istanbul in 1950 and 2000. For 2020 the page of Gaziosmanpaşa has no number, so we take what the other 38 districts of Istanbul leave of the total: 487,778. The grid has no printed total.

## How good is the grid?

A grid of people is not a count. It takes the censuses by district, moves them to one year, and spreads them over the houses that satellites see. We compared it with every region that has a count which holds the whole region and no other:

| Grid | Compared with | Regions | Off in the middle | Less than 10 % off |
|---|---|---|---|---|
| GHS-POP 2000 | counts of 2000 to 2002 | 713 | 2.4 % | 87 % |
| GHS-POP 2020 | counts of 2018 to 2022 | 713 | 3.2 % | 85 % |
| GHS-POP 1975 | the Soviet estimate for 1974 | 74 | 4.1 % | 81 % |
| WorldPop 2020, not used yet | counts of 2018 to 2022 | 713 | 2.2 % | 88 % |

None of these 713 regions lies in the lands that need the grid most. For them we have only the last census of the whole land (`printed/last_censuses.csv`, without China's):

| Land | Grid of 2000 | Grid of 2020 |
|---|---|---|
| Belarus | +2.2 % (census of 1999) | +2.4 % (2019) |
| Ukraine without Crimea | +0.9 % (2001) | no census after 2001 |
| Moldova with Transnistria | +6.7 % (2004) | -6.8 % (2014 and 2015) |
| Korea, both states | -0.3 % (south 2000, north 2008) | +2.2 % (south 2020, north 2008) |
| China, its 31 provinces of today together | +1.7 % (2000) | +1.0 % (2020) |

For China these are only comparisons, because the numbers of its statistics office may not be passed on. In 2000 every single province is close too: the grid has 0.5 to 3.9 % too many people, most in Jiangsu. In 2020 only the sum is close, single provinces are far off (see below).

In South Korea the census of 2020 by province lets us look closer: Seoul -0.2 %, Gyeonggi with Incheon +2.0 %, Gyeongsang +0.8 %, Chungcheong -4.0 %, Jeolla with Jeju -5.5 % (one row of this table on Wikipedia is 55,932 people too low, as its total shows, and we add them here). Its office has not shown us its terms yet (the site refuses our connection), so the numbers themselves are not used here. Some years lie between grid and census, so a part of these differences is real change.

Our cells are coarse. In a few small regions by a border, above all Genève, people of the neighbouring state are in the sum of the grid. They are only in this test, no number of `counts.csv` comes from there.

- **GHS-POP is weak for China in 2020.** It carries older numbers forward and misses what happened since. Beside China's census of 2020 it is 6.2 % off in the middle of the 31 provinces, 24 % too high in Heilongjiang, 22 % in Shanghai, 12 % too low in Fujian (7 % with the people by the sea, outside of the drawn coast) and 10 % in Guizhou. The numbers of that census may not be passed on, so only these comparisons stand here.
- **WorldPop would be better.** This grid of the University of Southampton is about 1 % off there in the middle, and at most 5.1 %. But its terms contradict each other: the file names CC BY 4.0, and the same page says that everything made with OpenStreetMap or Microsoft's buildings may be passed on only under the ODbL. Its [report](https://data.worldpop.org/repo/prj/Global_2015_2030/R2025A/doc/Global2_Release_Statement_R2025A_v1.pdf) names Microsoft's buildings, and its list of input maps names roads of OpenStreetMap. So its sums stay out until that is settled. `add_up.py --worldpop` makes them.
- **These tests are kind to the grids.** They were made from the same censuses that we compare them with. A [study of 2025](https://doi.org/10.1038/s41467-025-56906-7) found that such grids miss many people in the countryside.

## How the numbers became our regions

- **Regions that our map cuts.** It ends at 45.5 degrees north and 60 degrees east in Russia. So Chelyabinsk, Kalmykia, Khanty-Mansiysk, Komi, Krasnodar, Stavropol and Sverdlovsk have only a part of their oblast on it. We take the number of the oblast and the part of its people that the grid has on our map: 1975 for 1959, 2000 for 2002, 2020 for 2021. All of these are `estimate`. The corner of Khanty-Mansiysk has about 2,000 people, so its numbers are only noise. Orenburg and Nenets have their whole number, because hardly anybody lives beyond the edge.
- **Krasnodar and Stavropol in 1959** are without Adygea and Karachay-Cherkessia. The Soviet volume counts them inside, but they are regions of their own today and lie south of our map.
- **Istanbul and Çanakkale** have only their side in Europe on our map: 25 of the 39 districts of Istanbul in 2020, and Gelibolu, Eceabat and the island of Gökçeada. The districts are counted, so these numbers are counts.
- **Balıkesir, Bursa and Yalova** have only a strip by the sea on our map, with 0.001 to 7 % of the people of their province. Their part comes from the grid.
- **China:** the grid is added up inside the prefectures of 1820. The borders may not be passed on, only these sums. Taiwan, Hong Kong and Macau are in them. The drawn prefectures leave gaps, by the sea, along lakes and between each other. People there go to the nearest prefecture, if it is not further than 20 cells of the grid and they live in China of today. That is 34 of 1,458 million people in 2020, only 5 million of them outside of the coast of today. Of these 17 % live in Guangdong and 16 % in Jiangsu, and single regions get a fifth of their people this way (Nankang Fu 20 %). Some old prefectures reach into other states of today: 1.2 million people in Myanmar, Vietnam and Laos live inside them and are counted. They matter in a few places: in 2020 they are 20 % of Tengyue Ting (`CHN:231`), 8 % of Yongchang Fu (`CHN:281`), 6 % of Linan Fu (`CHN:136`) and 4 % of Shunning Fu (`CHN:206`), elsewhere less than 3 %.
- **Korea, Ukraine, Belarus and Moldova:** whole provinces of today ([Natural Earth](https://www.naturalearthdata.com/), public domain).

## Read with care

- **Crimea.** Our map lists it under Russia, as it lists every region by one state of today. The census of 2002 did not reach it, then part of Ukraine. So we take the number of the Ukrainian office for 1 January 2003, which is an `estimate` and stands outside of the printed total. The number of 2021 comes from the census that Russia held there after 2014, which Ukraine does not recognise.
- **China in 1975 is rough.** GHS-POP looks back from later censuses there. In the Soviet Union it is 4.1 % off in the middle for that time, in single regions much more. Use it only until the censuses of 1953 and 1964 are free.
- **China, about 1919 to 1975:** 20 of 266 regions grow five times or more, most of all in the west and south-west: Songpan Ting 17 times, Qingyang Fu 11 times, Kaihua Fu 9 and Tengyue Ting 8 times. Both numbers are estimates: the book of 1922 rests on rough counts, and the grid of 1975 looks back from later ones. So do not read this as growth.
- **China, 1975 to 2000:** 14 regions double or more, the prefectures of Guangzhou (3.6 times), Shanghai, Hangzhou bay and other cities among them. Part of that is real, part is the grid looking back.
- **Moldova loses 27 % from 2000 to 2020,** and Ștefan Vodă, with a part of Transnistria, 42 %. Many people left, but such numbers for single districts are rough.
- **Ukraine in 2020:** the last census was in 2001, so the grid carries old numbers forward, also where there was war since 2014.
- **North Korea:** we know of no census after 2008.
- The Russian and Turkish numbers come through Wikipedia. The data portal of the Turkish office refuses programs, so we did not compare them with the office itself, only with a second page and with the totals.

## What is still missing after all seven parts

`compare.py` counts it for all parts of step 2. A number of its own means that no other region shares it.

| Near | Years | Regions with a number | with one of their own | with a count of their own | Without any |
|---|---|---|---|---|---|
| 1850 | 1845 to 1872 | 1,131 | 742 | 704 | Kosovo 30, Bulgaria 27, Romania 23, Bosnia and Herzegovina 15, Albania 11, Korea 9, Greece 8, Turkey 8, Montenegro 6, Serbia 4, Andorra 4, and one each in six countries |
| 1900 | 1876 to 1920 | 1,269 | 1,077 | 743 | China 4, Andorra 4, Turkey 3, Mongolia 1, Russia 1 |
| 1950 | 1926 to 1975 | 1,282 | 1,127 | 828 | none, but China has only 1975 |
| 2000 | 2000 to 2003 | 1,282 | 1,179 | 735 | none |
| 2020 | 2018 to 2022 | 1,282 | 1,179 | 735 | none |
