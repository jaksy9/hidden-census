"""The counts after 1800 in research/timespan/counts: up to date, complete, and equal to the printed totals."""
import ast
import csv
import hashlib
import importlib.util
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HERE = ROOT / "research" / "timespan" / "counts"
sys.path.insert(0, str(HERE))
from shares import austria_1857  # noqa: E402

# the copied tables, the links of 1858 and the parts of the old districts as they were when they had been checked: who changes one changes its line here too
CHECKED = {
    "districts_1897.csv": "689d794b64ec883f",
    "plase_1930.csv": "22e1459e099566ff",
    "districts_1858.csv": "f6e420fdaaa255ff",
    "printed/bessarabia_1930.csv": "19462912b804921c",
    "printed/bessarabia_1930_villages.csv": "1e91035e7a59cb1b",
    "printed/east_prussia.csv": "7312a8d1cd7f3ec8",
    "printed/faroe.csv": "f3b9fd0995106c54",
    "printed/russia_1858.csv": "786ba4af77f72236",
    "printed/russia_1897.csv": "cbf3e1776f5ed91c",
    "printed/seats_1897.csv": "7a6ee6bd1c5fa428",
    "printed/turkey_1927.csv": "ca628e4c27c39a0a",
    "printed/turkey_1950.csv": "9aad538479eea6e6",
    "printed/ussr_1975.csv": "6b688734964e955b",
}
# people of 1897 inside later borders, in thousands: Население СССР 1973 (Moscow 1975), pages 10 to 13. Lithuania there with the German land round Klaipėda
IN_1897 = {"BLR": 6673, "EST": 975, "MDA": 1615, "LTU": 2536, "LVA": 1929}


def read(path):
    return list(csv.DictReader(open(path, encoding="utf-8")))


def test_the_tables_are_up_to_date():
    done = subprocess.run([sys.executable, str(HERE / "make.py"), "--check"], capture_output=True, text=True, encoding="utf-8")
    assert done.returncode == 0, done.stdout + done.stderr


def test_the_copied_numbers_are_the_checked_ones():
    for name, code in CHECKED.items():
        assert hashlib.sha256((HERE / name).read_text(encoding="utf-8").encode()).hexdigest()[:16] == code, name


def test_the_districts_of_1897_lie_in_the_right_country():
    for country, printed in IN_1897.items():
        ours = sum(int(c["number"]) for c in read(HERE / "counts.csv") if c["count"] == "districts 1897" and c["unit"].startswith(country))
        assert abs(ours / printed / 1000 - 1) < (.04 if country in ("BLR", "LTU") else .02), (country, ours)


def test_every_unit_has_a_source_and_a_place():
    regions = {r["region_id"] for r in read(ROOT / "open_map" / "regions.csv")}
    sources = {r["source_id"] for r in read(HERE / "sources.csv")}
    places = defaultdict(list)
    for p in read(HERE / "places.csv"):
        assert p["region_id"] in regions and 0 < float(p["part"]) <= 1, p
        places[p["count"], p["unit"]].append(p)
    counts = read(HERE / "counts.csv")
    part_2 = {r["source_id"] for f in ("hanze", "censuses", "before_1870", "eastern_1900", "east_asia", "rest") for r in read(HERE / f / "counts.csv")}
    assert {c["source_id"] for c in counts} | part_2 | {"un_wpp2024", "geoboundaries2026", "hyde321", "ipn2024", "lau2010", "hcbp2026", "hyde35", "geonames2026", "sablin2015",
                                                       "naturalearth2026", "hungarycounties2026", "korea1935", "qingshigao1928", "zhwiki2026",
                                                       "geoboundaries_china2017", "last_censuses", "histogis2021", "freistadt1900"} == sources
    assert {(c["count"], c["unit"]) for c in counts} == set(places)
    assert all(int(c["number"]) > 0 for c in counts)


def test_no_count_gives_a_region_two_numbers():
    seen = [(c["count"], c["year"], c["unit"]) for c in read(HERE / "counts.csv")]
    assert len(seen) == len(set(seen))


def test_only_the_known_differences_from_the_printed_totals():
    off = {(r["year"], r["unit"]): int(r["difference"]) for r in read(HERE / "tables.csv") if r["difference"] != "0"}
    assert off == {("1897", "Таврическая губерния"): -101153, ("1897", "Ставропольская губерния"): -47780,
                   ("1858", "Архангельская губ."): -100, ("1858", "Тобольская губернія"): -36865}


def test_no_district_is_lost_and_every_one_is_divided_completely():
    for name, old, unit in (("districts_1897.csv", "russia_1897.csv", ("governorate", "unit")), ("plase_1930.csv", "bessarabia_1930.csv", ("county", "unit"))):
        parts = defaultdict(float)
        for r in read(HERE / name):
            parts[tuple(r[k] for k in unit)] += float(r["part"])
        assert all(abs(p - 1) < .002 for p in parts.values()), name
        printed = {tuple(r[k] for k in unit) for r in read(HERE / "printed" / old) if r["unit"] != "TOTAL" and r.get("level", "plasa") in ("plasa", "town")}
        assert printed == set(parts), name
    new = {(r["governorate"], r["unit"]) for r in read(HERE / "printed/russia_1897.csv")}
    links = read(HERE / "districts_1858.csv")
    assert all(tuple(d.split(":")) in new for r in links for d in r["districts_1897"].split("|") if d)
    assert {r["unit"] for r in links if not r["districts_1897"]} == {"Земля Уральскаго К. В.", "Ставропольскій", "Кизлярскій", "Пятигорскій"}
    assert {(r["governorate"], r["unit"]) for r in links} == {
        (r["governorate"], r["unit"]) for r in read(HERE / "printed/russia_1858.csv") if r["unit"] not in ("TOTAL", "Всего")}


def test_nobody_is_lost_on_the_coast():
    # these governorates reach beyond our map, all others lie wholly on it
    edge = {"Архангельская", "Астраханская", "Кубанская", "Оренбургская", "Пермская", "Самарская", "Ставропольская", "Терская", "Тобольская", "Уфимская",
            "Черноморская"}
    assert {r["governorate"].split()[0] for r in read(HERE / "districts_1897.csv") if not r["region_id"]} <= edge
    # one district that is a region of today
    old = {y: next(int(r["people"]) for r in read(HERE / f"printed/russia_{y}.csv") if r["unit"].startswith("Эзельск")) for y in (1858, 1897)}
    assert old == {int(c["year"]): int(c["number"]) for c in read(HERE / "counts.csv") if c["unit"] == "EST:Saare"}


