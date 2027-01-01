"""Eastern and south-eastern Europe near 1900, and Serbia and Bulgaria before that, in the regions of our map.

  python research/timespan/counts/eastern_1900/make.py           works out counts.csv and places.csv from printed/, by_map.csv, divided.csv, covered.csv and serbia_parts.csv
  python research/timespan/counts/eastern_1900/make.py --check   says only whether they are up to date

Every table must add up to its printed total, or the script stops. Where the book itself is wrong, the difference stands here (adds_up).
Which part of a district lies in which region of today: ../old_maps.py, divide.py, romania.py and serbia_map.py. The sources stand in ../sources.csv.
Nothing here changes the map: that is step 3 of docs/plan-timespan.md.
"""
import csv
import io
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import shares  # noqa: E402

OPEN = HERE.parents[3] / "open_map"
counts = [["country", "count", "year", "unit", "number", "counted", "kind", "source_id"]]
places = [["country", "count", "unit", "region_id", "part"]]
BORDER = "people, estimate where a border of today cuts old districts"
LOST = []                                                               # pieces of less than 5 % of a region: count, region, people


def table(path):
    return list(csv.DictReader(open(path, encoding="utf-8")))


def read(name):
    return table(HERE / "printed" / name)


COUNTRY = {r["region_id"]: r["country"] for r in table(OPEN / "regions.csv")}
COVERED = defaultdict(dict)
for row in table(HERE / "covered.csv"):
    COVERED[row["land"]][row["region_id"]] = float(row["of_region"])


def part(p):
    """More than 95 % of a region is all of it."""
    return 1 if p > .95 else round(p, 3)


def holds(count, inside, region, n):
    """Does the unit hold at least 5 % of the region? If not, its people there are left out, and LOST keeps them."""
    if inside.get(region, 0) < .05:
        LOST.append((count, region, round(n)))
    return inside.get(region, 0) >= .05


def add(count, year, number, regions, counted, source, unit=None):
    """regions: {region: the part of its people that the unit holds}"""
    country, = {COUNTRY[r] for r in regions}
    unit = unit or " and ".join(regions)
    counts.append([country, count, year, unit, round(number), counted, "estimate" if "estimate" in counted else "count", source])
    places.extend([country, count, unit, r, p] for r, p in regions.items())


def adds_up(name, parts, total, wrong=0):
    """wrong: by how much the printed parts differ from the printed total in the book itself"""
    if sum(parts) != total + wrong:
        raise SystemExit(f"{name}: the parts give {sum(parts)}, printed {total}")


def gotha(country):
    return {r["unit"]: int(r["people"]) for r in read("gotha_1900.csv") if r["country"] == country and r["people"]}


def divided(land, people):
    """The people of the districts of a land by region of today, the same without the step with the areas, and only from districts of
    which at least two thirds lie in the region (not Temes and Torontál, whose border divide.py takes from 1857)."""
    ours, plain, safe, done = defaultdict(float), defaultdict(float), defaultdict(float), defaultdict(lambda: [0, 0])
    for r in table(HERE / "divided.csv"):
        if r["land"] == land:
            done[r["unit"]] = [a + float(r[k]) for a, k in zip(done[r["unit"]], ("part", "part_before"))]
            ours[r["region_id"]] += people[r["unit"]] * float(r["part"])
            plain[r["region_id"]] += people[r["unit"]] * float(r["part_before"])
            safe[r["region_id"]] += people[r["unit"]] * float(r["part"]) * (float(r["part"]) >= .66 and r["unit"] not in ("Temes", "Torontál"))
    if land != "Hungary" and set(done) != set(people):
        raise SystemExit(f"{land}: no region for {set(people) ^ set(done)}")
    lost = [u for u, sums in done.items() if max(abs(x - 1) for x in sums) > .005]
    if lost:
        raise SystemExit(f"{land}: not divided completely: {lost}")
    return ours, plain, safe


