"""The map after 1800: 1850, 1900, 1950, 2000, 2020, and every year between.

Before 1800 counts are rare, so the map divides the total of a country (openmap.py). After 1800 nearly every region was counted again and again, so the rule is simpler:
1. Every region starts with its number of 1800 and goes through every count after it.
2. A number for several regions together is divided by the steady growth of each of them between the finer counts around it.
3. Between two counts people grow steadily, and the great disasters of disasters.csv are steps.
4. Where a whole land has no table for a year, a published total (totals_after_1800.csv) says how many people lived there, and the counts around it say where.
HYDE has no step of its own in this rule. It still stands behind some numbers: behind those of 1800 that no count divides, and behind a few shares where a border of today cuts an old district."""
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
ROUGH = {("China", "grid of 2020"): .09, ("China", "China 1820"): .15, ("China", "China 1850"): .15, ("China", "China 1910"): .15, ("China", "China 1919"): .15}      # the grid beside China's census: 6 % off in the middle; the tables of 1910 and 1919: 15 % apart; 1820 has its provinces from the same paper as 1850
GRID = .05                                   # the grid beside 713 regions with a count: 2.4 and 3.2 % off in the middle, 85 to 87 % of them less than 10 %
SHARED = {2: .07, 3: .12}                    # more for a number that 2, or 3 and more, regions share: the least, see _divide
NEVER_ALONE = 1.4                            # after 1900 the part of a region without any number of its own is this much less sure than DRIFT says: neighbours grow apart for a whole century. Fitted by range_after_1800.py on regions whose true part is known
PARTLY = .15                                 # more for the part of a region that a count leaves out
DRIFT = .023, .032                           # before and after 1900: how far people stray from steady growth, times the root of the years. Fitted on hidden numbers by range_after_1800.py (.0185 and .029, every country the same) and taken a little wider
TOGETHER = .5                                # which part of the square of an error the regions of one land share: with this the range held 78 % of the hidden totals, and 80 % with the wider DRIFT
STEADY = "steady change"
JUMP = 2.                                    # a region that grows twice as much as its land between 1800 and its first number, or half as much, gets a warning
GROWTH, WOBBLE = .006, .03                   # usual growth a year between two counts, and how far it strays in the root of a year: this says how much of a loss is made good


class Anchor(NamedTuple):
    year: float
    log: float
    sd: float
    shared: float       # the part of the square of sd that all regions of the land share
    kind: str           # a word of KINDS, "map" for 1800, "total" for a published total
    count: str
    regions: int        # how many regions share the number
    split: float = 0.   # the error of the region's part of a shared number, where it is more than SHARED. It is not in sd, because it hangs together over the years and cancels out where all regions of the unit are added up
    unit: tuple = ()    # the shared number that this part comes from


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
def _steps() -> dict[str, list[tuple[int, int, int, float, float, float]]]:
    """For every region the great disasters after 1800: row in disasters.csv, start, end, loss in the books, low, high (log scale)."""
    D, out = om.table("disasters"), {}
    for d in D[D.start > 1800].itertuples():
        for p in d.where.split(";"):
            for i in om._where()[p]:
                out.setdefault(i, []).append((d.Index, d.start, d.end, *(-np.log(1 - x) for x in (d.share_lost, d.low, d.high))))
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


def _between(steps, a: Anchor, b: Anchor, y: float) -> tuple[float, float, float, dict]:
    """Between two anchors, in the year y: the number (log), its variance, the part of the variance that the whole land shares, and for every disaster the loss that the map uses (log).
    Growth is steady and the losses are steps. Where a loss does not fit the numbers at both ends, loss and growth give way, each by as much as it is uncertain."""
    n, w = b.year - a.year, (y - a.year) / (b.year - a.year)
    s, t, e = _clock(a.year), _clock(y), _clock(b.year)
    way = (t - s) * (e - t) / (e - s)
    m, v, c = a.log + w * (b.log - a.log), (1 - w) ** 2 * a.sd ** 2 + w ** 2 * b.sd ** 2 + way + ((1 - w) * a.split + w * b.split) ** 2, (1 - w) ** 2 * a.shared + w ** 2 * b.shared + TOGETHER * way
    hit = [(k, s, e, *(x * _part(s, e, a.year, b.year) for x in z)) for k, s, e, *z in steps if s <= b.year and e > a.year]
    if not hit:
        return m, v, c, {}
    row, s, e, loss, low, high = np.array(hit).T
    var = ((high - low) / 2 / om.Z80) ** 2
    V = n * WOBBLE ** 2 + var.sum()
    x = np.clip(loss - var / V * (b.log - a.log + loss.sum() - n * GROWTH), low, high)
    f = np.array([_part(p, q, a.year, y) / max(_part(p, q, a.year, b.year), 1e-9) for p, q in zip(s, e)])
    more = ((w - f) ** 2 * var * (1 - var / V)).sum()
    return m + w * x.sum() - (x * f).sum(), v + more, c + more, dict(zip(row.astype(int), x))


