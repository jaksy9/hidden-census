"""The counts after 1800 in research/timespan/counts: up to date, complete, and equal to the printed totals."""
import csv
import hashlib
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HERE = ROOT / "research" / "timespan" / "counts"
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
    part_2 = {r["source_id"] for f in ("hanze", "censuses") for r in read(HERE / f / "counts.csv")}
    assert {c["source_id"] for c in counts} | part_2 | {"un_wpp2024"} == sources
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
CHECKED_2 = {"hanze/printed_1900.csv": "134abab913a7045c", "hanze/units.csv": "7deb5071c6a19425", "hanze/counts.csv": "6ed13d284bcad637", "hanze/places.csv": "69208e8f4ef66103",
             "censuses/printed/ireland.csv": "254cb90d42e5e5e8", "censuses/printed/greece_1907.csv": "1475c194cae5c506"}


def table(path):
    with open(HERE / path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_part_2_is_the_checked_one():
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
        # nobody is counted twice: one region, one unit in each count
        seen = [(r["count"], r["region_id"]) for r in places]
        assert len(seen) == len(set(seen))


def test_what_hanze_did_not_count_is_left_out():
    first = defaultdict(lambda: 9999)
    for r in table("hanze/places.csv"):
        first[r["region_id"]] = min(first[r["region_id"]], int(r["count"][-4:]))
    for region, year in {"ROU:Cluj": 1930, "BGR:Varna": 1930, "KOS:Prizren": 1930, "ALB:Shkodër": 1930, "LTU:Vilniaus": 1960, "GRC:Kriti": 1930,
                         "POL:Masovian": 1930, "ITA:Trento": 1930, "AND:Encamp": 1950, "FRA:Nord": 1870}.items():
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
        placed[r["count"], r["unit"]].add(r["region_id"])
    ours = [(placed[r["count"], r["unit"]], int(r["number"])) for r in table("hanze/counts.csv") if r["year"] == "1900"]
    rows = table("hanze/printed_1900.csv")
    assert len(rows) == 127
    for r in rows:
        want = set(r["region_id"].split("; "))
        n = sum(number for regions, number in ours if regions <= want)
        assert abs(n / int(r["people"]) - 1) < .06, r["printed_as"]
