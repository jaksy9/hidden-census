"""The open map: people by region of Europe and East Asia, 1000 to 2020, worked out only from numbers that may be passed on, or that the owner of this repository decided to use (DATA_LICENCES.md).

Everything is read from the tables in open_map/. Two ways to use it:

    from hidden_census import openmap
    openmap.people("Florence", 1600)        # number, range, the counts behind it, their sources
    openmap.people(lat=48.2, lon=16.4, year=1527)
    openmap.area(["Tuscany"], 1600)         # a larger region, a country, or several places together, with a range of its own
    openmap.over_time("Tuscany")            # the same for all years of the map
    openmap.regions("Italy"), openmap.country("Italy", 1600), openmap.counts("Florence")
    openmap.compare_with_hyde("France", 1600)
    openmap.hide("Italy", 1595)             # take a count away, work it out from the others, score it
    openmap.disasters("Tuscany")            # the great disasters that the map knows
    openmap.rebuild()                       # work out every number again from the counts

The rule for the years up to 1800 stands in this file, that for the years after 1800 in after_1800.py, because the counts are so different: a handful before, and one for nearly every region and generation after.

or the same on the command line: python -m hidden_census people Florence 1600 [--json]
"""
from __future__ import annotations

import difflib
import json
import unicodedata
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

DATA = next((d for d in (Path(__file__).resolve().parent.parent / "open_map", Path(__file__).resolve().parent / "open_map") if (d / "estimates.csv").exists()), Path("open_map"))   # in the repository, or inside the installed package
CENTURIES = [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800]
YEARS = CENTURIES + [1850, 1900, 1950, 2000, 2020]      # the years of the map. Every year in between can be asked too
HYDE_YEARS = [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1720, 1750, 1780, 1800]


@lru_cache
def table(name: str) -> pd.DataFrame:
    """One of the tables in open_map/ (without .csv)."""
    f = DATA / f"{name}.csv"
    return pd.read_csv(f if f.exists() else f"{f}.gz", keep_default_na=False, na_values=[""], dtype={"count": str})


# ------------------------------------------------------------------ find a region

def _key(s: str) -> str:
    s = unicodedata.normalize("NFD", str(s).replace("ł", "l").replace("ø", "o").replace("đ", "d").replace("ß", "ss"))
    return "".join(c for c in s.lower() if c.isalnum() and ord(c) < 128)


def find(place: str) -> pd.DataFrame:
    """Regions for a name: a region id, a region, or a town of today. Empty when nothing fits. attrs['town']: the town that was found."""
    r, k, town = table("regions"), _key(place), None
    hit = r[r.region_id == place]
    if hit.empty:   # Hangzhou means Hangzhou Fu
        hit = r[r.region.map(_key).isin([k, k + "fu", k + "zhou", k + "ting"])]
    if hit.empty:
        hit = r[r.other_names.fillna("").map(lambda s: k in {_key(x) for x in s.split(";")})]
    if hit.empty:
        t = table("towns")
        t = t[t.town.map(_key) == k]
        if t.empty:
            t = table("towns")
            t = t[t.other_names.fillna("").map(lambda s: k in {_key(x) for x in s.split(";")})]
        if len(t):   # several towns with one name: the largest
            t = t.sort_values("people_today").iloc[-1]
            hit, town = r[r.region_id == t.region_id], t.town
    if hit.empty and len(k) > 3:
        hit = r[r.region.map(_key).str.contains(k, regex=False)]
    hit = hit.copy()
    hit.attrs["town"] = town
    return hit


EAST_ASIA = ["China", "Japan", "Korea", "Manchuria and Inner Mongolia", "Mongolia", "Xinjiang, Tibet and Qinghai"]
GROUPS = {"eastasia": EAST_ASIA, "greatbritain": ["England and Wales", "Scotland"], "britain": ["England and Wales", "Scotland"], "britishisles": ["England and Wales", "Scotland", "Ireland"], "lowcountries": ["Belgium and Luxembourg", "Netherlands"],
          "iberia": ["Spain", "Portugal"], "iberianpeninsula": ["Spain", "Portugal"], "scandinavia": ["Denmark", "Norway", "Sweden"]}
PARTLY = {"Turkey": "Only the north-west of today's Turkey is on the map: Istanbul, Thrace, Bursa and the land south of the Sea of Marmara.", "Russia": "Only European Russia with the Urals is on the map.", "Spain": "Spain is without the Canary Islands.",
          "Portugal": "Portugal is without Madeira and the Azores.", "Ireland": "Ireland is the whole island.", "China": "China is without Manchuria, Inner Mongolia, Xinjiang, Tibet and Qinghai, which are groups of their own on the map."}


def resolve(place: str) -> pd.DataFrame:
    """All regions that a name stands for: a country or state, a larger region such as Tuscany or Sichuan, a region, a town, 'latitude, longitude', Europe, or a group such as Scandinavia."""
    r, k = table("regions"), _key(place)
    if k == "europe":
        return r[~r.country.isin(EAST_ASIA)]
    if k in GROUPS:
        return r[r.country.isin(GROUPS[k])]
    n = str(place).split(",")
    if len(n) == 2:
        try:
            return r[r.region_id == _one(None, float(n[0]), float(n[1])).region_id]
        except ValueError:
            pass
    if place in set(r.region_id):
        return r[r.region_id == place]
    for c in ("country", "state_today", "larger_region", "province_1820"):
        hit = r[r[c].fillna("").map(_key) == k] if k else r[:0]
        if len(hit):
            return hit
    return r[r.region_id == _one(place, None, None).region_id]


def region_at(lat: float, lon: float) -> str | None:
    """Region id for a place on the map, or None. China is left out, because its old borders may not be passed on."""
    c = table("cells")
    row, col = int((90 - lat) * 12), int((lon + 180) * 12)
    c = c[(c.row == row) & (c.first_col <= col) & (c.last_col >= col)]
    return None if c.empty else c.region_id.iloc[0]


def _one(place, lat, lon) -> pd.Series:
    if place is None:
        rid = region_at(lat, lon)
        if rid is None:
            raise LookupError("No region at this place. The map covers Europe, Japan and Korea by coordinates; for China use a name such as 'Hangzhou Fu'.")
        return table("regions").set_index("region_id", drop=False).loc[rid]
    hit = find(place)
    if len(hit) == 1:
        return hit.iloc[0]
    if hit.empty:
        names = {_key(n): n for n in list(table("regions").region) + list(table("towns").town)}
        near = [names[k] for k in difflib.get_close_matches(_key(place), names, 5, .75)]
        raise LookupError(f"No region called {place!r}." + (f" Do you mean {', '.join(near)}?" if near else ""))
    raise LookupError(f"{place!r} fits several regions. Give one region_id, or several places together: " + ", ".join(f"{a} ({b}, {p if isinstance(p, str) else c})" for a, b, c, p in hit[["region_id", "region", "country", "province_1820"]].values[:12]))


# ------------------------------------------------------------------ questions

def _covered(year: int) -> None:
    if not YEARS[0] <= year <= YEARS[-1]:
        raise ValueError(f"The map covers the years {YEARS[0]} to {YEARS[-1]}.")