class After:
    """The map after 1800, for some lands of the map (countries of regions.csv) or for all. hide: counts that it must not know, as pairs (country, count). gap: no published total between these two years either.
    start: the numbers of 1800, if they are not those of estimates.csv. disasters: False leaves them out."""

    def __init__(self, lands=None, hide=(), gap=None, start=None, disasters=True):
        t, r = _tables(), om.table("regions").set_index("region_id")
        if lands is not None:
            lands = set(lands) | (set(CHINA) if set(lands) & set(CHINA) else set())      # one total holds all three
            t, r = t[t.country.isin(lands)], r[r.country.isin(lands)]
        if hide:
            hide = set(hide)
            t = t[[k not in hide for k in zip(t.country, t["count"])]]
        e, c = om.table("estimates") if start is None else start, om.table("countries")
        self.ids, self.country, self.steps, self.gap = list(r.index), r.country, _steps() if disasters else {}, gap
        e, c = e[e.year == 1800].set_index("region_id"), c[c.year == 1800].set_index("country")
        whole = (np.log(c.high / c.low) / 2 / om.Z80) ** 2
        self.anchors, self.units = {}, {}
        for i in self.ids:
            sd = float(np.log(e.high[i] / e.low[i]) / 2 / om.Z80)
            self.anchors[i] = [Anchor(1800, float(np.log(max(e.people[i], 1))), sd, float(min(whole[r.country[i]], sd ** 2)), "map", "", 1)]
        t = t.assign(most=t.groupby(["country", "count", "region_id"]).sharing.transform("max"), people=t.number, error=0.)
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
                guess = np.array([self._log(i, y)[:3] for i, y in zip(d.region_id, d.year)])
                x = pd.Series(d.part.values * np.exp(guess[:, 0]), d.index).where(size.isna(), 0)
                never = [y > 1900 and all(a.split or a.kind == "map" for a in self.anchors[i]) for i, y in zip(d.region_id, d.year)]
                t.loc[k, "error"] = self._divide(d.assign(x=x, v=np.maximum(guess[:, 1] - guess[:, 2], 0) * np.where(never, NEVER_ALONE ** 2, 1)))
                left = whole - size.fillna(0).groupby(unit).transform("sum")
                t.loc[k, "people"] = size.fillna(left * x / x.groupby(unit).transform("sum").clip(lower=1e-9))
            self._add(t[(t.most >= low) & (t.most <= high)])
        self._same_as_1800()
        self._totals()

    def _divide(self, d) -> pd.Series:
        """The square of the error of every region's part in a shared number (log scale): the part is as unsure as the numbers by which the whole is divided. d.x: what each part weighs, d.v: the square of the error of that weight.
        units: for every shared number its regions, the part of each and the square of the error of its weight."""
        out = pd.Series(0., d.index)
        for u, g in d[d.x > 0].groupby(["country", "count", "unit"]):
            if len(g) > 1:
                q = g.x / g.x.sum()
                all_ = (q ** 2 * g.v).sum()
                out[g.index] = (1 - q) ** 2 * g.v + all_ - q ** 2 * g.v
                self.units[u] = dict(zip(g.region_id, zip(q, g.v)))
        return out

    def _add(self, d):
        d = d.assign(key=list(zip(d.country, d["count"], d.unit)))
        for i, r in d.groupby("region_id"):
            full, partly = [], []
            for c, g in r.groupby("count"):
                x = SimpleNamespace(year=g.year.iloc[0], people=g.people.sum(), part=g.part.sum(), kind=max(g.kind, key=KINDS.index), sharing=int(g.sharing.max()), count=c, rows=g)
                (full if x.part >= .9 else partly).append(x)
            partly.sort(key=lambda x: x.year)
            while partly:       # parts of a region in the tables of several old states
                a = [x for x in partly if x.year - partly[0].year <= JOIN]
                partly = partly[len(a):]
                n, p = sum(x.people for x in a), sum(x.part for x in a)
                if p >= .5:
                    full.append(SimpleNamespace(year=sum(x.year * x.part for x in a) / p, people=n, part=p, kind=max((x.kind for x in a), key=KINDS.index), sharing=max(x.sharing for x in a), count="; ".join(x.count for x in a), rows=pd.concat([x.rows for x in a])))
            for x in full:
                own = ROUGH.get((self.country[i], x.count), GRID if x.count.startswith("grid") else ERROR[x.kind])
                s, least = own ** 2 + (PARTLY * max(0, 1 - x.part)) ** 2, SHARED[min(x.sharing, 3)] ** 2 if x.sharing > 1 else 0
                e = (x.rows.people / max(x.people, 1)) ** 2 * x.rows.error
                more = float(e.sum()) > least
                self.anchors[i].append(Anchor(float(x.year), float(np.log(max(x.people / x.part, 1))), float(np.sqrt(s if more else s + least)), TOGETHER * own ** 2, x.kind, x.count, x.sharing, *((float(np.sqrt(e.sum())), x.rows.key[e.idxmax()]) if more else ())))
            self.anchors[i] = self._best(self.anchors[i])

    def _same_as_1800(self):
        """Where the first number after 1800 is divided like the map of 1800, both have the same error in the part of each region. So it goes into split in 1800 too, and does not shrink between the two."""
        own = {i: a[0].sd ** 2 - a[0].shared for i, a in self.anchors.items()}
        for i, a in self.anchors.items():
            if len(a) > 1 and a[1].split:
                unit = self.units[a[1].unit]
                all_ = min(own[i], sum(q ** 2 * own[j] for j, (q, _) in unit.items()))       # the error that all regions of the unit have together
                a[0] = a[0]._replace(sd=float(np.sqrt(a[0].shared + all_)), split=float(np.sqrt(own[i] - all_)), unit=a[1].unit)

    @staticmethod
    def _best(a: list[Anchor]) -> list[Anchor]:
        """Of two numbers of nearly the same year only the surer one stays."""
        out = []
        for x in sorted(a, key=lambda x: (np.hypot(x.sd, x.split), x.year)):
            if x.kind == "map" or all(abs(x.year - z.year) > 3 or z.kind == "map" for z in out):
                out.append(x)
        return sorted(out, key=lambda x: x.year)

    def _around(self, i: str, y: float) -> tuple[Anchor, Anchor | None]:
        a = self.anchors[i]
        k = max(j for j, x in enumerate(a) if x.year <= y)
        return a[k], a[k + 1] if k + 1 < len(a) else None

    def _log(self, i: str, y: float) -> tuple[float, float, float, dict]:
        a, b = self._around(i, y)
        if b is None:
            t = _clock(y) - _clock(a.year)
            return a.log, a.sd ** 2 + a.split ** 2 + t, a.shared + TOGETHER * t, {}
        return _between(self.steps.get(i, ()), a, b, y)

    def _split(self, i: str, y: float) -> tuple[float, tuple]:
        """The error in the year y that comes from dividing a shared number, and which number that was."""
        a, b = self._around(i, y)
        if b is None:
            return a.split, a.unit
        w = (y - a.year) / (b.year - a.year)
        return (1 - w) * a.split + w * b.split, b.unit if b.split and (w > .5 or not a.split) else a.unit

    def _totals(self):
        new = []
        for t in om.table("totals_after_1800").itertuples():
            ids = [i for i in _area(t.where) if i in self.anchors]
            if not ids or self.gap and self.gap[0] <= t.year <= self.gap[1]:
                continue
            known = [i for i in ids if any(x.kind in KINDS and abs(x.year - t.year) <= 3 for x in self.anchors[i])]     # they keep their number (Taiwan), the others share what is left
            ids = [i for i in ids if i not in known]
            own = sum(np.exp(self._log(i, t.year)[0]) for i in known)
            m, v, c = np.array([self._log(i, t.year)[:3] for i in ids]).T
            up, sd = np.log((t.people - own) / np.exp(m).sum()), np.log(t.high / t.low) / 2 / om.Z80
            for i, x, z in zip(ids, m, v - c):
                e, unit = self._split(i, t.year)
                new.append((i, Anchor(t.year, x + up, float(np.sqrt(max(z - e ** 2, 0) + sd ** 2)), sd ** 2, "total", t.how_we_got_the_number, len(ids), e, unit)))
        for i, a in new:
            self.anchors[i] = sorted(self.anchors[i] + [a], key=lambda x: x.year)

    def closest(self, i: str, y: float) -> Anchor | None:
        """The closest number of a region after 1800 that is a count, or out of a data set, or an estimate for this region."""
        return min((x for x in self.anchors[i] if x.kind in KINDS), key=lambda x: (abs(x.year - y), x.sd), default=None)

    def at(self, y: int, ids=None) -> pd.DataFrame:
        """People of every region in a year, the standard error (log scale), the part of its square that the land shares, the evidence and the closest number. split: the part of the error that comes from dividing a shared number, unit: that number, mates: the regions in it (units), most: the people of all of them, at the upper end of their range."""
        out = []
        for i in self.ids if ids is None else ids:
            m, v, c, _ = self._log(i, y)
            a, (e, u) = self.closest(i, y), self._split(i, y)
            mates = self.units.get(u)
            most = np.exp(om.Z80 * np.sqrt(max(v - e ** 2, 0))) * sum(np.exp(self._log(j, y)[0]) for j in mates) if e else np.inf
            out.append((i, self.country[i], np.exp(m), np.sqrt(v), c, f"{a.kind} within {NEAR} years" if a and abs(a.year - y) <= NEAR else STEADY, a.year if a else np.nan, a.count if a else "", a.regions if a else 0, e, u, mates, most))
        return pd.DataFrame(out, columns=["region_id", "country", "people", "sd", "shared", "evidence", "closest_count", "count", "regions_in_that_number", "split", "unit", "mates", "most"])


