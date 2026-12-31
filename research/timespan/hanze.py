"""Which regional numbers of HANZE 2 are no counts of that region?

HANZE often moves one census in time with one growth rate for many regions, or gives each region a fixed
share of a larger land. Then these regions grow by the same factor, but for the rounding. This script finds them.

python research/timespan/hanze.py NUTS3_database_population_land_use.xlsx
The file: Paprotny and Mengel 2023, https://doi.org/10.5281/zenodo.7885990, CC BY 4.0. Needs `pip install openpyxl`.
It prints the units of each country, then the blocks: units that share every factor from one year of the
table to the next, first for 1870 to 1910, then for 1920 to 1955. Countries without a block are left out.
It cannot see a unit that is mixed from several old ones, so read the sheet "Sources" too.
"""
import collections
import sys

import openpyxl


def table(path):
    rows = openpyxl.load_workbook(path, read_only=True, data_only=True)["Population"].iter_rows(values_only=True)
    head = list(next(rows))
    years = [y for y in head if isinstance(y, int) and y <= 1975]
    lands = collections.defaultdict(list)
    for row in rows:
        if row[0]:
            lands[row[0][:2]].append((row[1], [row[head.index(y)] for y in years]))
    return years, lands


def same(a, b, i):
    """Do a and b grow by the same factor in step i? The table is rounded to one person."""
    slack = 3e-5 + 0.002 / min(a[i], b[i])
    return abs((a[i + 1] / a[i]) / (b[i + 1] / b[i]) - 1) < slack


def blocks(units, steps):
    """Units that share all these steps with the first unit of their block."""
    left, found = list(units), []
    while left:
        block = [u for u in left if all(same(left[0][1], u[1], i) for i in steps)]
        left = [u for u in left if u not in block]
        if len(block) > 1:
            found.append(block)
    return found


def main(path):
    years, lands = table(path)
    print(f"{sum(map(len, lands.values()))} units, {len(lands)} countries, people in thousands")
    print(", ".join(f"{land} {len(units)}" for land, units in sorted(lands.items())))
    for first, last in ((1870, 1910), (1920, 1955)):
        steps = range(years.index(first), years.index(last))
        print(f"\nOne block in every step from {first} to {last}:")
        for land, units in sorted(lands.items()):
            found = blocks(units, steps)
            text = "; ".join(f"{len(b)} ({', '.join(n for n, _ in b[:3])}{' ...' if len(b) > 3 else ''})" for b in found)
            if text:
                print(f"{land}, {len(units)} units: {text}")


if __name__ == "__main__":
    main(sys.argv[1])
