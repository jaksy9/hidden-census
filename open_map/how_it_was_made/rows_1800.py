"""The second repair of 1800, 1 January 2027: Slovenia, Croatia, northern Serbia, Transylvania, Scotland, Sweden and Silesia are divided by their own old districts, no longer by HYDE
(habsburg_1805.py, scotland.py, silesia_1817.py and the table SE1805 in data_more.py, all in research/atlas).

    bash research/atlas/all.sh open                              works out the open map in the work folder
    python open_map/how_it_was_made/rows_1800.py                 takes over the rows that changed, and nothing else
    python -m hidden_census rebuild --save                       works out the map again
    python open_map/how_it_was_made/hyde_rows.py tests           hides every count again and writes tests.csv
    python open_map/how_it_was_made/rows_1800.py before          every hidden count with the map before and now, in rows_1800_tests.csv

"Before" is the map of the commit BEFORE."""
import json
import sys
from pathlib import Path

import pandas as pd

import russia_rows as R

BEFORE = "9039a99"
# country, its count before (None: a new one, it goes behind the last count of the country), its count now
ROWS = [("Balkans", "part 1805", "part 1800"), ("Poland", "Prussian provinces", "Prussian provinces"), ("Romania", "part 1800", "part 1800"), ("Scotland", "counties", "counties"), ("Sweden", None, "single counties")]
NEW_SOURCES = ("habsburg1805", "parishes1831", "sinclair1798")
COUNTRIES = tuple(c for c, _, _ in ROWS)


def take_over() -> None:
    from where import B
    read = lambda f: pd.read_csv(f, dtype=str, keep_default_na=False)
    run = Path(B) / "export"
    for n in ("counts", "places"):
        old, new = read(R.MAP / f"{n}.csv"), read(run / f"{n}.csv")
        for country, was, now in ROWS:
            k = old.index[(old.country == country) & (old["count"] == was if was else True)]
            put = new[(new.country == country) & (new["count"] == now)]
            assert len(k) and len(put), (country, was, now)
            assert not was or len(k) == k[-1] - k[0] + 1, "the rows do not stand together"
            old = pd.concat([old.loc[:k[0] - 1] if was else old.loc[:k[-1]], put, old.loc[k[-1] + 1:]], ignore_index=True)
            print(n, country, now, len(k) if was else 0, "rows before,", len(put), "now")
        if n == "counts":      # the rest of an older count is the country total of that year less the units that were counted, so it moves with the totals
            at = new[new.unit == "rest"].set_index(["country", "count", "year"]).number
            for i in old.index[(old.unit == "rest") & old.country.isin(COUNTRIES)]:
                now = at[tuple(old.loc[i, ["country", "count", "year"]])]
                if old.at[i, "number"] != now:
                    print("the rest of", *old.loc[i, ["country", "count"]], old.at[i, "number"], "is now", now)
                    old.at[i, "number"] = now
        old.to_csv(R.MAP / f"{n}.csv", index=False)
    old, new = read(R.MAP / "countries.csv"), read(run / "countries.csv")
    assert old[["country", "year"]].equals(new[["country", "year"]])
    k = old.index[(old != new).any(axis=1)]
    assert set(old.country[k]) == {"Balkans"}, set(old.country[k])
    for i in k:
        print("countries.csv:", old.loc[i].tolist(), "is now", new.loc[i].tolist())
    new.to_csv(R.MAP / "countries.csv", index=False)
    old, new = read(R.MAP / "sources.csv"), read(run / "sources.csv").set_index("source_id")
    if NEW_SOURCES[0] not in set(old.source_id):
        old = pd.concat([old, new.loc[list(NEW_SOURCES)].reset_index()], ignore_index=True)
    for c in ("source", "licence"):
        old.loc[old.source_id == "hassel1819", c] = new.at["hassel1819", c]
    old.to_csv(R.MAP / "sources.csv", index=False)
    law, now = [json.loads((d / "range.json").read_text()) for d in (R.MAP, run)]      # the widths of the ranges stay, only how often they held is told anew
    for c in COUNTRIES:
        if c in now["held_percent"]:
            print("ranges that held the hidden number, percent:", c, law["held_percent"].get(c), "is now", now["held_percent"][c])
            law["held_percent"][c] = now["held_percent"][c]
    (R.MAP / "range.json").write_text(json.dumps(law, indent=1))
    print("sources that no count uses:", set(old.source_id) - set(read(R.MAP / "counts.csv").source_id))


if __name__ == "__main__":
    R.before(BEFORE, R.HERE / "rows_1800_tests.csv", COUNTRIES) if sys.argv[1:] == ["before"] else take_over()
