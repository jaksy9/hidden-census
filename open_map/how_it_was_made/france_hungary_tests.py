"""Hidden counts of France and Hungary with the counts of france_1700.py and hungary_counties.py.

    python open_map/how_it_was_made/france_hungary_tests.py          hides every count of the two countries again and writes their rows of tests.csv
    python open_map/how_it_was_made/france_hungary_tests.py before   all hidden counts of all countries with the map before and now, in france_hungary_tests.csv

"Before" is the map of the commit BEFORE. Both maps are scored on the same units, those of the map now.
The column for Vauban's own numbers in 1700 is scored on those numbers, because there the correction changes the hidden count itself."""
import io
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1]), str(HERE)]
MAP = HERE.parent
BEFORE = "6c66d42"
COUNTRIES = ("France", "Hungary")


def tests() -> None:
    from hidden_census import openmap
    t = pd.read_csv(MAP / "tests.csv", dtype={"also_hidden": str}, keep_default_na=False, na_values=[""])
    first, out = t.index[t.country.isin(COUNTRIES)][0], []
    for c in COUNTRIES:
        years = sorted(openmap.Country(c).shares)
        for y in [y for y in years if y < 1800]:
            near = " ".join(str(z) for z in years if z != y and abs(z - y) <= 60)
            also = [""] + ([near] if near else []) + (["1700"] if (c, y) == ("France", 1328) else [])
            for a in also:
                x = openmap.hide(c, y, [int(z) for z in a.split()])
                out.append((c, y, a, x["units"], x.get("years_to_closest_count"), x["our_rule"], x.get("straight_line"), x.get("closest_count_copied"), x["background_only"], x["HYDE"], "yes: python -m hidden_census hide"))
    rest = t[~t.country.isin(COUNTRIES)]
    new = pd.concat([rest[rest.index < first], pd.DataFrame(out, columns=t.columns), rest[rest.index > first]], ignore_index=True)
    new.to_csv(MAP / "tests.csv", index=False)
    e = new.groupby(["country", "hidden_year"])[["our_rule", "straight_line", "closest_count_copied", "HYDE"]].mean()
    m = e.groupby("country").mean()
    print(new[new.country.isin(COUNTRIES)].iloc[:, :10].to_string(index=False))
    print(f"{len(e)} counts of {len(m)} countries, mean of the countries:", m.mean().round(2).to_dict(), "closer than HYDE in", int((e.our_rule < e.HYDE).sum()))


def before() -> None:
    from hidden_census import openmap
    import france_1700
    now = openmap.table
    old = {n: pd.read_csv(io.StringIO(subprocess.run(["git", "show", f"{BEFORE}:open_map/{n}.csv"], cwd=MAP, capture_output=True, text=True, check=True).stdout)) for n in ("counts", "places")}
    plain = None
    if france_1700.CORRECT or france_1700.LEFT_OUT:   # the map now, but with Vauban's own numbers for the three provinces
        c, p = france_1700.tables(correct=(), left_out=())
        keep = lambda d: d[~((d.country == "France") & (d["count"] == france_1700.COUNT))]
        plain = {"counts": pd.concat([keep(now("counts")), c]), "places": pd.concat([keep(now("places")), p])}

    def wrong(tables, country, year, also):
        """Percent of the people in the wrong unit; the units are those of the map now"""
        full = openmap.Country(country)
        k = [a for a in full.counts if a[0] == year]
        v, W = np.concatenate([a[2] for a in k]), np.vstack([a[3] for a in k])
        openmap.table = lambda n: tables[n] if n in tables else now(n)
        m = openmap.Country(country, hide=(year, *also))
        openmap.table = now
        e = W @ np.exp(m.log_shares(year))
        return round(float(50 * np.abs(v / v.sum() - e / e.sum()).sum()), 1)

    rows = []
    for r in pd.read_csv(MAP / "tests.csv", dtype={"also_hidden": str}).fillna({"also_hidden": ""}).itertuples():
        also = [int(z) for z in r.also_hidden.split()]
        if r.can_be_repeated.startswith("no"):   # China, nothing changed
            b = n = r.our_rule
        else:
            b, n = wrong(old, r.country, r.hidden_year, also), wrong({}, r.country, r.hidden_year, also)
        u = np.nan
        if plain and r.country == "France" and r.hidden_year == 1700:   # here the hidden numbers themselves are Vauban's
            openmap.table = lambda x: plain[x] if x in plain else now(x)
            x = openmap.hide("France", 1700, also)
            openmap.table, u = now, x["our_rule"]
            print("France 1700 with Vauban's own numbers: our rule", u, "HYDE", x["HYDE"], "closest count copied", x.get("closest_count_copied"))
        elif plain and r.country == "France":
            u = wrong(plain, r.country, r.hidden_year, also)
        rows.append((r.country, r.hidden_year, r.also_hidden, r.units, b, n, u, r.HYDE))
    d = pd.DataFrame(rows, columns=["country", "hidden_year", "also_hidden", "units", "map_before", "map_now", "map_now_with_vauban_uncorrected", "HYDE"])
    d.to_csv(HERE / "france_hungary_tests.csv", index=False)
    print(d[(d.map_before != d.map_now) | d.country.isin(COUNTRIES)].to_string(index=False))
    e = d.groupby(["country", "hidden_year"])[["map_before", "map_now", "HYDE"]].mean()
    print(len(e), "counts, mean of the countries", e.groupby("country").mean().mean().round(2).to_dict(), "closer than HYDE before", int((e.map_before < e.HYDE).sum()), "now", int((e.map_now < e.HYDE).sum()))


if __name__ == "__main__":
    {"before": before}.get("".join(sys.argv[1:]), tests)()
