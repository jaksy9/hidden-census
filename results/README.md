# Scores of the baselines

Written by `python -m hidden_census score --save`. Every number is the mean over the hidden years of a country.

## Typical miss, a whole year hidden (%)
Half of the units are closer than this.

| Country | Hidden years | straight line | steady growth | simple rule |
| --- | --- | ---: | ---: | ---: |
| England | 1290, 1377, 1600, 1761 | 41.7 | 38.5 | 16.1 |
| China | 1580, 1770 | 24.8 | 13.1 | 13.0 |
| Japan | 1750, 1786, 1792, 1804, 1828, 1840 | 4.4 | 4.3 | 3.6 |
| Netherlands | 1650, 1750 | 10.6 | 11.1 | 11.1 |
| Brabant | 1464, 1472, 1480, 1496 | 22.6 | 21.3 | 21.3 |
| Hainaut | 1458, 1531 | 21.6 | 21.1 | 21.1 |
| Holland | 1514, 1632 | 21.7 | 22.8 | 22.8 |
| Spain | 1752, 1787 | 3.9 | 4.3 | 4.3 |
| Sweden | 1772, 1795, 1810, 1830 | 14.6 | 6.9 | 6.6 |
| China 1776-1851 | 1820 | 0.8 | 0.8 | 0.8 |
| France | 1821, 1831 | 1.4 | 1.3 | 1.3 |
| Ireland | 1831, 1841, 1851, 1861 | 12.8 | 13.7 | 7.7 |
| Italy | 1821, 1841 | 7.8 | 6.3 | 5.6 |

## Typical miss, the country's total is given (%)

| Country | Hidden years | straight line | steady growth | simple rule |
| --- | --- | ---: | ---: | ---: |
| England | 1290, 1377, 1600, 1761 | 14.5 | 13.5 | 13.5 |
| China | 1580, 1770 | 15.1 | 12.1 | 12.1 |
| Japan | 1750, 1786, 1792, 1804, 1828, 1840 | 3.3 | 3.4 | 3.4 |
| Netherlands | 1650, 1750 | 9.9 | 12.2 | 12.2 |
| Brabant | 1464, 1472, 1480, 1496 | 10.2 | 10.0 | 10.0 |
| Hainaut | 1458, 1531 | 14.0 | 14.1 | 14.1 |
| Holland | 1514, 1632 | 23.2 | 21.6 | 21.6 |
| Spain | 1752, 1787 | 2.8 | 3.8 | 3.8 |
| Sweden | 1772, 1795, 1810, 1830 | 6.0 | 3.8 | 3.8 |
| China 1776-1851 | 1820 | 0.7 | 0.9 | 0.9 |
| France | 1821, 1831 | 1.2 | 1.2 | 1.2 |
| Ireland | 1831, 1841, 1851, 1861 | 3.4 | 3.8 | 3.8 |
| Italy | 1821, 1841 | 4.3 | 3.9 | 3.9 |

## People in the wrong region (%)
HYDE is a world map that was not made from these counts.

| Country | Hidden years | straight line | steady growth | simple rule | HYDE 3.5 |
| --- | --- | ---: | ---: | ---: | ---: |
| England | 1290, 1377, 1600, 1761 | 4.6 | 5.3 | 5.3 | 11.3 |
| China | 1580, 1770 | 7.9 | 6.4 | 6.4 | 20.0 |
| Japan | 1750, 1786, 1792, 1804, 1828, 1840 | 1.1 | 1.1 | 1.1 | 7.1 |
| Netherlands | 1650, 1750 | 5.8 | 6.7 | 6.7 | 11.3 |
| Brabant | 1464, 1472, 1480, 1496 | 3.2 | 2.9 | 2.9 | 4.4 |
| Hainaut | 1458, 1531 | 4.5 | 4.8 | 4.8 | 20.5 |
| Holland | 1514, 1632 | 6.9 | 5.7 | 5.7 | 27.7 |
| Spain | 1752, 1787 | 2.4 | 2.5 | 2.5 | 5.7 |
| Sweden | 1772, 1795, 1810, 1830 | 3.0 | 2.3 | 2.3 | 7.1 |
| China 1776-1851 | 1820 | 0.5 | 0.5 | 0.5 | 14.5 |
| France | 1821, 1831 | 0.5 | 0.5 | 0.5 | 0.4 |
| Ireland | 1831, 1841, 1851, 1861 | 1.7 | 1.8 | 1.8 | 12.1 |
| Italy | 1821, 1841 | 1.5 | 1.4 | 1.4 | 11.5 |