def whole(d: pd.DataFrame) -> tuple[float, float]:
    """People of several regions of one land together (rows of After.at), and the standard error of the sum (log scale)."""
    n = d.people.sum()
    p = (d.people / n).values
    var = (p @ np.sqrt(d.shared.values)) ** 2 + p ** 2 @ np.maximum(d.sd.values ** 2 - d.shared.values - d.split.values ** 2, 0)
    for _, g in d.assign(p=p)[d.split.values > 0].groupby("unit"):       # what one region of a shared number has too much, the others have too little: all of them together have no such error
        unit = g.mates.iloc[0]
        q, v = np.array([unit[i] for i in g.region_id]).T
        here, all_ = (q ** 2 * v).sum(), sum(a ** 2 * b for a, b in unit.values())
        together = (1 - q.sum()) ** 2 * here / q.sum() ** 2 + all_ - here
        alone = (1 - q) ** 2 * v + all_ - q ** 2 * v
        var += g.p.sum() ** 2 * max(together, 0) * (g.p ** 2 @ g.split ** 2) / (g.p ** 2 @ alone)
    return float(n), float(np.sqrt(var))


def span(d: pd.DataFrame) -> tuple[float, float, float]:
    """People of several regions of one land together, and the two ends of the range. A part of a shared number cannot be larger than the whole."""
    n, sd = whole(d)
    f = np.exp(om.Z80 * sd)
    high = n * f
    for _, g in d[d.split.values > 0].groupby("unit"):
        if len(g) < len(g.mates.iloc[0]):
            high -= max(0, g.people.sum() * f - g.most.max())
    return n, n / f, float(high)


