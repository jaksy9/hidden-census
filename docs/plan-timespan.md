# Plan: 1000 to 2020, the same in every country

Plan of 30 December 2026, nothing is built. A fresh thread builds it after the OK of jaksy9.

**Goal.** The open map ends in 1800 and will end in 2020. Whoever needs a line up to today no longer has to change to HYDE in 1800, where [13 % of the people of Europe](../research/hyde_format/README.md#side-by-side-with-hyde) are in another region than on our map, so that the numbers jump.

**Wanted by jaksy9** on 30 December 2026: the same in every country, and 1000 to 2020 as a compromise between today's span and year 0. Merging this plan settles it. Before 1000 Europe would be almost only guesses: already in 1000, 98 % of its people live in regions where our number is a rough guess ([estimates.csv](../open_map/estimates.csv), "no old count" or "before the first count").

**What "the same" means**
- Every one of the 1,282 regions gets the same years: 1000, 1100 ... 1800 as today, then **1850, 1900, 1950, 2000 and 2020** (decided, see below).
- The same rule, columns and commands everywhere, also the list of great disasters. Today that list covers Europe only.
- Nothing is published for single countries. The new version comes when all of them are done.
- What cannot be the same is the evidence. `evidence` and the range say so beside every number, as today.
- Two outputs are uneven today. The viewer leaves China empty, because its borders may not be passed on, and the [files in HYDE's format](plan-hyde-format.md) have our numbers only in Europe. China, Manchuria with Inner Mongolia, and Xinjiang with Tibet and Qinghai have to wait for task 4 of the [roadmap](../ROADMAP.md). Japan, Korea and Mongolia do not: their cells are already in [cells.csv.gz](../open_map/cells.csv.gz). They get our numbers before the first release, see below.

**Step 1 is done:** the [table of sources](../research/timespan/README.md) of 31 December 2026 is newer than the text below. It has sources for the gaps that are called open here. Only Andorra, Liechtenstein and Montenegro have no free number by region.

**Sources seen before step 1.** Only the pages or articles were read, no number was copied.

| Time | Europe | China, Mongolia | Japan | Korea |
|---|---|---|---|---|
| 1800 to 1870 | counts from after 1805 in 10 of the 24 countries, the rest from old censuses | China 1820, then numbers exist, rights open | counts up to 1846 | 1837, 1852 and 1864 by province, on the [page](<https://contents.history.go.kr/mobile/nh/view.do?levelId=nh_033_0020_0010_0020>) that seven of our eight counts come from |
| 1870 to 1975 | [HANZE 2](https://doi.org/10.5281/zenodo.7885990): 42 countries, 1,422 regions, every ten years, later every five, CC BY 4.0. **Not Russia, Ukraine, Belarus, Moldova and Turkey** | China 1909 to 1911 and 1953, rights open | censuses since 1920, [free to use](https://www.stat.go.jp/english/info/riyou.html) | 1904, 1907 and 1910 on the same page; censuses of 1925 to 1944, source and rights open; then open |
| 1975 to 2020 | [GHS-POP](https://registry.opendata.aws/ghs-pop/): the whole world as a grid, CC BY 4.0 | the same | the same | the same |

**Where it gets hard**
- **China from 1820 to 1975.** It had more than half of the people of our map in 1800, and the Taiping war lies in this gap. Numbers exist: a table in [Zheng and Wu 2026](https://doi.org/10.1038/s41597-026-07086-6) lists an atlas of 2014 with provinces for 1840 and 1851 and prefectures for 1909 to 1911, and a [book by Cao Shuji](https://cqh.hku.hk/?p=17696) goes up to 1953. We have seen neither, and the rights are open. The numbers of old officials themselves should be free, if we find them in an old print. The county tables of the [census of 1953](https://hgl.harvard.edu/catalog/harvard-ch-census1953) are listed as restricted.
- **Russia, Ukraine, Belarus, Moldova and the north-west of Turkey: a fifth of Europe.** HANZE leaves them out ([supplement](https://static-content.springer.com/esm/art%3A10.1038%2Fs41597-023-02282-0/MediaObjects/41597_2023_2282_MOESM2_ESM.docx), figure S1), and the Faroe Islands too. On our map the five are 103 regions with 39.1 million people in 1800, 21 % of Europe, and nearly all of them have their last count in 1795, the north-west of Turkey in 1525 or none. We have seen no later source yet that we may use before 1975. [Ristat](https://ristat.org/about/russian-historical-statistics) has only the Russia of today (1795, 1858, 1897, 1959, 2002), and its [licence](https://ristat.org/how-cite) forbids commercial use, so its numbers cannot go into the open map (CC BY-SA 4.0). We need the printed censuses.
- **Japan from 1846 to 1920, Korea from 1910 to 1925 and from 1944 to 1975.** For Japan we have looked at no source for 1850 and 1900 yet. In Korea the year 1950 lies in the second gap. The North held its [first census only in 1993](https://en.wikipedia.org/wiki/1993_North_Korean_census), the South has censuses since 1949 by what a search says, but we have opened no source. The numbers up to 1910 are registered people: 7.6 million in 1807, where our map has 18.2 million in 1800. So they are good for the shares of the provinces, not for the total. The terms of that page are not read yet, today we quote a few numbers with the name of the book.
- **Lands without any old count today:** Mongolia, Manchuria with Inner Mongolia, and Xinjiang with Tibet and Qinghai, together 8 regions with 9.6 million people in 1800. Our numbers there are one total for the whole land, divided by HYDE's pattern ("no old count" in the [open map](../open_map/README.md)). We have not looked for censuses there yet. Iceland and Malta have no old count either, but HANZE has them from 1870.
- **HANZE and GHS-POP are partly estimates.** By figure S3 of the [supplement](https://static-content.springer.com/esm/art%3A10.1038%2Fs41597-023-02282-0/MediaObjects/41597_2023_2282_MOESM2_ESM.docx), read off the chart, about 950 of 1,360 regions in HANZE have data of their own in 1870, 1,000 in 1900 and 1,100 in 1950 (without the Balkan countries outside the EU). GHS-POP spreads census numbers over a grid. How good its 1975 is for our regions has to be checked. `evidence` gets a word of its own for numbers out of these two and never calls them a count.

**What we expect.** Most gain where HYDE stands still. In [its table of provinces](../baselines/hyde35_province_shares.csv), every province still has the same share of its country in 1950 as in 1300 in China, both Koreas, Poland, Ukraine, Belarus, Greece and Croatia, and in Poland and Croatia nearly or fully so in 2000. In Italy they have moved by 0.5 % until 2000. Little gain in countries like France, where HYDE was already as good as the counts in [1821 and 1831](../README.md#results-so-far) (0.4 % in the wrong region).

**Test.** As before: hide a count, work it out from the others, compare with HYDE, all countries, misses too. The rule stays as it is. A number out of HANZE or GHS-POP is no test of these two, so they are compared with printed censuses.

**Steps, one pull request each**
1. **Sources and rights.** One table: country, year, source, rights, how many of our regions it covers. Files to download by hand (also HYDE 3.5 as a grid for 1850, 1900, 1950 and 2000, we have 2020) and questions to authors go to jaksy9 in one list. The table also names every country of today for which we find no number by region that we may use, that lies between 1800 and 1975 and is newer than its last count on our map. There the gap is filled as decided below.
2. **The counts for 1850 to 2020,** each table with its printed total, read twice and checked by the checker. HANZE and GHS-POP have no printed total, so their sum for a country is compared with a printed census.
3. **The map up to 2020:** rule, ranges, disasters after 1800 for all countries, HYDE 3.5 beside it, commands, server and texts.
4. **HYDE's file format and the viewer** up to 2020. Then jaksy9 publishes the first release.

**Done when**
- `people`, `area` and `time` answer every year from 1000 to 2020 for all 1,282 regions, with range, evidence and sources, and no country has fewer years than another
- the hidden counts after 1800 are shown beside HYDE for all countries, misses too, and the countries with too few counts for this test are named
- the files in HYDE's format and the viewer reach 2020 and are ready for the first release
- the numbers for 1000 to 1800 stay as they are, or a table shows what moved and why

**Decided by jaksy9** on 30 December 2026
- **The map is extended before the first release.** There is no hurry, so there is one release with everything: the files in HYDE's format and the viewer, both up to 2020. The price: these files come out much later. The code and the tables of the map stay public in this repository all the time. Not chosen: to publish 1000 to 1800 first. The [simulation](plan-states.md) does not wait for the release and may run next to this plan, because it ends in 1800.
- **The years after 1800 are 1850, 1900, 1950, 2000 and 2020.** Fewer tables to find, read twice and check, and any year in between can be asked with `time --years`. The price: what happens between two of them, such as the world wars, shows only if it is on the list of disasters. Not chosen: every tenth year, which HANZE has too. It is finer for most of Europe, but in China many of these years would only be filled in.
- **A country without free numbers between 1800 and 1975 that are newer than its last count of today is filled with steady change between the counts that we have,** with great disasters such as the Taiping war from books, a wide range and the honest word under `evidence`. This may happen in China (55 % of the people of our map in 1800), in Russia, Ukraine, Belarus, Moldova and the north-west of Turkey (21 % of Europe), and in the three lands of East Asia without any old count. The price: 1850, 1900 and 1950 are then hardly more than a guess there. Not chosen: to wait with all countries until we have the numbers.
- **Japan, Korea and Mongolia get our numbers in the files in HYDE's format too,** before the first release. This replaces the decision of 29 December 2026 for these three. In Korea the total changes too, because ours is 1.6 to 2.5 times HYDE's from 1400 on (18.2 against 11.3 million in 1800), after an estimate of [two Korean scholars](https://contents.nahf.or.kr/item/level.do?levelId=edeah.d_0004_0030_0020_0030), and 1.4 times before that. In Mongolia our numbers are HYDE's, rounded, so only the range is new. The work belongs to task 3 of the roadmap, not to this plan.
