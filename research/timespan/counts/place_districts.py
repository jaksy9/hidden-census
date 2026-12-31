"""Which part of every Russian district of 1897 lies in which region of today?

The borders come from a free drawing, "Subdivisions of the Russian Empire in 1897 (uyezd level)" by Altes, Wikimedia
Commons, CC BY-SA 4.0. It has every district as a named shape, but no coordinates, and it is drawn roughly. So
  1. its projection is fitted: first the middle of the districts on the district towns, then its coast on the coast of
     Natural Earth;
  2. every cell of the map goes to a district by the distance to its shape, and the shapes grow or shrink until each
     district has the area that the census prints;
  3. a second map, the governorates of Sablin and others 2015 (CC BY 4.0), has coordinates but no districts. Where the two
     disagree about a governorate, the border runs in the middle between them. No district crosses the White Sea, and
     where a border of today is known to be the old one, it is kept (NEVER below).
The part of a district in a region is the part of its people there, by the people per cell of HYDE 3.5 in 1800.

  python research/timespan/counts/place_districts.py FOLDER     FOLDER holds the files of the private data set

Writes districts_1897.csv: governorate, unit, region_id (empty: outside our map), part (by people), part_land,
of_region (which part of the region's people of 1800 lived in this district).
"""
import collections
import csv
import gzip
import io
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import numpy as np
import shapefile
from matplotlib.path import Path as Line
from scipy.ndimage import distance_transform_edt, label
from scipy.optimize import least_squares
from scipy.spatial import cKDTree

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
DRAWING = "borders/Altes 2019 - Subdivisions of the Russian Empire in 1897 (uyezd level).svg"
GOVERNORATES = "borders/Sablin and others 2015 - Transcultural Empire, governorates 1897 and provinces 1926.zip"
THEIR_NAME = {"Область Войска Донского": "Донского Войска область", "Санкт-Петербургская губерния": "Петербургская губерния",
              "Ставропольская губерния": "Ставропольская область", "Эстляндская губерния": "Ревельская губерния"}
# Borders of today that are the old ones, from pages of the English Wikipedia. The Latvian-Lithuanian border of 1921 was drawn
# from the line between these governorates, only Palanga with its coast and the land around Aknīste changed sides, together
# under 500 km2 (Latvia–Lithuania relations). Vilna lay south of it. Bessarabia ended at the Dniester (Bessarabia), Russia proper at the Bug (Bug
# (river)). The district of Werro is Võru, most of Põlva and parts of Valga today (Kreis Werro).
NEVER = {"Ковенская губерния": ("LVA",), "Курляндская губерния": ("LTU",), "Бессарабская губерния": ("UKR:Khmel'nyts'kyy", "UKR:Vinnytsya", "UKR:Ternopil'"),
         "Гродненская губерния": ("POL:Lublin",), "Виленская губерния": ("LVA",),
         "Верросский": ("LVA", "RUS")}
BEHIND_THE_BUG = ("UKR:Volyn", "BLR:Brest")                             # so nothing of Congress Poland lies in them
# towns close to a border, with the 6 km round them. Narva was in the district of Yamburg (ru.wikipedia.org, Ямбургский уезд),
# Sestroretsk was Russian again from 1864 on (en.wikipedia.org, Sestroretsk)
TOWNS = [(28.19028, 59.37722, "Yamburgsky"), (29.96378, 60.09801, "Sankt-Peterburgsky")]
# The left bank of the Dniester in Moldova was never Bessarabian, the right bank always: the districts of the left bank in
# Natural Earth, by their name and a longitude west of which the name means another one
LEFT_BANK = {"Camenca": 0, "Rezina": 28.9, "Stîngă Nistrului": 0, "Transnistria": 0, "Grigoriopol": 0, "Bender": 0}
KOLA = ("Кольский", "Кемский")                                          # the only districts on the peninsula, west of the White Sea
# regions that belonged wholly or partly to Austria, Prussia, Romania, Sweden or Norway
ABROAD = ("ROU", "SWE", "NOR", "HUN", "SVK", "DEU", "CZE", "RUS:Kaliningrad", "POL:Warmian-Masurian", "UKR:L'viv",
          "UKR:Ivano-Frankivs'k", "UKR:Transcarpathia")
PARTLY = ("UKR:Ternopil'", "UKR:Chernivtsi", "LTU", "POL")
KM = 111.2 / 3.889          # km per unit of the drawing, on the meridian of Moscow


def read(path):
    return list(csv.DictReader(open(path, encoding="utf-8")))


