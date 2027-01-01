"""Which part of every Austrian district of 1857 and of every eastern Prussian Kreis of 1849 lies in which region of today?

Since 1 January 2027 ../old_maps.py does this better for most of Austria-Hungary. Here are the two ways without a map, and seats.csv helps in both. It names the town of
every district, with its number in GeoNames (CC BY 4.0) and its region of today.
  by_town: the whole district goes to the region of its town.
  by_cells: every cell of our map belongs to the nearest of these towns, among the towns of the old land that it lay in (LANDS).
            The part of a district in a region is the part of its people there, by the people per cell of HYDE 3.5 in 1800.
We take the middle of the two. README.md says how far each way is off where a statistics office has the right answer. Only by_town:
Italy, Tyrol, Carniola and the Littoral, where the borders of today follow the old districts and the cells near the sea are rough
(but not the land around Gorizia, which is Slovenian today), towns that were counted alone, and Kreise wholly in Germany. Only by_cells:
Ratibor, because its land of Hlučín, Czech today, is drawn on the map by hand. Where a region of today lay in several old
states, the districts of today (powiat, raion) say on which side each cell was (SIDES).

  python research/timespan/counts/before_1870/divide.py FOLDER     FOLDER holds the files of the private data set

Writes divided.csv: land, kreis, unit, region_id, by_town and by_cells (the part of the unit's people in this region in each of
the two ways), part (the one we take); and covered.csv: which part of a region's people of 1800 lived in the old state: Austria,
Prussia, three parts of the Kingdom of Poland, and Schleswig.
"""
import csv
import gzip
import io
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np
import shapefile
from matplotlib.path import Path as Line
from scipy.ndimage import distance_transform_edt, label

HERE = Path(__file__).parent
ROOT = HERE.parents[3]
GOVERNORATES = "borders/Sablin and others 2015 - Transcultural Empire, governorates 1897 and provinces 1926.zip"
BOX = 8, 33, 42, 57
# the regions of today that each old land can touch: the first letters of their region_id
LANDS = {
    "Bohemia": "CZE", "Moravia": "CZE", "Silesia": "CZE:Moravsk CZE:Olom POL:Silesian", "Bukovina": "UKR:Chern ROU:Suceava",
    "Eastern Galicia": "UKR:L' UKR:Iv UKR:Tern POL:Subc", "Western Galicia": "POL:Less POL:Subc POL:Silesian",
    "Carinthia": "AUT:K SVN ITA:Udine", "Carniola": "SVN", "Littoral": "SVN HRV:Istar HRV:Prim ITA:Go ITA:Tri ITA:Udine",
    "Lombardy": "ITA:Berg ITA:Bres ITA:Como ITA:Crem ITA:Lecco ITA:Lodi ITA:Mant ITA:Mil ITA:Monza ITA:Pavia ITA:Sond ITA:Var",
    "Venetia": "ITA:Bell ITA:Pad ITA:Pord ITA:Rov ITA:Trev ITA:Ud ITA:Venez ITA:Veron ITA:Vic",
    "Lower Austria": "AUT:Nieder CZE:Jiho", "Upper Austria": "AUT:Ober", "Salzburg": "AUT:Salz", "Styria": "AUT:Stei SVN",
    "Tyrol and Vorarlberg": "AUT:Tir AUT:Vor ITA:Bolz ITA:Trento ITA:Bell", "Transylvania": "ROU",
    "Serbia and Temeser Banat": "SRB ROU:Tim ROU:Car ROU:Arad ROU:Hun HUN HRV:Vuk", "Serbian-Banat Military Frontier": "SRB ROU:Car ROU:Mehed",
    "Hungary, Grosswardein": "HUN ROU UKR:Trans", "Hungary, Kaschau": "HUN SVK UKR:Trans ROU:Sat ROU:Mara",
    "Hungary, Oedenburg": "HUN AUT:Burg SVN HRV:Osj SVK:Brat", "Hungary, Pest-Ofen": "HUN", "Hungary, Pressburg": "SVK HUN",
    "Dalmatia": "HRV:Zad HRV:Šib HRV:Spl HRV:Dub MNE:Cet",          # these two only to test the ways, see compare.py
    "Croatia-Slavonia": "HRV:Bje HRV:Bro HRV:Kar HRV:Kop HRV:Kra HRV:Lic HRV:Osj HRV:Pri HRV:Sis HRV:Var HRV:Vir HRV:Vuk HRV:Zag",
    "Prussia": "POL RUS:Kal LTU:Klaip LTU:Taur DEU:Brand DEU:Meck DEU:Sachsen CZE:Moravsk"}
