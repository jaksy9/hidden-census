"""The map after 1800: 1850, 1900, 1950, 2000, 2020, and every year between.

Before 1800 counts are rare, so the map divides the total of a country (openmap.py). After 1800 nearly every region was counted again and again, so the rule is simpler:
1. Every region starts with its number of 1800 and goes through every count after it.
2. A number for several regions together is divided by the steady growth of each of them between the finer counts around it.
3. Between two counts people grow steadily, and the great disasters of disasters.csv are steps.
4. Where a whole land has no count near a year, a published total (totals_after_1800.csv) says how many people lived there, and the counts around it say where.
HYDE is nowhere in this rule. It only stands beside it."""
from __future__ import annotations

from functools import lru_cache
from types import SimpleNamespace
from typing import NamedTuple

import numpy as np
import pandas as pd

from . import openmap as om

YEARS = [1850, 1900, 1950, 2000, 2020]      # the years of the map after 1800; 1800 itself is openmap's
FIRST = 1806            # older counts stand behind the number of 1800 already
NEAR = 15               # years: a count closer than this is the number's evidence
JOIN = 8                # years: two counts that each hold a part of a region are put together
CHINA = ("China", "Manchuria and Inner Mongolia", "Xinjiang, Tibet and Qinghai")
KINDS = ("count", "data set", "estimate")
REGISTERS = "common people registered"       # Japan: without nobles, servants and small children. Raised by what was missing in 1804
# log scale, one standard deviation
ERROR = {"count": .02, "data set": .03, "estimate": .08}      # the number itself
ROUGH = {("China", "grid of 2020"): .09, ("China", "China 1850"): .15, ("China", "China 1910"): .15, ("China", "China 1919"): .15}      # the grid beside China's census: 6 % off in the middle; the tables of 1910 and 1919: 15 % apart
GRID = .05                                   # the grid beside 713 regions with a count: 2.4 and 3.2 % off in the middle, 85 to 87 % of them less than 10 %
SHARED = {2: .07, 3: .12}                    # more for a number that 2, or 3 and more, regions share
PARTLY = .15                                 # more for the part of a region that a count leaves out
DRIFT = .023, .032                           # before and after 1900: how far people stray from steady growth, times the root of the years. With this the range holds 80 % of the hidden counts (countries left out one by one)
TOGETHER = .5                                # which part of the square of an error the regions of one land share: with this the range holds 80 % of the hidden totals
GROWTH, WOBBLE = .006, .03                   # usual growth a year between two counts, and how far it strays in the root of a year: this says how much of a loss is made good


class Anchor(NamedTuple):
    year: float
    log: float
    sd: float
    kind: str           # a word of KINDS, "map" for 1800, "total" for a published total
    count: str
    regions: int        # how many regions share the number


@lru_cache
def _tables() -> pd.DataFrame:
    """Every count after 1800, one row for every region in it: key, year, kind, unit, number, region, part."""
    a = om.table("counts_after_1800")
    a = a.assign(number=a.number * a.raised_by).merge(om.table("places_after_1800"), on=["country", "count", "unit"])
    b = om.table("counts")
    b = b[(b.year >= FIRST) & (b.unit != "rest") & (b.country != "Korea") & (b.country != "China") & (b.kind == "count")]
    first = om.table("counts")
    first = first[(first.country == "Japan") & (first.year == 1804)].number.sum()
    t = om.table("countries").set_index(["country", "year"]).people
    b = b.assign(number=np.where(b.counted == REGISTERS, b.number * t["Japan", 1800] / first, b.number), kind=np.where(b.counted == REGISTERS, "estimate", b.kind))
    p = om.table("places")
    b = b.merge(p, on=["country", "count", "unit"])
    b["count"] = b["count"].astype(str) + np.where(b["count"].astype(str) == b.year.astype(str), "", " in " + b.year.astype(str))
    d = pd.concat([a, b], ignore_index=True)[["country", "count", "year", "unit", "number", "kind", "region_id", "part"]]
    d = d[d.part > 0].copy()
    d["sharing"] = d.groupby(["country", "count", "unit"]).region_id.transform("size")
    return d


@lru_cache
def _steps() -> dict[str, list[tuple[int, int, float, float, float]]]:
    """For every region the great disasters after 1800: start, end, loss in the books, low, high (log scale)."""
    D, out = om.table("disasters"), {}
    for d in D[D.start > 1800].itertuples():
        for p in d.where.split(";"):
            for i in om._where()[p]:
                out.setdefault(i, []).append((d.start, d.end, *(-np.log(1 - x) for x in (d.share_lost, d.low, d.high))))
    return out


