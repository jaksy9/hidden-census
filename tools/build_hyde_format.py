"""Writes the open map in HYDE's own files: people per cell (popc) and per km2 (popd), every hundred years from 1000 to 1800.

    python tools/build_hyde_format.py HYDE OUT

HYDE: a folder with 1000AD_pop.zip, 1100AD_pop.zip ... 1800AD_pop.zip and general_files.zip of HYDE 3.5 (baseline), not unpacked,
      from https://public.yoda.uu.nl/geo/UU01/F45D44.html
OUT:  a new or empty folder. It gets the folders baseline, lower and upper with files named like HYDE's, the grids that say what each
      cell is, a readme, and in OUT/release the same packed for a release on GitHub (together about 1.3 GB)

Europe, Japan, Korea and Mongolia are the open map: every region whose cells are in open_map/cells.csv.gz. China is not, because its old borders
may not be passed on. Every other cell keeps the characters that stand in HYDE's file. Plan: docs/plan-hyde-format.md.
Needs scipy and openpyxl. Afterwards run tools/check_hyde_format.py, which reads the finished files again.
"""
import hashlib
import io
import re
import subprocess
import sys
import zipfile
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hidden_census import __version__, openmap as om  # noqa: E402

YEARS = range(1000, 1801, 100)
SHAPE = (2160, 4320)
SEA = -9999
RIM = 5   # cells. With 3, parts of Orkney and of Åland stay out; with 6 Jersey would come in and with 9 the Isle of Man, which are not on our map
FOLDERS = {"baseline": "people", "lower": "low", "upper": "high"}
# CRC-32 of HYDE's maps, version 3.5, baseline: popc and popd of every year. So a wrong year or another version is noticed
HYDE_35 = {1000: (0x259cf0fa, 0x2f6b457e), 1100: (0x72fc9ee9, 0x96c04bcd), 1200: (0x17f7aed3, 0xeae51a1e), 1300: (0xbc8a0dd2, 0x995058fc), 1400: (0xa936078f, 0x177bc90e),
           1500: (0x1767b60e, 0xbd98b3ea), 1600: (0xad3176da, 0x55617815), 1700: (0x9bb1b812, 0x407ec7c7), 1800: (0x0307e8a8, 0x4836a43d)}
CHINA = 156   # in HYDE's grid iso_cr
GENERAL = {"maxln_cr": 0xa8bb101c, "iso_cr": 0xbd491cff}
HEAD = b"ncols 4320\nnrows 2160\nxllcorner -180.0\nyllcorner -90.0\ncellsize 0.0833333\nNODATA_value -9999.0\n"


def split(b: bytes) -> tuple[bytes, bytes]:
    """The six lines of the head, and the rest."""
    p = 0
    for _ in range(6):
        p = b.index(b"\n", p) + 1
    return b[:p], b[p:]


def numbers(body: bytes) -> np.ndarray:
    return np.fromstring(body.decode(), sep=" ").reshape(SHAPE)


def member(folder: Path, name: str, inside: str) -> bytes:
    return zipfile.ZipFile(folder / name).read(inside)


def other_version(folder: Path) -> list[str]:
    """The maps in this folder that are missing or not those of HYDE 3.5, baseline."""
    want = {(f"{y}AD_pop.zip", f"{k}_{y}AD.asc"): c for y in YEARS for k, c in zip(("popc", "popd"), HYDE_35[y])}
    want |= {("general_files.zip", f"general_files/{k}.asc"): c for k, c in GENERAL.items()}
    bad = []
    for (name, inside), crc in want.items():
        try:
            if zipfile.ZipFile(folder / name).getinfo(inside).CRC != crc:
                bad.append(f"{inside} in {name} is not that of HYDE 3.5, baseline")
        except (OSError, KeyError, zipfile.BadZipFile):
            bad.append(f"{inside} in {name} is missing")
    return bad


