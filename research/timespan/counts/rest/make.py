"""What parts 1 to 6 left open near 1950, 2000 and 2020: Russia, Turkey, Ukraine, Belarus, Moldova, Korea, China, the Faroe Islands and Melilla.

  python research/timespan/counts/rest/make.py           works out counts.csv and places.csv from printed/ and people.csv
  python research/timespan/counts/rest/make.py --check   says only whether they are up to date

A count comes from a census or register. Every such table must add up to its printed total, or the script stops.
An estimate comes from a grid of people (people.csv, made by add_up.py). The sources stand in ../sources.csv.
Nothing here changes the map: that is step 3 of docs/plan-timespan.md.
"""
import csv
import io
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
OPEN = HERE.parents[3] / "open_map"
counts = [["country", "count", "year", "unit", "number", "counted", "kind", "source_id"]]
places = [["country", "count", "unit", "region_id", "part"]]

# region: the name in the Russian table. All others are found by the first letters
RUSSIA = {
    "Arkhangel'sk": "Архангельская область без НАО", "Astrakhan'": "Астраханская", "Bashkortostan": "Республика Башкортостан", "Belgorod": "Белгородская",
    "Bryansk": "Брянская", "Chelyabinsk": "Челябинская", "Chuvash": "Чувашская", "Crimea": "Республика Крым + Севастополь", "Ivanovo": "Ивановская",
    "Kaliningrad": "Калининградская", "Kalmyk": "Республика Калмыкия", "Kaluga": "Калужская", "Karelia": "Республика Карелия", "Khanty-Mansiy": "Ханты-Мансийский",
    "Kirov": "Кировская", "Komi": "Республика Коми", "Kostroma": "Костромская", "Krasnodar": "Краснодарский", "Kursk": "Курская",
    "Leningrad": "Ленинградская + Санкт-Петербург", "Lipetsk": "Липецкая", "Mariy-El": "Республика Марий Эл", "Mordovia": "Республика Мордовия",
    "Moskovskaya": "Московская + Москва", "Murmansk": "Мурманская", "Nenets": "Ненецкий", "Nizhegorod": "Нижегородская", "Novgorod": "Новгородская",
    "Orel": "Орловская", "Orenburg": "Оренбургская", "Penza": "Пензенская", "Perm'": "Пермский", "Pskov": "Псковская", "Rostov": "Ростовская",
    "Ryazan'": "Рязанская", "Samara": "Самарская", "Saratov": "Саратовская", "Smolensk": "Смоленская", "Stavropol'": "Ставропольский",
    "Sverdlovsk": "Свердловская", "Tambov": "Тамбовская", "Tatarstan": "Республика Татарстан", "Tula": "Тульская", "Tver'": "Тверская",
    "Udmurt": "Удмуртская", "Ul'yanovsk": "Ульяновская", "Vladimir": "Владимирская", "Volgograd": "Волгоградская", "Vologda": "Вологодская",
    "Voronezh": "Воронежская", "Yaroslavl'": "Ярославская"}
CUT = ("Chelyabinsk", "Kalmyk", "Khanty-Mansiy", "Komi", "Krasnodar", "Stavropol'", "Sverdlovsk")      # our map ends inside of them
SOVIET = {"Chelyabinsk": "Челябинская область", "Kalmyk": "Калмыцкая АССР", "Khanty-Mansiy": "Ханты-Мансийский национальный округ", "Komi": "Коми АССР",
          "Krasnodar": "Краснодарский край", "Stavropol'": "Ставропольский край", "Sverdlovsk": "Свердловская область"}
SOUTH = {"Krasnodar": "Адыгейская автономная область", "Stavropol'": "Карачаево-Черкесская автономная область"}
STRIPS = {"TUR:Balikesir": "Balıkesir", "TUR:Bursa": "Bursa", "TUR:Yalova": "Yalova"}       # our map has only a strip of these provinces
WHOLE = {"TUR:Edirne": "Edirne", "TUR:Kirklareli": "Kırklareli", "TUR:Tekirdag": "Tekirdağ"}


def read(path):
    return list(csv.DictReader(open(path, encoding="utf-8")))


def add(count, year, region, number, counted, kind, source):
    counts.append([country[region], count, year, region, number, counted, kind, source])
    places.append([country[region], count, region, region, 1])


def same(what, number, printed):
    if number != printed:
        raise SystemExit(f"{what}: the rows give {number}, expected {printed}")


def number(text):
    return int(text or 0)


people = {r["region_id"]: r for r in read(HERE / "people.csv")}
country = {r["region_id"]: r["country"] for r in read(OPEN / "regions.csv")}


def on_our_map(region, year):
    """The part of a province's people that lives on our map, after the grid"""
    return int(people[region][f"cells_{year}"]) / int(people[region][f"provinces_{year}"])


