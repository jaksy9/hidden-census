"""Which part of every rural district (plasă) of Bessarabia in 1930 lies in which region of today?

The census volume lists the villages of each plasă, the largest first (printed/bessarabia_1930_villages.csv has up to
20 of each). Each name is looked for in GeoNames (CC BY 4.0), and of several places with one name we take the one next
to the other villages of its plasă. The part of a plasă in a region is the part of its found villages there.

  python research/timespan/counts/place_plase.py FOLDER     FOLDER holds the files of the private data set

Writes plase_1930.csv: county, unit, region_id, part, found (villages found), of (villages looked for).
"""
import csv
import difflib
import gzip
import re
import sys
import unicodedata
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
ENDING = {"targ", "sat", "vechi", "veche", "noua", "nou", "noui", "mare", "mari", "mic", "de", "jos", "sus", "lui"}
# towns: the place of today
TOWN = {"Municipiul Cetatea-Albă": "Bilhorod-Dnistrovskyi", "Oraşul Tuzla": "Tuzly", "Oraşul Hotin": "Khotyn", "Oraşul Tighina": "Bender",
        "Oraşul Ismail": "Izmail", "Oraşul Bolgrad": "Bolhrad", "Oraşul Chilia-Nouă": "Kiliya", "Oraşul Reni": "Reni", "Oraşul Vâlcov": "Vylkove"}


def plain(name):
    name = name.lower().replace("â", "i").replace("î", "i").replace("ă", "a")
    name = "".join(c for c in unicodedata.normalize("NFD", name) if not unicodedata.combining(c))
    return re.sub(r"[^a-z]+", " ", name).strip()


def main(folder):
    region = {}
    for r in csv.DictReader(gzip.open(ROOT / "open_map/cells.csv.gz", "rt")):
        if r["region_id"][:3] in ("MDA", "UKR"):
            if r["region_id"] in ("UKR:Vinnytsya", "UKR:Khmel'nyts'kyy"):
                continue                                                      # beyond the Dniester
            for c in range(int(r["first_col"]), int(r["last_col"]) + 1):
                region[int(r["row"]), c] = r["region_id"]
    spots, where = np.array([((c + .5) / 12 - 180, 90 - (r + .5) / 12) for r, c in region]), list(region.values())
    places, by_name = [], defaultdict(set)
    for f in ("MD", "UA"):
        with zipfile.ZipFile(Path(folder) / f"datasets/GeoNames/{f} 2026-12-31.zip") as z:
            lines = z.read(f"{f}.txt").decode("utf-8").splitlines()
        for line in lines:
            x = line.split("\t")
            lat, lon = float(x[4]), float(x[5])
            if x[6] == "P" and 45 < lat < 48.7 and 26.4 < lon < 30.8 and x[10] not in ("24", "09"):
                for n in {x[1], *x[3].split(",")}:
                    by_name[plain(n)].add(len(places))
                places.append((lon, lat, int(x[14] or 0)))
    xy = np.array(places)[:, :2] * [.68, 1]
    names = list(by_name)

    def look(name):
        full = plain(re.sub(r"\(.*", "", name))
        short = " ".join(w for w in full.split() if w not in ENDING) or full
        for n in (full, short):
            if by_name.get(n):
                return by_name[n]
        return set().union(*(by_name[n] for n in difflib.get_close_matches(short, names, 3, .88)))

    def home(k):
        return where[np.hypot(*((spots * [.68, 1] - xy[k]).T)).argmin()]

    out = []
    groups = defaultdict(list)
    for r in csv.DictReader(open(HERE / "printed/bessarabia_1930_villages.csv", encoding="utf-8")):
        groups[r["county"], r["unit"]].append(r["village"])
    for (county, unit), villages in groups.items():
        found = [sorted(look(v)) for v in villages]
        found = [f for f in found if f]
        mid = np.median([xy[f].mean(0) for f in found if len(f) <= 2] or [xy[f].mean(0) for f in found], 0)
        for _ in range(5):
            pick = [min(f, key=lambda k: np.hypot(*(xy[k] - mid))) for f in found]
            mid = np.median(xy[pick], 0)
        pick = [k for k in pick if np.hypot(*(xy[k] - mid)) < .45]           # 50 km
        for r, n in sorted(Counter(home(k) for k in pick).items()):
            out.append([county, unit, r, round(n / len(pick), 4), len(pick), len(villages)])
    for r in csv.DictReader(open(HERE / "printed/bessarabia_1930.csv", encoding="utf-8")):
        if r["level"] == "town":
            name = TOWN.get(r["unit"], re.sub("Municipiul |Oraşul ", "", r["unit"]))
            k = max(look(name), key=lambda k: places[k][2])
            out.append([r["county"], r["unit"], home(k), 1, 1, 1])
    with open(HERE / "plase_1930.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("county unit region_id part found of".split())
        w.writerows(out)
    print(len(groups), "plăși, villages found:", sum({(o[0], o[1]): o[4] for o in out if o[5] > 1}.values()), "of", sum(map(len, groups.values())))


if __name__ == "__main__":
    main(sys.argv[1])
