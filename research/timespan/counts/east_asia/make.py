"""Japan, Korea, Mongolia and China after 1800, added up to the regions of our map. One function for each land.

  python research/timespan/counts/east_asia/make.py           works out counts.csv and places.csv from printed/
  python research/timespan/counts/east_asia/make.py --check   says only whether they are up to date

Every table must add up to its printed total, or miss it by exactly the slip of the book that is written here.
Otherwise the script stops. The sources stand in ../sources.csv.
Nothing here changes the map: that is step 3 of docs/plan-timespan.md.
"""
import csv
import io
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
OPEN = HERE.parents[3] / "open_map"
counts = [["country", "count", "year", "unit", "number", "counted", "kind", "source_id"]]
places = [["country", "count", "unit", "region_id", "part"]]
KAI_2000 = 1639             # people of Yamanashi that the file of 2000 leaves out. The census has 888,172 there and 126,925,843 in Japan
AMAMI_1873 = 108426         # registered people. The register of 1872 has them in Satsuma, our map in Ryukyu


def read(name):
    return list(csv.DictReader(open(HERE / "printed" / name, encoding="utf-8")))


def add(country, count, year, unit, number, regions, counted, source):
    """regions: a list, or {region: the part of its people that the unit holds}"""
    counts.append([country, count, year, unit, number, counted, "estimate" if "estimate" in counted else "count", source])
    places.extend([country, count, unit, r, round(p, 3)] for r, p in (regions if isinstance(regions, dict) else dict.fromkeys(regions, 1)).items())


def same(what, number, printed):
    if number != printed:
        raise SystemExit(f"{what}: the rows give {number}, expected {printed}")


def jpn(region):
    return "JPN:" + region.replace("_", " ")


def pieces(prefectures, provinces):
    """How many people of a province lived in which prefecture, if both totals are known: {(prefecture, province): people}

    A prefecture or a province with only one unknown piece settles this piece. So one follows from the other, and at the end all totals must fit.
    """
    found, unknown = {}, {(a, b) for a, (_, inside) in prefectures.items() for b in inside}
    while unknown:
        for a, b in sorted(unknown):
            if sum(x == a for x, _ in unknown) == 1:
                found[a, b] = prefectures[a][0] - sum(n for (x, _), n in found.items() if x == a)
            elif sum(y == b for _, y in unknown) == 1:
                found[a, b] = provinces[b] - sum(n for (_, y), n in found.items() if y == b)
            else:
                continue
            unknown.remove((a, b))
            break
        else:
            raise SystemExit(f"the totals do not settle {sorted(unknown)}")
    for a, (number, _) in prefectures.items():
        same(a, sum(n for (x, _), n in found.items() if x == a), number)
    for b, number in provinces.items():
        same(b, sum(n for (_, y), n in found.items() if y == b), number)
    if min(found.values()) < 0:
        raise SystemExit("a prefecture has more people than its provinces")
    return found


