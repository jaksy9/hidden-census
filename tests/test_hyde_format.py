import importlib.util
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from hidden_census import openmap as om

TOOLS = Path(__file__).resolve().parent.parent / "tools"
spec = importlib.util.spec_from_file_location("build_hyde_format", TOOLS / "build_hyde_format.py")
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)


def test_only_the_named_cells_change_and_the_rest_keeps_its_characters():
    old = b"-9999.0 1.50 2.7182818284590455\n0.0 1e-05 3.0\n"
    where = np.array([[False, True, False], [False, False, True]])
    assert b.put(old, where, np.array([.1, 12345.678901])) == b"-9999.0 0.1 2.7182818284590455\n0.0 1e-05 12345.678901\n"
    assert b.put(old, np.zeros((2, 3), bool), np.array([])) == old


def test_the_shares_of_a_region_add_up_and_stay_on_land_with_people():
    f = np.array([0, 0, 0, 1, 1, 2])
    land = np.array([10., 30., 60., 50., 50., 40.])
    h1800 = np.array([5., 1., 0., 0., 0., 9.])   # region 1 has nobody in 1800, so its whole land counts
    s = b.shares(f, 3, land, h1800, np.array([8., 2., 0., 0., 0., 0.]))
    assert np.allclose(np.bincount(f, s), 1)
    assert np.allclose(s[:2], [.9 * .25 + .1 * .8, .9 * .75 + .1 * .2]) and s[2] == 0   # small region: nine tenths even, one tenth like HYDE
    assert np.allclose(s[3:], [.5, .5, 1])
    assert np.allclose(b.shares(np.zeros(2, int), 1, np.array([2e6, 2e6]), np.ones(2), np.array([3., 1.])), [.2 * .5 + .8 * .75, .2 * .5 + .8 * .25])   # very large region


def test_coast_goes_to_the_nearest_region_but_land_beyond_the_map_stays_with_hyde():
    pytest.importorskip("scipy")
    sea, cells, country = np.zeros((9, 30), bool), np.full((9, 30), -1), np.ones((9, 30), int)
    cells[:, 5:8], cells[:, 8:11] = 0, 1
    sea[:, 3] = True
    sea[4, 9] = True                     # a cell of ours that is sea in HYDE
    country[:, 11:], country[2, 12] = 2, 1   # another country begins right behind our map; in it lies an island of ours that touches it
    g, given = b.place(cells, sea, country)
    assert (g[:, 4] == 0).all() and given[:, 4].all()        # a coast
    assert (g[:, :3] == 0).all()                             # a small island behind the sea, 3 to 5 cells away
    assert g[4, 9] == -1 and (g[sea] == -1).all()
    assert g[2, 12] == 1 and given.sum() == 9 + 27 + 1
    rest = np.ones_like(sea)
    rest[:, :11] = rest[2, 12] = False
    assert (g[rest] == -1).all()                             # also the cells right behind the border


def test_a_region_without_land_in_hyde_lives_in_the_nearest_one():
    cells = np.full((360, 12), -1)
    cells[350, :3], cells[350, 5], cells[350, 9:] = 0, 1, 2
    g = np.where(cells == 1, -1, cells)
    assert list(b.hosts(cells, g, 3)) == [0, 0, 2]


def test_ranges_of_regions_that_share_cells_are_not_added_up():
    ids = ["ALD:Lumparland", "ALD:Föglö", "ALD:Kumlinge"]
    e = om.table("estimates").query("year == 1800").set_index("region_id").loc[ids]
    people, low, high = b.together(ids, 1800)
    assert people == e.people.sum() and e.low.sum() < low < people < high < e.high.sum()
    assert b.together(ids[:1], 1800) == tuple(e.loc[ids[0], ["people", "low", "high"]].astype(float))


def test_another_version_of_hyde_is_refused(tmp_path):
    b.pack(tmp_path / "1600AD_pop.zip", {"popc_1600AD.asc": b.HEAD + b"1.0\n"})
    bad = b.other_version(tmp_path)
    assert len(bad) == 2 * 9 + 2 and "popc_1600AD.asc in 1600AD_pop.zip is not that of HYDE 3.5, baseline" in bad
    assert "popd_1600AD.asc in 1600AD_pop.zip is missing" in bad and "popc_1500AD.asc in 1500AD_pop.zip is missing" in bad


def test_a_file_is_the_same_every_time_and_opens_like_hyde(tmp_path):
    for k in "ab":
        b.pack(tmp_path / f"{k}.zip", {"popc_1600AD.asc": b.HEAD + b"1.0 2.0\n"})
    assert (tmp_path / "a.zip").read_bytes() == (tmp_path / "b.zip").read_bytes()
    head, body = b.split(zipfile.ZipFile(tmp_path / "a.zip").read("popc_1600AD.asc"))
    assert head == b.HEAD and body == b"1.0 2.0\n"


def test_the_readme_warns_of_jumps_only_while_the_open_map_has_them():
    e = pd.DataFrame([("A", "Aland", y, p) for y, p in ((1000, 900), (1100, 200), (1200, 300), (1300, 1100))], columns=["region_id", "region", "year", "people"])
    h = pd.DataFrame({"1000": [1000.0], "1100": [200.0]}, index=["A"])
    assert "Aland 900, 200, 300, 1,100." in " ".join(b.jumps(e, h).split())
    h["1100"] = 990.0
    assert b.jumps(e, h) == ""
