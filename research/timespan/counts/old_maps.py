"""Which part of every old district of Austria-Hungary lies in which region of today, by the maps of the Austrian Academy of Sciences.

HistoGIS (Dückelmann, Marckhgott-Sanabria and Piechl, eds., 2021, https://hdl.handle.net/21.11115/0000-000C-E12A-7, CC BY 4.0) has the borders of the
districts of Austria from 1868 to 1918 and of the counties of Hungary before 1849. They rest partly on the project Mosaic, whose maps only research
without profit may use. So no border is in this repository, only the share of every district in every region (by_map.csv), as jaksy9 decided on 31 December 2026.

Every cell of our map is cut into 5 x 5 points. A point lies in the old district that its border encloses, and in the region of today of the nearest place
in GeoNames (CC BY 4.0), in Hungary with the counties of geoBoundaries (CC BY 4.0, Lechner Knowledge Center). Natural Earth, from which our map has its regions, is too rough here: it puts half of the villages of Šibenik-Knin into Zadar.

1857: the districts of that year were smaller than those of the maps. So inside each old border a point goes to the nearest district town (before_1870/seats.csv).
  Austria: a district of 1868 was put together from several of 1857. A point can only go to a town inside the same border.
  Hungary, Transylvania, Croatia and the Banat: the Kreise of 1857 mostly followed the old counties. A point can go to every town of a Kreis that has a town
  in the same county.
  A town that the map puts up to 4 km behind the border of its own land belongs to its own land.
1900: Galicia, Austrian Silesia and Tyrol by the districts themselves.

How the people of a district are spread inside it: the middle of three ways. by_land: evenly. by_hyde: like the people of HYDE 3.5 in 1800, without the cities that
were counted alone. by_places: as many in every place of GeoNames in a country of today.
GeoNames has more small places in some countries than in others, so a place counts for as much land as there is for each place of its country in the old empire. The villages of Romania with their people of 1930 decided this (weights_test). In 1857 the part in Romania is spread like the people of these villages.

  python research/timespan/counts/old_maps.py FOLDER           FOLDER holds the files of the private data set. Writes by_map.csv in before_1870/ and eastern_1900/
  python research/timespan/counts/old_maps.py FOLDER --test    only prints how well the three ways spread the people of 1930
"""
import csv
import json
import re
import sys
import unicodedata
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import shapefile
import shapely
from scipy.spatial import cKDTree
from shapely.geometry import shape

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "before_1870"))
import divide  # noqa: E402

MAPS = "borders/Dückelmann and others 2021 - HistoGIS, old districts of Austria-Hungary and Germany 1815 to 1919.zip"
COUNTIES_TODAY = "borders/geoBoundaries 2026 - provinces of Croatia, Lithuania, Sweden, Hungary and Bulgaria (simplified).zip"     # CC BY 4.0, Lechner Knowledge Center
DISTRICTS, COUNTIES = ("106992", "107011", "106986", "107025", "106987"), ("107710",)      # the folders of the collection: districts of Austria, counties of 1835
NOT_HUNGARY = re.compile("Krain|Tirol|Lombardo|Böhmen|Galizien|Steiermark|Mähren|Küstenland|Kärnten|Österreich (ob|unter)|Dalmatien|schlesien")
ROOT_OF = {"AT": "AUT", "CZ": "CZE", "SK": "SVK", "HU": "HUN", "HR": "HRV", "SI": "SVN", "PL": "POL", "UA": "UKR", "RO": "ROU", "RS": "SRB", "IT": "ITA", "BA": "BIH", "ME": "MNE"}
PLACE = "PPL", "PPLA", "PPLA2", "PPLA3", "PPLA4", "PPLA5", "PPLC", "PPLL", "PPLF"
BOX = 8, 27.6, 42, 51.5                                                 # west, east, south, north
K = 5
FLAT = np.cos(np.radians(47))                                           # a degree of longitude in degrees of latitude, in the middle of the box
HUNGARIAN = "Hungary", "Transylvania", "Serbia", "Croatia"              # the lands of 1857 that had counties. "Serbia" is also the Banat and its frontier
BY_TOWN = "Lombardy", "Venetia"                                         # the maps have only whole provinces there
LANDS = {**divide.LANDS, "Galicia": "POL:Lesser POL:Subc POL:Silesian POL:Lublin UKR:L' UKR:Iv UKR:Tern", "Eastern Galicia": "POL:Subc POL:Lublin UKR:L' UKR:Iv UKR:Tern",
         "Austrian Silesia": "CZE:Moravsk CZE:Olom POL:Silesian", "Tyrol": "AUT:Tir AUT:Vor ITA:Bolz ITA:Trento ITA:Bell ITA:Bres"}
