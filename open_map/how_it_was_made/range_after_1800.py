"""How wide must a range after 1800 be? It hides every number once, as tests_after_1800.py does, and looks for the DRIFT with which 80 % of the regions lie in their range. 30 seconds, writes nothing.

    python open_map/how_it_was_made/range_after_1800.py

Only regions with a number of their own and with numbers on both sides in time. The map uses a little more than this fit (after_1800.DRIFT), because the same numbers are behind the fit and the test.
It also fits without each country in turn and looks how often the range then holds in the country that was left out.

The second part is for the regions that no number after 1800 counts alone (after_1800.NEVER_ALONE). It takes regions that were counted alone, puts 3 or 8 neighbours together, lets the map divide their sum and compares with the true numbers."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hidden_census import after_1800 as A, openmap as om  # noqa: E402


TABLES = A._tables()


def misses(key):
    """For every region of a hidden count: how far the map is off (log scale), the variance without any DRIFT, and the years that DRIFT works on."""
    k, _, _, m = A.without(*key)
    out = []
    for q in k[(k.sharing == 1) & (k.part > .9)].itertuples():
        a, b = m._around(q.region_id, q.year)
        if b is None:
            continue
        x, y = q.year - a.year, b.year - q.year
        w = x / (x + y)
        off = np.log(max(q.number, 1) / q.part) - m._log(q.region_id, q.year)[0]
        out.append((key[0], q.year, off, (1 - w) ** 2 * a.sd ** 2 + w ** 2 * b.sd ** 2 + ((1 - w) * a.split + w * b.split) ** 2 + A.ERROR[q.kind] ** 2, x * y / (x + y)))
    return out


def held(d, drift):
    """How often the range holds, every country the same."""
    return d.assign(h=d.off.abs() < om.Z80 * np.sqrt(d.known + drift ** 2 * d.years)).groupby("country").h.mean().mean()


def fit(d):
    grid = np.arange(.005, .08, .0005)
    return float(grid[np.argmin([abs(held(d, g) - .8) for g in grid])])


def groups(ids, size):
    """Neighbours in groups, the rest goes into the last group."""
    r = om.table("regions").set_index("region_id").loc[sorted(ids)]
    out = []
    while len(r) >= size:
        a = r.iloc[0]
        near = np.hypot(r.lat - a.lat, (r.lon - a.lon) * np.cos(np.radians(a.lat))).sort_values(kind="stable").index[:size]
        out.append(list(near))
        r = r.drop(near)
    out[-1] += list(r.index)
    return out


def never_alone(land, size):
    """For every region of a land whose numbers were put together with its neighbours': how far the map is off, the variance without the part, and the error of the part (log scale)."""
    t = TABLES
    t = t[(t.country == land) & (t.sharing == 1) & (t.part > .9)]
    if land in A.CHINA or t.region_id.nunique() < 2 * size:
        return []
    of = {i: k for k, g in enumerate(groups(t.region_id.unique(), size)) for i in g}
    t = t.assign(unit=t.region_id.map(of), many=t.region_id.map(of).map(pd.Series(of).value_counts()))
    t = t[t.groupby(["count", "unit"]).region_id.transform("size") == t.many]        # only where the whole group was counted
    A._tables = lambda: t.assign(unit=t.unit.astype(str), number=t.groupby(["count", "unit"]).number.transform("sum"), sharing=t.many)
    m = A.After((land,))
    out = []
    for q in t.itertuples():
        x, v, _, _ = m._log(q.region_id, q.year)
        e = m._split(q.region_id, q.year)[0]
        out.append((land, size, q.year, np.log(max(q.number, 1) / q.part) - x, v - e ** 2, e))
    return out


if __name__ == "__main__":
    t = A._tables()
    with ProcessPoolExecutor() as p:
        rows = [x for r in p.map(misses, list(t.groupby(["country", "count"]).groups), chunksize=4) for x in r]
    U = pd.DataFrame(rows, columns=["country", "year", "off", "known", "years"])
    for what, d, used in (("up to 1900", U[U.year <= 1900], A.DRIFT[0]), ("after 1900", U[U.year > 1900], A.DRIFT[1])):
        d = d[d.groupby("country").year.transform("size") >= 10]
        other = {c: fit(d[d.country != c]) for c in d.country.unique()}
        unseen = np.mean([held(d[d.country == c], f) for c, f in other.items()])
        alone = {c: round(float(100 * held(g, used))) for c, g in d.groupby("country")}
        print(f"{what}: {len(d)} numbers of {len(other)} countries, every country the same. Fit {fit(d):.4f}, without one country {min(other.values()):.4f} to {max(other.values()):.4f}, used {used}. "
              f"The range holds {100 * unseen:.0f} % in countries that the fit has not seen and {100 * held(d, used):.0f} % as used. If every number counts the same: fit {fit(d.assign(country='')):.4f}, {100 * held(d.assign(country=''), used):.0f} % as used")
        print("   percent held as used: " + ", ".join(f"{c} {v}" for c, v in sorted(alone.items(), key=lambda x: x[1])))
    with ProcessPoolExecutor() as p:
        rows = [x for r in p.map(never_alone, *zip(*[(c, n) for n in (3, 8) for c in t.country.unique()])) for x in r]
    U = pd.DataFrame(rows, columns=["country", "size", "year", "off", "known", "part"])
    for (size, late), d in U.groupby(["size", U.year > 1900]):
        h = [d.assign(h=d.off.abs() < om.Z80 * np.sqrt(d.known + (k * d.part) ** 2)).groupby("country").h.mean().mean() for k in np.arange(.3, 2, .05)]
        print(f"never counted alone, {size} neighbours, {'after' if late else 'up to'} 1900: {len(d)} numbers of {d.country.nunique()} countries. Middle miss {100 * (np.exp(d.off.abs().median()) - 1):.0f} %. "
              f"The range holds {100 * h[14]:.0f} %. It would hold 80 % if the error of the part were {.3 + .05 * np.argmin([abs(x - .8) for x in h]):.2f} times as wide")
