import importlib.util
import json
import re
import shlex
import subprocess
import sys

import numpy as np
import pandas as pd
import pytest

from hidden_census import __version__, openmap as om


def load(name):
    """One of the scripts in open_map/how_it_was_made."""
    spec = importlib.util.spec_from_file_location(name, om.DATA / "how_it_was_made" / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_every_number_can_be_worked_out_again():
    m = om.rebuild().merge(om.table("estimates"), on=["region_id", "year"], suffixes=("", "_file"))
    assert len(m) == len(om.table("estimates")) == len(om.YEARS) * len(om.table("regions"))
    for c in ("people", "low", "high"):
        assert (np.abs(m[c] - m[c + "_file"]) <= .006 * m[c + "_file"] + 1).all()   # the file has three digits
    assert (m.evidence == m.evidence_file).all()


def test_the_column_of_hyde_fits_hydes_own_table():
    h = om.table("hyde").set_index("region_id")
    for r in om.table("estimates").itertuples():
        assert r.hyde_people == round(float(f"{h.at[r.region_id, str(r.year)]:.3g}")), (r.region_id, r.year)


def test_the_hidden_counts_of_china_are_those_of_the_open_map():
    units = om.table("counts").query("country == 'China'").groupby("count").size()
    t = om.table("tests").query("country == 'China' and hidden_year < 1393")
    assert len(t) == 5 and all(r.units == units[str(r.hidden_year)] for r in t.itertuples())   # the full map has 319 units in 1102


def test_regions_add_up_to_the_country_and_ranges_hold_the_estimate():
    e, t = om.table("estimates"), om.table("countries").set_index(["country", "year"])
    s = e.groupby(["country", "year"]).people.sum()
    assert np.allclose(s, t.people.reindex(s.index), rtol=.01)
    assert ((e.low <= e.people) & (e.people <= e.high)).all()


def test_every_count_has_a_source_and_a_place():
    c, p, s = om.table("counts"), om.table("places"), om.table("sources")
    assert set(c.source_id) | {k for v in om.table("counts_after_1800").source_id for k in v.split(";")} <= set(s.source_id) and s.link.str.startswith("http").all() and s.licence.notna().all()
    assert set(p.region_id) <= set(om.table("regions").region_id)
    own = c[(c.country != "China") & (c.unit != "rest")]
    assert set(map(tuple, own[["country", "count", "unit"]].values)) <= set(map(tuple, p[["country", "count", "unit"]].values))
    assert p[p.country != "China"].part.between(0, 1).all()


def test_printed_totals():
    p = om.table("printed_counts")
    total = lambda c, y: p[(p.country == c) & (p.year == y)].number.sum()
    assert total("Netherlands", 1795) == 2078487 and total("Netherlands", 1830) == 2613487 and total("Netherlands", 1849) == 3056879
    assert [total("Sweden", y) for y in (1751, 1772, 1800, 1830, 1860)] == [1785727, 2025037, 2347303, 2888082, 3859728]
    assert total("Denmark", 1801) == 929001
    h = p[p.country == "Kingdom of Hungary"].assign(florins=lambda d: np.where(d.unit == "Slavonia", d.number / 2, d.number))
    # 1494: the smokes of Slavonia are written as 31,225, their tax as 16,112 1/2, which is 500 more than half of them; the editor's total uses the tax
    assert h[h.year == 1494].florins.sum() + 500 == pytest.approx(206579.5, abs=1)
    # 1495: Slavonia paid the half florin twice
    assert h[h.year == 1495].florins.sum() + 14695 == pytest.approx(219686, abs=4)


def test_older_counts_add_up_and_are_on_the_map():
    m = load("older_counts")
    d = pd.read_csv(om.DATA / "how_it_was_made" / "older_counts.csv", dtype=str, keep_default_na=False)
    d["n"] = d.as_printed.map(m.number)
    known = {("Kingdom of Naples, provinces", "1561"): 110, ("Italian states", "about 1770"): 30000}   # mistakes of the old books; the second table is not used
    for k, g in d[d.role != "single"].groupby(["table", "year_printed"]):
        assert (g.role == "total").sum() == 1
        assert g.n[g.role == "part"].sum() - g.n[g.role == "total"].sum() == pytest.approx(known.get(k, 0), abs=.01), k
    assert not (d["count"][d.table.eq("Italian states") & d.year_printed.eq("about 1770")] != "").any() and (d.remark[(d["count"] == "") & (d.role == "part")] != "").sum() > 0
    assert not (d["count"][d.counted.str.contains("assumed")] != "").any()   # a guess of the author is no count
    counts, places, _ = m.tables()   # what the script makes is what stands in the tables
    c, p = om.table("counts"), om.table("places")
    key = ["country", "count", "unit"]
    assert np.allclose(counts.merge(c, on=key + ["year", "source_id"], how="left").eval("number_x - number_y"), 0) and len(counts) == c["count"].isin(set(counts["count"])).sum()
    assert np.allclose(places.merge(p, on=key + ["region_id"], how="left").eval("part_x - part_y"), 0) and len(places) == p["count"].isin(set(places["count"])).sum()
    assert places.groupby(["count", "region_id"]).part.sum().max() < 1.001   # nobody lives in two old units
    # Switzerland: around 1798 all 26 cantons, 0.03 % less than the book adds up for the whole country (1,668,919, page 55; 1,424,243 + 244,676, page 56, where the printed total is 951 higher)
    swiss = counts[counts.source_id == "schuler"].groupby("count")
    assert swiss.size().to_dict() == {"Swiss cantons 1678": 3, "Swiss cantons 1749": 9, "Swiss cantons 1768": 16, "Swiss cantons 1798": 26}
    assert swiss.number.sum()["Swiss cantons 1798"] == pytest.approx(1668919, rel=.0005)
    at = d[(d.source_id == "schuler") & (d["count"] != "")]
    assert (at.year_printed.str[:4].astype(int) - at.year.astype(int)).abs().max() <= 15
    # the Kingdom of Naples is the same land in every table. Only the Pope's town of Benevento, 11 % of its province, comes in with the count of 1800
    naples = "Naples|Terra di Lavoro|Principato|Molise|L'Aquila|Teramo|Chieti|Capitanata|Terra d|Basilicata|Calabria|Catanzaro"
    land = [q.groupby("region_id").part.sum().round(3) for q in (places[places["count"] == "provinces of Naples 1788"], places[places["count"].eq("Italian states 1550") & places.unit.eq("Kingdom of Naples")], p[p["count"].eq("provinces 1800") & p.unit.str.contains(naples)])]
    land[2]["ITA:Benevento"] -= .11
    assert land[0].to_dict() == pytest.approx(land[1].to_dict()) and land[0].to_dict() == pytest.approx(land[2].to_dict())


def test_the_counts_of_france_1700_and_hungary_add_up_and_are_on_the_map():
    f, h = load("france_1700"), load("hungary_counties")
    # Hungary: every subtotal and both totals of the printed table
    t = h.table()
    for y, transylvania in ((1720, 864737), (1787, 1440986)):
        n = pd.to_numeric(t[f"people_{y}"])
        for region, g in t.assign(n=n).groupby("region"):
            if region != "Összefoglalás":
                assert g.n[g.role == "unit"].sum() == g.n[g.role == "subtotal"].sum(), (y, region)
        assert sum(h.units(y).values()) == n[t.unit == "Magyarország"].sum() == {1720: 1717861, 1787: 6467829}[y] and n[t.unit == "Erdély"].sum() == transylvania
    assert pd.to_numeric(t.people_1787)[t.unit.isin(["Magyarország", "Erdély", "Horvátország", "Határőrvidék"])].sum() == 9265185
    # France: the hearths of the districts against the printed total of every generality, and the slips of the book
    d = pd.read_csv(om.DATA / "how_it_was_made" / "france_hearths.csv", dtype=str, keep_default_na=False)
    d["n"] = pd.to_numeric(d.hearths)
    slips = {"Alsace": 300, "Bordeaux": -10, "Franche-Comté": -15255, "Montauban": -10, "Aix": -3329}   # Franche-Comté counts Vesoul twice, Aix prints its total twice, Montauban leaves out fractions
    for g, x in d.groupby("generality"):
        assert x.n[x.role == "unit"].sum() - x.n[x.role == "total"].sum() == slips.get(g, 0), g
    p = pd.read_csv(om.DATA / "how_it_was_made" / "france_parishes.csv")
    assert set(p.region) <= set(om.table("regions").query("country == 'France'").region) | {"Savoie", "Haute-Savoie"}
    assert set(p.kind) == {"parish", "town"} and p[p.kind == "town"].set_index("place").district.reindex(["Lyon", "Toulouse", "Montpellier"]).tolist() == ["Lyon: Lyon", "Toulouse: Toulouze", "Montpellier: Montpellier"]
    assert set((d.generality + ": " + d.unit)[d.regions == "parishes"].replace("Montpellier: Haut Vivarais", "Montpellier: Viviers")) <= set(p.district)
    b = "Burgundy with Bresse"
    assert f.provinces([b], ())[b][0] == 4 * d.n[(d.generality == "Dijon") & (d.role == "total")].item() and f.provinces((), ())[b][0] == 1266359
    assert not set(f.LEFT_OUT) & (set(f.CORRECT) | set(f.provinces())) and len(f.provinces()) + len(f.LEFT_OUT) == len(f.provinces((), ())) == 29
    # what the scripts make is what stands in the tables
    c, q, key = om.table("counts"), om.table("places"), ["country", "count", "unit"]
    for counts, places in (f.tables(), h.rows()):
        m = counts.merge(c, on=key + ["year", "source_id", "counted", "kind"], how="left")
        assert np.allclose(m.number_x - m.number_y, 0) and len(counts) == (c["count"].isin(set(counts["count"])) & c.country.isin(counts.country)).sum()
        assert np.allclose(places.merge(q, on=key + ["region_id"], how="left").eval("part_x - part_y"), 0) and len(places) == (q["count"].isin(set(places["count"])) & q.country.isin(places.country)).sum()
        assert places.groupby(["count", "region_id"]).part.sum().max() < 1.002
    # a province keeps its people: only seven districts of Alsace lie in Germany today
    n = f.tables()[0].assign(province=lambda x: x.unit.str.split(", in ").str[0]).groupby("province").number.sum()
    for u, (people, _, _) in f.provinces().items():
        assert n[u] == pytest.approx(people, abs=1) or (u == "Alsace" and .97 * people < n[u] < people)


def test_the_parts_of_naples_come_from_the_list_of_towns():
    """Which part of a region of today lay in which old province of Naples is worked out from the towns of 1561, for the counts of 1505 to 1788 and for that of 1793."""
    m, n, o = load("older_counts"), load("naples_parts"), load("data_open")
    t = pd.DataFrame(n.towns())
    names = set(om.table("regions").query("country == 'Italy'").region)
    assert set(t.province_today) - {""} <= names and set(t.source_id) == {"mazzella", "giustiniani"} and not t.duplicated(["old_province", "page", "town", "hearths", "place_today", "remark"]).any()
    h = t.assign(hearths=t.hearths.astype(int))
    assert h.hearths[h.province_today == ""].sum() < .015 * h.hearths.sum()   # not found
    printed = om.table("printed_counts").query("country == 'Italy' and year == 1561 and source_id == 'mazzella'").set_index("unit").number
    added = h.groupby("old_province").hearths.sum()
    assert (added.reindex(printed.index) / printed - 1).drop("Principato Citra").abs().max() < .06   # Principato Citra lacks a page in the scan
    old = {}
    for line in m.NAPLES.splitlines():
        unit, regions = line.split(": ")
        old[unit.replace(" with Naples and its villages", "")] = {a: float(b or 1) for a, b in (re.fullmatch(r"(.*?)(?: (\.\d+))?", x).groups() for x in regions.split(", "))}
    both = old.pop("Abruzzo")
    parts = n.parts()
    assert old == {k: pytest.approx(v) for k, v in parts.items()}
    basilicata = om.table("places").query("country == 'Italy' and region_id == 'ITA:Matera' and unit == 'Basilicata'").set_index("count").part.to_dict()
    assert {k[-4:]: v for k, v in basilicata.items()} == {"1505": .83, "1561": .83, "1595": .83, "1669": 1, "1788": 1, "1800": 1}   # the town of Matera moved
    assert both == pytest.approx({r: sum(parts[k].get(r, 0) for k in ("Abruzzo Citra", "Abruzzo Ultra")) for r in both})
    p = om.table("places")
    in_table = {u: g.set_index("region_id").part.to_dict() for u, g in p[p["count"] == "provinces 1800"].groupby("unit")}
    spelled = {"Crotene": "Crotone", "Barletta-Andria Trani": "Barletta-Andria-Trani"}
    script = {u: {spelled.get(a, a): float(b or 1) for a, _, b in (x.partition(":") for x in w.split(","))} for u, _, _, w in (line.split(" | ") for line in o.IT1800.split("\n"))}
    for unit, want in n.parts_1793().items():
        assert script[unit] == pytest.approx(want) and in_table[unit] == pytest.approx({"ITA:" + r: x for r, x in want.items()}), unit


def test_questions():
    a = om.people("Florence", 1600)
    assert a["region_id"] == "ITA:Firenze" and a["low"] < a["people"] < a["high"] and a["counts"]
    assert om.people("Hangzhou", 1102)["closest_count"] == 1102
    assert om.people(lat=48.2, lon=16.4, year=1527)["region_id"] == "AUT:Niederösterreich"
    assert om.people("Yorkshire", 1377)["interpolated"]
    assert 5e6 < om.country("France", 1350)["people"] < 3e7
    assert om.people("Beijing", 1800)["region"] == "Shuntian Fu"
    with pytest.raises(LookupError, match="several regions"):
        om.people("Suzhou", 1500)   # Suzhou Fu in Jiangsu and Su Zhou in Gansu
    with pytest.raises(LookupError):
        om.people("Atlantis", 1500)
    with pytest.raises(LookupError):
        om.people(lat=30.3, lon=120.2, year=1500)   # China has no cells
    for y in (999, 2021):
        with pytest.raises(ValueError, match="1000 to 2020"):
            om.people("Florence", y)


def test_great_disasters_between_the_centuries():
    d = om.table("disasters")
    assert ((0 <= d.low) & (d.low <= d.share_lost) & (d.share_lost <= d.high) & (d.high < 1)).all() and (d.start <= d.end).all() and d.source.notna().all()
    assert all(len(v) for v in om._where().values())   # every place is on the map
    n = lambda y: om.area("Tuscany", y)
    assert n(1351)["people"] < .8 * n(1347)["people"] and any(x["disaster"] == "Black Death" for x in n(1351)["disasters"])
    assert om.area("Germany", 1650)["people"] < .8 * om.area("Germany", 1630)["people"]
    for y in (1300, 1400, 1600):   # nothing changes at the centuries
        assert om.people("Firenze", y)["people"] == om.table("estimates").set_index(["region_id", "year"]).people[("ITA:Firenze", y)]
    assert n(1399)["people"] == pytest.approx(n(1400)["people"], rel=.08)
    c = om._country("Italy").at(1650).share.sum()
    assert c == pytest.approx(1)
    assert om.people("Hangzhou", 1650)["disasters"] == [] and "East Asia" in " ".join(om.people("Hangzhou", 1650)["notes"])
    assert list(om.over_time("Tuscany", [1340, 1351]).year) == [1340, 1351]
    assert om.people("Wien", 1700)["region_id"] == "AUT:Niederösterreich"


def test_hiding_a_count_really_hides_it():
    full, less = om.Country("Italy"), om.Country("Italy", hide=(1595,))
    assert 1595 in full.shares and 1595 not in less.shares
    r, t = om.hide("Italy", 1595), om.table("tests")
    t = t[(t.country == "Italy") & (t.hidden_year == 1595)].iloc[0]
    assert (r["our_rule"], r["HYDE"]) == (t.our_rule, t.HYDE)


def test_description_fits_the_files():
    d = json.loads((om.DATA / "datapackage.json").read_text(encoding="utf-8"))
    for r in d["resources"]:
        assert [f["name"] for f in r["schema"]["fields"]] == list(pd.read_csv(om.DATA / r["path"], nrows=1).columns)


def test_places_together():
    a = om.area(["West Flanders", "East Flanders"], 1500)
    assert a["low"] < a["people"] < a["high"] and a["percent_with_a_close_count"] == 100
    one = om.area(["ITA:Firenze"], 1600), om.people("ITA:Firenze", 1600)
    assert all(abs(one[0][k] / one[1][k] - 1) < .006 for k in ("people", "low", "high"))
    assert om.area(["England", "Wales"], 1700)["people"] == om.area(["England and Wales"], 1700)["people"]
    t = om.over_time("Scotland")
    assert list(t.year) == om.YEARS and t.attrs["counts"][:2] == [1755, 1801] and t.attrs["other"][0] > 1801
    e = om.table("countries")
    e = e[(e.year == 1500) & ~e.country.isin(om.EAST_ASIA)]
    assert om.area("Europe", 1500)["people"] == pytest.approx(e.people.sum(), rel=.01) and om.area("Europe", 1500)["low"] == pytest.approx(e.low.sum(), rel=.01)
    assert any("north-west" in n for n in om.area("Turkey", 1500)["notes"])
    assert set(sum(om.GROUPS.values(), [])) <= set(om.table("countries").country)
    assert len(om.resolve("Sichuan")) == 26 and len(om.resolve("48.2, 16.4")) == 1


def test_the_instructions_name_commands_that_exist():
    text = "".join((om.DATA.parent / f).read_text(encoding="utf-8") for f in ("AGENTS.md", "open_map/README.md"))
    commands = {re.sub(r"\s+#.*", "", c).strip() for c in re.findall(r"python -m hidden_census [^`\n|]+", text)}
    commands = {c for c in commands if "<" not in c and "rebuild" not in c}
    assert len(commands) >= 10
    for c in commands:
        p = subprocess.run([sys.executable, *shlex.split(c)[1:]], cwd=om.DATA.parent, capture_output=True, text=True, encoding="utf-8")
        assert p.returncode == 0 and p.stdout, c


def test_the_citation_is_the_same_everywhere():
    root = om.DATA.parent
    cff = dict(re.findall(r'^([a-z-]+): "?(.+?)"?$', (root / "CITATION.cff").read_text(encoding="utf-8"), re.M))
    cite = f'"{cff["title"]}, version {cff["version"]}, {cff["url"]}", {cff["license"].replace("CC-BY-SA-", "CC BY-SA ")}'
    assert cff["version"] == __version__ and cite in (root / "AGENTS.md").read_text(encoding="utf-8")


def test_every_table_and_module_is_packed():
    """The installed map and the one-click file hold only what is named there. Without this the map after 1800 would have been missing in both."""
    text = (om.DATA.parent / "pyproject.toml").read_text(encoding="utf-8")
    tables = [f.name for f in (om.DATA.parent / "open_map").iterdir() if f.is_file()]
    assert not [n for n in tables if f'"open_map/{n}" = "hidden_census/open_map/{n}"' not in text]
    one_click = (om.DATA.parent / "tools/build_extension.py").read_text(encoding="utf-8")
    assert all(f'"{n}.py"' in one_click for n in ("__init__", "openmap", "after_1800", "mcp_server"))


def test_a_region_where_nobody_lived():
    d = om.over_time("CHN:318", [1100, 1800, 2020])   # 0 people in 1100
    assert d.people[0] == 0 < d.people[1] < d.people[2]


def test_a_hidden_count_does_not_come_back_through_the_map_of_1800():
    """Counts soon after 1800 also divide the map of 1800, where the rule after 1800 starts."""
    from hidden_census import after_1800 as A
    k, _, again, m = A.without("Poland", "Prussian provinces in 1817")
    assert again == [1817]
    full = A.of("Poland")
    assert any(abs(m.anchors[i][0].log - full.anchors[i][0].log) > .01 for i in k.region_id)
    t = om.table("tests_after_1800").set_index(["country", "hidden"]).our_rule
    assert A.hidden("Poland", "Prussian provinces in 1817")["wrong"]["our_rule"] == t["Poland", "Prussian provinces in 1817"]


def test_a_published_total_does_not_move_a_region_with_its_own_number():
    x = om.people("Taiwan Fu", 1900)
    assert 2_700_000 < x["people"] < 2_900_000 and x["closest_kind"] == "estimate"
