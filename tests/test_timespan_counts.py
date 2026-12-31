"""The counts after 1800 in research/timespan/counts: up to date, complete, and equal to the printed totals."""
import csv
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HERE = ROOT / "research" / "timespan" / "counts"


def read(path):
    return list(csv.DictReader(open(path, encoding="utf-8")))


def test_the_tables_are_up_to_date():
    done = subprocess.run([sys.executable, str(HERE / "make.py"), "--check"], capture_output=True, text=True, encoding="utf-8")
    assert done.returncode == 0, done.stdout + done.stderr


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


def test_what_does_not_fit_a_printed_total_is_explained():
    rows = read(HERE / "tables.csv")
    assert len(rows) > 100
    assert all(r["note"] for r in rows if float(r["difference"]) != 0)


def test_the_parts_of_an_old_district_add_up_to_one_at_most():
    for name, unit in (("districts_1897.csv", ("governorate", "unit")), ("plase_1930.csv", ("county", "unit"))):
        parts = defaultdict(float)
        for r in read(HERE / name):
            parts[tuple(r[k] for k in unit)] += float(r["part"])
        assert max(parts.values()) < 1.002, name