for land, more in ("Hungary, Kaschau", "POL:Lesser"), ("Hungary, Pressburg", "POL:Lesser"), ("Tyrol and Vorarlberg", "ITA:Bres"):    # Spiš, Orava, Valvestino
    LANDS[land] += " " + more
for frontier in ("Serbia and Temeser Banat", "Serbian-Banat Military Frontier"):                        # north of the Danube and the Sava
    LANDS[frontier] = LANDS[frontier].replace("SRB", "SRB:Severno-B SRB:Srednje SRB:Južno-B SRB:Zapadno SRB:Sremski SRB:Grad")
# Belgrade's land north of the Danube was marsh with hardly any people until 1945 (https://en.wikipedia.org/wiki/Pančevački_Rit)
MARSH = {"Deutsch-Banater": "SRB:Grad Beograd"}
# printed name: name on the map. Of Silesia and Tyrol we take the maps of 1907 and 1908, because a few districts are drawn apart only from 1901, 1904 and 1906 on
NAMES = {"Dobromil": "Bircza", "Lisko": "Lesko", "Saybusch": "Żywiec", "Stary Sambor": "Stare Miasto", "Limanova": "Limanowa", "Bielitz": "Bielietz", "Bielitz (Stadt)": "Bielietz (Stadt)"}
TABLES = (("Galicia", "galicia_1900.csv", "1900-12-31"), ("Austrian Silesia", "silesia_1900.csv", "1907-01-01"), ("Tyrol", "tyrol_1900.csv", "1908-01-01"))


def read(path):
    return list(csv.DictReader(open(HERE / path, encoding="utf-8")))


def tree(x, y):
    return shapely.STRtree(shapely.points(np.array(x, float) * FLAT, np.array(y, float)))


def nearest(t, x, y):
    (_, i), far = t.query_nearest(shapely.points(np.array(x, float) * FLAT, np.array(y, float)), return_distance=True, all_matches=False)
    return i, far


