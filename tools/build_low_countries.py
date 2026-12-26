"""Makes brabant.csv, hainaut.csv, holland.csv and low_countries_places.csv in data/.

You only need this to rebuild them. The site keeps programs out, so download four things in a browser:
  the lists   https://doi.org/10.34894/V06QW8   (doi-10.34894-v06qw8.zip)
  the links   https://doi.org/10.34894/5LRQHF   (doi-10.34894-5lrqhf.zip)
  the atlas   https://doi.org/10.34894/BTKFHV   (doi-10.34894-btkfhv.zip)
Run: python tools/build_low_countries.py LISTS.zip LINKS.zip ATLAS.zip      (needs shapely)

Brabant: six counts of all households. The villages are summed per district, because later lists split them differently.
Hainaut: four counts of all households, place by place. The lists of 1406 and 1424 hold taxed households only and are not used.
Holland: hearths in 1494, houses in 1514, 1632 and 1732. The lists cut the land differently, so everything that
overlaps in any list is joined to one area. Only areas that all four lists cover are kept. Leiden and Dordrecht are
missing, because the list of 1494 does not have them, and Rotterdam and Delft, because 1514 has no number for Rotterdam.
low_countries_places.csv says which place of the atlas belongs to which unit.
"""
import bisect
import difflib
import io
import re
import sqlite3
import sys
import tempfile
import unicodedata
import zipfile
from pathlib import Path

import pandas as pd
import shapely

DATA = Path(__file__).resolve().parent.parent / "data"
Z = zipfile.ZipFile(sys.argv[1])
LINKS = pd.read_csv(io.BytesIO(zipfile.ZipFile(sys.argv[2]).read("Census links.tsv")), sep="\t", dtype=str, quoting=3, keep_default_na=False).set_index("SHORT_ID")


def atlas() -> pd.DataFrame:
    with tempfile.TemporaryDirectory() as t:
        f = zipfile.ZipFile(sys.argv[3]).extract("HALC 1500.gpkg", t)
        c = sqlite3.connect(f)
        q = c.execute('select SHORT_ID, NAME, KM2, geom from "HALC 1500"').fetchall()
        c.close()
    head = {0: 8, 1: 40, 2: 56, 3: 56, 4: 72}  # length of the GeoPackage header
    g = shapely.make_valid(shapely.from_wkb([r[3][head[(r[3][3] >> 1) & 7]:] for r in q]))
    return pd.DataFrame({"name": [r[1] for r in q], "km2": [r[2] for r in q], "geom": g}, index=[r[0] for r in q])


ATLAS = atlas()
IDS = sorted(ATLAS.index)


def places(name: str) -> dict[str, set[str]]:
    """Atlas place -> rows of a list. The IDs are hierarchical: HO0050A lies inside HO0050."""
    out: dict[str, set[str]] = {}
    for k, uid in LINKS.loc[LINKS[name] != "", name].items():
        hit, i = [], bisect.bisect_left(IDS, k)
        while i < len(IDS) and IDS[i].startswith(k):
            hit.append(IDS[i])
            i += 1
        if not hit:
            hit = next(([k[:n]] for n in range(len(k) - 1, 5, -1) if k[:n] in ATLAS.index), [])
        for h in hit:
            out.setdefault(h, set()).add(uid)
    return out


def read(name: str) -> pd.DataFrame:
    d = pd.read_csv(io.BytesIO(Z.read(f"census_{name}.tsv")), sep="\t", dtype=str, quoting=3, keep_default_na=False, encoding="utf-8-sig")
    d["people"] = pd.to_numeric(d.PRIMARY_UNIT, errors="coerce")
    return d[d.people.notna()].assign(year=int(name[2:6]))


def plain(s: str) -> str:
    return re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode())


def brabant() -> pd.DataFrame:
    d = pd.concat(read(f"BR{y}a") for y in (1437, 1464, 1472, 1480, 1496, 1526))
    d = d[d.ADM4 != "Megen"]  # its own lordship, only in the first list
    return d.groupby([d.ADM4.rename("unit"), d.ADM3.rename("region"), "year"]).people.sum().reset_index()


def hainaut() -> pd.DataFrame:
    d = pd.concat(read(f"HA{y}a") for y in (1444, 1458, 1531, 1540))
    d = d[d.IDENTIFIER_SRC != ""]
    g = d.groupby(["IDENTIFIER_SRC", "year"])
    n, name = g.people.sum().unstack(), g.LOCALITIES.apply(lambda x: " + ".join(sorted(x))).unstack()
    region = d[d.year == 1458].drop_duplicates("IDENTIFIER_SRC").set_index("IDENTIFIER_SRC").ADM2
    n = n.dropna()
    n = n[(n > 0).all(axis=1)]
    first = name[1458]
    # the same number can stand for two places in the print: keep a place only if its name stays the same
    same = [i for i in n.index if all(difflib.SequenceMatcher(None, plain(first[i]), plain(x)).ratio() > 0.6 for x in name.loc[i])]
    n = n.loc[same]
    u = first[same]
    u = u.where(~u.duplicated(keep=False), u + " (" + region[same] + ")")
    u = u.where(~u.duplicated(keep=False), u + " " + u.index)
    n = n.assign(unit=u, region=region[same])
    return n.melt(["unit", "region"], var_name="year", value_name="people", ignore_index=False)


