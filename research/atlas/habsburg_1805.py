"""People of every region of Slovenia, Croatia, northern Serbia, Transylvania and the Banat around 1805.

    python research/atlas/habsburg_1805.py      shows the checks and the result. Needs only this repository

Before, HYDE divided these lands, and most of them had no count at all: Carniola, southern Styria, Istria, Dalmatia, civil Croatia and the whole Military Frontier.
Now every old land has the people of a printed count (habsburg_printed.csv: Hassel 1823 and Thirring 1938, and hungary1805.txt: Schwartner 1811; Goehlert 1854 is only for the test). The numbers of 1816 and 1817 stand for 1805 unchanged, because Styria
shrank in between (open_map/README.md, "What stays weak"). Inside the land they are divided by its districts of 1857
(research/timespan/counts/before_1870). So we take it that the districts of one old land grew alike between about 1805 and 1857.
"""
import csv
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[1] / "research/timespan/counts/before_1870"
# Two borders between old lands moved between 1805 and 1857, so these districts of 1857 go back to their old land.
# Southern Styria: the Kreis of Marburg reached north to the river Lassnitz until 1849. F. Posch (Mitteilungen des Steiermärkischen Landesarchivs 18, 1968, pages 105 and 106) names the offices of every Kreis in 1849:
# Seggau, Ehrenhausen, Arnfels, Eibiswald, Schwanberg and Landsberg stand under Marburg, and Strass, Laubegg, Radkersburg, Brunnsee, Weinburg and Wildon under Graz
NORTH = "Leibnitz", "Arnfels", "Eibiswald", "Landsberg, Deutsch-"
# Strass and Laubegg lie left of the Mur, Seggau and Ehrenhausen right of it. So we take the river as the border, and the left bank of the district of Leibnitz stays with Graz: Gabersdorf, St. Nikolai ob Drassling,
# St. Veit am Vogau, Obervogau, Strass and Vogau, 6,231 of its 29,360 people in 1869 (Historisches Ortslexikon, Steiermark, part 1, Vienna Institute of Demography 2016, pages 142, 145, 163, 164, 168 and 169).
# The same book gives a check for 1800: 812,464 people in old Styria (page 4) and 512,300 in the Styria of today (page 2). That leaves 300,000 for its part in Slovenia. Our map has 5 % fewer there, about 285,000
LEFT_BANK = 6231 / 29360
# Muraköz, the land between Mura and Drava, belonged to the county of Zala in 1805 and to Croatia in 1857
MURA = "Čakathurn", "Prelog", "Strigovo"
EDGE = ("SRB:Grad Beograd", "ROU:Mehedinti", "ROU:Suceava")      # the old lands hold only a small part of these regions (11, 8 and below 1 % of their land), so they stay as they were
# The counties of 1785 in Transylvania, joined to four groups, and the districts of 1857 in each. The reform of 1784 cut the old counties in pieces (Thirring, pages 14 and 15), and the districts of 1857 cross
# the borders between its counties. In groups this matters little: they grew by 1.19 to 1.32 from 1805 to 1857.
GROUPS = {
    "Transylvania, south-west": ("Alsó-Fehér Gyulafehérvár Hunyad Szeben Nagyszeben Medgyes Szászváros", ("Erstes Wlachen",),
        "Abrudbánya;Algyógy;Blasendorf;Enyed, Gross-;Karlsburg;Tövis;Broos;Déva;Halmágy;Hatszeg;Illye, Maros-;Körösbánya;Puj;Solymos, Maros-;Vajda-Hunyad;Hermannstadt, Stadt;Hermannstadt, Umgebung;Frek;Orlath;Markt-Schelken;Mediasch;Mühlbach;Reussmarkt"),
    "Transylvania, east": ("Fogaras Segesvár Háromszék Brassó Udvarhely", ("Erstes Szekler", "Zweites Szekler", "Szekler Husaren"),
        "Fogaras;Sárkany;Agnethlen;Schenk, Gross-;Leschkirch;Reps;Schässburg;Barátos;Hoszufalu;Kronstadt;Marienburg;Sepsi-Sz. György;Törzburg;Vásárhely, Kézdi-;Barót;Csik-Szereda;Györgyó Sz. Miklós;Kereszt., Székely-;Kozmás;Udvarhely, Székely-"),
    "Transylvania, north": ("Küküllő Marosvásárhely Torda Beszterce Belső-Szolnok Kolozs Kolozsvár", ("Zweites Wlachen",),
        "Elisabethstadt;Dicsö-Sz. Marton;Makfalva;Vásárhely, Maros-;Radnoth;Madaras, Mezö-;Bistritz;Borgoprund;Görgeny Szt. Imre;Lechnitz;Naszód;Regen, Sächsisch-;Rodna, Alt-;Schogen, Gross-;Teckendorf;Zah;Mocs;"
        "Bánfy-Hunyad;Gyalú;Klausenburg;Thorda (Thorenburg);Bagyon;Dees;Retteg;Szamos-Ujvár;Bethlen;Semesnye;Lápos, Magyar-;Válaszut;Hidalmás"),
    "Transylvania, north-west": ("Közép-Szolnok", (), "Kápolnak-Monostor;Somkut, Nagy-;Szilágy-Cseh;Szilágy-Somlyó;Tasnád;Ziláh;Zovány")}
