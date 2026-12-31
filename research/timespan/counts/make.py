"""The counts after 1800, added up to the regions of our map.

  python research/timespan/counts/make.py           works out counts.csv, places.csv and tables.csv from printed/
  python research/timespan/counts/make.py --check   says only whether the saved files are up to date

Needs nothing but Python. The parts of the old districts come from place_districts.py and place_plase.py.
Nothing here changes the map: that is step 3 of docs/plan-timespan.md.
"""
import csv
import io
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[2]
COUNTRY = {"RUS": "Russia, Ukraine, Belarus, Baltic", "TUR": "Balkans", "FRO": "Denmark", "POL": "Poland"}
COUNTRY |= dict.fromkeys(("UKR", "BLR", "MDA", "LTU", "LVA", "EST"), COUNTRY["RUS"])
LEAST = .1          # a region of which less than this part was counted gets no number
# oblasts that the edge of our map cuts: their part has to come from a grid of people (GHS-POP), not from here
CUT = {"Коми АССР", "Калмыцкая АССР", "Краснодарский край", "Ставропольский край", "Свердловская область", "Челябинская область"}
OBLAST = {
    "Архангельская": "Arkhangel'sk", "Вологодская": "Vologda", "Ленинградская": "Leningrad", "Мурманская": "Murmansk", "Новгородская": "Novgorod",
    "Псковская": "Pskov", "Карельская": "Karelia", "Брянская": "Bryansk", "Владимирская": "Vladimir", "Ивановская": "Ivanovo", "Калининская": "Tver'",
    "Калужская": "Kaluga", "Костромская": "Kostroma", "Московская": "Moskovskaya", "Орловская": "Orel", "Рязанская": "Ryazan'", "Смоленская": "Smolensk",
    "Тульская": "Tula", "Ярославская": "Yaroslavl'", "Горьковская": "Nizhegorod", "Кировская": "Kirov", "Марийская": "Mariy-El", "Мордовская": "Mordovia",
    "Чувашская": "Chuvash", "Белгородская": "Belgorod", "Воронежская": "Voronezh", "Курская": "Kursk", "Липецкая": "Lipetsk", "Тамбовская": "Tambov",
    "Астраханская": "Astrakhan'", "Волгоградская": "Volgograd", "Куйбышевская": "Samara", "Пензенская": "Penza", "Саратовская": "Saratov",
    "Ульяновская": "Ul'yanovsk", "Башкирская": "Bashkortostan", "Татарская": "Tatarstan", "Ростовская": "Rostov", "Оренбургская": "Orenburg",
    "Пермская": "Perm'", "Удмуртская": "Udmurt", "Калининградская": "Kaliningrad", "Крымская": "Crimea"}
OBLAST = {k: "RUS:" + v for k, v in OBLAST.items()} | {k: "UKR:" + v for k, v in {
    "Ворошиловградская": "Luhans'k", "Днепропетровская": "Dnipropetrovs'k", "Донецкая": "Donets'k", "Запорожская": "Zaporizhzhya",
    "Кировоградская": "Kirovohrad", "Полтавская": "Poltava", "Сумская": "Sumy", "Харьковская": "Kharkiv", "Винницкая": "Vinnytsya", "Волынская": "Volyn",
    "Житомирская": "Zhytomyr", "Закарпатская": "Transcarpathia", "Ивано-Франковская": "Ivano-Frankivs'k", "Киевская": "Kiev", "Львовская": "L'viv",
    "Ровенская": "Rivne", "Тернопольская": "Ternopil'", "Хмельницкая": "Khmel'nyts'kyy", "Черкасская": "Cherkasy", "Черниговская": "Chernihiv",
    "Черновицкая": "Chernivtsi", "Николаевская": "Mykolayiv", "Одесская": "Odessa", "Херсонская": "Kherson"}.items()} | {k: "BLR:" + v for k, v in {
    "Брестская": "Brest", "Витебская": "Vitebsk", "Гомельская": "Gomel", "Гродненская": "Grodno", "Минская": "Minsk", "Могилевская": "Mogilev"}.items()}
CITY = {"г. Ленинград": "RUS:Leningrad", "г. Москва": "RUS:Moskovskaya", "г. Киев": "UKR:Kiev", "г. Минск": "BLR:Minsk"}
REPUBLIC = {"Литовская ССР": "LTU", "Латвийская ССР": "LVA", "Эстонская ССР": "EST", "Молдавская ССР": "MDA"}

counts, places, tables = [], [], []


def read(name):
    return list(csv.DictReader(open(HERE / name, encoding="utf-8")))