def test_no_district_crosses_a_border_that_is_kept():
    lies = defaultdict(set)
    for r in read(HERE / "districts_1897.csv"):
        lies[r["governorate"].split()[0]].add(r["region_id"])
        lies[r["unit"]].add(r["region_id"])
    of = lambda name, *countries: {r for r in lies[name] if r.startswith(countries)}
    assert not of("Ковенская", "LVA") and not of("Виленская", "LVA") and not of("Курляндская", "LTU")
    assert not of("Верросский", "LVA", "RUS")
    assert {r for r in lies["Бессарабская"] if not r.startswith("MDA")} == {"UKR:Odessa", "UKR:Chernivtsi"}
    assert {u for u in ("Хотинский", "Сорокский", "Бельцский", "Оргеевский", "Кишиневский") if "UKR:Odessa" in lies[u]} == set()
    assert not of("Ямпольский", "MDA") and not of("Гродненская", "POL:Lublin") and not of("Волынская", "POL")
    assert of("Мезенский", "RUS:Murmansk") == set()


def test_as_many_people_come_out_as_go_in():
    parts, on_map = defaultdict(list), {c["unit"] for c in read(HERE / "counts.csv") if c["count"] == "districts 1897"}
    for r in read(HERE / "districts_1897.csv"):
        parts[r["governorate"], r["unit"]].append((r["region_id"], float(r["part"])))
    go_in = 101153 + sum(int(r["people"]) * p for r in read(HERE / "printed/russia_1897.csv") if r["unit"] != "TOTAL"
                         for region, p in parts[r["governorate"], r["unit"]] if region in on_map)
    come_out = sum(int(c["number"]) for c in read(HERE / "counts.csv") if c["count"] == "districts 1897")
    assert abs(come_out / go_in - 1) < .001


# part 2: HANZE 2 and single censuses. compared.csv and printed_1900.csv as they were when they had been checked
CHECKED_2 = {"hanze/printed_1900.csv": "d733ba589e18f6ea", "hanze/units.csv": "7deb5071c6a19425", "hanze/counts.csv": "c5f3b76bc98ee218",
             "hanze/places.csv": "1c14c81b1b04d9f1", "censuses/printed/ireland.csv": "254cb90d42e5e5e8", "hanze/cuts.csv": "6bc6b405f7debd42",
             "censuses/printed/sweden.csv": "74398caf48c66446", "censuses/printed/greece_1907.csv": "1475c194cae5c506", "censuses/printed/england_wales_1901.csv": "a2f8255d0f56eeb1",
             "censuses/printed/scotland_1901.csv": "64a66c08d137e244", "censuses/printed/scotland_1951.csv": "a56feed06fbaaf7c", "censuses/printed/portugal_1911.csv": "938fc61d60241300",
             "censuses/districts_1951.csv": "11bdc8cf78c32f91", "censuses/councils.csv": "76aa7ffa7b105fc2", "hanze/portugal.csv": "0d24fe0ae6ad862b"}


