"""Step 1 of the map of the Low Countries around 1470: what was counted, where, and what HYDE says there.

Writes places.pkl (all places of the atlas with land type and HYDE's people) and evidence.pkl (one row per counted area).
Run: python research/map_1470/evidence.py --lists DIR --links "Census links.tsv" --atlas DIR --hyde DIR --out DIR
All four come from the files named in tools/build_low_countries.py and tools/build_hyde_baseline.py, unpacked.
"""
import argparse
import bisect
import re
import sqlite3
import unicodedata
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import shapely

HDR = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}
BOX = (48.5, 54.0, 1.0, 8.5)  # south, north, west, east

# Which list speaks for a place: the first one here that has a number for it. (list, kind, how complete)
#   full: says that poor and exempt households are in or lists them      silent: does not say      taxed: taxpayers only
PRIORITY = [
    ("AR1469a", "silent"), ("FL1469a", "full"), ("BR1472a", "full"), ("BR1464a", "full"), ("HA1458a", "silent"), ("HO1477a", "full"),
    ("LG1470a", "silent"), ("AM1469a", "silent"), ("VE1469a", "silent"), ("PO1469a", "silent"), ("BG1469a", "silent"),
    ("LM1469a", "silent"), ("GE1470a", "silent"), ("GE1470c", "silent"), ("GE1469a", "silent"), ("GE1466a", "silent"),
    ("GE1467a", "silent"), ("GE1463a", "silent"), ("GE1470g", "silent"), ("GE1434a", "silent"), ("OV1474a", "taxed"),
    ("OV1475a", "taxed"), ("HO1514a", "full"), ("OV1526a", "silent"), ("UT1511a", "silent"), ("UT1514a", "silent"),
    ("FS1511a", "silent"), ("LU1541a", "full"), ("ST1524a", "silent"), ("NA1449a", "taxed"),
]

# Castellanies of Flanders that the list of 1469 leaves out; hearths after Prevenier 1983, from the list FL1469b
FLANDERS_REST = {
    "Castellany Kortrijk (not counted)": ("Kortrijk", None), "Castellany Veurne (not counted)": ("Veurne", None),
    "Axelerambacht (not counted)": ("Vier Ambachten", None), "Castellany Waas, Keure (not counted)": ("Waas", "!Beveren"),
    "Land van Beveren (not counted)": ("Waas", "Beveren"), "Castellany Ieper (not counted)": ("Ieper", None),
    "Castellany Aalst (not counted)": ("Aalst", None), "Land van Bornem (not counted)": ("Bornem", None),
    "'Four vassals' Bourbourg (not counted)": ("Bourbourg", None), "Castellany Oudenaarde (not counted)": ("Oudenaarde", None),
    "Brugse Vrije (not counted)": ("Brugse Vrije", None),
}