def by_region(land, people, count, year, source, regions="", more=None, covered=None):
    """One number for each region of today of which the land held at least 5 %. An estimate where the two ways differ by more than a tenth,
    or where less than half of the people come from districts that lie mostly in the region."""
    ours, plain, safe = divided(land, people)
    for region, n in (more or {}).items():
        for sums in (ours, plain, safe):
            sums[region] += n
    inside = covered or COVERED[land]
    for region, n in sorted(ours.items()):
        if region.startswith(tuple(regions.split()) or "") and holds(count, inside, region, n):
            guess = abs(plain[region] - n) > .1 * n or safe[region] < .5 * n
            add(count, year, n, {region: part(inside[region])}, BORDER if guess else "people", source)
    return ours


def by_map(land, people):
    """{region: [its people, and the same in each of the three ways]} by the maps of the old districts"""
    out, done = defaultdict(lambda: [0.0] * 4), set()
    for r in table(HERE / "by_map.csv"):
        if r["land"] == land:
            done.add(r["unit"])
            for k, way in enumerate(("part", *shares.WAYS)):
                out[r["region_id"]][k] += people[r["unit"]] * float(r[way])
    if done != set(people) or abs(sum(n for n, *_ in out.values()) - sum(people.values())) > 1:
        raise SystemExit(f"{land}: not divided completely: {done ^ set(people)}")
    return dict(sorted(out.items()))


def littoral(region):
    """Which part of the people of Görz and of Istria lived in this region in 1857, without the city of Trieste"""
    parts, printed = defaultdict(float), {(r["land"], r["kreis"], r["district"]): int(r["people"]) for r in table(HERE.parent / "before_1870" / "printed" / "austria_1857.csv")}
    for r in shares.austria_1857():
        if r["land"] == "Littoral" and r["region_id"] == region:
            parts[r["kreis"]] += printed[r["land"], r["kreis"], r["unit"]] * float(r["part"]) / printed[r["land"], r["kreis"], "Total"]
    return parts["Görz"], parts["Istria"]


def hungary():
    """The census of 31 December 1900. Syrmia belonged to Croatia: of its people those of our region Vukovar (HANZE 2, 1900) are taken off,
    and the rest is divided like the same land in 1857 (before_1870/)."""
    rows = read("hungary_1900.csv")
    people = {r["unit"]: int(r["people"]) for r in rows if r["kind"] in ("county", "city") and r["people"]}
    division = defaultdict(int)
    for r in rows:
        if r["kind"] in ("county", "city") and r["people"]:
            division[r["division"]] += int(r["people"])
        elif r["kind"] == "subtotal":
            adds_up("Hungary 1900, " + r["division"], [division[r["division"]]], int(r["people"]))
    adds_up("Hungary 1900", people.values(), next(int(r["people"]) for r in rows if r["unit"] == "Ungarn (allein)"), -38955)       # Fiume has a dash
    syrmia = int(read("syrmia_1901.csv")[0]["people"]) - next(int(r["number"]) for r in table(HERE.parent / "hanze" / "counts.csv")
                                                             if (r["count"], r["unit"]) == ("HANZE 2, 1900", "HRV:Vukovarsko-Srijemska"))
    then, old = defaultdict(float), {(r["land"], r["kreis"], r["district"]): int(r["people"]) for r in table(HERE.parent / "before_1870" / "printed" / "austria_1857.csv")}
    for r in shares.austria_1857():
        if r["unit"] in ("Illok", "Ruma", "Peterwardeiner", "Karlowitz", "Semlin") and r["region_id"][:3] == "SRB":
            then[r["region_id"]] += old[r["land"], r["kreis"], r["unit"]] * float(r["part"])
    serbian = {r: syrmia * n / sum(then.values()) for r, n in then.items()}
    ours = by_region("Hungary", people, "Hungary 1900", 1900, "meyers1908", "ROU SRB UKR", {"SRB:Južno-Bački": serbian["SRB:Južno-Bački"]})
    add("Hungary 1900", 1900, serbian["SRB:Sremski"], {"SRB:Sremski": 1}, BORDER, "meyers1908")
    belgrade = 1 - next(float(r["part"]) for r in table(HERE.parent / "before_1870" / "places.csv") if r["region_id"] == "SRB:Grad Beograd")
    add("Hungary 1900", 1900, serbian["SRB:Grad Beograd"], {"SRB:Grad Beograd": round(1 - belgrade, 3)}, BORDER, "meyers1908", "Zemun and the land around it")
    return ours, belgrade


