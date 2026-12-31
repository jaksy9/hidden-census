"""The open map in HYDE's files, side by side with HYDE. Reads the finished files of tools/build_hyde_format.py.

    python research/hyde_format/compare.py HYDE OUT ATLAS

HYDE and OUT: the two folders of tools/build_hyde_format.py. ATLAS: a folder with "HALC 1500.gpkg" and "Landscape 1500.gpkg" of the
Historical Atlas of the Low Countries, https://doi.org/10.34894/BTKFHV. Needs scipy, shapely and matplotlib.
Writes totals.csv, moved.csv, low_countries_1470.csv, map_1600.png and east_asia_1600.png into research/hyde_format/.
"""
import sqlite3
import sys
import zipfile
from multiprocessing import Pool
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shapely
from matplotlib.colors import BoundaryNorm, ListedColormap, LogNorm

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
YEARS = range(1000, 1801, 100)
ASIA = ["Japan", "Korea", "Mongolia"]
LEVELS = [0, .5, .67, .8, 1.25, 1.5, 2, 1e9]
COLOURS = ["#8c510a", "#d08b3a", "#ecd2a4", "#f2f2f2", "#b5d8e8", "#4a98c4", "#0b4f7d"]
NAMES = ["less than half", "0.5 to 0.67", "0.67 to 0.8", "0.8 to 1.25", "1.25 to 1.5", "1.5 to 2", "more than twice"]
OURS, HYDES = "#0b4f7d", "#b0530a"


def grid(folder: Path, name: str, member: str) -> np.ndarray:
    b = zipfile.ZipFile(folder / name).read(member)
    p = 0
    for _ in range(6):
        p = b.index(b"\n", p) + 1
    return np.fromstring(b[p:].decode(), sep=" ").reshape(2160, 4320)


def popc(job) -> np.ndarray:
    folder, y = job
    return np.maximum(grid(folder, f"{y}AD_pop.zip", f"popc_{y}AD.asc"), 0)