# Towns of Stabel's list whose French name differs from the atlas, or that the atlas has several times: latitude, longitude
TOWN_AT = {
    "Utrecht": (52.091, 5.120), "Malines": (51.028, 4.480), "Delft": (52.011, 4.357), "Zwolle": (52.512, 6.093),
    "Aarschot": (50.987, 4.833), "Bailleul": (50.738, 2.733), "Le Quesnoy": (50.249, 3.637), "Doesburg": (52.013, 6.135),
    "Ostende": (51.231, 2.918), "Beringen": (51.050, 5.225), "Roermond": (51.193, 5.988), "Aire": (50.639, 2.396),
    "Hal": (50.735, 4.237), "Condé": (50.449, 3.590), "Menin": (50.797, 3.120), "Joch": (51.679, 6.159),
    "Brielle": (51.902, 4.163), "Wavres": (50.717, 4.602), "Leuze": (50.600, 3.619), "Bouillon": (49.794, 5.067),
}
ALIAS = {
    "Gand": "Gent", "Bruges": "Brugge", "Bruxelles": "Brussel", "Anvers": "Antwerpen", "Louvain": "Leuven", "Leyde": "Leiden",
    "Bois-le-Duc": "s-Hertogenbosch", "Ypres": "Ieper", "Ecluse": "Sluis", "Courtrai": "Kortrijk", "Audenarde": "Oudenaarde",
    "La Haye": "'s-Gravenhage", "Nieuport": "Nieuwpoort", "Middelbourg": "Middelburg", "Tirlemont": "Tienen", "Lierre": "Lier",
    "Termonde": "Dendermonde", "Tongres": "Tongeren", "Saint-Trond": "Sint-Truiden", "Alost": "Aalst",
    "Bergues-saint-Winoc": "Bergues", "Grammont": "Geraardsbergen", "Léau": "Zoutleeuw", "Dixmude": "Diksmuide", "Furnes": "Veurne",
    "Renaix": "Ronse", "Poperinghe": "Poperinge", "Nimègue": "Nijmegen", "Roulers": "Roeselare", "Messines": "Mesen",
    "Deynse": "Deinze", "Wervicq": "Wervik", "Vilvorde": "Vilvoorde", "Bitbourg": "Bitburg", "Elborg": "Elburg",
    "Hindelopen": "Hindeloopen", "Saint-Vith": "Sankt Vith", "Lombardzijde": "Lombardsijde", "Mardycq": "Mardyck",
}
REGION = {
    "Flandre": (50.5, 51.5, 2, 4.4), "Flandre wallonne": (50.2, 50.9, 2.6, 3.6), "Artois": (50, 51, 1.5, 3.3),
    "Hainaut": (49.9, 50.9, 3, 4.6), "Brabant": (50.4, 52, 4, 6), "Hollande": (51.6, 53.3, 3.9, 5.5), "Liège": (49.8, 51.4, 4, 6.2),
    "Gelre": (51.2, 52.8, 5, 6.7), "Frise": (52.7, 53.5, 5.2, 6.4), "Luxembourg": (49.2, 50.8, 4.6, 6.8),
    "Utrecht": (51.9, 52.7, 4.7, 6), "Zélande": (51.3, 51.8, 3.3, 4.4), "Namur": (50, 50.7, 4.4, 5.4),
    "Groningen": (53, 53.5, 6, 7), "Cambrésis": (50, 50.4, 3, 3.6), "Tournaisis": (50.4, 50.8, 3.2, 3.6),
}


def norm(s):
    s = unicodedata.normalize("NFKD", str(s).lower().replace("œ", "oe")).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z]", "", s)


def gpkg(f, cols):
    c = sqlite3.connect(f"file:{f}?mode=ro", uri=True)
    t = c.execute("select table_name from gpkg_contents").fetchone()[0]
    q = c.execute(f'select geom,{",".join(cols)} from "{t}"').fetchall()
    g = [r[0][8 + HDR[(r[0][3] >> 1) & 7]:] for r in q]
    d = pd.DataFrame([r[1:] for r in q], columns=cols)
    d["geom"] = shapely.make_valid(shapely.from_wkb(g))
    return d


def asc(z, member):
    b = zipfile.ZipFile(z).read(member)
    pos = 0
    for _ in range(6):
        pos = b.index(b"\n", pos) + 1
    a = np.array(b[pos:].split(), dtype=np.float64)
    a[a == -9999] = 0
    return a


