"""The people of HANZE 2 in our regions, only where it rests on a count.

  python research/timespan/counts/hanze/make.py NUTS3_database_population_land_use.xlsx           writes units.csv, counts.csv and places.csv
  python research/timespan/counts/hanze/make.py NUTS3_database_population_land_use.xlsx --check   says only whether they are up to date

The file: Paprotny and Mengel 2023, https://doi.org/10.5281/zenodo.7885990, CC BY 4.0. Needs `pip install openpyxl`.

HANZE often moves one census in time with one growth rate for many units, or gives each unit a fixed share of a larger
land. Regions that share every growth factor around a year have only one number between them. We write it down as one unit
with several regions, and never as a number for each of them. LEAVE_OUT names what rests on no count at all.
Where a unit reaches into a neighbour region (cuts.csv, made by cuts.py), `part` in places.csv says which part of that
region's people it holds. The same for Portugal, where the units cut all districts (portugal.csv, made by portugal.py).
replaced.csv keeps HANZE's numbers where a census of the country itself takes their place.
Nothing here changes the map: that is step 3 of docs/plan-timespan.md.
"""
import csv
import io
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from match import match  # noqa: E402

HERE = Path(__file__).parent
OPEN = HERE.parents[3] / "open_map"
YEARS = [1870, 1900, 1930, 1950, 1960, 2000, 2020]
SPARE = {1930: 1900, 1960: 1950}        # taken only for lands where some region has no number of its own in the other year
STEPS = {1870: (1870, 1910), 1900: (1870, 1910), 1930: (1920, 1940), 1950: (1940, 1955), 1960: (1960, 1970)}
SPECIAL = {("ALB", 1950): (1930, 1950),     # 1950 lies between 8 parts in 1927 and all regions in 1955
           ("ROU", 1930): (0, 0)}           # the census of 1930 has every region, the years before are moved back from it
TIMES = [1870, 1880, 1890, 1900, 1910, 1920, 1930, 1940, 1950, 1955, 1960, 1965, 1970]

# what rests on no count: (regions, first year, last year, why), after the sheet "Sources" of HANZE
LEAVE_OUT = [
    ("ALB:|ROU:|BGR:", 1870, 1900, "a later census moved back"),
    ("SRB:", 1870, 1900, "the census of 1948 moved back, with the growth of two parts of the smaller Serbia of that time"),
    ("KOS:|MKD:|MNE:", 1870, 1900, "even the total is only the growth of Yugoslavia"),
    ("BIH:", 1870, 1870, "moved back from the trend after 1880"),
    ("AND:", 1870, 1930, "no official number before 1947"),
    ("LTU:|LVA:|EST:", 1870, 1900, "the Russian census of 1897 has them by district, see ../counts.csv"),
    ("LTU:|LVA:|EST:", 1950, 1950, "the census of 1959 moved back"),
    ("LTU:", 1930, 1930, "the total is an estimate"),
    ("POL:Łódź|POL:Masovian|POL:Lublin|POL:Świętokrzyskie|POL:Podlachian|POL:Lesser Poland|POL:Subcarpathian", 1870, 1900,
     "estimates for groups of provinces"),
    ("ITA:Bolzano|ITA:Trento", 1870, 1900, "the growth of old Tyrol"),
    ("ITA:Gorizia|ITA:Trieste", 1870, 1900, "the growth of Udine and Pordenone"),
    ("GRC:Anatoliki|GRC:Kentriki|GRC:Dytiki Makedonia|GRC:Voreio|GRC:Kriti|GRC:Ipeiros|GRC:Notio", 1870, 1900, "not or only partly Greek yet"),
    ("GRC:Thessalia", 1870, 1870, "not Greek yet"),
    ("SWE:", 1870, 1950, "old counties moved to the borders of today, Uppsala 19 % too high; the counties themselves are in ../censuses/"),
    ("SCO:|WAL:", 1870, 2020, "until 1960 old counties divided by their land; the counties and councils themselves are in ../censuses/"),
    ("GRC:", 1900, 1900, "too high: 2,778,000 people where the census found 2,434,000 in 1896 and 2,632,000 in 1907, see ../censuses/"),
]
# one number between them, but not found by the growth, because a city or an island in them has numbers of its own, or
# because a few communes come from a neighbour. Beginnings of the names, first year, last year
TOGETHER = [
    ("ISL:", 1870, 1870),               # the capital grows like the south of the island, only the total is a count
    ("ITA:Sassari|ITA:Olbia-Tempio", 1870, 1960),       # Italy: the provinces of 1991, new ones have a fixed share
    ("ITA:Forlì-Cesena|ITA:Rimini", 1870, 1960),
    ("ITA:Cagliari|ITA:Carbonia-Iglesias|ITA:Medio Campidano", 1870, 1960),
    ("FIN:Finland Proper|FIN:Satakunta", 1870, 1950),   # Finland: the province of Turku and Pori, then Oulu, then Kuopio
    ("FIN:Kainuu|FIN:Northern Ostrobothnia", 1870, 1950),
    ("FIN:North Karelia|FIN:Northern Savonia", 1870, 1950),
    ("DNK:Hovedstaden|DNK:Sjælland", 1870, 1950),
    ("DNK:Midtjylland|DNK:Syddanmark", 1900, 1950),
    ("DNK:Midtjylland|DNK:Syddanmark|DNK:Nordjylland", 1870, 1870),
    ("FRA:Yvelines|FRA:Essonne|FRA:Hauts-de-Seine|FRA:Seine-Saint-Denis|FRA:Val-de-Marne|FRA:Val-d'Oise", 1870, 1870),
]
# rests on counts, but the units were cut or partly estimated: what the column `counted` says
ROUGH = [
    ("POL:Greater Poland|POL:Kuyavian-Pomeranian|POL:Silesian", 1870, 1900, "people, the part that was Russian or Austrian is estimated"),
    ("BIH:", 1900, 1900, "people, an official estimate between the censuses of 1895 and 1910"),
    ("BGR:", 1930, 1930, "people, 8 or 9 parts, divided as in 1934"),
    ("ALB:", 1950, 1950, "people, estimated between the counts of 1927 and 1955"),
    ("DNK:Midtjylland", 1870, 1900, "people, the part that was German is estimated"),
    ("BEL:Liege", 1870, 1900, "people, the part that was German is estimated"),
    ("MNE:", 1950, 1960, "people, estimated by the United Nations"),
    ("SMR:", 1950, 1950, "people, estimated by the United Nations"),
    ("BIH:", 2000, 2000, "people, estimated between the censuses of 1991 and 2013"),
    ("BIH:", 2020, 2020, "people, estimated from the census of 2013"),
    ("KOS:", 2000, 2000, "people, estimated between the censuses of 1991 and 2011"),
    ("KOS:", 2020, 2020, "people, estimated from the census of 2011"),
    ("MKD:", 2020, 2020, "people, estimated long after the last census of 2002"),
    ("FIN:", 1870, 1950, "people, 10 provinces, divided as around 1960"),
]
PLAIN = "people"
PORTUGAL = {1950: "people, estimated from 18 districts, divided as in 1960", 2000: PLAIN, 2020: PLAIN}      # 1864 and 1900: ../censuses/