def add(country, count, year, unit, number, regions, counted, kind, source, cut=""):
    """regions: {region: which part of its people lived in the unit}. cut: part of the number that rests on cut districts."""
    counts.append([country, count, year, unit, round(number), counted, kind, source, cut])
    for r, part in regions.items():
        row = [country, count, unit, r, round(part, 3)]
        if row not in places:
            places.append(row)


# where the units do not add up to the printed total: by how much, and why
KNOWN = {
    ("Russia 1897", "Таврическая губерния"): (-101153, "the towns of Sevastopol and Kerch, printed apart: we add them to Crimea"),
    ("Russia 1897", "Ставропольская губерния"): (-47780, "the nomads, printed apart: left out"),
    ("Russia 1858", "Архангельская губ."): (-100, "not explained"),
    ("Russia 1858", "Тобольская губернія"): (-36865, "Siberian Cossacks, only in the total")}


def check(table, year, unit, printed, ours, note=""):
    off = round(ours - printed)
    if off:
        known, note = KNOWN.get((table, unit), (None, ""))
        if off != known:
            raise SystemExit(f"{table} {year}, {unit}: our sum misses the printed total by {off}, expected {known or 0}")
    tables.append([table, year, unit, round(printed), round(ours), off, note])


def share_out(count, year, people, parts, source, counted):
    """people: {district: people}. parts: {district: [(region, part of the district, part of the region)]}."""
    number, whole, cover, outside = defaultdict(float), defaultdict(float), defaultdict(float), 0
    for d, n in people.items():
        for region, part, of_region in parts[d]:
            if not region:
                outside += n * part
                continue
            number[region] += n * part
            whole[region] += n * part * (part >= .95)
            cover[region] += of_region
    left = 0
    for r in sorted(number):
        part = 1 if r == "RUS:Crimea" else min(1, cover[r])     # Sevastopol and Kerch have shapes of their own, and we have their people
        if part < LEAST or r[:3] not in COUNTRY:
            left += number[r]
            continue
        add(COUNTRY[r[:3]], count, year, r, number[r], {r: 1 if part > .97 else part}, counted, "count", source, round(1 - whole[r] / number[r], 2))
    print(f"{count}: {sum(people.values()):,.0f} people, outside our map {outside:,.0f}, in regions of which less than {LEAST:.0%} was counted {left:,.0f}")


def moldova(parts):
    """The regions of Moldova are small, and the drawing of 1897 is rough. The counties of 1930 are nearly the districts of
    1897, and we know where their villages lie: so we divide the old districts as the people of 1930 were divided."""
    county = {"Bălţi": "Бельцский", "Cahul": "Измаильский", "Ismail": "Измаильский", "Cetatea-Albă": "Аккерманский", "Hotin": "Хотинский",
              "Lăpuşna": "Кишиневский", "Orhei": "Оргеевский", "Soroca": "Сорокский", "Tighina": "Бендерский"}
    people = {(r["county"], r["unit"]): int(r["people"]) for r in read("printed/bessarabia_1930.csv")}
    lived, there, here = defaultdict(float), defaultdict(float), defaultdict(float)
    for r in read("plase_1930.csv"):
        n, d = people[r["county"], r["unit"]] * float(r["part"]), county[r["county"]]
        lived[d, r["region_id"]] += n
        there[d] += n
        here[r["region_id"]] += n
    g = "Бессарабская губерния"
    cover = defaultdict(float)                                  # which part of each region lay in Bessarabia
    for (a, _), l in parts.items():
        for region, _, q in l if a == g else ():
            cover[region] += q
    for d in there:
        parts[g, d] = [(r, n / there[d], cover[r] * n / here[r]) for (e, r), n in lived.items() if e == d]
    return cover


def russia_1897():
    parts, people = defaultdict(list), {}
    for r in read("districts_1897.csv"):
        parts[r["governorate"], r["unit"]].append((r["region_id"], float(r["part"]), float(r["of_region"])))
    cover = moldova(parts)
    total = {}
    for r in read("printed/russia_1897.csv"):
        if r["unit"] == "TOTAL":
            total[r["governorate"]] = int(r["people"])
        else:
            people[r["governorate"], r["unit"]] = int(r["people"])
    for g, n in total.items():
        check("Russia 1897", 1897, g, n, sum(v for (a, _), v in people.items() if a == g))
    share = dict(people)
    town = ("Таврическая губерния", "Sevastopol and Kerch")
    share[town] = total[town[0]] - sum(v for (a, _), v in people.items() if a == town[0])
    parts[town] = [("RUS:Crimea", 1, 0)]
    text = "people, districts added up to the region of today"
    share_out("districts 1897", 1897, share, parts, "russia1897", text)
    return parts, people, cover


