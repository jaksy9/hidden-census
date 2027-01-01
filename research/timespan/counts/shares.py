"""Which part of each district of 1857 lies in which region of today: by the old maps where we have them (before_1870/by_map.csv, made by old_maps.py),
or else by its town (before_1870/divided.csv)."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
WAYS = "by_land", "by_hyde", "by_places"


def table(path):
    return list(csv.DictReader(open(HERE / path, encoding="utf-8")))


def austria_1857():
    """Rows with land, kreis, unit, region_id, part, and the three ways. Without a map all three are the part that divided.csv takes."""
    maps = table("before_1870/by_map.csv")
    known = {(r["land"], r["kreis"], r["unit"]) for r in maps}
    rest = [r for r in table("before_1870/divided.csv") if r["land"] != "Prussia" and (r["land"], r["kreis"], r["unit"]) not in known]
    return [*maps, *({**r, **dict.fromkeys(WAYS, r["part"])} for r in rest)]


def far_apart(ways, n):
    """Do the three ways and the number that we take (n) differ by more than a tenth of it?"""
    return max(*ways, n) - min(*ways, n) > .1 * n
