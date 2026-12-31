"""Which part of the people of each Portuguese district lives in each unit of HANZE 2.

  python research/timespan/counts/hanze/portugal.py HANZE UNITS SHAPES HYDE           writes portugal.csv, which make.py uses
  python research/timespan/counts/hanze/portugal.py HANZE UNITS SHAPES HYDE --check   says only whether it is up to date

Our regions are the 18 districts of the mainland, HANZE has 28 NUTS 3 regions of 2010. Both are made of the same 278 municipalities.
HANZE:  NUTS3_database_population_land_use.xlsx, CC BY 4.0
UNITS:  EU-27_2010.xlsx of Eurostat, which municipality lies in which NUTS 3 region of 2010, CC BY 4.0
SHAPES: the municipalities of today from geoBoundaries, CC BY 4.0
HYDE:   a folder with popc_1950.npz and so on (HYDE 3.2.1, CC BY 3.0). Its pattern says how many people live in each municipality
Test: `divided_1900` are HANZE's numbers of 1900 divided in the same way, to be compared with the printed census (compare.py).
Needs numpy, openpyxl and shapely.
"""
import csv
import io
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import openpyxl
import shapely
from shapely.geometry import shape

HERE = Path(__file__).parent
YEARS = {1900: 1900, 1950: 1950, 2000: 2000, 2020: 2015}      # year of the count: year of HYDE
FINE = 6            # each cell of HYDE is looked at in so many times so many points


def main(hanze, units, shapes, hyde, check):
    unit_of = defaultdict(set)
    for r in openpyxl.load_workbook(units, read_only=True)["PT"].iter_rows(min_row=2, values_only=True):
        if r[0] and r[0].startswith("PT1"):
            unit_of[r[1]].add(r[0])
    towns = [f for f in json.loads(Path(shapes).read_text(encoding="utf-8"))["features"] if f["properties"]["source_shapeID"] in unit_of]
    if len(towns) != 278 or len(unit_of) != 278 or any(len(u) != 1 for u in unit_of.values()):
        raise SystemExit("not every municipality lies in one unit")
    unit = [next(iter(unit_of[f["properties"]["source_shapeID"]])) for f in towns]
    district = [f["properties"]["ADM1_NAME"] for f in towns]

    row, col = (a.ravel() for a in np.meshgrid(np.arange(570, 642), np.arange(2040, 2090), indexing="ij"))     # 36.5 to 42.5 north, 10 to 5.8 west
    step = (np.arange(FINE) + .5) / FINE
    lon = np.broadcast_to(-180 + (col[:, None, None] + step[None, None, :]) / 12, (len(col), FINE, FINE)).ravel()
    lat = np.broadcast_to(90 - (row[:, None, None] + step[None, :, None]) / 12, (len(row), FINE, FINE)).ravel()
    inside = np.array([shapely.contains_xy(shapely.make_valid(shape(f["geometry"])), lon, lat).reshape(-1, FINE * FINE).sum(1) for f in towns], float)
    share = np.divide(inside, inside.sum(0), where=inside.sum(0) > 0, out=np.zeros_like(inside))
    people = {}
    for year, h in YEARS.items():
        grid = np.load(Path(hyde) / f"popc_{h}.npz")["g"]
        people[year] = (share * np.maximum(np.nan_to_num(grid[row, col]), 0)).sum(1)

    rows = openpyxl.load_workbook(hanze, read_only=True, data_only=True)["Population"].iter_rows(values_only=True)
    head = list(next(rows))
    table = {r[0]: (r[1], {y: r[head.index(y)] * 1000 for y in YEARS}) for r in rows if str(r[0]).startswith("PT1")}
    if set(table) != set(unit):
        raise SystemExit("the units of HANZE are not those of Eurostat")
    in_unit, in_both = defaultdict(Counter), defaultdict(Counter)
    for u, d, *n in zip(unit, district, *(people[y] for y in YEARS)):
        for y, k in zip(YEARS, n):
            in_unit[y][u] += k
            in_both[y][u, d] += k
    # the people of a district: what it gets from each unit when the unit is divided by HYDE
    gets = {y: {(u, d): table[u][1][y] * n / in_unit[y][u] for (u, d), n in in_both[y].items()} for y in YEARS}
    whole = {y: Counter() for y in YEARS}
    for y in YEARS:
        for (u, d), n in gets[y].items():
            whole[y][d] += n
    out = [["code", "unit", "region_id", "part_1950", "part_2000", "part_2020", "divided_1900"]]
    for u, d in sorted(gets[1950]):
        out.append([u, table[u][0], "PRT:" + d, *(round(gets[y][u, d] / whole[y][d], 4) for y in (1950, 2000, 2020)), round(gets[1900][u, d])])
    text = io.StringIO()
    csv.writer(text, lineterminator="\n").writerows(out)
    if not check:
        (HERE / "portugal.csv").write_text(text.getvalue(), encoding="utf-8")
    elif (HERE / "portugal.csv").read_text(encoding="utf-8") != text.getvalue():
        raise SystemExit("not up to date: portugal.csv")
    print(f"{len(table)} units, {len(set(district))} districts, {len(out) - 1} pieces")


if __name__ == "__main__":
    main(*sys.argv[1:5], "--check" in sys.argv)
