"""People of every region of Russia, Ukraine, Belarus, the Baltic lands and Moldova around 1795.

    python research/atlas/russia_1795.py      shows the checks and the result. Needs only this repository

Zyablovsky (1807) gives the people of every governorate in the revision of 1795. Each of them is divided by its districts of 1858, in the borders of about 1803. A district that a
border of today cuts is divided by the middle of two ways, its land and HYDE's people of 1800 (part 5 of the output shows why). Then the districts of each large area of Bruk and Kabuzan get that area's people of 1795. People beyond
the edge of our map stay out.
Galicia and Bukovina: the old districts (Kreise) of 1837, divided by their smaller districts of 1857. Kaliningrad and Klaipeda: the districts of East Prussia of about 1816.
"""
import contextlib
import csv
import io
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

import data_gov as Z

COUNTS = Path(__file__).resolve().parents[1] / "timespan/counts"
OURS = ("RUS", "UKR", "BLR", "LTU", "LVA", "EST", "MDA")
URAL = ("Оренбургская губ.", "Земля Уральскаго К. В.")      # the land of the Ural Cossacks, nearly all of it beyond the edge of our map: research/timespan/counts leaves it out
PENINSULA = ("Симферопольскій", "Евпаторійскій", "Перекопскій", "Ялтинскій", "Ѳеодосійскій")      # the districts of Taurida in the Crimea
WHOLE = {"RUS:Crimea", "LTU:Klaipedos"}      # wholly covered, whatever the drawings say: Sevastopol has a shape of its own, and Memel's land and Russia touched each other
KALMYKS = 79323        # of 1858. For about 1800 Zyablovsky (1807, part 2, page 119) has only tents: up to 13,155. He does not say how many people lived in one, and we have no source for it, so we do not use them. 79,323 would be 6 in a tent.
                       # That his 62,000 people of Astrakhan leave the Kalmyks out is our reading: with 4 or more in a tent, they and the 7,500 of the other peoples would be nearly all of them
GROWTH = .008          # a year, between 1795 and 1800 and for the two lands that Russia took later: Bialystok (200,000 about 1808) and Bessarabia (1817)
# governorate of 1858 (first word) -> name of the old one in data_gov.py
GOV = dict(x.split(":") for x in """Архангельская:Archangelsk Астраханская:Astrachan Виленская:Wilno Витебская:Witebsk Владимірская:Wladimir Вологодская:Wologda Волынская:Wolhynien Воронежская:Woronesh Вятская:Wjaetka Гродненская:Grodno
Донскаго:Don Екатеринославская:Iekaterinoslaw Казанская:Kasan Калужская:Kaluga Кіевская:Kiew Ковенская:Wilno Костромская:Kostroma Курляндская:Kurland Курская:Kursk Лифляндская:Riga Минская:Minsk Могилевская:Mohilew Московская:Moskwa
Нижегородская:Nishnij Новгородская:Nowgorod Олонецкая:Olonez Оренбургская:Orenburg Орловская:Orel Пензенская:Pensa Пермская:Perm Подольская:Podolsk Полтавская:Poltawa Псковская:Pskow Рязанская:Riaesan С.:Petersburg Саратовская:Saratow
Симбирская:Simbirsk Смоленская:Smolensk Таврическая:Taurien Тамбовская:Tambow Тверская:Twer Тульская:Tula Харьковская:Slobodsk Херсонская:Nikolajew Черниговская:Tschernigow Черноморскаго:Taurien Эстляндская:Reval Ярославская:Iaroslaw Бессарабская:Bessarabia""".split())
# districts that changed their governorate between about 1803 and 1858
MOVED = {(g, d): old for g, old, ds in (
    ("Самарская", "Orenburg", "Бугульминскій Бугурусланскій Бузулукскій"), ("Самарская", "Simbirsk", "Самарскій Ставропольскій"), ("Самарская", "Saratow", "Николаевскій Новоузенскій"),
    ("Виленская", "Grodno", "Лидскій"), ("Виленская", "Minsk", "Вилейскій Дисненскій"), ("Минская", "Grodno", "Новогрудскій"), ("Харьковская", "Woronesh", "Старобѣльскій"),
    ("Гродненская", "Bialystok", "Бѣлостокскій Бѣльскій Соколкинскій"), ("Астраханская", "Saratow", "Царевскій")) for d in ds.split()}
