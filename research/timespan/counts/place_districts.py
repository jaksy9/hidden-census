"""Which part of every old Russian district lies in which region of today?

The borders of the districts of 1897 are not free, those of the governorates are (Sablin and others 2015). So inside
each governorate the cells of the map go to the district towns: every cell to its nearest town, with a handicap for each
town that is moved until each district has the area that the census prints. The part of a district in a region is the
part of its people there, by the people per cell of HYDE 3.5 in 1800.

  python research/timespan/counts/place_districts.py FOLDER     FOLDER holds the files of the private data set

Writes districts_1897.csv: governorate, unit, region_id (empty: outside our map), part (by people), part_land.
"""
import csv
import gzip
import sys
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
OTHER_NAME = {"Донского Войска область": "Область Войска Донского", "Петербургская губерния": "Санкт-Петербургская губерния",
              "Ревельская губерния": "Эстляндская губерния", "Ставропольская область": "Ставропольская губерния"}
LAND_OF_NOMADS = {"Калмыцкая степь": (44.3, 46.3), "Внутренняя Киргизская орда": (47.4, 48.8)}      # middle of the land
ABROAD = {"ROU", "SWE", "NOR", "HUN", "SVK", "DEU", "CZE", "RUS:Kaliningrad", "UKR:L'viv", "UKR:Ivano-Frankivs'k",
          "UKR:Transcarpathia", "UKR:Ternopil'", "UKR:Chernivtsi"}
NEAR = 24           # each cell looks at this many nearest towns
ROUGH = 4           # weight of the governorate's border, which the free map draws only roughly


def conic(lon, lat):
    """Flat map in km, equal areas (Albers, 45 and 62 degrees north), so that areas and near distances fit."""
    a, b, l = np.radians(45), np.radians(62), np.radians(lon - 45)
    n = (np.sin(a) + np.sin(b)) / 2
    c = np.cos(a) ** 2 + 2 * n * np.sin(a)
    r = 6371 * np.sqrt(c - 2 * n * np.sin(np.radians(lat))) / n
    return np.c_[r * np.sin(n * l), -r * np.cos(n * l)]


def read(path):
    return list(csv.DictReader(open(path, encoding="utf-8")))


def inside(shape, lon, lat):
    from matplotlib.path import Path as Line
    hit = np.zeros(len(lon), bool)
    ends = list(shape.parts) + [len(shape.points)]
    for a, b in zip(ends, ends[1:]):
        hit ^= Line(shape.points[a:b]).contains_points(np.c_[lon, lat])
    return hit


def share_out(at, km2, home, town, area, own):
    """The district of each cell. at, town: places in km. home[c, g]: how far cell c lies outside governorate g, in km.

    A cell goes to the district with the smallest (distance to its town)2 + ROUGH x (distance to its governorate)2 - w.
    w is moved until every district has its printed area."""
    from scipy.spatial import cKDTree
    n = len(town)
    k = min(NEAR, n)
    d, cand = cKDTree(town).query(at, k)
    d = d ** 2 + ROUGH * home[np.arange(len(at))[:, None], own[cand]] ** 2
    seat = cKDTree(at).query(town)[1]                    # the cell of a town belongs to its district
    d[seat] = np.where(cand[seat] == np.arange(n)[:, None], -1e9, d[seat])
    goal = area / area.sum() * km2.sum()
    w, best = np.zeros(n), None
    for i in range(4000):
        who = cand[np.arange(len(at)), (d - w[cand]).argmin(1)]
        miss = np.bincount(who, km2, n) - goal
        if best is None or abs(miss).sum() < best[0]:
            best = abs(miss).sum(), who, miss
        w -= 400 * .9992 ** i * np.clip(miss / goal, -1, 1)
    return best[1], best[2] / goal


