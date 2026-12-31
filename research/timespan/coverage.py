"""Counts for sources.csv how many of our regions each source covers.

The column `borders` says how a row is counted:
  today                      the source covers the whole country of today
  except: A; B               all regions of the country but these
  only: A; B                 only these
  Russian Empire @ 1851      the regions with at least half of their land inside that state in that year,
                             after the map of old states Cliopatria (CC BY 4.0, github.com/Seshat-Global-History-Databank/cliopatria)
  not stated                 the source does not say how far its land reached, so the count is "?"

python research/timespan/coverage.py path/to/cliopatria.geojson          counts, and stops if sources.csv says something else
python research/timespan/coverage.py path/to/cliopatria.geojson --write  writes the counts into sources.csv
Needs `pip install shapely`. Without the path it checks only the rows that need no old borders.
"""
import collections
import csv
import gzip
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OPEN = HERE.parents[1] / "open_map"
TABLE = HERE / "sources.csv"


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def old_borders(geojson):
    """A function (state, year) -> {region_id: share of its land inside that state}."""
    import numpy as np
    import shapely
    from shapely.geometry import shape

    ids, lat, lon = [], [], []
    with gzip.open(OPEN / "cells.csv.gz", "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            for col in range(int(r["first_col"]), int(r["last_col"]) + 1):
                ids.append(r["region_id"])
                lat.append(90 - (int(r["row"]) + 0.5) / 12)
                lon.append((col + 0.5) / 12 - 180)
    ids, lat, lon = np.array(ids), np.array(lat), np.array(lon)
    weight = np.cos(np.radians(lat))
    features = json.loads(Path(geojson).read_text(encoding="utf-8"))["features"]

    def inside(year, state=None):
        hit, found = np.zeros(len(ids), bool), False
        for f in features:
            p = f["properties"]
            if p["FromYear"] <= year <= p["ToYear"] and state in (None, p["Name"]):
                found = True
                g = shape(f["geometry"])
                if g.bounds[0] > 180 or g.bounds[1] > 85:
                    continue
                g = g if g.is_valid else shapely.make_valid(g)
                shapely.prepare(g)
                hit |= shapely.contains_xy(g, lon, lat)
        if not found:
            sys.exit(f"Cliopatria has no state '{state}' in {year}")
        return hit

    land = {}

    def shares(state, year):
        # Cliopatria's coast is rough, so only the land that it gives to any state counts
        if year not in land:
            land[year] = inside(year)
        a, b = collections.Counter(), collections.Counter()
        for i, w, x, y in zip(ids, weight, inside(year, state), land[year]):
            a[i] += w * (x and y)
            b[i] += w * y
        return {i: a[i] / b[i] for i in b if b[i]}

    return shares


def main():
    regions = read(OPEN / "regions.csv")
    rows = read(TABLE)
    path = next((a for a in sys.argv[1:] if not a.startswith("--")), None)
    shares, cache, wrong = old_borders(path) if path else None, {}, []
    for r in rows:
        mine = [x for x in regions if r["country"] in ("every country", x["state_today"])]
        names, rule = collections.Counter(x["region"] for x in mine), r["borders"]
        assert mine, r["country"]
        if rule == "today":
            n = len(mine)
        elif rule.startswith(("except:", "only:")):
            listed = {a.strip() for a in rule.split(":", 1)[1].split(";")}
            # some names in China stand for two regions, so a listed name must be the only one of its kind
            assert all(names[a] == 1 for a in listed), (r["country"], [a for a in listed if names[a] != 1])
            n = len(listed) if rule.startswith("only:") else len(mine) - len(listed)
        elif rule == "not stated":
            n = "?"
        elif shares:
            state, year = rule.rsplit(" @ ", 1)
            s = cache.setdefault(rule, shares(state, int(year)))
            n = sum(s.get(x["region_id"], 0) >= 0.5 for x in mine)
            near = [f"{x['region']} {s[x['region_id']]:.0%}" for x in mine if 0.25 < s.get(x["region_id"], 0) < 0.75]
            print(f"{r['country']}, {rule}: {n} of {len(mine)}", "| close: " + ", ".join(near) if near else "")
        else:
            continue
        for key, value in (("our_regions", len(mine)), ("regions_covered", n)):
            if r[key] != str(value):
                wrong.append((r["country"], r["years"], key, r[key], value))
                r[key] = str(value)
    if "--write" in sys.argv:
        with open(TABLE, "w", encoding="utf-8", newline="") as f:
            out = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
            out.writeheader()
            out.writerows(rows)
        print(len(wrong), "numbers written")
    elif wrong:
        sys.exit("\n".join(map(str, wrong)))
    print(len(rows), "rows,", len({r["country"] for r in rows} - {"every country"}), "countries of today")


if __name__ == "__main__":
    main()
