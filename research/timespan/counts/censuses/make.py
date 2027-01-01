"""Censuses that need no old borders, added up to the regions of our map. One function for each country.

  python research/timespan/counts/censuses/make.py           works out counts.csv and places.csv from printed/
  python research/timespan/counts/censuses/make.py --check   says only whether they are up to date

Every census must add up to its printed total, or the script stops. The sources stand in ../sources.csv.
Nothing here changes the map: that is step 3 of docs/plan-timespan.md.
"""
import csv
import io
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
OPEN = HERE.parents[3] / "open_map"
counts = [["country", "count", "year", "unit", "number", "counted", "kind", "source_id"]]
places = [["country", "count", "unit", "region_id", "part"]]


def read(name):
    return list(csv.DictReader(open(HERE / "printed" / name, encoding="utf-8")))


def add(country, count, year, unit, number, regions, counted, source):
    """regions: a list, or {region: the part of its people that the unit holds}"""
    counts.append([country, count, year, unit, number, counted, "estimate" if "estimate" in counted else "count", source])
    places.extend([country, count, unit, r, p] for r, p in (regions if isinstance(regions, dict) else dict.fromkeys(regions, 1)).items())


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
    Elassona in Thessaly was Ottoman until 1912.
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


REGION = {"Isle of Anglesey": "Anglesey", "Rhondda Cynon Taf": "Rhondda, Cynon, Taff"}     # councils of today with another name on our map


def adds_up(name, rows, column, total, parts=None):
    n = sum(int(r[column]) for r in rows)
    if n != int(total[column]) or parts and len(rows) != parts:
        raise SystemExit(f"{name}: {n} people in {len(rows)} parts, printed {total[column]}")


def england_and_wales():
    """England by old county, as on our map: 1851 and 1901 printed, 1951, 2001 and 2020 moved there by british_districts.py.

    Wales by old county in 1851 and 1901, by council of today later. Which part of a council lay in which old county: by the
    people of the districts of 1951, so it is rough where the mines and steel works grew. Monmouthshire was printed under England.
    The town of Dudley, an island of Worcestershire inside Staffordshire, was printed with Worcestershire. On our map it lies in
    Staffordshire, so a part of that region belongs to the unit Worcestershire (Dudley: table XIV of the same book).
    Smaller islands, around Shipston-on-Stour and Blockley, are only named in README.md."""
    dudley = {"1851": 37962, "1901": 48733}
    rows = {r["county"]: r for r in read("england_wales_1901.csv")}
    order = list(rows)
    english, welsh = order[:order.index("Total of England")], order[order.index("Total of England") + 1:-1]
    districts = list(csv.DictReader(open(HERE / "districts_1951.csv", encoding="utf-8")))
    councils = [r for r in csv.DictReader(open(HERE / "councils.csv", encoding="utf-8")) if r["region_id"][:3] in ("ENG", "WAL")]
    wales = defaultdict(int)
    for r in districts:
        if r["council_today"]:
            wales[r["old_county"], "WAL:" + REGION.get(r["council_today"], r["council_today"])] += int(r["people"])
    whole = defaultdict(int)
    for (_, region), n in wales.items():
        whole[region] += n
    ours = {"Devonshire": "Devon", "Dorsetshire": "Dorset", "Somersetshire": "Somerset", "Rutlandshire": "Rutland",
            "Carnarvonshire": "Caernarfonshire", "Glamorganshire": "Glamorgan"}
    for year in ("1851", "1901"):
        adds_up(f"England {year}", [rows[c] for c in english], year, rows["Total of England"], 43)
        adds_up(f"Wales {year}", [rows[c] for c in welsh], year, rows["Total of Wales"], 12)
        people = defaultdict(int)
        for c in english + welsh:
            people["Yorkshire" if c.startswith("York") else ours.get(c, c)] += int(rows[c][year])
        island = round(dudley[year] / (people["Staffordshire"] + dudley[year]), 4)
        for c, n in people.items():
            inside = {region: round(k / whole[region], 3) for (old, region), k in wales.items() if old == c}
            if c in ("Staffordshire", "Worcestershire"):
                inside = {"ENG:Staffordshire": 1 - island} if c == "Staffordshire" else {"ENG:Worcestershire": 1, "ENG:Staffordshire": island}
            add("England and Wales", f"England and Wales {year}", int(year), c, n, inside or ["ENG:" + c], "people", "census1901ew")
    people = defaultdict(int)
    for r in districts:
        people["WAL:" + REGION.get(r["council_today"], r["council_today"]) if r["council_today"] else "ENG:" + r["old_county"]] += int(r["people"])
    if sum(people.values()) != 43757888:
        raise SystemExit("England and Wales 1951: the districts do not add up to the printed total")
    for region, n in sorted(people.items()):
        add("England and Wales", "England and Wales 1951", 1951, region, n, [region], "people, by districts of 1951", "nomis1951")
    for year, total in (("2001", 52359978), ("2020", 59430444)):
        people = defaultdict(int)
        for r in councils:
            if r["year"] == year:
                people[r["region_id"]] += int(r["people"])
        if sum(people.values()) != total:
            raise SystemExit(f"England and Wales {year}: the councils do not add up to the total")
        for region, n in sorted(people.items()):
            add("England and Wales", f"England and Wales {year}", int(year), region, n, [region], f"people, official estimate of mid-{year}", "nomis2026")