def _centuries(year: int) -> tuple[int, int, float]:
    """The two centuries around a year, up to 1800."""
    assert 1000 <= year <= 1800, year
    a = min(year // 100 * 100, 1700)
    return a, a + 100, (year - a) / 100


def _at(d: pd.DataFrame, year: int) -> dict:
    """Between two centuries: a straight line on the log scale, with a range that holds both of them."""
    a, b, w = _centuries(year)
    d = d.set_index("year")
    if w in (0, 1):
        r = d.loc[b if w else a]
        return dict(people=int(r.people), low=int(r.low), high=int(r.high), hyde_people=int(r.hyde_people), interpolated=False)
    f = lambda c: int(round(np.exp((1 - w) * np.log(max(d[c][a], 1)) + w * np.log(max(d[c][b], 1))), -2))
    return dict(people=f("people"), low=int(min(d.low[a], d.low[b])), high=int(max(d.high[a], d.high[b])), hyde_people=f("hyde_people"), interpolated=True)


def counts(place: str | None = None, lat: float | None = None, lon: float | None = None, later: bool = True) -> pd.DataFrame:
    """The counts that cover a region: year, old unit, number, what was counted, source. kind says if it is a count, a number out of a data set, or an estimate. later: also those that were added for the years after 1800."""
    rid = _one(place, lat, lon).region_id
    p, c = table("places"), table("counts")
    if later:
        x = table("counts_after_1800")
        up = (x.raised_by - 1).abs() > .0005
        x = x.assign(number=x.number * x.raised_by, counted=x.counted + np.where(up, ", raised by " + x.raised_by.map("{:.3f}".format), ""))
        p, c = pd.concat([p, table("places_after_1800")]), pd.concat([c, x[c.columns]])
    p, s = p[p.region_id == rid].merge(c, on=["country", "count", "unit"]), table("sources").set_index("source_id")
    for k in ("source", "link", "licence"):     # a number can rest on two sources
        p[k] = [" and ".join(dict.fromkeys(s[k][i] for i in x.split(";"))) if k != "link" else s[k][x.split(";")[0]] for x in p.source_id]
    return p.sort_values("year", kind="stable")[["year", "unit", "part", "number", "counted", "kind", "source", "link", "licence"]].reset_index(drop=True)


def _whole(r, town=None) -> str:
    """The mistake to expect: taking the number of a region for that of its town."""
    return f"The number is for the whole region {r.region} ({r.land_km2:,.0f} km2 of inhabited land), town and country together" + (f". {town} was found as a town of today in this region; this is not the number of {town} itself." if town else ", not for a town of this name.")


def people(place: str | None = None, year: int = 1500, lat: float | None = None, lon: float | None = None) -> dict:
    """How many people lived in a region, how sure this is, and what it rests on."""
    r = _one(place, lat, lon)
    town = find(place).attrs.get("town") if place is not None else None
    _covered(year)
    if year > 1800:
        return _people_later(r, town, int(year))
    a, b, w = _centuries(year)
    e = table("estimates")
    e = e[e.region_id == r.region_id]
    out = dict(region_id=r.region_id, region=r.region, country=r.country, year=int(year), **_at(e, year))
    out["evidence"] = e.set_index("year").loc[b if w == 1 else a].evidence
    if out["interpolated"]:   # the share of the region comes from the rule for this very year
        t, s = country(r.country, year), _country(r.country).at(year).set_index("region_id").loc[r.region_id]
        n, x = t["people"] * s.share, np.exp(np.hypot(s.width, np.log(t["high"] / t["low"]) / 2))
        out.update({k: _three(v) for k, v in dict(people=n, low=n / x, high=n * x).items()}, evidence=s.evidence)
    c = counts(r.region_id, later=False)
    c = c[c.unit != "rest"]
    if len(c):
        own = c[(c.part.isna()) | (c.part >= .5)]
        own = own if len(own) else c
        out["closest_count"] = int(own.year.iloc[(own.year - year).abs().argmin()])
        out["years_to_closest_count"] = int(abs(out["closest_count"] - year))
        q = own[own.year == out["closest_count"]].iloc[0]
        t = table("places")
        t = t[(t.country == r.country) & (t.unit == q.unit) & t["count"].isin(table("counts")[(table("counts").year == q.year) & (table("counts").country == r.country)]["count"])]
        out["regions_in_that_unit"] = int(t.region_id.nunique())
        out["counts"] = [dict(year=int(x.year), unit=x.unit, number=float(x.number), counted=x.counted, kind=x.kind, source=x.source, link=x.link if isinstance(x.link, str) else None) for x in c.itertuples()]
    else:
        out["counts"] = []
    held = _range()["held_percent"].get(r.country)
    notes = [_whole(r, town), "The range is meant to hold the true number in 8 of 10 cases. " + (f"On hidden counts of this country it held {held} %." if held else "It was not tested in this country.")]
    if out["interpolated"]:
        d = _country(r.country).struck(year, [r.region_id])
        out["disasters"] = _said(d, r.region_id)
        notes.append(_between(r.country, a, b, d))
    if out.get("regions_in_that_unit", 1) > 1:
        notes.append(f"The closest count covers {out['regions_in_that_unit']} regions together. How its people divide among them rests on other counts, HYDE and the land.")
    if out["evidence"] in ("before the first count", "no old count"):
        notes.append("There is no count of this region from this time or before. The number carries a later pattern back: treat it as a rough guess.")
    if unsettled(r.to_frame().T, year):
        notes.append(UNSETTLED)
    out["notes"] = notes
    return out


# ------------------------------------------------------------------ the same questions after 1800

def _later():
    from . import after_1800
    return after_1800


HYDE_LATER = [1800, 1850, 1900, 1950, 2000, 2020]
INCOMPLETE = "The list of great disasters after 1800 lacks the Russian civil war and the famine of 1921, the war of 1937 to 1945 in China, Japan's losses in 1945, and all flights and expulsions, such as those after 1945."


def _hyde_later(ids, year: float) -> np.ndarray:
    """HYDE's people of some regions after 1800. Between two of its years steady growth."""
    year = min(year, HYDE_LATER[-1])
    h = table("hyde").set_index("region_id").reindex(ids)
    a, b = max(y for y in HYDE_LATER if y <= year), min(y for y in HYDE_LATER if y >= year)
    w = (year - a) / (b - a) if b > a else 0
    f = lambda y: np.log(np.maximum(h[str(y)].fillna(0).values.astype(float), 1e-9))
    return np.exp((1 - w) * f(a) + w * f(b))


@lru_cache
def _held_later() -> dict[str, tuple[int, int]]:
    """How many hidden units of every land lay in their range after 1800, and how many were hidden."""
    t = table("tests_after_1800") if (DATA / "tests_after_1800.csv").exists() else pd.DataFrame(columns=["country", "ranges_held", "units"])
    return {c: (int(g.ranges_held.sum()), int(g.units.sum())) for c, g in t.groupby("country")}


def _rests_on(a, year: int) -> str:
    """One sentence on the closest number after 1800."""
    what = {"count": "a count", "data set": "a data set (HANZE or GHS-POP), which is not a count of its own", "estimate": "an estimate, not a count"}[a.kind]
    return f"The closest number is of {a.year:.0f} and comes from {what}" + (f". It covers {a.regions} regions together, divided by their finer numbers of other years, where there are any." if a.regions > 1 else ".")


def _people_later(r, town, year: int) -> dict:
    A = _later()
    m, x = A.of(r.country), None
    x = m.at(year, [r.region_id]).iloc[0]
    _, _, _, lost = m._log(r.region_id, year)
    a, b = m._around(r.region_id, year)
    f = np.exp(Z80 * x.sd)
    out = dict(region_id=r.region_id, region=r.region, country=r.country, year=year, people=_three(x.people), low=_three(x.people / f), high=_three(x.people * f), hyde_people=_three(_hyde_later([r.region_id], year)[0]), interpolated=year not in YEARS, evidence=x.evidence)
    n = m.closest(r.region_id, year)
    if n:
        out.update(closest_count=int(round(n.year)), closest_kind=n.kind, years_to_closest_count=int(round(abs(n.year - year))), regions_in_that_unit=n.regions)
    c = counts(r.region_id)
    c = c[(c.unit != "rest") & (c.year > 1800)]
    out["counts"] = [dict(year=int(q.year), unit=q.unit, number=float(q.number), counted=q.counted, kind=q.kind, source=q.source, link=q.link if isinstance(q.link, str) else None) for q in c.itertuples()]
    held, tried = _held_later().get(r.country, (0, 0))
    notes = [_whole(r, town), "The range is meant to hold the true number in 8 of 10 cases. " + (f"On hidden numbers of this country after 1800 it held {100 * held / tried:.0f} %." if tried else "It was not tested in this country after 1800.")]
    if n:
        notes.append(_rests_on(n, year))
        if x.split and r.region_id not in A.counted_alone():
            notes.append("No number after 1800 is for this region alone. Its part of the number for several regions is that of the map of 1800, carried along. Nobody counted that part, so it can be far off, and the range is wide.")
    if x.evidence == A.STEADY:
        ends = [f"{q.year:.0f}" for q in (a, b) if q is not None]
        notes.append(f"No number of this region lies within {A.NEAR} years. Between {' and '.join(ends)} its people change steadily" + ("." if not lost else ", and the listed great disasters are steps."))
        if "total" in (a.kind, b.kind if b else ""):
            notes.append("The total of the whole land is known from a published number (totals_after_1800.csv), where its people lived is not.")
    if lost:
        d = table("disasters").loc[sorted(lost)]
        out["disasters"] = [q | dict(percent_lost_on_the_map=round(100 * (1 - float(np.exp(-lost[i]))))) for i, q in zip(d.sort_values("start").index, _said(d))]
        notes.append("How many died in the great disasters is a rough number from books, made to fit the counts before and after. It is not a finding of the map.")
    else:
        out["disasters"] = []
    j = A.jump(r.region_id, r.country)
    if j and year <= j[1]:
        notes.append(f"Careful between 1800 and {j[1]}: this region {'grows' if j[0] > 1 else 'falls behind'} {j[0] if j[0] > 1 else 1 / j[0]:.1f} times as {'fast as' if j[0] > 1 else 'far against'} its whole land. That can be true growth, or the number of 1800 and the first count after it do not fit together. Do not call it a finding.")
    out["notes"] = notes
    return out


def _area_later(found: dict, r: pd.DataFrame, places: list, year: int) -> dict:
    A = _later()
    each, lost, out = [], set(), dict(places=places, year=year, people=0., low=0., high=0., hyde_people=0., regions=len(r))
    share = lambda d, k: round(float(100 * d.people[k].sum() / d.people.sum()))
    for name, g in r.groupby("country"):
        m = A.of(name)
        d = m.at(year, list(g.region_id))
        n, sd = A.whole(d)
        f, near = np.exp(Z80 * sd), d.dropna(subset=["closest_count"])
        for i in d.region_id:
            lost |= set(m._log(i, year)[3])
        each.append(dict(country=name, all_of_it=len(d) == int((table("regions").country == name).sum()), regions=len(d), people=n, low=n / f, high=n * f, hyde_people=_hyde_later(d.region_id, year).sum(), evidence=d.groupby("evidence").people.sum().idxmax(),
                         closest_count=int(round(near.groupby("closest_count").people.sum().idxmax())) if len(near) else None, percent_with_a_close_count=share(d, d.evidence.str.startswith("count")), percent_with_a_close_number=share(d, d.evidence != A.STEADY)))
    x = pd.DataFrame(each)
    for k in ("people", "low", "high", "hyde_people"):
        out[k] = _three(x[k].sum())
        x[k] = x[k].map(_three)
    for k in ("percent_with_a_close_count", "percent_with_a_close_number"):
        out[k] = round(float(np.average(x[k], weights=x.people)))
    out["parts"] = x.to_dict("records")
    towns = [f"{p} ({d.region.iloc[0]})" for p, d in found.items() if len(d) == 1 and _key(p) != _key(d.region.iloc[0]) and p != d.region_id.iloc[0]]
    notes = ["The range is meant to hold the true number in 8 of 10 cases." + (" It is that of the sum. Do not add up the ranges of single regions, that gives a range far too wide." if len(r) > 1 else "")]
    if towns:
        notes.append("Taken as whole regions, town and country together: " + ", ".join(towns) + ".")
    c, n = out["percent_with_a_close_count"], out["percent_with_a_close_number"]
    notes.append(f"{c} % of these people live in regions with a count within {A.NEAR} years" + (f", {n - c} % in regions with only a number out of a data set or an estimate" if n > c else "") + (f", and {100 - n} % where people change steadily between two numbers of other times." if n < 100 else "."))
    out["disasters"] = _said(table("disasters").loc[sorted(lost)])
    if lost:
        notes.append("How many died in the great disasters is a rough number from books, made to fit the counts before and after. It is not a finding of the map.")
    if year not in YEARS:
        notes.append(INCOMPLETE)
    first = {i: A.jump(i, land) for i, land in zip(r.region_id, r.country)}
    jumps = sorted((-abs(np.log(first[q.region_id][0])), q.region) for q in r.itertuples() if first[q.region_id] and year <= first[q.region_id][1])
    if jumps:
        notes.append("Careful with the years after 1800 here, the number of 1800 and the first count after it may not fit together: " + ", ".join(n for _, n in jumps[:12]) + (f" and {len(jumps) - 12} more" if len(jumps) > 12 else "") + ".")
    notes += [v for k, v in PARTLY.items() if k in {str(p) for p in places}]
    notes.append("Places are cut along today's borders" + (", China along those of 1820." if "China" in set(r.country) else "."))
    out["notes"] = notes
    return out


UNSETTLED = "No old book settles the number of this prefecture in 1393, so the range is wider."
UNCERTAIN = "1393 uncertain: no old book settles the number of this prefecture in 1393, so its range is wider."


def unsettled(r: pd.DataFrame, year: int, one_by_one: bool = False) -> list[str]:
    """Which of these regions have a wider range in this year, because no old book settles their number of 1393 (only China). For the sum of a whole country it does not matter; one_by_one is for a list with a number for every region."""
    out = []
    for n, g in r.groupby("country"):
        c = _country(n)
        if one_by_one or len(g) < len(c.ids):
            out += [x.region_id for x in g.itertuples() if c._doubted(year)[c.ids.index(x.region_id)] > .1]
    return out


def _said(d: pd.DataFrame, here: str | None = None) -> list[dict]:
    """Great disasters for an answer. For a single region also the loss that the map uses there. A long list, as for all of Europe, comes without places and sources."""
    if len(d) > 12:
        return [dict(disaster=n, years=f"{g.start.min()}-{g.end.max()}", percent_lost_where_it_struck=f"{100 * g.share_lost.min():.0f} to {100 * g.share_lost.max():.0f}") for n, g in d.groupby("disaster", sort=False)]
    return [dict(disaster=x.disaster, years=f"{x.start}-{x.end}" if x.end > x.start else str(x.start), percent_lost=round(100 * x.share_lost), low=round(100 * x.low), high=round(100 * x.high), where=x[3], source=x.source, link=x.link if isinstance(x.link, str) else None) | (dict(percent_lost_on_the_map=round(100 * float(_losses()["loss"].attrs["part"].loc[here, i]))) if here else {}) for i, x in zip(d.sort_values("start").index, d.sort_values("start").itertuples(index=False))]


def _between(who: str, a: int, b: int, d: pd.DataFrame, asia: bool | None = None) -> str:
    """What a number between two centuries rests on."""
    if (who in EAST_ASIA if asia is None else asia):
        return f"Between {a} and {b} the total is a straight line. Before 1800 the list of great disasters holds only Europe, so wars, plagues and famines of East Asia in between are missing."
    if d.empty:
        return f"Between {a} and {b} the number follows steady growth. No great disaster is listed here for this time, which does not mean that there was none."
    return f"Between {a} and {b} the number follows steady growth and the listed great disasters. How many died in them is a rough number from books, made to fit the people at the two ends of the century. Smaller plagues, wars and bad years are missing."


def country(name: str, year: int) -> dict:
    """People of a whole country (in the map's groups of countries) in a year."""
    t = table("countries")
    c = [x for x in t.country.unique() if _key(name) == _key(x)] or [x for x in t.country.unique() if _key(name) and _key(name) in _key(x)]
    if len(c) != 1:
        raise LookupError(f"Give one of: {', '.join(t.country.unique())}")
    _covered(year)
    if year > 1800:
        A = _later()
        n, sd = A.whole(A.of(c[0]).at(year, list(table("regions").query("country == @c[0]").region_id)))
        return dict(country=c[0], year=int(year), people=_three(n), low=_three(n / np.exp(Z80 * sd)), high=_three(n * np.exp(Z80 * sd)), hyde_people=_three(_hyde_later(table("regions").query("country == @c[0]").region_id, year).sum()), interpolated=year not in YEARS)
    t = t[t.country == c[0]]
    out = dict(country=c[0], year=int(year), **_at(t, year))
    if year % 100:
        a, b, _ = _centuries(year)
        n = _country(c[0]).total(year, *(next(t[t.year == y].itertuples()) for y in (a, b)))
        if n:
            out.update(people=int(round(n[0], -2)), low=int(round(n[0] / np.exp(n[1]), -2)), high=int(round(n[0] * np.exp(n[1]), -2)))
    return out


def area(places, year: int) -> dict:
    """People of one or several places together: countries, states, larger regions such as Tuscany, regions, towns. The range is that of the sum."""
    places = [places] if isinstance(places, str) else list(places)
    _covered(year)
    found = {p: resolve(p) for p in places}
    r = pd.concat(found.values()).drop_duplicates("region_id")
    if year > 1800:
        return _area_later(found, r, places, int(year))
    each, out = [], dict(places=places, year=int(year), people=0., low=0., high=0., hyde_people=0., regions=len(r))
    for name, d in r.groupby("country"):
        c, t = _country(name), country(name, year)
        s, w, ev, near = c.together(year, list(d.region_id))
        n, x = t["people"] * s, np.exp(np.hypot(w, np.log(t["high"] / t["low"]) / 2))
        lo, hi = (t["low"], t["high"]) if len(d) == len(c.ids) else (n / x, n * x)
        h = _hyde_share(name, year, d.region_id) * t["hyde_people"]
        one = c.at(year).set_index("region_id").loc[d.region_id]
        each.append(dict(country=name, all_of_it=len(d) == len(c.ids), regions=len(d), people=n, low=lo, high=hi, hyde_people=h, evidence=ev if len(d) < len(c.ids) else "total of the country, from historians' estimates", closest_count=None if np.isnan(near) else int(near),
                         percent_with_a_close_count=round(100 * float(one.share[one.evidence == "count within 60 years"].sum() / s))))
    x = pd.DataFrame(each)
    for k in ("people", "low", "high", "hyde_people"):   # parts in several countries: as if all misses went the same way, so rather too wide than too narrow
        out[k] = _three(x[k].sum())
        x[k] = x[k].map(_three)
    out["percent_with_a_close_count"] = out["percent_with_a_close_number"] = round(float(np.average(x.percent_with_a_close_count, weights=x.people if x.people.sum() else None)))   # a few prefectures of China have 0 people in some old centuries
    out["parts"] = x.to_dict("records")
    towns = [f"{p} ({d.region.iloc[0]})" for p, d in found.items() if len(d) == 1 and _key(p) != _key(d.region.iloc[0]) and p != d.region_id.iloc[0]]
    notes = ["The range is meant to hold the true number in 8 of 10 cases." + (" It is that of the sum. Do not add up the ranges of single regions, that gives a range far too wide." if len(r) > 1 else "")]
    if towns:
        notes.append("Taken as whole regions, town and country together: " + ", ".join(towns) + ".")
    if year % 100:
        a, b, _ = _centuries(year)
        d = pd.concat([_country(n).struck(year, list(g.region_id)) for n, g in r.groupby("country")]).drop_duplicates()
        out["disasters"] = _said(d)
        notes.append(_between(" and ".join(sorted(set(r.country))[:3]), a, b, d, bool(set(r.country) & set(EAST_ASIA))))
    if out["percent_with_a_close_count"] < 50:
        n = out["percent_with_a_close_count"]
        notes.append((f"Only {n} % of these people live" if n else "None of these people live") + " in regions with a count within 60 years. How they divide among the regions rests on counts of other times.")
    if unsettled(r, year):
        notes.append(UNSETTLED if len(r) == 1 else "For some or all of these prefectures no old book settles the number of 1393, so the range is wider.")
    notes += [v for k, v in PARTLY.items() if k in {str(p) for p in places}]
    notes.append("Places are cut along today's borders" + (", China along those of 1820." if "China" in set(r.country) else "."))
    out["notes"] = notes
    return out


def _hyde_share(name: str, year: int, ids) -> float:
    """HYDE's share of some regions in their country."""
    a, b, w = _centuries(year)
    e = table("estimates")
    e = e[e.country == name]
    s = lambda y: float(e[(e.year == y) & e.region_id.isin(set(ids))].hyde_people.sum() / max(e[e.year == y].hyde_people.sum(), 1))
    return (1 - w) * s(a) + w * s(b)


def over_time(places, years=YEARS) -> pd.DataFrame:
    """One or several places together, in every year of the map or in the years you give, with ranges. percent_with_a_close_count: people in regions with a count within 60 years (up to 1800) or 15 years (after 1800); percent_with_a_close_number: with a count, or a number out of a data set, or an estimate.
    attrs['counts']: the years with a count, attrs['other']: those with a number out of a data set or an estimate; attrs['unsettled']: the years with a wider range because no old book settles the number of 1393."""
    places = [places] if isinstance(places, str) else list(places)
    x = [area(places, int(y)) for y in years]
    d = pd.DataFrame([{k: a[k] for k in ("year", "people", "low", "high", "hyde_people", "percent_with_a_close_count", "percent_with_a_close_number")} for a in x])
    ids = set(pd.concat([resolve(p) for p in places]).region_id)
    c = []
    for p, n in (("places", "counts"), ("places_after_1800", "counts_after_1800")):
        q = table(p)
        c.append(q[q.region_id.isin(ids) & (q.unit != "rest")].merge(table(n)[["country", "count", "unit", "year", "kind"]], on=["country", "count", "unit"]))
    c = pd.concat(c)
    k = (c.year <= 1800) | (c.kind == "count")
    d.attrs["counts"], d.attrs["other"] = (sorted(int(y) for y in c.year[q].unique()) for q in (k, ~k))
    r = pd.concat([resolve(p) for p in places]).drop_duplicates("region_id")
    d.attrs["unsettled"] = [int(y) for y in years if y <= 1800 and unsettled(r, int(y))]
    if d.attrs["unsettled"]:
        d["note"] = ["1393 uncertain" if y in d.attrs["unsettled"] else "" for y in d.year]
    return d


def disasters(place: str | None = None) -> pd.DataFrame:
    """The great disasters that the map knows (Europe 1315 to 1945, East Asia only from 1853 on): years, share of the people lost with low and high, source. All, or those that hit a place."""
    d = table("disasters")
    if place is None:
        return d
    ids = set(resolve(place).region_id)
    return d[[any(ids & set(_where()[p]) for p in w.split(";")) for w in d["where"]]].sort_values("start").reset_index(drop=True)


def regions(name: str | None = None) -> pd.DataFrame:
    """All regions, or those of one country or state."""
    r = table("regions")
    if name is None:
        return r
    k = _key(name)
    hit = r[[k in [_key(x) for x in v if isinstance(x, str)] for v in r[["country", "state_today", "larger_region", "province_1820"]].values]]
    return hit if len(hit) else r[[bool(k) and k in _key(x) for x in r.country]]


def compare_with_hyde(name: str | None = None, year: int = 1500) -> pd.DataFrame:
    """Our number and HYDE's for every region, with the shares of the whole. attrs['percent_elsewhere']: people that the two put in different regions. note: only for China, where no old book settles the number of 1393."""
    _covered(year)
    e = table("estimates")
    e = e[(e.year == min(YEARS, key=lambda y: (abs(y - year), -y))) & e.region_id.isin(regions(name).region_id)]
    s, h = e.people / e.people.sum(), e.hyde_people / e.hyde_people.sum()
    d = e.assign(percent_of_all=(100 * s).round(2), percent_of_all_hyde=(100 * h).round(2))
    d["difference"] = (d.percent_of_all - d.percent_of_all_hyde).round(2)
    d = d.sort_values("difference", key=np.abs, ascending=False)[["region_id", "region", "year", "people", "low", "high", "hyde_people", "percent_of_all", "percent_of_all_hyde", "difference"]]
    d.attrs["percent_elsewhere"] = round(float(50 * np.abs(s - h).sum()), 1)
    r = regions(name)
    if len(e) and e.year.iloc[0] <= 1800 and (open_ := unsettled(r, int(e.year.iloc[0]), one_by_one=True)):
        d["note"] = np.where(d.region_id.isin(open_), "1393 uncertain", "")
    return d.reset_index(drop=True)


# ------------------------------------------------------------------ the rule itself

A, TAU, Q80 = 2., 400., 1.4758840488244815   # long-run weight, years of memory, 80 % point of a t distribution with 5 degrees
GROWTH, WOBBLE, Z80 = .001, .02, 1.2816   # between two centuries: usual growth a year, how far it strays (20 % in a century), 80 % point of the normal distribution
UNLISTED = .12   # wars, plagues and bad years that disasters.csv does not hold, at the middle of a century: with this the range held 80 % of published totals by decade (Italy, Tuscany, Germany)
WIDER = 1.2   # for several regions together: with this the range held the true number of 2 to 8 neighbouring old units in 80 % of the hidden cases (countries left out one by one)


@lru_cache
def _ground() -> tuple[pd.DataFrame, dict]:
    r = table("regions").set_index("region_id")
    h = table("hyde").set_index("region_id").reindex(r.index)
    return r, {y: h[str(y)].astype(float) for y in HYDE_YEARS}


@lru_cache
def _range() -> dict:
    return json.loads((DATA / "range.json").read_text(encoding="utf-8"))


@lru_cache
def _where() -> dict[str, list[str]]:
    """The regions behind every name in disasters.csv."""
    return {p: list(resolve(p).region_id) for w in table("disasters")["where"] for p in w.split(";")}


@lru_cache
def _losses() -> dict[str, pd.DataFrame]:
    """The great disasters of disasters.csv, added up: what every region had lost since 1000 by the end of each year, on the log scale; with a low and a high estimate. attrs of "loss": the part of each disaster in each region.
    The books give a rough loss, and the map knows how many people there were at the two ends of the century. Where both do not fit together, the loss gives way, and so does the growth in between, each by as much as it is uncertain
    (GROWTH and WOBBLE for the growth, the low and high estimate for the loss). Without this, a region with a heavy loss and no lasting decline would have to be far too full just before the disaster."""
    ids, D = table("regions").region_id, table("disasters")
    n = np.log(table("estimates").pivot(index="region_id", columns="year", values="people").reindex(ids).clip(lower=1))
    hit = np.array([ids.isin([i for p in w.split(";") for i in _where()[p]]) for w in D["where"]]).T
    book, low, high = (-np.log(1 - D[k].values) for k in ("share_lost", "low", "high"))
    out, part = {k: np.zeros((len(ids), 801)) for k in ("loss", "low", "high")}, np.zeros(hit.shape)
    for a in CENTURIES[:-1]:
        years = [[y for y in range(d.start, d.end + 1) if a < y <= a + 100] for d in D.itertuples()]
        inside = np.array([len(y) / (d.end - d.start + 1) for y, d in zip(years, D.itertuples())])
        if not inside.any():
            continue
        m, v = hit * inside * book, (hit * inside * (high - low) / 2 / Z80) ** 2
        V = 100 * WOBBLE ** 2 + v.sum(1, keepdims=True)
        too_much = (n[a + 100] - n[a]).values[:, None] + m.sum(1, keepdims=True) - 100 * GROWTH
        x, w = np.clip(m - v / V * too_much, hit * inside * low, hit * inside * high), Z80 * np.sqrt(v * (1 - v / V))
        part += x
        for k, z in (("loss", x), ("low", np.maximum(x - w, 0)), ("high", x + w)):
            for d, y in enumerate(years):
                if y:
                    out[k][:, np.array(y) - 1000] += z[:, [d]] / len(y)
    out = {k: pd.DataFrame(z.cumsum(1), index=ids, columns=range(1000, 1801)) for k, z in out.items()}
    out["loss"].attrs["part"] = pd.DataFrame(1 - np.exp(-part), index=ids, columns=D.index)
    return out


def _nearest(y, years=HYDE_YEARS):
    return min(years, key=lambda a: abs(a - y))


def _background(y: int, ids) -> np.ndarray:
    """What to expect without any count: four fifths HYDE (the middle one of three centuries), one fifth even over the inhabited land; log of the shares."""
    r, H = _ground()
    s = pd.DataFrame({i: H[_nearest(t)] / H[_nearest(t)].sum() for i, t in enumerate((max(1000, y - 100), y, min(1800, y + 100)))}).median(axis=1)
    h, l = s.reindex(ids).fillna(0).values, r.land_km2.reindex(ids).fillna(0).values
    l = l / max(l.sum(), 1e-9)
    return np.log(.8 * h / max(h.sum(), 1e-9) + .2 * l + 1e-9) if h.sum() > 0 else np.log(l + 1e-9)


class Country:
    """Shares of the regions in every counted year. Starts at the count closest to 1800 and works back: at each older count the regions of an old unit
    are raised or lowered together until the unit has its old number; regions without a count move like those near them."""

    def __init__(self, name: str, hide=()):
        r, H = _ground()
        r = r[r.country == name]
        self.name, self.ids = name, sorted(r.index)
        r = r.loc[self.ids]
        self.counts, self.shares = [], {}
        self.dated, self.doubt = {}, {}   # only China: the true year of the number behind a region, and how unsure the old books leave its share
        ix = {b: k for k, b in enumerate(self.ids)}
        if name == "China":   # which old unit lay where follows from borders that may not be passed on, so the shares are given
            g = table("china_shares")
            for y, d in g[~g.year.isin(hide)].groupby("year"):
                d = d.set_index("region_id").reindex(self.ids)
                self.shares[int(y)] = d.share.values
                self.counts.append((int(y), None, None, d[["covered", "regions_in_unit"]].fillna(0).values))
                self.dated[int(y)], self.doubt[int(y)] = d.count_year.fillna(y).values, d.doubt.fillna(0).values
            return
        C, P = table("counts"), table("places")
        C, P = C[(C.country == name) & ~C.year.isin(hide)], P[(P.country == name) & P.region_id.isin(ix)]
        for y in sorted(C.year.unique()):
            for sc in C[C.year == y]["count"].unique():
                e = C[(C.year == y) & (C["count"] == sc)].set_index("unit").number
                p = P[(P["count"] == sc) & P.unit.isin(e.index)]
                un = [u for u in e.index if u in set(p.unit)]
                W = np.zeros((len(un), len(self.ids)))
                W[p.unit.map({u: k for k, u in enumerate(un)}).values, p.region_id.map(ix).values] = p.part.values
                self.counts.append((int(y), un, e.reindex(un).values.astype(float), W))
        h, l = H[1800].reindex(self.ids).fillna(0).values, r.land_km2.fillna(0).values
        p = np.where(h > 0, .8 * h / max(h.sum(), 1e-9) + .2 * l / max(l.sum(), 1e-9), 1e-9)
        la, lo = r.lat.values, r.lon.values
        self.km = 111.2 * np.hypot(la[:, None] - la[None], (lo[:, None] - lo[None]) * np.cos(np.radians(la.mean())))
        if not self.counts:
            return
        c = self.counts
        k = min(range(len(c)), key=lambda j: (abs(c[j][0] - 1800), -len(c[j][1])))
        fine = [a for a in c if c[k][0] < a[0] <= 1860 and len(a[1]) > len(c[k][1])]   # a finer count soon after 1800 gives the pattern inside big units
        if fine:
            p = self._fit(min(fine, key=lambda a: a[0]), p)
        for a in [a for a in c if a[0] <= c[k][0]][::-1]:
            p = self._fit(a, p)
            self.shares[a[0]] = p
        p = self.shares[c[k][0]]
        for a in c:
            if a[0] > c[k][0]:
                p = self._fit(a, p)
                self.shares[a[0]] = p

    def _fit(self, count, p):
        _, _, v, W = count
        r, all_ = v / np.maximum(W @ p, 1e-15), W.sum(0)
        cov = np.clip(all_, 0, 1)
        up = np.where(cov > 0, (W * r[:, None]).sum(0) / np.maximum(all_, 1e-9), 1.)
        if (cov < .999).any():
            own = W * p
            own /= np.maximum(own.sum(1, keepdims=True), 1e-15)
            K, lr = np.exp(-self.km / 250.) @ own.T, np.log(r)
            up = cov * up + (1 - cov) * np.exp((K @ lr + .15 * np.average(lr, weights=v)) / (K.sum(1) + .15))
        q = p * up
        for _ in range(30):
            f = v / np.maximum(W @ q, 1e-15)
            q = q * np.where(cov > 0, np.exp((W * np.log(f)[:, None]).sum(0) / np.maximum(all_, 1)), 1.)
        return q / q.sum()

    def _coverage(self):
        """For every count: which part of a region it covers, and how many regions share the old unit. The rest of a country, or a unit with most of its people, says nothing about one region."""
        cov, many = [], []
        for y, un, v, W in self.counts:
            if un is None:
                cov.append(W[:, 0])
                many.append(W[:, 1])
                continue
            known = np.array([u != "rest" and x < .6 * v.sum() for u, x in zip(un, v)])[:, None]
            cov.append(np.clip((W * known).sum(0), 0, 1))
            many.append((W * W.sum(1)[:, None]).max(0))
        return cov, many

    def _weights(self, y: int) -> np.ndarray:
        """How much every counted year says about the year y."""
        t = np.array(sorted(self.shares), float)
        k = lambda d: A + np.exp(-np.abs(d) / TAU)
        return np.linalg.solve(k(t[:, None] - t[None]) + 1e-9 * np.eye(len(t)), k(t - y))

    def log_shares(self, y: int) -> np.ndarray:
        """The rule: a region has a long-run place in its country; what the counts say beyond it fades with the years between."""
        m, ys = _background(y, self.ids), sorted(self.shares)
        if ys:
            m = m + self._weights(y) @ (np.array([np.log(np.maximum(self.shares[a], 1e-9)) for a in ys]) - np.array([_background(a, self.ids) for a in ys]))
        return m

    def _bend(self, y: int, of: str) -> tuple[float, np.ndarray]:
        """What the great disasters change between two fixed years: how far the country, and every region, lies below a straight line (log scale).
        Growth is steady, the losses are steps, and both ends stay as they are: the two centuries, and for the shares also every count in between."""
        L, (a, b, w) = _losses()[of].loc[self.ids], _centuries(y)
        if w in (0, 1) or not (L[b] - L[a]).any():
            return 0., np.zeros(len(self.ids))
        s = np.exp(self.log_shares(a))
        whole = lambda t: -np.log(np.average(np.exp(L[a] - L[t]), weights=s))
        cov, _ = self._coverage()
        part = np.zeros(len(self.ids))
        for j in range(len(part)):
            t = [a] + sorted({c[0] for c, v in zip(self.counts, cov) if a < c[0] < b and v[j] > .5}) + [b]
            i, k = max(x for x in t if x <= y), min(x for x in t if x >= y)
            f = L.iloc[j]
            part[j] = f[y] - f[i] - ((y - i) / (k - i) * (f[k] - f[i]) if k > i else 0)
        return whole(y) - w * whole(b), part

    def divide(self, y: int) -> np.ndarray:
        """The rule, and between two centuries the great disasters."""
        q = np.exp(self.log_shares(y) - self._bend(y, "loss")[1])
        return q / q.sum()

    def _unsure(self, y: int) -> np.ndarray:
        """How much wider the share of a region gets, because nobody knows exactly how many died there."""
        return np.abs(self._bend(y, "high")[1] - self._bend(y, "low")[1]) / 2

    def _doubted(self, y: int) -> np.ndarray:
        """How much wider the share of a region gets, because no old book settles its number in one of the counts (only China)."""
        if not self.doubt:
            return np.zeros(len(self.ids))
        return np.sqrt(((self._weights(y)[:, None] * np.array([self.doubt[a] for a in sorted(self.shares)])) ** 2).sum(0))

    def total(self, y: int, a, b) -> tuple[float, float] | None:
        """People of the whole country between two centuries a and b (rows of countries.csv), and the width of the range (log scale, 80 %). None for East Asia, where no disasters are listed: there the range holds those of both centuries.
        The width comes from the two centuries, from the low and high estimates of the losses, and from UNLISTED for all that is not in the list."""
        w = (y - a.year) / (b.year - a.year)
        d, lo, hi = (self._bend(y, k)[0] for k in ("loss", "low", "high"))
        if self.name in EAST_ASIA:
            return None
        half = lambda c: np.log(c.high / c.low) / 2
        return float(np.exp((1 - w) * np.log(a.people) + w * np.log(b.people) - d)), float(np.sqrt(((1 - w) * half(a) + w * half(b)) ** 2 + ((hi - lo) / 2) ** 2 + UNLISTED ** 2 * 4 * w * (1 - w)))

    def struck(self, y: int, ids=None) -> pd.DataFrame:
        """The great disasters of the century around a year that hit this country, or some of its regions."""
        a, b, _ = _centuries(y)
        d, ids = table("disasters"), set(ids if ids is not None else self.ids)
        d = d[(d.end > a) & (d.start <= b)]
        return d[np.array([any(ids & set(_where()[p]) for p in w.split(";")) for w in d["where"]], bool)]

    def _spread(self, y: int, covered: list, regions: list, share: float, dated: list) -> tuple[float, str, float]:
        """Width of the range of a share (log scale, 80 %), the kind of evidence and the year of the closest count.
        covered: for every count, which part of the place it covers; regions: how many regions, or places of this size, share the old unit; dated: the true year of the number behind the place."""
        rg = _range()["China" if self.name == "China" else "other"]
        k = lambda d: A + np.exp(-np.abs(d) / TAU)
        yr = [c[0] for c in self.counts]
        c = [i for i in range(len(yr)) if covered[i] > .5]
        if c:
            t = np.array(sorted({yr[i] for i in c}), float)
            g = A + 1 - k(t - y) @ np.linalg.solve(k(t[:, None] - t[None]) + 1e-9 * np.eye(len(t)), k(t - y))
            near = min(c, key=lambda i: abs(yr[i] - y))
            v = rg["time"] * g + rg["count"] * (.5 + .5 * min(1, g)) + (.06 if regions[near] > 2.5 else .03 if regions[near] > 1.5 else 0)
            closest = dated[near]
            ev = "count within 60 years" if abs(closest - y) <= 60 else "between counts" if min(dated[i] for i in c) - 25 <= y <= max(dated[i] for i in c) + 25 else "before the first count"
        else:
            v, ev, closest = rg["time"] * (A + 1) + rg["count"], "no old count", np.nan
        s = rg["widen"] * np.exp(np.clip(rg["size"] * np.log(np.clip(share, 1e-4, 1) / .02), -1.2, 1.2)) * np.sqrt(v) * (1 - share)
        return Q80 * s, ev, closest

    def at(self, y: int) -> pd.DataFrame:
        """Shares and the width of their ranges (on the log scale, 80 %)."""
        q = self.divide(y)
        cov, many = self._coverage()
        w, ev, near = zip(*(self._spread(y, [c[j] for c in cov], [m[j] for m in many], q[j], [self.dated[c[0]][j] if self.dated else c[0] for c in self.counts]) for j in range(len(q))))
        return pd.DataFrame(dict(region_id=self.ids, share=q, width=np.sqrt(np.square(w) + self._unsure(y) ** 2 + self._doubted(y) ** 2), evidence=ev, closest_count=near))

    def together(self, y: int, ids) -> tuple[float, float, str, float]:
        """Share of several regions as one place, the width of its range, the evidence and the closest count. The same rule as for one region, 1.2 times as wide."""
        j = [self.ids.index(i) for i in ids]
        q = self.divide(y)
        cov, many = self._coverage()
        p = q[j] / q[j].sum()
        dated = [pd.Series(p).groupby(self.dated[c[0]][j]).sum().idxmax() if self.dated else c[0] for c in self.counts]   # the year of most of the people
        w, ev, near = self._spread(y, [c[j] @ p for c in cov], [m[j] @ p / len(j) for m in many], float(q[j].sum()), dated)
        return float(q[j].sum()), float(np.sqrt((w * (WIDER if len(j) > 1 else 1)) ** 2 + (self._unsure(y)[j] @ p) ** 2 + ((self._doubted(y)[j] * p) ** 2).sum())), ev, near


@lru_cache
def _country(name: str) -> Country:
    return Country(name)


def _three(v: float) -> int:
    """Three digits are more than enough."""
    return int(float(f"{v:.3g}"))


def _people(c: Country, r, y: int) -> pd.DataFrame:
    """People of every region of a country in a year up to 1800: its total (a row of countries.csv) times the shares, with the range of both."""
    d = c.at(y)
    e = np.sqrt(d.width ** 2 + (np.log(r.high / r.low) / 2) ** 2)
    return pd.DataFrame(dict(region_id=d.region_id, country=c.name, year=y, people=r.people * d.share, low=r.people * d.share / np.exp(e), high=r.people * d.share * np.exp(e), evidence=d.evidence, closest_count=d.closest_count))


def at_1800(c: Country) -> pd.DataFrame:
    """The map of 1800 of one country, for example of Country(name, hide=(1816,)), which does not know a count."""
    T = table("countries")
    return _people(c, T[(T.country == c.name) & (T.year == 1800)].iloc[0], 1800)


def rebuild(years=YEARS) -> pd.DataFrame:
    """Every number of the map again: up to 1800 from the counts, the places, HYDE and the country totals, after 1800 from those of 1800 and every count since. attrs['countries']: the sums of the lands after 1800."""
    T, out, lands = table("countries"), [], []
    for name in T.country.unique():
        c, t = _country(name), T[T.country == name].set_index("year")
        for y in [y for y in CENTURIES if y in years or y == 1800]:
            out.append(_people(c, t.loc[y], y))
    later = [y for y in years if y > 1800]
    if later:
        A, start = _later(), pd.concat([d for d in out if d.year.iloc[0] == 1800])
        m = A.After(start=start.assign(**{k: start[k].map(_three) for k in ("people", "low", "high")}))
        for y in later:
            d = m.at(y)
            f = np.exp(Z80 * d.sd)
            out.append(d.assign(year=y, low=d.people / f, high=d.people * f, closest_count=d.closest_count.round())[["region_id", "country", "year", "people", "low", "high", "evidence", "closest_count"]])
            for name, g in d.groupby("country"):
                n, sd = A.whole(g)
                lands.append(dict(country=name, year=y, people=n, low=n / np.exp(Z80 * sd), high=n * np.exp(Z80 * sd), hyde_people=_hyde_later(g.region_id, y).sum()))
    m = pd.concat(out, ignore_index=True)
    m = m[m.year.isin(years)].reset_index(drop=True)
    m.attrs["countries"] = pd.DataFrame(lands)
    return m


def save(m: pd.DataFrame) -> None:
    """Write the numbers of rebuild() to estimates.csv, for example after adding a count of your own, and the sums of the lands after 1800 to countries.csv."""
    h = table("hyde").set_index("region_id")
    d = m.drop(columns="country").merge(table("regions")[["region_id", "region", "country"]], on="region_id")
    for c in ("people", "low", "high"):
        d[c] = d[c].map(_three)
    d["hyde_people"] = [round(float(f"{h.at[i, str(y)]:.3g}")) for i, y in zip(d.region_id, d.year)]
    d["years_to_closest_count"] = (d.closest_count - d.year).abs()
    old = table("estimates")
    d = pd.concat([old[~old.year.isin(d.year.unique())], d]).sort_values(["country", "region_id", "year"])
    for c in ("closest_count", "years_to_closest_count"):
        d[c] = d[c].astype("Int64")
    d[old.columns].to_csv(DATA / "estimates.csv", index=False)
    t, n = table("countries"), m.attrs["countries"]
    if len(n):
        for c in ("people", "low", "high", "hyde_people"):
            n[c] = n[c].round().astype("int64")
        pd.concat([t[t.year <= 1800], n]).sort_values(["country", "year"])[t.columns].to_csv(DATA / "countries.csv", index=False)


def hide(name: str, year: int, also=()) -> dict:
    """Take a count away (and others of about the same time), work out its shares from the rest, and compare: percent of the people in the wrong old unit."""
    names = [x for x in table("countries").country.unique() if _key(name) in _key(x)]
    names = [x for x in names if _key(name) == _key(x)] or names   # Mongolia, not Inner Mongolia
    if len(names) != 1:
        raise LookupError(f"Give one of: {', '.join(table('countries').country.unique())}")
    if names[0] == "China" and year <= 1800:
        raise LookupError("The counts of China cannot be hidden here, because the borders of the old units may not be passed on. The results are in open_map/tests.csv.")
    later = _later()._tables()
    later = later[later.country == names[0]]
    if (later.year == year).any():
        if also:
            raise LookupError("No other counts can be named after 1800: all numbers of this country within 15 years are hidden by themselves.")
        return _hide_later(names[0], later, year)
    if names[0] == "China":
        raise LookupError(f"No number of China in {year}. Years after 1800: {sorted({int(y) for y in later.year})}")
    full = Country(names[0])
    c = [a for a in full.counts if a[0] == year]
    if not c:
        raise LookupError(f"No number in {year}. Years: {sorted({a[0] for a in full.counts} | {int(y) for y in later.year})}")
    un, v, W = sum((a[1] for a in c), []), np.concatenate([a[2] for a in c]), np.vstack([a[3] for a in c])
    less = Country(names[0], hide=(year, *also))   # log_shares leaves the great disasters out: some of them rest on the same sources as the hidden counts
    _, H = _ground()
    wrong = lambda e: round(float(50 * np.abs(v / v.sum() - e / e.sum()).sum()), 1)
    out = dict(country=names[0], hidden=int(year), also_hidden=[int(a) for a in also], units=len(un), our_rule=wrong(W @ np.exp(less.log_shares(year))))
    if less.shares:
        ys = sorted(less.shares)
        near, before, after = _nearest(year, ys), [y for y in ys if y < year], [y for y in ys if y > year]
        line = less.shares[near]
        if before and after:   # a straight line on the log scale between the counts on both sides
            t = (year - before[-1]) / (after[0] - before[-1])
            line = np.exp((1 - t) * np.log(np.maximum(less.shares[before[-1]], 1e-9)) + t * np.log(np.maximum(less.shares[after[0]], 1e-9)))
        out.update(straight_line=wrong(W @ line), closest_count_copied=wrong(W @ less.shares[near]), years_to_closest_count=int(abs(near - year)))
    out["background_only"] = wrong(W @ np.exp(_background(year, less.ids)))
    h = W @ H[_nearest(year)].reindex(full.ids).fillna(0).values
    out["HYDE"] = wrong(h)
    s = np.exp(less.log_shares(year))
    e = W @ s
    out["by_unit"] = pd.DataFrame(dict(unit=un, counted=(100 * v / v.sum()).round(2), our_rule=(100 * e / e.sum()).round(2), HYDE=(100 * h / h.sum()).round(2)))
    return out


def _hide_later(land: str, t, year: int) -> dict:
    c = list(dict.fromkeys(t["count"][t.year == year]))
    c = max(c, key=lambda n: t[t["count"] == n].unit.nunique())      # the finest one
    return _later().hidden(land, c)


# ------------------------------------------------------------------ command line

def add_commands(sub) -> None:
    def cmd(name, text):
        p = sub.add_parser(name, help=text)
        p.add_argument("--json", action="store_true", help="answer as JSON")
        return p
    p = cmd("people", "open map: people of a region in a year, with range and sources")
    p.add_argument("place", nargs="?", help="region, region_id or town; or use --lat and --lon")
    p.add_argument("year", type=int)
    p.add_argument("--lat", type=float)
    p.add_argument("--lon", type=float)
    p = cmd("area", "open map: several regions together, a larger region such as Tuscany, or a country, with the range of the sum")
    p.add_argument("place", nargs="+")
    p.add_argument("year", type=int)
    p = cmd("time", "open map: a region, a larger region, a country, or several together, in every year of the map")
    p.add_argument("place", nargs="+")
    p.add_argument("--years", type=int, nargs="+", default=YEARS, help="these years instead, such as --years 1340 1351 1377")
    p = cmd("country", "open map: people of a country in a year")
    p.add_argument("name")
    p.add_argument("year", type=int)
    p = cmd("regions", "open map: list the regions, all or of one country")
    p.add_argument("name", nargs="?")
    p = cmd("counts", "open map: the old counts behind a region")
    p.add_argument("place")
    p = cmd("disasters", "open map: the great disasters that the map knows, all or those that hit a place")
    p.add_argument("place", nargs="?")
    p = cmd("compare", "open map: our numbers beside HYDE's")
    p.add_argument("name")
    p.add_argument("year", type=int)
    p = cmd("hide", "open map: hide a count and work it out from the others")
    p.add_argument("name")
    p.add_argument("year", type=int)
    p.add_argument("--also", type=int, nargs="*", default=[], help="hide these years too")
    p = cmd("rebuild", "open map: work out every number again and compare with estimates.csv")
    p.add_argument("--save", action="store_true", help="write the new numbers to estimates.csv, after you changed counts.csv and places.csv")


def _show(x, as_json: bool) -> str:
    if as_json:
        d = {k: v.to_dict("records") if isinstance(v, pd.DataFrame) else v for k, v in x.items()} if isinstance(x, dict) else x.to_dict("records")
        return json.dumps(json.loads(pd.Series([d]).to_json(orient="values", force_ascii=False))[0], ensure_ascii=False, indent=1)
    if isinstance(x, pd.DataFrame):
        return x.fillna("").to_string(index=False)
    return "\n".join(f"{k}:\n{v.to_string(index=False)}" if isinstance(v, pd.DataFrame) else f"{k}: {v}" for k, v in x.items())


def _text(x: dict) -> str:
    n = lambda v: f"{v:,}"
    t = [f"{x['region']} ({x['country']}) in {x['year']}: about {n(x['people'])} people, range {n(x['low'])} to {n(x['high'])}. HYDE: {n(x['hyde_people'])}.", f"Evidence: {x['evidence']}" + (f", closest {'count' if x.get('closest_kind', 'count') == 'count' else 'number'} {x['closest_count']}" if x.get("closest_count") else "") + "."]
    if x["counts"]:
        t += ["Counts that cover this region:"] + [f"  {c['year']}  {c['unit']}: {c['number']:,.0f} {c['counted']} [{c['kind']}] ({c['source']})" for c in x["counts"]]
    return "\n".join(t + x["notes"])


def run(o) -> int:
    try:
        if o.do == "people":
            x = people(o.place, o.year, o.lat, o.lon)
            print(_show(x, True) if o.json else _text(x))
        elif o.do == "area":
            x = area(o.place, o.year)
            print(_show(x, True) if o.json else "\n".join([f"{' + '.join(o.place)} in {x['year']}: about {x['people']:,} people, range {x['low']:,} to {x['high']:,}. HYDE: {x['hyde_people']:,}. {x['regions']} regions."] + x["notes"]))
        elif o.do == "time":
            x = over_time(o.place, o.years)
            print(_show(x, True) if o.json else _show(x, False) + "\nYears with a count: " + (", ".join(map(str, x.attrs["counts"])) or "none") + (f"\nYears with a number out of a data set or an estimate: {', '.join(map(str, x.attrs['other']))}" if x.attrs["other"] else "") + (f"\nNo old book settles the number of 1393 for this place or a part of it, so the range is wider in {', '.join(map(str, x.attrs['unsettled']))}." if x.attrs["unsettled"] else ""))
        elif o.do == "compare":
            x = compare_with_hyde(o.name, o.year)
            if not o.json:
                print(f"{x.attrs['percent_elsewhere']} % of the people live in another region than in HYDE. Largest differences first, in percent of all people:")
            print(_show(x, o.json) + (f"\n{UNCERTAIN}" if "note" in x and not o.json else ""))
        elif o.do == "rebuild":
            new = rebuild()
            x = new.merge(table("estimates")[["region_id", "year", "people", "low", "high"]], on=["region_id", "year"], suffixes=("", "_file"))
            d = max(float((np.abs(x[c] - x[c + "_file"]) / np.maximum(x[c + "_file"], 1000)).max()) for c in ("people", "low", "high"))
            print(json.dumps(dict(numbers=len(x), largest_difference_percent=round(100 * d, 2))) if o.json else f"{len(x)} numbers worked out again. Largest difference from estimates.csv: {100 * d:.2f} %")
            if o.save:
                save(new)
                print("estimates.csv is written.")
        else:
            x = country(o.name, o.year) if o.do == "country" else regions(o.name) if o.do == "regions" else counts(o.place) if o.do == "counts" else disasters(o.place) if o.do == "disasters" else hide(o.name, o.year, o.also)
            print(_show(x, o.json))
        return 0
    except (LookupError, ValueError) as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False) if o.json else str(e))
        return 1