def rings(d):
    """The closed lines of an SVG path."""
    out, cur, t, i, cmd = [], np.zeros(2), re.findall(r"[a-zA-Z]|-?\d*\.?\d+(?:e-?\d+)?", d), 0, None
    while i < len(t):
        if t[i].isalpha():
            cmd, i = t[i], i + 1
        if cmd in "zZ":
            cur = np.array(out[-1][0])
        elif cmd in "mMlLcC":
            step = 3 if cmd in "cC" else 1          # of a curve only the end
            v = np.array([float(t[i + 2 * step - 2]), float(t[i + 2 * step - 1])])
            i += 2 * step
            cur = cur + v if cmd.islower() else v
            if cmd in "mM":
                out.append([])
                cmd = "l" if cmd == "m" else "L"
            out[-1].append(tuple(cur))
        elif cmd in "hHvV":
            k, v = "hv".index(cmd.lower()), float(t[i])
            i, cur = i + 1, cur.copy()
            cur[k] = cur[k] + v if cmd.islower() else v
            out[-1].append(tuple(cur))
        else:
            raise ValueError("unknown command " + cmd)
    return [np.array(r) for r in out if len(r) > 2]


def middle(shape):
    x, y = np.vstack(shape).T if len(shape) == 1 else max(shape, key=len).T
    a, b = np.roll(x, -1), np.roll(y, -1)
    k = x * b - a * y
    return np.array([((x + a) * k).sum(), ((y + b) * k).sum()]) / 3 / k.sum()


def flat(p, lon, lat):
    """The projection of the drawing: a cone whose circles of latitude may stand unevenly, turned and moved."""
    n, lon0, a, b, c, d, right, up, turn = p
    q = (np.asarray(lat) - 55) / 10
    r, t = (a + b * q + c * q ** 2 + d * q ** 3) * 20, n * np.radians(np.asarray(lon) - lon0)
    x, y = r * np.sin(t), r * np.cos(t)
    return np.c_[right + x * np.cos(turn) - y * np.sin(turn), up + x * np.sin(turn) + y * np.cos(turn)]


def fit(shapes, towns, sea, coast):
    lon, lat, names = np.array([t[0] for t in towns]), np.array([t[1] for t in towns]), [t[2] for t in towns]
    mid = np.array([middle(shapes[n]) for n in names])
    p = min((least_squares(lambda p: (flat(p, lon, lat) - mid).ravel(), [.8, 100, 8, -1.2, 0, 0, 250, -80, turn],
                           loss="soft_l1", f_scale=.5, max_nfev=3000) for turn in (0, .4, -.4)), key=lambda f: f.cost).x
    for i in range(12):
        far, k = cKDTree(flat(p, *coast.T)).query(sea)
        u = far < max(3 * .75 ** i, .6)
        p = least_squares(lambda q: (flat(q, *coast[k[u]].T) - sea[u]).ravel(), p, loss="soft_l1", f_scale=.15,
                          x_scale=np.maximum(abs(p), .05), max_nfev=300).x
    print(f"projection: coast of the drawing {np.median(far[u]) * KM:.1f} km from the true one (median of {u.sum()} points)")
    return p


def distance(shape, at):
    """How far each place lies outside the shape, in km; inside it is negative."""
    line = np.vstack([np.linspace(a, b, max(2, int(np.hypot(*(b - a)) / .1))) for r in shape for a, b in zip(r, np.roll(r, -1, 0))])
    d = cKDTree(line).query(at)[0] * KM
    hit = np.zeros(len(at), bool)
    for r in shape:
        hit ^= Line(r).contains_points(at)
    return np.where(hit, -d, d)


def depth(at, shapes, p):
    """How far each place lies inside the empire, whatever the borders in it, in km; outside it is negative. Only for its west."""
    lon, lat = np.meshgrid(np.arange(18, 33, .06), np.arange(46, 58, .04))
    net = flat(p, lon.ravel(), lat.ravel())

    def inside(q):
        hit = np.zeros(len(q), bool)
        for s in shapes:
            one = np.zeros(len(q), bool)
            for r in s:
                k = np.nonzero(((q > r.min(0)) & (q < r.max(0))).all(1))[0]
                one[k] ^= Line(r).contains_points(q[k])
            hit |= one
        return hit
    of_net, of_at = inside(net), inside(at)
    return KM * np.where(of_at, cKDTree(net[~of_net]).query(at)[0], -cKDTree(net[of_net]).query(at)[0])