def places(atlas, hyde):
    """All places of the atlas with their land type and HYDE's people (all and countryside only)."""
    p = gpkg(atlas / "HALC 1500.gpkg", ["SHORT_ID", "NAME", "KM2", "ADM1", "ADM2", "ADM3"])
    c = shapely.centroid(p.geom.values)
    p["lat"], p["lon"] = shapely.get_y(c), shapely.get_x(c)
    k, (s, n, w, e) = 12, BOX
    st = 1 / 12 / k
    lo, la = (x.ravel() for x in np.meshgrid(np.arange(w + st / 2, e, st), np.arange(s + st / 2, n, st)))
    pts = shapely.points(lo, la)
    own = np.full(len(pts), -1)
    i, j = shapely.STRtree(p.geom.values).query(pts, predicate="within")
    own[i] = j
    # very small places can miss every point: give them the nearest one
    miss = np.setdiff1d(np.arange(len(p)), own)
    land = gpkg(atlas / "Landscape 1500.gpkg", ["LANDSCAPE"])
    kind = np.full(len(pts), 0)
    i, j = shapely.STRtree(land.geom.values).query(pts, predicate="within")
    kind[i] = land.LANDSCAPE.values[j]
    n_pts = np.bincount(own[own >= 0], minlength=len(p))
    for name, codes in (("sand", [1]), ("marsh", [2]), ("wood", [3]), ("heath", [4]), ("water", [7, 8, 9])):
        p[name] = np.bincount(own[own >= 0], weights=np.isin(kind, codes)[own >= 0], minlength=len(p)) / np.maximum(n_pts, 1)
    sub = asc(hyde / "general_files.zip", "general_files/sub_iso_cr.asc").astype(int)
    prov = pd.read_csv(next(x for x in hyde.iterdir() if x.name.startswith("subpop")))
    prov = prov.set_index(prov.pop("isolink").astype(int)).rename(columns=lambda c: int(c[1:]))
    cell = ((90 - la) * 12).astype(int) * 4320 + ((lo + 180) * 12).astype(int)
    dry = (own >= 0) & ~np.isin(kind, [9])
    cnt = np.bincount(cell[dry], minlength=2160 * 4320)
    codes, inv = np.unique(sub, return_inverse=True)

    def share(grid):
        v = np.where(dry, grid[cell] / np.maximum(cnt[cell], 1), 0)
        return np.bincount(own[own >= 0], weights=v[own >= 0], minlength=len(p))

    have = {y: (asc(hyde / f"{y}AD_pop.zip", f"popc_{y}AD.asc"), asc(hyde / f"{y}AD_pop.zip", f"rurc_{y}AD.asc")) for y in (1400, 1600)}
    p["h1400"], p["r1400"] = (share(g) for g in have[1400])
    for tag, y in (("a", 1400), ("b", 1600)):  # there is no map file for 1500: its province totals, spread like 1400 or like 1600
        f = np.divide(prov[1500].reindex(codes).fillna(0).to_numpy() * 1000, np.bincount(inv, weights=have[y][0]),
                      out=np.zeros(len(codes)), where=np.bincount(inv, weights=have[y][0]) > 0)[inv]
        p[f"h1500{tag}"], p[f"r1500{tag}"] = share(have[y][0] * f), share(have[y][1] * f)
    p["no_point"] = np.isin(np.arange(len(p)), miss)
    return p.set_index("SHORT_ID")


def match(links, ids, name):
    """place of the atlas -> rows of a list; an ID belongs to another if it starts with it"""
    ids, have, out = sorted(ids), set(ids), {}
    for k, u in links[name][links[name] != ""].items():
        hit, i = [], bisect.bisect_left(ids, k)
        while i < len(ids) and ids[i].startswith(k):
            hit.append(ids[i])
            i += 1
        if not hit:
            hit = next(([k[:n]] for n in range(len(k) - 1, 5, -1) if k[:n] in have), [])
        for h in hit:
            out.setdefault(h, set()).add(u)
    return out


def read(lists, c):
    d = pd.read_csv(lists / f"census_{c}.tsv", sep="\t", dtype=str, quoting=3, keep_default_na=False, encoding="utf-8-sig")
    d["v"] = pd.to_numeric(d.PRIMARY_UNIT, errors="coerce")
    return d


def towns(lists, atlas, p):
    """Stabel's towns of 1450, each with the place of the atlas it stands in"""
    t = read(lists, "VAR1450a")[["LOCALITIES", "ADM1", "v"]].rename(columns={"LOCALITIES": "town", "ADM1": "region", "v": "people"})
    t = t[~((t.town == "Arnhem") & (t.people < 2000)) & ~((t.town == "Tiel") & (t.region == "Frise"))]
    c = gpkg(atlas / "HALC Localities.gpkg", ["NAME"])
    z = shapely.centroid(c.geom.values)
    c["lat"], c["lon"], c["k"] = shapely.get_y(z), shapely.get_x(z), [norm(x) for x in c.NAME]
    at = []
    for r in t.itertuples():
        if r.town in TOWN_AT:
            at.append(TOWN_AT[r.town])
            continue
        a, b, x, y = REGION[r.region]
        k = norm(ALIAS.get(r.town, r.town))
        s = c[c.lat.between(a, b) & c.lon.between(x, y)]
        h = s[s.k == k]
        if not len(h):
            h = s[s.k.str.startswith(k) & (s.k.str.len() < len(k) + 6)]
        at.append((h.lat.mean(), h.lon.mean()) if len(h) else (np.nan, np.nan))
    t[["lat", "lon"]] = at
    lost = t[t.lat.isna()]
    t = t.dropna(subset=["lat"]).reset_index(drop=True)
    tree = shapely.STRtree(p.geom.values)
    pid = []
    for r in t.itertuples():
        i = tree.query(shapely.Point(r.lon, r.lat), predicate="intersects")
        if not len(i):
            i = [tree.nearest(shapely.Point(r.lon, r.lat))]
        pid.append(p.index[min(i, key=lambda q: p.KM2.iloc[q])])
    t["place"] = pid
    return t, lost


