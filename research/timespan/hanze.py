"""Which regional numbers of HANZE 2 are no counts?

HANZE often moves a later census back in time with one growth rate for many regions. This script finds
these spans: it looks for regions of one country that grow by exactly the same factor from one year of
the table to the next.

python research/timespan/hanze.py NUTS3_database_population_land_use.xlsx
The file: Paprotny and Mengel 2023, https://doi.org/10.5281/zenodo.7885990, CC BY 4.0. Needs `pip install openpyxl`.
It prints the units of each country, then every span up to 1975 in which at least a third of them, and
more than two, share one factor.
"""
import collections
import sys

import openpyxl

SAME = 2e-4  # the table is rounded, so factors this close count as one


def table(path):
    rows = openpyxl.load_workbook(path, read_only=True, data_only=True)["Population"].iter_rows(values_only=True)
    head = list(next(rows))
    years = [y for y in head if isinstance(y, int) and y <= 1975]
    lands = collections.defaultdict(list)
    for row in rows:
        if row[0]:
            lands[row[0][:2]].append((row[1], [row[head.index(y)] for y in years]))
    return years, lands


def largest_group(units, i):
    """How many units share the most common factor between year i and the next."""
    f = [n[i + 1] / n[i] for _, n in units]
    return max(sum(abs(a / b - 1) < SAME for a in f) for b in f)


def main(path):
    years, lands = table(path)
    print(f"{sum(map(len, lands.values()))} units, {len(lands)} countries, people in thousands")
    print("units:", ", ".join(f"{c} {len(u)}" for c, u in sorted(lands.items())))
    for land, units in sorted(lands.items()):
        spans = []
        for i in range(len(years) - 1):
            n = largest_group(units, i)
            if n < 3 or 3 * n < len(units):
                continue
            if spans and spans[-1][1:] == [years[i], n]:
                spans[-1][1] = years[i + 1]
            else:
                spans.append([years[i], years[i + 1], n])
        if spans:
            print(f"{land}, {len(units)} units:", "; ".join(f"{a} to {b}: {n} with one factor" for a, b, n in spans))


if __name__ == "__main__":
    main(sys.argv[1])
