# Why HYDE's province shares stand still

26 December 2026. Answered from HYDE's own documents, without asking its makers.

**Very likely it is a stopgap for missing numbers.** The first note of [Supplement A to the HYDE 3.2 paper](https://essd.copernicus.org/articles/9/927/2017/essd-9-927-2017-supplement.zip) says that population before the earliest source is calculated back with growth rates. "Populstat" marks sources with numbers below the country level. If a whole country is calculated back with one growth rate, its provinces keep their shares. That last step is our reading; the supplement does not mention the shares.

## Check against the numbers
Supplement A gives the first year of the regional source for each country. We compared it with the first year in which the provinces' shares move in HYDE 3.5 (`baselines/hyde35_province_shares.csv`).

| Country | Regional source from | Shares move from |
|---|---:|---:|
| Sweden | 1750 | 1760 |
| Spain | 1833 | 1850 |
| India | 1880 | 1920 |
| Japan | 1892 | 1910 |
| Turkey | 1925 | 1940 |
| China | 1787 | **1951** |

- 92 countries could be matched by name. In 79 of them the shares stand still, within 1 % of the people, in every year we checked before the source starts (1300, 1500, 1700, 1800, 1850, 1900, 1950).
- In 87 of the 92 the regional source starts in 1800 or later.

## What stays open
- **China.** A regional source is listed from 1787, but the shares do not move before 1951.
- **The Netherlands** move from 1400 on, long before the listed regional source of 1796. The list also names Van Zanden 2009 and Van Bavel 2010 without saying what was taken from them.
- The supplement belongs to version 3.2 (2017), our numbers to version 3.5 (2025). The readme of 3.5 calls its paper "in prep".
- The method paper of 2010 (doi 10.1177/0959683609356587) was not read: the open copy sits behind a check that keeps programs out.
