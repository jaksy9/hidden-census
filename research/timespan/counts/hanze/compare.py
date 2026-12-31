"""How far is HANZE 2 from printed censuses?

  python research/timespan/counts/hanze/compare.py                                              only the regions around 1900
  python research/timespan/counts/hanze/compare.py WPP2024_TotalPopulationBySex.csv.gz --write  the countries too, and saves compared.csv

Regions: printed_1900.csv, copied from the Encyclopaedia Britannica of 1911 (free of rights by age). France 1901 is the middle of 1896
and 1906. Countries: World Population Prospects 2024, United Nations, CC BY 3.0 IGO, https://population.un.org/wpp/.
"""
import csv
import gzip
import statistics
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
NAMES = {"FRA": "France", "ITA": "Italy", "NLD": "Netherlands", "NOR": "Norway"}
NOT_WHOLE = {"ESP": "without the Canary Islands and Ceuta", "SCO": "", "WAL": "", "IRL": ""}


def read(name):
    return list(csv.DictReader(open(HERE / name, encoding="utf-8")))


def main(args):
    placed = defaultdict(set)
    for r in read("places.csv"):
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


if __name__ == "__main__":
    main(sys.argv[1:])