# the large areas of Bruk and Kabuzan, made of governorates of 1858. They say that they use the borders of the end of the 19th century (page 10), but do not list the governorates.
# We chose the grouping that fits the book of 1858 best (part 1 of the output): Olonets stands with the Lakes and Penza with the Middle Volga only for that reason. The Lower Volga is 4 % off because the 133,795 nomads of the Inner Horde stand only
# in a footnote of the book of 1858 (they came there after 1795). New Russia is 5 % off. With the Black Sea Cossacks it would fit, but the Kuban belongs to the Northern Caucasus, which has a row of its own in their table
AREA = {"Centre, industrial": "Московская Владимірская Калужская Костромская Нижегородская Тверская Ярославская", "Centre, farming": "Воронежская Курская Орловская Рязанская Тамбовская Тульская",
        "North": "Архангельская Вологодская", "Lakes": "С. Новгородская Псковская Олонецкая", "Middle Volga": "Казанская Пензенская Симбирская", "Lower Volga": "Саратовская Самарская Астраханская",
        "North Urals": "Вятская Пермская", "South Urals": "Оренбургская", "Belarus, Lithuania and Smolensk": "Витебская Могилевская Минская Гродненская Виленская Ковенская Смоленская",
        "Ukraine left of the Dnieper": "Черниговская Полтавская Харьковская", "New Russia and the Don": "Екатеринославская Херсонская Таврическая Донскаго Бессарабская"}
AREA = {g: a for a, l in AREA.items() for g in l.split()}
# their Russians in 1858 (thousands) and the share of Russians in all people (Sovetskaya etnografiya 1982, no. 4, table 2): only for the check
BK1858 = {"Centre, industrial": (8204, 95.4), "Centre, farming": (8560, 86.8), "North": (1105, 90.1), "Lakes": (2683, 88.4), "Middle Volga": (2425, 62.8), "Lower Volga": (2463, 67.5), "North Urals": (3553, 85.1),
          "South Urals": (967, 47.5), "Belarus, Lithuania and Smolensk": (645, 9.9), "Ukraine left of the Dnieper": (301, 6.1), "New Russia and the Don": (1063, 21.6)}
KREIS = {"Lemberg": "Lemberg", "Lemberg, Stadt": "Lemberg", "Wadowice": "Wadowice", "Bochnia": "Bochnia", "Sandec": "Sandec", "Jasło": "Jaslo", "Tarnów": "Tarnow", "Rzeszów": "Rzeszow", "Sanok": "Sanok", "Sambor": "Sambor",
         "Przemyśl": "Przemysl", "Żołkiew": "Zolkiew", "Złoczów": "Zloczow", "Brzeżan": "Brzezan", "Stry": "Stry", "Stanislau": "Stanislawow", "Kołomea": "Kolomea", "Tarnopol": "Tarnopol", "Czortków": "Czortkow",
         "Bukovina": "Bukowina", "Krakau": "", "Krakau, Stadt": ""}     # Cracow was a free city in 1837


def read(name):
    return list(csv.DictReader(open(COUNTS / name, encoding="utf-8")))


def districts(hyde=.5):
    """People of every district of 1858 and 1897, and {(governorate, district): [(region or "", part of the district, part of the region)]}.
    hyde: the weight of HYDE's people when a border of today cuts a district, the rest goes by land. research/timespan/counts uses 1 for these two years."""
    sys.path.insert(0, str(COUNTS))
    import make
    out, real, plain = {}, make.share_out, make.read
    make.read = lambda name: [{**r, "part": hyde * float(r["part"]) + (1 - hyde) * float(r["part_land"])} if name == "districts_1897.csv" else r for r in plain(name)]
    make.share_out = lambda count, year, people, parts, source, counted: out.update({year: (dict(people), {d: list(l) for d, l in parts.items()})})
    with contextlib.redirect_stdout(io.StringIO()):
        parts, people, _ = make.russia_1897()
        make.russia_1858(parts, people)
    make.share_out, make.read = real, plain
    # in 1858 the south of Bessarabia belonged to Moldavia and is missing in the Russian book: its people of 1897, made smaller like the other districts of Bessarabia
    (new, where), (old, there), d = out[1858], out[1897], ("Бессарабская губерния", "Измаильский")
    rest = lambda p: sum(n for x, n in p.items() if x[0].startswith("Бессараб") and x != d)
    new["Бессарабская обл.", d[1]], where["Бессарабская обл.", d[1]] = old[d] * rest(new) / rest(old), there[d]
    new[URAL], where[URAL] = next(float(r["people"]) for r in read("printed/russia_1858.csv") if (r["governorate"], r["unit"]) == URAL), [("", 1., 0.)]
    return out


