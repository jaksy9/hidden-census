"""How far is HANZE 2 from printed censuses?

  python research/timespan/counts/hanze/compare.py                                              only the regions around 1900
  python research/timespan/counts/hanze/compare.py WPP2024_TotalPopulationBySex.csv.gz --write  the countries too, and saves compared.csv and odd_1800.csv

Regions: printed_1900.csv, copied from the Encyclopaedia Britannica of 1911 (free of rights by age), and Sweden from ../censuses/. France 1901 is the middle of 1896
and 1906. Countries: World Population Prospects 2024, United Nations, CC BY 3.0 IGO, https://population.un.org/wpp/.
odd_1800.csv: every region whose people of 1870 (HANZE, Sweden from ../censuses/) are at least 2.5 times those of our map in 1800, or at most three quarters of them.
"""
import csv
import gzip
import statistics
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
NAMES = {"FRA": "France", "ITA": "Italy", "NLD": "Netherlands", "NOR": "Norway", "ESP": "Spain", "AUT": "Austria", "SCO": "Scotland", "WAL": "Wales"}
NOT_WHOLE = {"ESP": "without the Canary Islands and Ceuta", "SCO": "", "WAL": "", "IRL": ""}


def read(name):
    return list(csv.DictReader(open(HERE / name, encoding="utf-8")))


def odd(parts_of):
    with open(HERE.parents[3] / "open_map" / "estimates.csv", encoding="utf-8") as f:
        old = {r["region_id"]: float(r["people"]) for r in csv.DictReader(f) if r["year"] == "1800"}
    rows, found = [], [(parts_of[r["count"], r["unit"]], int(r["number"])) for r in read("counts.csv") if r["year"] == "1870"]
    sweden = defaultdict(int)
    for r in read("../censuses/printed/sweden.csv"):
        if r["year"] == "1870" and r["region_id"]:
            sweden[r["region_id"]] += int(r["people"])
    for regions, n in found + [({region: 1}, n) for region, n in sweden.items()]:
        before = sum(old[r] * part for r, part in regions.items())
        if n >= 2.5 * before or n <= 0.75 * before:
            rows.append(["; ".join(sorted(regions)), round(before), n, f"{n / before:.2f}"])
    return [["region_id", "map_1800", "count_1870", "times"]] + sorted(rows, key=lambda r: -float(r[3]))


def main(args):
    placed = defaultdict(set)
    parts_of = defaultdict(dict)
    for r in read("places.csv"):
        parts_of[r["count"], r["unit"]][r["region_id"]] = float(r["part"])
        if float(r["part"]) >= .5:      # smaller ones are pieces that a unit takes from a neighbour
            placed[r["count"], r["unit"]].add(r["region_id"])
    ours = defaultdict(list)
    for r in read("counts.csv"):
        ours[int(r["year"])].append((placed[r["count"], r["unit"]], int(r["number"])))
    out = [["what", "year", "ours", "other", "difference_percent", "source"]]
    by_land = defaultdict(list)
    for r in read("printed_1900.csv"):
        want = set(r["region_id"].split("; "))
        parts = [(regions, n) for regions, n in ours[1900] if regions & want]
        if set().union(*(p for p, _ in parts)) != want or any(not p <= want for p, _ in parts):
            raise SystemExit(f"{r['printed_as']}: the regions do not fit")
        n, other = sum(n for _, n in parts), int(r["people"])
        by_land[r["country"]].append(100 * (n / other - 1))
        out.append([f"{NAMES[r['country']]}: {r['printed_as']}", f"1900, printed {r['year']}", n, other, f"{100 * (n / other - 1):.1f}", "Encyclopaedia Britannica 1911"])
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
            with open(HERE / "odd_1800.csv", "w", encoding="utf-8", newline="") as f:
                csv.writer(f, lineterminator="\n").writerows(odd(parts_of))


if __name__ == "__main__":
    main(sys.argv[1:])
