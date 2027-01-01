"""The years after 1800: hidden_census/after_1800.py and its tables."""
import importlib.util

import numpy as np
import pandas as pd
import pytest

from hidden_census import after_1800 as A, openmap as om


def load(name):
    spec = importlib.util.spec_from_file_location(name, om.DATA / "how_it_was_made" / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.fixture(scope="module")
def full():
    return A.After()


def test_the_tables_are_those_the_script_makes_from_the_seven_parts():
    for name, d in load("after_1800").make().items():
        f = (om.DATA / f"{name}.csv").read_text(encoding="utf-8")
        assert d.to_csv(index=False, lineterminator="\n") == f, name


def test_every_number_has_a_source_a_kind_and_a_place():
    c, p, s = om.table("counts_after_1800"), om.table("places_after_1800"), set(om.table("sources").source_id)
    key = ["country", "count", "unit"]
    assert {k for v in c.source_id for k in v.split(";")} <= s and {k for v in om.table("totals_after_1800").source_id for k in v.split(";")} <= s
    assert set(c.kind) == set(A.KINDS) and not c.duplicated([*key, "year"]).any() and (c.number > 0).all() and c.year.between(1801, 2022).all()
    assert set(map(tuple, c[key].values)) == set(map(tuple, p[key].values)) and set(p.region_id) <= set(om.table("regions").region_id)
    assert p.part.between(0, 1).all() and p.groupby(["country", "count", "region_id"]).part.sum().max() < 1.02   # nobody lives in two units
    data = c[c.source_id.isin(["hanze2023", "ghspop2023"]) | c["count"].str.startswith(("HANZE", "grid"))]
    assert len(data) > 3000 and not (data.kind == "count").any()      # HANZE and GHS-POP are never called a count
    assert set(c.kind[c["count"] == "China 1820"]) == {"estimate"}      # its provinces are not those of the handbook


def test_a_part_that_nobody_counted_is_unsure_but_the_whole_is_not(full):
    """Dublin, its two neighbours and Dún Laoghaire only have one number together after 1800, and it is divided as in 1800."""
    d = A.of("Ireland").at(2020)
    unit = d[d.unit.map(lambda u: bool(u) and u[2] == "Dublin")]
    assert len(unit) == 4 and (unit.sd > .3).all() and A.whole(unit)[1] < .12 and A.whole(unit.iloc[:2])[1] > .15
    d = full.at(2020)
    never = ~d.region_id.isin(A.counted_alone())
    assert never.sum() == 65 and d.sd[never & (d.split > 0)].median() > 3 * d.sd[~never & (d.country != "China")].median()
    e = om.table("estimates").query("year == 2020").set_index("region_id")
    andorra = e[e.index.str.startswith("AND:")]
    assert len(andorra) == 4 and andorra.high.max() < 1.1 * andorra.people.sum()      # a part is not larger than the whole
    assert "Nobody counted that part" in " ".join(om.people("IRL:Fingal", 2020)["notes"]) and "Nobody counted" not in " ".join(om.people("Yorkshire", 2000)["notes"])


def test_old_counts_after_1800_can_still_be_hidden():
    """Counts that only the map up to 1800 uses, such as Scotland 1801, are hidden there, and with the result of tests.csv."""
    t = om.table("tests")
    t = t[(t.hidden_year > 1800) & t.can_be_repeated.str.startswith("yes")]
    assert len(t)
    for r in t.itertuples():
        also = [int(float(y)) for y in str(r.also_hidden).split(";")] if isinstance(r.also_hidden, str) or r.also_hidden == r.also_hidden else []
        assert om.hide(r.country, r.hidden_year, also)["our_rule"] == r.our_rule, r.country
    for land, year in (("Belgium", 1802), ("Denmark", 1801), ("England", 1801), ("France", 1801), ("Hungary", 1805), ("Japan", 1804), ("Korea", 1807), ("Portugal", 1801), ("Russia", 1805), ("Scotland", 1801), ("Sweden", 1805)):
        assert om.hide(land, year)["units"] > 1
    with pytest.raises(LookupError, match="within 15 years"):
        om.hide("Italy", 1861, also=(1850,))


def test_every_region_goes_through_its_numbers(full):
    """In a year with a count the units have their number, except where two numbers of nearly the same year fight for a region."""
    t = A._tables()
    t = t[(t.kind == "count") & (t.part == 1)]
    whole = t.groupby(["country", "count", "unit"]).agg(year=("year", "first"), number=("number", "first"), ids=("region_id", list), n=("region_id", "size"), sharing=("sharing", "first"))
    whole = whole[whole.n == whole.sharing]
    some = whole.iloc[::7]
    off = np.array([sum(np.exp(full._log(i, r.year)[0]) for i in r.ids) / r.number - 1 for r in some.itertuples()])
    assert len(some) > 250 and np.median(np.abs(off)) < .001 and (np.abs(off) < .05).mean() > .95


def test_the_years_before_1800_do_not_know_the_later_ones():
    """The disasters and counts after 1800 stand in the same lists, and must not change an older answer."""
    assert not [k for k in om._losses()["loss"].attrs["part"].columns if om.table("disasters").start[k] > 1800 and om._losses()["loss"].attrs["part"][k].any()]
    p = om.people("Firenze", 1790)
    assert all(c["year"] <= 1881 for c in p["counts"]) and "data set" not in {c["kind"] for c in p["counts"]}


def test_steady_from_1800_on():
    for place in ("Firenze", "Hangzhou", "Yorkshire", "Kyiv"):
        a, b = om.people(place, 1800), om.people(place, 1801)
        assert b["people"] == pytest.approx(a["people"], rel=.04) and b["low"] == pytest.approx(a["low"], rel=.06), place


def test_questions_after_1800():
    e = om.table("estimates").set_index(["region_id", "year"])
    for y in (1850, 1900, 1950, 2000, 2020):
        p = om.people("Firenze", y)
        assert [p[k] for k in ("people", "low", "high", "hyde_people", "evidence", "closest_count")] == [e.loc[("ITA:Firenze", y)][k] for k in ("people", "low", "high", "hyde_people", "evidence", "closest_count")]
    p = om.people("Firenze", 1943)
    assert p["interpolated"] and p["low"] < p["people"] < p["high"] and p["evidence"] == "data set within 15 years" and "not a count" in " ".join(p["notes"])
    one = om.area(["ITA:Firenze"], 1943)
    assert all(one[k] == p[k] for k in ("people", "low", "high", "hyde_people"))
    c = om.table("countries").set_index(["country", "year"]).loc[("Italy", 1950)]
    assert om.country("Italy", 1950)["people"] == pytest.approx(c.people, rel=.006) and om.area("Italy", 1950)["low"] == pytest.approx(c.low, rel=.006)
    china = om.people("Hangzhou", 1950)
    assert china["evidence"] == A.STEADY and any("steadily" in n for n in china["notes"]) and any("total of the whole land" in n for n in china["notes"])
    assert list(om.over_time("Tuscany", [1799, 1800, 1801, 1944]).year) == [1799, 1800, 1801, 1944]
    assert om.compare_with_hyde("Ireland", 1910).year.iloc[0] == 1900
    for f in (om.people, om.area, om.country, lambda n, y: om.compare_with_hyde(n, y)):
        with pytest.raises(ValueError, match="1000 to 2020"):
            f("Malta", 2021)


def test_the_range_of_a_sum_is_narrower_than_the_sum_of_ranges_and_wider_than_the_best_region():
    a, one = om.area("Tuscany", 1950), [om.people(i, 1950) for i in om.resolve("Tuscany").region_id]
    assert a["low"] > sum(p["low"] for p in one) and a["high"] < sum(p["high"] for p in one)


def test_great_disasters_after_1800():
    steps = om.table("disasters").query("start > 1800")
    assert steps.groupby("disaster").size()["Famine of the Great Leap Forward"] == 9 and steps.source.notna().all()
    before, after = om.area("Zhejiang", 1852), om.area("Zhejiang", 1865)
    assert after["people"] < .75 * before["people"] and [d["disaster"] for d in om.area("Zhejiang", 1860)["disasters"]] == ["Taiping war"]
    p = om.people("Kiev", 1936)
    d = {x["disaster"]: x for x in p["disasters"]}["Soviet famine"]
    assert 15 <= d["percent_lost_on_the_map"] <= 25 and "not a finding" in " ".join(p["notes"])
    ireland = om.over_time("Ireland", [1841, 1845, 1851])
    assert ireland.people.iloc[2] < .85 * ireland.people.iloc[1]


def test_a_total_is_met(full):
    for t in om.table("totals_after_1800").itertuples():
        assert full.at(t.year, A._area(t.where)).people.sum() == pytest.approx(t.people, rel=1e-6), t.where


def test_hiding_a_number_really_hides_it():
    """Also every other number of the country and every published total within 15 years."""
    t = om.table("tests_after_1800")
    for land, count in (("Ireland", "Ireland 1901"), ("Italy", "Italy 1861")):
        x, r = A.hidden(land, count), t[(t.country == land) & (t.hidden == count)].iloc[0]
        assert (x["wrong"]["our_rule"], x["wrong"]["HYDE"], x["total_off"]["our_rule"], x["ranges_held"]) == (r.our_rule, r.HYDE, r.our_rule_total_off, r.ranges_held)
        assert x["wrong"]["our_rule"] > 0
    m = A.After(["Ireland"], {("Ireland", "Ireland 1901")}, (1886, 1916))
    assert not [a for i in m.ids for a in m.anchors[i] if "Ireland 1901" in a.count]
    russia = A.After(["Russia, Ukraine, Belarus, Baltic"], gap=(1944, 1974))
    assert not [a for i in russia.ids for a in russia.anchors[i] if a.kind == "total"]
    assert set(t.country) == set(om.table("regions").country) and len(t) == A._tables().groupby(["country", "count"]).ngroups


def test_a_jump_between_two_sources_is_named():
    assert A.jump("GRC:Stereá Elláda", "Balkans")[0] < .5 and A.jump("ITA:Firenze", "Italy") is None
    assert "do not fit together" in " ".join(om.people("GRC:Stereá Elláda", 1830)["notes"])
    assert "do not fit together" not in " ".join(om.people("GRC:Stereá Elláda", 1950)["notes"])


def test_the_column_of_hyde_after_1800():
    h = om.table("hyde").set_index("region_id")
    assert om._hyde_later(["ITA:Firenze"], 1900)[0] == pytest.approx(h.at["ITA:Firenze", "1900"])
    assert h.at["ITA:Firenze", "1900"] < om._hyde_later(["ITA:Firenze"], 1925)[0] < h.at["ITA:Firenze", "1950"]
    assert pd.isna(h[["1850", "1900", "1950", "2000", "2020"]]).sum().sum() == 0
