"""How far is HANZE 2 from printed censuses?

  python research/timespan/counts/hanze/compare.py                                              only the regions around 1900
  python research/timespan/counts/hanze/compare.py WPP2024_TotalPopulationBySex.csv.gz --write  the countries too, and saves compared.csv and odd_1800.csv
  python research/timespan/counts/hanze/compare.py --odd                                        saves only odd_1800.csv

Regions: printed_1900.csv, copied from the Encyclopaedia Britannica of 1911 (free of rights by age), and Sweden and Portugal from ../censuses/. France 1901 is the
middle of 1896 and 1906. For Scotland, Wales, Sweden and Portugal in 1900 we did not take HANZE's numbers; the comparison shows why, and for Portugal how well
portugal.py divides them. Countries: World Population Prospects 2024, United Nations, CC BY 3.0 IGO, https://population.un.org/wpp/.
odd_1800.csv: every region whose people in the first count after 1850 are at least 2.5 times those of our map in 1800, or at most three quarters of them.
That count is of 1845 to 1861 (../before_1870/, Great Britain, Ireland, Sweden), 1864 (Portugal), or 1870 (HANZE) where we have none before, or of 1881 to 1907 in the south-east (../eastern_1900/). Those of after 1875 stand here
when they are at least 4 times those of 1800, or no more than them. "(9 %)" behind a region: only this part of its people was counted. "not taken": HANZE's estimates for parts of the old counties of Scotland and Wales.
"""
import csv
import gzip
import statistics
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAMES = {"FRA": "France", "ITA": "Italy", "NLD": "Netherlands", "NOR": "Norway", "ESP": "Spain", "AUT": "Austria", "SCO": "Scotland", "WAL": "Wales"}
NOT_WHOLE = {"ESP": "without the Canary Islands and Ceuta", "PRT": "without Madeira and the Azores", "IRL": "only Northern Ireland"}
FIRST = {"England and Wales 1851", "Scotland 1851", "Ireland 1851", "Portugal 1864", "Sweden 1850"}


def read(name):
    return list(csv.DictReader(open(HERE / name, encoding="utf-8")))


def odd(parts_of):
    with open(HERE.parents[3] / "open_map" / "estimates.csv", encoding="utf-8") as f:
        old = {r["region_id"]: float(r["people"]) for r in csv.DictReader(f) if r["year"] == "1800"}
    first = defaultdict(dict)
    for r in read("../before_1870/places.csv"):
        first[r["count"], r["unit"]][r["region_id"]] = float(r["part"])
    early = {region for regions in first.values() for region in regions}
    rows, found = [], [(int(r["year"]), first[r["count"], r["unit"]], int(r["number"])) for r in read("../before_1870/counts.csv")]
    found += [(1870, parts_of[r["count"], r["unit"]], int(r["number"])) for r in read("counts.csv")
              if r["year"] == "1870" and not early.issuperset(parts_of[r["count"], r["unit"]])]
    found += [("1870, not taken", {x: 1 for x in r["region_id"].split("; ")}, int(r["number"])) for r in read("replaced.csv")
              if r["year"] == "1870" and r["region_id"][:3] in ("SCO", "WAL")]
    for r in read("../censuses/places.csv"):
        if r["count"] in FIRST:
            first[r["count"], r["unit"]][r["region_id"]] = float(r["part"])
    found += [(int(r["year"]), first[r["count"], r["unit"]], int(r["number"])) for r in read("../censuses/counts.csv") if r["count"] in FIRST]
    early |= {region for _, regions, _ in found for region in regions}
    for r in read("../eastern_1900/places.csv"):
        first[r["count"], r["unit"]][r["region_id"]] = float(r["part"])
    for r in sorted(read("../eastern_1900/counts.csv"), key=lambda r: int(r["year"])):
        regions = first[r["count"], r["unit"]]
        if not early.issuperset(regions):
            found.append((int(r["year"]), regions, int(r["number"])))
            early |= set(regions)
    for year, regions, n in found:
        before = sum(old[r] * part for r, part in regions.items())
        late = isinstance(year, int) and year > 1875                # a hundred years after 1800 more growth is normal
        if n >= (4 if late else 2.5) * before or n <= (1 if late else 0.75) * before:
            names = [r if part > .995 else f"{r} ({100 * part:.0f} %)" for r, part in sorted(regions.items()) if part >= .01]
            rows.append(["; ".join(names), round(before), year, n, f"{n / before:.2f}"])
    return [["region_id", "map_1800", "year", "count", "times"]] + sorted(rows, key=lambda r: -float(r[4]))


