"""Censuses that need no old borders, added up to the regions of our map. One function for each country.

  python research/timespan/counts/censuses/make.py           works out counts.csv and places.csv from printed/
  python research/timespan/counts/censuses/make.py --check   says only whether they are up to date

Every census must add up to its printed total, or the script stops. The sources stand in ../sources.csv.
Nothing here changes the map: that is step 3 of docs/plan-timespan.md.
"""
import csv
import io
import sys
from pathlib import Path

HERE = Path(__file__).parent
counts = [["country", "count", "year", "unit", "number", "counted", "kind", "source_id"]]
places = [["country", "count", "unit", "region_id", "part"]]


def read(name):
    return list(csv.DictReader(open(HERE / "printed" / name, encoding="utf-8")))


def add(country, count, year, unit, number, regions, counted, source):
    counts.append([country, count, year, unit, number, counted, "count", source])
    places.extend([country, count, unit, r, 1] for r in regions)


def ireland():
    """Every census since 1841 by county. The years nearest to 1850, 1900, 1950, 2000 and 2020."""
    several = {"Dublin": ["Dublin", "Dún Laoghaire–Rathdown", "Fingal", "South Dublin"], "Tipperary": ["North Tipperary", "South Tipperary"]}
    rows = read("ireland.csv")
    for year in (1851, 1901, 1951, 2002, 2022):
        people = {r["county"]: int(r["people"]) for r in rows if int(r["year"]) == year}
        total = people.pop("State")
        if len(people) != 26 or sum(people.values()) != total:
            raise SystemExit(f"Ireland {year}: the counties do not add up to the State")
        for county, number in sorted(people.items()):
            add("Ireland", f"Ireland {year}", year, county, number, ["IRL:" + r for r in several.get(county, [county])], "people", "cso_fy001")


def greece():
    """The census of 1907 by department, in place of HANZE's numbers of 1900, which are too high.

    Left out: Arta and the Cyclades, 171,658 people, because the regions around them were still Ottoman. The department of
    Triphylia goes to the Peloponnese as a whole, but its district of Olympia lies in Dytiki Ellada today.
    Elassona, about 7 % of Thessaly, was Ottoman until 1912.
    """
    people = {r["department"]: int(r["people"]) for r in read("greece_1907.csv")}
    if sum(people.values()) != 2631952:
        raise SystemExit("Greece 1907: the departments do not add up to the printed total")
    regions = {
        "Stereá Elláda": (["Attica", "Boeotia", "Phthiotis", "Phocis", "Eurytania", "Euboea"], "people"),
        "Thessalia": (["Trikkala", "Karditsa", "Larissa", "Magnesia"], "people, without Elassona, which was Ottoman"),
        "Ionioi Nisoi": (["Corfu", "Cephalonia", "Leucas (with Ithaca)", "Zante"], "people"),
        "Dytiki Ellada": (["Aetolia and Acarnania", "Achaea", "Elis"], "people, without the district of Olympia"),
        "Peloponnisos": (["Argolis", "Corinth", "Arcadia", "Triphylia", "Messenia", "Laconia", "Lacedaemon"], "people, with the district of Olympia")}
    if set(people) - {d for names, _ in regions.values() for d in names} != {"Arta", "Cyclades"}:
        raise SystemExit("Greece 1907: a department has no region")
    for region, (names, counted) in regions.items():
        add("Balkans", "Greece 1907", 1907, "GRC:" + region, sum(people[d] for d in names), ["GRC:" + region], counted, "britannica1911")


def sweden():
    """Every county at the end of 1850, 1900 and 1950. HANZE has moved them to the borders of today, and badly.

    Neither fits our regions exactly: Knivsta, Bro and Hyltebruk were in another county until the 1970s than on our map."""
    for year in (1850, 1870, 1900, 1950):
        people = {}
        rows = [r for r in read("sweden.csv") if int(r["year"]) == year]
        for r in rows[:-1]:
            people[r["region_id"]] = people.get(r["region_id"], 0) + int(r["people"])
        if rows[-1]["county"] != "Summa" or len(rows) != 26 or sum(people.values()) != int(rows[-1]["people"]):
            raise SystemExit(f"Sweden {year}: the counties do not add up to the printed total")
        if year != 1870:        # 1870 is only for the comparison in ../hanze/compare.py
            for region, number in people.items():
                add("Sweden", f"Sweden {year}", year, region, number, [region], "people", "scb1969")


def main(check):
    ireland()
    greece()
    sweden()
    for name, table in (("counts.csv", counts), ("places.csv", places)):
        text = io.StringIO()
        csv.writer(text, lineterminator="\n").writerows(table)
        if not check:
            (HERE / name).write_text(text.getvalue(), encoding="utf-8")
        elif (HERE / name).read_text(encoding="utf-8") != text.getvalue():
            raise SystemExit("not up to date: " + name)
    print(f"{len(counts) - 1} numbers in {len({p[3] for p in places[1:]})} regions, every census adds up to its printed total")


if __name__ == "__main__":
    main("--check" in sys.argv)
