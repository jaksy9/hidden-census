# The counts after 1800, part 6: Japan, Korea, Mongolia and China

Step 2 of the [plan](../../../../docs/plan-timespan.md). HANZE 2 ends at the Urals, so everything here comes from the offices and the books of these countries: 688 numbers for 355 of our 356 regions in East Asia. Only Taiwan has none.

**Nothing here changes the map.** `open_map/` still ends in 1800. These files wait for step 3.

Made on 31 December 2026 with an AI model, Claude. No historian has checked it.

## What is here

| Land | Year | Numbers | Regions | What was printed |
|---|---|---|---|---|
| Japan | 1872 | 70 | 70 | registered people of the old provinces |
| Japan | 1898 | 70 | 70 | people present in 86 old and new provinces |
| Japan | 1950 | 70 | 70 | census: prefectures, districts, towns and villages |
| Japan | 2000, 2020 | 140 | 70 | census: 1,741 municipalities of 2014, and 3,369 places of 2020 in the borders of 2000 |
| Korea | 1911, 1938 | 16 | 9 | registered people of 13 provinces |
| Korea | 1944 | 4 | 5 | count, only south of 38 degrees north |
| Mongolia | 1935, 1950, 2000, 2020 | 4 | 1 | the whole country |
| China | about 1850 | 25 | 275 | estimates by province, rounded to 0.1 million |
| China | 1910 | 20 | 272 | estimates by province from households, without children under 6 |
| China | about 1919 | 267 | 267 | 1,704 counties |
| North-east of China | 1940 | 2 | 3 | 18 provinces of Manchoukuo and its capital |

All 314 numbers of China are `estimate`. 43 numbers stand for more than one region, 37 of them for a Chinese province in 1850 or 1910.

| File | Content |
|---|---|
| `printed/` | the tables as they stand in the books, with the printed totals. `china_1919.csv` also says in which prefecture a county lay in 1911, and which of our regions that is |
| `counts.csv`, `places.csv` | the numbers by region, in the form of `open_map/`. `part` is the part of a region's people that a unit holds |
| `compared.csv` | every number beside the one before it and beside our map of 1800 |
| [`make.py`](make.py), [`compare.py`](compare.py), [`liaoning.py`](liaoning.py) | work out the tables above. `make.py --check` says whether they are up to date |

The sources and their licences stand in [sources.csv](../sources.csv).

## Do the tables add up?

`make.py` stops if a table misses its printed total. Japan fits in 1872 (33,110,825), 1873, 1898 (all seven columns), 1950 (83,199,637) and 2020 (126,146,099), and Korea in 1911 and 1935. The other tables are wrong by themselves, and we read these numbers again:

| Table | The rows give | The book prints |
|---|---|---|
| Japan 2000 | 126,924,204 | 126,925,843 in the census. The file of the Cabinet Office is 1,639 lower and does not say why |
| Korea 1938 | 22,633,851 | 22,633,751. Two misprints in the rows are corrected, because rows and columns fit only then |
| Korea 1944 | 16,414,361 | 16,415,361 |
| China 1910 | 316,817,760 | 316,817,750 |
| North-east 1940 | 43,233,954 | the same, but five numbers of men, women and provinces are misprints |
| China about 1919 | 438,764,590 | 438,672,287, if the 83 printed circuits are added up. 79 circuits fit. The rows of Honan 河洛道 are 9,000 lower than printed, those of Kwangtung 粵海道 72 lower, of Shantung 濟南道 100,000 higher, and Kirin 依蘭道 leaves out one of its counties |

## How the old units became our regions

- **Japan 1872 and 1898:** our regions are the old provinces. The north was split after 1868, and we join its parts again.
- **Japan 1898, people present.** The book has two numbers for every province. The registered people say where a family belongs, not where it lives: for Hokkaido they are 20 % too low. The people present are 3.9 % too many in all, because moving out was often not reported. The office later corrected this for the 47 prefectures. So each province gets the correction of its prefecture where the prefecture is made of whole provinces (24 of them), and the correction of all other prefectures together where it is not. A test: with one correction for the whole country these 24 prefectures miss the office's numbers by 1.5 % on average, and the registered people miss them by 3.8 %. So the other provinces should be about as good.
- **Japan 1950:** where the border of an old province cuts a prefecture, the districts, towns and villages are added up one by one.
- **Japan 2000 and 2020:** the census of 2020 also counts in the 3,369 municipalities and wards of 2000, and we put each of them into its old province. The towns of 2014, for which we have the people of 2000, follow from that. A town that lies in several old provinces today is divided by the people of 2020.
- **Korea:** our nine regions are joined to eight units, because Seoul and Gyeonggi are one province in the books.
- **China 1850 and 1910:** one number for all prefectures of a province. For 1850 we take the provinces with the borders of 1820, for the north-east, Inner Mongolia, Qinghai and Tibet with those of today, because the article does not say which it means. For 1910 the three provinces of the north-east are one number.
- **China about 1919:** a program looked for every county in the geography of the 清史稿 (Draft history of Qing), which lists the counties of each prefecture in 1911. Many counties got a new name in 1914; a list in the Chinese Wikipedia has them. 116 counties were placed by hand. Where a prefecture was founded after 1820, the county goes to the region of our map from which it came. The 94 counties of Fengtien and Kirin are placed by the province of today.
- **North-east 1940:** the province of Fengtien reached into today's Jilin. It is divided like its counties in 1919 (15 % to Jilin). The leased land around Dalian (1,225,570 people at the end of 1938, from the same page) is added to Liaoning. Jehol and Hsingan have no region or only a part of one, so 6.7 million people are left out.
- **Liaoning** without its west: the tables of 1919 hold 87.5 % of its people and those of 1940 93 %, by the people of HYDE 3.5 in 1800 (`liaoning.py`).

