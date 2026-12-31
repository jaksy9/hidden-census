"""The counts after 1800 in research/timespan/counts: up to date, complete, and equal to the printed totals."""
import csv
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HERE = ROOT / "research" / "timespan" / "counts"
# sums of the copied tables after they were checked against the books: a changed number must be changed here too, on purpose
SUMS = {
    ("printed/russia_1858.csv", "people"): 181101017, ("printed/russia_1858.csv", "men"): 89675631, ("printed/russia_1858.csv", "women"): 91436162,
    ("printed/russia_1897.csv", "people"): 198335899, ("printed/bessarabia_1930.csv", "people"): 8607261,
    ("printed/ussr_1975.csv", "people_1926"): 544677, ("printed/ussr_1975.csv", "people_1939"): 696280, ("printed/ussr_1975.csv", "people_1959"): 753941,
    ("printed/ussr_1975.csv", "people_1970"): 858036, ("printed/ussr_1975.csv", "people_1974"): 885717,
    ("printed/turkey_1927.csv", "people"): 31676770, ("printed/turkey_1950.csv", "people"): 41894376,
    ("printed/east_prussia.csv", "people"): 2566911, ("printed/faroe.csv", "people"): 55148}


def read(path):
    return list(csv.DictReader(open(path, encoding="utf-8")))


def test_the_tables_are_up_to_date():
    done = subprocess.run([sys.executable, str(HERE / "make.py"), "--check"], capture_output=True, text=True, encoding="utf-8")
    assert done.returncode == 0, done.stdout + done.stderr


def test_the_copied_numbers_are_the_checked_ones():
    for (name, column), total in SUMS.items():
        assert sum(int(r[column]) for r in read(HERE / name) if r[column].isdigit()) == total, (name, column)


def test_every_unit_has_a_source_and_a_place():
    regions = {r["region_id"] for r in read(ROOT / "open_map" / "regions.csv")}
    sources = {r["source_id"] for r in read(HERE / "sources.csv")}
    places = defaultdict(list)
    for p in read(HERE / "places.csv"):
        assert p["region_id"] in regions and 0 < float(p["part"]) <= 1, p
        places[p["count"], p["unit"]].append(p)
    counts = read(HERE / "counts.csv")
    assert {c["source_id"] for c in counts} == sources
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


def test_as_many_people_come_out_as_go_in():
    parts, on_map = defaultdict(list), {c["unit"] for c in read(HERE / "counts.csv") if c["count"] == "districts 1897"}
    for r in read(HERE / "districts_1897.csv"):
        parts[r["governorate"], r["unit"]].append((r["region_id"], float(r["part"])))
    go_in = 101153 + sum(int(r["people"]) * p for r in read(HERE / "printed/russia_1897.csv") if r["unit"] != "TOTAL"
                         for region, p in parts[r["governorate"], r["unit"]] if region in on_map)
    come_out = sum(int(c["number"]) for c in read(HERE / "counts.csv") if c["count"] == "districts 1897")
    assert abs(come_out / go_in - 1) < .001
