"""Which part of each of the 81 districts (srez) of Serbia in 1900 lies in which region of today?

The census of 1900 prints a small map of the 81 districts (page after LXII), their people and their area. The map is a rough drawing:
towns lie up to 40 km off if it is only fitted at the border. So it is laid over today's borders in four steps:
  1. The borders on the picture are traced: from the name of each district (serbia_places.csv) outwards to the next dark line.
  2. The picture is bent so that points we know lie right: BORDER below, and the old small lands (Mačva, Jadar, Levač ...) that gave the
     districts their names, as GeoNames has them.
  3. It is bent further until every town lies in its own district and the outline follows the rivers and borders that are still the same.
  4. The borders move until every district has its printed area. Its towns stay inside.
The part of a district in a region is the part of its area.

  python research/timespan/counts/eastern_1900/serbia_map.py FOLDER     FOLDER holds the files of the private data set

Writes serbia_parts.csv: part, and part_before, which leaves out step 4. Needs numpy, scipy, pillow, pyshp, shapely and the program pdftoppm.
"""
import csv
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import shapefile
from PIL import Image
from scipy import ndimage
from scipy.interpolate import RBFInterpolator
from scipy.spatial import cKDTree
from shapely import contains_xy
from shapely.geometry import shape
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
BOOK = "tables/Serbia 1905 - Popis stanovnistva u Kraljevini Srbiji 31. decembra 1900, part 1.pdf"
KM = np.array([np.cos(np.radians(44)) * 111.2, 111.2])                  # km per degree
VOJVODINA = "Severno-Backi", "Zapadno-Backi", "Severno-Banatski", "Sremski", "Južno-Backi", "Srednje-Banatski", "Južno-Banatski"
FRAME = 300, 117                                                        # corner of the drawing on the picture
# points on the picture, counted from FRAME, and the place there: a town in GeoNames, or where three areas of today meet
BORDER = [((135, 78), ("Macvanski", "Sremski", "BIH")), ((181, 19), (19.4082, 44.9419)),            # mouth of the Drina, northern tip of Mačva
          ((681, 59), (20.4651, 44.8040)), ((854, 225), (21.0769, 44.6962)),                          # Belgrade, Dubravica at the mouth of the Morava
          ((979, 96), (21.3303, 44.8128)), ((1116, 209), (21.6317, 44.6533)),                         # Ram, Golubac
          ((1325, 331), (22.1517, 44.4656)), ((1569, 440), ("Borski", "BGR", "ROU")),                 # Donji Milanovac, mouth of the Timok
          ((1056, 722), (21.4128, 43.6769)), ((772, 1019), (20.6153, 43.2869)),                       # Stalać, Raška
          ((556, 225), (20.2003, 44.6547)), ((1310, 1412), (21.8411, 42.4669)),                       # Obrenovac, Ristovac
          ((1516, 800), ("Zajecarski", "Pirotski", "BGR")), ((1412, 565), ("Zajecarski", "Borski", "BGR"))]


def table(path):
    return list(csv.DictReader(open(path, encoding="utf-8")))


def picture(book):
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["pdftoppm", "-r", "200", "-f", "75", "-l", "75", "-png", str(book), t + "/m"], check=True)
        return np.asarray(Image.open(next(Path(t).glob("*.png"))).rotate(90, expand=True).convert("RGB")).astype(float)


def trace(a, labels):
    """The number of the district for each pixel, 0 outside of Serbia."""
    high, wide = a.shape[:2]
    pink = ndimage.gaussian_filter(a[..., 0] - a[..., 1], 2)
    frame = np.zeros((high, wide), bool)
    frame[125:1576, 308:2018] = True
    frame[1151:, :1334] = False                                         # the title and the scale
    land = ndimage.binary_closing((pink > 25) & frame, iterations=6)
    piece, n = ndimage.label(land)
    land = ndimage.binary_fill_holes(piece == 1 + np.argmax(ndimage.sum(land, piece, range(1, n + 1))))

    def middle(x, size):
        return ndimage.median_filter(x[::2, ::2], size).repeat(2, 0).repeat(2, 1)[:high, :wide]
    light = ndimage.gaussian_filter(a, (1, 1, 0)).mean(2)
    line = ndimage.grey_closing(np.clip(middle(light, 15) - light, 0, None), size=(9, 9))        # closes the gaps of the dotted lines
    colour = np.sqrt(sum(ndimage.gaussian_gradient_magnitude(middle(a[..., c], 13), 2) ** 2 for c in range(3)))
    height = np.clip(line * 1.6 + colour * 5, 0, 250).astype("uint8")
    y, x = np.mgrid[:high, :wide]
    start = np.zeros((high, wide), "int32")
    for k, (lx, ly) in enumerate(labels, 1):
        start[(abs(x - lx) < 26.7) & (abs(y - ly) < 8.3)] = k
    start[~land] = len(labels) + 1
    out = ndimage.watershed_ift(height, start, np.ones((3, 3)))
    out[~land | (out > len(labels))] = 0
    return out