def japan():
    old = read("japan_1872.csv")
    total, old = old[-1], old[:-1]
    region = {r["province"]: r["region"] for r in old}
    region |= dict.fromkeys(["磐城", "岩代", "陸前", "陸中"], "Mutsu") | dict.fromkeys(["羽前", "羽後"], "Dewa")
    region |= dict.fromkeys("渡島 後志 石狩 天塩 北見 胆振 日高 十勝 釧路 根室 千島".split(), "Ezo") | {"小笠原島": ""}
    same("Japan 1872", sum(int(r["registered_1872"]) for r in old), int(total["registered_1872"]))
    same("Japan 1873", sum(int(r["registered_1873"]) for r in old), int(total["registered_1873"]))

    rows = read("japan_1898.csv")
    total, rows = rows[-1], rows[:-1]
    for column in ("registered_men", "registered_women", "registered", "present_men", "present_women", "present", "households"):
        same("Japan 1898, " + column, sum(int(r[column]) for r in rows), int(total[column]))
    # In 1897 some villages of Kagoshima changed their province. Our regions have the borders after that
    villages = read("japan_1898_kagoshima.csv")
    for column in ("registered", "present"):
        for district in ("鹿児島", "伊佐", "囎唹"):
            same(f"Japan 1898, {district}", *(sum(int(r[column]) for r in villages if r["district"] == district and (r["village"] == "total") == t) for t in (False, True)))
    amami = villages[-1]
    moved = Counter()
    for r in villages[:-1]:
        if r["village"] != "total" and r["province_in_1872"] != r["province_in_1898"]:
            moved[r["province_in_1872"]] += int(r["registered"])

    people = Counter()
    for r in old:
        if r["region"]:
            people[r["region"]] += int(r["registered_1872"])
    everybody = sum(people.values())
    registered = {r["province"]: int(r["registered"]) for r in rows}
    from_hyuga = moved["日向"] / (registered["日向"] + moved["日向"])
    from_osumi = moved["大隅"] / (registered["大隅"] - int(amami["registered"]) - moved["日向"] + moved["大隅"])
    from_hyuga, from_osumi = round(people["Hyuga"] * from_hyuga), round(people["Osumi"] * from_osumi)
    people["Hyuga"] -= from_hyuga
    people["Osumi"] += from_hyuga - from_osumi
    people["Satsuma"] += from_osumi - AMAMI_1873
    people["Ryukyu"] += AMAMI_1873
    counted = dict.fromkeys(("Hyuga", "Osumi", "Satsuma"), "registered people, estimate in the borders of 1897") | {"Ryukyu": "registered people, Amami a year later"}
    same("Japan 1872, regions", sum(people.values()), everybody)
    for name, number in people.items():
        add("Japan", "Japan 1872", 1872, name.replace("_", " "), number, [jpn(name)], counted.get(name, "registered people"), "japan1872")

    # Where people lived is not where they were registered, in Hokkaido and the cities least of all. But too many people stand in the list of
    # those present, because moving out was often not reported. The office corrected this by prefecture, and every piece of a province
    # gets the correction of its prefecture
    table = read("japan_1898_prefectures.csv")
    printed, table = table[-1], table[:-1]
    for column in ("present", "present_corrected"):
        same("Japan 1898 by prefecture, " + column, sum(int(r[column]) for r in table), int(printed[column]))
    found = pieces({r["prefecture"]: (int(r["present"]), r["provinces"].split()) for r in table}, {r["province"]: int(r["present"]) for r in rows})
    correction = {r["prefecture"]: int(r["present_corrected"]) / int(r["present"]) for r in table}
    people = Counter()
    for (prefecture, province), number in found.items():
        people[region[province]] += number * correction[prefecture]
    islands = int(amami["present"]) * correction["鹿児島県"]
    people["Osumi"] -= islands
    people["Ryukyu"] += islands
    del people[""]          # Ogasawara lies outside our map
    # The office corrected by the number of moves, which the book does not give by province. Where a prefecture with a very large city has
    # several provinces, the country around the city therefore comes out too low
    parts = {r["prefecture"]: {region[p] for p in r["provinces"].split() if region[p]} for r in table}
    cities = {name for prefecture, names in parts.items() if len(names) > 1 and correction[prefecture] < 0.95 for name in names}
    for name, number in people.items():
        add("Japan", "Japan 1898", 1898, name.replace("_", " "), round(number), [jpn(name)],
            "people present, corrected for moves that were not reported" + (", estimate: shared with a large city" if name in cities else ""), "japan1898")

    people = Counter()
    for r in read("japan_1950.csv"):
        people[r["region"]] += int(r["people"])
    same("Japan 1950", sum(people.values()), 83199637)
    islands = read("ryukyu_1950.csv")
    same("Ryukyu 1950", sum(int(r["people"]) for r in islands[:-1]), int(islands[-1]["people"]))
    for name, number in people.items():
        add("Japan", "Japan 1950", 1950, name.replace("_", " "), number, [jpn(name)], "people", "japan1950")
    add("Japan", "Japan 1950", 1950, "Ryukyu", int(islands[-1]["people"]), ["JPN:Ryukyu"], "people, two months later", "ryukyu1950")

    # 2020 is printed for every town and village of 2000. They lead from the towns of 2014, in which 2000 is printed, to the old provinces
    rows = read("japan_2020.csv")
    same("Japan 2020", sum(int(r["people_2020"]) for r in rows), 126146099)
    people, now = Counter(), {}
    for r in rows:
        place = {"Amami": "Ryukyu"}.get(r["region"], r["region"])
        people[place] += int(r["people_2020"])
        now.setdefault(r["code_2020"], Counter())[place] += int(r["people_2020"]) or 1      # Futaba had nobody left in 2020
    del people[""]          # Ogasawara lies outside our map
    for name, number in people.items():
        add("Japan", "Japan 2020", 2020, name.replace("_", " "), number, [jpn(name)], "people", "japan2020")

    rows = read("japan_2000.csv")
    same("Japan 2000", sum(int(r["people_2000"] or 0) for r in rows), 126925843 - KAI_2000)
    cities = sorted(r["code_2014"] for r in rows if r["code_2014"] not in now)          # large cities, printed for each ward in 2020
    for ward in list(now):
        city = max((c for c in cities if c[:2] == ward[:2] and c < ward and int(ward) - int(c) < 30), default=None)
        if city and ward not in {r["code_2014"] for r in rows}:
            now.setdefault(city, Counter()).update(now[ward])
    renamed = {"04423": "04216", "40305": "40231"}      # Tomiya and Nakagawa became cities
    people = Counter()
    for r in rows:
        shares = now[renamed.get(r["code_2014"], r["code_2014"])]
        for name, n in shares.items():
            people[name] += int(r["people_2000"] or 0) * n / sum(shares.values())
    del people[""]
    same("Japan 2000, Yamanashi", people["Kai"] + KAI_2000, 888172)
    people["Kai"] += KAI_2000
    for name, number in people.items():
        add("Japan", "Japan 2000", 2000, name.replace("_", " "), round(number), [jpn(name)], "people", "japan2000")


