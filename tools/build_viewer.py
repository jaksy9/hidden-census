"""Writes the viewer of the open map: one file that opens in a browser, without a server and without internet.

    python tools/build_viewer.py OUT.html                    # from the open map as it stands in this repository, about half a minute
    python tools/build_viewer.py --land general_files.zip    # makes tools/viewer_land.csv.gz again: land and sea, from HYDE 3.5, baseline

Every number in it is an answer of hidden_census.openmap: people() for every region and every ten years, and counts() for every region.
So after a change of the map, run it again. China stays empty, because the borders of its old prefectures may not be passed on.
Afterwards run tools/check_viewer.py, which clicks through the finished file and compares it with the command line.
"""
import json
import os
import random
import re
import shutil
import subprocess
import sys
from datetime import date
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hidden_census import __version__, openmap as om  # noqa: E402

FROM, TO = om.CENTURIES[0], om.CENTURIES[-1]   # as far as the map goes
YEARS = list(range(FROM, TO + 1, 10))
EVIDENCE = ["count within 60 years", "between counts", "before the first count", "no old count"]
LAND = ROOT / "tools" / "viewer_land.csv.gz"
ROWS, COLS = (192, 864), (1656, 3984)   # the part of the world grid of 5 minutes that is shown: 74 to 18 degrees north, 42 west to 152 east
OTHER_LAND, LEFT_EMPTY = 1, 2           # in the grid of the viewer: 0 is the sea, and 3 the first region


# ------------------------------------------------------------------ the numbers

def shown() -> pd.DataFrame:
    """The regions that can be drawn: those with cells. China has none."""
    r = om.table("regions")
    return r[r.region_id.isin(om.table("cells").region_id)].reset_index(drop=True)


def numbers(job: tuple[str, list[int]]) -> dict[str, dict]:
    """People, low, high, HYDE and evidence of every region of a country, for many years at once: the same as people(), which would take 20 minutes for all."""
    name, years = job
    e = om.table("estimates")
    e = {y: d.set_index("region_id") for y, d in e[e.country == name].groupby("year")}
    ids, c = list(e[FROM].index), om._country(name)
    for f in ("_coverage", "_bend", "log_shares"):   # the same answers are needed again and again
        setattr(c, f, lru_cache(None)(getattr(c, f)))
    out = {i: dict(people=[], low=[], high=[], hyde=[], evidence=[]) for i in ids}
    for y in years:
        a, b, w = om._centuries(y)
        if w in (0, 1):
            d = e[b if w else a].loc[ids]
            v = zip(d.people, d.low, d.high, d.hyde_people, d.evidence)
        else:
            s, t = c.at(y).set_index("region_id").loc[ids], om.country(name, y)
            n, x = t["people"] * s.share, np.exp(np.hypot(s.width, np.log(t["high"] / t["low"]) / 2))
            h = np.exp((1 - w) * np.log(e[a].hyde_people.loc[ids].clip(lower=1)) + w * np.log(e[b].hyde_people.loc[ids].clip(lower=1)))
            v = zip(n.map(om._three), (n / x).map(om._three), (n * x).map(om._three), [int(round(k, -2)) for k in h], s.evidence)
        for i, z in zip(ids, v):
            for k, q in zip(out[i], z):
                out[i][k].append(EVIDENCE.index(q) if k == "evidence" else int(q))
    return out


@lru_cache(None)
def sharing(country: str, year: int, unit: str) -> int:
    """How many regions lie in an old unit."""
    P, C = om.table("places"), om.table("counts")
    names = C[(C.year == year) & (C.country == country)]["count"]
    return int(P[(P.country == country) & (P.unit == unit) & P["count"].isin(names)].region_id.nunique())


def closest(r, c: pd.DataFrame, years: list[int]) -> list[tuple]:
    """For every year the closest count and how many regions share its old unit, as people() says it."""
    c = [(int(y), u, p) for y, u, p in zip(c.year, c.unit, c.part) if u != "rest"]
    own = {}
    for y, u, p in [x for x in c if pd.isna(x[2]) or x[2] >= .5] or c:
        own.setdefault(y, u)   # the first unit of a year
    near = {y: min(own, key=lambda z: abs(z - y)) if own else None for y in years}   # the older one if two are just as close
    return [(near[y], sharing(r.country, near[y], own[near[y]]) if own else 1) for y in years]


def towns(ids: list[str]) -> list[list]:
    """Towns of today with all of their names and the number of their region, the largest first. Without those of China."""
    t = om.table("towns").sort_values("people_today", ascending=False, kind="stable")
    number = {i: k for k, i in enumerate(ids)}
    return [[x.town, x.other_names if isinstance(x.other_names, str) else "", number[x.region_id]] for x in t.itertuples() if x.region_id in number]


def left_out(ids: list[str]) -> list[str]:
    """The names that the command line finds in a region that is left empty. Without them the page would go on to another place with that name."""
    r, t = om.table("regions"), om.table("towns")
    r, t = r[~r.region_id.isin(ids)], t[~t.region_id.isin(ids)]
    names = {om._key(n) for col in (r.region, r.other_names, t.town, t.other_names) for s in col.dropna() for n in s.split(";")}
    names |= {n[:-len(end)] for n in map(om._key, r.region) for end in ("fu", "zhou", "ting") if n.endswith(end)}   # Hangzhou means Hangzhou Fu
    found = {n: om.find(n).region_id for n in names if n}
    return sorted(n for n, hit in found.items() if len(hit) and not hit.isin(ids).any())


def runs(v: list) -> list:
    """[index, value] wherever a value changes."""
    return [[i, x] for i, x in enumerate(v) if i == 0 or x != v[i - 1]]


class Names(list):
    """A list in which every text stands once."""

    def __call__(self, x) -> int:
        if x not in self:
            self.append(x)
        return self.index(x)


def region(job: tuple) -> dict:
    """All that the viewer knows about one region."""
    r, v, years = job
    c = om.counts(r.region_id, later=False)
    near = closest(r, c, years)
    D, part = om.table("disasters"), om._losses()["loss"].attrs["part"].loc[r.region_id]
    hit = [i for i, d in enumerate(D.itertuples()) if any(r.region_id in om._where()[p] for p in d.where.split(";")) and d.start <= TO]
    where = [x for x in (r.larger_region, r.state_today, r.country) if isinstance(x, str)]
    return dict(
        id=r.region_id, name=r.region, other=r.other_names if isinstance(r.other_names, str) else "", country=r.country, where=", ".join(dict.fromkeys(where)), land=float(r.land_km2), lat=float(r.lat), lon=float(r.lon),
        whole=om._whole(r), **{k: v[k] for k in ("people", "low", "high", "hyde")},
        basis=runs([[e, *n] for e, n in zip(v["evidence"], near)]),
        counts=[[int(x.year), x.unit, None if pd.isna(x.part) else round(100 * x.part), f"{x.number:,.0f}", x.counted, x.kind, (x.source, x.link if isinstance(x.link, str) else None, x.licence)] for x in c.itertuples()],
        disasters=[[i, round(100 * float(part[i]))] for i in hit],
        between=[om._between(r.country, a, a + 100, D.loc[[i for i in hit if D.end[i] > a and D.start[i] <= a + 100]]) for a in om.CENTURIES[:-1]])


