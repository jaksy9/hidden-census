"""Adds up GHS-POP, the grid of people of the European Commission, inside our regions.

  python research/timespan/counts/rest/add_up.py GRIDS SHAPES CHINA           writes people.csv, which make.py and compare.py use
  python research/timespan/counts/rest/add_up.py GRIDS SHAPES CHINA --check   says only whether it is up to date
  python research/timespan/counts/rest/add_up.py GRIDS SHAPES CHINA --worldpop FILE.csv   adds up WorldPop's grid of 2020 and saves it in FILE.csv

GRIDS: a folder with GHS_POP_E1975, E2000 and E2020_GLOBE_R2023A_4326_30ss_V1_0.tif, 0.4 GB each, CC BY 4.0,
from https://jrc-ghsl.s3.amazonaws.com/ghs-pop/r2023a/4326/30asec/ (a cell is about 1 km wide, 100 of them make a cell of our map).
For WorldPop also global_pop_2020_CN_1km_R2025A_UA_v1.tif, 0.3 GB, from
https://data.worldpop.org/GIS/Population/Global_2015_2030/R2025A/2020/0_Mosaicked/v1/1km_ua/constrained/ (its sums stay out of this repository
until its terms are clear, see README.md).
SHAPES: a folder with ne_10m_admin_1_states_provinces of Natural Earth (public domain).
CHINA: the file ground.npz with the prefectures of 1820 as small cells. These borders may not be passed on, only the sums inside them.

cells_*: all people in the cells of a region. People who live across the border of the state, or by the sea in a cell without a region,
go to the nearest region of their own state, if it is not further than 20 small cells (two cells of our map). The prefectures of China keep
their old borders, also where these reach into today's Vietnam, Laos and Myanmar, but nobody from these states is added beyond them.
Elsewhere a region counts only people of the states that have a tenth of its cells. People in the sea outside of the drawn coast have no state. Not so where our map ends
inside a province (CUT): there nobody from beyond the edge is added. And Melilla has only its people in Spain.
provinces_*: all people in the provinces of today that make up the region, with those by the sea outside of the drawn coast. Only for the
lands that need numbers from here. Where our map cuts a province (CUT), this is the whole province, and cells_* is the part that the map has.
Needs numpy, rasterio, pyshp and shapely.
"""
import csv
import gzip
import io
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import rasterio
import shapefile
from rasterio.features import rasterize
from rasterio.windows import Window, from_bounds
from shapely.geometry import shape

HERE = Path(__file__).parent
OPEN = HERE.parents[3] / "open_map"
GHS = "GHS_POP_E{}_GLOBE_R2023A_4326_30ss_V1_0.tif"
FILES = {y: GHS.format(y) for y in ("1975", "2000", "2020")}
WORLDPOP = {"2000": GHS.format("2000"), "2020w": "global_pop_2020_CN_1km_R2025A_UA_v1.tif"}
BY_PROVINCE = {"BLR": "BLR", "FRO": "FRO", "KOR": "KOR", "MDA": "MDA", "PRK": "KOR", "RUS": "RUS", "TUR": "TUR", "UKR": "UKR"}      # state of today: letters of its regions
CUT = {"RUS:Chelyabinsk", "RUS:Kalmyk", "RUS:Khanty-Mansiy", "RUS:Komi", "RUS:Krasnodar", "RUS:Stavropol'", "RUS:Sverdlovsk", "TUR:Balikesir", "TUR:Bursa", "TUR:Istanbul", "TUR:Yalova", "TUR:Çanakkale"}
SOUTH, EAST = 45.5, 60          # there our map ends in Russia
STRAITS = ("TUR:Istanbul", "TUR:Çanakkale")     # our map has the side in Europe
def around(far):
    """All steps to the small cells not further than this, the nearest first"""
    steps = [(a, b) for a in range(-far, far + 1) for b in range(-far, far + 1) if 0 < a * a + b * b <= far * far]
    return sorted(steps, key=lambda x: x[0] ** 2 + x[1] ** 2)
SMALL = 24      # the cells of China: 24 to a degree, from 54 degrees north and 73 degrees east


