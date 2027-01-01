"""Would the rule of the years before 1800 do as well after 1800? It hides the same numbers as tests_after_1800.py and works out the shares with both rules. 15 seconds, writes nothing.

    python open_map/how_it_was_made/old_rule_after_1800.py

The old rule (openmap.Country) mixes HYDE's pattern with all counts, nearer ones more. Here it gets the same counts after 1800 and HYDE's years after 1800.
China is left out: its counts before 1800 are only there as shares. The rule after 1800 was written before this comparison was made."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hidden_census import after_1800 as A, openmap as om  # noqa: E402

table, later = om.table, A._tables()
old = table("counts").query(f"year < {A.FIRST}")
KEY = ["country", "count", "unit"]
COUNTS = pd.concat([old[[*KEY, "year", "number"]], later.drop_duplicates(KEY)[[*KEY, "year", "number"]]], ignore_index=True).astype({"year": float}).round({"year": 0}).astype({"year": int})
PLACES = pd.concat([table("places").merge(old[KEY], on=KEY), later[[*KEY, "region_id", "part"]]], ignore_index=True)
YEARS = [*om.HYDE_YEARS, *A.YEARS]


def background(y, ids):
    """openmap._background with HYDE's years up to 2020."""
    r, H = om._ground()
    near = lambda k: H[om._nearest(k, YEARS)]
    s = pd.DataFrame({i: near(k) / near(k).sum() for i, k in enumerate((max(1000, y - 100), y, min(2020, y + 100)))}).median(axis=1)
    h, land = s.reindex(ids).fillna(0).values, r.land_km2.reindex(ids).fillna(0).values
    land = land / max(land.sum(), 1e-9)
    return np.log(.8 * h / max(h.sum(), 1e-9) + .2 * land + 1e-9) if h.sum() > 0 else np.log(land + 1e-9)


def one(key):
    om.table = lambda n: {"counts": COUNTS, "places": PLACES}.get(n) if n in ("counts", "places") else table(n)
    om.HYDE_YEARS, om._background = YEARS, background
    land, count = key
    d = later[(later.country == land) & (later["count"] == count)]
    y = int(round(d.year.iloc[0]))
    hide = set(COUNTS.year[(COUNTS.country == land) & ((COUNTS.year - y).abs() <= A.NEAR) & (COUNTS.year >= A.FIRST)])
    c = om.Country(land, tuple(hide))
    part = pd.Series(np.exp(c.log_shares(y)), c.ids).reindex(d.region_id).values * d.part
    n = d.groupby("unit").number.first()
    e = part.groupby(d.unit).sum().reindex(n.index)
    return land, count, round(float(50 * np.abs(n / n.sum() - e / e.sum()).sum()), 1)


if __name__ == "__main__":
    t = table("tests_after_1800")
    t = t[t.our_rule.notna() & (t.country != "China")]
    with ProcessPoolExecutor() as p:
        o = pd.DataFrame(p.map(one, list(t[["country", "hidden"]].itertuples(index=False, name=None)), chunksize=4), columns=["country", "hidden", "old_rule"])
    d = t.merge(o, on=["country", "hidden"])
    for what, q in (("real counts", d[d.kind == "count"]), ("all numbers", d)):
        m = q.groupby("country")[["our_rule", "old_rule", "HYDE"]].mean().mean()
        print(f"{what}: {len(q)} hidden, mean of {q.country.nunique()} countries: rule after 1800 {m.our_rule:.1f} %, rule before 1800 {m.old_rule:.1f} %, HYDE {m.HYDE:.1f} %. The rule after 1800 is closer in {(q.our_rule < q.old_rule).sum()}, {(q.our_rule == q.old_rule).sum()} ties")