# regiments of the Croatian and Slavonian frontier (their name in 1815, in 1857) and the regions that they can touch. The book of 1857 names only the regiments and not their villages. So
# fit_croatia() shares them out.
REGIMENTS = {"Karlstadt frontier, Likka and Ottochacz": ("Likka", "Ottochacz"), "Karlstadt frontier, Ogulin and Szluin": ("Ogulin", "Szluin"), "Banal frontier": ("Erstes Banalreg.", "Zweites Banalreg."),
             "Warasdin frontier": ("Kreutz", "St. Georgen"), "Slavonian frontier, Gradiska and Brod": ("Gradiska", "Brod")}
IN_1857 = {"Karlstadt frontier, Likka and Ottochacz": ("Likaner", "Otočaner", "Carlopago", "Zengg"), "Karlstadt frontier, Ogulin and Szluin": ("Oguliner", "Sluiner"), "Banal frontier": ("First Banal", "Second Banal", "Kostainica", "Petrinia"),
           "Warasdin frontier": ("Kreuzer", "St. Georger", "Belovar", "Ivanić"), "Slavonian frontier, Gradiska and Brod": ("Gradiskaner", "Broder", "Brod")}
TOUCH = {"Karlstadt frontier, Likka and Ottochacz": ("HRV:Licko-Senjska", "HRV:Zadarska"), "Karlstadt frontier, Ogulin and Szluin": ("HRV:Karlovacka", "HRV:Sisacko-Moslavacka"), "Banal frontier": ("HRV:Sisacko-Moslavacka",),
         "Warasdin frontier": ("HRV:Bjelovarsko-bilogorska", "HRV:Koprivničko-Križevačka", "HRV:Zagrebacka", "HRV:Sisacko-Moslavacka"),
         "Slavonian frontier, Gradiska and Brod": ("HRV:Brodsko-Posavska", "HRV:Vukovarsko-Srijemska", "HRV:Sisacko-Moslavacka")}
AREA = {"Likka": "Károlyvárosi", "Ottochacz": "Károlyvárosi", "Ogulin": "Károlyvárosi", "Szluin": "Károlyvárosi", "Erstes Banalreg.": "Báni", "Zweites Banalreg.": "Báni", "Kreutz": "Varasdi", "St. Georgen": "Varasdi",
        "Gradiska": "Szlavón", "Brod": "Szlavón", "Peterwardein": "Szlavón", "Deutsch Banat": "Bánáti", "Wlachisch Banat": "Bánáti", "Tschaikisten-Bataillon": "Csajkások",
        "Erstes Wlachen": "Erdélyi", "Zweites Wlachen": "Erdélyi", "Erstes Szekler": "Erdélyi", "Zweites Szekler": "Erdélyi", "Szekler Husaren": "Erdélyi"}


