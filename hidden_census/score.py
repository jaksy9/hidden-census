"""Scores guesses against the hidden counts."""
from __future__ import annotations

from typing import Callable

import numpy as np
import pandas as pd

from . import data
from .methods import BASELINES


def measures(guess: pd.DataFrame, truth: pd.Series, region: pd.Series) -> dict:
    """typical_miss: half of the units are closer than this, in %.
    wrong_region: share of the people that is in the wrong region, in % (the country's total does not matter here).
    total_miss: error of the country's total, in %.
    in_range: how often the 80 % range holds the truth, in %.
    """
    p = guess["people"].reindex(truth.index).astype(float)
    if p.isna().any() or (p < 0).any() or p.sum() <= 0:
        raise ValueError(f"the guess needs a number for every unit, missing or negative: {list(p.index[p.isna() | (p < 0)])}")
    pr, tr = p.groupby(region).sum(), truth.groupby(region).sum()
    out = dict(typical_miss=100 * (p / truth - 1).abs().median(),
               wrong_region=50 * (pr / pr.sum() - tr / tr.sum()).abs().sum(),
               total_miss=100 * (p.sum() / truth.sum() - 1), units=len(truth), regions=len(tr))
    if {"low", "high"} <= set(guess.columns):
        lo, hi = guess["low"].reindex(truth.index), guess["high"].reindex(truth.index)
        out["in_range"] = 100 * float(((truth >= lo) & (truth <= hi)).mean())
    return out


def run(methods: dict[str, Callable], countries: list[str] | None = None) -> pd.DataFrame:
    rows = []
    for c in data.cases(countries):
        region = data.units(c.country).region.reindex(c.truth.index)
        for given in (False, True):
            for name, f in methods.items():
                g = f(data.task(c, given))
                g = g.to_frame("people") if isinstance(g, pd.Series) else g
                rows.append(dict(country=c.country, hidden=c.hidden, total_given=given, method=name,
                                 **measures(g, c.truth, region)))
    return pd.DataFrame(rows)


def hyde(countries: list[str] | None = None) -> pd.DataFrame:
    """HYDE 3.5 against the same hidden years. It is a world map and was not made from these counts,
    so it is a yardstick, not a competitor: only the share per region is compared."""
    h = pd.read_csv(data.ROOT / "baselines" / "hyde35_regions.csv")
    rows = []
    for c in data.cases(countries):
        region = data.units(c.country).region.reindex(c.truth.index)
        t = c.truth.groupby(region).sum()
        q = h[(h.country == c.country) & (h.hidden == c.hidden)].set_index("region").people.reindex(t.index)
        if q.isna().any():
            continue
        rows.append(dict(country=c.country, hidden=c.hidden, method="HYDE 3.5",
                         wrong_region=50 * (q / q.sum() - t / t.sum()).abs().sum(), regions=len(t)))
    return pd.DataFrame(rows)


def summary(r: pd.DataFrame, h: pd.DataFrame) -> str:
    """Markdown tables: mean over the hidden years of each country."""
    order = list(dict.fromkeys(r.method))
    a = r[~r.total_given].pivot_table(index="country", columns="method", values="typical_miss", sort=False)[order]
    g = r[r.total_given].pivot_table(index="country", columns="method", values="typical_miss", sort=False)[order]
    w = r[~r.total_given].pivot_table(index="country", columns="method", values="wrong_region", sort=False)[order]
    if len(h):
        w = w.join(h.groupby("country").wrong_region.mean().rename("HYDE 3.5"))
    n = r[~r.total_given].groupby("country").hidden.unique().map(lambda x: ", ".join(map(str, sorted(x))))
    return "\n".join([
        "## Typical miss, a whole year hidden (%)", "Half of the units are closer than this.", "", _md(a, n),
        "", "## Typical miss, the country's total is given (%)", "", _md(g, n),
        "", "## People in the wrong region (%)", "HYDE is a world map that was not made from these counts. An empty cell means that we have no map of the old borders yet.", "", _md(w, n), ""])


def _md(d: pd.DataFrame, years: pd.Series) -> str:
    head = ["Country", "Hidden years", *d.columns]
    rows = [[c, years[c], *("" if np.isnan(v) else f"{v:.1f}" for v in d.loc[c])] for c in d.index]
    return "\n".join("| " + " | ".join(x) + " |" for x in [head, ["---"] * 2 + ["---:"] * len(d.columns), *rows])
