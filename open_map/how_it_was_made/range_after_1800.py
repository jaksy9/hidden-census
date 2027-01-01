"""How wide must a range after 1800 be? It hides every number once, as tests_after_1800.py does, and looks for the DRIFT with which 80 % of the regions lie in their range. 20 seconds, writes nothing.

    python open_map/how_it_was_made/range_after_1800.py

Only regions with a number of their own and with numbers on both sides in time. The map uses a little more than this fit (after_1800.DRIFT), because the same numbers are behind the fit and the test.
It also fits without each country in turn and looks how often the range then holds in the country that was left out."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hidden_census import after_1800 as A, openmap as om  # noqa: E402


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
        out.append((key[0], q.year, off, (1 - w) ** 2 * a.sd ** 2 + w ** 2 * b.sd ** 2 + A.ERROR[q.kind] ** 2, x * y / (x + y)))
    return out


def held(d, drift):
    """How often the range holds, every country the same."""
    return d.assign(h=d.off.abs() < om.Z80 * np.sqrt(d.known + drift ** 2 * d.years)).groupby("country").h.mean().mean()


def fit(d):
    grid = np.arange(.005, .08, .0005)
    return float(grid[np.argmin([abs(held(d, g) - .8) for g in grid])])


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