@lru_cache
def _area(where: str) -> list[str]:
    """The regions of a total: names with ; between them, and - before what does not belong to it."""
    w = where.split(";")
    out = {i for p in w if not p.startswith("-") for i in om.resolve(p).region_id}
    return sorted(out - {i for p in w if p.startswith("-") for i in om.resolve(p[1:]).region_id})


def _part(s, e, a, y):
    """Which part of a disaster from year s to year e falls after the year a and not after the year y."""
    return np.clip(np.minimum(e, y) - np.maximum(s - 1, a), 0, None) / (e - s + 1)


def _clock(y: float) -> float:
    """Time as the range sees it: how much uncertainty has passed since the year 0."""
    return DRIFT[0] ** 2 * min(y, 1900) + DRIFT[1] ** 2 * max(y - 1900, 0)


def _between(steps, a: Anchor, b: Anchor, y: float) -> tuple[float, float]:
    """Number (log) and variance in the year y between two anchors. Growth is steady and the losses are steps. Where a loss does not fit the numbers at both ends, loss and growth give way, each by as much as it is uncertain."""
    n, w = b.year - a.year, (y - a.year) / (b.year - a.year)
    s, t, e = _clock(a.year), _clock(y), _clock(b.year)
    m, v = a.log + w * (b.log - a.log), (1 - w) ** 2 * a.sd ** 2 + w ** 2 * b.sd ** 2 + (t - s) * (e - t) / (e - s)
    hit = [(s, e, *(x * _part(s, e, a.year, b.year) for x in k)) for s, e, *k in steps if s <= b.year and e > a.year]
    if hit:
        s, e, loss, low, high = np.array(hit).T
        var = ((high - low) / 2 / om.Z80) ** 2
        V = n * WOBBLE ** 2 + var.sum()
        x = np.clip(loss - var / V * (b.log - a.log + loss.sum() - n * GROWTH), low, high)
        f = np.array([_part(p, q, a.year, y) / max(_part(p, q, a.year, b.year), 1e-9) for p, q in zip(s, e)])
        m += w * x.sum() - (x * f).sum()
        v += ((w - f) ** 2 * var * (1 - var / V)).sum()
    return m, v


