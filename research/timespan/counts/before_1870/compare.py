"""Do the counts before 1870 fit to other ones?

  python research/timespan/counts/before_1870/compare.py           prints both comparisons
  python research/timespan/counts/before_1870/compare.py --write   also saves compared.csv
  python research/timespan/counts/before_1870/compare.py --1805    how far the old maps would move the counts of 1805 behind our map of 1800

1. The division by the old maps (../old_maps.py), and by the towns alone as before (divide.py), beside the statistics offices of Croatia and Slovenia, which have moved
   the census of 1857 to the counties of today. Only counties without land of the Military Frontier. Then the same ways beside 1870.
2. Every number beside HANZE 2 in 1870 and our map of 1800. Units that share a region are compared together. compared.csv:
   regions, year, people, people_1870 (empty where HANZE rests on no count), growth_percent (per year), map_1800, times.
"""
import csv
import statistics
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import shares  # noqa: E402

COUNTIES = {"HRV:Krapinsko-Zagorska": ["Krapinsko-zagorska"], "HRV:Varaždinska": ["Varaždinska", "Međimurska"], "HRV:Istarska": ["Istarska"], "HRV:Šibensko-Kninska": ["Šibensko-kninska"],
            "HRV:Splitsko-Dalmatinska": ["Splitsko-dalmatinska"], "HRV:Dubrovacko-Neretvanska": ["Dubrovačko-neretvanska"]}


def read(name):
    return list(csv.DictReader(open(HERE / name, encoding="utf-8")))


def totals():
    """{way: {region: people of 1857}}: by the old maps, and the ways of divided.csv: by_town, by_cells, and what we took before (mostly their middle)"""
    people = {(r["land"], r["kreis"], r["district"]): int(r["people"]) for r in read("printed/austria_1857.csv")}
    found = {way: defaultdict(float) for way in ("maps", "by_town", "by_cells", "before")}
    for r in shares.austria_1857():
        found["maps"][r["region_id"]] += people[r["land"], r["kreis"], r["unit"]] * float(r["part"])
    for r in read("divided.csv"):
        if r["land"] != "Prussia":
            for way, column in ("by_town", "by_town"), ("by_cells", "by_cells"), ("before", "part"):
                found[way][r["region_id"]] += people[r["land"], r["kreis"], r["unit"]] * float(r[column])
    return found


def ways(found):
    office = {r["county"]: int(r["1857"]) for r in read("printed/croatia_1857.csv")}
    right = {region: sum(office[c] for c in names) for region, names in COUNTIES.items()}
    right["SVN:all"] = int(next(r["people"] for r in read("printed/slovenia.csv") if r["year"] == "1857"))
    for region, n in right.items():
        print(f"{region:28}{n:>10,}  " + "  ".join(f"{way} {100 * (sums[region] / n - 1):+.1f} %" for way, sums in found.items()))
    print("mean miss: " + ", ".join(f"{way} {statistics.mean(abs(sums[r] / n - 1) for r, n in right.items()):.1%}" for way, sums in found.items()))


def ways_1870(found):
    """The same ways beside HANZE 2 in 1870 in Austria, Czechia and Hungary: how far is a region from the growth of its country?"""
    later = {next(iter(parts)): n for _, n, parts in table("../hanze/", lambda c: c == "HANZE 2, 1870").values() if len(parts) == 1 and set(parts.values()) == {1}}
    hlucin = next(int(r["number"]) for r in read("counts.csv") if (r["count"], r["unit"]) == ("Prussia 1849", "CZE:Moravskoslezský"))
    for sums in found.values():
        sums["CZE:Moravskoslezský"] += hlucin                   # Prussian until 1920, HANZE has it with the rest
    for land in ("AUT", "CZE", "HUN"):
        line = []
        for way, sums in found.items():
            regions = [r for r in later if r[:3] == land and sums[r]]
            growth = sum(later[r] for r in regions) / sum(sums[r] for r in regions)
            off = [abs(later[r] / sums[r] / growth - 1) for r in regions]
            line.append(f"{way} {statistics.mean(off):.1%} (most {max(off):.0%})")
        print(f"{land}, {len(regions)} regions, mean distance from the growth of all: " + ", ".join(line))