class Points:
    """The points on land, each with its region of today and its weight in each of the three ways."""

    def __init__(self, folder):
        lon, lat, region, people = divide.cells(folder)
        step = ((np.arange(K) + .5) / K - .5) / 12
        x, y = (lon[:, None] + np.tile(step, K)).ravel(), (lat[:, None] + np.repeat(step, K)).ravel()
        cell = np.repeat(np.arange(len(lon)), K * K)
        keep = (x > BOX[0]) & (x < BOX[1]) & (y > BOX[2]) & (y < BOX[3])
        x, y, cell = x[keep], y[keep], cell[keep]
        rough, t = np.full(len(x), "", "U40"), shapely.STRtree(shapely.points(x, y))
        for r in shapefile.Reader(str(folder / "borders/Natural Earth/ne_10m_admin_1_states_provinces"), encoding="utf-8").iterShapeRecords():
            b = r.shape.bbox
            if b[2] > BOX[0] and b[0] < BOX[1] and b[3] > BOX[2] and b[1] < BOX[3]:
                inside = t.query(shape(r.shape.__geo_interface__).buffer(0), "contains")
                if len(inside):                                         # a province of Natural Earth is the region that most of its cells have
                    rough[inside] = Counter(region[cell[inside]]).most_common(1)[0][0]
        land = rough != ""
        self.x, self.y, cell, rough = x[land], y[land], cell[land], rough[land]
        self.tree = tree(self.x, self.y)
        px, py, pr = [], [], []
        for code, iso in ROOT_OF.items():
            with zipfile.ZipFile(folder / f"datasets/GeoNames/{code} 2026-12-31.zip") as z, z.open(code + ".txt") as f:
                rows = [r for r in (line.decode("utf-8").split("\t") for line in f) if r[7] in PLACE and r[10]]
            rows = [r for r in rows if BOX[0] < float(r[5]) < BOX[1] and BOX[2] < float(r[4]) < BOX[3]]
            unit = [(r[10], r[11]) if code in ("IT", "RS") else r[10] for r in rows]
            if code == "HU":                                            # many places there still have the county that they had before 1978
                with zipfile.ZipFile(folder / COUNTIES_TODAY) as z:
                    of_today = shapely.STRtree([shape(f["geometry"]) for f in json.loads(z.read("HUN-ADM1_simplified.geojson"))["features"]])
                unit = of_today.query_nearest(shapely.points([float(r[5]) for r in rows], [float(r[4]) for r in rows]), all_matches=False)[1].tolist()
            at, votes = nearest(self.tree, [r[5] for r in rows], [r[4] for r in rows])[0], defaultdict(Counter)
            for u, i in zip(unit, at):
                if rough[i].startswith(iso):
                    votes[u][rough[i]] += 1
            for r, u in zip(rows, unit):                                # a unit of GeoNames is the region that most of its places lie in
                if u in votes:
                    px.append(float(r[5]))
                    py.append(float(r[4]))
                    pr.append(votes[u].most_common(1)[0][0])
        px, py, pr = np.array(px), np.array(py), np.array(pr)
        around = pr[cKDTree(np.column_stack([px * FLAT, py])).query(np.column_stack([px * FLAT, py]), 6)[1][:, 1:]]
        alone = (around != pr[:, None]).all(1) & (around == around[:, :1]).all(1)       # a wrong code: its five neighbours all lie in one other region
        print(f"GeoNames: {alone.sum()} of {len(pr)} places left out, their five neighbours lie in another region")
        px, py, pr = px[~alone], py[~alone], pr[~alone]
        self.region = pr[nearest(tree(px, py), self.x, self.y)[0]]
        self.ways = {"by_land": np.cos(np.radians(self.y)), "by_hyde": people[cell] / np.bincount(cell)[cell],
                     "by_places": np.bincount(nearest(self.tree, px, py)[0], minlength=len(self.x)).astype(float)}

    def same_places(self, inside):
        """Every country has a list of places of its own. So that they compare, a place counts for the land per place in its part of the old empire."""
        country = np.char.partition(self.region, ":")[:, 0]
        for c in np.unique(country):
            k = (country == c) & inside
            if self.ways["by_places"][k].any():
                self.ways["by_places"][country == c] *= self.ways["by_land"][k].sum() / self.ways["by_places"][k].sum()

    def without_cities(self, cities):
        """The people of a city that was counted alone do not belong to the district around it. So within .1 degrees of its centre HYDE may not
        have more people than in the middle of the ring around that."""
        hyde = self.ways["by_hyde"]
        for lon, lat in cities:
            far = np.hypot((self.x - lon) * FLAT, self.y - lat)
            near, ring = far < .1, (far >= .1) & (far < .25)
            hyde[near] = np.minimum(hyde[near], np.median(hyde[ring]))

    def villages(self, without=()):
        """The people of Romania's villages and towns of 1930, each at the nearest point. without: [(lon, lat)] of towns that were counted apart."""
        rows = [r for r in read("eastern_1900/romania_villages.csv")
                if not any(r["kind"] == "town" and abs(float(r["lon"]) - a) < .05 and abs(float(r["lat"]) - b) < .05 for a, b in without)]
        return np.bincount(nearest(self.tree, [r["lon"] for r in rows], [r["lat"] for r in rows])[0], [float(r["people"]) for r in rows], len(self.x))

    def allowed(self, land):
        """A district can only lie in the regions that its land touched (LANDS)."""
        return np.logical_or.reduce([np.char.startswith(self.region, p.replace("+", " ")) for p in LANDS[land].split()])