def place(cells: np.ndarray, sea: np.ndarray, country: np.ndarray, rim: int = RIM) -> tuple[np.ndarray, np.ndarray]:
    """Number of our region for every cell, -1 where HYDE's number stays; and which cells were given to the nearest region.

    HYDE has people in cells on coasts and between our regions that lie in none of them. Left alone, they would count twice.
    So a piece of such land goes to the nearest region if no cell of it is more than `rim` cells away. A piece that goes on
    beyond the edge of our map stays HYDE's. Pieces end at the borders of HYDE's own countries, otherwise Samos belongs to Turkey.
    """
    from scipy.ndimage import distance_transform_edt, label, maximum
    g = np.where(sea, -1, cells)
    free = (g < 0) & ~sea
    d, (i, j) = distance_transform_edt(g < 0, return_indices=True)
    given = np.zeros_like(free)
    for c in np.unique(country[free & (d <= rim)]):
        piece, n = label(free & (country == c), np.ones((3, 3)))
        given |= (piece > 0) & (maximum(d, piece, np.arange(n + 1))[piece] <= rim)
    g[given] = g[i[given], j[given]]
    return g, given


def hosts(cells: np.ndarray, g: np.ndarray, n: int) -> np.ndarray:
    """For every region the region whose cells hold its people: itself, or the nearest one if all of its own cells are sea in HYDE."""
    to = np.arange(n)
    for r in np.flatnonzero(np.bincount(g[g >= 0], minlength=n) == 0):
        own, land = np.argwhere(cells == r), np.argwhere(g >= 0)
        assert len(own), r
        away = np.min([np.hypot((land[:, 0] - a), (land[:, 1] - b) * np.cos(np.radians(90 - (a + .5) / 12))) for a, b in own], axis=0)
        to[r] = g[tuple(land[away.argmin()])]
    return to


def shares(f: np.ndarray, n: int, land: np.ndarray, hyde_1800: np.ndarray, hyde: np.ndarray) -> np.ndarray:
    """Share of its region for every cell. The rule of research/atlas/grid.py: mostly even over the land where HYDE has people
    in 1800, more like HYDE where a region is large. f: region of every cell, land: km2 of land that HYDE allows for people."""
    s = lambda v: np.bincount(f, v, n)[f]
    lived = land * (hyde_1800 > 0)
    lived = np.where(s(lived) == 0, land, lived)
    km2, people = s(lived), s(hyde)
    w = np.clip(.2 + .6 * (np.log10(np.maximum(km2, 1)) - 4), .1, .8)
    even = lived / km2
    return np.where(people > 0, (1 - w) * even + w * hyde / np.where(people > 0, people, 1), even)


def put(body: bytes, where: np.ndarray, values: np.ndarray) -> bytes:
    """The same text with other numbers in some cells. Everything else keeps its characters."""
    lines = body.split(b"\n")
    v = np.zeros(where.shape)
    v[where] = values
    for r in np.flatnonzero(where.any(1)):
        t = lines[r].split(b" ")
        assert len(t) == where.shape[1]
        for c in np.flatnonzero(where[r]):
            t[c] = repr(float(v[r, c])).encode()
        lines[r] = b" ".join(t)
    return b"\n".join(lines)


def pack(path: Path, files: dict[str, bytes | Path], how=zipfile.ZIP_DEFLATED) -> None:
    """A zip that is the same every time: with the day of the map's version instead of the time of the clock."""
    day = tuple(int(x) for x in __version__.split(".")[:3]) + (0, 0, 0)
    with zipfile.ZipFile(path, "w") as z:
        for name, b in files.items():
            i = zipfile.ZipInfo(name, day)
            i.compress_type, i.external_attr = how, 0o644 << 16
            z.writestr(i, b if isinstance(b, bytes) else b.read_bytes())


def regions() -> pd.DataFrame:
    """The regions whose cells everybody may have: all but those of China."""
    r = om.table("regions")
    return r[r.region_id.isin(om.table("cells").region_id)].reset_index(drop=True)


def together(ids: list[str], year: int) -> tuple[float, float, float]:
    """People, low and high of one region, or of several that share cells. Ranges are never added up, see AGENTS.md."""
    e = om.table("estimates")
    e = e[(e.year == year) & e.region_id.isin(ids)]
    assert len(e) == len(ids)
    if len(ids) == 1:
        return tuple(float(e[c].iloc[0]) for c in ("people", "low", "high"))
    a = om.area(ids, year)
    return float(e.people.sum()), float(a["low"]), float(a["high"])


