"""Sums HYDE 3.5 over the regions of the test and writes baselines/hyde35_regions.csv.

You only need this to rebuild the file. It wants two folders:
  --hyde    files from https://public.yoda.uu.nl/geo/UU01/F45D44.html, not unpacked:
            1000AD_pop.zip 1300AD_pop.zip 1400AD_pop.zip 1600AD_pop.zip 1700AD_pop.zip 1800AD_pop.zip 2020AD_pop.zip,
            general_files.zip and subpop_4apr2025 (.csv or .txt)
  --shapes  ne_10m_admin_0_countries and ne_10m_admin_1_states_provinces (Natural Earth),
            uk-ceremonial-counties.geojson and ireland-counties.geojson, and Province_1911 (Istat, borders of 1911,
            https://www.istat.it/notizia/confini-statistico-amministrativi-analisi-storica/)
            and "HALC 1500.gpkg" (Historical Atlas of the Low Countries, https://doi.org/10.34894/BTKFHV)
Run `python -m hidden_census fetch` first. This tool also needs shapely, pyshp and pyproj.

HYDE has one map per century before 1700, so the nearest map year is used.
For years without a downloaded map, HYDE's own province totals of that year are spread like the nearest map.
"""
import argparse
import io
import json
import re
import sqlite3
import sys
import unicodedata
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import shapefile
import shapely
import shapely.geometry as sg

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from hidden_census import data  # noqa: E402

A = argparse.ArgumentParser()
A.add_argument("--hyde", type=Path, required=True)
A.add_argument("--shapes", type=Path, required=True)
O = A.parse_args()
MAPS = (1000, 1300, 1400, 1600, 1700, 1800, 2020)
SHAPE = (2160, 4320)
_grid = {}


def asc(zip_name: str, member: str) -> np.ndarray:
    b = zipfile.ZipFile(O.hyde / zip_name).read(member)
    pos = 0
    for _ in range(6):
        pos = b.index(b"\n", pos) + 1
    a = np.array(b[pos:].split(), dtype=np.float64)
    a[a == -9999] = 0
    return a.reshape(SHAPE)


SUB = asc("general_files.zip", "general_files/sub_iso_cr.asc").astype(np.int64)
_, INV = np.unique(SUB.ravel(), return_inverse=True)
CODES = np.unique(SUB.ravel())
_t = next(p for p in O.hyde.iterdir() if p.name.startswith("subpop"))
PROV = pd.read_csv(_t).rename(columns=lambda c: c if c == "isolink" else int(c[1:]))
PROV = PROV.set_index(PROV.pop("isolink").astype(int))


def grid(y: int) -> np.ndarray:
    if y not in _grid:
        if y in MAPS:
            _grid[y] = asc(f"{y}AD_pop.zip", f"popc_{y}AD.asc")
        else:
            g = grid(min(MAPS, key=lambda m: abs(m - y))).ravel()
            have = np.bincount(INV, weights=g)
            want = PROV[y].reindex(CODES).fillna(0).to_numpy() * 1000
            _grid[y] = (g * np.divide(want, have, out=np.zeros_like(have), where=have > 0)[INV]).reshape(SHAPE)
    return _grid[y]


def norm(s) -> str:
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", s.replace("'", "").replace("-", " ")).strip()


ADM1 = shapefile.Reader(str(O.shapes / "ne_10m_admin_1_states_provinces.shp"), encoding="utf-8", encodingErrors="replace")
ADM0 = shapefile.Reader(str(O.shapes / "ne_10m_admin_0_countries.shp"), encoding="utf-8", encodingErrors="replace")
PART = [(r["admin"], norm(r["name"]), i) for i, r in enumerate(ADM1.iterRecords())]
LAND = [(r["ADMIN"], i) for i, r in enumerate(ADM0.iterRecords())]


def shape(reader, i):
    return sg.shape(reader.shape(i).__geo_interface__).buffer(0)