def governorates(folder, p, at, names):
    """How far each place lies outside each governorate of the second map, in km, at most 40; inside it is negative.
    The last column is the rest of the empire. Then all shapes of the map."""
    with zipfile.ZipFile(folder / GOVERNORATES) as z:
        inside = {n.rsplit("/", 1)[-1]: n for n in z.namelist()}
        file = {k: io.BytesIO(z.read(inside["1897RussianEmpire." + k])) for k in ("shp", "shx", "dbf")}
    out, rest = np.full((len(at), len(names) + 1), 40, np.float32), np.full(len(at), 40, np.float32)
    seen, all_shapes = set(), []
    for s in shapefile.Reader(**file, encoding="utf-8").iterShapeRecords():
        q = [*s.shape.parts, len(s.shape.points)]
        shape = [flat(p, *np.array(s.shape.points[a:b]).T[:2]) for a, b in zip(q, q[1:])]
        all_shapes.append(shape)
        a, b = np.vstack(shape).min(0) - 1.4, np.vstack(shape).max(0) + 1.4                  # 40 km around it
        k = np.nonzero(((at > a) & (at < b)).all(1))[0]
        if not len(k):
            continue
        d = np.clip(distance(shape, at[k]), -40, 40)
        mine = [i for i, n in enumerate(names) if THEIR_NAME.get(n, n) == s.record[0]]
        for i in mine:
            out[k, i] = d
            seen.add(i)
        if not mine:
            rest[k] = np.minimum(rest[k], d)
    assert len(seen) == len(names), "a governorate is missing in the second map"
    out[:, -1] = rest
    return out, all_shapes


def cells(folder):
    with zipfile.ZipFile(folder / "maps/HYDE 3.5/1800AD_pop.zip") as z, z.open("popc_1800AD.asc") as f:
        head = [f.readline().split() for _ in range(6)]
        people = np.loadtxt(f, dtype=np.float32)
    region = np.full(people.shape, "", "U40")
    for r in csv.DictReader(gzip.open(ROOT / "open_map/cells.csv.gz", "rt")):
        region[int(r["row"]), int(r["first_col"]):int(r["last_col"]) + 1] = r["region_id"]
    # Many cells on the coast have people but no region on our map, because most of the cell is water. They get the nearest region.
    # The land beyond our map (Asia, the Caucasus) is one large piece without a region, and Novaya Zemlya another: they stay outside.
    piece, _ = label((people != float(head[5][1])) & (region == ""), np.ones((3, 3)))
    coast = (piece > 0) & (np.bincount(piece.ravel())[piece] < 100)
    near = distance_transform_edt(region == "", (1, .55), return_distances=False, return_indices=True)       # .55: the width of a cell at 57 degrees north
    region[coast] = region[tuple(near)][coast]
    row, col = np.nonzero((people != float(head[5][1])) | (region != ""))
    lat, lon = 90 - (row + .5) / 12, (col + .5) / 12 - 180
    near = (lat > 39) & (lat < 73) & (lon > 16) & (lon < 90)
    row, col, lat, lon = row[near], col[near], lat[near], lon[near]
    who = region[row, col]
    keep = ~np.char.startswith(who[:, None], np.array(ABROAD)).any(1)
    return lon[keep], lat[keep], who[keep], np.maximum(people[row, col], 0)[keep], (np.cos(np.radians(lat)) * (111.2 / 12) ** 2)[keep]