def russia_1858(parts, people97):
    link = {(r["governorate"], r["unit"]): [tuple(x.split(":")) for x in r["districts_1897"].split("|") if x] for r in read("districts_1858.csv")}
    people, total, mine, printed = {}, {}, defaultdict(float), defaultdict(float)
    for r in read("printed/russia_1858.csv"):
        g, u, n, both = r["governorate"], r["unit"], int(r["people"]), int(r["men"]) + int(r["women"])
        if u == "TOTAL":
            total[g] = n
        elif (g, u) in link:
            printed[g] += n
            # misprints: where the row and the column of people miss by the same number, men and women are right
            people[g, u] = both if (g, u) in RIGHT_1858 else n
            if n - both != RIGHT_1858.get((g, u), WRONG_1858.get((g, u), 0)):
                raise SystemExit(f"Russia 1858, {u}: men and women do not give the people, and this is not a known misprint")
            mine[g] += people[g, u]
    for g, n in total.items():
        check("Russia 1858", 1858, g, n, mine[g], ("" if mine[g] == printed[g] else f"a misprint in one district put right, as printed {round(printed[g] - n):+d}"))
    people["Астраханская губ.", "Калмыки"], link["Астраханская губ.", "Калмыки"] = 79323, [("Астраханская губерния", "Калмыцкая степь")]
    new, lost, seen = {}, 0, set()
    for d, old in link.items():
        if not old:
            if d[1] not in UNPLACED_1858:
                raise SystemExit(f"{d} has no district of 1897 in districts_1858.csv")
            lost += people.pop(d)
            continue
        weight, part = sum(people97[o] for o in old), defaultdict(float)
        for o in old:
            for region, p, _ in parts[o]:
                part[region] += p * people97[o] / weight
        # each district of 1897 covers its piece of a region only once
        of = defaultdict(float)
        for o in set(old) - seen:
            for region, _, q in parts[o]:
                of[region] += q
        seen |= set(old)
        new[d] = [(region, p, of[region]) for region, p in part.items()]
    print(f"1858: left out, no safe place on the map: {lost:,.0f} people")
    share_out("districts 1858", 1858, people, new, "russia1863", "people, districts added up to the region of today")


# misprints, printed people minus men and women. In the first six the total shows that men and women are right, in the others that the people are
RIGHT_1858 = {
    ("Астраханская губ.", "Красноярскій"): -10,
    ("Владимірская губ.", "Юрьевскій"): -1000,
    ("Казанская губернія", "Цывильскій"): -10,
    ("Кіевская губернія", "Каневскій"): 10,
    ("Орловская губернія", "Брянскій"): 1000,
    ("Харьковская губ.", "Старобѣльскій"): -180}
WRONG_1858 = {
    ("Бессарабская обл.", "Сорокскій"): 600,
    ("Вологодская губ.", "Грязовецкій"): -9000,
    ("Вятская губернія", "Сарапульскій"): -30,
    ("Курская губернія", "Фатежскій"): -63,
    ("Минская губернія", "Борисовскій"): -1000,
    ("Пензенская губернія", "Мокшанскій"): 7,
    ("Смоленская губернія", "Бѣльскій"): -100,
    ("Харьковская губ.", "Изюмскій"): -1000}
UNPLACED_1858 = {"Земля Уральскаго К. В.", "Ставропольскій", "Кизлярскій", "Пятигорскій"}     # their land cannot be placed


