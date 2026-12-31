"""Reads the finished files of tools/build_hyde_format.py again and compares them with the open map and with HYDE.

    python tools/check_hyde_format.py HYDE OUT [--save]

HYDE and OUT are the two folders of build_hyde_format.py. Nothing is taken from the memory of the build: every number comes from the
finished files, from open_map/ and from HYDE. Ends with "All good." or with a list of what is wrong. Needs rasterio, a common program
library for maps. --save writes research/hyde_format/edge_by_country.csv.
"""
import ast
import io
import sys
import zipfile
from multiprocessing import Pool
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import rasterio

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hidden_census import openmap as om  # noqa: E402

YEARS = range(1000, 1801, 100)
FOLDERS = {"baseline": "people", "lower": "low", "upper": "high"}


def read(folder: Path, name: str, member: str) -> tuple[bytes, np.ndarray]:
    b = zipfile.ZipFile(folder / name).read(member)
    p = 0
    for _ in range(6):
        p = b.index(b"\n", p) + 1
    return b[:p], np.fromstring(b[p:].decode(), sep=" ").reshape(2160, 4320)


def reader_of_the_test(folder: Path):
    """The function `asc` as it stands in tools/build_hyde_baseline.py, which was written to read HYDE. Not one letter is changed."""
    source = (ROOT / "tools" / "build_hyde_baseline.py").read_text(encoding="utf-8")
    f = next(x for x in ast.parse(source).body if isinstance(x, ast.FunctionDef) and x.name == "asc")
    space = dict(zipfile=zipfile, np=np, O=SimpleNamespace(hyde=folder), SHAPE=(2160, 4320))
    exec(ast.get_source_segment(source, f), space)
    return space["asc"]


def one_year(job) -> dict:
    y, hyde, out, ids, host, source, region, land = job
    name, wrong, big = f"{y}AD_pop.zip", [], 0.
    head, h = read(hyde, name, f"popc_{y}AD.asc")
    hd = read(hyde, name, f"popd_{y}AD.asc")[1]
    sea, ours = h == -9999, source == 1
    e = om.table("estimates").query("year == @y").set_index("region_id").reindex(ids)
    shared = [r for r in ids if (host == host[r]).sum() > 1]   # regions that share cells: low and high are the range of their sum
    got = {}
    for folder, column in FOLDERS.items():
        where = out / folder
        members = sorted(zipfile.ZipFile(where / name).namelist())
        if members != [f"popc_{y}AD.asc", f"popd_{y}AD.asc"]:
            wrong.append(f"{folder} {y}: holds {members}")
        a, c = read(where, name, f"popc_{y}AD.asc")
        b, d = read(where, name, f"popd_{y}AD.asc")
        got[folder] = c
        say = lambda bad, what: wrong.append(f"{folder} {y}: {int(bad)} {what}") if bad else None
        say((a != head) + (b != head), "heads differ from HYDE's")
        say((~np.isfinite(c)).sum() + (~np.isfinite(d)).sum(), "cells are no number")
        say(((c == -9999) != sea).sum() + ((d == -9999) != sea).sum(), "cells are land here and sea in HYDE, or the other way round")
        say((c[~sea] < 0).sum() + (d[~sea] < 0).sum(), "cells below 0")
        changed = (c != h) | (d != hd)
        say((changed & ~ours).sum(), "cells differ from HYDE outside of our regions")
        say((np.abs(d * land - c)[~sea] > 1e-6 * np.maximum(1, c[~sea])).sum(), "cells where people per km2 do not fit the people")
        want = e[column].groupby(host).sum()
        if column != "people" and shared:
            want[host[shared[0]]] = om.area(shared, y)[column]
        have = pd.Series(np.bincount(region[region > 0], c[region > 0], len(ids) + 1)[1:], index=ids)
        say((have[~have.index.isin(want.index)] != 0).sum(), "regions have people although they have no cells")
        have = have[want.index]
        miss = np.where(want > 0, 100 * (have / want.where(want > 0, 1) - 1).abs(), 100 * (have > 0))
        big = max(big, miss.max())
        say((miss > .1).sum(), "regions are more than 0.1 % off")
        # two programs that were written for HYDE's files, not for ours
        t = reader_of_the_test(where)(name, f"popc_{y}AD.asc")
        say((t != np.where(sea, 0, c)).sum(), "cells are read differently by tools/build_hyde_baseline.py")
        with rasterio.open(f"/vsizip/{where / name}/popc_{y}AD.asc") as o, rasterio.open(f"/vsizip/{hyde / name}/popc_{y}AD.asc") as q:
            say(sum(getattr(o, k) != getattr(q, k) for k in ("shape", "transform", "bounds", "nodata", "dtypes", "driver", "count")), "properties of the map differ from HYDE's in rasterio")
            m = o.read(1, masked=True)
        say((np.ma.getmaskarray(m) != sea).sum() + (np.abs(m.filled(0) - np.where(sea, 0, c)) > 1e-6 * np.maximum(1, np.abs(c))).sum(), "cells are read differently by rasterio")
        if folder == "baseline":
            count = dict(year=y, cells_ours=int(ours.sum()), cells_that_differ_from_HYDE=int((c != h).sum()), million_HYDE_there=h[ours].sum() / 1e6, million_ours=c[ours].sum() / 1e6,
                         million_world_HYDE=h[~sea].sum() / 1e6, million_world=c[~sea].sum() / 1e6)
    bad = ((got["lower"] > got["baseline"]) | (got["baseline"] > got["upper"])).sum()
    if bad:
        wrong.append(f"{y}: {bad} cells are not in the order low, people, high")
    return dict(count, largest_miss_of_a_region_percent=big, wrong=wrong)