def romania():
    """The Kingdom in December 1899, and the south of the Austrian Bukovina in 1900: its part of the people of Bukovina in 1930."""
    people = gotha("Romania")
    total = people.pop("Total")
    adds_up("Romania 1899", people.values(), total)
    by_region("Kingdom of Romania", people, "Romania 1899", 1899, "gotha1905")
    county = {(r["county"], r["place"]): int(r["people"]) for r in read("romania_1930.csv")}
    for c in {c for c, _ in county}:
        adds_up("Romania 1930, " + c, [n for (a, p), n in county.items() if a == c and p != "all"], county[c, "all"])
    b = {r["unit"]: int(r["people"]) for r in read("bukovina_1930.csv")}
    adds_up("Bukovina 1930", [b[c] for c in ("Cernăuți", "Storojineț", "Rădăuți", "Câmpulung", "Suceava")], b["Total"])
    villages = [r for r in table(HERE / "romania_villages.csv") if r["county"] in ("Câmpulung", "Suceava", "Rădăuți")]
    south = sum(float(r["people"]) for r in villages if r["region_id"][:3] == "ROU") / b["Total"]
    n = gotha("Austria, some of its lands")["Bukovina"]
    add("Austria 1900", 1900, n * south, {"ROU:Suceava": part(COVERED["Bukovina"]["ROU:Suceava"])}, BORDER, "gotha1904")
    khotyn = next(float(r["part"]) for r in table(HERE.parent / "places.csv") if (r["count"], r["region_id"]) == ("districts 1897", "UKR:Chernivtsi"))
    add("Austria 1900", 1900, n * (1 - south), {"UKR:Chernivtsi": round(1 - khotyn, 3)}, BORDER, "gotha1904")


def bulgaria():
    people = gotha("Bulgaria")
    north, south, total = people.pop("Bulgarie, subtotal", 0), people.pop("Roumélie orientale, subtotal", 0), people.pop("Total")
    adds_up("Bulgaria 1900", people.values(), total)
    by_region("Bulgaria 1900", people, "Bulgaria 1900", 1900, "gotha1904", "BGR SRB")
    people = {}
    for land, year, wrong in (("Bulgaria", 1881, -3896), ("Eastern Rumelia", 1880, -433)):
        rows = {r["district"]: int(r["people"]) for r in read("bulgaria_1881.csv") if r["land"] == land}
        printed = rows.pop("Total")
        adds_up(f"{land} {year}", rows.values(), printed, wrong)                      # the book's own mistakes
        people.update(rows)
    ours, *_ = divided("Bulgaria 1881", people)
    for region, n in sorted(ours.items()):                                            # no areas are printed, so a second way is missing
        if holds("Bulgaria 1880 and 1881", COVERED["Bulgaria 1881"], region, n):
            add("Bulgaria 1880 and 1881", 1881, n, {region: part(COVERED["Bulgaria 1881"][region])}, BORDER, "gopcevic1886")


def serbia(belgrade):
    """The census of 31 December 1900 by 81 districts (srez), and the count of 1854 by 18 districts."""
    rows = {r["srez"]: int(r["people"]) for r in read("serbia_1900.csv")}
    kingdom, city, land = (rows.pop(k) for k in KINGDOM)
    adds_up("Serbia 1900", rows.values(), land)
    adds_up("Serbia 1900", [land, city], kingdom)
    ours, plain = defaultdict(float), defaultdict(float)
    for r in table(HERE / "serbia_parts.csv"):
        ours[r["region_id"]] += rows[r["srez"]] * float(r["part"])
        plain[r["region_id"]] += rows[r["srez"]] * float(r["part_before"])
    if abs(sum(ours.values()) / land - 1) > .001:
        raise SystemExit("Serbia 1900: a district is missing")
    for sums in (ours, plain):
        sums["SRB:Grad Beograd"] += city
    inside = {**COVERED["Serbia"], "SRB:Grad Beograd": belgrade}
    for region, n in sorted(ours.items()):
        if holds("Serbia 1900", inside, region, n):
            add("Serbia 1900", 1900, n, {region: part(inside[region])}, BORDER if abs(plain[region] - n) > .1 * n else "people", "serbia1905")
    people = {r["district"]: int(r["people"]) for r in read("serbia_1854.csv")}
    total = people.pop("Total")
    adds_up("Serbia 1854", people.values(), total)
    city = people.pop("Belgrade (city)")
    ours, *_ = divided("Serbia 1854", people)
    ours["SRB:Grad Beograd"] += city
    inside = {**COVERED["Serbia 1854"], "SRB:Grad Beograd": belgrade}
    for region, n in sorted(ours.items()):
        if holds("Serbia 1854", inside, region, n):
            add("Serbia 1854", 1854, n, {region: part(inside[region])}, BORDER, "jaksic1855")