def scotland():
    """The counties of 1851, 1901 and 1951, joined as the counts of 1755 and 1801 were in open_map/ until 1 January 2027, and the councils of 2001 and 2020.

    1951 is the first result of the census, 446 people below the final one."""
    groups = {"North-east": "Aberdeen Banff Kincardine Moray", "Angus": "Angus", "Argyll and Bute": "Argyll Bute", "Ayr": "Ayr", "Orkney": "Orkney", "Shetland": "Shetland",
              "Highlands": "Caithness Sutherland Ross+and+Cromarty Inverness Nairn", "Perth and Kinross": "Perth Kinross", "Fife": "Fife", "Lanark": "Lanark", "Renfrew": "Renfrew",
              "Stirling, Clackmannan and Dunbarton": "Stirling Clackmannan Dunbarton", "East Lothian": "East+Lothian", "Midlothian": "Midlothian",
              "West Lothian": "West+Lothian", "Borders": "Berwick Roxburgh Selkirk Peebles", "Dumfries and Galloway": "Dumfries Kirkcudbright Wigtown"}
    old = {"Elgin (or Moray)": "Moray", "Forfar": "Angus", "Dumbarton": "Dunbarton", "Linlithgow": "West Lothian", "Edinburgh": "Midlothian", "Haddington": "East Lothian", "Zetland": "Shetland"}
    sys.path.insert(0, str(OPEN.parent / "research/atlas"))
    from data_more import SCOT      # since 1 January 2027 the open map has finer units in 1755 and 1801, made from these by research/atlas/scotland.py
    parts = {}
    for unit, _, regions in (line.split(" | ") for line in SCOT.split("\n")):
        parts[unit] = {"SCO:" + name: float(part or 1) for name, _, part in (r.partition(":") for r in regions.split(","))}
    if set(parts) != set(groups):
        raise SystemExit("Scotland: the groups of counties are not those of data_more.py")
    for file, name, years, source in (("scotland_1901.csv", "county", ("1851", "1901"), "census1901sc"), ("scotland_1951.csv", "area", ("1951",), "hansard1951")):
        rows = [r for r in read(file) if r.get("kind") != "city"]
        for year in years:
            adds_up(f"Scotland {year}", rows[:-1], year, rows[-1], 33)
            people = {old.get(r[name], r[name]): int(r[year]) for r in rows[:-1]}
            for group, counties in groups.items():
                n = sum(people.pop(c.replace("+", " ")) for c in counties.split())
                add("Scotland", f"Scotland {year}", int(year), group, n, parts[group], "people", source)
            if people:
                raise SystemExit(f"Scotland {year}: no region for {people}")
    for r in csv.DictReader(open(HERE / "councils.csv", encoding="utf-8")):
        if r["region_id"][:3] == "SCO":
            add("Scotland", f"Scotland {r['year']}", int(r["year"]), r["region_id"], int(r["people"]), [r["region_id"]], f"people, official estimate of mid-{r['year']}", "nomis2026")


def portugal():
    """1864, the first census, and 1900 by district. Setúbal was a part of Lisboa until 1926. Later years: HANZE, ../hanze/portugal.py."""
    rows = read("portugal_1911.csv")
    for year in ("1864", "1900"):
        adds_up(f"Portugal {year}", rows[:-1], year, rows[-1], 17)
        for r in rows[:-1]:
            regions = ["PRT:" + r["district"]] + (["PRT:Setúbal"] if r["district"] == "Lisboa" else [])
            add("Portugal", f"Portugal {year}", int(year), r["district"], int(r[year]), regions, "people", "portugal1913")


def main(check):
    ireland()
    greece()
    sweden()
    england_and_wales()
    scotland()
    portugal()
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
