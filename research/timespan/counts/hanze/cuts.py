"""Where a unit of HANZE 2 reaches into a neighbour region of our map, and which part of that region's people it holds.

  python research/timespan/counts/hanze/cuts.py SHAPES HYDE           writes cuts.csv, which make.py uses
  python research/timespan/counts/hanze/cuts.py SHAPES HYDE --check   says only whether it is up to date

Some of our regions have older borders than the units: Heby lies in Västmanland on our map and in Uppsala in HANZE.
SHAPES: a folder with the provinces of today of the countries below (geoBoundaries, open licences, see LANDS).
HYDE: a folder with popc_1890.npz and so on (HYDE 3.2.1, CC BY 3.0). Its pattern says how many people live in the piece.
The countries were found by laying the borders of NUTS 2010 from Eurostat over our cells: in all others that they show the
pieces are smaller, about 5 % at most. Those borders have terms of their own, so no number here is made from them.
Needs numpy and shapely.
"""
import csv
import gzip
import io
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import shapely
from shapely.geometry import shape

HERE = Path(__file__).parent
OPEN = HERE.parents[3] / "open_map"
LANDS = {"HRV": "CC BY 4.0", "LTU": "CC BY 4.0", "SWE": "CC BY 3.0", "HUN": "CC BY 4.0", "BGR": "public domain"}
YEARS = {1870: 1890, 1900: 1900, 1930: 1950, 1950: 1950, 1960: 1950, 2000: 2000, 2020: 2015}      # year of the count: year of HYDE
SMALL = 0.05        # a piece counts if it holds this part of the people of one of the two regions in some year
CELLS = 2           # and if so many cells lie in the other unit as a whole, because the edge of a cell says little


def main(shapes, hyde, check):
    cells = defaultdict(list)
    with gzip.open(OPEN / "cells.csv.gz", "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["region_id"][:3] in LANDS:
                cells[r["region_id"][:3]] += [(int(r["row"]), c, r["region_id"]) for c in range(int(r["first_col"]), int(r["last_col"]) + 1)]
    people = {y: np.load(Path(hyde) / f"popc_{y}.npz")["g"] for y in set(YEARS.values())}
    out = [["region_id", "counted_in", "square_km"] + [f"part_{y}" for y in YEARS]]
    for land in sorted(LANDS):
        rows, cols = np.array([c[0] for c in cells[land]]), np.array([c[1] for c in cells[land]])
        ids = np.array([c[2] for c in cells[land]])
        third = (np.arange(3) + .5) / 3
        lon = -180 + (cols[:, None, None] + third[None, None, :]) / 12
        lat = 90 - (rows[:, None, None] + third[None, :, None]) / 12
        lon, lat = (np.broadcast_to(a, (len(ids), 3, 3)).reshape(-1) for a in (lon, lat))
        features = json.loads(next(Path(shapes).glob(f"*{land}*ADM1*json")).read_text(encoding="utf-8"))["features"]
        inside = np.array([shapely.contains_xy(shapely.make_valid(shape(f["geometry"])), lon, lat).reshape(-1, 9).sum(1) for f in features])
        # a unit belongs to the region that has most of its cells
        home = []
        for f, n in zip(features, inside):
            most = Counter(ids[n >= 5]).most_common(1)
            home.append(most[0][0])
            print(f["properties"]["shapeName"], "->", home[-1])
        home = np.array(home)
        of = np.array([home[k] if n >= 5 else "" for k, n in zip(inside.argmax(0), inside.max(0))])
        whole = inside.max(0) == 9
        km2 = np.cos(np.radians(90 - (rows + .5) / 12)) * (111.32 / 12) ** 2
        weight = {y: np.maximum(np.nan_to_num(people[h][rows, cols]), 0) for y, h in YEARS.items()}
        for a in sorted(set(ids)):
            for b in sorted(set(of[(ids == a) & (of != a)]) - {""}):
                piece = (ids == a) & (of == b)
                core = {(r, c) for r, c in zip(rows[piece & whole], cols[piece & whole])}
                near = np.array([any((r + i, c + j) in core for i in (-1, 0, 1) for j in (-1, 0, 1)) for r, c in zip(rows, cols)])
                piece &= near
                parts = [w[piece].sum() / w[ids == a].sum() for w in weight.values()]
                theirs = [w[piece].sum() / w[ids == b].sum() for w in weight.values()]
                if len(core) >= CELLS and max(parts + theirs) >= SMALL:
                    out.append([a, b, round(km2[piece].sum())] + [f"{p:.3f}" for p in parts])
    text = io.StringIO()
    csv.writer(text, lineterminator="\n").writerows(out)
    if not check:
        (HERE / "cuts.csv").write_text(text.getvalue(), encoding="utf-8")
    elif (HERE / "cuts.csv").read_text(encoding="utf-8") != text.getvalue():
        raise SystemExit("not up to date: cuts.csv")
    print(len(out) - 1, "pieces")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], "--check" in sys.argv)