@lru_cache
def counted_alone() -> frozenset:
    """Regions with at least one number after 1800 that is for them alone, or for most of them."""
    t = _tables()
    return frozenset(t.region_id[(t.sharing == 1) & (t.part >= .5)])


@lru_cache
def _of(lands) -> After:
    return After(lands)


def of(land: str) -> After:
    """The map after 1800 of one land. The three parts of China hang together, because one total holds all of them."""
    return _of(CHINA if land in CHINA else (land,))


@lru_cache
def _grown(land: str, year: float) -> float:
    """How many times as many people a land has in a year as in 1800."""
    m = of(land)
    ids = [x for x in m.ids if m.country[x] == land]
    return float(sum(np.exp(m._log(x, year)[0]) for x in ids) / sum(np.exp(m.anchors[x][0].log) for x in ids))


def jump(i: str, land: str) -> tuple[float, int] | None:
    """Where a region leaves the map of 1800 with a jump: how many times as many people its first number after 1800 has, beside the growth of its whole land in the same time; and the year of that number. None where the two fit."""
    m = of(land)
    a = next((x for x in m.anchors[i] if x.kind in KINDS), None)
    if a is None:
        return None
    f = float(np.exp(a.log - m.anchors[i][0].log) / _grown(land, a.year))
    return (f, int(a.year)) if f >= JUMP or f <= 1 / JUMP else None


