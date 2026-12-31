"""Moves the districts of 1951 and the councils of today in England and Wales back into the regions of our map.

  python research/timespan/counts/censuses/british_districts.py FOLDER           writes districts_1951.csv and councils.csv
  python research/timespan/counts/censuses/british_districts.py FOLDER --check   says only whether they are up to date

Our regions in England are the old counties, those in Wales the councils of today. No census since 1911 counts the old
counties. The Index of Place Names (IPN) of the Office for National Statistics says for each place in which old county it
lay, in which district of 1961, and in which council it lies today. It has no islands of one county inside another, just like
our map: Dudley stands under Staffordshire.

1951: a district goes to the old county of its places. If they lie in several counties, its wards or parishes are looked up
one by one. What has no place of its name goes to the county of the town itself (how = "not found"), or BY_HAND says where.
2001 and 2020: the councils of England are divided by the people of small areas (LSOA). A small area belongs to the old
county of the place that is nearest to its centre, within the same council. For 2001 we use the shares of 2011.

FOLDER holds these files of the private data set, all free under the Open Government Licence v3.0 (NAMES below).
Needs openpyxl, numpy and scipy.
"""
import csv
import difflib
import io
import re
import sys
import unicodedata
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import openpyxl
from scipy.spatial import cKDTree

HERE = Path(__file__).parent
NAMES = {"people": "Nomis 1951 - Census of England and Wales, county report table 3.zip", "areas": "Nomis 1951 - Census metadata.xlsx",
         "places": "Office for National Statistics 2024 - Index of Place Names in Great Britain.zip",
         "councils": "Nomis 2026 - Population estimates by council, mid-2001 and mid-2020.csv",
         "small": "Nomis 2026 - Population estimates by small area (LSOA 2021), mid-2011 and mid-2020, with centres.zip"}
DISTRICTS = {"County Borough", "Municipal Borough", "Urban District", "Rural District", "Metropolitan Borough", "County Corporate"}
# the names of the counties of 1951 in the census -> in the IPN
COUNTY = {"Brecknockshire": "Breconshire", "Rutlandshire": "Rutland", "Southampton": "Hampshire", "Isle of Wight": "Wight, Isle of",
          "Yorkshire, East Riding": "Yorkshire (East Riding)", "Yorkshire, North Riding": "Yorkshire (North Riding)", "Yorkshire, West Riding": "Yorkshire (West Riding)",
          **{c: c + "shire" for c in ("Gloucester", "Hertford", "Leicester", "Northampton", "Nottingham", "Oxford", "Stafford", "Warwick", "Worcester")}}
# the councils of today -> our regions, where the names differ
REGION = {"Isle of Anglesey": "Anglesey", "Rhondda Cynon Taf": "Rhondda, Cynon, Taff", "Aberdeen City": "Aberdeen", "City of Edinburgh": "Edinburgh",
          "Dundee City": "Dundee", "Glasgow City": "Glasgow", "Na h-Eileanan Siar": "Eilean Siar", "Orkney Islands": "Orkney",
          "Perth and Kinross": "Perthshire and Kinross", "North Ayrshire": "North Ayshire"}
COMMON = {"castle", "park", "town", "victoria"}         # ward names that say nothing about the place
# wards without a place of their name, or with a misleading one: (district, ward) -> old county
BY_HAND = {
    ("Birmingham", "Sandwell"): "Staffordshire",            # part of Handsworth, which was in Staffordshire
    ("Birmingham", "Soho"): "Staffordshire",                # the same
    ("Bristol", "Somerset"): "Somerset",                    # south of the Avon
    ("Stockport", "Heaton Lane"): "Lancashire",             # north of the Mersey
    ("Deptford", "Hatcham"): "Surrey",                      # the old manor of Hatcham, today New Cross
    ("Great Yarmouth", "St. Andrew's"): "Suffolk",          # Gorleston, whose church is St Andrew's
    **{("Mossley", c): c for c in ("Cheshire", "Lancashire", "Yorkshire")},         # the wards have the names of the counties
}


def norm(name):
    name = unicodedata.normalize("NFKD", name).lower()
    name = re.sub(r",.*|\(.*?\)", "", name)
    name = re.sub(r"\b(saint|st)\b\.? ", "st ", name)
    return re.sub(r"\s+", " ", re.sub(r"[^a-z ]", "", re.sub(r"[-.']", lambda m: "" if m[0] == "'" else " ", name))).strip()


def read_places(folder):
    with zipfile.ZipFile(folder / NAMES["places"]) as z:
        name = next(n for n in z.namelist() if n.endswith(".csv"))
        return [r for r in csv.DictReader(io.TextIOWrapper(z.open(name), encoding="cp1252", newline="")) if r["ctyhistnm"]]