def russia():
    rows = {r["region"]: r for r in read(HERE / "printed/russia_2002_2021.csv")}
    crimea = ("Республика Крым", "Севастополь")
    for year, grid in ((2002, "2000"), (2021, "2020")):
        at = {k: int(r[f"people_{year}"]) for k, r in rows.items()}
        # the census of 2002 did not reach Crimea, then part of Ukraine, and the printed total leaves it out
        same(f"Russia {year}", sum(at[k] for k, r in rows.items() if r["kind"] == "region" and (year > 2002 or k not in crimea)), at["РФ, всего"])
        same(f"Arkhangelsk {year}", at["Архангельская область без НАО"] + at["Ненецкий автономный округ"], at["Архангельская область"])
        for region, names in RUSSIA.items():
            n = 0
            for name in names.split(" + "):
                found = [k for k in rows if k == name] or [k for k in rows if k.startswith(name)]
                if name == "Московская":
                    found = ["Московская область"]
                same(f"{name}: rows", len(found), 1)
                n += at[found[0]]
            region = "RUS:" + region
            if region[4:] in CUT:
                add(f"Russia {year}", year, region, round(n * on_our_map(region, grid)), "people, part of a region after a grid", "estimate", f"russia{year}")
            elif region == "RUS:Crimea" and year == 2002:
                add("Crimea 2003", 2003, region, n, "people, estimate of the office of Ukraine for 1 January 2003", "estimate", "crimea2003")
            else:
                add(f"Russia {year}", year, region, n, "people", "count", f"russia{year}")
    # 1959: the seven that part 1 had to leave out
    rows = {r["unit"]: r for r in read(HERE.parent / "printed/ussr_1975.csv")}
    for region, unit in SOVIET.items():
        n = 1000 * int(rows[unit]["people_1959"])
        if region in SOUTH:                 # the volume counts them inside, but they are regions of their own today and lie south of our map
            n -= 1000 * int(rows[SOUTH[region]]["people_1959"])
        region = "RUS:" + region
        add("parts of oblasts of the USSR", 1959, region, round(n * on_our_map(region, "1975")), "people, part of a region after a grid", "estimate", "ussr1975")


def turkey():
    provinces = {r["province"]: r for r in read(HERE / "printed/turkey_provinces.csv")}
    districts = read(HERE / "printed/turkey_districts.csv")
    in_1950 = {r["province"]: r["people"] for r in read(HERE.parent / "printed/turkey_1950.csv")}
    for year in (1950, 2000, 2020):
        of = {k: int(r[f"people_{year}"]) for k, r in provinces.items()} if year > 1950 else {k: int(n) for k, n in in_1950.items()}
        same(f"Turkey {year}", sum(n for k, n in of.items() if k != "TOTAL"), of["TOTAL"])
        europe = defaultdict(int)
        for p in ("İstanbul", "Çanakkale"):
            rows = [r for r in districts if r["province"] == p]
            total = number(next(r for r in rows if r["district"] == "TOTAL")[f"people_{year}"])
            same(f"{p} {year}, total", total, of[p])
            rows = [r for r in rows if r["district"] != "TOTAL"]
            left = total - sum(number(r[f"people_{year}"]) for r in rows)
            europe[p] = sum(number(r[f"people_{year}"]) for r in rows if r["side"] == "Europe")
            if (p, year) == ("İstanbul", 2020):
                # Gaziosmanpaşa, in Europe, has no number for 2020: it is what the other 38 districts leave of the total
                europe[p] += left
                left = 0
            same(f"{p} {year}, districts", left, 0)
        source = f"turkey{year}"
        if year > 1950:                     # part 1 has them for 1950
            for region, p in WHOLE.items():
                add(f"Turkey {year}", year, region, of[p], "people", "count", source)
        name = f"Turkey {year}" if year > 1950 else "districts of Turkey 1950"
        for region, p in {"TUR:Istanbul": "İstanbul", "TUR:Çanakkale": "Çanakkale"}.items():
            add(name, year, region, europe[p], "people", "count", "turkey_districts")
        for region, p in STRIPS.items():
            n = of[p] if p in of else number(next(r for r in districts if r["district"] == p)["people_1950"])       # Yalova was a district of Istanbul
            grid = {1950: "1975", 2000: "2000", 2020: "2020"}[year]
            add(name, year, region, round(n * on_our_map(region, grid)), "people, part of a province after a grid", "estimate", source if p in of else "turkey_districts")


def single():
    for year in (1900, 1950, 2001, 2021):
        n = next(r for r in read(HERE / "printed/melilla.csv") if int(r["year"]) == year)["people"]
        add(f"Melilla {year}", year, "ESP:Melilla", int(n), "people", "count", "melilla")
    for r in read(HERE / "printed/faroe.csv"):
        add(f"Faroe Islands {r['year']}", int(r["year"]), "FRO:Eysturoyar", int(r["people"]), "people", "count", "faroe")


def grids():
    """GHS-POP for 1975 (only China), 2000 and 2020"""
    for year, lands in ((1975, ("CHN",)), (2000, ("BLR", "CHN", "KOR", "MDA", "UKR")), (2020, ("BLR", "CHN", "KOR", "MDA", "UKR"))):
        for region, r in sorted(people.items()):
            if region[:3] in lands:
                # China in its old borders, the others by province of today
                n = int(r[f"cells_{year}"] if region.startswith("CHN") else r[f"provinces_{year}"])
                add(f"grid of {year}", year, region, n, "people, estimate of a grid", "estimate", "ghs_pop")


def save(name, rows, check):
    text = io.StringIO()
    csv.writer(text, lineterminator="\n").writerows(rows)
    if not check:
        (HERE / name).write_text(text.getvalue(), encoding="utf-8", newline="")
    elif (HERE / name).read_text(encoding="utf-8") != text.getvalue():
        raise SystemExit(f"{name} is not up to date")


if __name__ == "__main__":
    russia()
    turkey()
    single()
    grids()
    save("counts.csv", counts, "--check" in sys.argv)
    save("places.csv", places, "--check" in sys.argv)
    print(f"{len(counts) - 1} numbers for {len({p[3] for p in places[1:]})} regions")