def table(path):
    with open(HERE / path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_parts_2_and_3_are_the_checked_ones():
    now = {n: hashlib.sha256((HERE / n).read_bytes()).hexdigest()[:16] for n in CHECKED_2}
    assert now == CHECKED_2


def test_single_censuses_are_up_to_date_and_add_up():
    run = subprocess.run([sys.executable, str(HERE / "censuses" / "make.py"), "--check"], capture_output=True, text=True)
    assert run.returncode == 0, run.stdout + run.stderr


def test_part_2_fits_the_map_and_its_sources():
    regions = {r["region_id"] for r in csv.DictReader(open(ROOT / "open_map" / "regions.csv", encoding="utf-8"))}
    sources = {r["source_id"] for r in table("sources.csv")}
    for folder in ("hanze", "censuses"):
        counts, places = table(folder + "/counts.csv"), table(folder + "/places.csv")
        units = [(r["count"], r["unit"]) for r in counts]
        assert len(units) == len(set(units)) and set(units) == {(r["count"], r["unit"]) for r in places}
        assert {r["region_id"] for r in places} <= regions and {r["source_id"] for r in counts} <= sources
        assert all(int(r["number"]) > 0 for r in counts)
        # nobody is counted twice: the parts of a region in one count are never more than the whole region
        parts = defaultdict(float)
        for r in places:
            assert 0 < float(r["part"]) <= 1
            parts[r["count"], r["region_id"]] += float(r["part"])
        assert max(parts.values()) < 1.0015


def test_units_with_other_borders_than_our_regions():
    cuts, places = table("hanze/cuts.csv"), table("hanze/places.csv")
    assert len(cuts) == 15 and len({r["region_id"] for r in cuts}) == 12
    part = {(r["count"][-4:], r["unit"], r["region_id"]): float(r["part"]) for r in places}
    for r in cuts:
        for year in ("1870", "2000", "2020"):
            if (year, r["counted_in"], r["counted_in"]) in part:
                assert part[year, r["counted_in"], r["region_id"]] == float(r["part_" + year])
    # Heby lies in our Västmanland, HANZE has it in Uppsala, and so for Knin, which lies in our Zadar
    assert part["2000", "SWE:Uppsala", "SWE:Västmanland"] == .054 and part["2000", "SWE:Västmanland", "SWE:Västmanland"] == .946
    assert .6 < part["1870", "HRV:Zadarska", "HRV:Zadarska"] < .7
    # Heby had 13,653 people in 2000 (Statistics Sweden)
    west = next(int(r["number"]) for r in table("hanze/counts.csv") if r["year"] == "2000" and r["unit"] == "SWE:Västmanland")
    assert abs(west * .054 / .946 / 13653 - 1) < .05


def test_what_hanze_did_not_count_is_left_out():
    first = defaultdict(lambda: 9999)
    for r in table("hanze/places.csv"):
        if float(r["part"]) < .5:       # a piece that a neighbour's unit holds
            continue
        first[r["region_id"]] = min(first[r["region_id"]], int(r["count"][-4:]))
    for region, year in {"ROU:Cluj": 1930, "BGR:Varna": 1930, "KOS:Prizren": 1930, "ALB:Shkodër": 1930, "LTU:Vilniaus": 1960, "GRC:Kriti": 1930,
                         "POL:Masovian": 1930, "ITA:Trento": 1930, "AND:Encamp": 1950, "FRA:Nord": 1870, "SWE:Uppsala": 2000}.items():
        assert first[region] == year, region
    # Italian provinces that are younger than 1991 have a fixed share in HANZE, so they never stand alone before 1980
    alone = defaultdict(set)
    for r in table("hanze/places.csv"):
        alone[r["count"], r["unit"]].add(r["region_id"])
    for new in ("Lodi", "Monza e Brianza", "Lecco", "Biella", "Verbano-Cusio-Ossola", "Prato", "Rimini", "Fermo", "Crotone", "Vibo Valentia",
                "Barletta-Andria-Trani", "Olbia-Tempio", "Ogliastra", "Medio Campidano", "Carbonia-Iglesias"):
        assert {c for (c, _), regions in alone.items() if regions == {"ITA:" + new}} == {"HANZE 2, 2000", "HANZE 2, 2020"}, new
    # one number for all of Slovakia before 1960, and none for Greece in 1900
    slovakia = [r for r in table("hanze/places.csv") if r["count"] == "HANZE 2, 1900" and r["region_id"].startswith("SVK:")]
    assert len(slovakia) == 8 and len({r["unit"] for r in slovakia}) == 1
    assert not [r for r in table("hanze/counts.csv") if r["year"] == "1900" and r["unit"].startswith("GRC:")]


def test_around_1900_hanze_fits_the_printed_censuses():
    placed = defaultdict(set)
    for r in table("hanze/places.csv"):
        if float(r["part"]) >= .5:
            placed[r["count"], r["unit"]].add(r["region_id"])
    ours = [(placed[r["count"], r["unit"]], int(r["number"])) for r in table("hanze/counts.csv") if r["year"] == "1900"]
    ours += [(set(r["region_id"].split("; ")), int(r["number"])) for r in table("hanze/replaced.csv") if r["year"] == "1900" and r["region_id"][:3] in ("SCO", "WAL")]
    rows = table("hanze/printed_1900.csv")
    assert len(rows) == 188
    # Sweden is the miss: up to 19 % off, so its own counties take the place of HANZE (censuses/)
    sweden = {r["unit"]: int(r["number"]) for r in table("censuses/counts.csv") if r["count"] == "Sweden 1900"}
    hanze = {r["region_id"]: int(r["number"]) for r in table("hanze/replaced.csv") if r["year"] == "1900" and r["region_id"].startswith("SWE:")}
    assert set(sweden) == set(hanze) and max(abs(hanze[k] / n - 1) for k, n in sweden.items()) > .19
    assert not [r for r in table("hanze/counts.csv") if r["unit"].startswith("SWE:") and int(r["year"]) < 2000]
    off = {}
    for r in rows:
        want = set(r["region_id"].split("; "))
        off[r["region_id"]] = sum(number for regions, number in ours if regions <= want) / int(r["people"]) - 1
    # two more misses: old counties divided by land. So Scotland and Wales come from their own censuses (censuses/)
    assert {k for k, d in off.items() if abs(d) >= .06} == {"SCO:Scottish Borders", "WAL:Powys"}
    assert not [r for r in table("hanze/counts.csv") if r["unit"][:4] in ("SCO:", "WAL:")]


# part 3: Great Britain and Portugal
def numbers(count):
    return {r["unit"]: int(r["number"]) for r in table("censuses/counts.csv") if r["count"] == count}


def test_part_3_has_every_region_in_every_year():
    britain = {r["region_id"] for r in csv.DictReader(open(ROOT / "open_map" / "regions.csv", encoding="utf-8")) if r["region_id"][:3] in ("ENG", "WAL", "SCO")}
    assert len(britain) == 93
    held = defaultdict(float)
    for r in table("censuses/places.csv"):
        held[r["count"], r["region_id"]] += float(r["part"])
    for years, land in ((("1851", "1901", "1951", "2001", "2020"), "England and Wales"), (("1851", "1901", "1951", "2001", "2020"), "Scotland")):
        for year in years:
            for region in britain:
                if (region[:3] == "SCO") == (land == "Scotland"):
                    assert abs(held[f"{land} {year}", region] - 1) < .002, (year, region)
    for r in table("hanze/places.csv"):
        if r["country"] == "Portugal":
            held[r["count"], r["region_id"]] += float(r["part"])
    portugal = {k[1] for k in held if k[1].startswith("PRT:")}
    assert len(portugal) == 18
    for count in ("Portugal 1864", "Portugal 1900", "HANZE 2, 1950", "HANZE 2, 2000", "HANZE 2, 2020"):
        assert all(abs(held[count, region] - 1) < .001 for region in portugal), count


def test_part_3_adds_up_to_the_printed_totals():
    for count, total in {"England and Wales 1851": 17927609, "England and Wales 1901": 32527843, "England and Wales 1951": 43757888, "Scotland 1851": 2888742,
                         "Scotland 1901": 4472103, "Scotland 1951": 5095969, "Portugal 1864": 3829618, "Portugal 1900": 5016267}.items():
        assert sum(numbers(count).values()) == total, count


def test_districts_of_1951_lie_in_the_right_old_county():
    rows = table("censuses/districts_1951.csv")
    where = defaultdict(set)
    for r in rows:
        where[r["district"]].add(r["old_county"])
    for district, county in {"Lambeth": "Surrey", "Greenwich": "Kent", "Stepney": "Middlesex", "Gateshead": "Durham", "Barrow-in-Furness": "Lancashire", "Dudley": "Staffordshire",
                             "Bootle": "Lancashire", "Birkenhead": "Cheshire", "Penge": "Surrey"}.items():
        assert where[district] == {county}, (district, where[district])
    # Dudley was an island of Worcestershire: printed there in 1851 and 1901, but on our map a part of Staffordshire
    part = {(r["count"], r["unit"]): float(r["part"]) for r in table("censuses/places.csv") if r["region_id"] == "ENG:Staffordshire"}
    for year, dudley in (("1851", 37962), ("1901", 48733)):
        count = f"England and Wales {year}"
        whole = numbers(count)["Staffordshire"] / part[count, "Staffordshire"]
        assert abs(whole * part[count, "Worcestershire"] - dudley) < 100
    assert where["Birmingham, City of"] == {"Warwickshire", "Worcestershire", "Staffordshire"}
    # what the names do not settle is small in every county
    doubt, people = defaultdict(int), defaultdict(int)
    for r in rows:
        doubt[r["old_county"]] += int(r["doubt"])
        people[r["old_county"]] += int(r["people"])
    assert max(doubt[c] / people[c] for c in people) < .08 and sum(doubt.values()) < .01 * sum(people.values())


def test_portugal_is_divided_well_enough():
    """HANZE's units of 1900, divided like those of 1950 to 2020, against the printed census."""
    printed = {r["district"]: int(r["1900"]) for r in table("censuses/printed/portugal_1911.csv")[:-1]}
    divided = defaultdict(int)
    for r in table("hanze/portugal.csv"):
        divided[r["region_id"][4:].replace("Setúbal", "Lisboa")] += int(r["divided_1900"])
    assert set(divided) == set(printed) and max(abs(divided[d] / n - 1) for d, n in printed.items()) < .075


# part 4: Europe before 1870
CHECKED_4 = {"printed/austria_1857.csv": "d221ae9ac1f7faa7", "printed/croatia_1857.csv": "af469974c10e9fa5", "printed/france_1851.csv": "339c5715cb5b9993",
             "printed/gotha_1855.csv": "f9631ce758cd755e", "printed/italy_1861.csv": "db1ff3e023165f65", "printed/kolb_prussia_1849.csv": "a3b1ea4b809ffa25",
             "printed/papal_state_1853.csv": "a85a814c634515af", "printed/prussia_1849.csv": "91ce2f31b820bdc5", "printed/slovenia.csv": "666b001a1c369eea",
             "printed/spain_1857.csv": "6be163089273c6d6", "seats.csv": "7950ceca9a26507b", "divided.csv": "e27fd82f31e3c4e4",
             "covered.csv": "3749fca38ffc09f5", "by_map.csv": "c899af8a5a56f4cf"}


def test_part_4_is_the_checked_one_and_up_to_date():
    assert {n: hashlib.sha256((HERE / "before_1870" / n).read_bytes()).hexdigest()[:16] for n in CHECKED_4} == CHECKED_4
    run = subprocess.run([sys.executable, str(HERE / "before_1870" / "make.py"), "--check"], capture_output=True, text=True, encoding="utf-8")
    assert run.returncode == 0, run.stdout + run.stderr


def test_part_4_fits_the_map():
    regions = {r["region_id"] for r in table("../../../open_map/regions.csv")}
    counts, held, places = table("before_1870/counts.csv"), defaultdict(float), defaultdict(set)
    for r in table("before_1870/places.csv"):
        assert r["region_id"] in regions and 0 < float(r["part"]) <= 1, r
        held[r["region_id"]] += float(r["part"])
        places[r["count"], r["unit"]].add(r["region_id"])
    assert {(r["count"], r["unit"]) for r in counts} == set(places) and len(counts) == len(places) == 413 and len(held) == 450
    assert max(held.values()) < 1.02, max(held, key=held.get)
    assert all(r["kind"] == ("estimate" if "estimate" in r["counted"] else "count") and 1845 <= int(r["year"]) <= 1861 for r in counts)
    # these regions lay in two or three states, and together they hold all of it
    for region in ("Silesian", "Greater Poland", "Kuyavian-Pomeranian", "Lesser Poland", "Subcarpathian"):
        assert abs(held["POL:" + region] - 1) < .01, region
    # every region of these countries has a number
    for land in ("AUT", "BEL", "CHE", "CZE", "DEU", "DNK", "FRA", "HRV", "HUN", "ITA", "LUX", "NOR", "POL", "SVK", "SVN"):
        assert {r for r in regions if r.startswith(land + ":")} <= set(held), land


def test_part_4_loses_nobody():
    """The districts go into the regions completely: the regions of a land have the people that its districts had."""
    people = {(r["land"], r["kreis"], r["district"]): int(r["people"]) for r in table("before_1870/printed/austria_1857.csv") if r["district"] != "Total"}
    inside = defaultdict(float)
    for file, ways in (("divided.csv", ("by_town", "by_cells", "part")), ("by_map.csv", ("by_land", "by_hyde", "by_places", "part"))):
        parts = defaultdict(lambda: [0] * len(ways))
        for r in table("before_1870/" + file):
            for i, way in enumerate(ways):
                parts[r["land"], r["kreis"], r["unit"]][i] += float(r[way])
        assert all(abs(x - 1) < .006 for unit in parts.values() for x in unit), file
    rows = austria_1857()
    assert {(r["land"], r["kreis"], r["unit"]) for r in rows} == {u for u in people if u[0] != "Croatian-Slavonian Military Frontier"}
    for r in rows:
        inside[r["region_id"]] += people[r["land"], r["kreis"], r["unit"]] * float(r["part"])
    assert abs(sum(inside.values()) - sum(n for u, n in people.items() if u[0] != "Croatian-Slavonian Military Frontier")) < 100
    ours = {r["unit"]: int(r["number"]) for r in table("before_1870/counts.csv") if r["count"] == "Austria 1857"}
    assert all(abs(ours[region] - inside[region]) < 1 for region in ours)
    left = {region[:3] for region in inside if region not in ours and inside[region] > 0}
    assert left == {"HRV", "SVN", "MNE", "ITA", "POL"}   # tables of their own; Pavia is with Piacenza in 1861; a strip of Lublin
    assert inside["POL:Lublin"] < 24000 and "POL:Lublin" not in ours


def test_part_4_the_two_ways_of_dividing_beside_the_offices():
    office = {r["county"]: int(r["1857"]) for r in table("before_1870/printed/croatia_1857.csv")}
    people = {(r["land"], r["kreis"], r["district"]): int(r["people"]) for r in table("before_1870/printed/austria_1857.csv")}
    found = defaultdict(float)
    for r in table("before_1870/divided.csv"):
        if r["land"] != "Prussia":
            found[r["region_id"]] += people[r["land"], r["kreis"], r["unit"]] * (float(r["by_town"]) + float(r["by_cells"])) / 2
    for region, county, miss in (("HRV:Krapinsko-Zagorska", "Krapinsko-zagorska", .11), ("HRV:Splitsko-Dalmatinska", "Splitsko-dalmatinska", .03),
                                 ("HRV:Šibensko-Kninska", "Šibensko-kninska", .20), ("HRV:Dubrovacko-Neretvanska", "Dubrovačko-neretvanska", .03)):
        assert abs(found[region] / office[county] - 1) < miss, region
    by_map = defaultdict(float)
    for r in austria_1857():
        by_map[r["region_id"]] += people[r["land"], r["kreis"], r["unit"]] * float(r["part"])
    for region, county, miss in (("HRV:Krapinsko-Zagorska", "Krapinsko-zagorska", .09), ("HRV:Splitsko-Dalmatinska", "Splitsko-dalmatinska", .04),
                                 ("HRV:Šibensko-Kninska", "Šibensko-kninska", .02), ("HRV:Dubrovacko-Neretvanska", "Dubrovačko-neretvanska", .04)):
        assert abs(by_map[region] / office[county] - 1) < miss, region


def test_the_old_maps_keep_to_the_rivers_and_lands():
    """The Mureș was the border of the Banat, so no part of Radna and Mako lies in Timiș. North of the Danube no district reaches into the old Serbia.
    And no border of the maps is in the repository, only parts."""
    where = defaultdict(set)
    for r in austria_1857():
        where[r["unit"]].add(r["region_id"])
    assert where["Radna"] == {"ROU:Arad"} and "ROU:Timis" not in where["Mako"] and where["Deutsch-Banater"] <= {"SRB:Južno-Banatski", "SRB:Srednje-Banatski", "SRB:Sremski"}
    assert not {"SRB:Branicevski", "SRB:Podunavski", "SRB:Macvanski"} & set().union(*where.values())
    assert list(table("before_1870/by_map.csv")[0]) == ["land", "kreis", "unit", "region_id", "by_land", "by_hyde", "by_places", "part"]
    assert list(table("eastern_1900/by_map.csv")[0]) == ["land", "unit", "region_id", "by_land", "by_hyde", "by_places", "part"]
    assert not [f for f in HERE.rglob("*") if f.suffix in (".geojson", ".shp", ".kml", ".gpkg")]


def test_part_4_draws_the_old_borders_of_poland_right():
    """Kalisz and Konin were Russian, a fifth to a quarter of Greater Poland. Subcarpathian was Austrian but for three communes. Ternopil fits part 1."""
    part = {(r["count"], r["unit"], r["region_id"]): float(r["part"]) for r in table("before_1870/places.csv")}
    assert .7 < part["Prussia 1849", "POL:Greater Poland", "POL:Greater Poland"] < .85
    assert part["Austria 1857", "POL:Subcarpathian", "POL:Subcarpathian"] == 1            # less than 5 % elsewhere counts as nothing
    russian = {(r["state"], r["region_id"]): float(r["of_region"]) for r in table("before_1870/covered.csv")}
    assert .01 < russian["Lublin", "POL:Subcarpathian"] < .04 and .1 < russian["Plock and Augustów", "POL:Kuyavian-Pomeranian"] < .16
    assert abs(part["Austria 1857", "UKR:Ternopil'", "UKR:Ternopil'"] + next(float(r["part"]) for r in table("places.csv") if (r["count"], r["region_id"]) == (
        "districts 1897", "UKR:Ternopil'")) - 1) < .01


# part 5: eastern and south-eastern Europe near 1900
CHECKED_5 = {"printed/bosnia_1895.csv": "78de5977ea8c7420", "printed/bukovina_1930.csv": "a6b46cbbc3bfe9ae", "printed/bulgaria_1881.csv": "4b39a20f01b6c937",
             "printed/galicia_1900.csv": "67e6e5c147b3c304", "printed/gotha_1900.csv": "2cc8c1cc74375a66",
             "printed/herta_1930.csv": "efc158cf186a8378",
             "printed/hungary_1900.csv": "b2f05ddaca8ae8cd", "printed/hungary_borders.csv": "c0d92767fa4de25b",
             "printed/poland_1897.csv": "e0c6e174f16722b1",
             "printed/romania_villages_1930.csv": "a65b8a2f0e880874", "printed/romania_1930.csv": "c7b569f021780965", "printed/serbia_1854.csv": "6ec2ba511c35232b",
             "printed/serbia_1900.csv": "e8f00b3ffe74ba2e", "printed/syrmia_1901.csv": "ceb341907ed09a98",
             "printed/tyrol_1900.csv": "344c5cf9f4c5e5e3", "seats.csv": "e709d3539ddf5677", "romania_villages.csv": "cb899fedd673614a",
             "serbia_places.csv": "6a9a0d9531108aa7", "serbia_parts.csv": "cdc454e8d93b1481", "divided.csv": "dffcdc7a61218efc",
             "covered.csv": "c41d13b19c92daa6", "by_map.csv": "20a5555cb924753a", "printed/silesia_1900.csv": "d54266a6cbc9cc01",
             "printed/freistadt_1900.csv": "fb0cd7c8f416e03e"}


def test_part_5_is_the_checked_one_and_up_to_date():
    assert {n: hashlib.sha256((HERE / "eastern_1900" / n).read_bytes()).hexdigest()[:16] for n in CHECKED_5} == CHECKED_5
    run = subprocess.run([sys.executable, str(HERE / "eastern_1900" / "make.py"), "--check"], capture_output=True, text=True, encoding="utf-8")
    assert run.returncode == 0, run.stdout + run.stderr


def test_part_5_fits_the_map():
    regions = {r["region_id"] for r in table("../../../open_map/regions.csv")}
    counts, places = table("eastern_1900/counts.csv"), table("eastern_1900/places.csv")
    unit = {(r["count"], r["unit"]): r for r in counts}
    assert len(unit) == len(counts) == 186 and set(unit) == {(r["count"], r["unit"]) for r in places}
    assert len({r["region_id"] for r in places}) == 186 and {r["region_id"] for r in places} <= regions
    assert all(r["kind"] == ("estimate" if "estimate" in r["counted"] else "count") and int(r["number"]) > 0 for r in counts)
    # nobody is counted twice: near 1900 and before it no region is held more than once
    held = defaultdict(float)
    for r in places:
        assert 0 < float(r["part"]) <= 1, r
        held[int(unit[r["count"], r["unit"]]["year"]) > 1890, r["region_id"]] += float(r["part"])
    assert max(held.values()) < 1.03, max(held, key=held.get)
    # every region of these countries has a number near 1900
    for land in ("ALB", "BIH", "BGR", "KOS", "MKD", "ROU", "SRB"):
        for region in (r for r in regions if r.startswith(land + ":")):
            assert held[True, region] > .9, region


def test_part_5_loses_nobody():
    """Every district is divided completely, and what comes out of whole countries is what the books print. Only the pieces named here
    are left out: each is less than 5 % of the people of a region of today."""
    parts = defaultdict(float)
    for r in table("eastern_1900/divided.csv") + table("eastern_1900/by_map.csv"):
        parts[r["land"], r["unit"]] += float(r["part"])
    assert sum(land == "Galicia" for land, _ in parts) == 80 and sum(land == "Austrian Silesia" for land, _ in parts) == 12
    silesia = {r["district"]: int(r["people"]) for r in table("eastern_1900/printed/silesia_1900.csv")}
    assert sum(silesia.values()) == 2 * silesia["Total"] == 2 * 680422
    # the Polish part of Freistadt is counted by its five places
    polish = sum(int(r["people"]) for r in table("eastern_1900/printed/freistadt_1900.csv"))
    part, = (float(r["part"]) for r in table("eastern_1900/by_map.csv") if (r["unit"], r["region_id"]) == ("Freistadt", "POL:Silesian"))
    assert polish == 6308 and abs(part * silesia["Freistadt"] - polish) < 70
    assert min(parts.values()) > .99 and max(parts.values()) < 1.01, min(parts, key=parts.get)
    ours = defaultdict(int)
    for r in table("eastern_1900/counts.csv"):
        ours[r["count"]] += int(r["number"])
    people = {r["unit"]: int(r["people"]) for r in table("eastern_1900/printed/hungary_1900.csv") if r["people"]}
    hungary = sum(people[r["unit"]] * float(r["part"]) for r in table("eastern_1900/divided.csv") if r["land"] == "Hungary" and r["region_id"][:3] in ("ROU", "SRB", "UKR"))
    syrmia = int(table("eastern_1900/printed/syrmia_1901.csv")[0]["people"])
    vukovar, = (int(r["number"]) for r in table("hanze/counts.csv") if (r["count"], r["unit"]) == ("HANZE 2, 1900", "HRV:Vukovarsko-Srijemska"))
    left_out = {"Romania 1899": 20411, "Bulgaria 1900": 5835, "Bulgaria 1880 and 1881": 4077, "Serbia 1854": 1323, "Kingdom of Poland 1897": 34056, "Galicia 1900": 40308}
    printed = {"Hungary 1900": hungary + syrmia - vukovar, "Romania 1899": 5956690, "Bulgaria 1900": 3744283, "Bulgaria 1880 and 1881": 2004023 + 815513,
               "Serbia 1854": next(int(r["people"]) for r in table("eastern_1900/printed/serbia_1854.csv") if r["district"] == "Total"),
               "Kingdom of Poland 1897": 8819340, "Bosnia 1895": 1591036, "Serbia 1900": 2492882, "Crete 1900": 310362, "Galicia 1900": 7315489}
    for count, n in printed.items():
        assert abs(ours[count] + left_out.get(count, 0) - n) < .0005 * n, (count, ours[count], n)
    run = subprocess.run([sys.executable, str(HERE / "eastern_1900" / "make.py"), "--check"], capture_output=True, text=True, encoding="utf-8").stdout
    page = (HERE / "eastern_1900" / "README.md").read_text(encoding="utf-8")
    assert all(f"{c}: {n:,} in" in run and f"{n:,}" in page for c, n in left_out.items()) and run.count(" in ") == len(left_out) + 1, run


def test_part_5_the_way_of_dividing_beside_hanze_in_hungary():
    """Counties of 1900 divided with their towns and areas, against the four regions that HANZE counted and that such counties fill."""
    people = {r["unit"]: int(r["people"]) for r in table("eastern_1900/printed/hungary_1900.csv") if r["people"]}
    hanze = {r["unit"]: int(r["number"]) for r in table("hanze/counts.csv") if r["count"] == "HANZE 2, 1900"}
    assert {"HUN:Hajdú-Bihar", "HUN:Szabolcs-Szatmár-Bereg", "HUN:Békés", "HUN:Csongrád"} <= set(hanze) and len(people) > 80
    run = subprocess.run([sys.executable, str(HERE / "eastern_1900" / "compare.py")], capture_output=True, text=True, encoding="utf-8")
    assert run.returncode == 0 and "mean miss: with the areas 2.3%, only the nearest town 6.2%" in run.stdout, run.stdout + run.stderr


def test_part_5_the_counties_of_hungary_stop_at_the_borders_of_today():
    """What Wikipedia says about their area in each country adds up to the area that Meyers printed in 1908, cities included."""
    cities = {"Arad": 1, "Bihar": 1, "Szatmár": 1, "Temes": 2, "Torontál": 1, "Bács-Bodrog": 4, "Csongrád": 2}
    printed = {r["unit"]: float(r["km2"] or 0) for r in table("eastern_1900/printed/hungary_1900.csv")}
    code = ast.parse((HERE / "eastern_1900" / "divide.py").read_text(encoding="utf-8"))
    CITIES = next(ast.literal_eval(n.value) for n in code.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "CITIES")
    assert {c: len(x) for c, x in CITIES.items()} == cities
    borders, lands = defaultdict(float), defaultdict(set)
    for r in table("eastern_1900/printed/hungary_borders.csv"):
        borders[r["county"]] += float(r["km2"] or "nan")
        lands[r["county"]].add(r["country"])
    for county, km2 in borders.items():
        if km2 == km2:                                                  # a county that lies whole in one country has no number
            assert abs(km2 / (printed[county] + sum(printed[c] for c in CITIES.get(county, ()))) - 1) < .0075, county
    for r in table("eastern_1900/divided.csv"):
        if r["land"] == "Hungary" and r["unit"] in lands and float(r["part"]) > 0:
            assert r["region_id"][:3] in lands[r["unit"]], r
    # the Mureș was the border of the Banat: nothing of Csanád and Arad lies in Timiș
    held = {(r["unit"], r["region_id"]) for r in table("eastern_1900/divided.csv") if r["land"] == "Hungary" and float(r["part"]) > 0}
    assert not held & {("Csanád", "ROU:Timis"), ("Arad", "ROU:Timis")}
    # Herța: 19 villages copied by hand, all in Ukraine today, keep their printed numbers
    herta = {r["geonames_id"]: r["people"] for r in table("eastern_1900/printed/herta_1930.csv")}
    ours = {r["geonames_id"]: r["people"] for r in table("eastern_1900/romania_villages.csv") if r["kind"] == "by hand" and r["county"] == "Dorohoi"}
    assert ours == herta and sum(map(int, herta.values())) == 18513


def test_part_5_the_polish_districts_keep_their_old_border():
    """The Russian part of three regions (part 5) and the Prussian and Austrian one (part 4) together are the whole region."""
    west = defaultdict(float)
    for r in table("before_1870/places.csv"):
        if r["count"] in ("Prussia 1849", "Austria 1857"):
            west[r["region_id"]] += float(r["part"])
    for r in table("eastern_1900/places.csv"):
        if r["count"] == "Kingdom of Poland 1897" and r["region_id"] in ("POL:Greater Poland", "POL:Kuyavian-Pomeranian", "POL:Silesian"):
            assert abs(west[r["region_id"]] + float(r["part"]) - 1) < .02, (r, west[r["region_id"]])
    # a region of Romania that was partly Austrian: the same strip in 1857 and near 1900
    kingdom = {r["region_id"]: float(r["part"]) for r in table("eastern_1900/places.csv") if r["count"] == "Romania 1899"}
    austrian = {r["region_id"]: float(r["part"]) for r in table("before_1870/places.csv") if r["count"] == "Austria 1857" and r["region_id"][:3] == "ROU"}
    assert {r for r in austrian if r in kingdom} == {"ROU:Mehedinti", "ROU:Suceava"}
    assert all(abs(part + kingdom.get(r, 0) - 1) < .002 for r, part in austrian.items())
    # the Austrian part of Silesian in 1857 is Galicia and Austrian Silesia in 1900
    austrian = sum(float(r["part"]) for r in table("eastern_1900/places.csv") if r["count"] in ("Galicia 1900", "Austrian Silesia 1900") and r["region_id"] == "POL:Silesian")
    assert abs(austrian - next(float(r["part"]) for r in table("before_1870/places.csv") if (r["count"], r["region_id"]) == ("Austria 1857", "POL:Silesian"))) < .002

CHECKED_6 = {"printed/china_1919.csv": "83d290a2b6ce0605", "printed/china_1919_circuits.csv": "0faa3345b9fd1e32",
             "printed/china_provinces.csv": "e0f5b782cf770f47", "printed/japan_1872.csv": "7c34bc638291b15a",
             "printed/japan_1898.csv": "351ebbb846dd85ad", "printed/japan_1898_kagoshima.csv": "2c46a4f050464449",
             "printed/japan_1898_prefectures.csv": "7177c8faba1c6ccc", "printed/japan_1950.csv": "71f6fd9c9d0ec6a8",
             "printed/japan_2000.csv": "c2ff607fbb694e69", "printed/japan_2020.csv": "d8b568980e5e73ed",
             "printed/korea.csv": "786586ccf699a0f1", "printed/korea_1944.csv": "978c07cc8b9233f9",
             "printed/manchuria_1940.csv": "bc011991ab6d3b80", "printed/mongolia.csv": "e0004d9becdcecc0",
             "printed/ryukyu_1950.csv": "336f989da1d66565"}


def test_part_6_is_the_checked_one_and_up_to_date():
    assert {n: hashlib.sha256((HERE / "east_asia" / n).read_bytes()).hexdigest()[:16] for n in CHECKED_6} == CHECKED_6
    assert {"printed/" + f.name for f in (HERE / "east_asia" / "printed").iterdir()} == set(CHECKED_6)
    run = subprocess.run([sys.executable, str(HERE / "east_asia" / "make.py"), "--check"], capture_output=True, text=True, encoding="utf-8")
    assert run.returncode == 0 and "688 numbers for 355 regions" in run.stdout, run.stdout + run.stderr


def test_part_6_fits_the_map():
    regions = {r["region_id"]: r for r in table("../../../open_map/regions.csv") if r["region_id"][:3] in ("JPN", "KOR", "MNG", "CHN")}
    counts, places = table("east_asia/counts.csv"), table("east_asia/places.csv")
    unit = {(r["count"], r["unit"]) for r in counts}
    assert len(unit) == len(counts) and unit == {(r["count"], r["unit"]) for r in places}
    assert set(regions) - {r["region_id"] for r in places} == {"CHN:223"}                      # Taiwan
    assert all(r["kind"] == ("estimate" if "estimate" in r["counted"] or r["count"].startswith("China") else "count") and int(r["number"]) > 0 for r in counts)
    held = defaultdict(float)
    for r in places:
        assert 0 < float(r["part"]) <= 1, r
        held[r["count"], r["region_id"]] += float(r["part"])
    assert max(held.values()) < 1.001, max(held, key=held.get)
    for count, land, missing in (("Japan 1872", "JPN", 0), ("Japan 1898", "JPN", 0), ("Japan 1950", "JPN", 0), ("Japan 2000", "JPN", 0), ("Japan 2020", "JPN", 0),
                                 ("Korea 1911", "KOR", 0), ("Korea 1938", "KOR", 0), ("Korea 1944", "KOR", 4), ("China 1850", "CHN", 1), ("China 1910", "CHN", 4), ("China 1919", "CHN", 9)):
        assert sum(r[:3] == land and held[count, r] < .8 for r in regions) == missing, count


def test_part_6_loses_nobody():
    """What comes out is what the offices print. Only Ogasawara, the south of Gangwon, the corners of Heilongjiang and Inner Mongolia and the Marches of Sichuan and Yunnan are left out."""
    ours = defaultdict(int)
    for r in table("east_asia/counts.csv"):
        ours[r["count"]] += int(r["number"])
    printed = {"Japan 1872": 33110825 - 2358, "Japan 1950": 83199637 + 917875, "Japan 2000": 126925843 - 2824, "Japan 2020": 126146099 - 2929,
               "Korea 1938": 22633751, "Korea 1944": 16415361 - 1000 - 1008859, "China 1919": 438764590 + 9000 - 100000 - 1787590 - 15650,
               "China 1940": 43233954 + 1225570 - 6680846,
               "China 1850": 411900000, "China 1910": 316817760 - 195496}
    assert {c: ours[c] - n for c, n in printed.items() if abs(ours[c] - n) > 3} == {}
    assert abs(ours["Japan 1898"] / 43716400 - 1) < .001            # the people present as the office corrected them


def test_part_6_the_old_prefectures_of_the_counties():
    """Every county stands in a prefecture of its own province, and those that a second list showed in the wrong place stay where they belong."""
    regions = {r["region_id"]: r for r in table("../../../open_map/regions.csv")}
    old = {"Anhwei": "Anhui", "Chekiang": "Zhejiang", "Chihli": "Zhili", "Fukien": "Fujian", "Honan": "Henan", "Hunan": "Hunan", "Hupeh": "Hubei", "Kansu": "Shaanxi and Gansu",
           "Kiangsi": "Jiangxi", "Kiangsu": "Jiangsu", "Kwangsi": "Guangxi", "Kwangtung": "Guangdong", "Kweichow": "Guizhou", "Shansi": "Shanxi", "Shantung": "Shandong",
           "Shensi": "Shaanxi and Gansu", "Szechwan": "Sichuan", "Yunnan": "Yunnan", "Fengtien": "", "Kirin": ""}
    rows = table("east_asia/printed/china_1919.csv")
    assert len(rows) == 1704 and len({(r["province"], r["circuit"], r["county"]) for r in rows}) == 1704
    for r in rows:
        region = regions[r["region_id"]]
        assert region["province_1820"] == old[r["province"]] and region["region"] == r["region"], r
    lies = {r["county"]: r["region"] for r in rows if r["province"] in ("Honan", "Kansu")}
    assert (lies["汝南"], lies["莊浪"], lies["循化"]) == ("Runing Fu", "Pingliang Fu", "Lanzhou Fu")
    assert {r["region_id"] for r in rows if r["county"] == "果德"} == {"CHN:156"}


def test_part_6_every_piece_of_a_province_in_1898():
    """The totals by prefecture and by old province settle every piece. The book prints two of them itself: the Izu islands and Amami."""
    spec = importlib.util.spec_from_file_location("make_east_asia", HERE / "east_asia" / "make.py")
    make = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(make)
    book = {r["province"]: r for r in table("east_asia/printed/japan_1898.csv")[:-1]}
    office = {r["prefecture"]: r for r in table("east_asia/printed/japan_1898_prefectures.csv")[:-1]}
    found = make.pieces({p: (int(r["present"]), r["provinces"].split()) for p, r in office.items()}, {p: int(r["present"]) for p, r in book.items()})
    assert len(office) == 47 and len(book) == 86 and len(found) == 100 and found["東京府", "伊豆"] == 24625
    assert {r["unit"] for r in table("east_asia/counts.csv") if r["count"] == "Japan 1898" and r["kind"] == "estimate"} == {
        "Musashi", "Izu", "Sagami", "Owari", "Mikawa", "Settsu", "Kawachi", "Izumi"}            # they share a prefecture with a very large city
    ours = {r["unit"]: int(r["number"]) for r in table("east_asia/counts.csv") if r["count"] == "Japan 1898"}
    part = {p: int(r["present_corrected"]) / int(r["present"]) for p, r in office.items()}
    assert ours["Musashi"] == round(1175697 * part["埼玉県"] + (926884 - 526739) * part["神奈川県"] + (2101102 - 24625 - 4519) * part["東京府"])
    assert ours["Ryukyu"] == round(454900 + 158603 * part["鹿児島県"]) and ours["Hyuga"] == 454000
    try:
        make.pieces({"a": (3, ["x", "y"]), "b": (3, ["x", "y"])}, {"x": 2, "y": 4})
    except SystemExit:
        return
    raise AssertionError("two unknown pieces everywhere, and no word about it")


def test_part_6_the_south_of_kyushu_in_1872():
    """Three lands with other borders than today and the islands of Amami: nobody is lost."""
    ours = {r["unit"]: r for r in table("east_asia/counts.csv") if r["count"] == "Japan 1872"}
    south = {n: int(ours[n]["number"]) for n in ("Hyuga", "Osumi", "Satsuma", "Ryukyu")}
    assert sum(south.values()) == 376527 + 256816 + 549440 + 166789 and south["Ryukyu"] == 166789 + 108426
    assert [ours[n]["kind"] for n in south] == ["estimate"] * 3 + ["count"]


CHECKED_7 = {"printed/faroe.csv": "4cad3f116ba6aacf", "printed/melilla.csv": "731510e464d616c7", "printed/russia_2002_2021.csv": "6380322cee6f0844",
             "printed/turkey_districts.csv": "507ac143479d8e1e", "printed/turkey_provinces.csv": "79bab853cc419475", "people.csv": "6dac4ee076a2f3c1",
             "printed/last_censuses.csv": "1e0399a4c9bd44e0"}


def test_part_7_is_the_checked_one_and_up_to_date():
    assert {n: hashlib.sha256((HERE / "rest" / n).read_bytes()).hexdigest()[:16] for n in CHECKED_7} == CHECKED_7
    run = subprocess.run([sys.executable, str(HERE / "rest" / "make.py"), "--check"], capture_output=True, text=True, encoding="utf-8")
    assert run.returncode == 0 and "1070 numbers for 390 regions" in run.stdout, run.stdout + run.stderr


def test_part_7_leaves_no_region_open():
    """Near 2000 and 2020 every region of the map has a number, and nowhere two parts of step 2 have one for the same region and year."""
    regions = {r["region_id"] for r in table("../../../open_map/regions.csv")}
    rest = table("rest/counts.csv")
    assert len({(r["count"], r["unit"]) for r in rest}) == len(rest) == len(table("rest/places.csv"))
    assert all(r["kind"] == ("estimate" if "estimate" in r["counted"] or "part of" in r["counted"] else "count") and int(r["number"]) > 0 for r in rest)
    have = defaultdict(list)
    for part in (".", "hanze", "censuses", "before_1870", "eastern_1900", "east_asia", "rest"):
        year = {(r["count"], r["unit"]): int(r["year"]) for r in table(f"{part}/counts.csv")}
        for r in table(f"{part}/places.csv"):
            have[r["region_id"], year[r["count"], r["unit"]]].append(part)
    for near in ((2000, 2001, 2002, 2003), (2020, 2021, 2022)):
        assert {r for r in regions if not any((r, y) in have for y in near)} == set(), near
    assert {k for k, parts in have.items() if "rest" in parts and len(parts) > 1} == set()


def test_part_7_holds_no_sums_of_worldpop():
    """Its terms are not clear yet, so nothing of it may stand here."""
    assert not [c for c in table("rest/people.csv")[0] if not re.fullmatch("region_id|(cells|provinces)_(1975|2000|2020)", c)]
    assert {r["source_id"] for r in table("rest/counts.csv") if "grid" in r["count"]} == {"ghs_pop"}


def test_part_7_nobody_from_beyond_the_border_of_china():
    """Ten old prefectures by the border had up to 28 % too many people, from Vietnam, Myanmar and Laos."""
    people = {r["region_id"]: r for r in table("rest/people.csv")}
    china = {y: sum(int(r[f"cells_{y}"]) for n, r in people.items() if n.startswith("CHN:")) for y in ("1975", "2000", "2020")}
    assert china == {"1975": 936523595, "2000": 1294182809, "2020": 1458311027}
    assert int(people["CHN:318"]["cells_2020"]) < 1.5e6 and int(people["CHN:231"]["cells_2020"]) < 1.9e6        # Taipingfu and Tengyue Ting


def test_part_7_the_lands_that_only_the_grid_fills():
    """All regions of such a land together are near its last census. Moldova is the worst."""
    people = table("rest/people.csv")
    for r in table("rest/printed/last_censuses.csv"):
        ours = sum(int(n[f"provinces_{r['grid']}"]) for n in people if n["region_id"].startswith(r["regions"] + ":"))
        assert abs(ours / int(r["people"]) - 1) < (.07 if r["land"] == "Moldova" else .03), r


def test_part_7_only_the_part_on_our_map():
    """Seven Russian and three Turkish regions are cut by the edge of the map and never have the whole number of their province."""
    people = {r["region_id"]: r for r in table("rest/people.csv")}
    ours = {(r["unit"], r["year"]): r for r in table("rest/counts.csv")}
    russia = {r["region"]: r for r in table("rest/printed/russia_2002_2021.csv")}
    for region, name in (("RUS:Komi", "Республика Коми"), ("RUS:Sverdlovsk", "Свердловская область"), ("RUS:Krasnodar", "Краснодарский край")):
        for year, grid in (("2002", "2000"), ("2021", "2020")):
            part = int(people[region][f"cells_{grid}"]) / int(people[region][f"provinces_{grid}"])
            assert ours[region, year]["kind"] == "estimate" and part < .9
            assert int(ours[region, year]["number"]) == round(int(russia[name][f"people_{year}"]) * part)
    # Karachay-Cherkessia lies south of our map, but the Soviet volume has it inside Stavropol
    part = int(people["RUS:Stavropol'"]["cells_1975"]) / int(people["RUS:Stavropol'"]["provinces_1975"])
    assert int(ours["RUS:Stavropol'", "1959"]["number"]) == round((1889000 - 285000) * part)
    assert ours["RUS:Crimea", "2003"]["kind"] == "estimate" and ours["RUS:Crimea", "2021"]["kind"] == "count"
    assert int(ours["RUS:Moskovskaya", "2021"]["number"]) == 13010112 + 8524665
    districts = {(r["province"], r["district"]): r for r in table("rest/printed/turkey_districts.csv")}
    asia = sum(int(r["people_2020"] or 0) for (p, d), r in districts.items() if p == "İstanbul" and r["side"] == "Asia")
    assert int(ours["TUR:Istanbul", "2020"]["number"]) == 15462452 - asia


def test_every_source_has_four_fields():
    with open(HERE / "sources.csv", encoding="utf-8") as f:
        assert {len(r) for r in csv.reader(f)} == {4}
