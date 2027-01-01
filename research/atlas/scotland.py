"""Scotland in 1755 and 1801: the cities and the other regions that are only a part of an old shire.

    python research/atlas/scotland.py      shows the people of every region in both years

The people of the shires are those in Kyd's book (scotland.txt). The book of 1798 puts some parishes in another shire, so 16 of its 33 shires differ in 1755, by 11 % at most (Roxburgh). The whole country has the same
sum there, 1,265,380. Before, HYDE divided the shires, and it put 5,750 people into Dundee, where the census of 1801 counted 26,084.
Now the parishes in scotland_parishes.csv go to the region of today where most of them lies, and the rest of a shire goes to the region that is left.
1755: A. Webster's count. We copied it from J. G. Kyd, Scottish Population Statistics, 1952, pages 14 to 62 (the page numbers in the table), and compared it with the print of 1798, which is free of rights:
J. Sinclair, The Statistical Account of Scotland, volume 20, pages 587 to 621. It prints Aberdeen with Footdie and Glasgow with the Barony as one number each, all others are the same. 1801: Comparative account of the population of Great Britain in the years 1801, 1811, 1821 and 1831, London 1831, pages 367 to 404.
The sums of the shires in that book differ a little from Kyd's (1,599,068 and 1,608,420 people in the whole country), among other things because it prints a dash for a few parishes such as Dalserf and Resolis.
So its parishes of 1801 are set to the shires of Kyd (by at most 2.3 %).
Weak points: a parish goes to one region as a whole, and for some on the edge of Dundee (Strathmartine, Mains, Liff and Benvie) and for Cardross no source says how many of its people lived on which side of the border of today.
Kettins, Duthil and Abernethy lay in Angus and Elgin and lie in other regions today (3,247 people together in 1801), they stay with their old shire."""
import csv
from collections import defaultdict
from pathlib import Path

import data_more as N

HERE = Path(__file__).resolve().parent
# the shires in the book of 1831, people of 1801
BOOK = {"Aberdeen": 123082, "Kincardine": 26349, "Angus": 99127, "Midlothian": 122954, "West_Lothian": 17844, "Lanark": 146699, "Renfrew": 78056, "Dunbarton": 20710, "Stirling": 50825, "Clackmannan": 10858, "Perth": 126366,
        "Inverness": 74292, "Ross_and_Cromarty": 55343}
# what is left of an old unit when its parishes in the table are taken out: {old unit: [(region, part of it)]}. All other old units stay as they are
REST = {"North-east": [("Aberdeenshire", 1.), ("Moray", 1.)], "Angus": [("Angus", 1.)], "Midlothian": [("Midlothian", 1.)], "Lanark": [("South Lanarkshire", 1.)], "Renfrew": [("Renfrewshire", 1.)],
        "Stirling, Clackmannan and Dunbarton": [("Stirling", 1.)], "Perth and Kinross": [("Perthshire and Kinross", 1.)], "Highlands": [("Highland", .95)]}


def units():
    "{name: ([(region, part)], [people of 1755, of 1801])}"
    shire = {x.split()[0]: [int(v) for v in x.split()[1:]] for x in open(HERE / "scotland.txt").read().strip().split("\n")}
    part, people = {}, defaultdict(lambda: [0., 0.])
    for line in N.SCOT.strip().split("\n"):
        unit, shires, regions = (x.strip() for x in line.split(" | "))
        part[unit] = REST.get(unit) or [(r.split(":")[0], float((r.split(":") + ["1"])[1])) for r in regions.split(",")]
        for i in (0, 1):
            people[unit][i] += sum(shire[s][i] for s in shires.split(","))
    alone = {p[0][0]: u for u, p in part.items() if len(p) == 1 or u == "Argyll and Bute"}      # parishes of another shire join the unit that holds the rest of their region
    for r in csv.DictReader(open(HERE / "scotland_parishes.csv", encoding="utf-8")):
        to = alone.get(r["region"], r["region"])
        part.setdefault(to, [(r["region"], 1.)])
        for i, n in enumerate((float(r["people_1755"] or 0), float(r["people_1801"] or 0) * shire[r["shire"]][1] / BOOK[r["shire"]])):
            people[r["old_unit"]][i] -= n
            people[to][i] += n
    name = {"North-east": "North-east without Aberdeen", "Highlands": "Highlands without the Outer Hebrides"}
    return {name.get(u, part[u][0][0] if u in REST else u): (part[u], people[u]) for u in part}


if __name__ == "__main__":
    now = {(r["region_id"], r["year"]): r for r in csv.DictReader(open(HERE.parents[1] / "open_map/estimates.csv", encoding="utf-8")) if r["country"] == "Scotland"}
    print(f"{'unit':42}{'1755':>9}{'1801':>9}{'times':>7}{'our map of 1800':>17}{'HYDE':>9}")
    for u, (p, (a, b)) in sorted(units().items()):
        m, h = (sum(w * float(now["SCO:" + r, "1800"][k]) for r, w in p) for k in ("people", "hyde_people"))
        print(f"{u:42}{a:9,.0f}{b:9,.0f}{b / a:7.2f}{m:17,.0f}{h:9,.0f}")
    print("all", [round(sum(v[i] for _, v in units().values())) for i in (0, 1)])