BY_TOWN = "Carniola", "Littoral", "Lombardy", "Venetia", "Tyrol and Vorarlberg"
AUSTRIAN_ROMANIA = "Alba Arad Bihor Bistrita-Nasaud Brasov Caras-Severin Cluj Covasna Harghita Hunedoara Maramures Mehedinti Mures Salaj Satu+Mare Sibiu Suceava Timis"
AUSTRIAN_SERBIA = "Severno-Banatski Srednje-Banatski Južno-Banatski Severno-Bački Zapadno-Bački Južno-Bački Sremski"
# the governorates of 1851, joined so that the borders moved in 1867 do not matter, from those of 1897
POLAND = {"Warsaw and Radom": "Варшавская Калишская Петроковская Радомская Келецкая", "Lublin": "Люблинская Седлецкая",
          "Plock and Augustów": "Плоцкая Ломжинская Сувалкская"}
RUSSIAN = "POL:Łódź", "POL:Masovian", "POL:Lublin", "POL:Podl", "POL:Święt"         # Congress Poland, apart from strips that the borders of the time leave open
# Regions of today where the free drawing of 1897 is too rough: country and region in GeoNames, the old state, and the districts of today (powiat, raion:
# 4 digits) that lay elsewhere, then single communes (gmina: 6 digits) of a district that the border cuts. "drawn": cut, as in the drawing.
# No Prussian or Austrian town of seats.csv lies in a district or commune called Russian. Communes: the pages of these places in the Polish Wikipedia.
SIDES = {"POL:Silesian": ("PL", "83", "Prussia", {"Austria": "2402 2403 2417 2461 2468",                # Bielsko, Cieszyn, Żywiec, Jaworzno
                                                  "Петроковская": "2401 2404 2406 2409 2416 2464 2465 2475 241306"}),   # Będzin, Częstochowa, Kłobuck, Myszków, Zawiercie, Dąbrowa, Sosnowiec; Ożarowice
         "POL:Greater Poland": ("PL", "86", "Prussia", {"Калишская": "3007 3009 3010 3023 3027 3061 3062 302001 303004",      # Kalisz, Koło, Konin, Słupca, Turek; Chocz, Pyzdry
                                                       "Prussia": "302303 302305 302307"}),                       # Orchowo, Powidz, Strzałkowo
         "POL:Kuyavian-Pomeranian": ("PL", "73", "Prussia", {"Варшавская": "0401 0411 0418 0464",       # Aleksandrów, Radziejów, Włocławek
                                                             "Плоцкая": "0405 0408 0412 040208 040209 041503 041507",    # Golub-Dobrzyń, Lipno, Rypin; Osiek, Świedziebnia, Czernikowo, Obrowo
                                                             "Prussia": "040504"}),                      # Kowalewo
         "POL:Lesser Poland": ("PL", "77", "Austria", {"Келецкая": "1208 1212 1214", "drawn": "1206"}),  # Miechów, Olkusz, Proszowice; Kraków without the city
         "POL:Subcarpathian": ("PL", "80", "Austria", {"Люблинская": "181201 181204 181805"}),        # Harasiuki, Krzeszów, Zaklików
         "UKR:L'viv": ("UA", "15", "Austria", {}),
         "UKR:Ternopil'": ("UA", "22", "Austria", {"Волынская": "6102"})}                                  # Kremenets
CUT = "Usedom-Wollin", "Randow", "Guben", "Sorau", "Görlitz", "Rothenburg"          # Kreise on both sides of the Oder and the Neisse
# German towns behind them, whose Kreise are not in seats.csv: Prenzlau, Angermünde, Bad Freienwalde, Beeskow, Löbau, Zittau
BEHIND = (13.864, 53.317), (13.999, 53.015), (14.030, 52.787), (14.246, 52.173), (14.667, 51.095), (14.807, 50.896)