KINGDOM = "Kingdom", "Београд", "Total"                               # total, city of Belgrade, the 81 districts together


def poland():
    """Galicia in 1900 by 80 districts, and the Kingdom of Poland in 1897 by 77. Russia's other districts are in part 1."""
    people = {r["district"]: int(r["people"]) for r in read("galicia_1900.csv")}
    total = people.pop("Total")
    adds_up("Galicia 1900", people.values(), total, -450)                             # the book's own mistake
    russian = {r["region_id"]: float(r["part"]) for r in table(HERE.parent / "places.csv") if r["count"] == "districts 1897"}
    inside = {r: 1 - russian[r] if r == "UKR:Ternopil'" else p for r, p in COVERED["Galicia"].items()}
    silesia = {r["district"]: int(r["people"]) for r in read("silesia_1900.csv")}
    total = silesia.pop("Total")
    adds_up("Austrian Silesia 1900", silesia.values(), total)
    for land, rows, source, inside in (("Galicia", people, "meyers1904", inside), ("Austrian Silesia", silesia, "meyers1907", COVERED["Austrian Silesia"])):
        for region, (n, *ways) in by_map(land, rows).items():
            if region[:3] != "CZE" and holds(land + " 1900", inside, region, n):                # Czechia stands in HANZE 2
                add(land + " 1900", 1900, n, {region: part(inside[region])}, BORDER if shares.far_apart(ways, n) else "people", source)
    rows = read("poland_1897.csv")
    people = {f"{r['governorate']}: {r['unit']}": int(r["people"]) for r in rows if r["unit"] != "TOTAL"}
    for r in rows:
        if int(r["men"]) + int(r["women"]) != int(r["people"]):
            raise SystemExit("Poland 1897: " + r["unit"])
        if r["unit"] == "TOTAL":
            adds_up("Poland 1897", [n for u, n in people.items() if u.startswith(r["governorate"] + ":")], int(r["people"]))
    inside = {r: 1 - russian[r] if r == "POL:Podlachian" else p for r, p in COVERED["Kingdom of Poland"].items()}
    by_region("Kingdom of Poland", people, "Kingdom of Poland 1897", 1897, "russia1897", covered=inside)


def bosnia():
    """The census of 22 April 1895 by 52 districts, soldiers included."""
    rows, people, sums, land = read("bosnia_1895.csv"), {}, defaultdict(int), defaultdict(float)
    for r in rows:
        if int(r["soldiers"]) + int(r["civilians"]) != int(r["people"]):
            raise SystemExit("Bosnia 1895: " + r["district"])
        if r["district"] != "Total":
            people[r["district"]] = int(r["people"])
            for k in (r["kreis"], "Bosnia and Herzegovina"):
                sums[k] += int(r["people"])
                land[k] += float(r["km2"])
        else:
            adds_up("Bosnia 1895, " + r["kreis"], [sums[r["kreis"]]], int(r["people"]))
            if abs(land[r["kreis"]] - float(r["km2"])) > .03:
                raise SystemExit("Bosnia 1895, land of " + r["kreis"])
    civilians = sorted(int(r["civilians"]) for r in rows if r["district"] == "Total")
    if civilians != sorted(n for u, n in gotha("Bosnia and Herzegovina").items() if u not in ("Militaires", "Total")):
        raise SystemExit("Bosnia 1895: not the same six Kreise as in the Almanach de Gotha of 1904")
    by_region("Bosnia", people, "Bosnia 1895", 1895, "bosnia1896")


