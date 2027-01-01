"""People of Prussian Silesia in 1817 in the regions of today.

    python research/atlas/silesia_1817.py      shows the result. Needs only this repository

Until now one number stood for the whole province, and HYDE divided it, with too many people where the industry grew only later.
Hassel (1819) gives the people of the four government districts in 1817 and of their Kreise, most of them in 1816 (silesia_1817.csv). The year is not printed beside Breslau and Liegnitz: we take it from the other two.
The Kreise of the east go to today's regions Opole and Silesian. The rest of the province, which lies further west, is divided like its people of 1849 (research/timespan/counts/before_1870).
Where a border of today cuts a Kreis, the parts of 1849 hold there too.
The size of the province is its count of 1816, 1,942,063 people, which stands in our list of the Prussian provinces under 1817. Hassel's four districts add up to 1,992,598 (2.6 % more) a year later.
The parts in Saxony (4 %), Greater Poland (1.5 %) and the Czech lands (1 %) are left out: other counts hold those regions.
"""
import csv
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
COUNTS = HERE.parent / "timespan/counts/before_1870"


def rows(path):
    return list(csv.DictReader(open(path, encoding="utf-8")))


def divide():
    """{region: part of the people of the province}"""
    parts = defaultdict(dict)
    for r in rows(COUNTS / "divided.csv"):
        if r["land"] == "Prussia" and r["kreis"] in ("Breslau", "Liegnitz", "Oppeln"):
            parts[r["unit"]][r["region_id"]] = float(r["part"])
    book = rows(HERE / "silesia_1817.csv")
    whole = {r["name"]: float(r["people"]) for r in book if r["part_of"] == "district"}
    kreise = [(r["part_of"], float(r["people"]), parts[r["district_1849_or_note"]]) for r in book if r["part_of"] != "district"]
    printed = sum(n for d, n, _ in kreise if d == "Oppeln")      # a few of its Kreise have numbers of 1803 and 1806 (Gross-Strehlitz from before it got 22 places from its neighbours, page 253), and the soldiers are missing: all are raised alike to the printed total
    out = defaultdict(float)
    for d, n, p in kreise:
        for r, w in p.items():
            out[r] += n * w / sum(p.values()) * (whole["Oppeln"] / printed if d == "Oppeln" else 1)
    n49 = {r["kreis"]: float(r["people"]) for r in rows(COUNTS / "printed/prussia_1849.csv") if r["kreis"] in parts and r["district"] in ("Breslau", "Liegnitz", "Oppeln")}
    done = {r["district_1849_or_note"] for r in book if r["part_of"] != "district"}
    west = defaultdict(float)
    for u, p in parts.items():
        if u not in done:
            for r, w in p.items():
                west[r] += n49[u] * w
    rest = sum(whole.values()) - sum(out.values())
    for r, n in west.items():
        out[r] += rest * n / sum(west.values())
    return {r: n / sum(whole.values()) for r, n in out.items()}


def units(total):
    """total: people of the province. Returns {name: (people, [(region, part of the region's people that lived in the province)])}, only for Poland."""
    share = divide()
    n49, all49 = defaultdict(float), {}
    people = {(r["district"], r["kreis"]): float(r["people"]) for r in rows(COUNTS / "printed/prussia_1849.csv")}
    every = defaultdict(float)
    for r in rows(COUNTS / "divided.csv"):
        if r["land"] == "Prussia":
            n = people[r["kreis"], r["unit"]] * float(r["part"])
            every[r["region_id"]] += n
            if r["kreis"] in ("Breslau", "Liegnitz", "Oppeln"):
                n49[r["region_id"]] += n
    cover = {r["region_id"]: float(r["of_region"]) for r in rows(COUNTS / "covered.csv") if r["state"] == "Prussia"}
    return {"Silesia, now " + r[4:]: (total * s, [(r, round(cover[r] * n49[r] / every[r], 3))]) for r, s in share.items() if r in ("POL:Lower Silesian", "POL:Opole", "POL:Silesian", "POL:Lubusz")}


if __name__ == "__main__":
    for r, s in sorted(divide().items(), key=lambda x: -x[1]):
        print(f"{r:22} {100 * s:5.1f} % of the province")
    for u, (n, q) in units(1942063).items():
        print(f"{u:30} {n:10,.0f}  {q}")