def wrong(a, b) -> float:
    """% of the people who would have to move to make b like a. A difference of the totals does not count."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    return 50 * np.abs(a / a.sum() - b / b.sum()).sum()


def shapes(f: Path, column: str) -> tuple[list, np.ndarray]:
    c = sqlite3.connect(f"file:{f}?mode=ro", uri=True)
    q = c.execute(f'select geom, {column} from "{c.execute("select table_name from gpkg_contents").fetchone()[0]}"').fetchall()
    head = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}   # length of the box in the head of a GeoPackage shape
    return [k for _, k in q], shapely.make_valid(shapely.from_wkb([b[8 + head[(b[3] >> 1) & 7]:] for b, _ in q]))


def low_countries(ours, hyde, region, atlas: Path) -> pd.DataFrame:
    """How far are the cells of both maps from the places that were counted around 1470? The same way as in research/map_1470:
    12 x 12 points in every cell, and both maps for 1470 are .3 of 1400 and .7 of 1500."""
    m = pd.read_csv(ROOT / "research" / "map_1470" / "map_1470.csv", keep_default_na=False)
    m = m[m.source.isin(["list", "town list"])].reset_index(drop=True)   # the other places were filled from their neighbours or from a district
    ids, outline = shapes(atlas / "HALC 1500.gpkg", "SHORT_ID")
    code = {p: k for k, x in enumerate(ids) for p in x.split(";")}   # some outlines of the atlas have several codes
    parts = [sorted({code[p] for p in r.split(";") if p != "..."}) for r in m.places]   # three areas name only the first 60 of their codes
    row = np.full(len(ids), -1)
    for k, x in enumerate(parts):
        row[x] = k
    s, n, w, e, k = 48.5, 54., 1., 8.5, 12
    st = 1 / 12 / k
    lo, la = (x.ravel() for x in np.meshgrid(np.arange(w + st / 2, e, st), np.arange(s + st / 2, n, st)))
    pts = shapely.points(lo, la)
    tree, own = shapely.STRtree(pts), np.full(len(pts), -1)
    j, i = tree.query(outline, predicate="contains")
    own[i] = j
    kinds, land = shapes(atlas / "Landscape 1500.gpkg", "LANDSCAPE")
    kind = np.zeros(len(pts), int)
    j, i = tree.query(land, predicate="contains")
    kind[i] = np.array(kinds)[j]
    dry = (own >= 0) & (kind != 9)
    cell = ((90 - la) * 12).astype(int) * 4320 + ((lo + 180) * 12).astype(int)
    count = np.bincount(cell[dry], minlength=2160 * 4320)
    area = np.where(own >= 0, row[own], -1)
    points = np.bincount(area[dry & (area >= 0)], minlength=len(m))
    people = np.where(dry & (area >= 0), (m.people.values / np.maximum(points, 1))[area], 0)
    # an area so small that no point lies in it, mostly towns: its people go to the nearest point on dry land
    small = np.flatnonzero(points == 0)
    centre = shapely.centroid([shapely.union_all(outline[parts[k]]) for k in small])
    ground = np.flatnonzero(dry)
    near = ground[shapely.STRtree(pts[ground]).nearest(centre)]
    print(f"Low Countries around 1470: {len(m):,} counted areas with {m.people.sum() / 1e6:.2f} million people, {len(small):,} of them smaller than the points, at most {shapely.distance(centre, pts[near]).max() * 111:.1f} km from the next one")
    np.add.at(people, near, m.people.values[small])
    use = dry & (area >= 0)
    use[near] = True
    people = people[use]
    a, h = (x.ravel()[cell[use]] / count[cell[use]] for x in (.3 * ours[1400] + .7 * ours[1500], .3 * hyde[1400] + .7 * hyde[1500]))
    r = region.ravel()[cell[use]]
    d = pd.DataFrame(dict(cell=cell[use], block=(la[use] // .25).astype(int) * 1000 + (lo[use] // .4).astype(int), region=r, counted=people, ours=a, hyde=h))[r > 0]
    even = d.groupby("region").counted.transform("sum") / d.groupby("region").counted.transform("size")
    rows = []
    for unit, what in (("cell", "cells of 5 arc minutes"), ("block", "blocks of 28 km"), ("region", "our regions")):
        t = d.groupby(unit)[["counted", "ours", "hyde"]].sum()
        rows.append(("where they live", what, len(t), wrong(t.counted, t.ours), wrong(t.counted, t.hyde), np.nan))
    k = d.assign(even=even, **{c: d[c] * (d.groupby("region").counted.transform("sum") / d.groupby("region")[c].transform("sum")) for c in ("ours", "hyde")})
    for unit, what in (("cell", "cells of 5 arc minutes"), ("block", "blocks of 28 km")):   # every region gets the counted people, only the pattern inside is left
        t = k.groupby(["region", unit])[["counted", "ours", "hyde", "even"]].sum()
        rows.append(("only the pattern inside our regions", what, len(t), wrong(t.counted, t.ours), wrong(t.counted, t.hyde), wrong(t.counted, t.even)))
    print(f"In our regions: {d.counted.sum() / 1e6:.2f} million counted, on the same land {d.ours.sum() / 1e6:.2f} ours, {d.hyde.sum() / 1e6:.2f} HYDE")
    return pd.DataFrame(rows, columns=["compared", "in", "units", "ours", "hyde", "even_inside_regions"])


def three_maps(f, places, ours, hyde, region, n, land, box) -> None:
    """People per km2 on both maps, and how many times HYDE's people our regions have. box: first and last row and column of the grid."""
    top, bottom, left, right = box
    ext = [left / 12 - 180, right / 12 - 180, 90 - bottom / 12, 90 - top / 12]
    box = np.s_[top:bottom, left:right]
    reg, km2 = region[box], land[box]
    ax = {k: f.add_axes(p) for k, p in places.items()}
    density = plt.get_cmap("viridis").copy()
    for k, x, title in (("a", ours, "The open map in HYDE's files, 1600"), ("b", hyde, "HYDE 3.5, 1600")):
        with np.errstate(divide="ignore", invalid="ignore"):
            d = np.where(reg > 0, x[1600][box] / km2, np.nan)
        im = ax[k].imshow(np.clip(d, .1, None), extent=ext, norm=LogNorm(.1, 100), cmap=density, interpolation="nearest")
        ax[k].set_title(title)
    c = f.colorbar(im, cax=ax["bar"], extend="both", ticks=[.1, 1, 10, 100])
    c.ax.set_yticklabels(["0.1", "1", "10", "100"])
    c.set_label("People per km²")
    a, b = (np.bincount(region[region > 0], x[1600][region > 0], n + 1) for x in (ours, hyde))
    with np.errstate(divide="ignore", invalid="ignore"):
        q = np.where(b > 0, a / b, np.inf)
    shown = np.where(reg > 0, q[np.maximum(reg, 0)], np.nan)
    ax["c"].imshow(shown, extent=ext, cmap=ListedColormap(COLOURS), norm=BoundaryNorm(LEVELS, len(COLOURS)), interpolation="nearest")
    ax["c"].set_title("People of a region: ours divided by HYDE's, 1600")
    for k in "abc":
        ax[k].set_aspect(1 / np.cos(np.radians((ext[2] + ext[3]) / 2)))
        other = np.where((reg == 0), 1., np.nan)
        ax[k].imshow(other, extent=ext, cmap=ListedColormap(["#d0d0d0"]), interpolation="nearest", aspect=ax[k].get_aspect())
        ax[k].set_xticks([]), ax[k].set_yticks([])
        ax[k].spines[:].set_visible(False)
    handles = [plt.Rectangle((0, 0), 1, 1, fc=k, ec="#888888", lw=.5) for k in COLOURS]
    ax["c"].legend(handles + [plt.Rectangle((0, 0), 1, 1, fc="#d0d0d0")], NAMES + ["HYDE's own number in both"], loc="upper center", bbox_to_anchor=(.5, .0), ncols=3, frameon=False, handlelength=1.2, columnspacing=1.2)