def old_name(d):
    g = d[0].split()[0]
    return MOVED.get((g, d[1]), GOV.get(g))


def governorates():
    """People of every old governorate in 1795."""
    return {**Z.ZYAB, "Bialystok": Z.ZYAB10["Bialystok"] * math.exp(-GROWTH * 13), "Bessarabia": Z.BESS * math.exp(-GROWTH * 22)}


def by_area(numbers, gov, names=None):
    """Divides the governorates by the people of 1858 and raises or lowers every large area to its people of 1795 (gov: {area: people}). Returns {district: people}, the factors, the general factor."""
    people, _ = districts()[1858]
    n58 = defaultdict(float)
    for d, n in people.items():
        n58[old_name(d)] += n
    v = {d: numbers[old_name(d)] * n / n58[old_name(d)] for d, n in people.items() if old_name(d) in numbers}
    if (k := next((d for d in v if d[1] == "Калмыки"), None)) and "Astrachan" in numbers:      # the nomads come on top of the printed number
        a = [d for d in v if old_name(d) == "Astrachan" and d != k]
        whole = sum(people[d] for d in a)
        v.update({d: numbers["Astrachan"] * people[d] / whole for d in a})
        v[k] = KALMYKS
    # Taurida and Orenburg by what the books say, because their steppe filled up after 1795
    for gov_, known, place in (("Taurien", Z.TAURIDA, lambda d: "peninsula" if d[1] in PENINSULA else "Cossacks" if d[0].startswith("Черномор") else ""), ("Orenburg", {"Ural": Z.URAL}, lambda d: "Ural" if d == URAL else "")):
        for where, p in {**known, "": 1 - sum(known.values())}.items():
            here = [d for d in v if old_name(d) == gov_ and place(d) == where]
            v.update({d: numbers[gov_] * p * people[d] / sum(people[x] for x in here) for d in here})
    have = defaultdict(float)
    for d, n in v.items():
        have[AREA.get(d[0].split()[0])] += n
    f = {a: gov[a] / have[a] for a in gov}
    f0 = sum(gov.values()) / sum(have[a] for a in gov)
    return {d: n * f.get(AREA.get(d[0].split()[0]), f0) for d, n in v.items()}, f, f0, have


def galicia():
    """Kreis of 1837 -> {region: part of its people}, and region -> part of it that the Kreise cover."""
    n = {(r["land"], r["kreis"], r["district"]): float(r["people"]) for r in read("before_1870/printed/austria_1857.csv")}
    part, cracow, whole = defaultdict(lambda: defaultdict(float)), defaultdict(float), defaultdict(float)
    for r in read("before_1870/divided.csv"):
        if r["land"] in ("Eastern Galicia", "Western Galicia", "Bukovina"):
            x = n[r["land"], r["kreis"], r["unit"]] * float(r["part"])
            whole[r["region_id"]] += x
            if KREIS[r["kreis"]]:
                part[KREIS[r["kreis"]]][r["region_id"]] += x
            else:
                cracow[r["region_id"]] += x
    assert set(part) == set(Z.GAL), set(part) ^ set(Z.GAL)
    cover = {r["region_id"]: float(r["of_region"]) for r in read("before_1870/covered.csv") if r["state"] == "Austria"}
    return {k: {r: x / sum(p.values()) for r, x in p.items()} for k, p in part.items()}, {r: cover[r] * (1 - cracow[r] / whole[r]) for r in whole}