def rule(rules, region, year):
    return next((r[-1] for r in rules if r[1] <= year <= r[2] and any(region.startswith(p) for p in r[0].split("|"))), None)


def read(path):
    """[(code, name, {year: people})]"""
    import openpyxl
    rows = openpyxl.load_workbook(path, read_only=True, data_only=True)["Population"].iter_rows(values_only=True)
    head = list(next(rows))
    return [(r[0], r[1], {y: r[head.index(y)] * 1000 for y in sorted(set(YEARS + TIMES))}) for r in rows if r[0]]


def same_growth(a, b, steps):
    return all(abs((a[t] / a[s]) / (b[t] / b[s]) - 1) < 6e-5 + 3 / min(a[s], b[s]) for s, t in steps)


def groups(units, year):
    """The regions of one country (as tuples) -> lists of tuples that have only one number between them."""
    first, last = SPECIAL.get((next(iter(units))[0][:3], year)) or STEPS.get(year, (0, 0))
    times = [t for t in TIMES if first <= t <= last]
    left, out = sorted(units), []
    while left:
        one = left.pop(0)
        together = next((t for t in TOGETHER if t[1] <= year <= t[2] and one[0].startswith(tuple(t[0].split("|")))), None)
        if together:
            block = [u for u in left if u[0].startswith(tuple(together[0].split("|")))]
        else:
            block = [u for u in left if times and same_growth(units[one], units[u], list(zip(times, times[1:])))]
        left = [u for u in left if u not in block]
        out.append([one] + block)
    return out


