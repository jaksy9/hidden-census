"""The full map in research/atlas and the open map must say the same where they use the same old table."""
import importlib.util
import re

from hidden_census import openmap as om

NAMES = {"Crotene": "Crotone", "Barletta-Andria Trani": "Barletta-Andria-Trani"}   # as the borders of the full map spell them -> as the open map does


def test_the_provinces_of_naples_in_1561_are_the_same_in_both_maps():
    f = om.DATA.parent / "research" / "atlas" / "data_new.py"
    spec = importlib.util.spec_from_file_location("data_new", f)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    full = {}
    for line in m.IT1561.split("\n"):
        unit, number, places = line.split(" | ")
        parts = {}
        for x in places.split(","):
            region, _, part = x.partition(":")
            assert region not in NAMES.values() and re.fullmatch(r"(\.\d+)?", part), x   # build.py would leave out such a region or part and say so only in its log
            parts["ITA:" + NAMES.get(region, region)] = float(part or 1)
        full[unit] = float(number), parts
    c, p = (t[t["count"] == "provinces of Naples 1561"] for t in (om.table("counts"), om.table("places")))
    number = c.set_index("unit").number.to_dict()
    assert full == {u: (number[u], g.set_index("region_id").part.to_dict()) for u, g in p.groupby("unit")}