def modern(country: str, region_of: dict[str, str]):
    """Present-day provinces that make up a region of the test."""
    missing = set(region_of) - {n for a, n, _ in PART if a == country}
    if missing:
        raise SystemExit(f"{country}: no such province in the map: {missing}")
    return [(region_of.get(n), shape(ADM1, i)) for a, n, i in PART if a == country]


def points(polygons, skip: set[str], box, k=3):
    """Cuts every map square into k x k points and shares its people among the points on land."""
    s, n, w, e = box
    area, polygons = sg.box(w - 0.3, s - 0.3, e + 0.3, n + 0.3), list(polygons)
    for name, i in LAND:
        if name not in skip and (z := shape(ADM0, i)).intersects(area):
            polygons.append((None, z.intersection(area)))
    st = 1 / 12 / k
    la, lo = np.arange(round(s * 12) / 12 + st / 2, n, st), np.arange(round(w * 12) / 12 + st / 2, e, st)
    lo, la = (x.ravel() for x in np.meshgrid(lo, la))
    q, region, land = shapely.points(lo, la), np.full(lo.size, None, object), np.zeros(lo.size, bool)
    for name, g in polygons:
        shapely.prepare(g)
        inside = shapely.contains(g, q)
        land |= inside
        if name is not None:
            region[inside] = name
    cell = ((90 - la) * 12).astype(int) * SHAPE[1] + ((lo + 180) * 12).astype(int)
    keep = land & (region != None)  # noqa: E711
    return cell[keep], region[keep], np.bincount(cell[land], minlength=SHAPE[0] * SHAPE[1])


def flip(d: dict[str, str]) -> dict[str, str]:
    return {p: k for k, v in d.items() for p in v.split(", ")}


ENGLAND = flip({
    "North West": "Cumbria, Lancashire, Greater Manchester, Merseyside, Cheshire",
    "North East & Yorkshire": "Northumberland, Tyne and Wear, Durham, County Durham, North Yorkshire, West Yorkshire, South Yorkshire, East Riding of Yorkshire",
    "East Midlands": "Derbyshire, Nottinghamshire, Leicestershire, Rutland, Northamptonshire, Lincolnshire",
    "West Midlands": "Shropshire, Staffordshire, Herefordshire, Worcestershire, Warwickshire, West Midlands",
    "East": "Norfolk, Suffolk, Cambridgeshire, Bedfordshire",
    "South East & London": "Greater London, City of London, Essex, Hertfordshire, Surrey, Kent, East Sussex, West Sussex",
    "South": "Hampshire, Isle of Wight, Berkshire, Oxfordshire, Buckinghamshire, Wiltshire, Dorset",
    "South West": "Devon, Somerset, Gloucestershire, Bristol, City of Bristol"})  # without Cornwall, as in the test
CHINA = {**{p: p.title() for p in "anhui shandong henan shanxi hubei hunan jiangxi zhejiang fujian guangxi guizhou yunnan".split()},
         "jiangsu": "Jiangsu", "shanghai": "Jiangsu", "hebei": "Zhili", "beijing": "Zhili", "tianjin": "Zhili",
         "sichuan": "Sichuan", "chongqing": "Sichuan", "guangdong": "Guangdong", "hainan": "Guangdong"}
JAPAN = flip({
    "Tohoku": "aomori, iwate, miyagi, akita, yamagata, fukushima", "Kanto": "ibaraki, tochigi, gunma, saitama, chiba, tokyo, kanagawa",
    "Hokuriku": "niigata, toyama, ishikawa, fukui", "Chubu": "yamanashi, nagano, gifu, shizuoka, aichi",
    "Kansai": "mie, shiga, kyoto, osaka, hyogo, nara, wakayama", "Chugoku": "tottori, shimane, okayama, hiroshima, yamaguchi",
    "Shikoku": "tokushima, kagawa, ehime, kochi", "Kyushu": "fukuoka, saga, nagasaki, kumamoto, oita, miyazaki, kagoshima"})
