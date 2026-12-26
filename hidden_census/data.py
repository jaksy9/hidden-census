"""Loads the counts, the disasters and the list of hidden years."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA, LOCAL = ROOT / "data", ROOT / "data" / "local"


@dataclass
class Task:
    """What a method gets to see. The hidden numbers are not in here."""

    country: str
    hidden: int
    known: pd.DataFrame  # units x years, people; the hidden year is missing
    units: pd.DataFrame  # index = unit; columns region, lat, lon, area_km2 (may be empty)
    disasters: pd.DataFrame  # columns start, end, loss, kind
    total: float | None = None  # the country's total in the hidden year, only if the task gives it


@dataclass
class Case:
    country: str
    hidden: int
    known_years: list[int]
    truth: pd.Series = field(repr=False, default=None)


def datasets() -> pd.DataFrame:
    return pd.read_csv(DATA / "datasets.csv").set_index("country")


def available() -> list[str]:
    """Countries whose file is there. Some have to be fetched first."""
    return [c for c in datasets().index if path(c).exists()]


def path(country: str) -> Path:
    d = datasets().loc[country]
    return (DATA if d.in_repo == "yes" else LOCAL) / d.file


def counts(country: str) -> pd.DataFrame:
    """units x years"""
    d = pd.read_csv(path(country)).pivot(index="unit", columns="year", values="people")
    d.columns = [int(c) for c in d.columns]
    return d.astype(float)


def units(country: str) -> pd.DataFrame:
    u = pd.read_csv(DATA / "units.csv")
    return u[u.country == country].drop(columns="country").set_index("unit")


def on_map(country: str, units: pd.Index) -> pd.Index:
    """For Brabant, Hainaut and Holland: the units whose old borders are in the atlas. Elsewhere: all."""
    p = pd.read_csv(DATA / "low_countries_places.csv")
    return units.intersection(p.unit[p.country == country]) if (p.country == country).any() else units


def disasters(country: str) -> pd.DataFrame:
    d = pd.read_csv(DATA / "disasters.csv")
    return d[d.country == country].drop(columns="country").reset_index(drop=True)


def cases(countries: list[str] | None = None) -> list[Case]:
    out = []
    for r in pd.read_csv(DATA / "tasks.csv").itertuples():
        if r.country not in (countries or available()):
            continue
        known = [int(y) for y in str(r.known_years).split()]
        d = counts(r.country)[known + [r.hidden]]
        skip = str(r.leave_out).split(";") if isinstance(r.leave_out, str) else []
        d = d.drop(index=[s for s in skip if s in d.index]).dropna()
        out.append(Case(r.country, int(r.hidden), known, d[r.hidden]))
    return out


def task(case: Case, give_total: bool) -> Task:
    d = counts(case.country).loc[case.truth.index, case.known_years]
    return Task(case.country, case.hidden, d, units(case.country).reindex(d.index), disasters(case.country),
                float(case.truth.sum()) if give_total else None)
