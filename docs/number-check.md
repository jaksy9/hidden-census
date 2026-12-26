# How well do AI helpers copy old tables?

On 25 December 2026 three AI helpers collected regional numbers from papers through a web reading tool. On 26 December the printed tables were read again from the original PDF files, by code and without AI, and compared number by number.

| Source | Numbers checked | Exactly right |
|---|---:|---:|
| China 1644 to 1851, Ni Yuping, table 1.1 (after Cao Shuji) | 96 | 92 |
| China 1080 to 1850, Broadberry and Guan 2026, tables A1 to A5 | 96 | 95 |
| Spain 1528, census of taxpayers, summary table | 36 | 36 |
| Spain 1705 and 1752, Perez Garcia, tables 1B, 3B, 5B | 30 | 30 |
| France 1831, Guerry data | 86 | 86 |
| **Together** | **344** | **339 (98.5 %)** |

## The five errors
- **Heilongjiang, four numbers:** the first year is empty in the print. The helper moved the whole row one column to the left.
- **Jiangxi 1580:** 3.4 instead of 16.1 million. The land column has a gap there, and the helper took the next column.

The helpers also left out a few provinces, for example Hunan in 1580.

## What we learned
1. All five errors come from **empty cells**, not from misread digits.
2. **The sums gave both tables away.** The helper had flagged them because they did not add up. But the printed Chinese table is itself 0.1 % off its total in 1776 and 1820, so a small error can hide there.
3. So every table needs its printed total, and gaps in a table need a second look.

## Not checked yet
| Source | Numbers | Why |
|---|---:|---|
| Italy 1750 to 1841, Mariella, Postigliola and Rota 2020 | 468 | the paper sits behind a check for human visitors |
| Spain 1797 and 1813 | 63 | the server refused the download |
| Catalonia 1497 to 1553 | 120 | a scan with poor text recognition |
| China, Ming history 1393 to 1578, and smaller tables | about 150 | no printed total |

None of these is used in the test.