SWEDEN = {"stockholm": "Stockholm", "uppsala": "Uppsala", "sodermanland": "Södermanland", "ostergotland": "Östergötland",
          "jonkoping": "Jönköping", "kronoberg": "Kronoberg", "kalmar": "Kalmar", "gotland": "Gotland", "blekinge": "Blekinge",
          "halland": "Halland", "vastmanland": "Västmanland", "dalarna": "Dalarna", "skane": "Skåne", "vastra gotaland": "West",
          "varmland": "Värmland & Örebro", "orebro": "Värmland & Örebro", "gavleborg": "Middle North", "vasternorrland": "Middle North",
          "jamtland": "Middle North", "vasterbotten": "Far North", "norrbotten": "Far North"}


NETHERLANDS = {"drenthe": "Drenthe", "friesland": "Friesland", "gelderland": "Gelderland", "groningen": "Groningen",
               "noord holland": "Holland", "zuid holland": "Holland", "limburg": "Limburg", "noord brabant": "North-Brabant",
               "overijssel": "Overijssel", "utrecht": "Utrecht", "zeeland": "Zeeland"}  # Flevoland was under water
SPAIN = {"Galicia": "Galicia", "Asturias": "Asturias", "Castilla y León": "Old Castile & Leon", "Cantabria": "Old Castile & Leon",
         "La Rioja": "Old Castile & Leon", "País Vasco": "Basque Country & Navarre", "Foral de Navarra": "Basque Country & Navarre",
         "Aragón": "Aragon", "Cataluña": "Catalonia", "Valenciana": "Valencia", "Murcia": "Murcia", "Andalucía": "Andalusia",
         "Castilla-La Mancha": "New Castile", "Madrid": "New Castile", "Extremadura": "Extremadura", "Islas Baleares": "Balearic Islands"}
ITALY = {"Aquila degli Abruzzi": "Aquila", "Ascoli Piceno": "Ascoli", "Bari delle Puglie": "Bari", "Forlì": "Forli",
         "Massa e Carrara": "Massa Carrara", "Pesaro e Urbino": "Pesaro", "Reggio di Calabria": "Reggio Calabria",
         "Reggio nell'Emilia": "Reggio Emilia"}  # name on the map: name in the table


def spain():
    """Today's autonomous communities. They are close to the old kingdoms, but not the same."""
    p = {norm(k): v for k, v in SPAIN.items()}
    return [(p.get(norm(r["region"])), shape(ADM1, i)) for i, r in enumerate(ADM1.iterRecords()) if r["admin"] == "Spain"]


def italy():
    import pyproj
    from shapely.ops import transform

    f = shapefile.Reader(str(O.shapes / "Province_1911.shp"), encoding="utf-8")
    to = pyproj.Transformer.from_crs(32632, 4326, always_xy=True).transform
    return [(ITALY.get(r["DEN_PROV"], r["DEN_PROV"]), transform(to, shape(f, i))) for i, r in enumerate(f.iterRecords())]


def low_countries(country: str):
    """The old borders around 1500: every unit of the test as one shape."""
    p = pd.read_csv(data.DATA / "low_countries_places.csv")
    p = p[p.country == country].set_index("atlas_id").unit
    c = sqlite3.connect(O.shapes / "HALC 1500.gpkg")
    q = [(p[r[0]], r[1]) for r in c.execute('select SHORT_ID, geom from "HALC 1500"') if r[0] in p.index]
    c.close()
    head = {0: 8, 1: 40, 2: 56, 3: 56, 4: 72}  # length of the GeoPackage header
    g = shapely.make_valid(shapely.from_wkb([b[head[(b[3] >> 1) & 7]:] for _, b in q]))
    return [(k, shapely.union_all(v.to_numpy())) for k, v in pd.Series(g).groupby([u for u, _ in q])]


def france() -> dict[str, str]:
    """Today's departments, put into the region that held their land before 1836. Savoy and Nice were not French."""
    u = data.units("France").region
    d = pd.read_csv(data.DATA / "france_departments_today.csv")
    assert set(d.region) == set(u)
    return {norm(n): r for n, r in zip(d.department, d.region)}