def soviet():
    rows = read("printed/ussr_1975.csv")
    country = COUNTRY["RUS"]
    # The book gives 1926 and 1939 inside the borders of those years. Which part of a region lay in them, by the districts of 1897:
    inside, poland, romania = defaultdict(float), defaultdict(float), defaultdict(float)
    for r in read("districts_1897.csv"):
        region, q = r["region_id"], float(r["of_region"])
        inside[region] += q                                                     # the rest was Finland
        if r["governorate"] in ("Виленская губерния", "Гродненская губерния") or r["unit"] in ("Новогрудский", "Пинский"):
            poland[region] += q                                                 # Poland from 1921 to 1939
        if r["governorate"] == "Бессарабская губерния":
            romania[region] += q                                                # Romania from 1918 to 1940
    # Pechory was Estonian and Pytalovo Latvian until 1944: 64,712 people in 1934 (all of Petseri county) and 35,524 (en.wikipedia.org, Petseri
    # County and Abrene District), beside 1,551,000 in the Pskov oblast of 1939
    then = {r: inside[r] for r in ("RUS:Leningrad", "RUS:Karelia")} | {"RUS:Pskov": 1 - (64712 + 35524) / (1551000 + 64712 + 35524)}
    part = {1939: then, 1926: then | {r: 1 - poland[r] for r in ("BLR:Minsk", "BLR:Vitebsk")} | {"UKR:Odessa": 1 - romania["UKR:Odessa"]}}
    for year in (1926, 1939, 1959, 1970, 1974):
        number, total, republic = defaultdict(float), {}, ""
        kind = "estimate" if year == 1974 else "count"
        for r in rows:
            n = r[f"people_{year}"]
            if r["level"] == "republic":
                republic = r["unit"]
                if n != "...":
                    total[republic] = int(n)
                if republic in REPUBLIC and n != "...":
                    if republic == "Молдавская ССР" and year == 1926:
                        continue                                    # only the land east of the Dniester
                    regions = [x["region_id"] for x in csv.DictReader(open(ROOT / "open_map/regions.csv", encoding="utf-8")) if x["region_id"][:3] == REPUBLIC[republic]]
                    estimate = year in (1939, 1974)
                    add(country, "republics of the USSR", year, republic, 1000 * int(n), dict.fromkeys(regions, 1), "people, in thousands", "estimate" if estimate else kind, "ussr1975")
            elif r["level"] == "oblast" and n != "...":
                u = r["unit"]
                region = next((v for k, v in CITY.items() if u.startswith(k)), None) or OBLAST.get(u.split()[0])
                if region and u not in CUT:
                    number[region, u] = 1000 * int(n)
        # the Nenets okrug is a region of its own on our map
        nenets = next(r for r in rows if r["unit"].startswith("Ненецкий"))[f"people_{year}"]
        by_region = defaultdict(float)
        for (region, _), n in number.items():
            by_region[region] += n
        if nenets != "...":
            by_region["RUS:Nenets"] = 1000 * int(nenets)
            by_region["RUS:Arkhangel'sk"] -= 1000 * int(nenets)
        for region, n in sorted(by_region.items()):
            west = region in WEST and year == 1939
            count = f"oblasts of the USSR {year}" if year in part else "oblasts of the USSR"
            add(country, count, year, region, n, {region: part.get(year, {}).get(region, 1)}, "people, in thousands", "estimate" if west else kind, "ussr1975")


# joined to the Soviet Union in 1939 or 1940: the number of 1939 is an estimate of the office
WEST = {"UKR:Volyn", "UKR:Ivano-Frankivs'k", "UKR:L'viv", "UKR:Rivne", "UKR:Ternopil'", "UKR:Chernivtsi", "UKR:Odessa", "BLR:Brest", "BLR:Grodno",
        "BLR:Minsk", "BLR:Vitebsk"}


def bessarabia(cover):
    rows = read("printed/bessarabia_1930.csv")
    people = {(r["county"], r["unit"]): int(r["people"]) for r in rows if r["level"] in ("plasa", "town")}
    for r in rows:
        if r["level"] == "county":
            check("Romania 1930", 1930, r["county"], int(r["people"]), sum(n for (c, _), n in people.items() if c == r["county"]))
    cover, parts = dict(cover), defaultdict(list)
    for r in read("plase_1930.csv"):
        parts[r["county"], r["unit"]].append((r["region_id"], float(r["part"]), cover.pop(r["region_id"], 0)))
    share_out("Bessarabia 1930", 1930, people, parts, "romania1930", "people, districts added up to the region of today")


def turkey():
    rows = read("printed/turkey_1927.csv")
    at = {(r["province"], r["unit"]): int(r["people"]) for r in rows}
    for p in sorted({r["province"] for r in rows}):
        check("Turkey 1927", 1927, p, at[p, "TOTAL"], sum(n for (q, u), n in at.items() if q == p and u != "TOTAL"))
    of = {"TUR:Edirne": [("Edirne", "TOTAL")], "TUR:Kirklareli": [("Kırklareli", "TOTAL")], "TUR:Tekirdag": [("Tekirdağ", "TOTAL")],
          "TUR:Istanbul": [("İstanbul", u) for u in ("İstanbul (merkez)", "Bakırköy", "Beyoğlu", "Çatalca")],            # the European side
          "TUR:Çanakkale": [("Çanakkale", u) for u in ("Gelibolu", "Eceabat", "İmroz (Gökçeada)")]}
    for region, units in of.items():
        add("Balkans", "Turkey 1927", 1927, region, sum(at[u] for u in units), {region: 1}, "people", "count", "turkey1927")
    rows = read("printed/turkey_1950.csv")
    at = {r["province"]: int(r["people"]) for r in rows}
    check("Turkey 1950", 1950, "Türkiye", at["TOTAL"], sum(n for p, n in at.items() if p != "TOTAL"))
    for region, p in {"TUR:Edirne": "Edirne", "TUR:Kirklareli": "Kırklareli", "TUR:Tekirdag": "Tekirdağ"}.items():
        add("Balkans", "Turkey 1950", 1950, region, at[p], {region: 1}, "people", "count", "turkey1950")