def main(path, check):
    regions = {r["region_id"]: r["country"] for r in csv.DictReader(open(OPEN / "regions.csv", encoding="utf-8"))}
    table = read(path)
    placed = match([(c, n) for c, n, _ in table], regions)
    people = defaultdict(lambda: defaultdict(float))
    for code, _, numbers in table:
        if code in placed:
            for y, n in numbers.items():
                people[placed[code][0]][y] += n
    lands = defaultdict(dict)
    for unit, numbers in people.items():
        lands[unit[0][:3]][unit] = numbers

    for name, rules in (("LEAVE_OUT", LEAVE_OUT), ("TOGETHER", TOGETHER), ("ROUGH", ROUGH)):
        for r in rules:
            for start in r[0].split("|"):
                if not any(u.startswith(start) for unit in people for u in unit):
                    raise SystemExit(f"{name}: no region begins with {start}")

    found = {}      # (land, year) -> [(regions, people, counted)]
    for land, units in lands.items():
        for year in YEARS:
            rows = []
            for block in groups(units, year):
                names = sorted({r for u in block for r in u})
                if any(rule(LEAVE_OUT, r, year) for r in names):
                    if not all(rule(LEAVE_OUT, r, year) for r in names):
                        raise SystemExit(f"{year}: only a part of {names} is left out")
                    continue
                rows.append((names, sum(units[u][year] for u in block), rule(ROUGH, names[0], year) or PLAIN))
            found[land, year] = rows
    pieces = [(r["region_id"], r["counted_in"], {y: float(r[f"part_{y}"]) for y in YEARS}) for r in csv.DictReader(open(HERE / "cuts.csv", encoding="utf-8"))]
    counts, places = [], []
    for (land, year), rows in sorted(found.items()):
        mine = {r for r in regions if r.startswith(land + ":") and r in {x for u in lands[land] for x in u}}
        if year in SPARE and all("../censuses/" in (rule(LEAVE_OUT, r, SPARE[year]) or "") for r in mine):
            continue
        if year in SPARE and mine == {names[0] for names, *_ in found[land, SPARE[year]] if len(names) == 1}:
            continue
        for names, number, counted in rows:
            unit = names[0] if len(names) == 1 else f"{names[0]} and {len(names) - 1} more"
            count = f"HANZE 2, {year}"
            counts.append([regions[names[0]], count, year, unit, round(number), counted, "estimate" if "estimate" in counted else "count", "hanze2"])
            part = {r: 1 - sum(p[year] for a, b, p in pieces if a == r and b not in names) for r in names}
            for a, b, p in pieces:
                if b in names and a not in names:
                    part[a] = part.get(a, 0) + p[year]
            places += [[regions[r], count, unit, r, round(x, 3) if x < 1 else 1] for r, x in part.items()]
    portugal = list(csv.DictReader(open(HERE / "portugal.csv", encoding="utf-8")))
    for year, counted in PORTUGAL.items():
        for code, name, numbers in table:
            mine = [r for r in portugal if r["code"] == code]
            if mine:
                counts.append(["Portugal", f"HANZE 2, {year}", year, "PRT: " + name, round(numbers[year]), counted, "estimate" if "estimate" in counted else "count", "hanze2"])
                places += [["Portugal", f"HANZE 2, {year}", "PRT: " + name, r["region_id"], float(r[f"part_{year}"])] for r in mine]
    replaced = [["year", "region_id", "number"]] + [[y, "; ".join(r), round(numbers[y])] for y in (1870, 1900, 1950, 2000, 2020)
                                                       for r, numbers in sorted(people.items()) if "../censuses/" in (rule(LEAVE_OUT, r[0], y) or "")]
    files = {"units.csv": [["code", "name", "region_id", "placed_by"]] + [[c, n, "; ".join(placed[c][0]), placed[c][1]] for c, n, _ in table if c in placed],
             "counts.csv": [["country", "count", "year", "unit", "number", "counted", "kind", "source_id"]] + counts,
             "places.csv": [["country", "count", "unit", "region_id", "part"]] + places,
             "replaced.csv": replaced}
    old = []
    for name, rows in files.items():
        text = io.StringIO()
        csv.writer(text, lineterminator="\n").writerows(rows)
        if check:
            if (HERE / name).read_text(encoding="utf-8") != text.getvalue():
                old.append(name)
        else:
            (HERE / name).write_text(text.getvalue(), encoding="utf-8")
    if old:
        raise SystemExit("not up to date: " + ", ".join(old))
    alone = defaultdict(set)
    some = defaultdict(set)
    size = defaultdict(int)
    main_part = [row for row in places if row[4] >= .5 and row[0] != "Portugal"]
    for row in main_part:
        size[row[1], row[2]] += 1
    for row in main_part:
        year = int(re.search(r"\d{4}$", row[1])[0])
        some[year].add(row[3])
        if size[row[1], row[2]] == 1:
            alone[year].add(row[3])
    print(f"{len(placed)} units of HANZE in {len({r for u in people for r in u})} regions, {len(counts)} numbers")
    for y in YEARS:
        print(f"{y}: {len(alone[y])} regions with a number of their own, {len(some[y] - alone[y])} more share one with others")


if __name__ == "__main__":
    main(sys.argv[1], "--check" in sys.argv)