def korea():
    rows = read("korea.csv")
    # misprints of the year books: rows and columns fit with these numbers
    right = {(1935, "South Keisho", "foreigners"): 1164, (1938, "South Keisho", "koreans"): 2132801, (1938, "South Keisho", "total"): 2225467, (1938, "North Kankyo", "foreigners"): 7956}
    for r in rows:
        for c in ("koreans", "japanese", "foreigners", "total"):
            r[c] = right.get((int(r["year"]), r["province"], c), int(r[c] or 0))
    for year in (1911, 1935, 1938):
        table = [r for r in rows if int(r["year"]) == year]
        total, table = table[-1], table[:-1]
        for c in ("koreans", "japanese", "foreigners"):
            same(f"Korea {year}, {c}", sum(r[c] for r in table), total[c])
        people = Counter()
        for r in table:
            people[r["regions"]] += r["koreans"] + r["japanese"] + r["foreigners"]
            if r["total"]:
                same(f"Korea {year}, {r['province']}", r["koreans"] + r["japanese"] + r["foreigners"], r["total"])
        if total["total"]:
            same(f"Korea {year}", sum(people.values()), total["total"])
        if year != 1935:        # 1935 only checks the other two
            for name, number in people.items():
                add("Korea", f"Korea {year}", year, name, number, ["KOR:" + n for n in name.split()], "registered people", f"korea{year}")
    rows = read("korea_1944.csv")
    same("Korea 1944", sum(int(r["people"]) for r in rows[:-1]), int(rows[-1]["people"]) - 1000)       # the print has 1,000 more
    people = Counter()
    for r in rows[:-1]:
        people[r["regions"]] += int(r["people"])
    del people[""]              # Kangwon-do: only the part south of 38 degrees north
    for name, number in people.items():
        add("Korea", "Korea 1944", 1944, name, number, ["KOR:" + n for n in name.split()], "people", "korea1944")


def mongolia():
    for r in read("mongolia.csv"):
        add("Mongolia", f"Mongolia {r['year']}", int(r["year"]), "Mongolia", int(r["people"]), ["MNG:all"], "people", "mongolia")


