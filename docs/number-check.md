# How well do AI helpers copy old tables?

On 25 December 2026 three AI helpers collected regional numbers from papers through a web reading tool. On 26 December the printed tables were read again from the original PDF files and compared number by number. This was done by code and without AI, except for the Spanish census of 1797: it is a scan, so its table was read by eye, by an AI model.

| Source | Numbers checked | Exactly right |
|---|---:|---:|
| China 1644 to 1851, Ni Yuping, table 1.1 (after Cao Shuji) | 96 | 92 |
| China 1080 to 1850, Broadberry and Guan 2026, tables A1 to A5 | 96 | 95 |
| Spain 1528, census of taxpayers, summary table | 36 | 36 |
| Spain 1705 and 1752, Perez Garcia, tables 1B, 3B, 5B | 30 | 30 |
| France 1831, Guerry data | 86 | 86 |
| Italy 1774 to 1841, Mariella, Postigliola and Rota 2020, table A1 | 460 | 454 |
| Spain 1797, the census as printed in 1801 | 35 | 34 |
| **Together** | **839** | **827 (98.6 %)** |

## The twelve errors
- **Heilongjiang, four numbers:** the first year is empty in the print. The helper moved the whole row one column to the left.
- **Cagliari and Sassari, six numbers:** the same mistake. Their first year is empty, and the rows moved to the left.
- **Jiangxi 1580:** 3.4 instead of 16.1 million. The land column has a gap there, and the helper took the next column.
- **Cuenca 1797:** 294,280 instead of 294,290. This is the only wrong digit. The helper copied it from a later paper, where it may already be wrong.

The helpers also left out some numbers, for example Hunan in 1580 and eight in the Italian table.

## What we learned
1. Eleven of the twelve errors come from **empty cells**. Only one is a misread digit.
2. **Sums find errors.** They gave away both Chinese tables and Cuenca. The Italian table has no printed total, and there nobody noticed. But the printed Chinese table is itself 0.1 % off its total in 1776 and 1820, so a small error can hide there.
3. So every table needs its printed total, and gaps in a table need a second look.

## Not checked yet
| Source | Numbers | Why |
|---|---:|---|
| Spain 1813 | 28 | the server refused the download |
| Catalonia 1497 to 1553 | 120 | a scan with poor text recognition |
| China, Ming history 1393 to 1578, and smaller tables | about 150 | no printed total |

None of these is used in the test.

## What the printed tables themselves showed
- **Italy:** many numbers in the table are calculated, not counted. Of the provinces' values for 1782, 1791 and 1801, 31 of 58, 33 of 65 and 11 of 69 lie exactly on a line between two other years. The paper's table 1 lists the years that were really counted. So the test does not hide 1801, but 1821 and 1841. Even 1821 is not a count in every province.
- **Spain:** the census of 1797 prints the numbers of 1787 beside its own, and the difference. All 42 lines fit. The parts of 1797 add up to the printed total of 10,541,221. The parts of 1787 are 7,793 short of the printed 10,268,150, and we do not know why.
- **Galicia:** the census itself says that its fall in 1797 is not real. So Galicia is left out where 1797 is a known year next to a hidden 1787.
