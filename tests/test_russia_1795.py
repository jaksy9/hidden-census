"""The old provinces of Russia, Galicia and East Prussia, divided by their own districts (research/atlas/russia_1795.py)."""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research/atlas"))
import data_east as O  # noqa: E402
import data_gov as Z  # noqa: E402
import russia_1795 as R  # noqa: E402

AREAS = {a: v[3][0] / v[3][1] * 1e5 for a, (v, _) in O.RU.items()}


def test_lists_of_zyablovsky():
    # the book of 1810 repeats the list of 1807 times 37/30, except in these places. It only finds misreadings of more than half a per cent
    other = {k for k, v in Z.ZYAB.items() if abs(Z.ZYAB10[k] / v * 30 / 37 - 1) > .005}
    assert other == {"Petersburg", "Moskwa", "Kiew", "Don", "Archangelsk", "Iaroslaw", "Caucasus", "Astrachan", "Kasan", "Tschernigow", "Wiburg"}
    assert len(Z.ZYAB) == 48 and set(Z.ZYAB10) - set(Z.ZYAB) == {"Bialystok"}


def test_every_district_has_its_old_province():
    people, parts = R.districts()[1858]
    there = {(d[0].split()[0], d[1]) for d in people}
    assert set(R.MOVED) <= there
    assert {R.old_name(d) for d in people} - {None} <= set(R.governorates())
    assert set(Z.ZYAB) - {R.old_name(d) for d in people} == {"Caucasus", "Wiburg"}      # these two are divided in another way


def test_nobody_is_lost():
    v, factor, general, _ = R.by_area(R.governorates(), AREAS)
    people, _ = R.districts()[1858]
    for area, n in AREAS.items():
        assert abs(sum(x for d, x in v.items() if R.AREA.get(d[0].split()[0]) == area) / n - 1) < 1e-9
    assert 1 < general < 1.1
    w = R.work_out(AREAS, {"RUS:Leningrad": .325, "RUS:Karelia": .104})
    for k, parts in w["galicia"].items():
        assert abs(sum(parts.values()) - 1) < 1e-9, k
    assert abs(sum(n for u, (n, _) in w["units"].items() if u in Z.GAL) / (sum(Z.GAL.values()) * Z.G98) - 1) < 1e-9


def test_the_open_map_has_these_numbers():
    w = R.work_out(AREAS, {"RUS:Leningrad": .325, "RUS:Karelia": .104})
    read = lambda f: [r for r in csv.DictReader(open(ROOT / "open_map" / f, encoding="utf-8")) if r["count"] == "governorates"]
    where = {r["unit"]: r["region_id"] for r in read("places.csv")}
    counts = {where[r["unit"]]: float(r["number"]) for r in read("counts.csv")}
    assert len(counts) == 118
    for r, n in counts.items():
        if r not in ("RUS:Leningrad", "RUS:Karelia"):      # their part of Viipuri comes from HYDE's cells, which are not in this repository
            assert abs(w["whole"][r] / n - 1) < .001, r
