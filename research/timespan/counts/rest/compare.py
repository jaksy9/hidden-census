"""How good is the grid of people, and do the new numbers fit to those before them?

  python research/timespan/counts/rest/compare.py           prints the comparisons
  python research/timespan/counts/rest/compare.py --write   also saves compared.csv
  python research/timespan/counts/rest/compare.py FILE.csv  also tests WorldPop, with the file that add_up.py --worldpop saves

1. The grid beside every region that has a count near 2000 or 2020 which holds the whole region and no other, in all parts of step 2.
2. GHS-POP in 1975 beside the Soviet volume (its estimate for 1974): how far to trust a grid that looks back.
3. The grid in the lands that have no other number here, beside the last census of the whole land.
4. How many of our regions have a number near each year of the map, in all parts of step 2.
5. compared.csv: every number of this part beside the number before it and beside our map of 1800. growth_percent is per year.
"""
import csv
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
OPEN = HERE.parents[3] / "open_map"
PARTS = (".", "hanze", "censuses", "before_1870", "eastern_1900", "east_asia", "rest")
CUT = {"RUS:Chelyabinsk", "RUS:Kalmyk", "RUS:Khanty-Mansiy", "RUS:Komi", "RUS:Krasnodar", "RUS:Stavropol'", "RUS:Sverdlovsk", "TUR:Balikesir", "TUR:Bursa", "TUR:Yalova"}


def table(path):
    return list(csv.DictReader(open(path, encoding="utf-8")))


def all_counts():
    """region: [(year, number, kind, part of step 2)], only numbers that stand for exactly one whole region"""
    out = defaultdict(list)
    for part in PARTS:
        held = defaultdict(list)
        for p in table(HERE.parent / part / "places.csv"):
            held[p["count"], p["unit"]].append((p["region_id"], float(p["part"])))
        for r in table(HERE.parent / part / "counts.csv"):
            regions = held[r["count"], r["unit"]]
            if len(regions) == 1 and regions[0][1] == 1:
                out[regions[0][0]].append((int(r["year"]), int(r["number"]), r["kind"], part))
    return {k: sorted(v) for k, v in out.items()}


def coverage(state):
    """near which years a region has a number of its own, or shares one with others"""
    alone, count, shared = defaultdict(set), defaultdict(set), defaultdict(set)
    for part in PARTS:
        held = defaultdict(set)
        for p in table(HERE.parent / part / "places.csv"):
            held[p["count"], p["unit"]].add(p["region_id"])
        for r in table(HERE.parent / part / "counts.csv"):
            for region in held[r["count"], r["unit"]]:
                shared[region].add(int(r["year"]))
                if len(held[r["count"], r["unit"]]) == 1:
                    alone[region].add(int(r["year"]))
                    if r["kind"] == "count":
                        count[region].add(int(r["year"]))
    for name, first, last in (("1850", 1845, 1872), ("1900", 1876, 1920), ("1950", 1926, 1975), ("2000", 2000, 2003), ("2020", 2018, 2022)):
        n = [sum(any(first <= y <= last for y in have[r]) for r in state) for have in (shared, alone, count)]
        missing = Counter(state[r] for r in state if not any(first <= y <= last for y in shared[r]))
        print(f"near {name} ({first} to {last}): {n[0]} regions with a number, {n[1]} with one of their own, {n[2]} with a count of their own. Without any: {dict(missing.most_common())}")


def misses(pairs):
    m = sorted((abs(g / n - 1), r) for r, n, g in pairs)
    return f"{len(m)} regions, in the middle {statistics.median(x for x, _ in m):.1%} off, {sum(x < .1 for x, _ in m) / len(m):.0%} less than 10 % off, all together {sum(g for *_, g in pairs) / sum(n for _, n, _ in pairs) - 1:+.1%}"


def whole_lands(people):
    """the lands that only the grid fills: all their regions together beside the last census"""
    for r in table(HERE / "printed/last_censuses.csv"):
        ours = sum(int(n[f"provinces_{r['grid']}"]) for region, n in people.items() if region.startswith(r["regions"] + ":"))
        print(f"{r['land']}: grid of {r['grid']} {ours:,} people, census of {r['year']} {int(r['people']):,}, {ours / int(r['people']) - 1:+.1%}")


def main(args):
    counts, people = all_counts(), {r["region_id"]: r for r in table(HERE / "people.csv")}
    state = {r["region_id"]: r["state_today"] for r in table(OPEN / "regions.csv")}
    grids = [("GHS-POP", 2000, "2000"), ("GHS-POP", 2020, "2020")]
    for path in (a for a in args if a.endswith(".csv")):
        grids.append(("WorldPop", 2020, "2020w"))
        for r in table(path):
            people[r["region_id"]].update({k: n for k, n in r.items() if k.endswith("w")})
    for name, near, column in grids:
        pairs = []
        for region, numbers in counts.items():
            found = [(abs(y - near), n) for y, n, kind, _ in numbers if kind == "count" and abs(y - near) <= 2]
            if found and region not in CUT:
                r = people[region]
                pairs.append((region, min(found)[1], int(r[f"provinces_{column}"] if r[f"provinces_{column}"] and not region.startswith(("TUR:Istanbul", "TUR:Çanakkale")) else r[f"cells_{column}"])))
        print(f"{name} {near} beside counts:", misses(pairs))
        for land in ("Russia", "Turkey", "Japan"):
            print(f"   {land}:", misses([p for p in pairs if state[p[0]] == land]))
    pairs = [(region, n, int(people[region]["provinces_1975"])) for region, numbers in counts.items() for y, n, kind, part in numbers
             if y == 1974 and part == "." and people[region]["provinces_1975"] and region not in CUT and region[:3] != "KOR"]
    print("GHS-POP 1975 beside the Soviet estimate for 1974:", misses(pairs))

    whole_lands(people)
    coverage(state)
    map_1800 = {r["region_id"]: float(r["people"]) for r in table(OPEN / "estimates.csv") if r["year"] == "1800"}
    rows = []
    for region, numbers in sorted(counts.items()):
        for i, (y, n, kind, part) in enumerate(numbers):
            if part == "rest":
                before = [x for x in numbers[:i] if x[0] < y]
                b = before[-1] if before else None
                rows.append([region, y, n, kind, b[0] if b else "", b[1] if b else "", f"{100 * ((n / b[1]) ** (1 / (y - b[0])) - 1):.2f}" if b else "", round(map_1800[region]), f"{n / map_1800[region]:.2f}"])
    print("fastest growth and loss per year since the number before:")
    known = sorted((float(r[6]), r[0], r[4], r[5], r[1], r[2]) for r in rows if r[6] and r[2] > 5000)
    for r in known[:8] + known[-8:]:
        print("  ", *r)
    if "--write" in args:
        with open(HERE / "compared.csv", "w", encoding="utf-8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([["region_id", "year", "people", "kind", "year_before", "people_before", "growth_percent", "map_1800", "times"], *rows])


if __name__ == "__main__":
    main(sys.argv[1:])
