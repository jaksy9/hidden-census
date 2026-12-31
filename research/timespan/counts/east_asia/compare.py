"""Do the numbers of East Asia fit to each other and to our map of 1800?

  python research/timespan/counts/east_asia/compare.py           prints the comparisons
  python research/timespan/counts/east_asia/compare.py --write   also saves compared.csv

compared.csv: every number beside the number before it, where both hold the same regions, and beside our map of 1800.
growth_percent is per year. times: how many times the people of 1800.
"""
import csv
import statistics
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def table(path):
    return list(csv.DictReader(open(path, encoding="utf-8")))


def main(args):
    map_1800 = {r["region_id"]: float(r["people"]) for r in table(HERE.parents[3] / "open_map" / "estimates.csv") if r["year"] == "1800"}
    name = {r["region_id"]: r["region"] for r in table(HERE.parents[3] / "open_map" / "regions.csv")}
    parts = defaultdict(dict)
    for r in table(HERE / "places.csv"):
        parts[r["count"], r["unit"]][r["region_id"]] = float(r["part"])
    before, rows = {}, []
    for r in sorted(table(HERE / "counts.csv"), key=lambda r: (r["count"].split()[0], int(r["year"]))):
        held = parts[r["count"], r["unit"]]
        year, n, old = int(r["year"]), int(r["number"]), sum(map_1800[x] * p for x, p in held.items())
        same = tuple(sorted((x, p) for x, p in held.items()))
        y, m = before.get(same, ("", ""))
        rows.append([r["count"], r["unit"], "; ".join(sorted(name[x] for x in held)) if len(held) < 4 else f"{len(held)} regions", n, r["kind"],
                     y, m, f"{100 * ((n / m) ** (1 / (year - y)) - 1):.2f}" if m else "", round(old), f"{n / old:.2f}"])
        before[same] = year, n
    for count in dict.fromkeys(r[0] for r in rows):
        mine = [r for r in rows if r[0] == count]
        times, grown = [(float(r[9]), r[1] if ":" not in r[1] else r[2]) for r in mine], [(float(r[7]), r[1]) for r in mine if r[7]]
        text = f"{count}: {len(mine)} numbers, {sum(r[3] for r in mine):,} people, {sum(r[3] for r in mine) / sum(r[8] for r in mine):.2f} times 1800, in the middle {statistics.median(t for t, _ in times):.2f}, from {min(times)} to {max(times)}"
        if grown:
            text += f"; growth per year in the middle {statistics.median(g for g, _ in grown):+.2f} %, from {min(grown)} to {max(grown)}"
        print(text)
    if "--write" in args:
        with open(HERE / "compared.csv", "w", encoding="utf-8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([["count", "unit", "regions", "people", "kind", "year_before", "people_before", "growth_percent", "map_1800", "times"], *rows])


if __name__ == "__main__":
    main(sys.argv[1:])