def one_year(job) -> tuple[str, np.ndarray]:
    """Writes the files of one year. Gives back a line for the screen, and HYDE's people in the cells of every region."""
    y, hyde, out, g, to, land, h1800, ids = job
    name, m = f"{y}AD_pop.zip", g >= 0
    text = {k: split(member(hyde, name, f"{k}_{y}AD.asc")) for k in ("popc", "popd")}
    assert all(head == HEAD for head, _ in text.values()), f"{name}: the head of the file is not HYDE's"
    h = numbers(text["popc"][1])
    assert np.array_equal(h == SEA, h1800 == SEA), f"{name}: other land and sea than in 1800"
    f, n = g[m], len(ids)
    s = shares(f, n, land[m], h1800[m], h[m])
    e = np.zeros((n, 3))
    for r in np.unique(to):
        e[r] = together([ids[k] for k in np.flatnonzero(to == r)], y)
    assert (e[:, 1] <= e[:, 0]).all() and (e[:, 0] <= e[:, 2]).all(), y
    for k, folder in enumerate(FOLDERS):
        v = np.round(s * e[f, k], 6)
        with np.errstate(invalid="ignore", divide="ignore"):
            d = np.where(land[m] > 0, v / land[m], 0)   # HYDE's popd is its popc divided by maxln_cr, to the last digit
        pack(out / folder / name, {f"popc_{y}AD.asc": HEAD + put(text["popc"][1], m, v), f"popd_{y}AD.asc": HEAD + put(text["popd"][1], m, d)})
    return f"{y}: {h[m].sum() / 1e6:.2f} million people of HYDE in {m.sum():,} cells replaced by {e[:, 0].sum() / 1e6:.2f} million", np.bincount(f, h[m], n)


def commit() -> str:
    run = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    return (run("rev-parse", "HEAD") or "unknown") + (" with changes that are not committed" if run("status", "--porcelain") else "")