def grid(ids: list[str]) -> list[int]:
    """Sea, other land, land left empty and regions, row by row as value, length, value, length ..."""
    g = np.zeros((2160, 4320), int)
    for x in pd.read_csv(LAND).itertuples():
        g[x.row, x.first_col:x.last_col + 1] = LEFT_EMPTY if x.what == "left empty" else OTHER_LAND
    number = {i: k + 3 for k, i in enumerate(ids)}
    for x in om.table("cells").itertuples():
        g[x.row, x.first_col:x.last_col + 1] = number[x.region_id]
    if (g[:ROWS[0]] > 2).any() or (g[ROWS[1]:] > 2).any() or (g[:, :COLS[0]] > 2).any() or (g[:, COLS[1]:] > 2).any():
        raise SystemExit("A region lies outside of the part of the world that the viewer shows. Change ROWS and COLS.")
    g = g[slice(*ROWS), slice(*COLS)].ravel()
    at = np.flatnonzero(np.r_[True, g[1:] != g[:-1]])
    return np.stack([g[at], np.diff(np.r_[at, len(g)])], 1).ravel().tolist()


def data(years: list[int] = YEARS) -> dict:
    reg, src, words = shown(), Names(), Names()
    names = list(reg.country.unique())
    rows = [SimpleNamespace(**x) for x in reg.to_dict("records")]
    om._losses(), om._where()   # once, before the processes start
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        v = {k: x for d in pool.imap_unordered(numbers, [(n, years) for n in names], 1) for k, x in d.items()}
        out = pool.map(region, [(r, v[r.region_id], years) for r in rows], 20)
    for r in out:   # a source or a sentence stands only once in the file
        r["counts"], r["between"] = [[*c[:-1], src(c[-1])] for c in r["counts"]], [words(x) for x in r["between"]]
    held, hyde = om._range()["held_percent"], om.table("sources").set_index("source_id").loc["hyde"]
    empty = om.table("regions")[~om.table("regions").region_id.isin(reg.region_id)]
    return dict(version=__version__, commit=commit(), made=date.today().isoformat(), years=years, box=[ROWS[0], ROWS[1] - ROWS[0], COLS[0], COLS[1] - COLS[0]], regions=out, towns=towns(list(reg.region_id)), grid=grid(list(reg.region_id)),
                held={n: held.get(n) for n in names}, sources=src, between=words, hyde=[hyde.source, hyde.link, hyde.licence], hydeYears=[y for y in om.HYDE_YEARS if y % 100],
                disasters=[[d.disaster, d.start, d.end, d.source, d.link if isinstance(d.link, str) else None] for d in om.table("disasters").itertuples() if d.start <= TO],
                empty=dict(regions=len(empty), china=int((empty.country == "China").sum()), around=sorted(set(empty.country) - {"China"}), names=left_out(list(reg.region_id))))


def commit() -> str:
    """The commit that a result was made with."""
    if not shutil.which("git"):
        return "unknown"
    run = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    return (run("rev-parse", "HEAD") or "unknown") + (" with changes that are not committed" if run("status", "--porcelain") else "")


def ask(x: tuple[str, int]) -> dict:
    return om.people(*x)