def borders(folder, points, sets, day):
    """Which old unit encloses each point (-1: none), and for every unit its name and its lands. Where two files hold the same land, the first one counts."""
    inside, units = np.full(len(points.x), -1), []
    with zipfile.ZipFile(folder / MAPS) as z:
        for name in sorted(z.namelist()):
            m = re.search(r"/(\d{6})/.+__(\d{4}-\d\d-\d\d)_(\d{4}-\d\d-\d\d)\.geojson$", name)
            if not m or m[1] not in sets or not m[2] <= day <= m[3]:
                continue
            d = json.loads(z.read(name))
            lands = " ".join(p["name"] for p in d["properties"]["parents"])
            if sets == COUNTIES and NOT_HUNGARY.search(lands):
                continue
            i = points.tree.query(shapely.transform(shape(d["geometry"]).buffer(0), lambda c: c * [FLAT, 1]), "contains")
            i = i[inside[i] < 0]
            if len(i):
                inside[i] = len(units)
                units.append((d["properties"]["name"], lands))
    return inside, units


def spread(points, owner, units, villages=None):
    """{unit: {region: [its part in each of the three ways, and the part that we take]}}: their middle, but inside Romania by the villages (weights).
    owner: the number of the unit of every point."""
    out = {}
    for u in units:
        k = np.nonzero(np.isin(owner, units[u]))[0]
        ways = []
        for weight in points.ways.values():
            share = Counter()
            for r, n in zip(points.region[k], weight[k]):
                share[str(r)] += n
            total = sum(share.values())
            share = {r: n / total for r, n in share.items() if n >= .01 * total} if total else {}
            ways.append({r: n / sum(share.values()) for r, n in share.items()})
        if not any(ways):
            out[u] = {}
            continue
        ways = [w or next(v for v in ways if v) for w in ways]
        part = {r: sum(w.get(r, 0) for w in ways) / 3 for r in set().union(*ways)}
        rou = sum(n for r, n in part.items() if r[:3] == "ROU")
        if villages is not None and rou:
            there = Counter()
            for r, n in zip(points.region[k], villages[k]):
                there[str(r)] += n * (r[:3] == "ROU")
            there = {r: n for r, n in there.items() if n and n >= .01 * sum(there.values())}
            if there:
                part = {**{r: n for r, n in part.items() if r[:3] != "ROU"}, **{r: rou * n / sum(there.values()) for r, n in there.items()}}
        out[u] = {r: [*(w.get(r, 0) for w in ways), part.get(r, 0)] for r in sorted({*part, *set().union(*ways)})}
    return out


def rows_of(shares):
    """What is left after rounding goes to the largest part."""
    for unit, regions in shares.items():
        parts = {r: round(w[3], 3) for r, w in regions.items()}
        parts[max(parts, key=parts.get)] += round(1 - sum(parts.values()), 3)
        for r, w in regions.items():
            yield [*unit, r, *(round(x, 3) for x in w[:3]), round(parts[r], 3)]


