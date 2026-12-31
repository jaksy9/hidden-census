"""Do the numbers of part 5 fit to other ones?

  python research/timespan/counts/eastern_1900/compare.py           prints the comparisons
  python research/timespan/counts/eastern_1900/compare.py --write   also saves compared.csv

1. Our way of dividing old districts (divide.py) beside HANZE 2 in the three regions of Hungary that these counties fill, in 1900.
2. Every number beside HANZE 2 in 1930, where both hold the same people, and beside our map of 1800. compared.csv: regions, year, people, kind,
   people_1930 (empty where the units do not match or HANZE rests on no count), growth_percent (per year), map_1800, times.
"""
import csv
import statistics
import sys
from collections import defaultdict
from pathlib import Path

import make

HERE = Path(__file__).resolve().parent


def places(folder):
    parts = defaultdict(dict)
    for r in make.table(HERE / folder / "places.csv"):
        parts[r["count"], r["unit"]][r["region_id"]] = float(r["part"])
    return [(r["count"], int(r["year"]), int(r["number"]), r["kind"], parts[r["count"], r["unit"]]) for r in make.table(HERE / folder / "counts.csv")]


def hungary(hanze):
    rows = [r for r in make.read("hungary_1900.csv") if r["kind"] in ("county", "city") and r["people"]]
    people = {r["unit"]: int(r["people"]) for r in rows}
    ours, plain, _ = make.divided("Hungary", people)
    for sums in (ours, plain):
        sums["HUN:Hajdú-Bihar"] += next(n for u, n in people.items() if u.startswith("Debreczin"))
    misses = []
    for region in ("HUN:Hajdú-Bihar", "HUN:Szabolcs-Szatmár-Bereg", "HUN:Békés"):
        n = next(n for c, _, n, _, parts in hanze if c == "HANZE 2, 1900" and set(parts) == {region})
        misses.append((ours[region] / n - 1, plain[region] / n - 1))
        print(f"{region:28}{n:>9,}  with the areas {misses[-1][0]:+.1%}, only the nearest town {misses[-1][1]:+.1%}")
    print("mean miss: with the areas {:.1%}, only the nearest town {:.1%}".format(*(statistics.mean(abs(m[k]) for m in misses) for k in (0, 1))))


def groups(ours, later):
    """Units that share a region, ours or those of 1930, are compared together."""
    top = {}

    def find(x):
        while top.setdefault(x, x) != x:
            x = top[x]
        return x

    ids = {r for *_, parts in ours for r in parts}
    later = [u for u in later if ids & set(u[4])]
    for k, u in enumerate([*ours, *later]):
        for r in u[4]:
            top[find(k)] = find(r)
    together = defaultdict(lambda: ([], []))
    for k, u in enumerate([*ours, *later]):
        together[find(k)][k >= len(ours)].append(u)
    return together.values()


def main(args):
    hanze = places("../hanze")
    hungary(hanze)
    map_1800 = {r["region_id"]: float(r["people"]) for r in make.table(make.OPEN / "estimates.csv") if r["year"] == "1800"}
    rows = [["regions", "year", "people", "kind", "people_1930", "growth_percent", "map_1800", "times"]]
    mine = places(".")
    sets = [[u for u in mine if u[1] >= 1890 and "1904" not in u[0]], *([u] for u in mine if "1904" in u[0]), *([u] for u in mine if u[1] < 1890)]
    for units in sets:                                      # the Ottoman provinces, Montenegro and the older counts stand alone
        for ours, theirs in groups(units, [u for u in hanze if u[0] == "HANZE 2, 1930" and u[3] == "count"]):
            if not ours:
                continue
            regions = {r for u in ours for r in u[4]}
            n, before = sum(u[2] for u in ours), sum(map_1800[r] * p for u in ours for r, p in u[4].items())
            year = round(sum(u[1] * u[2] for u in ours) / n)
            all_of = regions | {r for u in theirs for r in u[4]}
            same = theirs and year > 1890 and all(abs(sum(u[4].get(r, 0) for u in ours) - sum(u[4].get(r, 0) for u in theirs)) < .06 for r in all_of)
            m = sum(u[2] for u in theirs) if same else ""
            kind = "estimate" if any(u[3] == "estimate" for u in ours) else "count"
            rows.append(["; ".join(sorted(regions)), year, n, kind, m, f"{100 * ((m / n) ** (1 / (1930 - year)) - 1):.1f}" if m else "", round(before), f"{n / before:.2f}"])
    rows[1:] = sorted(rows[1:])
    grown = [r for r in rows[1:] if r[5]]
    print(f"{len(rows) - 1} groups of regions, {len(grown)} with a number of 1930. Growth per year: middle {statistics.median(float(r[5]) for r in grown):+.1f} %")
    for r in sorted(grown, key=lambda r: float(r[5])):
        if not 0 <= float(r[5]) <= 1.8:
            print(f"  {r[5]:>5} %  {r[0]}: {r[2]:,} in {r[1]}, {r[4]:,} in 1930, {r[3]}")
    if "--write" in args:
        with open(HERE / "compared.csv", "w", encoding="utf-8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(rows)


if __name__ == "__main__":
    main(sys.argv[1:])