def table(folder, wanted):
    parts, numbers = defaultdict(dict), {}
    for r in read(folder + "places.csv"):
        parts[r["count"], r["unit"]][r["region_id"]] = float(r["part"])
    for r in read(folder + "counts.csv"):
        if wanted(r["count"]):
            numbers[r["count"], r["unit"]] = int(r["year"]), int(r["number"]), parts[r["count"], r["unit"]]
    return numbers


def groups():
    ours, later = table("", lambda c: True), table("../hanze/", lambda c: c == "HANZE 2, 1870")
    with open(HERE.parents[3] / "open_map" / "estimates.csv", encoding="utf-8") as f:
        map_1800 = {r["region_id"]: float(r["people"]) for r in csv.DictReader(f) if r["year"] == "1800"}
    top = {}

    def find(x):
        while top.setdefault(x, x) != x:
            x = top[x]
        return x

    ids = {r for _, _, parts in ours.values() for r in parts}
    later = {k: v for k, v in later.items() if ids & set(v[2])}
    for k, (_, _, parts) in [*ours.items(), *later.items()]:
        for r in parts:
            top[find(k)] = find(r)
    together = defaultdict(lambda: ([], [], set()))
    for i, units in enumerate((ours, later)):
        for k, v in units.items():
            together[find(k)][i].append(v)
            together[find(k)][2].update(v[2])
    rows = [["regions", "year", "people", "people_1870", "growth_percent", "map_1800", "times"]]
    for mine, theirs, regions in sorted(together.values(), key=lambda g: min(g[2])):
        n = sum(v[1] for v in mine)
        year = sum(v[0] * v[1] for v in mine) / n
        before = sum(map_1800[r] * p for v in mine for r, p in v[2].items())
        # both must hold the same people, or their growth means nothing
        same = theirs and all(abs(sum(v[2].get(r, 0) for v in mine) - sum(v[2].get(r, 0) for v in theirs)) < .06 for r in regions)
        m = sum(v[1] for v in theirs) if same else ""
        rows.append(["; ".join(sorted(regions)), round(year), n, m, f"{100 * ((m / n) ** (1 / (1870 - year)) - 1):.1f}" if m else "", round(before), f"{n / before:.2f}"])
    return rows


def in_1805():
    """research/atlas/habsburg_1805.py divides the lands of 1805 by divided.csv. What if it took the old maps? Nothing is saved."""
    sys.path.insert(0, str(HERE.parents[2] / "atlas"))
    import habsburg_1805
    now, read_rows = habsburg_1805.units(habsburg_1805.counties_1805()), habsburg_1805.rows
    habsburg_1805.rows = lambda path: shares.austria_1857() if Path(path).name == "divided.csv" else read_rows(path)
    new = habsburg_1805.units(habsburg_1805.counties_1805())
    moved = sorted(((new[c][r][0] / now[c][r][0] - 1, r) for c in now for r in now[c] if r in new[c]), key=lambda m: -abs(m[0]))
    print(f"{len(moved)} regions, {sum(abs(m) > .05 for m, _ in moved)} move by more than 5 %, {sum(abs(m) > .1 for m, _ in moved)} by more than a tenth")
    for m, r in moved[:12]:
        print(f"{m:+.1%} {r}")


def main(args):
    if "--1805" in args:
        return in_1805()
    found = totals()
    ways(found)
    ways_1870(found)
    rows = groups()
    grown = [r for r in rows[1:] if r[4]]
    print(f"{len(rows) - 1} groups of regions, {len(grown)} with a number of 1870. Growth per year: middle {statistics.median(float(r[4]) for r in grown):+.1f} %")
    for r in sorted(grown, key=lambda r: float(r[4])):
        if not -.75 < float(r[4]) < 1.75:
            print(f"  {r[4]:>5} %  {r[0]}: {r[2]:,} in {r[1]}, {r[3]:,} in 1870")
    if "--write" in args:
        with open(HERE / "compared.csv", "w", encoding="utf-8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(rows)


if __name__ == "__main__":
    main(sys.argv[1:])