def ottoman():
    """What the Almanach de Gotha of 1904 gives for the provinces: estimates, no counts. Istanbul: only the European side, by its part of the
    people of the province in 1927. Montenegro is one number, whose year is not printed."""
    people = gotha("Ottoman Empire")
    for unit, regions in COVERED.items():
        if unit[:4] in ("Vil.", "Mut.") and unit not in ("Vil. de Constantinople", "Mut. Tchataldja"):
            inside = {r: part(p) for r, p in regions.items() if p >= .05 and r not in ("TUR:Balikesir", "TUR:Istanbul")}
            add("Ottoman provinces 1904", 1900, people[unit], inside, "an estimate of the time, year not printed", "gotha1904", unit)
    side = {r["unit"]: int(r["people"]) for r in table(HERE.parent / "printed" / "turkey_1927.csv") if r["province"] == "İstanbul"}
    europe = sum(side[u] for u in ("İstanbul (merkez)", "Bakırköy", "Beyoğlu")) / (side["TOTAL"] - side["Çatalca"])
    add("Ottoman provinces 1904", 1900, people["Vil. de Constantinople"] * europe + people["Mut. Tchataldja"], {"TUR:Istanbul": 1},
        "an estimate of the time, year not printed; the European side by its part in 1927", "gotha1904")
    inside = {r: part(p) for r, p in COVERED["Montenegro"].items() if p >= .05}
    add("Montenegro 1904", 1900, gotha("Montenegro")["Total"], inside, "an estimate of the time, year not printed", "gotha1904", "Montenegro")


def islands_and_alps():
    """Crete in 1900, the parts of two Greek regions that were Greek in 1907, and four Austrian provinces that are Italian today."""
    people = gotha("Crete")
    total = people.pop("Total")
    adds_up("Crete 1900", people.values(), total)
    add("Crete 1900", 1900, total, {"GRC:Kriti": 1}, "people", "gotha1904")
    greek = {r["department"]: int(r["people"]) for r in table(HERE.parent / "censuses" / "printed" / "greece_1907.csv")}
    for unit, region in (("Arta", "GRC:Ipeiros"), ("Cyclades", "GRC:Notio Aigaio")):
        add("Greece 1907, more", 1907, greek[unit], {region: part(COVERED["Greece"][region])}, "people", "britannica1911", unit)
    tyrol = {r["district"]: int(r["people"]) for r in read("tyrol_1900.csv")}
    adds_up("Tyrol 1900", [n for d, n in tyrol.items() if d != "Total"], tyrol["Total"], 30)                                  # the book's own mistake
    del tyrol["Total"]
    for region, (n, *_) in by_map("Tyrol", tyrol).items():
        if region in ("ITA:Bolzano", "ITA:Trento"):
            add("Austria 1900", 1900, n, {region: 1}, "people", "meyers1908")
    lands = gotha("Austria, some of its lands")
    for region, city, counted in (("ITA:Trieste", lands["Trieste and territory"], "people, the land outside the territory of the city divided as in 1857"),
                                  ("ITA:Gorizia", 0, "people, estimate: the land of Gorizia divided as in 1857")):
        gorizia, istria = littoral(region)
        add("Austria 1900", 1900, city + lands["Goritz and Gradisca"] * gorizia + lands["Istria"] * istria, {region: 1}, counted, "gotha1904")


def main(check):
    _, belgrade = hungary()
    romania()
    bulgaria()
    serbia(belgrade)
    poland()
    bosnia()
    ottoman()
    islands_and_alps()
    for name, rows in (("counts.csv", counts), ("places.csv", places)):
        text = io.StringIO()
        csv.writer(text, lineterminator="\n").writerows(rows)
        if not check:
            (HERE / name).write_text(text.getvalue(), encoding="utf-8")
        elif (HERE / name).read_text(encoding="utf-8") != text.getvalue():
            raise SystemExit("not up to date: " + name)
    print("left out, because the unit holds less than 5 % of the region:", "; ".join(f"{c}: {n:,} in {r}" for c, r, n in LOST if n))
    print(f"{len(counts) - 1} numbers in {len({p[3] for p in places[1:]})} regions, every table adds up to its printed total")


if __name__ == "__main__":
    main("--check" in sys.argv)
