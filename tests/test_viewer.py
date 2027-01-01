import importlib.util
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from hidden_census import openmap as om

TOOLS = Path(__file__).resolve().parent.parent / "tools"
spec = importlib.util.spec_from_file_location("build_viewer", TOOLS / "build_viewer.py")
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)


@pytest.fixture(scope="module")
def html():
    with pytest.MonkeyPatch.context() as m:
        m.setattr(v, "Pool", Here)
        return v.page(v.data(om.CENTURIES))


class Here:
    """Does the work of a pool of processes in this one."""

    def __init__(self, *_):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *_):
        pass

    def imap_unordered(self, f, jobs, *_):
        return map(f, jobs)

    def map(self, f, jobs, *_):
        return [f(j) for j in jobs]


@pytest.fixture(scope="module")
def d(html):
    return json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', html, re.S)[1])


def test_the_numbers_are_those_of_people():
    """Also between two centuries, with disasters (Italy), without them (Japan), and where a region has no count (Balkans)."""
    years = [1000, 1340, 1350, 1500, 1630, 1660, 1790, 1800]
    for name in ("Italy", "Japan", "Balkans"):
        x = v.numbers((name, years))
        assert set(x) == set(om.table("regions").query("country == @name").region_id)
        for rid in list(x)[::45]:
            r = om.table("regions").set_index("region_id", drop=False).loc[rid]
            near = v.closest(r, om.counts(rid, later=False), years)
            for k, y in enumerate(years):
                p = om.people(rid, y)
                assert (p["people"], p["low"], p["high"], p["hyde_people"]) == tuple(x[rid][c][k] for c in ("people", "low", "high", "hyde")), (rid, y)
                assert v.EVIDENCE[x[rid]["evidence"][k]] == p["evidence"] and near[k] == (p.get("closest_count"), p.get("regions_in_that_unit", 1)), (rid, y)


def test_every_number_count_and_source_of_the_centuries_is_in_the_file(d):
    e = om.table("estimates").query("year <= 1800")
    for r in d["regions"]:
        x = e[e.region_id == r["id"]]
        assert r["people"] == list(x.people) and r["low"] == list(x.low) and r["high"] == list(x.high) and r["hyde"] == list(x.hyde_people)
    for r in d["regions"][::25]:
        c = om.counts(r["id"], later=False)
        assert [(k[0], k[1], k[3], k[4], k[5], d["sources"][k[6]][0], d["sources"][k[6]][2]) for k in r["counts"]] == [(x.year, x.unit, f"{x.number:,.0f}", x.counted, x.kind, x.source, x.licence) for x in c.itertuples()]


def test_the_disasters_and_notes_are_those_of_people(d):
    for r in d["regions"][::60]:
        ours = {(d["disasters"][i][0], d["disasters"][i][1]): p for i, p in r["disasters"]}
        theirs = {}
        for k, y in enumerate(range(om.CENTURIES[0] + 50, om.CENTURIES[-1], 100)):
            p = om.people(r["id"], y)
            theirs |= {(x["disaster"], int(x["years"][:4])): x["percent_lost_on_the_map"] for x in p["disasters"]}
            assert d["between"][r["between"][k]] in p["notes"] and r["whole"] in p["notes"], (r["id"], y)
        assert ours == theirs, r["id"]


def test_china_is_left_empty_and_nothing_about_its_regions_is_in_the_file(d, html):
    assert not [r["id"] for r in d["regions"] if r["id"].startswith("CHN") or r["country"] == "China"]
    assert "CHN:" not in html and d["empty"]["china"] == (om.table("regions").country == "China").sum()
    assert len(d["regions"]) + d["empty"]["regions"] == len(om.table("regions"))


def test_the_grid_holds_every_cell_of_the_map(d):
    g = np.repeat(d["grid"][::2], d["grid"][1::2])
    rows, cols = d["box"][1], d["box"][3]
    assert len(g) == rows * cols and set(np.unique(g)) == set(range(3 + len(d["regions"])))
    g, c = g.reshape(rows, cols), om.table("cells")
    size = (c.last_col - c.first_col + 1).groupby(c.region_id).sum()
    assert np.bincount(g.ravel())[3:].tolist() == [size[r["id"]] for r in d["regions"]]
    for x in c.iloc[::500].itertuples():
        assert (g[x.row - d["box"][0], x.first_col - d["box"][2]:x.last_col - d["box"][2] + 1] == 3 + [r["id"] for r in d["regions"]].index(x.region_id)).all()


def test_a_town_leads_to_its_region(d):
    """The page searches the towns from the first to the last, the command line takes the largest."""
    where = lambda n: next((d["regions"][i]["id"] for t, _, i in d["towns"] if t == n), None)
    for n in ("Vienna", "Florence", "Kyoto", "Istanbul"):
        assert where(n) == om.find(n).region_id.iloc[0]
    assert where("Beijing") is None


def test_a_name_in_china_does_not_lead_to_another_place(d):
    """In the list of towns, Guangzhou is also a name of Gwangju in Korea, and Hanyang one of Seoul."""
    for n in ("Guangzhou", "Hanyang", "Yunnan", "Hangzhou", "Beijing"):
        assert om.find(n).country.eq("China").all() and om._key(n) in d["empty"]["names"]
    assert not {om._key(n) for n in ("Vienna", "Florence", "Kyoto", "Seoul")} & set(d["empty"]["names"])


def test_the_file_needs_no_internet(html):
    assert html.count("<script") == html.count("</script>") == 2   # so no text from a table ends the block with the data
    own = re.sub(r'<script id="data".*?</script>', "", html, flags=re.S)
    assert not re.search(r"\bsrc=|<link|@import|url\(|fetch\(|XMLHttpRequest|WebSocket|import\(|innerHTML|@DATA@", own)


def test_a_wrong_number_stops_the_script(d, monkeypatch):
    monkeypatch.setattr(v, "Pool", Here)
    assert v.compare(d, 25, seed=1) == 25
    bad = json.loads(json.dumps(d))
    for r in bad["regions"]:
        r["low"] = [x + 1 for x in r["low"]]
    with pytest.raises(SystemExit, match="people\\(\\) says"):
        v.compare(bad, 3, seed=1)


def test_other_land_is_a_table_that_fits_the_grid():
    x = pd.read_csv(v.LAND)
    assert set(x.what) == {"left empty", "other land"} and (x.first_col <= x.last_col).all()
    assert x.row.between(v.ROWS[0], v.ROWS[1] - 1).all() and x.first_col.min() >= v.COLS[0] and x.last_col.max() < v.COLS[1]