def compare(d: dict, n: int = 400, seed: int | None = None) -> int:
    """Asks people() for some regions and years at random and stops if the viewer would say something else."""
    pick = random.Random(seed)
    some = [(pick.choice(d["regions"]), pick.randrange(len(d["years"]))) for _ in range(n)]
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        real = pool.map(ask, [(r["id"], d["years"][k]) for r, k in some], 10)
    for (r, k), p in zip(some, real):
        e, near, many = [x for i, x in r["basis"] if i <= k][-1]
        ours = dict(people=r["people"][k], low=r["low"][k], high=r["high"][k], hyde_people=r["hyde"][k], evidence=EVIDENCE[e], closest_count=near, regions_in_that_unit=many)
        theirs = {x: p.get(x, 1 if x == "regions_in_that_unit" else None) for x in ours}
        if ours != theirs:
            raise SystemExit(f"{r['id']} in {d['years'][k]}: the viewer has {ours}, people() says {theirs}")
        for text in [p["notes"][0]] + [t for t in p["notes"] if t.startswith("Between ")]:
            if text != r["whole"] and text != d["between"][r["between"][min((d["years"][k] - FROM) // 100, len(r["between"]) - 1)]]:
                raise SystemExit(f"{r['id']} in {d['years'][k]}: people() says {text!r}, the viewer does not")
    return n


# ------------------------------------------------------------------ land and sea

def write_land(general_files: Path) -> None:
    """Land that is not on the map, and the land of China and Taiwan, which stays empty: from two grids of HYDE 3.5."""
    sys.path.insert(0, str(ROOT / "tools"))
    import build_hyde_format as b
    import zipfile
    for k, crc in b.GENERAL.items():
        if zipfile.ZipFile(general_files).getinfo(f"general_files/{k}.asc").CRC != crc:
            raise SystemExit(f"{k}.asc is not that of HYDE 3.5, baseline")
    land, country = (b.numbers(b.split(b.member(general_files.parent, general_files.name, f"general_files/{k}.asc"))[1])[slice(*ROWS), slice(*COLS)] for k in ("maxln_cr", "iso_cr"))
    g = np.where(land > 0, np.where(np.isin(country, (156, 158)), LEFT_EMPTY, OTHER_LAND), 0)
    out = []
    for i, row in enumerate(g):
        at = np.flatnonzero(np.r_[True, row[1:] != row[:-1]])
        out += [(i + ROWS[0], a + COLS[0], z + COLS[0] - 1, "left empty" if row[a] == LEFT_EMPTY else "other land") for a, z in zip(at, np.r_[at[1:], len(row)]) if row[a]]
    pd.DataFrame(out, columns=["row", "first_col", "last_col", "what"]).to_csv(LAND, index=False, lineterminator="\n", compression=dict(method="gzip", mtime=0))
    print(f"{len(out):,} pieces of land in {LAND.relative_to(ROOT)}, {LAND.stat().st_size / 1000:.0f} kB")


# ------------------------------------------------------------------ the page

def page(d: dict) -> str:
    text = json.dumps(d, ensure_ascii=False, separators=(",", ":"), allow_nan=False).replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    return PAGE.replace("@YEARS@", f"{FROM} to {TO}").replace("@DATA@", text)


PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>hidden-census: how many people lived where, @YEARS@</title>
<style>
:root { color-scheme: light; --surface: #ffffff; --plane: #f9f9f9; --ink: #191919; --ink2: #5c5c5c; --line: #e2e2e2; --accent: #2370cd; }
* { box-sizing: border-box; }
html, body { height: 100%; margin: 0; }
body { font: 15px/1.45 system-ui, -apple-system, "Segoe UI", sans-serif; color: var(--ink); background: var(--plane); display: grid; grid-template: auto minmax(0, 1fr) / minmax(0, 1fr) 400px; }
header { grid-column: 1 / -1; background: var(--surface); border-bottom: 1px solid var(--line); padding: 10px 16px; display: flex; flex-wrap: wrap; gap: 8px 20px; align-items: center; }
h1 { font-size: 17px; margin: 0; font-weight: 650; }
h1 small { display: block; font-size: 13px; font-weight: 400; color: var(--ink2); }
h2 { font-size: 20px; margin: 0; line-height: 1.25; }
h3 { font-size: 14px; margin: 20px 0 4px; }
p { margin: 6px 0; }
button, input, select { font: inherit; color: inherit; }
button { background: var(--surface); border: 1px solid #c2c2c2; border-radius: 6px; padding: 5px 11px; cursor: pointer; }
button:hover { background: #f1f1f1; }
button[aria-pressed=true] { background: var(--accent); border-color: var(--accent); color: #fff; }
:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
.group { display: flex; }
.group button { border-radius: 0; margin-left: -1px; }
.group button:first-child { border-radius: 6px 0 0 6px; margin-left: 0; }
.group button:last-child { border-radius: 0 6px 6px 0; }
#find { width: 210px; padding: 5px 9px; border: 1px solid #c2c2c2; border-radius: 6px; background: var(--surface); }
main { position: relative; min-height: 0; display: flex; flex-direction: column; }
#box { position: relative; flex: 1; min-height: 0; overflow: hidden; }
#map { position: absolute; inset: 0; width: 100%; height: 100%; touch-action: none; cursor: crosshair; display: block; }
#areas { position: absolute; top: 12px; left: 12px; display: flex; gap: 8px; }
#legend { background: var(--surface); border-top: 1px solid var(--line); padding: 7px 16px; font-size: 13px; }
#legend b { font-weight: 600; }
#legend ul { list-style: none; margin: 3px 0 0; padding: 0; display: flex; flex-wrap: wrap; gap: 2px 16px; }
#legend li { display: flex; align-items: center; gap: 7px; }
#legend i { flex: none; width: 20px; height: 12px; border-radius: 2px; box-shadow: inset 0 0 0 1px rgba(0,0,0,.12); }
#legend span { color: var(--ink2); }
#time { background: var(--surface); border-top: 1px solid var(--line); padding: 8px 16px 10px; display: grid; grid-template-columns: auto auto 1fr; gap: 0 14px; align-items: center; }
#year { font-size: 26px; font-weight: 650; min-width: 64px; }
#slider { width: 100%; accent-color: var(--accent); margin: 0; }
#ticks { display: flex; justify-content: space-between; font-size: 12px; color: var(--ink2); font-variant-numeric: tabular-nums; }
#ticks span { width: 32px; text-align: center; margin: 0 -8px; }
#between { grid-column: 1 / -1; font-size: 13px; color: var(--ink2); }
aside { background: var(--surface); border-left: 1px solid var(--line); overflow-y: auto; padding: 14px 18px 24px; }
.soft { color: var(--ink2); }
.small { font-size: 13px; }
.big { font-size: 25px; font-weight: 650; margin: 10px 0 0; line-height: 1.2; }
.tag { display: inline-block; border-left: 12px solid; padding: 1px 0 1px 8px; font-weight: 600; }
table { border-collapse: collapse; width: 100%; font-size: 13px; }
th { text-align: left; font-weight: 600; color: var(--ink2); }
th, td { padding: 4px 8px 4px 0; vertical-align: top; border-bottom: 1px solid var(--line); }
td.n, th.n { text-align: right; font-variant-numeric: tabular-nums; }
ol { padding-left: 22px; margin: 4px 0; }
a { color: #1757ac; overflow-wrap: anywhere; }
code { font-size: 12px; background: #f1f1f1; padding: 1px 4px; border-radius: 4px; overflow-wrap: anywhere; }
#tip { position: fixed; pointer-events: none; background: var(--ink); color: #fff; font-size: 13px; line-height: 1.4; padding: 6px 9px; border-radius: 6px; max-width: 290px; z-index: 5; }
#tip b { display: block; }
#chart { display: block; width: 100%; cursor: pointer; }
#chart text { font-size: 11px; fill: var(--ink2); }
.key { display: flex; flex-wrap: wrap; gap: 0 14px; font-size: 12px; color: var(--ink2); }
.key i { display: inline-block; width: 16px; height: 0; border-top: 2px solid; vertical-align: middle; margin-right: 5px; }
[hidden] { display: none !important; }
@media (max-width: 900px) {
  html, body { height: auto; }
  body { display: block; }
  main { height: 88vh; min-height: 560px; }
  aside { border-left: 0; border-top: 1px solid var(--line); }
  #legend { font-size: 12px; }
  #ticks span:nth-child(even) { visibility: hidden; }
}
</style>
</head>
<body>
<noscript>This page needs JavaScript. It loads nothing from the internet.</noscript>
<header>
  <h1>How many people lived where?<small>Europe and East Asia, @YEARS@</small></h1>
  <div class="group" role="group" aria-label="What the colours show" id="views">
    <button data-view="ours" aria-pressed="true">Our map</button><button data-view="hyde">HYDE</button><button data-view="difference">Difference</button><button data-view="sure">Rough guesses</button>
  </div>
  <label class="small soft">Find a region <input id="find" list="names" autocomplete="off" placeholder="or a town, such as Vienna"></label><datalist id="names"></datalist>
</header>
<main>
  <div id="box">
    <canvas id="map" role="img" aria-label="Map of the regions. Every region can also be opened with the field Find a region."></canvas>
    <div id="areas">
      <div class="group" role="group" aria-label="Part of the map"><button data-area="europe">Europe</button><button data-area="asia">East Asia</button><button data-area="all">All</button></div>
      <div class="group" role="group" aria-label="Zoom"><button data-zoom="1.6" aria-label="Zoom in">+</button><button data-zoom="0.625" aria-label="Zoom out">&minus;</button></div>
    </div>
  </div>
  <div id="legend"></div>
  <div id="time">
    <button id="play" aria-label="Play through the years">&#9654; Play</button>
    <output id="year" for="slider"></output>
    <div><input id="slider" type="range" aria-label="Year"><div id="ticks" aria-hidden="true"></div></div>
    <div id="between"></div>
  </div>
</main>
<aside id="panel" aria-live="polite"></aside>
<div id="tip" hidden></div>
<script id="data" type="application/json">@DATA@</script>
<script>
"use strict";
const D = JSON.parse(document.getElementById("data").textContent), R = D.regions, Y = D.years, FROM = Y[0], TO = Y[Y.length - 1];
const $ = id => document.getElementById(id), num = n => n.toLocaleString("en-US");
const REPO = "https://github.com/jaksy9/hidden-census", FIRST = 3;

// a small helper for page elements. Text is always set as text, never as HTML
function el(tag, props, ...kids) {
  const svg = ["svg", "path", "line", "text", "rect", "circle"].includes(tag);
  const e = svg ? document.createElementNS("http://www.w3.org/2000/svg", tag) : document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) k in e && !svg && k !== "style" ? e[k] = v : e.setAttribute(k, v);
  e.append(...kids.flat().filter(x => x !== null && x !== undefined && x !== false));
  return e;
}
const link = (text, url) => url ? el("a", {href: url, target: "_blank", rel: "noopener"}, text) : text;

// ---------------------------------------------------------------- state and colours
const S = {year: Y.includes(1500) ? Y.indexOf(1500) : 0, view: "ours", region: null, china: false, town: null};
const [ROW0, ROWS, COL0, COLS] = D.box, G = new Uint16Array(ROWS * COLS);
for (let i = 0, p = 0; i < D.grid.length; i += 2) { G.fill(D.grid[i], p, p + D.grid[i + 1]); p += D.grid[i + 1]; }
const COUNTRY = [...new Set(R.map(r => r.country))], countryOf = new Uint8Array([0, 0, 0, ...R.map(r => COUNTRY.indexOf(r.country) + 1), 0]);
const OUT = R.length + FIRST, NONE = "#d9d9d9", BLANK = "#d9c79a", SEA = "#f3f5f6", INK = "#191919";
const DENSITY = {edges: [1, 3, 10, 20, 40, 80], colours: ["#dcebfd", "#b6d5f8", "#84b9f3", "#519ced", "#2370cd", "#0f4a96", "#08285a"], names: ["under 1", "1 to 3", "3 to 10", "10 to 20", "20 to 40", "40 to 80", "80 and more"]};
const RATIO = {edges: [1 / 2, 2 / 3, 5 / 6, 6 / 5, 3 / 2, 2], colours: ["#b3282d", "#e2696a", "#f3b5b3", "#efefef", "#9dc8f7", "#519ced", "#1757ac"], names: ["less than half of HYDE", "half to two thirds", "two thirds to five sixths", "about the same (up to 1.2 times)", "1.2 to 1.5 times HYDE", "1.5 to 2 times", "more than twice HYDE"]};
const SURE = {colours: ["#1757ac", "#84b9f3", "#f09a63", "#b03a10"], names: ["count within 60 years", "between counts", "rough guess: before the first count, or long after the last", "rough guess: no old count to rest on"]};
const step = (scale, v) => { let k = 0; while (k < scale.edges.length && v >= scale.edges[k]) k++; return k; };
const basis = (r, y) => { let b; for (const [i, x] of r.basis) if (i <= y) b = x; return b; };   // evidence, closest count, regions that share it
// rounded as they stand on the page, so that a number and its colour never disagree
const density = (r, n) => { const d = n / r.land; return d < 9.95 ? Math.round(10 * d) / 10 : Math.round(d); };
const times = (r, y) => Math.round(100 * r.people[y] / r.hyde[y]) / 100;
function colour(r) {
  const y = S.year;
  if (S.view === "sure") return SURE.colours[basis(r, y)[0]];
  if (S.view === "difference") return r.hyde[y] > 0 ? RATIO.colours[step(RATIO, times(r, y))] : BLANK;
  return r.land > 0 ? DENSITY.colours[step(DENSITY, density(r, (S.view === "hyde" ? r.hyde : r.people)[y]))] : BLANK;
}
const pack = c => { const n = parseInt(c.slice(1), 16); return (255 << 24 | (n & 255) << 16 | n & 0xff00 | n >> 16) >>> 0; };
const mix = (a, b, w) => { let o = 255 << 24; for (const s of [0, 8, 16]) o |= Math.round((a >> s & 255) * (1 - w) + (b >> s & 255) * w) << s; return o >>> 0; };

// ---------------------------------------------------------------- the map: every pixel looks up its cell
const canvas = $("map"), ctx = canvas.getContext("2d", {alpha: false});
const AREAS = {europe: [-25, 60.5, 34, 71.8], asia: [86, 146.5, 23.5, 53], all: [-25.5, 146.5, 18.5, 73]};   // west, east, south, north
const M = {lon: 0, lat: 0, k: 10, flat: .64, area: "europe"};   // centre, pixels per degree of latitude, how much narrower a degree of longitude is
let W = 0, H = 0, dpr = 1, asked = false;
function fit(name) {
  const [w, e, s, n] = AREAS[name];
  M.area = name; M.lon = (w + e) / 2; M.lat = (s + n) / 2; M.flat = Math.cos((s + n) / 2 * Math.PI / 180);
  M.k = Math.min(W / ((e - w) * M.flat), H / (n - s));
  draw();
}
function zoom(f, x = W / 2, y = H / 2) {
  const [lon, lat] = place(x, y);
  M.k = Math.min(400, Math.max(5, M.k * f));
  M.lon = lon - (x - W / 2) / (M.k * M.flat); M.lat = lat + (y - H / 2) / M.k;
  M.area = null; draw();
}
const place = (x, y) => [M.lon + (x - W / 2) / (M.k * M.flat), M.lat - (y - H / 2) / M.k];
const pixel = (lon, lat) => [(lon - M.lon) * M.k * M.flat + W / 2, (M.lat - lat) * M.k + H / 2];
function cell(x, y) {   // what lies under a point of the page: 0 sea, 1 other land, 2 left empty, from 3 on a region, then OUT: beyond the grid
  const [lon, lat] = place(x, y), c = Math.floor((lon + 180) * 12) - COL0, r = Math.floor((90 - lat) * 12) - ROW0;
  return c >= 0 && c < COLS && r >= 0 && r < ROWS ? G[r * COLS + c] : OUT;
}
function bounds(v) {   // first and last column, first and last row of a region, in the world grid of 5 minutes
  let a = 1e9, b = -1, c = 1e9, d = -1;
  for (let i = G.indexOf(v), z = G.lastIndexOf(v); i <= z; i++) if (G[i] === v) { const x = i % COLS, y = (i - x) / COLS; a = Math.min(a, x); b = Math.max(b, x); c = Math.min(c, y); d = Math.max(d, y); }
  return [a + COL0, b + COL0 + 1, c + ROW0, d + ROW0 + 1];
}
function draw() { if (!asked) { asked = true; requestAnimationFrame(paint); } }
function paint() {
  asked = false;
  M.lon = Math.min(150, Math.max(-35, M.lon)); M.lat = Math.min(73, Math.max(19, M.lat));
  const w = canvas.width, h = canvas.height, img = ctx.createImageData(w, h), out = new Uint32Array(img.data.buffer);
  const lut = new Uint32Array(OUT + 1), white = pack("#ffffff"), dark = pack("#4a4a4a"), coast = pack("#8d8d8d"), black = pack(INK), stripe = pack("#a9a9a9");
  lut[0] = pack(SEA); lut[OUT] = white; lut[1] = lut[2] = pack(NONE);
  R.forEach((r, i) => lut[i + FIRST] = pack(colour(r)));
  const soft = lut.map(c => mix(c, white, .55)), hard = lut.map(c => mix(c, dark, .6)), rim = lut.map(c => mix(c, coast, .8));
  const cols = new Int32Array(w), rows = new Int32Array(h), sel = S.region === null ? -1 : S.region + FIRST, t = Math.max(1, Math.round(1.6 * dpr)), gap = Math.round(7 * dpr);
  for (let x = 0; x < w; x++) { const c = Math.floor((place((x + .5) / dpr, 0)[0] + 180) * 12) - COL0; cols[x] = c >= 0 && c < COLS ? c : -1; }
  for (let y = 0; y < h; y++) { const r = Math.floor((90 - place(0, (y + .5) / dpr)[1]) * 12) - ROW0; rows[y] = r >= 0 && r < ROWS ? r : -1; }
  const at = (x, y) => { const c = cols[x], r = rows[y]; return c < 0 || r < 0 || c === undefined || r === undefined ? OUT : G[r * COLS + c]; };
  const now = new Uint16Array(w), above = new Uint16Array(w);
  for (let y = 0, p = 0; y < h; y++) {
    const r = rows[y];
    above.set(now);
    for (let x = 0; x < w; x++) now[x] = r < 0 || cols[x] < 0 ? OUT : G[r * COLS + cols[x]];
    if (y === 0) above.set(now);
    for (let x = 0; x < w; x++, p++) {
      const v = now[x], a = x ? now[x - 1] : v, b = above[x];
      let c = lut[v];
      if (v === 2 && (x + y) % gap < dpr) c = stripe;
      if (a !== v || b !== v) {
        const o = a !== v ? a : b;
        if (v === OUT || o === OUT) ;
        else if (v === 0 || o === 0) c = rim[v];
        else if (countryOf[v] !== countryOf[o] || a !== v && b !== v && countryOf[v] !== countryOf[b]) c = hard[v];
        else if (v >= FIRST) c = soft[v];
      }
      out[p] = c;
    }
  }
  if (sel >= 0) {   // a dark line around the chosen region, outside of it, so that small regions keep their colour
    const b = bounds(sel), [x0, y0] = pixel(b[0] / 12 - 180, 90 - b[2] / 12), [x1, y1] = pixel(b[1] / 12 - 180, 90 - b[3] / 12), far = 2 * t;
    for (let y = Math.max(0, Math.floor(y0 * dpr) - far); y < Math.min(h, y1 * dpr + far); y++) for (let x = Math.max(0, Math.floor(x0 * dpr) - far); x < Math.min(w, x1 * dpr + far); x++)
      if (at(x, y) !== sel && (at(x - t, y) === sel || at(x + t, y) === sel || at(x, y - t) === sel || at(x, y + t) === sel)) out[y * w + x] = black;
  }
  ctx.putImageData(img, 0, 0);
  const [cx, cy] = pixel(103, 33.5), size = Math.min(17, M.k * .9);
  if (size > 7) {
    ctx.font = `600 ${size * dpr}px system-ui, sans-serif`; ctx.textAlign = "center"; ctx.lineWidth = 4 * dpr; ctx.strokeStyle = NONE; ctx.fillStyle = "#3c3c3c"; ctx.lineJoin = "round";
    ["China is left empty:", "its old borders may", "not be passed on"].forEach((s, i) => { const x = cx * dpr, y = (cy + (i - 1) * size * 1.25) * dpr; ctx.strokeText(s, x, y); ctx.fillText(s, x, y); });
  }
  document.querySelectorAll("[data-area]").forEach(b => b.setAttribute("aria-pressed", b.dataset.area === M.area));
}
new ResizeObserver(() => {
  const b = $("box").getBoundingClientRect(), first = !W;
  W = b.width; H = b.height; dpr = Math.min(2, window.devicePixelRatio || 1);
  canvas.width = Math.max(1, Math.round(W * dpr)); canvas.height = Math.max(1, Math.round(H * dpr));
  if (first || M.area) fit(M.area || "europe"); else paint();
  paint();
}).observe($("box"));

// ---------------------------------------------------------------- mouse and fingers
const fingers = new Map();
let moved = 0;
const spot = e => { const b = canvas.getBoundingClientRect(); return [e.clientX - b.left, e.clientY - b.top]; };
canvas.addEventListener("pointerdown", e => { canvas.setPointerCapture(e.pointerId); if (!fingers.size) moved = 0; fingers.set(e.pointerId, spot(e)); $("tip").hidden = true; });
canvas.addEventListener("pointermove", e => {
  const p = spot(e), old = fingers.get(e.pointerId);
  if (!old) return tip(e, p);
  if (fingers.size === 2) {
    const other = [...fingers].find(([k]) => k !== e.pointerId)[1], far = q => Math.hypot(q[0] - other[0], q[1] - other[1]);
    moved = 99;
    zoom(far(p) / Math.max(1, far(old)), other[0], other[1]);
  } else {
    moved += Math.hypot(p[0] - old[0], p[1] - old[1]);
    if (moved > 4) { M.lon -= (p[0] - old[0]) / (M.k * M.flat); M.lat += (p[1] - old[1]) / M.k; M.area = null; draw(); }
  }
  fingers.set(e.pointerId, p);
});
const up = e => { if (!fingers.delete(e.pointerId) || e.type !== "pointerup" || moved > 4) return; const v = cell(...spot(e)); choose(v >= FIRST && v < OUT ? v - FIRST : null, v === 2); };
canvas.addEventListener("pointerup", up);
canvas.addEventListener("pointercancel", up);
canvas.addEventListener("pointerleave", () => $("tip").hidden = true);
canvas.addEventListener("wheel", e => { e.preventDefault(); zoom(Math.exp(-e.deltaY * (e.deltaMode ? .05 : .0016)), ...spot(e)); }, {passive: false});

function against(r, y) {   // our number beside HYDE's, in words
  if (!r.hyde[y]) return Math.max(...r.hyde) ? "so few in HYDE that its number is rounded to 0" : "HYDE has nobody here";
  const q = times(r, y), p = Math.round(100 * Math.abs(q - 1));
  return q >= 2 ? `${(r.people[y] / r.hyde[y]).toFixed(1)} times as many as in HYDE` : q <= .5 ? `HYDE has ${(r.hyde[y] / r.people[y]).toFixed(1)} times as many` : p === 0 ? "the same as in HYDE" : `${p} % ${q > 1 ? "more" : "fewer"} than in HYDE`;
}
function per(r, n) { const d = density(r, n); return r.land > 0 ? `${d < 10 ? d.toFixed(1) : d} per km²` : "no number per km²"; }
function tip(e, p) {
  const v = cell(...p), t = $("tip"), y = S.year;
  t.hidden = v === 0 || v === OUT;
  if (t.hidden) return;
  if (v < FIRST) t.replaceChildren(v === 2 ? "Left empty: the borders of China's old prefectures may not be passed on" : "In none of our regions");
  else {
    const r = R[v - FIRST], [k, near, many] = basis(r, y);
    t.replaceChildren(el("b", {}, r.name), S.view === "hyde" ? `HYDE: ${num(r.hyde[y])} people, ${per(r, r.hyde[y])}` : S.view === "difference" ? against(r, y)
      : S.view === "sure" ? SURE.names[k] + (near ? `. Closest count: ${near}` + (many > 1 ? `, one number for ${many} regions` : "") : "") : `about ${num(r.people[y])} people (${num(r.low[y])} to ${num(r.high[y])}), ${per(r, r.people[y])}`);
  }
  t.style.left = Math.min(e.clientX + 14, innerWidth - 300) + "px"; t.style.top = Math.min(e.clientY + 16, innerHeight - 90) + "px";
}

// ---------------------------------------------------------------- legend, years, views
function legend() {
  const scale = {ours: DENSITY, hyde: DENSITY, difference: RATIO, sure: SURE}[S.view], y = Y[S.year];
  const title = {ours: `People per km² of inhabited land, our map, ${y}`, hyde: `People per km² of inhabited land, HYDE, ${y}` + (y % 100 ? " (between two centuries)" : ""), difference: `Our number beside HYDE's, ${y}`, sure: `What our number rests on, ${y}`}[S.view];
  const note = {ours: null, hyde: "HYDE is the world map used in climate models. It is a comparison, not the truth.", difference: "A difference does not say who is right.", sure: "A count can also be a tax list or a historian's estimate, and one number can cover several regions: click to see."}[S.view];
  const swatch = (c, s) => el("li", {}, el("i", {style: "background:" + c}), s);
  $("legend").replaceChildren(el("b", {}, title + ". "), note ? el("span", {}, note) : "", el("ul", {}, scale.colours.map((c, i) => swatch(c, scale.names[i])),
    swatch(`repeating-linear-gradient(135deg,#a9a9a9 0 1px,${NONE} 1px 5px)`, "China: left empty"), swatch(NONE, "in none of our regions"), S.view === "sure" ? "" : swatch(BLANK, S.view === "difference" ? "HYDE has nobody or almost nobody" : "no inhabited land in HYDE")));
}
function below(view, year) {   // the line under the slider
  const between = year % 100, hyde = "a line of steady growth between HYDE's numbers for the two centuries" + (D.hydeYears.length ? `, not its own ones for ${D.hydeYears.join(", ")}` : "");
  if (view === "hyde") return between ? `Between two centuries: ${hyde}.` : "HYDE's own numbers, added up over our regions.";
  if (!between) return `One of the ${Y.filter(y => y % 100 === 0).length} years that our map works out from the old counts.`;
  return "Between two centuries: steady growth, and in Europe a list of great disasters whose size we took from books. The map did not find them out." + (view === "difference" ? ` HYDE: ${hyde}.` : "");
}
function steady() {   // the texts below the map keep one height, so that the map does not jump from year to year or from view to view
  const view = S.view, tall = (e, states) => { e.style.minHeight = ""; e.style.minHeight = Math.max(...states.map(f => { f(); return e.getBoundingClientRect().height; })) + "px"; };
  tall($("legend"), ["ours", "hyde", "difference", "sure"].map(v => () => { S.view = v; legend(); }));
  tall($("between"), ["ours", "hyde", "difference"].flatMap(v => [1000, 1010].map(y => () => { $("between").textContent = below(v, y); })));
  S.view = view; show();
}
function show() {
  const y = Y[S.year];
  $("year").textContent = y; $("slider").value = S.year; $("slider").setAttribute("aria-valuetext", y);
  $("between").textContent = below(S.view, y);
  document.querySelectorAll("[data-view]").forEach(b => b.setAttribute("aria-pressed", b.dataset.view === S.view));
  legend(); panel(); draw();
}
$("slider").max = Y.length - 1;
$("slider").oninput = e => { S.year = +e.target.value; show(); };
$("ticks").append(...Y.filter(y => y % 100 === 0).map(y => el("span", {}, String(y))));
document.querySelectorAll("[data-view]").forEach(b => b.onclick = () => { S.view = b.dataset.view; show(); });
document.querySelectorAll("[data-area]").forEach(b => b.onclick = () => fit(b.dataset.area));
document.querySelectorAll("[data-zoom]").forEach(b => b.onclick = () => zoom(+b.dataset.zoom));
let timer = null;
function play(on) {
  clearInterval(timer); timer = null;
  $("play").textContent = on ? "❚❚ Stop" : "▶ Play";
  if (!on) return;
  if (S.year === Y.length - 1) S.year = 0;
  show();
  timer = setInterval(() => { S.year++; show(); if (S.year === Y.length - 1) play(false); }, 350);
}
$("play").onclick = () => play(!timer);
$("slider").addEventListener("pointerdown", () => play(false));

// ---------------------------------------------------------------- find a region by name
const label = r => `${r.name} (${r.where})`;
const key = s => s.replace(/ł/g, "l").replace(/ø/g, "o").replace(/đ/g, "d").replace(/ß/g, "ss").normalize("NFD").toLowerCase().replace(/[^a-z0-9]/g, "");
$("names").append(...R.map(r => el("option", {value: label(r)})));
function find(text) {   // like the command line: a region, else a town of today, which stands for its region. Returns [region, town] or a sentence. [null, name]: it is in China
  const q = key(text), all = f => R.map((r, i) => f(r) ? i : -1).filter(i => i >= 0), named = s => s.split(";").some(x => key(x) === q);
  if (D.empty.names.includes(q)) return [null, text.replace(/["\\\\$`]/g, "").trim()];
  for (const f of [r => r.id === text || key(label(r)) === q, r => key(r.name) === q, r => named(r.other)]) {
    const hit = all(f);
    if (hit.length === 1) return [hit[0], null];
    if (hit.length) return "Several regions have this name. Choose one from the list.";
  }
  const t = D.towns.find(t => key(t[0]) === q) || D.towns.find(t => named(t[1]));
  return t ? [t[2], t[0]] : "No region or town of this name on the map.";
}
$("find").onchange = e => {
  if (!key(e.target.value)) return;
  const hit = find(e.target.value);
  if (typeof hit === "string") { e.target.setCustomValidity(hit); e.target.reportValidity(); e.target.setCustomValidity(""); return; }
  if (hit[0] === null) { fit("asia"); return choose(null, true, hit[1]); }
  const r = R[hit[0]], [x, y] = pixel(r.lon, r.lat);
  if (x < 0 || y < 0 || x > W || y > H) fit(r.lon > 85 ? "asia" : "europe");
  choose(hit[0], false, hit[1]);
};
function choose(i, china, town = null) { S.town = town; S.region = i; S.china = china; panel(); draw(); $("panel").scrollTop = 0; }

// ---------------------------------------------------------------- the panel
function chart(r) {
  const w = 364, h = 150, L = 44, B = 22, T = 8, top = Math.max(...r.high, ...r.hyde, 1), unit = 10 ** Math.floor(Math.log10(top)), tick = [1, 2, 5, 10].map(k => k * unit / 5).find(k => top / k <= 4.2) || unit * 2;
  const x = y => L + (y - FROM) / (TO - FROM) * (w - L - 16), v = n => T + (1 - n / top) * (h - T - B), line = a => "M" + a.map((n, i) => `${x(Y[i]).toFixed(1)},${v(n).toFixed(1)}`).join("L");
  const short = n => n >= 1e6 ? n / 1e6 + " m" : n >= 1e3 ? n / 1e3 + " k" : String(n);
  const svg = el("svg", {id: "chart", viewBox: `0 0 ${w} ${h}`, role: "img", "aria-label": `People in ${r.name} from ${FROM} to ${TO}, with range, and HYDE`});
  for (let n = 0; n <= top; n += tick) svg.append(el("line", {x1: L, x2: w - 16, y1: v(n), y2: v(n), stroke: n ? "#e7e7e7" : "#c2c2c2"}), el("text", {x: L - 5, y: v(n) + 4, "text-anchor": "end"}, short(n)));
  for (let y = Math.ceil(FROM / 200) * 200; y <= TO; y += 200) svg.append(el("text", {x: x(y), y: h - 5, "text-anchor": "middle"}, String(y)));
  svg.append(el("path", {d: line(r.high) + "L" + line([...r.low]).slice(1).split("L").reverse().join("L") + "Z", fill: "#cce3fd"}));
  svg.append(el("path", {d: line(r.hyde), fill: "none", stroke: "#e76624", "stroke-width": 2}), el("path", {d: line(r.people), fill: "none", stroke: "#2370cd", "stroke-width": 2}));
  for (const y of new Set(r.counts.filter(c => c[1] !== "rest" && c[0] >= FROM && c[0] <= TO).map(c => c[0]))) svg.append(el("line", {x1: x(y), x2: x(y), y1: h - B, y2: h - B - 7, stroke: INK, "stroke-width": 2}));
  svg.append(el("line", {x1: x(Y[S.year]), x2: x(Y[S.year]), y1: T, y2: h - B, stroke: INK, "stroke-width": 1}), el("circle", {cx: x(Y[S.year]), cy: v(r.people[S.year]), r: 4, fill: "#2370cd", stroke: "#fff", "stroke-width": 2}));
  const near = e => { const b = svg.getBoundingClientRect(), y = FROM + ((e.clientX - b.left) / b.width * w - L) / (w - L - 16) * (TO - FROM); return Y.reduce((k, z, i) => Math.abs(z - y) < Math.abs(Y[k] - y) ? i : k, 0); };
  svg.addEventListener("pointermove", e => {
    const i = near(e), t = $("tip");
    t.replaceChildren(el("b", {}, String(Y[i])), `about ${num(r.people[i])} (${num(r.low[i])} to ${num(r.high[i])}). HYDE: ${num(r.hyde[i])}`);
    t.hidden = false; t.style.left = Math.min(e.clientX + 14, innerWidth - 300) + "px"; t.style.top = Math.min(e.clientY + 16, innerHeight - 70) + "px";
  });
  svg.addEventListener("pointerleave", () => $("tip").hidden = true);
  svg.addEventListener("click", e => { $("tip").hidden = true; S.year = near(e); show(); });
  const key = (c, s) => el("span", {}, el("i", {style: "border-color:" + c}), s);
  return [svg, el("div", {className: "key"}, key("#2370cd", "our map"), el("span", {}, el("i", {style: "border-top:10px solid #cce3fd"}), "its range"), key("#e76624", "HYDE"), "▎ year of an old count")];
}
function counts(r) {
  if (!r.counts.length) return [el("p", {}, "There is no old count of this region in the map.")];
  const src = [...new Set(r.counts.map(c => c[6]))], own = r.counts.filter(c => c[1] !== "rest"), rest = r.counts.filter(c => c[1] === "rest");
  const row = c => el("tr", {}, el("td", {}, String(c[0])), el("td", {}, c[1] === "rest" ? "rest of the country" : c[1], c[2] !== null && c[2] !== 100 ? el("span", {className: "soft"}, ` (${c[2]} % of the region lies in it)`) : null),
    el("td", {className: "n"}, c[3]), el("td", {}, `${c[4]} [${c[5]}] `, el("span", {className: "soft"}, `(${src.indexOf(c[6]) + 1})`)));
  const table = rows => el("table", {}, el("thead", {}, el("tr", {}, el("th", {}, "Year"), el("th", {}, "Old unit"), el("th", {className: "n"}, "Number"), el("th", {}, "What was counted"))), el("tbody", {}, rows.map(row)));
  return [own.length ? el("div", {id: "counts"}, table(own)) : el("p", {}, "No old count names this region."),
    ...(rest.length ? [el("p", {className: "small soft"}, "These counts do not name the region. It lies in what is left of the country's total:"), el("div", {id: "rest"}, table(rest))] : []),
    el("h3", {}, "Sources"), el("ol", {className: "small", id: "sources"}, src.map(k => { const [s, url, licence] = D.sources[k]; return el("li", {}, link(s, url), el("span", {className: "soft"}, ` (${licence})`)); }))];
}
function about() {
  return [el("h3", {}, "About"), el("p", {className: "small"}, "These are estimates, not counts. The range is meant to hold the true number in 8 of 10 cases. The map was made with an AI, and no historian has checked it."),
    el("p", {className: "small"}, "Cite: hidden-census, open map, version " + D.version + ", ", link(REPO, REPO), ", ", link("CC BY-SA 4.0", "https://creativecommons.org/licenses/by-sa/4.0/"), ", and the sources of the counts that matter."),
    el("p", {className: "small"}, "HYDE's numbers: ", link(D.hyde[0], D.hyde[1]), ` (${D.hyde[2]}). Land and sea on this map: HYDE 3.5, `, link("CC BY 3.0", "https://creativecommons.org/licenses/by/3.0/"), "."),
    el("p", {className: "small"}, "Borders of the regions: ", link("Natural Earth", "https://www.naturalearthdata.com/"), ", in England the ", link("Historic County Borders Project", "https://county-borders.co.uk/"), ". Towns of today: ", link("GeoNames", "https://www.geonames.org/"), ", ", link("CC BY 4.0", "https://creativecommons.org/licenses/by/4.0/"), "."),
    el("p", {className: "small soft"}, `This file loads nothing from the internet. Made on ${D.made} with tools/build_viewer.py, commit ${D.commit}.`)];
}
function panel() {
  const p = $("panel"), y = S.year, year = Y[y];
  if (S.china) return p.replaceChildren(el("h2", {}, "China is left empty"),
    ...(S.town ? [el("p", {}, `${S.town} lies in the part of the map that is left empty here.`)] : []),
    el("p", {}, `The open map has numbers for ${D.empty.china} prefectures of China in the borders of 1820, and for ${D.empty.regions - D.empty.china} regions around them (${D.empty.around.join("; ")}). They are not drawn here, because the borders of the old prefectures may not be passed on.`),
    el("p", {}, "The striped area is the land of China and Taiwan in HYDE's grid of countries. It only shows where these regions lie."),
    el("p", {}, "You can ask for a prefecture by name:"), el("p", {}, el("code", {}, `python -m hidden_census people "${S.town || "Hangzhou Fu"}" ${year}`)), ...about());
  if (S.region === null) return p.replaceChildren(el("h2", {}, "Click on a region"),
    el("p", {}, "You get its number, its range, the old counts behind it and their sources."),
    el("p", {}, el("b", {}, "Our map"), " and ", el("b", {}, "HYDE"), " show people per km². ", el("b", {}, "Difference"), " shows where the two disagree. ", el("b", {}, "Rough guesses"), " shows where our number has no old count near it."),
    el("p", {}, "Move the slider through the years, or press Play. Drag the map to move it, and turn the wheel to zoom."),
    el("p", {}, `${num(R.length)} regions are drawn. A number is always for a whole region, town and country together, never for a town alone.`), ...about());
  const r = R[S.region], [k, near, many] = basis(r, y), held = D.held[r.country];
  const hit = r.disasters.map(([i, lost]) => [...D.disasters[i], lost]).sort((a, b) => a[1] - b[1]);
  const old = p.scrollTop;
  p.replaceChildren(
    el("h2", {id: "name"}, r.name), el("div", {className: "soft"}, r.where),
    S.town && S.town !== r.name ? el("p", {id: "town"}, `${S.town} is a town of today in this region. The numbers are for the whole region, not for ${S.town} itself.`) : "",
    el("p", {className: "big", id: "people"}, `about ${num(r.people[y])} people`),
    el("div", {id: "range"}, `in ${year}, range ${num(r.low[y])} to ${num(r.high[y])}`), el("div", {className: "soft"}, r.land > 0 ? `${per(r, r.people[y])} of inhabited land` : "HYDE has no inhabited land here, so there is no number per km²"),
    el("div", {id: "hyde"}, `HYDE: ${num(r.hyde[y])}`, el("span", {className: "soft"}, ` (${against(r, y)}${year % 100 ? "; a line between its two centuries" : ""})`)),
    el("h3", {}, "What it rests on"),
    el("div", {}, el("span", {className: "tag", id: "evidence", style: "border-color:" + SURE.colours[k]}, SURE.names[k])),
    el("div", {id: "closest"}, near ? `Closest count: ${near}` + (near === year ? "" : `, ${Math.abs(near - year)} years away`) + (many > 1 ? `. It covers ${many} regions together. How its people divide among them rests on other counts, HYDE and the land.` : "") : "There is no old count of this region."),
    ...(k > 1 ? [el("p", {}, "Treat this number as a rough guess: a pattern from another time is carried to this year.")] : []),
    ...(year % 100 ? [el("p", {className: "small soft"}, D.between[r.between[Math.min(r.between.length - 1, Math.floor((year - FROM) / 100))]])] : []),
    el("h3", {}, `People from ${FROM} to ${TO}`), ...chart(r),
    el("h3", {}, "Old counts"), ...counts(r),
    ...(hit.length ? [el("h3", {}, "Great disasters here"), el("p", {className: "small soft"}, "We put these in from books, as rough numbers for a whole area. They are not a finding of the map."),
      el("ul", {className: "small", id: "disasters", style: "padding-left:18px;margin:4px 0"}, hit.map(([n, a, b, s, url, lost]) => el("li", {}, `${n}, ${a}${b > a ? " to " + b : ""}: ${lost} % lost on the map. `, el("span", {className: "soft"}, link(s, url)))))] : []),
    el("h3", {}, "Read it correctly"), el("p", {className: "small"}, r.whole), el("p", {className: "small"}, "The range is meant to hold the true number in 8 of 10 cases. " + (held ? `On hidden counts of this country it held ${held} %.` : "It was not tested in this country.")),
    el("p", {className: "small"}, "The same on the command line: ", el("code", {}, `python -m hidden_census people ${/\s/.test(r.id) ? `"${r.id}"` : r.id} ${year}`)), ...about());
  p.scrollTop = old;
}
steady();
let wide = innerWidth;
addEventListener("resize", () => { if (innerWidth !== wide) { wide = innerWidth; steady(); } });
</script>
</body>
</html>
"""


def main() -> None:
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "--land":
        return write_land(Path(a[1]))
    if len(a) != 1 or not re.search(r"\.html$", a[0]):
        raise SystemExit(__doc__)
    d = data()
    n = compare(d)
    t = page(d)
    Path(a[0]).write_text(t, encoding="utf-8")
    print(f"{len(d['regions']):,} regions, {len(YEARS)} years, {len(t.encode()) / 1e6:.1f} MB in {a[0]}. {n} answers compared with people(): all the same.")


if __name__ == "__main__":
    main()