def today(folder):
    out = {}
    for r in shapefile.Reader(str(folder / "borders/Natural Earth/ne_10m_admin_1_states_provinces.shp"), encoding="utf-8").iterShapeRecords():
        d = r.record.as_dict()
        if d["adm0_a3"] in ("SRB", "KOS", "BIH", "BGR", "ROU"):
            key = d["name"] if d["adm0_a3"] == "SRB" else d["adm0_a3"]
            out.setdefault(key, []).append(shape(r.shape.__geo_interface__).buffer(0))
    return {k: unary_union(v) for k, v in out.items()}


def along(line, step=.01):
    return np.array([line.interpolate(s).coords[0] for s in np.arange(0, line.length, step)])


def main(folder):
    names = table(HERE / "serbia_places.csv")
    printed = {r["srez"]: r for r in table(HERE / "printed" / "serbia_1900.csv")}
    area = np.array([float(printed[r["srez"]]["km2"]) for r in names])
    traced = trace(picture(folder / BOOK), [(int(r["map_x"]), int(r["map_y"])) for r in names])
    areas = today(folder)
    old = unary_union([g for n, g in areas.items() if len(n) > 3 and n not in VOJVODINA])

    # step 2: known points
    pixel, place = [], []
    for (x, y), p in BORDER:
        if isinstance(p[0], str):
            one, two, three = (areas[n] for n in p)
            p = one.boundary.intersection(two.boundary.buffer(.004)).intersection(three.boundary.buffer(.03)).centroid.coords[0]
        pixel.append((x + FRAME[0], y + FRAME[1]))
        place.append(p)
    tight = len(pixel)
    for k, r in enumerate(names, 1):
        if r["land"]:
            pixel.append(np.array(ndimage.center_of_mass(traced == k))[::-1])
            place.append((float(r["land_lon"]), float(r["land_lat"])))
    pixel, place = np.array(pixel, float), np.array(place, float) * KM
    smooth = np.r_[np.zeros(tight), np.full(len(pixel) - tight, .01)]

    def bend(more=(), to=(), soft=()):
        return RBFInterpolator(np.r_[pixel, np.reshape(more, (-1, 2))] / 1000, np.r_[place, np.reshape(to, (-1, 2))], kernel="thin_plate_spline", smoothing=np.r_[smooth, soft])

    # step 3: the borders that are still the same, but not around Belgrade, where the region of today reaches over the rivers
    same = np.vstack([along(old.boundary.intersection(unary_union([areas[n] for n in other]).buffer(.004))) for other in (VOJVODINA, ["ROU"], ["BIH"], ["BGR"])])
    same = same[(same[:, 1] > 43.98) | ((same[:, 0] > 22) & (same[:, 1] > 43.33))]
    kosovo = along(old.boundary.intersection(areas["KOS"].buffer(.004)))
    same = np.r_[same, kosovo[(kosovo[:, 0] > 20.95) & (kosovo[:, 1] > 42.7)]]
    same = same[~((same[:, 0] > 20) & (same[:, 0] < 20.75) & (same[:, 1] > 44.7))]
    near = cKDTree(same * KM)
    land = ndimage.binary_fill_holes(traced > 0)
    y, x = np.nonzero(land & ~ndimage.binary_erosion(land))
    fx, fy = x - FRAME[0], y - FRAME[1]
    there = (fy < 588) & ((fx < 338) | (fy < 375) | (fx > 1400)) | (fx > 1375) & (fy < 800) | (fx > 835) & (fx < 1200) & (fy > 925)
    edge = np.c_[x, y][there][::12].astype(float)
    edge = edge[(edge[:, 0] < FRAME[0] + 550) | (edge[:, 0] > FRAME[0] + 700)]
    y, x = np.nonzero(traced)
    points, owner = np.c_[x, y][::9].astype(float), traced[y, x][::9]
    towns = [(k, np.array([float(r["town_lon"]), float(r["town_lat"])]) * KM) for k, r in enumerate(names, 1) if r["town"]]
    inner = {k: np.argwhere(ndimage.binary_erosion(traced == k, iterations=14))[::5, ::-1].astype(float) for k, _ in towns}
    fit, pull, to = bend(soft=[]), [], []
    for _ in range(4):
        tree = cKDTree(fit(points / 1000))
        wrong = [(k, p) for k, p in towns if owner[tree.query(p)[1]] != k]
        print(f"{len(towns) - len(wrong)} of {len(towns)} towns lie in their district")
        for k, p in wrong:
            pull.append(inner[k][np.hypot(*(fit(inner[k] / 1000) - p).T).argmin()])
            to.append(p)
        far, i = near.query(fit(edge / 1000))
        ok = far < 18
        fit = bend(np.r_[edge[ok], np.reshape(pull, (-1, 2))], np.r_[near.data[i[ok]], np.reshape(to, (-1, 2))], np.r_[np.full(ok.sum(), .02), np.full(len(pull), .004)])
    bent = fit(points / 1000)

    # step 4: points every 2 km, each in the nearest district, with an addition for each district until its area is right
    gx, gy = np.meshgrid(np.arange(19 * KM[0], 23.1 * KM[0], 2), np.arange(42.2 * KM[1], 45.1 * KM[1], 2))
    grid = np.c_[gx.ravel(), gy.ravel()]
    lon, lat = (grid / KM).T
    off = cKDTree(bent).query(grid)[0]
    belgrade = (lon > 20) & (lon < 20.8) & (lat > 44.68)
    safe = (lat > 43.98) | (lon > 21.9) & (lat > 43.35) | (lon > 20.9) & (lon < 21.6) & (lat > 42.8)
    keep = contains_xy(old, lon, lat) & ((off < 1.5) | safe & ~belgrade & (off < 9))
    grid, lon, lat = grid[keep], lon[keep], lat[keep]
    print(f"area {len(grid) * 4} km2, printed {area.sum():.0f}; before step 4 the areas of the districts miss by", end=" ")
    far = np.stack([cKDTree(bent[owner == k]).query(grid)[0] for k in range(1, len(names) + 1)], 1)
    middle = np.stack([np.hypot(*(grid - bent[owner == k].mean(0)).T) for k in range(1, len(names) + 1)], 1)
    want = area * len(grid) / area.sum()
    cost = np.where(far < 1.2, 0, far) + .2 * middle
    before = far.argmin(1)
    print(f"{abs(np.bincount(before, minlength=len(area)) - want).sum() / want.sum():.0%}", end=", after it by ")
    add, tree, fixed = np.zeros(len(names)), cKDTree(grid), np.full(len(grid), -1)
    for k, p in towns:
        fixed[tree.query_ball_point(p, 2.9)] = k - 1
    for step in range(1500):
        home = np.where(fixed >= 0, fixed, (cost + add).argmin(1))
        has = np.bincount(home, minlength=len(names))
        add += np.clip((has / want - 1) * 4, -2, 2) * (1 if step < 800 else .25)
    print(f"{abs(has - want).sum() / want.sum():.1%}")

    ids = {"".join(c for c in r["region"].translate(str.maketrans("čćžšđ", "cczsd"))): r["region_id"] for r in table(HERE.parents[3] / "open_map" / "regions.csv") if r["region_id"][:3] == "SRB"}
    region = np.full(len(grid), "", "U40")
    for n, g in areas.items():
        if len(n) > 3:
            region[contains_xy(g, lon, lat)] = ids[n.translate(str.maketrans("čćžšđ", "cczsd"))]
    rows = [["srez", "region_id", "part", "part_before"]]
    for k, r in enumerate(names):
        parts = []
        for of in (home, before):
            found, n = np.unique(region[(of == k) & (region != "")], return_counts=True)
            big = n / n.sum() >= .03
            parts.append({str(a): round(float(b / n[big].sum()), 3) for a, b in zip(found[big], n[big])})
        rows += [[r["srez"], a, parts[0].get(a, 0), parts[1].get(a, 0)] for a in sorted({*parts[0], *parts[1]})]
    with open(HERE / "serbia_parts.csv", "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)
    print("serbia_parts.csv", len(rows) - 1, "rows")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
