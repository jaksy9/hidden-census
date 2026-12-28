"""The counts of China: that the tables behind them fit together, and that a number keeps the year that its book gives."""
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from hidden_census import openmap as om

CHINA = Path(__file__).resolve().parents[1] / "research" / "china"
# 明史, chapters 40 to 45: households of 1393 by province, and the chapters of the handbook of 1461 (明一統志) that hold the province
PROVINCES = {"北直隸": (334792, 1, 5), "南直隸": (None, 6, 18), "山西": (595444, 19, 21), "山東": (753894, 22, 25), "河南": (315617, 26, 31), "陝西": (294526, 32, 37), "浙江": (2138225, 38, 48),
             "江西": (1553923, 49, 58), "湖廣": (775851, 59, 66), "四川": (215719, 67, 73), "福建": (815527, 74, 78), "廣東": (675599, 79, 82), "廣西": (211263, 83, 85)}


def test_every_county_of_1461_has_a_place_that_the_book_of_1820_names():
    c, all_, hand = [pd.read_csv(CHINA / f"{n}.csv") for n in ("ming_counties_1820", "ming_counties_1461", "ming_counties_by_hand")]
    assert len(c) == len(all_) == 1401 and c.li.sum() == all_.li.sum()
    assert set(c.found_by) == {"name", "hand"} and (c.found_by == "hand").sum() == len(hand)
    assert set(c.PrefID) <= set(pd.read_csv(CHINA / "prefectures_1820.csv").PrefID)
    assert c[c.found_by == "name"].county_1820.notna().all()
    zi = c[c.prefecture_1820 == "資州直隸州"].set_index("county").li   # the mistake that led to the repair
    assert zi["資縣"] == 7 and zi["內江縣"] == 16


def test_the_numbers_of_1393_follow_from_the_li():
    c, k = pd.read_csv(CHINA / "ming_counties_1820.csv"), pd.read_csv(CHINA / "counts.csv")
    capital = k[(k.book == "明史 地理志") & (k.year == 1393)].households.sum()
    c["households"] = 0.0
    for total, a, b in PROVINCES.values():
        i = c.chapter.between(a, b)
        c.loc[i, "households"] = c.li[i] / c.li[i].sum() * (total or capital)
    ours = c[c.households > 0].groupby("PrefID").households.sum()
    m = om.table("counts")
    m = m[(m.country == "China") & (m["count"].astype(str) == "1393")]
    m = m.set_index(m.unit.str.extract(r"\((\d+)\)$")[0].astype(int)).number
    assert len(m) == 201 and (m - ours.reindex(m.index)).abs().max() <= 1


def test_a_number_keeps_the_year_of_its_book():
    c = om.table("counts")
    c = c[c.country == "China"].astype({"count": str})
    old = c[(c["count"] == "1102") & (c.year == 1080)]
    assert len(old) == 45 and set(old.source_id) == {"songshi1080"} and "songshi1080" not in set(c.source_id[c.year == 1102])
    later = c[(c["count"] == "1290") & (c.year != 1290)]
    assert later[["unit", "year", "source_id"]].values.tolist() == [["湖州路", 1330, "yuanshi1330"]]
    k = pd.read_csv(CHINA / "counts.csv")
    for count, book in (("1102", "宋史 地理志"), ("1207", "金史 地理志"), ("1290", "元史 地理志")):
        years = k[k.book == book].groupby("households").year.agg(set)
        one = c[(c["count"] == count) & ~c.unit.str.contains(r"[^\d()A-Za-z', .-] ")]   # without the units that are added up
        assert all(y in years[n] for n, y in zip(one.number, one.year)), count
    s = om.table("china_shares")
    assert set(s.count_year[s.year == 1102]) == {1080, 1102} and set(s.count_year[s.year == 1290]) == {1290, 1330}
    h = om.table("estimates").set_index(["region_id", "year"]).loc[("CHN:86", 1300)]
    assert h.region == "Huzhou Fu" and h.closest_count == 1330


def test_a_prefecture_that_no_book_settles_has_a_wider_range():
    s = om.table("china_shares")
    s = s[(s.year == 1393) & (s.doubt > 0)]
    assert len(s) == 73 and (s.covered == 0).sum() == 54
    e = om.table("estimates")
    e = e[(e.country == "China") & (e.year == 1400)].assign(width=lambda d: np.log(d.high / d.low) / 2)
    unsure = e.region_id.isin(s.region_id)
    assert e.width[unsure].median() > 1.5 * e.width[~unsure].median()
    d = pd.read_csv(CHINA / "china_doubt.csv").dropna(subset=["doubt"])
    assert s.set_index("region_id").doubt[[f"CHN:{i}" for i in d.region]].tolist() == pytest.approx(d.doubt.tolist())


def test_every_answer_says_that_a_prefecture_is_uncertain():
    s = om.table("china_shares")
    s = s[s.year == 1393].set_index("region_id").doubt
    sentence = "No old book settles the number of this prefecture in 1393"
    for i in s.index[s > 0]:
        for answer in (om.people(i, 1400), om.area([i], 1400)):
            assert any(n.startswith(sentence) for n in answer["notes"]), i
    for i in ("CHN:315", "CHN:104", "ENG:Yorkshire"):   # these have a number that a book settles
        assert not any(sentence in n for n in om.people(i, 1400)["notes"]), i
    assert not any(sentence in n for n in om.people("CHN:146", 1100)["notes"])   # a year on which 1393 has no weight
    assert 1400 in om.over_time("CHN:146").attrs["unsettled"] and om.over_time("CHN:104").attrs["unsettled"] == [] == om.over_time("China", [1400]).attrs["unsettled"]
    d = om.compare_with_hyde("China", 1400)
    assert set(d.region_id[d.note == "1393 uncertain"]) == set(s.index[s > 0]) and "note" not in om.compare_with_hyde("China", 1100) and "note" not in om.compare_with_hyde("Italy", 1400)
    c = om.table("counts")
    c = c[(c.country == "China") & (c["count"].astype(str) == "1393") & c.counted.str.contains("uncertain")]
    assert set("CHN:" + c.unit.str.extract(r"\((\d+)\)$")[0]) == {f"CHN:{i}" for i in (36, 49, 54, 59, 74, 106, 126, 141, 144, 146, 147, 156, 210, 234, 263, 266, 267, 277, 288)}