def our_cells():
    """The cells of the map: 5 minutes of arc, numbered from 1. 0 is no region."""
    names, grid = [""], np.zeros((2160, 4320), np.int32)
    with gzip.open(OPEN / "cells.csv.gz", "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["region_id"] not in names[-1:]:
                if r["region_id"] not in names:
                    names.append(r["region_id"])
            grid[int(r["row"]), int(r["first_col"]):int(r["last_col"]) + 1] = names.index(r["region_id"])
    return names, grid


def main(grids, shapes, china, check, files, out_file):
    names, grid = our_cells()
    number = {n: i for i, n in enumerate(names)}
    maps = {y: rasterio.open(Path(grids) / f) for y, f in files.items()}
    window = from_bounds(-32, 16.9, 146.5, 83, maps["2000"].transform).round_offsets().round_lengths()
    place = maps["2000"].window_transform(window)
    lat, lon = place.f + (np.arange(window.height) + .5) * place.e, place.c + (np.arange(window.width) + .5) * place.a
    row, col = np.floor((90 - lat) * 12).astype(int), np.floor((lon + 180) * 12).astype(int)
    fine = grid[np.ix_(row, col)]

    # the states and provinces of today
    lands, provinces = [""], [("", "")]
    with shapefile.Reader(str(Path(shapes) / "ne_10m_admin_1_states_provinces"), encoding="utf-8") as f:
        todo = []
        for s in f.iterShapeRecords():
            a, box = s.record.as_dict(), s.shape.bbox
            if box[2] < -32 or box[0] > 146.5 or box[3] < 16.9:
                continue
            if a["adm0_a3"] not in lands:
                lands.append(a["adm0_a3"])
            provinces.append((a["adm0_a3"], a["name"] or a["name_en"] or a["iso_3166_2"]))
            todo.append((shape(s.shape.__geo_interface__), len(provinces) - 1))
    province = rasterize(todo, out_shape=fine.shape, transform=place, fill=0, dtype="int32")
    land_of = np.array([lands.index(p[0]) for p in provinces])

    # China: the small cells first, then the provinces of today for the seven regions outside of the prefectures
    old = np.load(china, allow_pickle=False)["p20"].reshape(888, 1512)
    known = {r["region_id"] for r in csv.DictReader(open(OPEN / "regions.csv", encoding="utf-8")) if r["region_id"].startswith("CHN:")}
    for n in sorted(known):
        number[n] = len(names)
        names.append(n)
    of_old = np.zeros(old.max() + 2, np.int32)
    for i in np.unique(old[old >= 0]):
        of_old[i] = number.get(f"CHN:{i}", 0)
    r, c = np.floor((54 - lat) * SMALL).astype(int), np.floor((lon - 73) * SMALL).astype(int)
    inside = np.ix_((r >= 0) & (r < 888), (c >= 0) & (c < 1512))
    part = old[np.ix_(r[(r >= 0) & (r < 888)], c[(c >= 0) & (c < 1512)])]
    here = fine[inside]
    here[(here == 0) & (part >= 0)] = of_old[part[(here == 0) & (part >= 0)]]
    fine[inside] = here
    for i, (land, name) in enumerate(provinces):
        if land == "CHN" and f"CHN:{name}" in known:
            fine[(province == i) & (fine == 0)] = number[f"CHN:{name}"]

    state = land_of[province]
    lands_, regions_, provinces_ = len(lands), len(names), len(provinces)
    # a region lies in the states that have a tenth of its cells. People of other states in its cells are not its people. China keeps its old borders
    n = np.bincount((fine.astype(np.int64) * lands_ + state).ravel(), minlength=regions_ * lands_).reshape(regions_, lands_)
    n[:, 0] = 0
    at_home = n >= .1 * np.maximum(n.sum(1, keepdims=True), 1)
    at_home[:, 0] = True
    at_home[[i for i, r in enumerate(names) if r.startswith("CHN:")]] = True
    at_home[number["ESP:Melilla"], 1:] = False       # one cell, most of it Morocco
    at_home[number["ESP:Melilla"], lands.index("ESP")] = True
    fine[~at_home[fine, state]] = 0
    # but the gap between an old border and today's Vietnam, Laos or Myanmar is not China's
    china_ = [i for i, r in enumerate(names) if r.startswith("CHN:")]
    at_home[np.ix_(china_, [i for i, land in enumerate(lands) if land not in ("", "CHN", "TWN", "HKG", "MAC")])] = False

    people = {}
    for y, m in maps.items():
        # the cells of the two grids lie 50 metres apart
        x0, y0 = round((place.c - m.transform.c) / m.transform.a), round((place.f - m.transform.f) / m.transform.e)
        p = m.read(1, window=Window(x0, y0, window.width, window.height)).astype(np.float32)
        people[y] = np.where(p > 0, p, 0)

    # people by the sea, outside of the drawn coast, belong to the nearest province, if it is not further than 12 small cells
    drawn = province.copy()
    a, b = np.nonzero((province == 0) & (sum(people.values()) > 0))
    for da, db in around(12):
        left = drawn[a, b] == 0
        drawn[a[left], b[left]] = province[np.clip(a[left] + da, 0, fine.shape[0] - 1), np.clip(b[left] + db, 0, fine.shape[1] - 1)]

    # a province belongs to the region that has most of its people
    where = (province.astype(np.int64) * regions_ + fine).ravel()
    n = np.bincount(where, weights=people["2000"].ravel(), minlength=provinces_ * regions_).reshape(provinces_, regions_)
    n[:, 0] = 0
    sums = {y: np.bincount(drawn.ravel(), weights=people[y].ravel(), minlength=provinces_) for y in files}
    whole, cut_by = defaultdict(Counter), {}
    for i, (land, name) in enumerate(provinces):
        region = names[n[i].argmax()]
        if f"{land}:{name}" in CUT:
            region = f"{land}:{name}"
            cut_by[number[region]] = i
        elif land not in BY_PROVINCE or n[i].max() < .3 * sums["2000"][i] or not region.startswith(BY_PROVINCE[land]):
            continue
        for y in files:
            whole[region][y] += sums[y][i]
    if {names[i] for i in cut_by} != CUT:
        raise SystemExit("a province that our map cuts is missing")

    # people in cells without a region go to the nearest region
    a, b = np.nonzero((fine == 0) & (sum(people.values()) > 0))
    # only those that have a region in the blocks of 20 small cells around them
    blocks = np.zeros((fine.shape[0] // 20 + 3, fine.shape[1] // 20 + 3), bool)
    x, y = np.nonzero(fine > 0)
    blocks[x // 20 + 1, y // 20 + 1] = True
    del x, y
    close = np.zeros_like(blocks)
    for da in (-1, 0, 1):
        for db in (-1, 0, 1):
            close |= np.roll(blocks, (da, db), (0, 1))
    keep = close[a // 20 + 1, b // 20 + 1]
    a, b = a[keep], b[keep]
    found = np.zeros(len(a), np.int32)
    for da, db in around(20):
        left = np.nonzero(found == 0)[0]
        x, y = a[left] + da, b[left] + db
        ok = (x >= 0) & (x < fine.shape[0]) & (y >= 0) & (y < fine.shape[1])
        left, x, y = left[ok], x[ok], y[ok]
        good = (fine[x, y] > 0) & at_home[fine[x, y], state[a[left], b[left]]] & ((state[a[left], b[left]] == state[x, y]) | (state[a[left], b[left]] == 0))
        found[left[good]] = fine[x[good], y[good]]
    # but not where our map ends inside a province: there only inside the map, or on the same side of the strait
    for i, k in cut_by.items():
        mine = np.nonzero(found == i)[0]
        if names[i] in STRAITS:
            sides = [g for g in todo[k - 1][0].geoms]
            side = rasterize([(g, 1) for g in sides if (fine[rasterize([(g, 1)], out_shape=fine.shape, transform=place, dtype="uint8") == 1] == i).mean() > .3], out_shape=fine.shape, transform=place, dtype="uint8")
            fine[(fine == i) & (side == 0) & (province == k)] = 0
            found[mine[side[a[mine], b[mine]] == 0]] = 0
        else:
            found[mine[(lat[a[mine]] < SOUTH) | (lon[b[mine]] > EAST)]] = 0
    fine[a, b] = found

    out = [["region_id"] + [f"{k}_{y}" for k in ("cells", "provinces") for y in files]]
    inside = {y: np.bincount(fine.ravel(), weights=people[y].ravel(), minlength=regions_) for y in files}
    for i, r in sorted(enumerate(names), key=lambda x: x[1]):
        if r:
            out.append([r] + [round(inside[y][i]) for y in files] + [round(whole[r][y]) if r in whole else "" for y in files])
    text = io.StringIO()
    csv.writer(text, lineterminator="\n").writerows(out)
    if not check:
        out_file.write_text(text.getvalue(), encoding="utf-8", newline="")
    elif out_file.read_text(encoding="utf-8") != text.getvalue():
        raise SystemExit(f"{out_file.name} is not up to date")
    print(len(out) - 1, "regions")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) == 4 and "--worldpop" in sys.argv:
        main(*args[:3], False, WORLDPOP, Path(args[3]))
    elif len(args) == 3:
        main(*args, "--check" in sys.argv, FILES, HERE / "people.csv")
    else:
        raise SystemExit(__doc__)