def china():
    regions = {}
    for r in csv.DictReader(open(OPEN / "regions.csv", encoding="utf-8")):
        if r["province_1820"]:
            regions.setdefault(r["province_1820"], {})[r["region"]] = r["region_id"]
    west = regions.pop("Shaanxi and Gansu")
    gansu = {"Jie Zhou", "Jing Zhou", "Lanzhou Fu", "Liangzhou Fu", "Ningxia Fu", "Pingliang Fu", "Ganzhou Fu", "Qin Zhou", "Qingyang Fu", "Su Zhou", "Xining Fu", "Gongchang Fu", "Anxi Zhou"}
    regions["Gansu"] = {k: v for k, v in west.items() if k in gansu}
    regions["Shaanxi"] = {k: v for k, v in west.items() if k not in gansu}
    del regions["Fujian"]["Taiwan Fu"]
    if [len(regions[p]) for p in ("Gansu", "Shaanxi", "Fujian")] != [13, 12, 11]:
        raise SystemExit("China: a prefecture of Gansu, Shaanxi or Fujian is missing")
    regions |= {p: {p: "CHN:" + p} for p in ("Liaoning", "Jilin", "Heilongjiang", "Xinjiang", "Qinghai")}
    regions |= {"Tibet": {"Xizang": "CHN:Xizang"}, "Inner Mongolia": {"Inner Mongol": "CHN:Inner Mongol"}}

    # whole provinces about 1850 and in 1910
    rows = read("china_provinces.csv")
    total, rows = rows[-1], rows[:-1]
    same("China 1850", round(sum(float(r["millions_1850"] or 0) for r in rows), 1), 411.9)      # 412.0 is printed, the parts are rounded
    same("China 1910", sum(int(r["people_1910"] or 0) for r in rows), int(total["people_1910"]) + 10)
    for r in rows:
        if r["millions_1850"]:
            group = "Xinjiang, Tibet and Qinghai" if r["province"] in ("Xinjiang", "Tibet", "Qinghai") else "Manchuria and Inner Mongolia" if r["province"] in ("Liaoning", "Jilin", "Heilongjiang", "Inner Mongolia") else "China"
            add(group, "China 1850", 1850, r["province"], round(float(r["millions_1850"]) * 1e6), regions[r["province"]].values(), "people, estimate", "broadberry2026")
        how = {"Sichuan": "people over 6 years, estimate of the viceroy", "Shanxi": "people over 6 years, estimate, some districts are missing in the reports"}
        if r["people_1910"] and r["province"] in regions:
            # the three provinces of the north-east had other borders than today, so they are one unit here
            if r["province"] not in ("Liaoning", "Jilin", "Heilongjiang"):
                add("Xinjiang, Tibet and Qinghai" if r["province"] == "Xinjiang" else "China", "China 1910", 1910, r["province"], int(r["people_1910"]), regions[r["province"]].values(), how.get(r["province"], "people over 6 years, estimate from households"), "rockhill1912")
    north = sum(int(r["people_1910"]) for r in rows if r["province"] in ("Liaoning", "Jilin", "Heilongjiang"))
    add("Manchuria and Inner Mongolia", "China 1910", 1910, "Liaoning, Jilin and Heilongjiang", north, ["CHN:Liaoning", "CHN:Jilin", "CHN:Heilongjiang"], "people over 6 years, estimate from households", "rockhill1912")

    # 1,704 counties about 1919, added up to the prefectures of 1820
    rows, printed = read("china_1919.csv"), read("china_1919_circuits.csv")
    # two misprints. The rate of school children in the next column of the book is near the second number, and the sums of circuit and province fit only with it
    right = {("Honan", "宜陽"): 198188, ("Shantung", "霑化"): 154787}
    slips = {("Kwangtung", "粵海道"): -72, ("Kirin", "依蘭道"): 1375}      # not explained, and the book leaves 寶清 out of its sum
    for r in rows:
        r["people"] = right.get((r["province"], r["county"]), int(r["people"]))
    circuit, people, names, fengtien = Counter(), Counter(), {}, Counter()
    for r in rows:
        circuit[r["province"], r["circuit"]] += int(r["people"])
        people[r["region_id"]] += int(r["people"])
        names[r["region_id"]] = r["region"]
        if r["province"] == "Fengtien" and r["county"] in FENGTIEN_1940:
            fengtien[r["region"]] += int(r["people"])
    same("China 1919, circuits", len(circuit), len(printed))
    for r in printed:
        key = r["province"], r["circuit"]
        same("China 1919, " + " ".join(key), circuit[key], int(r["people_printed"]) + slips.get(key, 0))
    for region, number in people.items():
        if region in ("CHN:Heilongjiang", "CHN:Inner Mongol"):
            continue                                        # only a corner of them was counted
        north = names[region] in ("Liaoning", "Jilin")
        add("Manchuria and Inner Mongolia" if north else "China", "China 1919", 1919, region, number,
            {region: 0.839 if names[region] == "Liaoning" else 1}, "people, official estimate", "occupation1922")

    # the north-east in 1940
    rows = read("manchuria_1940.csv")
    total, rows = rows[-1], rows[:-1]
    right = {("Lungkiang", "people"): 2087092, ("Antung", "people"): 2232284, ("Heiho", "women"): 35066, ("Tungan", "men"): 346568}
    for r in rows:
        for c in ("people", "men", "women"):
            r[c] = right.get((r["province"], c), int(r[c]))
        same(f"China 1940, {r['province']}", r["men"] + r["women"], r["people"])
    same("China 1940, people", sum(r["people"] for r in rows), int(total["people"]))
    same("China 1940, men", sum(r["men"] for r in rows), int(total["men"]))
    same("China 1940, women", sum(r["women"] for r in rows), int(total["women"]) + 80)
    number = Counter()
    for r in rows:
        if r["province"] == "Fengtien":     # a part of it lies in Jilin today. It is divided like its counties in 1919
            jilin = round(r["people"] * fengtien["Jilin"] / sum(fengtien.values()))
            number["Jilin Heilongjiang"] += jilin
            number["Liaoning"] += r["people"] - jilin
        else:
            number[r["regions"]] += r["people"]
    number["Liaoning"] += 1225570           # the leased land of Kwantung (Dalian) at the end of 1938, page 117. Its four parts there add up to 9,000 more
    add("Manchuria and Inner Mongolia", "China 1940", 1940, "Liaoning", number["Liaoning"], {"CHN:Liaoning": 0.93}, "people, estimate where a border of today cuts the province of Fengtien", "manchoukuo1942")
    add("Manchuria and Inner Mongolia", "China 1940", 1940, "Jilin and Heilongjiang", number["Jilin Heilongjiang"], ["CHN:Jilin", "CHN:Heilongjiang"], "people, estimate where a border of today cuts the province of Fengtien", "manchoukuo1942")



