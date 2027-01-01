"""The server for AI: does it give the same numbers as the tables, and does it say what a reader needs to know?"""
import asyncio
from importlib.metadata import version

import pytest

pytest.importorskip("mcp")
if int(version("mcp").split(".")[0]) < 2:
    pytest.skip("needs mcp 2 or newer", allow_module_level=True)
from mcp import Client

from hidden_census import mcp_server, openmap as om


def ask(tool, **arguments):
    async def go():
        async with Client(mcp_server.server) as c:
            r = await c.call_tool(tool, arguments)
            return r.is_error, "".join(b.text for b in r.content), r.structured_content
    return asyncio.run(go())


def test_tools_have_descriptions_and_only_read():
    async def go():
        async with Client(mcp_server.server) as c:
            return (await c.list_tools()).tools
    tools = asyncio.run(go())
    assert {t.name for t in tools} == {"people", "people_over_time", "list_regions", "old_counts", "great_disasters", "compare_with_hyde", "hide_a_count", "how_reliable"}
    assert all(t.description and t.annotations.read_only_hint for t in tools)


def test_same_numbers_as_the_table():
    e = om.table("estimates").set_index(["region_id", "year"])
    for rid, y in (("ITA:Firenze", 1600), ("ENG:Yorkshire", 1400), ("CHN:104", 1100), ("JPN:Aki", 1700)):
        bad, _, x = ask("people", places=[rid], year=y)
        assert not bad and (x["people"], x["low"], x["high"]) == tuple(e.loc[(rid, y), ["people", "low", "high"]])


def test_a_town_stands_for_its_region_and_the_answer_says_so():
    _, text, x = ask("people", places=["Florence"], year=1400)   # before the first count of Tuscany
    assert x["region_id"] == "ITA:Firenze" and "not the number of Florence itself" in text and "rough guess" in text and x["cite"]


def test_several_places_together():
    _, _, a = ask("people", places=["Tuscany"], year=1800)
    e = om.table("estimates").merge(om.table("regions")[["region_id", "larger_region"]], on="region_id")
    t = e[(e.year == 1800) & (e.larger_region == "Tuscany")]
    assert a["regions"] == len(t) == 10 and a["people"] == pytest.approx(t.people.sum(), rel=.01)
    assert t.low.sum() < a["low"] < a["people"] < a["high"] < t.high.sum()   # the range of the sum is narrower than the sum of the ranges
    _, _, c = ask("people", places=["Italy"], year=1600)
    assert (c["people"], c["low"], c["high"]) == pytest.approx(tuple(om.country("Italy", 1600)[k] for k in ("people", "low", "high")), rel=.01)
    _, _, one = ask("people", places=["Tuscany", "ITA:Firenze"], year=1800)
    assert one["people"] == a["people"]   # nobody is counted twice


def test_mistakes_come_back_as_plain_words():
    for tool, a, word in (("people", dict(places=["Atlantis"], year=1500), "No region"), ("people", dict(places=["Flanders"], year=1500), "BEL:West Flanders"), ("people", dict(places=["Florence"], year=2021), "2020"),
                          ("hide_a_count", dict(country="Italy", year=1500), "1595"), ("list_regions", dict(country="Atlantis"), "Countries:"), ("list_regions", dict(country="Italy", century=1550), "century"), ("hide_a_count", dict(country="Italy", year=1901), "1900"), ("hide_a_count", dict(country="China", year=1102), "borders")):
        bad, text, _ = ask(tool, **a)
        assert bad and word in text


def test_sources_and_record():
    assert "gutenberg.org" in ask("old_counts", place="Yorkshire")[1]
    text = ask("how_reliable")[1]
    assert all(c in text for c in om.table("countries").country.unique()) and "No historian" in text
    assert "HYDE 15.6" in ask("hide_a_count", country="Italy", year=1561)[1]
    assert "1595" in ask("people_over_time", places=["Calabria"])[1]
    t = ask("people_over_time", places=["Tuscany"], years=[1340, 1351])[1]
    assert "1351," in t and "put in from books" in t and "put in from books" not in ask("people_over_time", places=["Tuscany"])[1]
    assert "Black Death" in ask("great_disasters", place="Tuscany")[1] and "no great disaster" in ask("great_disasters", place="Japan")[1] and "Taiping" in ask("great_disasters", place="Jiangsu")[1]
    assert "% of the people live in another region" in ask("compare_with_hyde", country="Sichuan", year=1400)[1]


def test_the_tools_say_which_prefectures_of_china_are_uncertain():
    _, text, _ = ask("people", places=["CHN:146"], year=1400)
    assert "No old book settles the number of this prefecture in 1393" in text
    assert "No old book settles" in ask("people_over_time", places=["CHN:146"])[1] and "No old book settles" not in ask("people_over_time", places=["CHN:104"])[1]
    assert "Luoding Zhou" in ask("list_regions", country="Guangdong", century=1400)[1].split("No old book settles")[1]
    s = om.table("china_shares")
    names = [f"{n} ({i})" for i, n in om.table("regions").set_index("region_id").region[s[(s.year == 1393) & (s.doubt > 0)].region_id].items()]
    told = ask("list_regions", country="China", century=1400)[1].split("No old book settles")[1]
    assert len(names) == 73 and all(n in told for n in names) and "Shuntian" not in told
    assert "1393 uncertain: no old book" in ask("compare_with_hyde", country="Guangdong", year=1400)[1] and "uncertain" not in ask("compare_with_hyde", country="Guangdong", year=1100)[1]
    assert "uncertain" in ask("old_counts", place="CHN:146")[1]


def test_the_tools_know_the_years_after_1800():
    e = om.table("estimates").set_index(["region_id", "year"])
    for rid, y in (("ITA:Firenze", 1900), ("CHN:104", 1950), ("JPN:Aki", 2020)):
        bad, _, x = ask("people", places=[rid], year=y)
        assert not bad and (x["people"], x["low"], x["high"]) == tuple(e.loc[(rid, y), ["people", "low", "high"]])
    text = ask("people_over_time", places=["Tuscany"])[1]
    assert "\n2020," in text and "1861." in text and "data set (HANZE, GHS-POP)" in text and "Russian civil war" not in text
    assert "Russian civil war" in ask("people_over_time", places=["Ukraine"], years=[1926, 1937])[1]
    assert "is not a count" in ask("list_regions", country="Korea", century=1950)[1] and "is not a count" not in ask("list_regions", country="Korea", century=1700)[1]
    text = ask("old_counts", place="ITA:Firenze")[1]
    assert "data set" in text and "HANZE" in text
    text = ask("hide_a_count", country="Spain", year=1857)[1]
    assert "Percent of the people in the wrong unit: our_rule" in text and "Hidden too:" in text
    assert "only one unit" in ask("hide_a_count", country="Mongolia", year=1950)[1]   # and not Inner Mongolia
    assert "HYDE 18.7" in ask("hide_a_count", country="Scotland", year=1801)[1]      # a count that only the map up to 1800 uses
    text = ask("hide_a_count", country="Italy", year=1900)[1]
    assert "a number out of a data set" in text


def test_the_record_after_1800_is_that_of_the_tests():
    t = om.table("tests_after_1800").dropna(subset=["our_rule"])
    k = t[t.kind == "count"]
    text = ask("how_reliable")[1]
    for q in (k, t):
        assert f"{q.groupby('country').our_rule.mean().mean():.1f} % against {q.groupby('country').HYDE.mean().mean():.1f} %" in text and f"closer in {(q.our_rule < q.HYDE).sum()}." in text