def cells(folder):
    """The cells of our map with their region and the people of HYDE in 1800. A piece of coast without a region gets the nearest one."""
    with zipfile.ZipFile(folder / "maps/HYDE 3.5/1800AD_pop.zip") as z, z.open("popc_1800AD.asc") as f:
        head = [f.readline().split() for _ in range(6)]
        top, left = int((90 - BOX[3]) * 12), int((BOX[0] + 180) * 12)
        rows = [line for i, line in enumerate(f) if top <= i < top + (BOX[3] - BOX[2]) * 12]
    people = np.array([np.array(r.split()[left:left + (BOX[1] - BOX[0]) * 12], float) for r in rows])
    region = np.full(people.shape, "", "U40")
    with gzip.open(ROOT / "open_map" / "cells.csv.gz", "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            i, a, b = int(r["row"]) - top, int(r["first_col"]) - left, int(r["last_col"]) - left
            if 0 <= i < len(region) and b >= 0:
                region[i, max(a, 0):b + 1] = r["region_id"]
    sea = people == float(head[5][1])
    piece, _ = label(~sea & (region == ""), np.ones((3, 3)))
    coast = (piece > 0) & (np.bincount(piece.ravel())[piece] < 100)
    near = distance_transform_edt(region == "", (1, .6), return_distances=False, return_indices=True)
    region[coast] = region[tuple(near)][coast]
    row, col = np.nonzero(region != "")
    return (left + col + .5) / 12 - 180, 90 - (top + row + .5) / 12, region[row, col], np.maximum(people[row, col], 0) + .02


def russian(folder, lon, lat):
    """In which governorate of the Russian Empire of 1897 does each cell lie? Empty outside the empire."""
    with zipfile.ZipFile(folder / GOVERNORATES) as z:
        names = {n.rsplit("/", 1)[-1]: n for n in z.namelist()}
        files = {k: io.BytesIO(z.read(names["1897RussianEmpire." + k])) for k in ("shp", "shx", "dbf")}
    hit = np.full(len(lon), "", "U40")
    for record in shapefile.Reader(**files, encoding="utf-8").iterShapeRecords():
        s = record.shape
        if s.bbox[0] < 31 and s.bbox[2] > 17 and s.bbox[1] < 57 and s.bbox[3] > 44:
            ends, points, one = [*s.parts, len(s.points)], np.array(s.points)[:, :2], np.zeros(len(lon), bool)
            for a, b in zip(ends, ends[1:]):
                one ^= Line(points[a:b]).contains_points(np.c_[lon, lat])
            hit[one] = record.record[0]
    return hit


def sides(folder, lon, lat, region):
    """In which old state, or governorate, each cell of the regions in SIDES lay: that of the commune or district of today of the nearest place in GeoNames."""
    out = np.full(len(lon), "", "U40")
    for name, (country, admin1, state, others) in SIDES.items():
        with zipfile.ZipFile(folder / f"datasets/GeoNames/{country} 2026-12-31.zip") as z, z.open(country + ".txt") as f:
            rows = [r for r in (line.decode("utf-8").split("\t") for line in f) if r[6] == "P" and r[10] == admin1 and r[11]]
        x, y = np.array([float(r[5]) for r in rows]), np.array([float(r[4]) for r in rows])
        of = {code: other for other, codes in others.items() for code in codes.split()}
        for i in np.nonzero(region == name)[0]:
            near = np.hypot((x - lon[i]) * np.cos(np.radians(lat[i])), y - lat[i]).argmin()
            out[i] = of.get(rows[near][12]) or of.get(rows[near][11], state)
    return out


def main(folder):
    lon, lat, region, people = cells(folder)
    starts = {}

    def at(prefixes):
        """The cells of all regions whose region_id begins like one of these."""
        out = np.zeros(len(region), bool)
        for p in prefixes:
            p = p.replace("+", " ")
            if p not in starts:
                starts[p] = np.char.startswith(region, p)
            out |= starts[p]
        return out

    empire, side = russian(folder, lon, lat), sides(folder, lon, lat, region)
    side[side == "drawn"] = ""
    empire = np.where(side == "", empire, np.where(np.isin(side, ("Prussia", "Austria")), "", np.char.add(side, " губерния")))
    outside = (empire != "") | at(RUSSIAN)
    outside |= at(["ROU"]) & ~at("ROU:" + r for r in AUSTRIAN_ROMANIA.split())
    outside |= at(["ROU:Mehedinti"]) & ~((lon < 22.55) & (lat > 44.6))                          # only Orșova was Austrian
    outside |= at(["ROU:Suceava"]) & (lat < 47.45) & (lon > 25.9)                               # Fălticeni was Moldavian
    zemun = at(["SRB:Grad Beograd"]) & (lat > 44.8) & (lon < 20.42)
    outside |= at(["SRB"]) & ~at("SRB:" + r for r in AUSTRIAN_SERBIA.split()) & ~zemun
    hlucin = at(["CZE:Moravsk"]) & (lon > 17.95) & (lon < 18.32) & (lat > np.maximum(49.95 - .32 * (lon - 17.95), 49.87))   # Prussian until 1920

    seats = defaultdict(list)                                                                   # several units in one town share its cells
    for r in csv.DictReader(open(HERE / "seats.csv", encoding="utf-8")):
        seats[r["land"], float(r["lon"]), float(r["lat"])].append(r)
    towns = list(seats) + [("behind", *p) for p in BEHIND]
    best, owner = np.full(len(lon), 75.), np.full(len(lon), -1)                                 # no cell farther than 75 km
    for i, (land, x, y) in enumerate(towns):
        if land == "behind":
            allowed = at(["DEU"])
        else:
            allowed = at(LANDS[land].split())
            if land == "Prussia":
                allowed &= ~at(["CZE"]) | hlucin
                if seats[towns[i]][0]["region_id"][:3] != "DEU" and not {r["unit"] for r in seats[towns[i]]} & set(CUT):
                    allowed &= ~at(["DEU"])
                elif not {r["unit"] for r in seats[towns[i]]} & set(CUT):
                    allowed &= at(["DEU"])
            elif land in ("Moravia", "Silesia"):
                allowed &= ~hlucin
        allowed &= (side == "") | (side == ("Prussia" if land == "Prussia" else "Austria"))
        d = np.hypot((lon - x) * 111.2 * np.cos(np.radians(lat)), (lat - y) * 111.2)
        k = allowed & ~outside & (d < best)
        best[k], owner[k] = d[k], i

    inside = defaultdict(lambda: defaultdict(float))
    for i, r, n in zip(owner, region, people):
        if i >= 0:
            inside[i][str(r)] += n
    # units with several towns (the regiments): their cells together
    units = {}
    for i, town in enumerate(towns[:len(seats)]):
        for r in seats[town]:
            u = units.setdefault((r["land"], r["kreis"], r["unit"]), (defaultdict(float), []))
            u[1].append(r["region_id"])
            for region_id, n in (inside[i] or {r["region_id"]: 1}).items():
                u[0][region_id] += n
    table = [["land", "kreis", "unit", "region_id", "by_town", "by_cells", "part"]]
    for (land, kreis, unit), (found, homes) in units.items():
        total = sum(found.values())
        found = {r: n for r, n in found.items() if n / total >= .01 or r in homes}
        total = sum(found.values()) or 1
        town = land in BY_TOWN and unit != "Görz, Umgebung" or kreis == "Towns" or "Stadt" in unit or land == "Prussia" and homes[0][:3] == "DEU" and unit not in CUT
        for r in sorted({*found, *homes}):
            a, b = homes.count(r) / len(homes), found.get(r, 0) / total
            table.append([land, kreis, unit, r, round(a, 3), round(b, 3), round(a if town else b if unit == "Ratibor" else (a + b) / 2, 3)])
    write("divided.csv", table)

    whole, state = defaultdict(float), defaultdict(float)
    prussian = np.array([0 <= i < len(seats) and towns[i][0] == "Prussia" for i in owner])
    austrian = np.array([0 <= i < len(seats) and towns[i][0] != "Prussia" for i in owner])
    for r, n, p, a in zip(region, people, prussian, austrian):
        whole[str(r)] += n
        state["Prussia", str(r)] += n * p
        state["Austria", str(r)] += n * a
    for name, old in POLAND.items():
        for governorate in old.split():
            k = (empire == governorate + " губерния") & (owner < 0)
            for r, n in zip(region[k], people[k]):
                state[name, str(r)] += n
    # the Duchy of Schleswig: north of the Eider and its canal, south of the Kongeå
    k = at(["DEU:Schleswig"]) & (lat > 54.33) & (lon < 10.15) | at(["DNK:Syddanmark"]) & (lat < 55.42) & (lon < 9.7) | at(["DNK:Syddanmark"]) & (lat < 55.1) & (lon < 10.1)
    for r, n in zip(region[k], people[k]):
        state["Schleswig", str(r)] += n
    # Łódź, Świętokrzyskie, Masovian and Lublin lay in the Kingdom as a whole: strips that the borders of the time leave open are shared out
    for r in RUSSIAN:
        old = [k for k in state if k[0] in POLAND and k[1].startswith(r) and not r.startswith("POL:Podl")]
        there = sum(state[k] for k in old)
        for k in old:
            state[k] *= whole[k[1]] / there
    write("covered.csv", [["state", "region_id", "of_region"], *([s, r, round(n / whole[r], 3)] for (s, r), n in sorted(state.items()) if n / whole[r] > .01)])


def write(name, table):
    with open(HERE / name, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(table)
    print(name, len(table) - 1, "rows")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