# the counties of the province of Fengtien in 1940 (year book of 1942, pages 153 to 156) that the table of 1919 has
FENGTIEN_1940 = set("瀋陽 鐵嶺 開原 東豐 西豐 西安 營口 遼陽 新民 遼中 蓋平 海城 興京 撫順 本溪 海龍 復縣 遼源 昌圖 康平 梨樹 法庫 雙山".split())


def text(table):
    out = io.StringIO()
    csv.writer(out, lineterminator="\n").writerows(table)
    return out.getvalue()


if __name__ == "__main__":
    japan(), korea(), mongolia(), china()
    known = {r["region_id"] for r in csv.DictReader(open(OPEN / "regions.csv", encoding="utf-8"))}
    if {p[3] for p in places[1:]} - known:
        raise SystemExit(f"no such region: {sorted({p[3] for p in places[1:]} - known)}")
    for name, table in (("counts.csv", counts), ("places.csv", places)):
        if "--check" not in sys.argv:
            (HERE / name).write_text(text(table), encoding="utf-8", newline="")
        elif (HERE / name).read_text(encoding="utf-8") != text(table):
            raise SystemExit(f"{name} is not up to date: run make.py")
    print(f"{len(counts) - 1} numbers for {len({p[3] for p in places[1:]})} regions")