**A check of the old prefectures.** A list of the Chinese counties of 1820 by other authors (Zheng and Wu 2026, not passed on here) has 1,262 of our 1,610 counties under the same name. It first showed one county in the wrong prefecture (循化), and reading the other 348 one by one showed two more (汝南, 莊浪). All three are mended. Now 1,256 agree, and the last six only sound like another county.

## Read with care

- **China in 1910 and about 1919 cannot both be right.** The sum of the 18 provinces is 302 million and 421 million. The first is a number of households, multiplied by 3.1 to 7.2 heads and without children under 6 (the author thinks these are only 9 million). The second was put together by missionaries from lists of the police and, where these were missing, estimates of the Post Office. They themselves call such numbers guesses and think that the truth lies between 350 and 400 million, that Szechwan and Fukien are too high and Kansu too low.
- **Sichuan grows from 27.8 million in 1850 to 61.4 million about 1919,** and Gansu falls from 17.9 to 6.1 million. Gansu, Shaanxi, Anhui, Jiangsu and Zhejiang were the lands of the great wars between 1850 and 1877, so a loss is no surprise. For Sichuan the book itself thinks that its number is too high.
- **The book of 1922 repeats itself.** Twelve pairs of counties have the same number to the last digit, for example 萬縣 and 萬源 (256,501), 容縣 and 融縣 (209,259), 寧縣 and 寧朔 (94,023), 天水 and 涇川 (382,453). Some of them have names that sound or look alike, so one of the two is probably a slip of the book. Its printed sums contain both. This matters most for Taiping Ting, which is only 萬源 and 城口, and for Jing Zhou in Gansu, which has 68 % of its people from 涇川.
- **Single counties can be wrong by a lot.** 華容 has 7,000 people and 武都 3,500, which is surely too few. 161 numbers are rounded to thousands. Use the prefectures as a rough guide and the provinces for the rest.
- **Some prefectures are rough in themselves:** 南縣 (made from land of six counties) counts as Yuezhou, and a county that lay in two prefectures counts for one.
- **Korea in 1911 is too low.** The report says that 703,596 more people than a year before were found because of "greater accuracy" in the count. The people of 1911 are only 0.77 times those of our map in 1800, which rests on an estimate far above the registers.
- **Korea in 1944** has no region Gangwon, because the 38th parallel cuts it. 1,008,859 of its people lived south of the line. The source does not say what it does with the pieces of Gyeonggi and Hwanghae that the line cuts off.
- **Amami.** On our map these islands belong to Ryukyu, in the registers of 1872 to Satsuma and in the book of 1898 to Osumi. We count them as 23.9 % of the people of Ryukyu, as on 1 December 1950. In 2000 and 2020 they are added to Ryukyu.
- **The Ryukyu islands in 1872** have 166,789 people in the register and 454,900 in 1898. The first is probably far too low.
- **The Izu islands** count with Izu, as in the old counts, although the cells of our map put them into Musashi. Ogasawara lies outside our map.
- **Rough borders in Japan in 2000 and 2020:** a few municipalities of 2000 already lay in two old provinces, and each counts whole for one of them: Kurashiki and Okayama, the wards Hirano and Tsurumi of Osaka, Toke in Chiba, Ogo in Kobe, Numazu, Shimada, Mihara, Hasaki, Shimotsuma and the district of Kitakatsushika among them.

## What is missing

- **China between 1919 and 1975,** but for the north-east. Tables of 1912, 1928, 1936/37 and 1947 exist, and their owner is asked. The censuses of 1953 and 1964 may not be passed on ([why](../../README.md)).
- **About 1919:** Heilongjiang (only its south-east is in the book), Inner Mongolia, Xinjiang, Qinghai and Tibet, and the three prefectures beyond the Great Wall (Chengde, Koubei Santing, Guisui Liuting).
- **Korea near 1850,** and its north after 1938. **Mongolia before 1935. Taiwan** in all years.
- **2000 and 2020 for Korea and China:** they come with GHS-POP in part 7.

## Our map of 1800 beside these counts

In the middle the regions of Japan have 1.08 times as many people in 1872 as on our map in 1800, and the 25 provinces of China 1.31 times as many about 1850.

- **Probably too high in 1800:** Heilongjiang, where our map has 1.2 million people without any old count, and the article 0.3 million about 1850. Jilin (1.4 against 1.2 million) and Xinjiang (1.9 against 1.3 million) are smaller cases.
- **Hokkaido** has 2.5 times as many people in 1872. That is real growth in part.
- `compared.csv` has all of them. The repair that jaksy9 decided on 31 December 2026 can use it.

## Repeat it

```
python research/timespan/counts/east_asia/make.py
python research/timespan/counts/east_asia/compare.py --write
python research/timespan/counts/east_asia/liaoning.py FOLDER_OF_THE_PRIVATE_DATA_SET
```

All sources lie in the private data set too.

Made with: code `3ad382c7749e207a946a6b25b0da10bee3b1f190`, private data set `35b0d04af29c9c23206a32d389097f2f118ec43b`.