def main(folder):
    folder = Path(folder)
    svg = ET.parse(folder / DRAWING).getroot()
    layer = {g.get("id"): g for g in svg.iter() if g.tag.endswith("}g")}
    shapes = {next(v for k, v in p.attrib.items() if k.endswith("}label")): rings(p.get("d")) for p in layer["layer1"]}
    seats = read(HERE / "printed/seats_1897.csv")
    shape_of = {(r["governorate"], r["unit"]): r["shape"] for r in seats}
    towns = [(float(r["lon"]), float(r["lat"]), r["shape"]) for r in seats if r["lat"]]

    border, banks = collections.Counter(), {True: [], False: []}
    for r in shapefile.Reader(str(folder / "borders/Natural Earth/ne_10m_admin_1_states_provinces"), encoding="utf-8").iterShapeRecords():
        s = r.shape
        if r.record["adm0_a3"] == "MDA":
            banks[s.bbox[0] > LEFT_BANK.get(r.record["name"], 99)].append(Line(np.array(s.points)))
        if s.bbox[2] > 12 and s.bbox[0] < 75 and s.bbox[3] > 40 and s.bbox[1] < 72:
            border.update({(round(x, 4), round(y, 4)) for x, y in s.points if 12 < x < 75 and 40 < y < 72})
    assert len(banks[True]) == 6, "the left bank of the Dniester is not complete"
    coast = np.array([q for q, n in border.items() if n == 1])          # points of one province only
    p = fit(shapes, towns, np.vstack(rings(layer["layer12"][0].get("d"))), coast)

    lon, lat, who, folk, km2 = cells(folder)
    at = flat(p, lon, lat)
    units = [(r["governorate"], r["unit"], float(r["area_sq_verst"].replace(" ", "")) * 1.13806)
             for r in read(HERE / "printed/russia_1897.csv") if r["unit"] != "TOTAL"]
    names = [shape_of[g, u] for g, u, _ in units]
    names += [n for n in shapes if n not in names]                       # the neighbours: Poland, Finland, Caucasus, Asia
    goal = np.array([a for _, _, a in units] + [np.nan] * (len(names) - len(units)))
    far = np.full((len(at), len(names)), 1e6, np.float32)
    for i, n in enumerate(names):
        a, b = np.vstack(shapes[n]).min(0) - 2.5, np.vstack(shapes[n]).max(0) + 2.5          # 70 km around it
        k = np.nonzero(((at > a) & (at < b)).all(1))[0]
        if len(k):
            far[k, i] = distance(shapes[n], at[k])
    gov = sorted({g for g, _, _ in units})
    second, theirs = governorates(folder, p, at, gov)
    for i in range(len(names)):
        far[:, i] += second[:, gov.index(units[i][0]) if i < len(units) else -1]
        if i >= len(units):
            far[np.isin(who, BEHIND_THE_BUG), i] = 1e6
        if i < len(units) and units[i][1] not in KOLA:
            far[who == "RUS:Murmansk", i] = 1e6
        if i < len(units) and units[i][0] in ("Бессарабская губерния", "Подольская губерния", "Херсонская губерния"):
            for piece in banks[units[i][0] == "Бессарабская губерния"]:
                far[piece.contains_points(np.c_[lon, lat]), i] = 1e6
            if units[i][0] == "Бессарабская губерния":           # north of Moldova's southern tip the Odessa oblast lies on the left bank
                far[(who == "UKR:Odessa") & (lat > 46.6), i] = 1e6
        for region in NEVER.get(units[i][0], ()) + NEVER.get(units[i][1], ()) if i < len(units) else ():
            far[np.char.startswith(who, region), i] = 1e6
    partly = np.char.startswith(who[:, None], np.array(PARTLY)).any(1)
    abroad = np.full(len(at), 1e5)
    abroad[partly] = depth(at[partly], shapes.values(), p) + depth(at[partly], theirs, p)
    cand = np.argpartition(far, 10, 1)[:, :10]
    d = np.take_along_axis(far, cand, 1)
    # the cell of a district town belongs to its district, wherever the rough line runs
    seat = cKDTree(at).query(flat(p, [t[0] for t in towns], [t[1] for t in towns]))[1]
    own = np.array([names.index(t[2]) for t in towns])
    right = far[seat, own] < 1e6                      # not across a border that is kept: the cell of Yampol lies over the Dniester
    seat, own = seat[right], own[right]
    lost = sum(cand[s][d[s].argmin()] != o for s, o in zip(seat, own))
    print(f"towns whose cell lies in another district on the drawing (we move the cell): {lost} of {len(towns)}")
    cand[seat, 0], d[seat, 0] = own, -1e4
    for x, y, name in TOWNS:
        k = cKDTree(at).query_ball_point(flat(p, [x], [y])[0], 6 / KM)
        cand[k, 0], d[k, 0] = names.index(name), -1e4
    w, n = np.zeros(len(names)), len(units)
    for i in range(400):
        cost = d - w[cand]
        best = cost.argmin(1)
        got = np.where(cost[np.arange(len(at)), best] < np.minimum(abroad, 200), cand[np.arange(len(at)), best], len(names))
        miss = np.bincount(got, km2, len(names) + 1)[:n] - goal[:n]
        if i < 399:
            w[:n] = np.clip(w[:n] - .3 * .995 ** i * miss / (2 * np.sqrt(np.pi * goal[:n])), -45, 45)
    off = miss / goal[:n]
    print(f"{n} districts, area as printed within 5 %: {(abs(off) < .05).sum()}, border moved by {np.median(abs(w[:n])):.1f} km (median)")
    print((abs(off) > .1).sum(), "with an area off by more than 10 %:", [(names[i], f"{off[i]:+.0%}") for i in np.nonzero(abs(off) > .1)[0]])
    with open(HERE / "districts_1897.csv", "w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow("governorate unit region_id part part_land of_region".split())
        for i, (g, u, _) in enumerate(units):
            c = np.nonzero(got == i)[0]
            for r in sorted(set(who[c])):
                here = c[who[c] == r]
                land = km2[here].sum() / km2[c].sum()
                part = folk[here].sum() / folk[c].sum() if folk[c].sum() else land
                of = folk[here].sum() / folk[who == r].sum() if r and folk[who == r].sum() else 0
                out.writerow([g, u, r, round(float(part), 4), round(float(land), 4), round(float(of), 4)])


if __name__ == "__main__":
    main(sys.argv[1])