def holland() -> tuple[pd.DataFrame, dict[str, str]]:
    names = ["HO1494a", "HO1514a", "HO1632a", "HO1732a"]
    rows = pd.concat(read(n) for n in names).set_index("UID")
    parent: dict[str, str] = {}

    def find(x: str) -> str:
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    link = {n: places(n) for n in names}
    for n in names:
        for p, uids in sorted(link[n].items()):
            for u in sorted(uids):
                parent[find(p)] = find(u)
    used = sorted({u for n in names for us in link[n].values() for u in us if u in rows.index})
    d = rows.loc[used].assign(area=[find(u) for u in used])
    t = d.groupby(["area", "year"]).people.sum().unstack().dropna()
    t = t[(t > 0).all(axis=1)]
    # A list can lack a town inside an area: Rotterdam has no number in 1514. Keep an area only if the places behind
    # at least 95 % of its houses, both in 1494 and in 1732, are covered by all four lists.
    has = {n: {p for p, us in link[n].items() if any(u in rows.index for u in us)} for n in names}
    for n in ("HO1494a", "HO1732a"):
        mine: dict[str, list[str]] = {}
        for p, us in link[n].items():
            for u in us:
                mine.setdefault(u, []).append(p)
        q = d[d.year == int(n[2:6])]
        for other in names:
            part = pd.Series({u: sum(p in has[other] for p in mine[u]) / len(mine[u]) for u in q.index})
            cover = (q.people * part).groupby(q.area).sum() / q.groupby("area").people.sum()
            t = t[cover.reindex(t.index) >= 0.95]
    first = d[(d.year == 1494) & d.area.isin(t.index)].sort_values("people", ascending=False)

    def label(g: pd.DataFrame) -> str:
        """The places that hold at least a tenth of the area's hearths, at most three."""
        big = g.LOCALITIES[g.people >= g.people.sum() / 10].str.strip().tolist()
        return ", ".join(big[:3]) + (" and others" if len(g) > len(big[:3]) else "")

    unit = pd.Series({k: label(g) for k, g in first.groupby("area")}).reindex(t.index)
    district = pd.Series({k: next((x for x in g.ADM2.str.strip() if x), "no district named") for k, g in first.groupby("area")})
    again = unit.groupby(unit).cumcount()
    unit = unit.where(again == 0, unit + " " + (again + 1).astype(str))
    t = t.assign(unit=unit, region=district.reindex(t.index))
    where = {p: unit[find(p)] for n in names for p in link[n] if find(p) in unit.index}
    return t.melt(["unit", "region"], var_name="year", value_name="people"), where


def where(name: str, unit_of: pd.Series) -> dict[str, str]:
    """Atlas place -> unit, for a list whose rows know their unit."""
    out = {}
    for p, uids in places(name).items():
        u = sorted({unit_of[x] for x in uids if x in unit_of.index})
        if u:
            out[p] = u[0]
    return out


b, h, (o, o_where) = brabant(), hainaut(), holland()
r = read("BR1480a").set_index("UID")
b_where = where("BR1480a", r.ADM4[r.ADM4.isin(b.unit)])
r = read("HA1458a").set_index("UID")
h_where = where("HA1458a", r.IDENTIFIER_SRC.map(h.drop_duplicates("unit").reset_index().set_index("IDENTIFIER_SRC").unit).dropna())

units = pd.read_csv(DATA / "units.csv")
units = units[~units.country.isin(["Brabant", "Hainaut", "Holland"])]
belongs = []
for country, d, w in (("Brabant", b, b_where), ("Hainaut", h, h_where), ("Holland", o, o_where)):
    assert not d.duplicated(["unit", "year"]).any() and d.groupby("unit").region.nunique().max() == 1
    d = d.assign(people=d.people.round().astype(int)).sort_values(["unit", "year"])
    d[["unit", "year", "people"]].to_csv(DATA / f"{country.lower()}.csv", index=False)
    m = pd.Series(w, name="unit").rename_axis("atlas_id").reset_index()
    a = ATLAS.loc[m.atlas_id]
    c = pd.Series({k: shapely.centroid(shapely.union_all(g.geom.values)) for k, g in a.assign(unit=m.unit.values).groupby("unit")})
    u = d.drop_duplicates("unit").sort_values(["region", "unit"])
    units = pd.concat([units, pd.DataFrame({
        "country": country, "unit": u.unit.values, "region": u.region.values,
        "lat": [round(c[x].y, 2) if x in c.index else None for x in u.unit],
        "lon": [round(c[x].x, 2) if x in c.index else None for x in u.unit],
        "area_km2": a.km2.groupby(m.unit.values).sum().reindex(u.unit).round().values})])
    belongs.append(m.assign(country=country)[["country", "unit", "atlas_id"]])
    print(country, len(u), "units,", u.region.nunique(), "regions,", d.groupby("year").people.sum().to_dict(),
          "| units without a place in the atlas:", sorted(set(u.unit) - set(m.unit)))
units["area_km2"] = units.area_km2.astype("Float64").round().astype("Int64")
units.to_csv(DATA / "units.csv", index=False)
pd.concat(belongs).sort_values(["country", "unit", "atlas_id"]).to_csv(DATA / "low_countries_places.csv", index=False)