def main() -> None:
    uk = json.loads((O.shapes / "uk-ceremonial-counties.geojson").read_text(encoding="utf-8"))["features"]
    ie = json.loads((O.shapes / "ireland-counties.geojson").read_text(encoding="utf-8"))["features"]
    province = data.units("Ireland").region.to_dict()
    also = {"Derry": "Londonderry", "Queens": "Laois", "Antrim": "Antrim & Down", "Down": "Antrim & Down"}

    def county(p):
        n = (p.get("NAME_EN") or p.get("NAME_TAG") or "").replace("County ", "").strip()
        return province.get(also.get(n, n))

    near_ireland = ("Strathclyde", "Dumfries and Galloway", "Dyfed", "Gwynedd")
    qing = {**CHINA, "shaanxi": "Shaanxi", "gansu": "Gansu", "ningxia": "Gansu"}
    ming = {**CHINA, "shaanxi": "Shaanxi & Gansu", "gansu": "Shaanxi & Gansu", "ningxia": "Shaanxi & Gansu"}
    china_box = (18, 43.5, 92, 123.5)
    maps = {
        "England": points([(ENGLAND.get(f["properties"]["county"]), sg.shape(f["geometry"]).buffer(0)) for f in uk], {"United Kingdom"}, (49.75, 59, -8.5, 2)),
        "China": points(modern("China", ming), {"China"}, china_box),
        "China 1776-1851": points(modern("China", qing), {"China"}, china_box),
        "Japan": points(modern("Japan", JAPAN), {"Japan"}, (30, 42, 128, 143)),
        "France": points(modern("France", france()), {"France"}, (41.2, 51.2, -5.2, 9.7)),
        "Italy": points(italy(), {"Italy"}, (35.2, 47.3, 6.4, 18.8)),
        "Spain": points(spain(), {"Spain"}, (35.8, 44, -9.5, 4.6)),
        "Netherlands": points(modern("Netherlands", NETHERLANDS), {"Netherlands"}, (50.7, 53.7, 3.2, 7.3)),
        "Brabant": points(low_countries("Brabant"), set(), (50.4, 52.0, 3.8, 6.2), k=12),
        "Hainaut": points(low_countries("Hainaut"), set(), (49.8, 50.9, 3.0, 4.7), k=12),
        "Holland": points(low_countries("Holland"), set(), (51.5, 53.3, 3.8, 5.4), k=12),
        "Sweden": points(modern("Sweden", SWEDEN), {"Sweden"}, (55.2, 69.2, 10.8, 24.3)),
        "Ireland": points([(county(f["properties"]), sg.shape(f["geometry"]).buffer(0)) for f in ie]
                          + [(None, sg.shape(f["geometry"]).buffer(0)) for f in uk if f["properties"]["county"] in near_ireland],
                          {"Ireland", "United Kingdom"}, (51.3, 55.6, -10.8, -5.3)),
    }
    rows, years = [], [y for y in PROV.columns if y >= 1000]
    for c in data.cases():
        y = min(years, key=lambda x: abs(x - c.hidden))
        cell, name, n = maps[c.country]
        s = pd.Series(grid(y).ravel()[cell] / n[cell]).groupby(name).sum()
        units = data.units(c.country).region.reindex(data.on_map(c.country, c.truth.index))
        none = set(units.index) - set(s.index)
        if len(none) < 0.05 * len(units):  # this map knows the single units: leave out those the test leaves out
            s = s.reindex(units.index).fillna(0).groupby(units).sum()  # a tiny place can miss every point
        assert set(s.index) == set(units), (c.country, set(s.index) ^ set(units))
        rows += [(c.country, c.hidden, y, "map" if y in MAPS else "province totals", k, round(v)) for k, v in s.items()]
    d = pd.DataFrame(rows, columns=["country", "hidden", "hyde_year", "from", "region", "people"])
    d.to_csv(data.ROOT / "baselines" / "hyde35_regions.csv", index=False)
    print(d.groupby(["country", "hidden", "hyde_year", "from"]).people.agg(["size", "sum"]).to_string())


if __name__ == "__main__":
    main()