def work_out(areas, viipuri):
    """areas: {area: people of 1795}. viipuri: {region: part of the people of the governorate of Viipuri}, which Finland keeps the rest of.
    Returns: region -> people of the whole region, what the old units cover of it, and for every old unit its people on the map and [(region, part of the region)]."""
    people, parts = districts()[1858]
    people97, parts97 = districts()[1897]
    v, f, f0, _ = by_area(governorates(), areas)
    lived, cover = defaultdict(lambda: defaultdict(float)), defaultdict(float)
    of_area, whole_area = defaultdict(lambda: defaultdict(float)), defaultdict(float)
    for d, n in v.items():
        a = AREA.get(d[0].split()[0]) if old_name(d) != "Bessarabia" else None      # we read it as missing in their numbers of 1678, 1719 and 1782, see part 6 of the output
        whole_area[a] += n
        for region, p, of in parts[d]:
            if region:
                lived[old_name(d)][region] += n * p
                cover[region] += of
                if a:
                    of_area[a][region] += n * p
    # the governorate of the Caucasus, by the people of 1897 in the land it had then: only its northern edge lies on our map
    c = {d: n for d, n in people97.items() if d[0] == "Ставропольская губерния" or d[1] in ("Кизлярский округ", "Пятигорский округ")}
    for d, n in c.items():
        for region, p, of in parts97[d]:
            if region:
                lived["Caucasus"][region] += Z.ZYAB["Caucasus"] * f0 * n / sum(c.values()) * p
                cover[region] += of
    for r, p in viipuri.items():
        lived["Wiburg"][r] += Z.ZYAB["Wiburg"] * f0 * p
    share, covers = galicia()
    for k, n in Z.GAL.items():
        for r, p in share[k].items():
            lived[k][r] += n * Z.G98 * p
    for r, p in covers.items():
        cover[r] += p
    # East Prussia: the districts of about 1816 at the size of the province in 1795, between its counts of 1784 and 1802 (the war of 1807 took the growth away)
    a, b = Z.EASTP_ALL[1784], Z.EASTP_ALL[1802]
    east = a * (b / a) ** ((1795 - 1784) / 18) / sum(Z.EASTP.values())
    km2 = {}
    for r in read("before_1870/divided.csv"):
        if r["land"] == "Prussia" and r["kreis"] in ("Königsberg", "Gumbinnen"):
            lived["East Prussia"][r["region_id"]] += Z.EASTP[r["unit"]] * east * float(r["part"])
    for r in read("before_1870/covered.csv"):
        if r["state"] == "Prussia" and r["region_id"] in lived["East Prussia"]:
            cover[r["region_id"]] += float(r["of_region"])
    cover = {r: 1. if x > .9 or r in viipuri or r in WHOLE else x for r, x in cover.items()}      # the drawings of 1897 miss a few per cent at the coasts and the edge of the map
    there = defaultdict(float)
    for u, l in lived.items():
        for r, n in l.items():
            there[r] += n
    whole = {r: n / cover[r] for r, n in there.items()}
    units = {u: (sum(l.values()), [(r, n / whole[r]) for r, n in l.items()]) for u, l in lived.items()}
    big = {a: ([(r, n / whole[r]) for r, n in l.items()], sum(l.values()) / whole_area[a]) for a, l in of_area.items()}
    return dict(whole=whole, cover=cover, units=units, big=big, factor=f, general=f0, east=east, galicia=share)


