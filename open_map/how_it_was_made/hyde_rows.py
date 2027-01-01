"""HYDE 3.5 in all years of the open map. Before, 1100, 1200, 1500, 1720, 1750 and 1780 came from the older HYDE 3.2.1.

    bash research/atlas/all.sh open                              works out the open map in the work folder
    python open_map/how_it_was_made/hyde_rows.py                 takes over what comes from HYDE, and nothing else
    python -m hidden_census rebuild --save                       works out the map again
    python open_map/how_it_was_made/hyde_rows.py tests           hides every count again and writes tests.csv
    python open_map/how_it_was_made/china_rows.py tests          the seven hidden counts of China, into tests.csv
    python open_map/how_it_was_made/hyde_rows.py before          every hidden count with the map before and now, in hyde_rows_tests.csv

What comes from HYDE: the people of HYDE in every region (hyde.csv, and rounded beside our numbers in estimates.csv), the totals of countries that rest on HYDE (countries.csv), and the one
count that is the rest of such a total (Russia 1495). Counts and places that the run does not know stay as they are.
"Before" is the map of the commit BEFORE. The counts of China are hidden with china_rows.py, because the borders of its old units may not be passed on."""
import io
import os
import subprocess
import sys
from pathlib import Path

import pandas as pd

os.environ["HIDDEN_CENSUS_MAP"] = "open"
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1]), str(HERE.parents[1] / "research/atlas")]
MAP = HERE.parent
BEFORE = "4b8db1f"
RUSSIA = "Russia, Ukraine, Belarus, Baltic"
KEY = ["country", "count", "year", "unit"]


def take_over() -> None:
    from hidden_census import openmap
    from where import B
    read = lambda f: pd.read_csv(f, dtype=str, keep_default_na=False)
    for n, key in (("hyde", ["region_id"]), ("countries", ["country", "year"])):
        old, new = read(MAP / f"{n}.csv"), read(Path(B) / "export" / f"{n}.csv")
        assert list(old.columns) == list(new.columns) and old[key].equals(new[key]), f"{n}.csv of the run has other rows"
        print(f"{n}.csv:", int((old != new).any(axis=1).sum()), "of", len(old), "rows change")
        new.to_csv(MAP / f"{n}.csv", index=False)
    old, new = read(MAP / "counts.csv"), read(Path(B) / "export" / "counts.csv")
    rest = lambda d: d[(d.country == RUSSIA) & (d.kind == "rest of the country total")].set_index(KEY).number
    a, b = rest(old), rest(new)
    assert a.index.equals(b.index) and a.index.is_unique
    for k in a.index[a != b]:
        print("counts.csv:", *k, a[k], "is now", b[k])
        old.loc[(old[KEY] == list(k)).all(axis=1), "number"] = b[k]
    old.to_csv(MAP / "counts.csv", index=False)
    old, new = read(MAP / "sources.csv"), read(Path(B) / "export" / "sources.csv").set_index("source_id")
    old.loc[old.source_id == "hyde", ["source", "link", "licence"]] = new.loc["hyde", ["source", "link", "licence"]].values
    old.to_csv(MAP / "sources.csv", index=False)
    e, h = read(MAP / "estimates.csv"), openmap.table("hyde").set_index("region_id")   # "rebuild --save" does not touch this column
    e["hyde_people"] = [str(round(float(f"{h.at[r, y]:.3g}"))) for r, y in zip(e.region_id, e.year)]
    e.to_csv(MAP / "estimates.csv", index=False)


def listed() -> pd.DataFrame:
    return pd.read_csv(MAP / "tests.csv", dtype={"also_hidden": str}, keep_default_na=False, na_values=[""])


def score(t: pd.DataFrame, columns: list[str]) -> dict:
    e = t.groupby(["country", "hidden_year"])[columns].mean()
    return {"counts": len(e), **e.groupby("country").mean().mean().round(2).to_dict()}


def again(t: pd.DataFrame) -> pd.DataFrame:
    """The same hidden counts, worked out with the tables that openmap reads now."""
    from hidden_census import openmap
    t = t.copy()
    for i, r in t.iterrows():
        if r.can_be_repeated.startswith("yes"):   # those of China cannot be repeated here, and HYDE's cells in China are the same in both versions
            x = openmap.hide(r.country, r.hidden_year, [int(z) for z in r.also_hidden.split()] if isinstance(r.also_hidden, str) else [])
            for c in ("units", "years_to_closest_count", "our_rule", "straight_line", "closest_count_copied", "background_only", "HYDE"):
                t.loc[i, c] = x.get(c)
    return t


def tests() -> None:
    t = again(listed())
    t.to_csv(MAP / "tests.csv", index=False)
    print(score(t, ["our_rule", "straight_line", "closest_count_copied", "HYDE"]))


def before(tables=("hyde", "countries", "counts", "estimates"), out=HERE / "hyde_rows_tests.csv") -> None:
    from hidden_census import openmap
    now = openmap.table
    old = {n: pd.read_csv(io.StringIO(subprocess.run(["git", "show", f"{BEFORE}:open_map/{n}.csv"], cwd=MAP, capture_output=True, text=True, check=True).stdout)) for n in tables}   # estimates: the great disasters read them
    fresh = lambda: [f.cache_clear() for f in (openmap._ground, openmap._losses, openmap._country)]
    new = again(listed())
    openmap.table = lambda n: old[n] if n in old else now(n)
    fresh()
    a = again(listed())
    openmap.table = now
    fresh()
    d = new[["country", "hidden_year", "also_hidden", "units"]].assign(map_before=a.our_rule, map_now=new.our_rule, HYDE_before=a.HYDE, HYDE_now=new.HYDE)
    d.to_csv(out, index=False)
    print(d[(d.map_before != d.map_now) | (d.HYDE_before != d.HYDE_now)].to_string(index=False))
    print(score(d, ["map_before", "map_now", "HYDE_before", "HYDE_now"]))


if __name__ == "__main__":
    {"tests": tests, "before": before}.get("".join(sys.argv[1:]), take_over)()
