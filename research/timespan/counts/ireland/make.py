"""The people of Ireland by county, from the statistics office.

  python research/timespan/counts/ireland/make.py           works out counts.csv and places.csv from fy001.csv
  python research/timespan/counts/ireland/make.py --check   says only whether they are up to date

fy001.csv is the part "both sexes" of table FY001, Population at Each Census, Central Statistics Office, CC BY 4.0,
https://data.cso.ie/table/FY001, read on 31 December 2026. The row "State" is the printed total.
"""
import csv
import io
import sys
from pathlib import Path

HERE = Path(__file__).parent
YEARS = [1851, 1901, 1951, 2002, 2022]      # the censuses nearest to the years of the map
SEVERAL = {"Dublin": ["Dublin", "Dún Laoghaire–Rathdown", "Fingal", "South Dublin"], "Tipperary": ["North Tipperary", "South Tipperary"]}


def main(check):
    rows = list(csv.DictReader(open(HERE / "fy001.csv", encoding="utf-8")))
    counts, places = [["country", "count", "year", "unit", "number", "counted", "kind", "source_id"]], [["country", "count", "unit", "region_id", "part"]]
    for year in YEARS:
        mine = {r["county"]: int(r["people"]) for r in rows if int(r["year"]) == year}
        if len(mine) != 27 or sum(mine.values()) != 2 * mine["State"]:
            raise SystemExit(f"{year}: the counties do not add up to the State")
        for county, number in sorted(mine.items()):
            if county != "State":
                counts.append(["Ireland", f"Ireland {year}", year, county, number, "people", "count", "cso_fy001"])
                places += [["Ireland", f"Ireland {year}", county, "IRL:" + r, 1] for r in SEVERAL.get(county, [county])]
    for name, table in (("counts.csv", counts), ("places.csv", places)):
        text = io.StringIO()
        csv.writer(text, lineterminator="\n").writerows(table)
        if not check:
            (HERE / name).write_text(text.getvalue(), encoding="utf-8")
        elif (HERE / name).read_text(encoding="utf-8") != text.getvalue():
            raise SystemExit("not up to date: " + name)
    print(f"{len(counts) - 1} numbers, every year adds up to the printed State")


if __name__ == "__main__":
    main("--check" in sys.argv)