def year_1857(folder, points):
    """The owner of every point among the towns of 1857, and the towns of every district."""
    seats = [r for r in read("before_1870/seats.csv") if r["land"] != "Prussia" and r["land"] not in BY_TOWN]
    in_austria, austria = borders(folder, points, DISTRICTS, "1868-12-31")
    in_hungary, hungary = borders(folder, points, COUNTIES, "1849-01-01")
    inside = np.where(in_austria >= 0, in_austria, np.where(in_hungary >= 0, in_hungary + len(austria), -1))
    points.same_places(inside >= 0)

    def border_of(rows, units):
        k = np.nonzero(np.isin(inside, units))[0]
        i, far = nearest(tree(points.x[k], points.y[k]), [r["lon"] for r in rows], [r["lat"] for r in rows])
        return inside[k[i]], far * 111.2

    hungarian = [r["land"].startswith(HUNGARIAN) for r in seats]
    for side, units in ((True, range(len(austria), len(austria) + len(hungary))), (False, range(len(austria)))):
        rows = [r for r, h in zip(seats, hungarian) if h == side]
        for r, u in zip(rows, border_of(rows, list(units))[0]):
            r["border"] = u
    votes = defaultdict(Counter)
    for r in seats:
        votes[r["border"]][r["land"]] += 1
    land = {u: v.most_common(1)[0][0] for u, v in votes.items()}
    for r in seats:
        if land[r["border"]] != r["land"] and r["land"] in land.values():
            (u,), (far,) = border_of([r], [u for u, v in land.items() if v == r["land"]])
            if far < 4.4:                                               # .04 degrees
                print(f"{r['unit']} ({r['land']}) lies {far:.1f} km behind its own border")
                r["border"] = u
    towns = sorted({(r["land"], float(r["lon"]), float(r["lat"])) for r in seats})
    kreis, here = defaultdict(set), defaultdict(set)
    for r in seats:
        r["town"] = towns.index((r["land"], float(r["lon"]), float(r["lat"])))
        kreis[r["land"], r["kreis"]].add(r["town"])
    for r in seats:
        here[r["border"]] |= kreis[r["land"], r["kreis"]] if r["border"] >= len(austria) and r["kreis"] not in ("Regiments", "Towns") else {r["town"]}
    allowed = {x: points.allowed(x) for x in {t[0] for t in towns}}
    owner = np.full(len(points.x), -1)
    for u in np.unique(inside[inside >= 0]):
        k = np.nonzero(inside == u)[0]
        best = np.full(len(k), np.inf)
        for i in here.get(u) or [i for i, t in enumerate(towns) if not t[0].startswith(HUNGARIAN)]:        # the land around a city that lay in a border of its own
            d = np.hypot((points.x[k] - towns[i][1]) * np.cos(np.radians(points.y[k])), points.y[k] - towns[i][2])
            d[~allowed[towns[i][0]][k]] = np.inf
            closer = d < best
            best[closer], owner[k[closer]] = d[closer], i
    print(f"1857: {len(austria)} districts and {len(hungary)} counties on the map, {(owner >= 0).sum() / (inside >= 0).sum():.1%} of their points have a town")
    units = defaultdict(list)
    for r in seats:
        units[r["land"], r["kreis"], r["unit"]].append(r["town"])
        owner[(owner == r["town"]) & (points.region == MARSH.get(r["unit"]))] = -1
    return owner, units, seats


def city(unit):
    return unit[1] == "Towns" or "Stadt" in unit[2]


def plain(name):
    return "".join(c for c in unicodedata.normalize("NFD", NAMES.get(name, name).lower().replace("ł", "l")) if c.isalpha())


