"""The repair of 1 January 2027: the old provinces of Russia, Galicia and East Prussia are divided by their own districts, no longer by HYDE (research/atlas/russia_1795.py).

    bash research/atlas/all.sh open                                works out the open map in the work folder
    python open_map/how_it_was_made/russia_rows.py                 takes over the rows that changed, and nothing else
    python -m hidden_census rebuild --save                         works out the map again
    python open_map/how_it_was_made/hyde_rows.py tests             hides every count again and writes tests.csv
    python open_map/how_it_was_made/russia_rows.py before          every hidden count with the map before and now, in russia_rows_tests.csv

"Before" is the map of the commit BEFORE."""
import json
import os
import sys
from pathlib import Path

import pandas as pd

os.environ["HIDDEN_CENSUS_MAP"] = "open"
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]), str(HERE.parents[1] / "research/atlas")]
import hyde_rows as H

MAP = HERE.parent
BEFORE = "72ec303"
NEW_SOURCES = ("zyablovsky1807", "becher1841", "hassel1819")
# country, count, units (None: all)
ROWS = [(H.RUSSIA, "governorates", None), (H.RUSSIA, "regions", None), (H.RUSSIA, "part 1805", ("rest",)), ("Poland", "Prussian provinces", ("Subcarpathian", "Lesser Poland")), ("Romania", "districts", ("Suceava",))]


def take_over() -> None:
    from where import B
    read = lambda f: pd.read_csv(f, dtype=str, keep_default_na=False)
    run = Path(B) / "export"
    for n in ("counts", "places"):
        old, new = read(MAP / f"{n}.csv"), read(run / f"{n}.csv")
        for country, count, units in ROWS:
            mine = lambda d: (d.country == country) & (d["count"] == count) & (d.unit.isin(units) if units else True)
            k, put = old.index[mine(old)], new[mine(new)]
            if units:      # single rows, each in its place
                if n == "places":
                    assert old[mine(old)].values.tolist() == put.values.tolist(), f"{country}, {count}: other places"
                    continue
                assert old.loc[k, H.KEY].values.tolist() == put[H.KEY].values.tolist()
                print(n, country, count, *[f"{u}: {a} is now {b}." for u, a, b in zip(put.unit, old.loc[k, "number"], put.number)])
                old.loc[k] = put.values
            else:
                assert len(k) == k[-1] - k[0] + 1, "the rows do not stand together"
                old = pd.concat([old.loc[:k[0] - 1], put, old.loc[k[-1] + 1:]], ignore_index=True)
                print(n, country, count, len(k), "rows before,", len(put), "now")
        old.to_csv(MAP / f"{n}.csv", index=False)
    old, new = read(MAP / "countries.csv"), read(run / "countries.csv")
    assert old[["country", "year"]].equals(new[["country", "year"]])
    k = old.index[(old != new).any(axis=1)]
    assert set(old.country[k]) <= {H.RUSSIA}, set(old.country[k])
    for i in k:
        print("countries.csv:", old.loc[i].tolist(), "is now", new.loc[i].tolist())
    new.to_csv(MAP / "countries.csv", index=False)
    old, new = read(MAP / "sources.csv"), read(run / "sources.csv").set_index("source_id")
    if "hassel1805" in set(old.source_id):
        i = old.index[old.source_id == "hassel1805"].item()
        old = pd.concat([old.loc[:i - 1], new.loc[list(NEW_SOURCES)].reset_index(), old.loc[i + 1:]], ignore_index=True)
    old.loc[old.source_id == "prussia", "source"] = new.at["prussia", "source"]
    old.to_csv(MAP / "sources.csv", index=False)
    law, now = [json.loads((d / "range.json").read_text()) for d in (MAP, run)]      # the widths of the ranges stay, only how often they held is told anew
    for c in (H.RUSSIA, "Romania"):
        print("ranges that held the hidden number, percent:", c, law["held_percent"][c], "is now", now["held_percent"][c])
        law["held_percent"][c] = now["held_percent"][c]
    (MAP / "range.json").write_text(json.dumps(law, indent=1))
    print("sources that no count uses:", set(old.source_id) - set(read(MAP / "counts.csv").source_id))


def before(commit=BEFORE, out=HERE / "russia_rows_tests.csv", countries=(H.RUSSIA, "Romania")) -> None:
    H.BEFORE = commit
    names = "hyde", "countries", "counts", "places", "estimates"
    H.before(names, out)
    # the old numbers of 1795 were themselves divided by HYDE, so the old map met them easily. Therefore also: the map before, without the hidden count, measured on the numbers of now
    import io
    import subprocess

    import numpy as np
    from hidden_census import openmap
    d = pd.read_csv(out, dtype={"also_hidden": str})
    old, now = {n: pd.read_csv(io.StringIO(subprocess.run(["git", "show", f"{commit}:open_map/{n}.csv"], cwd=MAP, capture_output=True, text=True, check=True).stdout)) for n in names}, openmap.table
    rows = d.index[d.country.isin(countries)]
    counted = {i: [a for a in openmap.Country(d.country[i]).counts if a[0] == d.hidden_year[i]] for i in rows}
    openmap.table = lambda n: old[n] if n in old else now(n)
    [f.cache_clear() for f in (openmap._ground, openmap._losses, openmap._country)]
    for i in rows:
        also = [int(x) for x in d.also_hidden[i].split()] if isinstance(d.also_hidden[i], str) else []
        v, w = np.concatenate([a[2] for a in counted[i]]), np.vstack([a[3] for a in counted[i]])
        e = w @ np.exp(openmap.Country(d.country[i], hide=(d.hidden_year[i], *also)).log_shares(d.hidden_year[i]))
        d.loc[i, "map_before_on_the_numbers_of_now"] = round(float(50 * np.abs(v / v.sum() - e / e.sum()).sum()), 1)
    openmap.table = now
    [f.cache_clear() for f in (openmap._ground, openmap._losses, openmap._country)]
    d.to_csv(out, index=False)
    print(d.loc[rows].to_string(index=False))


if __name__ == "__main__":
    {"before": before}.get("".join(sys.argv[1:]), take_over)()