def draw(ours, hyde, region, n, land, totals) -> None:
    plt.rcParams.update({"font.size": 11, "axes.titlesize": 11, "axes.labelsize": 10, "xtick.labelsize": 9, "ytick.labelsize": 9, "legend.fontsize": 9, "axes.titlelocation": "left",
                         "axes.spines.top": False, "axes.spines.right": False, "font.family": "DejaVu Sans"})
    places = dict(a=(.01, .555, .435, .4), b=(.475, .555, .435, .4), c=(.01, .105, .435, .4), bar=(.925, .59, .013, .33))
    f = plt.figure(figsize=(11.4, 9))
    three_maps(f, places, ours, hyde, region, n, land, (215, 672, 1850, 2890))   # 72 N to 34 N, 25.8 W to 60.8 E
    t = totals[(totals.year == 1600) & ~totals.country.isin(ASIA)].sort_values("people").reset_index(drop=True)
    d = f.add_axes((.675, .075, .31, .43))
    d.hlines(t.index, t.low / 1e6, t.high / 1e6, color=OURS, lw=2, alpha=.45, label="range of our number")
    d.plot(t.people / 1e6, t.index, "o", color=OURS, ms=5, label="open map")
    d.plot(t.hyde_in_the_same_cells / 1e6, t.index, "D", mfc="none", mec=HYDES, ms=5.5, mew=1.3, label="HYDE, the same cells")
    d.set_xscale("log")
    d.set_xticks([.01, .1, 1, 10], ["0.01", "0.1", "1", "10"])
    d.set_yticks(t.index, t.country)
    d.set_ylim(-.7, len(t) - .3)
    d.grid(axis="x", color="#e4e4e4", lw=.7)
    d.set_axisbelow(True)
    d.set_xlabel("Million people in 1600")
    d.set_title("Totals by country, 1600")
    d.legend(frameon=False, loc="upper left")
    f.savefig(HERE / "map_1600.png", dpi=150)

    f = plt.figure(figsize=(11.4, 7))
    places = dict(a=(.01, .58, .435, .36), b=(.475, .58, .435, .36), c=(.01, .16, .435, .36), bar=(.925, .59, .013, .34))
    three_maps(f, places, ours, hyde, region, n, land, (444, 720, 3200, 3920))   # 53 N to 30 N, 86.7 E to 146.7 E
    d = f.add_axes((.55, .07, .435, .43))
    t = totals[totals.country == "Korea"]
    d.fill_between(t.year, t.low / 1e6, t.high / 1e6, color=OURS, alpha=.18, lw=0, label="range of our number")
    d.plot(t.year, t.people / 1e6, "o-", color=OURS, ms=5, label="open map")
    d.plot(t.year, t.hyde_in_the_same_cells / 1e6, "D--", color=HYDES, mfc="none", ms=5.5, mew=1.3, label="HYDE, the same cells")
    c = pd.read_csv(ROOT / "open_map" / "counts.csv")
    c = c[(c.country == "Korea") & (c.year > 1600)].groupby("year").number.sum() / 1e3   # the registers after 1600 are in thousands
    d.plot(c.index, c, "x", color="#444444", ms=6, mew=1.5, label="people in the registers of the time")
    d.set_ylim(0, 20)
    d.set_yticks(range(0, 21, 5))
    d.set_xticks(YEARS)
    d.grid(axis="y", color="#e4e4e4", lw=.7)
    d.set_axisbelow(True)
    d.set_ylabel("Million people")
    d.set_title("Total of Korea, 1000 to 1800")
    d.legend(frameon=False, loc="upper left")
    f.savefig(HERE / "east_asia_1600.png", dpi=150)


