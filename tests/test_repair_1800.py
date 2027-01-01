"""The second repair of 1800: Slovenia, Croatia, northern Serbia, Transylvania, Scotland, Sweden and Polish Silesia (research/atlas: habsburg_1805.py, scotland.py, silesia_1817.py, data_more.py)."""
import csv
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research/atlas"))
import data_more as N  # noqa: E402
import habsburg_1805 as H  # noqa: E402
import scotland as S  # noqa: E402
import silesia_1817 as SIL  # noqa: E402

COUNTIES = H.counties_1805()


def rows(path):
    return list(csv.DictReader(open(ROOT / path, encoding="utf-8")))


def open_map(country, count):
    where = {(r["unit"], r["region_id"]) for r in rows("open_map/places.csv") if (r["country"], r["count"]) == (country, count)}
    people = {r["unit"]: float(r["number"]) for r in rows("open_map/counts.csv") if (r["country"], r["count"]) == (country, count)}
    return people, where


def test_printed_totals():
    P = H.printed()
    part = lambda *names, y: sum(P[n, y] for n in names)
    assert part("Grätz", "Marburg", "Cilly", "Bruck", "Judenburg", y=1816) == 766261      # as the remark in the table says, 1,036 below the printed total
    assert part("Laibach", "Neustädtl", "Adelsberg", "Klagenfurt", "Villach", y=1817) == 643303
    for y in (1798, 1802):
        parts = [v for (u, when), v in P.items() if when == y and ("határőrvidék" in u or "zászlóalja" in u)]
        assert len(parts) == 7 and sum(parts) == P["Mindössze", y]
    assert abs(sum(P[g, 1815] for g in H.AREA) - P["Die Militärgränze", 1814]) <= 1


def test_old_lands():
    lands = H.old_lands(COUNTIES)
    growth = {name: sum(p.values()) / n for name, n, p in lands}
    assert len(lands) == 34 and .99 < min(growth.values()) and max(growth.values()) < 2
    used = [d for _, _, ds in H.GROUPS.values() for d in ds.split(";")]
    assert len(used) == len(set(used))
    # Muraköz went from Zala to Croatia, and the north of old southern Styria to Graz: with these districts in their old land both sides grow like their neighbours
    assert 1.2 < growth["Zala"] < 1.3 and 1.25 < growth["Croatia"] < 1.35 and 1.25 < growth["Styria, south"] < 1.35


def test_slovenia_in_counts_that_the_map_does_not_know():
    "open_map/README.md says 5 % less in 1754 and 9 % less in 1786"
    from hidden_census import openmap as om
    lands = H.old_lands(COUNTIES)
    off = {year: om.people("SVN:all", year)["people"] * H.without_coast(lands) / n - 1 for year, n in H.slovenia(lands).items()}
    assert round(off[1754], 2) == -.05 and round(off[1786], 2) == -.09


def test_the_rest_of_a_count_fits_the_total_of_the_country():
    "a count that covers a part of a country ('part 1495') has a rest: the total of its year, between two centuries by steady growth, less the units that were counted"
    total, people = {}, {}
    for r in rows("open_map/countries.csv"):
        if int(r["year"]) <= 1800:
            total.setdefault(r["country"], {})[int(r["year"])] = float(r["people"])
    for r in rows("open_map/counts.csv"):
        if r["count"].startswith("part "):
            k = r["country"], int(r["year"])
            people[k] = people.get(k, 0) + float(r["number"])
    assert len(people) == 11
    for (country, year), n in people.items():
        t, a = total[country], year // 100 * 100
        b = min(a + 100, max(t))
        want = t[a] * (t[b] / t[a]) ** ((year - a) / 100) if year <= b else t[b]
        assert math.isclose(n, want, rel_tol=1e-4), (country, year, n, want)


def test_every_line_of_the_list_of_sources_has_all_columns():
    lines = list(csv.reader(open(ROOT / "docs/sources.csv", encoding="utf-8-sig")))
    assert {len(x) for x in lines} == {len(lines[0])}


def test_scotland():
    shire = {x.split()[0]: [int(v) for v in x.split()[1:]] for x in open(ROOT / "research/atlas/scotland.txt").read().strip().split("\n")}
    units = S.units()
    for i in (0, 1):
        assert math.isclose(sum(p[i] for _, p in units.values()), sum(v[i] for v in shire.values()))
        assert min(p[i] for _, p in units.values()) > 0
    regions = [r for part, _ in units.values() for r, _ in part]
    assert len(units) == 29 and len(set(regions)) == 32      # every council of today
    parishes = rows("research/atlas/scotland_parishes.csv")
    assert {r["shire"] for r in parishes} == set(S.BOOK)
    logie = [float(r["people_1755"] or 0) for r in parishes if r["parish"].startswith("Logie")]
    assert sum(logie) == 1985


def test_silesia():
    assert math.isclose(sum(SIL.divide().values()), 1)
    book = rows("research/atlas/silesia_1817.csv")
    assert len([r for r in book if r["part_of"] == "Oppeln"]) == 15
    assert sum(float(r["people"]) for r in book if r["part_of"] == "district") == 1992598
    with_people = SIL.units(N.SILESIA)
    assert len(with_people) == 4 and .9 < sum(n for n, _ in with_people.values()) / N.SILESIA < .95      # the rest lies in Saxony, Greater Poland and the Czech lands


@pytest.mark.parametrize("country, count", [("Balkans", "part 1800"), ("Romania", "part 1800"), ("Scotland", "counties"), ("Poland", "Prussian provinces"), ("Sweden", "single counties")])
def test_the_open_map_has_these_numbers(country, count):
    people, where = open_map(country, count)
    if country in ("Balkans", "Romania"):
        want = {r.replace("Backi", "Bački"): n * math.exp(-.03) for r, (n, _) in H.units(COUNTIES)[country].items()}
        have = {r: people[u] for u, r in where if u != "rest" and u in people}
    elif country == "Scotland":
        have = {(r["unit"], r["year"]): float(r["number"]) for r in rows("open_map/counts.csv") if (r["country"], r["count"]) == (country, count)}
        want = {(u, y): p[i] for u, (_, p) in S.units().items() for i, y in enumerate(("1755", "1801"))}
    elif country == "Poland":
        want = {u: n for u, (n, _) in SIL.units(N.SILESIA).items()}
        have = {u: n for u, n in people.items() if u in want}
    else:
        want, have = ({u.replace("Orebro", "Örebro"): float(n) for u, n in d.items()} for d in (N.SE1805, people))
        assert sum(want.values()) == 2412772      # the printed total
    assert set(want) == set(have), set(want) ^ set(have)
    for k, n in want.items():
        assert abs(have[k] / n - 1) < .001, k