def key(place):
    """(old county, council of today in Wales)"""
    return place["ctyhistnm"], place["lad23nm"] if place["ctry23nm"] == "Wales" else ""


def census_1951(folder, places):
    with zipfile.ZipFile(folder / NAMES["people"]) as z:
        name = next(n for n in z.namelist() if n.endswith("1951_cr03_values.csv") and "MACOSX" not in n)
        rows = list(csv.DictReader(io.TextIOWrapper(z.open(name), encoding="utf-8-sig", newline="")))
    people = {int(r["area_id"][-5:]): int(r["5c3_0003"] or 0) for r in rows}        # 5c3_0003: people in 1951
    name, kind, inside, above = {}, {}, defaultdict(set), defaultdict(set)
    sheet = openpyxl.load_workbook(folder / NAMES["areas"], read_only=True)["1951_area_relationships"]
    for r in sheet.iter_rows(min_row=2, values_only=True):
        if r[0]:
            a, b = int(r[0]) % 100000, int(r[5]) % 100000
            name[a], kind[a], name[b], kind[b] = r[1], r[3], r[6], r[8]
            inside[a].add(b)
            above[b].add(a)

    of_district, of_name, in_county, in_town, in_land = (defaultdict(t) for t in (Counter, Counter, Counter, list, list))
    for r in places:
        if r["descnm"] in ("LOC", "PAR", "WD") and r["cty61nm"] and r["ctry23nm"] in ("England", "Wales"):
            district = r["cty61nm"].replace(" and the Isles of Scilly", ""), norm(r["lad61nm"])
            of_district[district][key(r)] += 1
            in_county[district[0]][key(r)] += 1
            of_name[district + (norm(r["place23nm"]),)][key(r)] += 1
            in_town[district[1]].append((norm(r["place23nm"]), key(r)))
            in_land[district[0]].append((norm(r["place23nm"]), key(r)))

    def county(d):
        for start in ("Administrative County with any", "Administrative County (excl"):
            for a in above[d]:
                if kind[a].startswith(start):
                    return name[a]
        return "London"

    def look_up(district, town, ward):
        """The county of the ward or parish by its name: all places of this name, else places that hold a part of the name."""
        found = of_name.get(district + (norm(ward),), {})
        if len(found) == 1:
            return next(iter(found))
        for part in [ward] + re.split(r" and | & ", ward):
            part = re.sub(r"\s+", " ", re.sub(r"\b(north|south|east|west|central|upper|lower)\b", "", norm(part))).strip()
            if len(part) >= 4 and part not in COMMON and not part.startswith("st "):
                same = {k for n, k in in_town[town] if n == part} or {k for n, k in in_town[town] if re.search(rf"\b{re.escape(part)}\b", n)}
                if len(same) == 1:
                    return same.pop()
        return None

    out = []
    for d in sorted((d for d in kind if kind[d] in DISTRICTS), key=lambda d: (county(d), name[d])):
        land, town = county(d), norm(name[d])
        district = COUNTY.get(land, land), town
        found = of_district.get(district) or Counter()
        if not found:                                       # another spelling in the IPN, such as Rotheram
            close = difflib.get_close_matches(town, [t for c, t in of_district if c == district[0]], 1, .8)
            if close:
                town = close[0]
                district = district[0], town
                found = of_district[district]
            else:                                           # a district that was gone by 1961: the place of its name
                found = Counter(k for n, k in in_land[district[0]] if n == town)
                found = found if len(found) == 1 else Counter()
        own = {k for n, k in in_town[town] if n == town and k in found} if kind[d] != "Rural District" else set()
        main = [k for k, _ in (found or in_county[district[0]]).most_common()]
        same = [k for k in main if k[0] == district[0]]     # the old county with the name of the county of 1951
        most = own.pop() if len(own) == 1 else same[0] if same and kind[d] != "Rural District" else main[0]
        got = Counter()
        if len(found) <= 1:
            got[most, "all places" if found else "not in the list"] = people[d]
        else:
            want = "Civil Parish" if kind[d] == "Rural District" else "Ward"
            parts = [p for p in inside[d] if kind[p] == want and p in people]
            if not parts or abs(sum(people[p] for p in parts) - people[d]) > .02 * people[d]:
                got[most, "not divided"] = people[d]
            else:
                for p in parts:
                    hand = BY_HAND.get((norm(name[d]).title(), name[p]))
                    k = (hand, "") if hand else look_up(district, town, name[p])
                    got[k or most, ("by hand" if hand else "by name") if k else "not found"] += people[p]
                got[most, "not found"] += people[d] - sum(got.values())
        for (k, how), n in sorted(got.items()):
            if n:
                elsewhere = 1 - found[k] / sum(found.values()) if how in ("not found", "not divided") else 0
                out.append([land, name[d], kind[d], *k, n, how, round(n * elsewhere)])
    if sum(r[5] for r in out if r[4]) != people[22162] or sum(r[5] for r in out if not r[4]) != people[22161]:
        raise SystemExit("1951: the districts do not add up to England and to Wales")
    return [["county_1951", "district", "kind", "old_county", "council_today", "people", "how", "doubt"]] + out