README = """hidden-census: the open map in HYDE's own file format
Version {version} of the open map, {years}
https://github.com/jaksy9/hidden-census


WHAT THIS IS
Three folders, baseline, lower and upper. Each holds nine files with the names, the grid (5 arc minutes), the units
and the format of HYDE 3.5: popc_1600AD.asc (people per cell) and popd_1600AD.asc (people per km2 of land) in
1600AD_pop.zip, and so on. A program that reads these two maps of HYDE only needs another folder.

  baseline  our best number
  lower     the low end of the range of every region
  upper     the high end of the range of every region

Ours are Europe from Iceland to the Urals, Japan, Korea and Mongolia: {n:,} regions. EVERYTHING ELSE IS HYDE 3.5
(baseline), UNCHANGED, also China, because the old borders behind our numbers there may not be passed on. ({chinese} cells of
our regions in Korea and Mongolia count as China in HYDE. They are ours.) In and near Europe these are HYDE's: Turkey
except for its north-west, Russia east of 60 degrees east and south of about 45.5 degrees north, Cyprus, the Canary
Islands, Madeira, the Isle of Man and Jersey. HYDE's numbers are the same in all three folders: there they are no range.


PLEASE READ BEFORE YOU USE IT
1. These are estimates, not counts. The range of a region is meant to hold the true number in 8 of 10 cases. For Russia,
   Hungary and Poland the ranges are too narrow.
2. NEVER ADD UP THE CELLS OF lower OR upper OVER SEVERAL REGIONS. The misses of single regions partly cancel out, so
   the sum is far too wide. For France in 1600 the cells give {fr[0]:.1f} to {fr[1]:.1f} million, the right range is {fr[2]:.1f} to {fr[3]:.1f}
   million. Ask the map instead: python -m hidden_census area France 1600
3. A SINGLE CELL IS A GUESS, only the region rests on old counts. Inside a region the people are spread mostly evenly
   over the land where HYDE has people in 1800, and more like HYDE where a region is large. There are no towns.
4. Many regions have no count near the year, above all before 1500. The column "evidence" in open_map/estimates.csv
   says what a number rests on.
5. KOREA HAS {korea[0]:.1f} TO {korea[1]:.1f} TIMES THE PEOPLE OF HYDE in baseline, depending on the century. In 1700 it is {korea[2]:.1f} million
   here and {korea[3]:.1f} million in HYDE. HYDE's number is close to the registers of the time ({korea[4]:.1f} million people in 1678,
   {korea[5]:.1f} million in 1717), but these left many people out. From 1400 on, our total is the estimate of Kwon and Shin
   (1977; in 1800 it is theirs of 1790), and its range is wide. Before 1400 it is a rough guess. Our tests speak for
   where the people lived, not for this total.
6. MONGOLIA HAS HYDE'S OWN TOTAL in baseline, rounded. It is one region without any old count. Only its people are
   spread a little more evenly than in HYDE.
7. The map was made with an AI, and no historian has checked it.


WHICH CELL IS WHOSE: cells.zip
  source.asc      1 = our number, 2 = HYDE's number, -9999 = sea
  region.asc      number of our region, 0 = HYDE's number, -9999 = sea
  regions.csv     the region of every number: region_id as in open_map/regions.csv, name, country, how many cells
  edge_cells.csv  every cell where our regions and HYDE's land do not fit together, see below
With baseline and region.asc, the people of the cells of a region add up to open_map/estimates.csv.
{merged} are sea in HYDE. Their people are in the cells
of {host}, the column people_in says so. For the three together, low and high are the range of their sum.
HYDE has land on coasts and between our regions that lies in none of them. {given:,} such cells went to the nearest region.
In China and beyond the edge of our map (Russia, Turkey, Kazakhstan, Morocco) the cells keep HYDE's number.


NOT IN HERE
Towns and countryside (urbc, rurc, uopp), farmland, and the years between the centuries. A program that needs these files
of HYDE will not find them. general_files.zip with the area of the cells is on HYDE's own page.


LICENCE
Our cells: CC BY-SA 4.0. Name both, hidden-census and HYDE, because the way the people of a region are spread over its
cells uses HYDE's land and people.
All other cells: HYDE 3.5, CC BY 3.0 (readme of its files; CC BY 4.0 in the record of its DOI). Name HYDE.
  hidden-census, open map, version {version}, https://github.com/jaksy9/hidden-census
  HYDE 3.5: Klein Goldewijk, K., A. Beusen, M. Vander Linden, J. Doelman, 2025. Holocene anthropogenic land-use
  reconstructions; HYDE 3.5, Earth System Science Data (in prep). Data: https://doi.org/10.24416/UU01-F45D44
What we changed in HYDE's files: the numbers of the cells with 1 in source.asc. HYDE's makers have not seen or approved it.


MADE WITH
tools/build_hyde_format.py of the repository, commit {commit}
"""


