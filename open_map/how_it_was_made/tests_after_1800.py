"""Hides every count after 1800, one after the other, works it out from the rest, and writes tests_after_1800.csv. One minute.

    python open_map/how_it_was_made/tests_after_1800.py

With a count all other numbers of its country within 15 years are hidden too, and every published total. What is hidden does not have to be a count: "kind" says what it is.
A number out of a data set (HANZE, GHS-POP) is no independent test of numbers out of the same data set, so the summary takes the counts alone."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hidden_census import after_1800 as A, openmap as om  # noqa: E402

COLUMNS = ["our_rule", "without_disasters", "closest_number_copied", "HYDE"]


def row(k):
    x = A.hidden(*k)
    return dict(country=x["country"], hidden=x["hidden"], year=x["year"], kind=x["kind"], units=x["units"], years_to_closest_number=x["years_to_closest_number"], **{c: x["wrong"][c] if x["wrong"] else None for c in COLUMNS},
                **{f"{c}_total_off": x["total_off"][c] for c in COLUMNS}, ranges_held=x["ranges_held"])


def work_out() -> pd.DataFrame:
    t = A._tables()
    todo = list(t.groupby(["country", "year", "count"]).size().reset_index()[["country", "count"]].itertuples(index=False, name=None))
    with ProcessPoolExecutor() as p:
        return pd.DataFrame(p.map(row, todo, chunksize=4))


def summary(t: pd.DataFrame) -> pd.DataFrame:
    """Every country counts the same: first the middle of its tests, then the middle of the countries."""
    return t.groupby("country")[COLUMNS + [f"{c}_total_off" for c in COLUMNS]].agg(lambda x: x.abs().mean())


if __name__ == "__main__":
    t = work_out()
    t.to_csv(om.DATA / "tests_after_1800.csv", index=False)
    for name, d in (("all hidden numbers", t), ("only counts", t[t.kind == "count"])):
        print(name, len(d), summary(d).mean().round(1).to_dict(), "ranges held", round(100 * d.ranges_held.sum() / d.units.sum()), "%")