class After:
    """The map after 1800, for some lands of the map (countries of regions.csv) or for all. hide: counts that it must not know, as pairs (country, count)."""

    def __init__(self, lands=None, hide=()):
        t, r = _tables(), om.table("regions").set_index("region_id")
        if lands is not None:
            lands = set(lands) | (set(CHINA) if set(lands) & set(CHINA) else set())      # one total holds all three
            t, r = t[t.country.isin(lands)], r[r.country.isin(lands)]
        if hide:
            hide = set(hide)
            t = t[[k not in hide for k in zip(t.country, t["count"])]]
        e, c = om.table("estimates"), om.table("countries")
        self.ids, self.country = list(r.index), r.country
        e, c = e[e.year == 1800].set_index("region_id"), c[c.year == 1800].set_index("country")
        whole = np.log(c.high / c.low) / 2 / om.Z80
        self.anchors = {i: [Anchor(1800, float(np.log(max(e.people[i], 1))), float(np.log(e.high[i] / e.low[i]) / 2 / om.Q80), "map", "", 1)] for i in self.ids}
        self.whole = whole
        t = t.assign(most=t.groupby(["country", "count", "region_id"]).sharing.transform("max"), people=t.number)
        for low, high in ((1, 1), (2, 3), (4, 9), (10, 10 ** 6)):       # the finest numbers first: they divide the coarse ones
            k = (t.sharing >= low) & (t.sharing <= high)
            if high > 1 and k.any():
                d, own = t[k], t[t.sharing < low].groupby(["country", "count", "region_id"])[["people", "part"]].sum()
                own = (own.people / own.part)[own.part >= .25]      # the rest of the region has a finer number in the same count
                size = pd.Series(own.reindex(pd.MultiIndex.from_frame(d[["country", "count", "region_id"]])).values * d.part.values, d.index)
                unit, whole = [d.country, d["count"], d.unit], d.number
                known = size.fillna(0).groupby(unit).transform("sum")
                free = size.isna().groupby(unit).transform("any")
                size *= np.where(free, np.minimum(1, .9 * whole / known.clip(lower=1)), whole / known.clip(lower=1))
                x = pd.Series(d.part.values * np.exp([self._log(i, y)[0] for i, y in zip(d.region_id, d.year)]), d.index).where(size.isna(), 0)
                left = whole - size.fillna(0).groupby(unit).transform("sum")
                t.loc[k, "people"] = size.fillna(left * x / x.groupby(unit).transform("sum").clip(lower=1e-9))
            self._add(t[(t.most >= low) & (t.most <= high)])
        self._totals()

    def _add(self, d):
        g = d.groupby(["region_id", "country", "count"]).agg(year=("year", "first"), people=("people", "sum"), part=("part", "sum"), kind=("kind", lambda k: max(k, key=KINDS.index)), sharing=("sharing", "max")).reset_index()
        for i, k in g.groupby("region_id"):
            new = list(k.itertuples())
            full, partly = [x for x in new if x.part >= .9], [x for x in new if x.part < .9]
            partly.sort(key=lambda x: x.year)
            while partly:       # parts of a region in the tables of several old states
                a = [x for x in partly if x.year - partly[0].year <= JOIN]
                partly = partly[len(a):]
                n, p = sum(x.people for x in a), sum(x.part for x in a)
                if p >= .5:
                    full.append(SimpleNamespace(year=sum(x.year * x.part for x in a) / p, people=n, part=p, kind=max((x.kind for x in a), key=KINDS.index), sharing=max(x.sharing for x in a), count="; ".join(x.count for x in a)))
            for x in full:
                own = ROUGH.get((self.country[i], x.count), GRID if x.count.startswith("grid") else ERROR[x.kind])
                s = own ** 2 + (SHARED[min(x.sharing, 3)] ** 2 if x.sharing > 1 else 0) + (PARTLY * max(0, 1 - x.part)) ** 2
                self.anchors[i].append(Anchor(float(x.year), float(np.log(max(x.people / x.part, 1))), float(np.sqrt(s)), x.kind, x.count, int(x.sharing)))
            self.anchors[i] = self._best(self.anchors[i])

    @staticmethod
    def _best(a: list[Anchor]) -> list[Anchor]:
        """Of two numbers of nearly the same year only the surer one stays."""
        out = []
        for x in sorted(a, key=lambda x: (x.sd, x.year)):
            if x.kind == "map" or all(abs(x.year - z.year) > 3 or z.kind == "map" for z in out):
                out.append(x)
        return sorted(out, key=lambda x: x.year)

    def _around(self, i: str, y: float) -> tuple[Anchor, Anchor | None]:
        a = self.anchors[i]
        k = max(j for j, x in enumerate(a) if x.year <= y)
        return a[k], a[k + 1] if k + 1 < len(a) else None

    def _log(self, i: str, y: float) -> tuple[float, float]:
        a, b = self._around(i, y)
        if b is None:
            return a.log, a.sd ** 2 + _clock(y) - _clock(a.year)
        return _between(_steps().get(i, ()), a, b, y)

    def _totals(self):
        new = []
        for t in om.table("totals_after_1800").itertuples():
            ids = [i for i in _area(t.where) if i in self.anchors]
            if not ids:
                continue
            m, v = np.array([self._log(i, t.year) for i in ids]).T
            up, sd = np.log(t.people / np.exp(m).sum()), np.log(t.high / t.low) / 2 / om.Z80
            new += [(i, Anchor(t.year, x + up, float(np.sqrt(z + sd ** 2)), "total", t.how_we_got_the_number, len(ids))) for i, x, z in zip(ids, m, v)]
        for i, a in new:
            self.anchors[i] = sorted(self.anchors[i] + [a], key=lambda x: x.year)

    def at(self, y: int, ids=None) -> pd.DataFrame:
        """People of every region in a year, the standard error (log scale), the evidence and the year of the closest count."""
        out = []
        for i in self.ids if ids is None else ids:
            m, v = self._log(i, y)
            c = [a for a in self.anchors[i] if a.kind in KINDS]
            a = min(c, key=lambda x: (abs(x.year - y), x.sd)) if c else None
            out.append((i, np.exp(m), np.sqrt(v), f"{a.kind} within {NEAR} years" if a and abs(a.year - y) <= NEAR else "steady change", a.year if a else np.nan, a.count if a else "", a.regions if a else 0))
        return pd.DataFrame(out, columns=["region_id", "people", "sd", "evidence", "closest_count", "count", "regions_in_that_number"])