def main(folder):
    import shapefile
    folder = Path(folder)
    with zipfile.ZipFile(folder / "maps/HYDE 3.5/1800AD_pop.zip") as z, z.open("popc_1800AD.asc") as f:
        head = [f.readline().split() for _ in range(6)]
        people = np.loadtxt(f, dtype=np.float32)
    land = people != float(head[5][1])
    region = np.full(people.shape, "", object)
    for r in csv.DictReader(gzip.open(ROOT / "open_map/cells.csv.gz", "rt")):
        region[int(r["row"]), int(r["first_col"]):int(r["last_col"]) + 1] = r["region_id"]
    land |= region != ""
    row, col = np.nonzero(land)
    lat, lon = 90 - (row + .5) / 12, (col + .5) / 12 - 180
    near = (lat > 39) & (lat < 78) & (lon > 16) & (lon < 90)
    row, col, lat, lon = row[near], col[near], lat[near], lon[near]
    who, folk, km2 = region[row, col], np.maximum(people[row, col], 0), np.cos(np.radians(lat)) * (111.2 / 12) ** 2
    who = who.astype(str)

    towns = {(r["governorate"], r["unit"]): (float(r["lon"]), float(r["lat"])) for r in read(HERE / "printed/seats_1897.csv")}
    units = [(r["governorate"], r["unit"], float(r["area_sq_verst"].replace(" ", ""))) for r in read(HERE / "printed/russia_1897.csv") if r["unit"] != "TOTAL"]
    names = sorted({g for g, _, _ in units})
    shapes = {OTHER_NAME.get(s.record["NAMERUS"], s.record["NAMERUS"]): s.shape
              for s in shapefile.Reader(str(folder / "borders/Sablin/1897RussianEmpire"), encoding="utf-8").shapeRecords()}
    home = np.full(len(lon), "", object)
    for g, s in shapes.items():
        a, b, c, d = s.bbox
        box = np.nonzero((lon > a) & (lon < c) & (lat > b) & (lat < d) & (home == ""))[0]
        home[box[inside(s, lon[box], lat[box])]] = g
    # flat map in km
    km = lambda lon, lat: conic(np.asarray(lon, float), np.asarray(lat, float))
    at = km(lon, lat)
    # the coasts are drawn roughly: cells in no governorate go to the nearest one, if it is within 60 km and they did not
    # lie in another state then (Austria's Galicia and Bukovina, Prussia, Romania, Sweden and Norway)
    from scipy.spatial import cKDTree
    foreign = np.array([w[:3] in ABROAD or w in ABROAD for w in who])
    home[foreign & ~np.isin(who, ["UKR:Ternopil'", "UKR:Chernivtsi"])] = ""
    empty = np.nonzero((home == "") & ~foreign & (who != ""))[0]
    known = np.nonzero(home != "")[0]
    far, i = cKDTree(at[known]).query(at[empty])
    home[empty[far < 60]] = home[known[i[far < 60]]]
    use = np.isin(home, names)
    at, home, who, folk, km2 = at[use], home[use], who[use], folk[use], km2[use]
    out_by = np.stack([cKDTree(at[home == g]).query(at)[0] for g in names], 1)
    out_by[out_by < 10] = 0
    own = np.array([names.index(g) for g, _, _ in units])
    town = km(*np.array([towns.get((g, u), LAND_OF_NOMADS.get(u)) for g, u, _ in units]).T)
    got, miss = share_out(at, km2, out_by, town, np.array([a for _, _, a in units]), own)
    print(f"{len(units)} districts, {use.sum()} cells, map/print area {km2.sum() / sum(a for _, _, a in units) / 1.13806:.3f}")
    print("area off by more than 5 %:", [(g[:8], u, f"{m:+.0%}") for (g, u, _), m in zip(units, miss) if abs(m) > .05])
    print(f"land in another governorate than on the free map: {km2[np.array(names)[own[got]] != home].sum() / km2.sum():.1%}")

    out = []
    for i, (g, u, _) in enumerate(units):
        c = np.nonzero(got == i)[0]
        for r in sorted(set(who[c])):
            here = c[who[c] == r]
            part = folk[here].sum() / folk[c].sum() if folk[c].sum() else km2[here].sum() / km2[c].sum()
            out.append([g, u, r, round(float(part), 4), round(float(km2[here].sum() / km2[c].sum()), 4)])
    with open(HERE / "districts_1897.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("governorate unit region_id part part_land".split())
        w.writerows(out)


if __name__ == "__main__":
    main(sys.argv[1])