def kaliningrad():
    land = next(float(r["land_km2"]) for r in csv.DictReader(open(ROOT / "open_map/regions.csv", encoding="utf-8")) if r["region_id"] == "RUS:Kaliningrad")
    rows = [r | {"people": int(r["people"]), "km2": float(r["land_km2"] or 0)} for r in read("printed/east_prussia.csv")]
    old = [r for r in rows if r["year"] == "1846"]
    whole = [r for r in old if r["in_kaliningrad"] == "all"]
    north = [r for r in old if r["unit"] in ("Tilsit", "Ragnit")]                  # partly north of the Memel, Lithuania today
    south = [r for r in old if r["in_kaliningrad"] == "rest"]                       # partly in Poland today
    kept = float(north[0]["in_kaliningrad"])
    density = lambda l: sum(r["people"] for r in l) / sum(r["km2"] for r in l)
    rest = land - sum(r["km2"] for r in whole) - kept
    n = sum(r["people"] for r in whole) + kept * density(north) + rest * density(south)
    text = "people, districts cut by the borders of today by their land"
    add(COUNTRY["RUS"], "East Prussia 1846", 1846, "RUS:Kaliningrad", n, {"RUS:Kaliningrad": 1}, text, "count", "prussia1849", round(1 - sum(r["people"] for r in whole) / n, 2))
    new = [r for r in rows if r["year"] == "1933"]
    city = next(r for r in new if "city" in r["unit"])
    around = [r for r in new if r is not city]
    n = city["people"] + (land - city["km2"]) * (sum(r["people"] for r in around) - city["people"]) / (sum(r["km2"] for r in around) - city["km2"])
    add(COUNTRY["RUS"], "East Prussia 1933", 1933, "RUS:Kaliningrad", n, {"RUS:Kaliningrad": 1}, "people, the city and an even part of the land round it",
        "count", "germany1935", round(1 - city["people"] / n, 2))


def faroe():
    for r in read("printed/faroe.csv"):
        add("Denmark", "Faroe Islands", int(r["year"]), "Faroe Islands", int(r["people"]), {"FRO:Eysturoyar": 1}, "people", "count", "faroe")


def soviet_sums():
    """Do the printed oblasts add up to the printed republics?"""
    rows = read("printed/ussr_1975.csv")
    for year in (1926, 1939, 1959, 1970, 1974):
        total, mine, republic = {}, defaultdict(int), ""
        for r in rows:
            n = r[f"people_{year}"]
            if r["level"] == "republic":
                republic = r["unit"]
                total[republic] = n
            elif r["level"] == "oblast" and n != "...":
                mine["РСФСР" if r["unit"].startswith("Калининградская") else republic] += int(n)
        for republic in ("РСФСР", "Украинская ССР", "Белорусская ССР"):
            check("USSR 1975, thousands", year, republic, int(total[republic]), mine[republic])
        if year > 1926:                                             # in 1926 the Baltic republics have no number
            check("USSR 1975, thousands", year, "СССР", int(next(r for r in rows if r["level"] == "union")[f"people_{year}"]), sum(map(int, total.values())))


def main():
    parts, people, cover = russia_1897()
    russia_1858(parts, people)
    soviet()
    soviet_sums()
    bessarabia(cover)
    turkey()
    kaliningrad()
    faroe()
    order = lambda r: tuple(map(str, r[:4]))
    files = {"counts.csv": ("country count year unit number counted kind source_id cut", sorted(counts, key=order)),
             "places.csv": ("country count unit region_id part", sorted(places, key=lambda r: tuple(map(str, r)))),
             "tables.csv": ("table year unit printed_total our_sum difference note", tables)}
    old = 0
    for name, (head, rows) in files.items():
        text = io.StringIO()
        w = csv.writer(text, lineterminator="\n")
        w.writerow(head.split())
        w.writerows(rows)
        if "--check" in sys.argv:
            same = (HERE / name).read_text(encoding="utf-8") == text.getvalue()
            old += not same
            print(name, "is up to date" if same else "is OLD: run make.py")
        else:
            (HERE / name).write_text(text.getvalue(), encoding="utf-8")
            print(name, len(rows), "rows")
    return old


if __name__ == "__main__":
    sys.exit(main())