def main(hyde_folder: Path, out: Path, atlas: Path) -> None:
    with Pool(4) as pool:
        x = pool.map(popc, [(f, y) for f in (out / "baseline", hyde_folder) for y in YEARS], chunksize=1)
    ours, hyde = dict(zip(YEARS, x[:9])), dict(zip(YEARS, x[9:]))
    region = grid(out, "cells.zip", "region.asc").astype(int)
    key = pd.read_csv(zipfile.ZipFile(out / "cells.zip").open("regions.csv"), keep_default_na=False)
    known = pd.read_csv(ROOT / "open_map" / "countries.csv").set_index(["country", "year"])
    m = region > 0
    sums = lambda v: np.bincount(region[m], v[m], len(key) + 1)[1:]
    asia = key.country.isin(ASIA).values
    parts = {"Europe": ~asia, **{c: (key.country == c).values for c in ASIA}}
    totals, moved = [], []
    for y in YEARS:
        a, b = sums(ours[y]), sums(hyde[y])
        for c, d in key.groupby("country"):
            k = known.loc[(c, y)]
            totals.append((c, y, round(a[d.index].sum()), int(k.low), int(k.high), round(b[d.index].sum())))
        for part, i in parts.items():
            w = m & i[np.maximum(region - 1, 0)]
            moved.append((part, y, a[i].sum() / 1e6, b[i].sum() / 1e6, wrong(b[i], a[i]), wrong(hyde[y][w], ours[y][w])))
    totals = pd.DataFrame(totals, columns=["country", "year", "people", "low", "high", "hyde_in_the_same_cells"])
    totals.to_csv(HERE / "totals.csv", index=False, lineterminator="\n")
    moved = pd.DataFrame(sorted(moved, key=lambda x: list(parts).index(x[0])), columns=["where", "year", "million_ours", "million_hyde", "percent_in_another_region", "percent_in_another_cell"]).round(2)
    moved.to_csv(HERE / "moved.csv", index=False, lineterminator="\n")
    print(moved.to_string(index=False))
    t = low_countries(ours, hyde, region, atlas).round(1)
    t.to_csv(HERE / "low_countries_1470.csv", index=False, lineterminator="\n")
    print(t.to_string(index=False))
    out_ = totals[(totals.hyde_in_the_same_cells < totals.low) | (totals.hyde_in_the_same_cells > totals.high)]
    print(f"HYDE lies outside our range of the country in {len(out_)} of {len(totals)} cases:", out_.groupby("country").year.apply(list).to_dict())
    draw(ours, hyde, region, len(key), grid(hyde_folder, "general_files.zip", "general_files/maxln_cr.asc"), totals)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    main(*map(Path, sys.argv[1:]))