def cells(hyde: Path, out: Path, key: pd.DataFrame) -> tuple[list[str], pd.DataFrame]:
    """Are the grids of regions right? And every cell where they do not fit open_map/cells.csv.gz, by country of HYDE."""
    wrong = []
    (_, source), (_, region) = read(out, "cells.zip", "source.asc"), read(out, "cells.zip", "region.asc")
    h = read(hyde, "1800AD_pop.zip", "popc_1800AD.asc")[1]
    raw = zipfile.ZipFile(hyde / "general_files.zip")
    country = np.array(raw.read("general_files/iso_cr.asc").split()[12:], dtype=float).reshape(h.shape).astype(int)
    first, number = np.zeros(h.shape, int), dict(zip(key.region_id, key.number))
    for r in om.table("cells").itertuples():
        first[r.row, r.first_col:r.last_col + 1] = number.get(r.region_id, 0)
    sea = h == -9999
    for bad, what in ((((source == -9999) != sea) | ((region == -9999) != sea), "sea is not the sea of HYDE"), ((source == 1) != (region > 0), "source.asc and region.asc disagree"),
                      (~sea & (first > 0) & (region != first), "a cell of a region belongs to another one")):
        if bad.any():
            wrong.append(f"cells.zip: {bad.sum()} cells, {what}")
    # all land of HYDE within 5 cells of our regions that is in none of them, counted without the code of the build
    own, near = (first > 0) & ~sea, np.zeros(h.shape, bool)
    for a in range(-5, 6):
        for b in range(-5, 6):
            if a * a + b * b <= 25:
                near |= np.roll(own, (a, b), (0, 1))
    near &= ~own & ~sea
    given = ~sea & (first == 0) & (region > 0)
    if (given & ~near).any():
        wrong.append(f"cells.zip: {(given & ~near).sum()} cells were given to a region more than 5 cells away")
    names = pd.read_excel(io.BytesIO(raw.read("HYDE_country_codes.xlsx")), usecols=[0, 1])
    names = {**dict(zip(names.iloc[:, 0], names.iloc[:, 1].astype(str).str.strip())), 826: "United Kingdom"}
    d = pd.DataFrame(dict(hyde_country=[names.get(k, k) for k in country[near]], given=given[near], people=h[near]))
    t = pd.DataFrame({f"{x}_{w}": d[d.given == (w == "given_to_the_nearest_region")].groupby("hyde_country").people.agg(f) for w in ("given_to_the_nearest_region", "left_to_hyde") for x, f in (("cells", "size"), ("people_1800", "sum"))})
    t = t.fillna(0).round().astype(int)
    e = pd.read_csv(zipfile.ZipFile(out / "cells.zip").open("edge_cells.csv"))
    n = (e.what == "given to the nearest region").sum(), (e.what != "given to the nearest region").sum()
    if n != (given.sum(), (near & ~given).sum()):
        wrong.append(f"cells.zip: edge_cells.csv lists {n[0]} and {n[1]} cells, there are {given.sum()} and {(near & ~given).sum()}")
    return wrong, t


def main(hyde: Path, out: Path, save: bool) -> None:
    key = pd.read_csv(zipfile.ZipFile(out / "cells.zip").open("regions.csv"), keep_default_na=False)
    r = om.table("regions")
    ours = list(r.region_id[(r.state_today != "China")])   # our borders of China may not be passed on
    wrong, t = cells(hyde, out, key)
    if sorted(key.region_id) != sorted(ours) or list(key.number) != list(range(1, len(key) + 1)):
        wrong.append("regions.csv does not hold every region outside of China once")
    host = pd.Series(key.people_in.values, index=key.region_id)
    print(f"{len(key)} regions. In the cells of another one:", {a: b for a, b in host.items() if a != b})
    grid = lambda x: read(out, "cells.zip", x)[1]
    land = np.array(zipfile.ZipFile(hyde / "general_files.zip").read("general_files/maxln_cr.asc").split()[12:], dtype=float).reshape(2160, 4320)
    same = list(key.region_id), host, grid("source.asc"), grid("region.asc").astype(int), land
    with Pool(4) as pool:
        x = pool.map(one_year, [(y, hyde, out, *same) for y in YEARS], chunksize=1)
    d = pd.DataFrame(x)
    print(d.drop(columns="wrong").round(4).to_string(index=False))
    print(f"\nLand of HYDE within 5 cells of our regions and in none of them, by HYDE's country: {t.iloc[:, 0].sum():,} cells given to the nearest region ({t.iloc[:, 1].sum():,} people in 1800), "
          f"{t.iloc[:, 2].sum():,} left to HYDE ({t.iloc[:, 3].sum():,} people)")
    print(t.to_string())
    if save:
        t.to_csv(ROOT / "research" / "hyde_format" / "edge_by_country.csv", lineterminator="\n")
    wrong += [w for k in d.wrong for w in k]
    print("\n" + ("\n".join(wrong) or f"All good. 27 files read with 3 programs, largest miss of a region {d.largest_miss_of_a_region_percent.max():.6f} %."))
    sys.exit(bool(wrong))


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--save"]
    if len(a) != 2:
        raise SystemExit(__doc__)
    main(Path(a[0]).resolve(), Path(a[1]).resolve(), "--save" in sys.argv)