def main(hyde: Path, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise SystemExit(f"{out} is not empty")
    if bad := other_version(hyde):
        raise SystemExit("\n".join(bad))
    for f in (*FOLDERS, "release"):
        (out / f).mkdir()
    names = pd.read_excel(io.BytesIO(member(hyde, "general_files.zip", "HYDE_country_codes.xlsx")), usecols=[0, 1])
    names = {**dict(zip(names.iloc[:, 0], names.iloc[:, 1].astype(str).str.strip())), 826: "United Kingdom"}
    reg = regions()
    ids, n = list(reg.region_id), len(reg)
    cells, number = np.full(SHAPE, -1), {r: i for i, r in enumerate(ids)}
    for r in om.table("cells").itertuples():
        cells[r.row, r.first_col:r.last_col + 1] = number.get(r.region_id, -1)
    general = lambda x: numbers(split(member(hyde, "general_files.zip", f"general_files/{x}.asc"))[1])
    land, country, h1800 = general("maxln_cr"), general("iso_cr"), numbers(split(member(hyde, "1800AD_pop.zip", "popc_1800AD.asc"))[1])
    sea = h1800 == SEA
    g, given = place(cells, sea, country)
    to = hosts(cells, g, n)
    m = g >= 0
    print(f"{n} regions on {m.sum():,} cells, {given.sum():,} of them given to the nearest region. Sea in HYDE:", {ids[r]: ids[to[r]] for r in np.flatnonzero(to != np.arange(n))})

    theirs = {}
    with Pool(4) as pool:
        for y, (x, theirs[y]) in zip(YEARS, pool.imap(one_year, [(y, hyde, out, g, to, land, h1800, ids) for y in YEARS])):
            print(x, flush=True)

    grid = lambda a: HEAD + b"\n".join(b" ".join(b"%d" % v for v in r) for r in a.tolist()) + b"\n"
    key = pd.DataFrame(dict(number=np.arange(1, n + 1), region_id=ids, region=reg.region, country=reg.country, state_today=reg.state_today,
                            cells=np.bincount(g[m], minlength=n), people_in=[ids[k] for k in to]))
    from scipy.ndimage import distance_transform_edt
    near = ~m & ~sea & (distance_transform_edt(~(m & ~given)) <= RIM)
    edge = given | near
    r, c = np.nonzero(edge)
    lines = pd.DataFrame(dict(row=r, col=c, lat=(90 - (r + .5) / 12).round(4), lon=((c + .5) / 12 - 180).round(4), hyde_country=[names.get(int(k), int(k)) for k in country[edge]],
                              what=np.where(given[edge], "given to the nearest region", "near our map, left to HYDE"),
                              region_id=[ids[k] if k >= 0 else "" for k in g[edge]], hyde_people_1800=h1800[edge].round(1)))
    table = lambda d: d.to_csv(index=False, lineterminator="\n").encode()
    pack(out / "cells.zip", {"source.asc": grid(np.where(sea, SEA, np.where(m, 1, 2))), "region.asc": grid(np.where(sea, SEA, g + 1)),
                             "regions.csv": table(key), "edge_cells.csv": table(lines)})

    e = om.table("estimates")
    fr = e[(e.year == 1600) & (e.country == "France")]
    a = om.area("France", 1600)
    lost = np.flatnonzero(to != np.arange(n))
    assert len({to[k] for k in lost}) == 1
    k, c = (reg.country == "Korea").values, om.table("counts")
    many, few = (pd.Series(x) / 1e6 for x in (e[e.country == "Korea"].groupby("year").people.sum(), {y: v[k].sum() for y, v in theirs.items()}))
    listed = c[c.country == "Korea"].groupby("year").number.sum() / 1e3   # these registers are in thousands
    korea = [(many / few).min(), (many / few).max(), many[1700], few[1700], listed[1678], listed[1717]]
    text = README.format(version=__version__, years=f"{YEARS[0]} to {YEARS[-1]}", n=n, fr=[fr.low.sum() / 1e6, fr.high.sum() / 1e6, a["low"] / 1e6, a["high"] / 1e6],
                         merged="The regions " + " and ".join(f"{reg.region[k]} ({reg.country[k]})" for k in lost), host=reg.region[to[lost[0]]], given=int(given.sum()), korea=korea, chinese=int((m & (country == CHINA)).sum()), commit=commit())
    (out / "README.txt").write_text(text, encoding="utf-8")

    # for the release: files there have no folders, so one archive for each folder
    rel = out / "release"
    for folder in FOLDERS:
        pack(rel / f"{folder}.zip", {"README.txt": out / "README.txt", **{f"{folder}/{y}AD_pop.zip": out / folder / f"{y}AD_pop.zip" for y in YEARS}}, zipfile.ZIP_STORED)
    for f in ("README.txt", "cells.zip"):
        (rel / f).write_bytes((out / f).read_bytes())
    sums = [f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}" for f in sorted(rel.iterdir())]
    (rel / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n")
    print("\n".join(sums))
    print(f"{sum(f.stat().st_size for f in rel.iterdir()) / 1e6:.0f} MB in {rel}")


if __name__ == "__main__":
    if len(sys.argv) != 3 or not re.search(r"\w", sys.argv[2]):
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]))