def globe(lat, lon):
    lat, lon = np.radians(np.array(lat, float)), np.radians(np.array(lon, float))
    return np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], 1)


def councils(folder, places):
    """Year, council, region and people. In Scotland and Wales the councils are our regions, in England they are divided."""
    here = [r for r in places if r["descnm"] == "LOC" and r["ctry23nm"] == "England" and r["ctyhistnm"] != "Flintshire" and r["lat"]]
    rows = [r for r in csv.DictReader(open(folder / NAMES["councils"], encoding="utf-8-sig")) if r["GEOGRAPHY_CODE"][0] != "N"]     # not Northern Ireland
    full = {r["GEOGRAPHY_NAME"][:28].strip(): r["GEOGRAPHY_NAME"] for r in rows}       # the IPN cuts "Bournemouth, Christchurch and Poole"
    of_council = defaultdict(list)
    for i, r in enumerate(here):
        of_council[full.get(r["lad23nm"], r["lad23nm"])].append(i)
    where = globe([r["lat"] for r in here], [r["long"] for r in here])
    _, near = cKDTree(where).query(where, k=2)
    same = np.mean([here[a]["ctyhistnm"] == here[b if b != i else a]["ctyhistnm"] for i, (a, b) in enumerate(near) for a in [i]])
    print(f"{100 * same:.1f} % of {len(here)} places in England lie in the same old county as the place next to them")

    with zipfile.ZipFile(folder / NAMES["small"]) as z:
        centre = {r["code"]: (r["lat"], r["lon"]) for r in csv.DictReader(io.TextIOWrapper(z.open("centres.csv"), encoding="utf-8"))}
        small = [r for r in csv.DictReader(io.TextIOWrapper(z.open("people.csv"), encoding="utf-8")) if r["code"][0] == "E"]
    codes = sorted({r["code"] for r in small})
    label = {r["code"]: r["name"].rsplit(" ", 1)[0] for r in small}       # "Hartlepool 001A": the council of 2021
    points = dict(zip(codes, globe([centre[c][0] for c in codes], [centre[c][1] for c in codes])))
    _, first = cKDTree(where).query(np.array([points[c] for c in codes]))
    votes = defaultdict(Counter)
    for c, i in zip(codes, first):
        votes[label[c]][full.get(here[i]["lad23nm"], here[i]["lad23nm"])] += 1
    now = {old: old if old in of_council else v.most_common(1)[0][0] for old, v in votes.items()}     # councils that were joined in 2023
    county = {}
    for council, group in of_council.items():
        mine = [c for c in codes if now[label[c]] == council]
        if mine:
            _, i = cKDTree(where[group]).query(np.array([points[c] for c in mine]))
            county.update({c: here[group[k]]["ctyhistnm"] for c, k in zip(mine, i)})
    part = {"2011": defaultdict(Counter), "2020": defaultdict(Counter)}
    for r in small:
        part[r["year"]][now[label[r["code"]]]][county[r["code"]]] += int(r["people"])

    out = [["year", "council", "region_id", "people"]]
    for r in rows:
        year, council, n = r["DATE_NAME"], r["GEOGRAPHY_NAME"], int(r["OBS_VALUE"])
        if r["GEOGRAPHY_CODE"][0] == "E":
            shares = part["2011" if year == "2001" else year][council]
            left = n
            for i, (c, people) in enumerate(shares.most_common()[::-1]):
                mine = left if i == len(shares) - 1 else round(n * people / sum(shares.values()))
                left -= mine
                out.append([year, council, "ENG:" + c, mine])
        else:
            out.append([year, council, ("SCO:" if r["GEOGRAPHY_CODE"][0] == "S" else "WAL:") + REGION.get(council, council), n])
    if sum(r[3] for r in out[1:]) != sum(int(r["OBS_VALUE"]) for r in rows):
        raise SystemExit("2001 and 2020: people of a council were lost")
    return out[:1] + sorted(out[1:])


def main(folder, check):
    places = read_places(folder)
    for name, rows in (("districts_1951.csv", census_1951(folder, places)), ("councils.csv", councils(folder, places))):
        text = io.StringIO()
        csv.writer(text, lineterminator="\n").writerows(rows)
        if not check:
            (HERE / name).write_text(text.getvalue(), encoding="utf-8")
        elif (HERE / name).read_text(encoding="utf-8") != text.getvalue():
            raise SystemExit("not up to date: " + name)
        print(name, len(rows) - 1, "rows")


if __name__ == "__main__":
    main(Path(sys.argv[1]), "--check" in sys.argv)