@lru_cache
def _start(land: str, hide: tuple[int, ...]) -> pd.DataFrame:
    """The numbers of 1800 of one land, worked out without the counts of some years. Counts soon after 1800 also divide the map of 1800, so a hidden count has to go there too."""
    return om.at_1800(om.Country(land, hide))


def without(land: str, count: str, disasters: bool = True) -> tuple[pd.DataFrame, pd.DataFrame, list[int], After]:
    """The map of a land that does not know a count, nor any other number of the land or published total within NEAR years of it. Back come the rows of the hidden count, of all that is hidden, the old counts that the map of 1800 does not know either, and the map.
    The map of 1800 is worked out again without the hidden counts after FIRST. Counts up to 1805 stay, and so does the total of the land in 1800: they are the map of 1800."""
    t = _tables()
    k = t[(t.country == land) & (t["count"] == count)]
    if k.empty:
        raise LookupError(f"No count called {count!r} in {land}.")
    y = float(k.year.iloc[0])
    near = t[(t.country == land) & ((t.year - y).abs() <= NEAR)]
    hide, gap = set(zip(near.country, near["count"])), (y - NEAR, y + NEAR)
    lands = CHINA if land in CHINA else (land,)
    C = om.table("counts")
    again = tuple(sorted(int(x) for x in C[(C.country == land) & (C.year >= FIRST) & ((C.year - y).abs() <= NEAR)].year.unique()))
    start = om.table("estimates")
    if again:
        start = pd.concat([start[(start.year == 1800) & (start.country != land)], _start(land, again)])
    return k, near, list(again), After(lands, hide, gap, start, disasters)


def hidden(land: str, count: str) -> dict:
    """Hide a count (see without), work it out from the rest, and compare. Ours, ours without the great disasters, the closest number that is left, and HYDE.
    percent of the people in the wrong unit, how far the total is off, and how many units lie in their range."""
    (k, near, again, ours), plain = without(land, count), without(land, count, disasters=False)[3]
    y = float(k.year.iloc[0])
    d = ours.at(y, list(k.region_id))
    left = [ours.anchors[i] for i in k.region_id]
    far = np.array([min(abs(x.year - y) for x in a if x.kind != "total") for a in left])
    copied = np.array([np.exp(min((x for x in a if x.kind != "total"), key=lambda x: abs(x.year - y)).log) for a in left])
    u, part = k.unit.values, k.part.values
    add = lambda v: pd.Series(np.asarray(v) * part).groupby(u).sum()
    n = k.groupby("unit").number.first()
    e = dict(our_rule=add(d.people), without_disasters=add(plain.at(y, list(k.region_id)).people), closest_number_copied=add(copied), HYDE=add(om._hyde_later(k.region_id, y)))
    wrong = {c: round(float(50 * np.abs(n / n.sum() - v / v.sum()).sum()), 1) for c, v in e.items()}
    off = {c: round(float(100 * (v.sum() / n.sum() - 1)), 1) for c, v in e.items()}
    sd = pd.Series({a: whole(g.assign(people=g.people * part[g.index]))[1] for a, g in d.groupby(u)})
    held = np.abs(np.log(n / e["our_rule"])) < om.Z80 * np.sqrt(sd ** 2 + ERROR[k.kind.iloc[0]] ** 2)
    by = pd.DataFrame(dict(unit=n.index, counted=n.round().values, our_rule=e["our_rule"].round().values, HYDE=e["HYDE"].round().values, in_the_range=held.values))
    return dict(country=land, hidden=count, year=int(y), kind=k.kind.iloc[0], units=len(n), also_hidden=sorted({c for c in near["count"]} - {count}), map_of_1800_without=again, years_to_closest_number=int(round(np.average(far, weights=d.people))), wrong=wrong if len(n) > 1 else None, total_off=off, ranges_held=int(held.sum()), by_unit=by)