def evidence(p, lists, links, t):
    ids, taken, rows = set(p.index), set(), []
    for c, how in PRIORITY:
        v = read(lists, c).groupby("UID").v.sum()
        m = {q: {u for u in us if v.get(u, 0) > 0} for q, us in match(links, ids, c).items()}
        m = {q: us for q, us in m.items() if us}
        by_row = {}
        for q, us in m.items():
            for u in us:
                by_row.setdefault(u, set()).add(q)
        seen = set()
        for q0 in m:
            if q0 in seen:
                continue
            q_, u_, todo = {q0}, set(), [q0]  # places and rows that hang together
            while todo:
                for u in m[todo.pop()] - u_:
                    u_.add(u)
                    todo += [x for x in by_row[u] if x not in q_]
                    q_ |= by_row[u]
            seen |= q_
            free = q_ - taken
            km, all_km = p.KM2[list(free)].sum() if free else 0, p.KM2[list(q_)].sum()
            if km < 0.5 * all_km:
                continue
            taken |= free
            rows.append(dict(list=c, year=int(re.search(r"\d{4}", c).group()), how=how, places=sorted(free), households=sum(v[u] for u in u_) * km / all_km))
    x = read(lists, "FL1469b").set_index("LOCALITIES").v
    for name, (a2, a3) in FLANDERS_REST.items():
        s = p[(p.ADM1 == "FL") & (p.ADM2 == a2) & ~p.index.isin(taken)]
        if a3:
            s = s[(s.ADM3 == a3[1:]) != a3.startswith("!")] if a3.startswith("!") else s[s.ADM3 == a3]
        if a2 == "Oudenaarde" and not len(s):
            s = p[(p.ADM1 == "FL") & p.ADM2.isin(["Oudenaarde", "Liberty"]) & ~p.index.isin(taken)]
        if len(s):
            rows.append(dict(list="FL1469b", year=1469, how="estimate", places=sorted(s.index), households=x[name], group=name.replace(" (not counted)", "")))
            taken |= set(s.index)
        else:
            print("no free place for", name, x[name])
    e = pd.DataFrame(rows)
    e["km2"] = [p.KM2[q].sum() for q in e.places]
    e["terr"] = [p.ADM1[q].iloc[0].split(";")[0] for q in e.places]
    # towns
    own = {q: i for i, qs in enumerate(e.places) for q in qs}
    t["row"] = [own.get(q, -1) for q in t.place]
    return e, t


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    for x in ("lists", "links", "atlas", "hyde", "out"):
        a.add_argument("--" + x, type=Path, required=True)
    o = a.parse_args()
    o.out.mkdir(parents=True, exist_ok=True)
    f = o.out / "places.pkl"
    if not f.exists():
        places(o.atlas, o.hyde).to_pickle(f)
    P = pd.read_pickle(f)
    K = pd.read_csv(o.links, sep="\t", dtype=str, keep_default_na=False, quoting=3).set_index("SHORT_ID")
    T, lost = towns(o.lists, o.atlas, P)
    E, T = evidence(P, o.lists, K, T)
    E.to_pickle(o.out / "evidence.pkl")
    T.to_pickle(o.out / "towns.pkl")
    print(len(P), "places;", len(E), "counted areas;", round(E.km2.sum()), "km2;", round(E.households.sum()), "households")
    print("towns:", len(T), "found,", list(lost.town), "not found")