def main(args):
    placed = defaultdict(set)
    parts_of = defaultdict(dict)
    for r in read("places.csv"):
        parts_of[r["count"], r["unit"]][r["region_id"]] = float(r["part"])
        if float(r["part"]) >= .5 or r["country"] == "Portugal":      # smaller ones are pieces that a unit takes from a neighbour
            placed[r["count"], r["unit"]].add(r["region_id"])
    ours = defaultdict(list)
    for r in read("counts.csv"):
        ours[int(r["year"])].append((placed[r["count"], r["unit"]], int(r["number"])))
    for r in read("replaced.csv"):          # not taken, but compared
        if r["region_id"][:3] in ("SCO", "WAL"):
            ours[int(r["year"])].append((set(r["region_id"].split("; ")), int(r["number"])))
    out = [["what", "year", "ours", "other", "difference_percent", "source"]]
    by_land = defaultdict(list)
    for r in read("printed_1900.csv"):
        want = set(r["region_id"].split("; "))
        parts = [(regions, n) for regions, n in ours[1900] if regions & want]
        if set().union(*(p for p, _ in parts)) != want or any(not p <= want for p, _ in parts):
            raise SystemExit(f"{r['printed_as']}: the regions do not fit")
        n, other = sum(n for _, n in parts), int(r["people"])
        by_land[r["country"]].append(100 * (n / other - 1))
        taken = "" if r["country"] not in ("SCO", "WAL") else ", not taken"
        out.append([f"{NAMES[r['country']]}: {r['printed_as']}", f"1900, printed {r['year']}{taken}", n, other, f"{100 * (n / other - 1):.1f}", "Encyclopaedia Britannica 1911"])
    for land, d in by_land.items():
        print(f"{NAMES[land]}: {len(d)} regions, middle {statistics.median(d):+.1f} %, from {min(d):+.1f} % to {max(d):+.1f} %")
    # Sweden: HANZE's numbers, which we did not take, beside the counties of the statistics office
    printed = defaultdict(int)
    for r in read("../censuses/printed/sweden.csv"):
        printed[r["year"], r["region_id"]] += int(r["people"])
    for year in ("1870", "1900", "1950"):
        d = []
        for r in read("replaced.csv"):
            if r["year"] == year and r["region_id"].startswith("SWE:"):
                n, other = int(r["number"]), printed[year, r["region_id"]]
                d.append((100 * (n / other - 1), r["region_id"][4:]))
                out.append([f"Sweden: {r['region_id'][4:]}", f"{year}, not taken", n, other, f"{d[-1][0]:.1f}", "Historisk statistik för Sverige 1"])
        print(f"Sweden {year}: {len(d)} regions, middle {statistics.median(d)[0]:+.1f} %, from {min(d)[0]:+.1f} % ({min(d)[1]}) to {max(d)[0]:+.1f} % ({max(d)[1]})")
    # Portugal: HANZE's units of 1900, divided between the districts like those of 1950 to 2020
    divided, d = defaultdict(int), []
    for r in read("portugal.csv"):
        divided[r["region_id"][4:].replace("Setúbal", "Lisboa")] += int(r["divided_1900"])
    for r in read("../censuses/printed/portugal_1911.csv")[:-1]:
        n, other = divided[r["district"]], int(r["1900"])
        d.append((100 * (n / other - 1), r["district"]))
        out.append([f"Portugal: {r['district']}", "1900, not taken", n, other, f"{d[-1][0]:.1f}", "Censo da população de Portugal 1911"])
    print(f"Portugal 1900: {len(d)} districts, middle {statistics.median(d)[0]:+.1f} %, from {min(d)[0]:+.1f} % ({min(d)[1]}) to {max(d)[0]:+.1f} % ({max(d)[1]})")
    paths = [a for a in args if not a.startswith("--")]
    if paths:
        un = {}
        with gzip.open(paths[0], "rt", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if r["Variant"] == "Medium" and r["ISO3_code"] and r["Time"] in ("1950", "1960", "2000", "2020"):
                    un[{"XKX": "KOS"}.get(r["ISO3_code"], r["ISO3_code"]), int(r["Time"])] = (r["Location"], float(r["PopTotal"]) * 1000)
        for year in (1950, 1960, 2000, 2020):
            land = defaultdict(int)
            for regions, n in ours[year]:
                code = min(regions)[:3]
                if code in ("SCO", "WAL"):
                    continue
                land["FIN" if code == "ALD" else code] += n
            for code, n in sorted(land.items()):
                if code not in NOT_WHOLE:
                    name, other = un[code, year]
                    out.append([name, year, n, round(other), f"{100 * (n / other - 1):.1f}", "United Nations 2024"])
        rows = [r for r in out if r[-1].startswith("United")]
        print(f"{len(rows)} totals of countries, {sum(abs(float(r[4])) <= 2 for r in rows)} within 2 %. More than 4 % off: "
              + ", ".join(f"{r[0]} {r[1]} {r[4]}" for r in rows if abs(float(r[4])) > 4))
        if "--write" in args:
            with open(HERE / "compared.csv", "w", encoding="utf-8", newline="") as f:
                csv.writer(f, lineterminator="\n").writerows(out)
    if "--write" in args or "--odd" in args:
        with open(HERE / "odd_1800.csv", "w", encoding="utf-8", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(odd(parts_of))


if __name__ == "__main__":
    main(sys.argv[1:])