def year_1900(folder, points):
    shares = {}
    for land, file, day in TABLES:
        inside, units = borders(folder, points, DISTRICTS, day)
        km2 = np.bincount(inside[inside >= 0], points.ways["by_land"][inside >= 0]) * (111.2 / 12 / K) ** 2
        inside[~points.allowed(land)] = -1
        number = defaultdict(list)                                      # a district can have several files, when it changed
        for i, (name, lands) in enumerate(units):
            if re.search({"Galicia": "Galizien", "Austrian Silesia": "schlesien|Oppeln", "Tyrol": "Tirol"}[land], lands):       # the map has Jägerndorf under Oppeln
                number[plain(name.replace("-Land", ""))].append(i)
        mine, miss = {}, []
        for r in read("eastern_1900/printed/" + file):
            if r["district"] != "Total":
                name = re.sub(r"(.+), Stadt", r"\1 (Stadt)", r["district"]).replace("Umgebung", "Landbezirk")
                mine[land, r["district"]] = number.pop(plain(name), None) or number.pop(plain(name + " (Landbezirk)"))
                miss.append((sum(km2[i] for i in mine[land, r["district"]]) / float(r["km2"]) - 1, r["district"]))
        print(f"{land}: {len(mine)} districts, left on the map {[units[i][0] for v in number.values() for i in v]}; their area beside the printed one: "
              f"{np.mean([abs(m) for m, _ in miss]):.1%} off on average, most {', '.join(f'{d} {m:+.0%}' for m, d in sorted(miss, key=lambda m: -abs(m[0]))[:4])}")
        shares.update(spread(points, inside, mine))
    # The mines of Freistadt lie in the Czech part. So the Polish part is counted by its five municipalities, not by the land
    here = sum(int(r["people"]) for r in read("eastern_1900/printed/freistadt_1900.csv"))
    here /= next(int(r["people"]) for r in read("eastern_1900/printed/silesia_1900.csv") if r["district"] == "Freistadt")
    shares["Austrian Silesia", "Freistadt"] = {"CZE:Moravskoslezský": [1 - here] * 4, "POL:Silesian": [here] * 4}
    return shares


def weights_test(points, owner, units):
    """The districts of 1857 inside Romania: which way puts the people of 1930 into the right region?"""
    true, rou = points.villages(), np.char.startswith(points.region, "ROU")
    shares = spread(points, np.where(rou, owner, -1), {u: t for u, t in units.items() if not city(u)})
    size, right = Counter(), defaultdict(Counter)
    for u in shares:
        for r, n in zip(points.region[k := np.isin(owner, units[u]) & rou], true[k]):
            size[u] += n
            right[u][str(r)] += n
    of = {"by_land": [0], "by_hyde": [1], "by_places": [2], "land and HYDE": [0, 1], "all three": [0, 1, 2]}
    for way, columns in of.items():
        wrong, ours, true_ = 0, Counter(), Counter()
        for u in right:
            if size[u]:
                for r in {*shares[u], *right[u]}:
                    n = size[u] * np.mean([shares[u][r][c] for c in columns]) if r in shares[u] else 0
                    wrong += abs(n - right[u][r]) / 2
                    ours[r] += n
                    true_[r] += right[u][r]
        off = [abs(ours[r] / n - 1) for r, n in true_.items() if n > 20000]
        print(f"{way:14} {wrong / sum(size.values()):.1%} of the people in the wrong region, a region is {np.mean(off):.1%} off on average, {max(off):.0%} at most")


def main(folder, test=False):
    points = Points(folder)
    owner, units, seats = year_1857(folder, points)
    apart = [(float(r["lon"]), float(r["lat"])) for r in seats if city((r["land"], r["kreis"], r["unit"]))]
    points.without_cities(apart)
    if test:
        return weights_test(points, owner, units)
    shares = spread(points, owner, {u: t for u, t in units.items() if not city(u)}, points.villages(apart))
    head = ["region_id", *points.ways, "part"]
    write("before_1870/by_map.csv", [["land", "kreis", "unit", *head], *rows_of({u: s for u, s in shares.items() if s})])
    print("without a point of their own:", [u[2] for u, s in shares.items() if not s])
    write("eastern_1900/by_map.csv", [["land", "unit", *head], *rows_of(year_1900(folder, points))])


def write(name, rows):
    with open(HERE / name, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)
    print(name, len(rows) - 1, "rows")


if __name__ == "__main__":
    main(Path(sys.argv[1]), "--test" in sys.argv)
