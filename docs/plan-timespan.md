# Plan: 1000 to 2020, the same in every country

Plan of 30 December 2026, nothing is built. A fresh thread builds it after the OK of jaksy9.

**Goal.** The open map ends in 1800 and will end in 2020. Whoever needs a line up to today no longer has to change to HYDE in 1800, where [13 % of the people of Europe](../research/hyde_format/README.md#side-by-side-with-hyde) are in another region than on our map, so that the numbers jump.

**Decided by jaksy9** on 30 December 2026: 1000 to 2020, and consistent across the countries. Not before 1000. There Europe would be almost only guesses: already in 1000, 98 % of its people live in regions where our number is a rough guess ([estimates.csv](../open_map/estimates.csv), "no old count" or "before the first count").

**What "the same" means**
- Every one of the 1,282 regions gets the same years: 1000, 1100 ... 1800 as today, then **1850, 1900, 1950, 2000 and 2020**.
- The same rule, columns and commands everywhere, also the list of great disasters. Today that list covers Europe only.
- Nothing is published for single countries. The new version comes when all of them are done.
- What cannot be the same is the evidence. `evidence` and the range say so beside every number, as today.

**Sources seen so far.** Only the pages or articles were read, no number was copied.

| Time | Europe | China, Mongolia | Japan | Korea |
|---|---|---|---|---|
| 1800 to 1870 | counts from after 1805 in 10 of the 24 countries, the rest from old censuses | China 1820, then **nothing free found** | counts up to 1846 | 1807, then open |
| 1870 to 1975 | [HANZE 2](https://doi.org/10.5281/zenodo.7885990): 42 countries, 1,422 regions, every ten years, later every five, CC BY 4.0 | **nothing free found** | censuses since 1920, [free to use](https://www.stat.go.jp/english/info/riyou.html) | censuses of 1925 to 1944, source and rights open |
| 1975 to 2020 | [GHS-POP](https://registry.opendata.aws/ghs-pop/): the whole world as a grid, CC BY 4.0 | the same | the same | the same |

**Where it gets hard**
- **China from 1820 to 1953.** It had more than half of the people of our map in 1800, and the Taiping war lies in this gap. A [book by Cao Shuji](https://cqh.hku.hk/?p=17696) seems to have prefectures for 1850, 1880, 1910 and 1953. We know this from a search result only, the page did not open, and the rights are open. The county tables of the censuses since 1953 are [restricted](https://hgl.harvard.edu/catalog/harvard-ch-census1953).
- **Russia, Ukraine, Belarus and Moldova.** The article on HANZE names none of them. Its list of countries is in a supplement that we have not read. [Ristat](https://ristat.org/) has Russia by region for 1858, 1897 and 1959, its terms are not read.
- **GHS-POP is a model too.** It spreads census numbers over a grid. How good its 1975 is for our regions has to be checked.

**What we expect.** The gain lies between 1800 and about 1950. After that HYDE rests on modern censuses as well, and we will hardly beat it. In France it is already as good as the counts in [1821 and 1831](../README.md#results-so-far) (0.4 % in the wrong region), in Italy it is not (11.5 % in 1821 and 1841). In China its provinces keep the same shares until 1950.

**Test.** As before: hide a count, work it out from the others, compare with HYDE, all countries, misses too. The rule stays as it is. A number out of HANZE or GHS-POP is no test of these two, so they are compared with printed censuses.

**Steps, one pull request each**
1. **Sources and rights.** One table: country, year, source, rights, how many of our regions it covers. Files to download by hand and questions to authors go to jaksy9 in one list. **Stop** if China, Russia or Korea has no number by region that we may use between 1820 and 1975. Then jaksy9 decides, see below.
2. **The counts for 1850 to 2020,** each table with its printed total, read twice and checked by the checker.
3. **The map up to 2020:** rule, ranges, disasters after 1800 for all countries, HYDE 3.5 beside it, commands, server and texts.
4. **HYDE's file format and the viewer** up to 2020.

**Done when**
- `people`, `area` and `time` answer every year from 1000 to 2020 for all 1,282 regions, with range, evidence and sources, and no country has fewer years than another
- the hidden counts after 1800 are shown for every country that has at least two counts there, beside HYDE, misses too
- the numbers for 1000 to 1800 stay as they are, or a table shows what moved and why

**Open questions for jaksy9**
1. **When?** Recommended: after the first release of the HYDE files, next to step 1 of the [simulation](plan-states.md). The two do not need each other, because the simulation ends in 1800. For it: the release does not wait. Against it: the first release still ends in 1800. The other way is to extend the map first. Then there is one release with everything, but it comes much later.
2. **If China has no free numbers between 1820 and 1953?** Recommended: steady change between the two, the Taiping war from books in the list of disasters, a wide range and "between counts" beside it. For it: every country has all years. Against it: China in 1850 and 1900 is then hardly more than a guess. The other way is to wait with all countries until we have the numbers.
