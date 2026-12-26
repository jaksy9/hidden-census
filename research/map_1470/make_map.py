"""Step 3: the map itself. People around 1470 for every place, with an 80 % range, from 1,000 possible worlds.

Every world draws the things we do not know: people per household, households that were not counted, change between the
year of the list and 1470, the size of each town, and the land without a list (step 2).
Run: python research/map_1470/make_map.py --out DIR      (DIR holds the files of evidence.py)
Writes map_1470.csv (one row per area), territories_1470.csv and map_1470.pkl (with the outlines, for the picture).
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import shapely

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fill  # noqa: E402

N = 1000
LOW_COUNTRIES = "AM PO AR TR BG BR ME DA VA FL FS GE BU CU VI HA HO ZE LG HR TH LM HT LU BL NA ST OV UT VE DR GR CA TO".split()

# Lists that are not from about 1470: change to 1470 and how unsure it is (log), where the same places were counted twice
CHANGE = {"HO1514a": (1 / 0.88, 0.08), "LU1541a": (1 / 0.97, 0.12)}
# Households that a list leaves out, as a factor: lowest and highest
MISSED = {"full": (1.00, 1.06), "silent": (1.00, 1.25), "taxed": (1.10, 1.70), "estimate": (1.00, 1.15)}
# Totals that were counted in people for a whole province: (people, year, source list)
TOTALS = {"ZE": (36000, 1520, "ZE1520a"), "UT": (45000, 1514, "UT1514b"), "FS": (75000, 1511, "FS1511b")}
JOIN = {"PO": "AM", "ME": "BR", "DA": "LM", "VA": "LM", "HT": "LM", "BU": "GE", "CU": "GE", "VI": "UT", "ST": "LU", "BL": "LU", "HR": "LG", "TH": "LG", "TR": "AR"}


def home(code, lon):
    """The territory a place is counted under, or None if it lies outside the Low Countries"""
    c = [x for x in str(code).split(";") if x in LOW_COUNTRIES]
    return JOIN.get(c[0], c[0]) if c else None


def main(out):
    p, e, t = (pd.read_pickle(out / f"{n}.pkl") for n in ("places", "evidence", "towns"))
    rng = np.random.default_rng(1470)
    p["home"] = [home(a, x) for a, x in zip(p.ADM1, p.lon)]
    small_town = t.people < 1000
    t = t[~small_town].reset_index(drop=True)

    # --- areas: every counted area, every town that no list has, and every other dry place
    town_place = dict(zip(t.place, t.index))
    e = e.copy()
    e["town"] = [[i for i, q in zip(t.index, t.place) if q in set(qs)] if any(q in town_place for q in qs) else [] for qs in e.places]
    rows = []
    for r in e.itertuples():
        h = p.home[r.places].dropna()
        if not len(h):
            continue
        base = dict(places=r.places, home=h.mode().iloc[0], list=r.list, year=r.year, how=r.how, households=r.households, town=-1, extra=-1)
        if r.how == "estimate":  # a whole castellany: its towns are counted on their own, the rest is shared out below
            base["places"] = [q for q in r.places if q not in town_place]
            for i in r.town:
                rows.append(dict(base, places=[t.place[i]], list="Stabel", year=1450, how="town", households=np.nan, town=i))
            rows.append(dict(base, how="castellany", group=r.group))
        elif r.town:
            big = max(r.town, key=lambda i: t.people[i])
            if t.people[big] > 2.2 * 4 * r.households and t.town[big] != "Liège":  # the list has the villages around it, not the town
                rows.append(dict(base, extra=big))
            else:
                rows.append(dict(base, town=big))
        else:
            rows.append(base)
    used = {q for r in rows for q in r["places"]}
    for i in t.index:
        if t.place[i] not in used and pd.notna(p.home[t.place[i]]):
            rows.append(dict(places=[t.place[i]], home=p.home[t.place[i]], list="Stabel", year=1450, how="town", households=np.nan, town=i, extra=-1))
            used.add(t.place[i])
    for q in p.index[p.home.notna() & ~p.index.isin(used) & (p.water < 0.9) & (p.KM2 < 1500)]:
        rows.append(dict(places=[q], home=p.home[q], list="", year=0, how="filled", households=np.nan, town=-1, extra=-1))
    a = pd.DataFrame(rows)
    a["km2"] = [p.KM2[q].sum() for q in a.places]
    w = [p.KM2[q].to_numpy() + 1e-6 for q in a.places]
    for c in ("lat", "lon", "sand", "marsh", "wood", "heath", "water"):
        a[c] = [np.average(p[c][q], weights=k) for q, k in zip(a.places, w)]
    for c in ("r1400", "r1500a", "r1500b", "h1400", "h1500a", "h1500b"):
        a[c] = [p[c][q].sum() for q in a.places]
    a["name"] = [p.NAME[q[int(np.argmax(k))]] for q, k in zip(a.places, w)]
    a["size"] = [fill.size(p.KM2[q]) for q in a.places]

    # --- land without a list: learn from the neighbours, the best method in the test of step 2
    d = fill.rural(e.drop(columns="town"), pd.read_pickle(out / "towns.pkl"), p)
    xy, f = fill.features(d, t)
    m = fill.Field(use_features=False).fit(xy, f, d.terr.to_numpy(), (d.households * fill.PER_HOUSE / d.km2).to_numpy(), d.households.to_numpy())
    # the castellanies are one row each here: open them up into their places
    cast = a[a.how == "castellany"]
    parts = [dict(places=[q], group=r.Index) for r in cast.itertuples() for q in r.places]
    k = pd.DataFrame(parts)
    for c in ("lat", "lon", "sand", "marsh", "wood", "heath", "water", "r1400", "r1500a", "r1500b", "h1400", "h1500a", "h1500b"):
        k[c] = [p[c][q[0]] for q in k.places]
    k["km2"], k["name"], k["home"] = [p.KM2[q[0]] for q in k.places], [p.NAME[q[0]] for q in k.places], "FL"
    k["size"] = [fill.size(p.KM2[q]) for q in k.places]
    k["list"], k["year"], k["how"], k["town"], k["extra"], k["households"] = "FL1469b", 1469, "estimate", -1, -1, np.nan
    k["total"] = k.group.map(cast.households)
    a = pd.concat([a[a.how != "castellany"], k], ignore_index=True)
    a["group"] = a.group.where(a.how == "estimate")

    n = len(a)
    X = np.zeros((n, N))
    rural_all = np.clip(rng.normal(5.0, 0.35, N), 4, 6)
    town_all = np.clip(rng.normal(4.0, 0.30, N), 3.2, 5)
    homes = a.home.unique()
    rural = {h: rural_all * np.exp(rng.normal(0, 0.05, N)) for h in homes}
    lists = {}
    for c, y, how in a[a.households.notna() | (a.how == "estimate")][["list", "year", "how"]].drop_duplicates("list").itertuples(index=False):
        mean, sd = CHANGE.get(c, (1.0, 0.15 * np.sqrt(min(abs(y - 1470), 60) / 30)))
        lo, hi = MISSED[how]
        lists[c] = mean * np.exp(rng.normal(0, max(sd, 0.03), N)) * rng.uniform(lo, hi, N)

    counted = a.households.notna().to_numpy()
    for i in np.flatnonzero(counted):
        r = a.iloc[i]
        per = town_all if r.town >= 0 else rural[r.home]
        X[i] = r.households * lists[r.list] * per * np.exp(rng.normal(0, 0.10, N))
        if r.extra >= 0:
            X[i] += t.people[r.extra] * town_all / 4 * np.exp(rng.normal(0, 0.20, N))
    for i in np.flatnonzero((a.how == "town").to_numpy()):
        X[i] = t.people[a.town[i]] * town_all / 4 * np.exp(rng.normal(0, 0.20, N))
    liege = a.index[(a.town >= 0) & (a.town.map(t.town) == "Liège")]
    X[liege] = np.exp(rng.normal(np.log(6000), 0.6, (len(liege), N)))  # destroyed in 1468: 667 households in 1470, 20,000 people before

    open_ = np.flatnonzero(a.how.isin(["filled", "estimate"]).to_numpy())
    b = a.iloc[open_]
    xo, fo = fill.features(b, t)
    # a gap inside a territory that was partly counted shares that territory's level
    z = m.draw(xo, fo, b.home.replace({"ZE": "ZE_"}).to_numpy(), N, rng) * b.km2.to_numpy()[:, None]
    z *= rng.uniform(1.0, 1.2, N) * rural_all / fill.PER_HOUSE
    X[open_] = z
    for g in a.group.dropna().unique():
        i = np.flatnonzero((a.group == g).to_numpy())
        X[i] *= a.total[i[0]] * lists["FL1469b"] * rural["FL"] * np.exp(rng.normal(0, 0.10, N)) / X[i].sum(0)
    for h, (people, year, _) in TOTALS.items():  # the province's total was counted: the rest of it goes to the open land
        i = np.flatnonzero(((a.home == h) & (a.how == "filled")).to_numpy())
        rest = (a.home == h).to_numpy().copy()
        rest[i] = False
        want = people * np.exp(rng.normal(0, 0.15 * np.sqrt(abs(year - 1470) / 30), N)) - X[rest].sum(0)
        X[i] *= np.maximum(want, 0.25 * X[i].sum(0)) / X[i].sum(0)

    a["people"], a["low"], a["high"] = X.mean(1), np.percentile(X, 10, axis=1), np.percentile(X, 90, axis=1)
    a["hyde"] = 0.3 * a.h1400 + 0.7 * a.h1500a
    a["hyde_b"] = 0.3 * a.h1400 + 0.7 * a.h1500b
    a["source"] = np.where(a.how == "filled", "filled", np.where(a.how == "town", "town list", np.where(a.how == "estimate", "castellany total", "list")))
    a["town_name"] = [t.town[i] if i >= 0 else (t.town[j] if j >= 0 else "") for i, j in zip(a.town, a.extra)]

    o = []
    for h in [*homes, None]:
        i = (a.home == h).to_numpy() if h else np.ones(n, bool)
        s, c = X[i].sum(0), a.source[i].to_numpy() != "filled"
        o.append(dict(code=h or "all", territory=fill.NAMES.get(h, "All of it"), km2=round(a.km2[i].sum()), people=s.mean(), low=np.percentile(s, 10), high=np.percentile(s, 90),
                      hyde=a.hyde[i].sum(), hyde_b=a.hyde_b[i].sum(), counted=X[i].mean(1)[c].sum() / X[i].mean()/ i.sum()))
    o = pd.DataFrame(o).sort_values("people", ascending=False)
    o.round(3).to_csv(out / "territories_1470.csv", index=False)
    a["geom"] = [shapely.union_all(p.geom[q].to_numpy()) for q in a.places]
    a.to_pickle(out / "map_1470.pkl")
    c = a.assign(places=[";".join(q) if len(q) < 60 else ";".join(q[:60]) + ";..." for q in a.places], people=a.people.round(), low=a.low.round(), high=a.high.round(), hyde=a.hyde.round())
    c["territory"] = c.home.map(fill.NAMES)
    c["list"] = c.list.str.replace(r"^$", "none", regex=True)
    c[["name", "town_name", "territory", "lat", "lon", "km2", "people", "low", "high", "hyde", "source", "list", "households", "places"]].round(3).to_csv(out / "map_1470.csv", index=False)
    np.save(out / "worlds.npy", X.astype(np.float32))
    return a, o


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    A, O = main(ap.parse_args().out)
    print(O.round(2).to_string(index=False))
    print(A.groupby("source").agg(areas=("km2", "size"), km2=("km2", "sum"), people=("people", "sum")).round(0).to_string())