if __name__ == "__main__":
    import data_east as O
    A = {a: v[3][0] / v[3][1] * 1e5 for a, (v, _) in O.RU.items()}
    people, parts = districts()[1858]
    have = defaultdict(float)
    for d, n in people.items():
        have[AREA.get(d[0].split()[0])] += n
    print("1. The large areas in 1858: Bruk and Kabuzan against the book of 1858")
    for a, (r, s) in BK1858.items():
        print(f"   {a:35s}{r / s * 100:8.0f}{have[a] / 1000:8.0f}{r / s * 1e5 / have[a]:7.3f}")
    print("2. Which list of the governorates fits Bruk and Kabuzan's people of 1795 better?")
    hassel = {**Z.GOV, "Taurien": Z.GOV["Taurien"] + Z.GOV["BlackSea"], "Bessarabia": Z.BESS}
    for name, l in (("Hassel 1805", hassel), ("Zyablovsky 1810", {**Z.ZYAB10, "Bessarabia": Z.BESS}), ("Zyablovsky 1807", governorates())):
        _, f, f0, h = by_area(l, A)
        s = math.sqrt(sum(h[a] * math.log(x / f0) ** 2 for a, x in f.items()) / sum(h[a] for a in f))
        print(f"   {name}: general factor {f0:.3f}, spread of the areas {s:.1%},", {a: round(x, 2) for a, x in f.items()})
    w = work_out(A, {"RUS:Leningrad": .325, "RUS:Karelia": .104})      # build.py takes the parts of Viipuri from HYDE's cells; here only rounded
    print("3. Part of the people of 1795 inside our map:", {a: round(x, 3) for a, (_, x) in w["big"].items()}, "East Prussia", round(w["east"], 3))
    n58 = defaultdict(float)
    for d, n in people.items():
        for r, p, _ in parts[d]:
            n58[r] += n * p
    for r in sorted(w["whole"]):
        print(f"   {r:28s}{w['whole'][r]:10.0f}  covered {w['cover'][r]:.3f}" + (f"  1858 {n58[r]:9.0f}  times {n58[r] / w['whole'][r] / w['cover'][r]:.2f}" if n58.get(r) else ""))
    inside = {a: x for a, (_, x) in w["big"].items()}
    counted = sum(x for r, x in w["whole"].items() if r[:3] in OURS and w["cover"][r] >= .1)
    people97, parts97 = districts()[1897]
    in97 = lambda r: sum(n * p for d, n in people97.items() for x, p, _ in parts97[d] if x == r)
    left = in97("LTU:Marijampoles") * w["whole"]["LTU:Kauno"] / in97("LTU:Kauno")
    now = counted + 177146 * math.exp(-.08) + left
    print(f"4. All counted regions {counted:,.0f}. With Transcarpathia (Schwartner 1805) and Marijampole, which no list covers (people of 1897, grown like Kaunas: {left:,.0f}): {now:,.0f} in 1795, {now * math.exp(.04):,.0f} in 1800 at 0.8 % a year")
    B = {a: [None if x is None else x[0] / x[1] * 1e5 * inside[a] for x in v] for a, (v, _) in O.RU.items()}
    both = [a for a in B if B[a][0]]
    t = [sum(B[a][i] for a in both) for i in (0, 1)]
    y1719 = sum(B[a][1] for a in B)
    v, *_ = by_area(governorates(), A)
    bess = sum(n for d, n in v.items() if old_name(d) == "Bessarabia")
    y1795 = sum(B[a][3] for a in B) - bess      # Bessarabia is one of "the other lands" here, see part 6
    y1678 = y1719 * t[0] / t[1]      # the three areas that Bruk and Kabuzan leave out in 1678 grow like the others
    y1700 = y1678 * (y1719 / y1678) ** (22 / 41)
    print(f"   Bruk and Kabuzan's areas inside our map: 1678 {y1678:,.0f}, 1719 {y1719:,.0f}, so 1700 {y1700:,.0f}; with the other lands as in 1795: {y1700 * now / y1795:,.0f}")
    print("5. Districts that a border of today cuts: 1897 by region of today against the census of 1926 (64 regions, the median growth of every country taken out)")
    part = {(r["unit"], r["region_id"]): float(r["part"]) for r in read("places.csv") if r["count"] == "oblasts of the USSR 1926"}
    c26 = {r["unit"]: float(r["number"]) / part[r["unit"], r["unit"]] for r in read("counts.csv") if r["count"] == "oblasts of the USSR 1926"}
    for name, hyde in (("only HYDE's people of 1800", 1), ("only land", 0), ("the middle of both", .5)):
        p97, t97, n97 = *districts(hyde)[1897], defaultdict(float)
        for d, n in p97.items():
            for r, p, _ in t97[d]:
                n97[r] += n * p
        g = {r: math.log(n / n97[r]) for r, n in c26.items() if n97.get(r)}
        m = {c: statistics.median(x for r, x in g.items() if r[:3] == c) for c in {r[:3] for r in g}}
        e = {r: x - m[r[:3]] for r, x in g.items()}
        spread = lambda e: math.sqrt(sum(x * x for x in e) / len(e))
        print(f"   {name:28s} spread {spread(e.values()):.3f}, mean miss {sum(map(abs, e.values())) / len(e):.3f}, {len(e)} regions; without the tundra of Nenets {spread([x for r, x in e.items() if r != 'RUS:Nenets']):.3f}")
    b82, b95 = (O.RU["New Russia and the Don"][0][i] for i in (2, 3))
    b82, b95 = b82[0] / b82[1] * 1e5, b95[0] / b95[1] * 1e5
    print(f"6. Was Bessarabia in their numbers before 1795? They give all years in the borders of the end of the 19th century, but: New Russia and the Don: {b82:,.0f} in 1782, {b95:,.0f} in 1795. They name 180,000 settlers in between (table 4). "
          f"Without them it grew by {math.log((b95 - 180000) / b82) / 13:.1%} a year, and by {math.log((b95 - bess - 180000) / b82) / 13:.1%} if Bessarabia ({bess:,.0f}) is new in 1795")
