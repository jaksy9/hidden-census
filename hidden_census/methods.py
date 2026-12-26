"""The baselines. A method is a function: Task -> people per unit.

Return a pandas Series (index = unit), or a DataFrame with the columns people, low, high,
where low and high are a range that should hold the truth 8 times out of 10.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .data import Task


def _around(t: Task) -> tuple[int, int]:
    ys = list(t.known.columns)
    before, after = [y for y in ys if y < t.hidden], [y for y in ys if y > t.hidden]
    return (max(before) if before else min(after)), (min(after) if after else max(before))


def _fit(p: pd.Series, t: Task) -> pd.Series:
    return p if t.total is None else p / p.sum() * t.total


def straight_line(t: Task) -> pd.Series:
    """The same number of people is added every year."""
    a, b = _around(t)
    w = 0 if a == b else (t.hidden - a) / (b - a)
    return _fit(t.known[a] * (1 - w) + t.known[b] * w, t)


def steady_growth(t: Task) -> pd.Series:
    """The same percentage is added every year."""
    a, b = _around(t)
    w = 0 if a == b else (t.hidden - a) / (b - a)
    return _fit(np.exp(np.log(t.known[a]) * (1 - w) + np.log(t.known[b]) * w), t)


def _losses(d: pd.DataFrame, year: int) -> float:
    """Log of the share of people left after all disasters before `year`."""
    s = 0.0
    for r in d.itertuples():
        if r.kind == "shock" and r.start < year:
            s += np.log(1 - r.loss)
        elif r.kind == "drain":  # a yearly loss that fades out until `end`
            e = min(max(year - r.start, 0), r.end - r.start)
            s -= r.loss * (e - e * e / (2 * (r.end - r.start)))
    return s


def simple_rule(t: Task) -> pd.Series:
    """Steady growth between known disasters. The rule to beat."""
    a, b = _around(t)
    if a == b:
        return steady_growth(t)
    s = {y: _losses(t.disasters, y) for y in (a, b, t.hidden)}
    growth = (np.log(t.known[b] / t.known[a]) - (s[b] - s[a])) / (b - a)
    return _fit(t.known[a] * np.exp(growth * (t.hidden - a) + s[t.hidden] - s[a]), t)


BASELINES = {"straight line": straight_line, "steady growth": steady_growth, "simple rule": simple_rule}