def rows(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def printed():
    return {(r["unit"], int(r["year"])): float(r["people"]) for r in rows(HERE / "habsburg_printed.csv") if r["people"]}


def districts():
    "{(land, Kreis, district): {region: people of 1857}}"
    n = {(r["land"], r["kreis"], r["district"]): float(r["people"]) for r in rows(OLD / "printed/austria_1857.csv")}
    out = defaultdict(dict)
    for r in rows(OLD / "divided.csv"):
        if r["land"] != "Prussia":
            k = r["land"], r["kreis"], r["unit"]
            out[k][r["region_id"]] = n[k] * float(r["part"])
    return out


def of_1857(D, *want):
    "the people of 1857 by region in all districts that fit: (land, Kreis or None, districts or None)"
    out = defaultdict(float)
    for (land, kreis, unit), p in D.items():
        if any(land == a and (b is None or kreis.split(",")[0] == b) and (c is None or unit in c) for a, b, c in want):
            for r, x in p.items():
                out[r] += x
    return out


def croatia():
    "the people of 1857 by region after the statistics office. Its 18 counties of 2001 cross our 18 regions: part of a region x its people, added up over the regions, gives the people of a county"
    n = {r["unit"]: float(r["number"]) for r in rows(OLD / "counts.csv") if r["count"] == "Croatia 1857"}
    units, w = list(n), defaultdict(float)
    for r in rows(OLD / "places.csv"):
        if r["count"] == "Croatia 1857":
            w[r["unit"], r["region_id"]] = float(r["part"])
    regions = sorted({r for _, r in w})
    return dict(zip(regions, np.linalg.solve([[w[u, r] for r in regions] for u in units], [n[u] for u in units])))


def fit_croatia(lands):
    """Adds the frontier to the old lands, and fits the table of old lands by regions inside Croatia to two sums as well as they agree: the people of 1857 of every old land (the Austrian book) and of every region (the statistics office).
    The office moved the villages to the borders of today, so its sums are better than our division of the districts. The old lands are met exactly, the regions to within 7.3 %, because a regiment goes only to the
    regions in TOUCH. Returns {old land: {region: people of 1857}}, and how far our division was off in each region."""
    n = {r["district"]: float(r["people"]) for r in rows(OLD / "printed/austria_1857.csv") if r["land"] == "Croatian-Slavonian Military Frontier"}
    m = {(k, r): x for k, p in lands.items() for r, x in p.items() if r[:3] == "HRV" and x > .02 * sum(p.values())}      # no slivers: the fitting would blow them up
    row = defaultdict(float)
    for (k, _), x in m.items():
        row[k] += x
    row.update({k: sum(n[x] for x in names) for k, names in IN_1857.items()})
    m.update({(k, r): row[k] / len(TOUCH[k]) for k in TOUCH for r in TOUCH[k]})
    col = croatia()
    f = sum(row.values()) / sum(col.values())
    first = defaultdict(float)
    for (_, r), x in m.items():
        first[r] += x
    for _ in range(1000):
        for side, goal in ((1, {r: x * f for r, x in col.items()}), (0, row)):
            t = defaultdict(float)
            for k, x in m.items():
                t[k[side]] += x
            m = {k: x * goal[k[side]] / t[k[side]] for k, x in m.items()}
    out = {k: {r: x for r, x in p.items() if r[:3] != "HRV"} for k, p in lands.items()}
    for (k, r), x in m.items():
        out.setdefault(k, {})[r] = x
    return out, f, {r: first[r] / (col[r] * f) for r in col}


def between(a, b, y=1805):
    "steady growth between two counts (year, people)"
    return math.exp(math.log(a[1]) + (math.log(b[1]) - math.log(a[1])) * (y - a[0]) / (b[0] - a[0]))


def frontier(P, regiments):
    "the people of regiments in 1805: the number of their frontier in 1802, grown like the whole frontier between its counts of 1803 and 1807, and divided by the regiments of 1815"
    out, whole = 0, between((1803, P["Die Militärgränze", 1803]), (1807, P["Die Militärgränze", 1807])) / P["Mindössze", 1802]
    for g in regiments:
        a = AREA[g]
        number = next(v for (u, y), v in P.items() if y == 1802 and u.startswith(a))
        out += whole * number * P[g, 1815] / sum(P[x, 1815] for x, b in AREA.items() if b == a)
    return out


def old_lands(counties):
    """[(old land, its people, {region: people of 1857})]. counties: the counties of Hungary in 1805 after Schwartner."""
    P, D = printed(), districts()
    styria = between((1801, P["Steiermark", 1801]), (1810, P["Steiermark", 1810]))
    share = (P["Marburg", 1816] + P["Cilly", 1816]) / sum(P[k, 1816] for k in ("Grätz", "Marburg", "Cilly", "Bruck", "Judenburg"))
    # Carniola as it was counted in 1817. The count of 1786 is no second end for a line: the county of Pazin in Istria was run as a part of Carniola (D. Juričić-Čargo, Vjesnik istarskog arhiva 2-3, 1993, page 213). So we
    # take it that its people were counted there in 1786, and in 1816 they are in the coast
    krain = sum(P[k, 1817] for k in ("Laibach", "Neustädtl", "Adelsberg"))
    coast = P["Trieste", 1816] + P["Görz", 1816] + P["Fiume", 1816] - P["Triester Stadtgebiet", 1816]
    ragusa = P["Dalmatien", 1817] - sum(P[k, 1817] for k in ("Zara", "Spalatro", "Makarska", "Cattaro"))
    cs, sb, mf, gw = "Croatia-Slavonia", "Serbia and Temeser Banat", "Serbian-Banat Military Frontier", "Hungary, Grosswardein"
    syrmia = "Vukovar", "Illok", "Ruma"
    south = of_1857(D, ("Styria", "Marburg", None), ("Styria", "Gratz", NORTH))
    south["AUT:Steiermark"] -= LEFT_BANK * D["Styria", "Gratz", "Leibnitz"]["AUT:Steiermark"]
    essek = [u for (a, b, u) in D if a == cs and b == "Essek" and u not in syrmia]
    bacs = [u for (a, b, u) in D if a == sb and b.split(",")[0] in ("Zombor", "Neusatz") and u not in syrmia]
    croatian = [u for (a, b, u) in D if a == cs and b in ("Agram", "Warasdin") and u not in MURA]
    assert all(any(k[2] == s for k in D) for s in syrmia + MURA + NORTH)
    out = [("Styria, south", styria * share, south), ("Carniola", krain, of_1857(D, ("Carniola", None, None))),
           ("Görz, Istria and Fiume", coast, of_1857(D, ("Littoral", "Görz", None), ("Littoral", "Istria", None), (cs, "Fiume", None))),
           ("Croatia", P["Das Kroatische Provinzial", 1805] + P["Karlstadt", 1816], of_1857(D, (cs, "Agram", croatian), (cs, "Warasdin", croatian))),
           ("Posega and Veröcz", P["Posega", 1805] + P["Veröcz", 1805], of_1857(D, (cs, "Požega", None), (cs, "Essek", essek))), ("Syrmia", P["Syrmien", 1805], of_1857(D, (cs, "Essek", syrmia), (sb, "Neusatz", syrmia))),
           ("Dalmatia, Zara", P["Zara", 1817], of_1857(D, ("Dalmatia", "Zara", None))), ("Dalmatia, Spalato", P["Spalatro", 1817] + P["Makarska", 1817], of_1857(D, ("Dalmatia", "Spalato", None))),
           ("Dalmatia, Ragusa", ragusa, of_1857(D, ("Dalmatia", "Ragusa", None))), ("Dalmatia, Cattaro", P["Cattaro", 1817], of_1857(D, ("Dalmatia", "Cattaro", None))),
           ("Bács", counties["Bacs"], of_1857(D, (sb, "Zombor", None), (sb, "Neusatz", bacs))), ("Torontal", counties["Torontal"], of_1857(D, (sb, "Gross-Becskerek", None))),
           ("Temes", counties["Temesvar"], of_1857(D, (sb, "Temesvár", None))), ("Krassó", counties["Krasso"], of_1857(D, (sb, "Lugos", None))),
           ("Arad", counties["Arad"], of_1857(D, (gw, "Arad", None))), 
           # the Kreise of 1857 cross the borders of these counties, so they stay together
           ("Bihar, Szabolcs and the Hajdú towns", counties["Bihar"] + counties["Szabolcs"] + counties["Haiduken"], of_1857(D, *((gw, k, None) for k in ("Nord-Bihar", "Süd-Bihar", "Grosswardein", "Szabolcs")))),
           ("Bereg and Ugocsa", counties["Beregh"] + counties["Ugocsa"], of_1857(D, ("Hungary, Kaschau", "Beregh-Ugocsa", None))),
           ("Szatmár", counties["Szathmar"], of_1857(D, (gw, "Szathmár", None))), ("Máramaros", counties["Marmaros"], of_1857(D, ("Hungary, Kaschau", "Marmaros", None))),
           ("Vas", counties["Eisenburg"], of_1857(D, ("Hungary, Oedenburg", "Eisenburg", None))), ("Zala", counties["Szala"], of_1857(D, ("Hungary, Oedenburg", "Zala", None), (cs, "Warasdin", MURA))),
           ("Baranya", counties["Baranya"], of_1857(D, ("Hungary, Oedenburg", "Baranya", None))),
           ("Peterwardein regiment", frontier(P, ("Peterwardein",)), of_1857(D, (mf, None, ("Peterwardeiner", "Karlowitz", "Peterwardein", "Semlin")))),
           ("Banat frontier", frontier(P, ("Deutsch Banat", "Wlachisch Banat")), of_1857(D, (mf, None, ("Deutsch-Banater", "Romanen-Banater", "Illirisch-Banater", "Pancsova", "Weisskirchen")))),
           ("Battalion of Titel", frontier(P, ("Tschaikisten-Bataillon",)), of_1857(D, (mf, None, ("Titeler Bataillon",))))]
    fitted = fit_croatia({name: p for name, _, p in out})[0]
    out = [(name, n, fitted[name]) for name, n, _ in out] + [(name, frontier(P, regs), fitted[name]) for name, regs in REGIMENTS.items()]
    moved = P["Erdély", 1785]
    for name, (cs_, regs, ds) in GROUPS.items():
        ds = ds.split(";")
        assert all(("Transylvania", d) in {(k[0], k[2]) for k in D} for d in ds), name
        out.append((name, sum(P[c, 1785] for c in cs_.split()) * TRANSYLVANIA / moved + frontier(P, regs), of_1857(D, ("Transylvania", None, ds))))
    assert sum(len(g[2].split(";")) for g in GROUPS.values()) == len([k for k in D if k[0] == "Transylvania"])
    return out


# The census of 1785 and 1786 (Thirring, pages 122 and 125), grown to 1805 by 0.6 % a year, as before. It left out the frontier, whose people of 1802 we add. Thirring says on page 16 that only about 60,000 people were left
# out. So up to 72,000 people, 4 % of Transylvania, may stand here twice
TRANSYLVANIA = 1440986 * math.exp(.006 * 18)


def work_out(counties):
    "region -> people around 1805, and the old lands"
    lands, out = old_lands(counties), defaultdict(float)
    for _, n, p in lands:
        t = sum(p.values())
        for r, x in p.items():
            out[r] += n * x / t
    return dict(out), lands


def units(counties):
    """for atlas.py: {country: {region: (people around 1805, [(region, part of it that the old lands hold)])}}
    Cetinje is the coast of Cattaro and a quarter of it the land of Montenegro, which nobody counted (research/timespan/counts/eastern_1900)."""
    part = {r["region_id"]: 1 - float(r["part"]) for r in rows(OLD.parent / "eastern_1900/places.csv") if r["count"] == "Montenegro 1904" and r["region_id"] == "MNE:Cetinje"}
    out = {"Romania": {}, "Balkans": {}}
    for r, n in sorted(work_out(counties)[0].items()):
        if r[:3] in ("ROU", "SVN", "HRV", "SRB", "MNE") and r not in EDGE:
            out["Romania" if r[:3] == "ROU" else "Balkans"][r] = n, [(r, part.get(r, 1.))]
    return out


def slovenia(lands):
    """Slovenia in 1754 and 1786 after Goehlert, without the coast at Koper and Piran, which was Venetian and not counted. A check from outside: these counts do not go into our numbers for Slovenia (for Austria the map uses those of Styria). It is a rough one. We take it that southern
    Styria had the same part of Styria as in 1816, the city of Triest the same part of Görz with Triest as in 1816, and Görz with Triest the same part beside Carniola in 1754 as in 1786. Each land is divided by its districts of
    1857, as in the map. Prekmurje was Hungarian and not counted either, it stays as around 1805. Carniola probably still held the county of Pazin, so its part here is a little too high."""
    P, part, old = printed(), {}, 0.
    for name, n, p in lands:
        part[name] = p.get("SVN:all", 0) / sum(p.values())
        old += n * part[name] if name in ("Vas", "Zala") else 0
    goerz_1857 = of_1857(districts(), ("Littoral", "Görz", None))
    inland = goerz_1857["SVN:all"] / sum(goerz_1857.values()) * P["Görz", 1816] / (P["Görz", 1816] + P["Triester Stadtgebiet", 1816])
    south = (P["Marburg", 1816] + P["Cilly", 1816]) / sum(P[k, 1816] for k in ("Grätz", "Marburg", "Cilly", "Bruck", "Judenburg"))
    krain, goerz = P["Krain", 1786], P["Görz, Gradisca und Triest", 1786]
    both = P["Krayn mit Görz und Gradisca", 1754]
    f = lambda styria, k, g: styria * south * part["Styria, south"] + k * part["Carniola"] + g * inland + old
    return {1754: f(P["Steiermarkt", 1754], both * krain / (krain + goerz), both * goerz / (krain + goerz)), 1786: f(P["Steiermark", 1786], krain, goerz)}


def without_coast(lands):
    "the part of the people of Slovenia around 1805 who did not live on the Venetian coast: the map times this part has the ground of slovenia()"
    n, p = next((n, p) for name, n, p in lands if name == "Görz, Istria and Fiume")
    coast = of_1857(districts(), ("Littoral", "Istria", ("Capo d'Istria", "Pirano")))["SVN:all"] * n / sum(p.values())
    return 1 - coast / sum(n * p.get("SVN:all", 0) / sum(p.values()) for _, n, p in lands)


def counties_1805():
    "as in central.py: everybody but the nobles, and the noble men with as many women"
    out = {}
    for line in open(HERE / "hungary1805.txt", encoding="utf-8").read().strip().split("\n"):
        u, a, b = (x.strip() for x in line.split(" | "))
        out[u] = eval(a) + 2 * float(b)
    return out


if __name__ == "__main__":
    for r, lands in [work_out(counties_1805())]:
        now = {x["region_id"]: x for x in rows(HERE.parents[1] / "open_map/estimates.csv") if x["year"] == "1800"}
        print("1. Old lands: people around 1805, of 1857, growth")
        for name, n, p in lands:
            print(f"{name:42}{n:12,.0f}{sum(p.values()):12,.0f}{sum(p.values()) / n:6.2f}")
        print("2. Regions: around 1805, the map of 1800 as it stands, HYDE")
        for b in sorted(r):
            if b[:3] in ("SVN", "HRV", "SRB", "ROU", "MNE"):
                print(f"{b:32}{r[b]:12,.0f}{float(now[b]['people']):12,.0f}{float(now[b]['hyde_people']):12,.0f}")
        for c in ("SVN", "HRV", "SRB", "ROU"):
            print(c, f"{sum(v for b, v in r.items() if b[:3] == c):,.0f}")
        print("3. Slovenia without its Venetian coast in counts that the map does not know:", {y: round(n) for y, n in slovenia(lands).items()}, "the map has there",
              f"{without_coast(lands):.3f} of what `python -m hidden_census people SVN:all 1754` shows")
