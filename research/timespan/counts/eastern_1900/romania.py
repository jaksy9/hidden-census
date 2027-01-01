"""Where did the villages of each Romanian county of 1930 lie? They show which part of an old county lies in which region of today.

The census volume (Recensământul general 1930, volume 1) lists every commune and village with its people. The text of the scan was read by
a program, line by line: a name and the first number after it. Each name is looked for in GeoNames (CC BY 4.0) within 115 km of the
county town (FAR). Of several places with one name we take the one next to the other villages of its county.
Nobody has checked these numbers against the print. They only serve as weights, scaled to the printed number of people in all villages
of the county. That one and the people of the towns stand in printed/romania_1930.csv, copied by hand. Village numbers above 12,000 are
left out, nearly all are misread. Where the border to Ukraine cuts Dorohoi and Rădăuți, the villages of Herța and the mountain district around Putyla were
copied by hand (printed/herta_1930.csv, printed/bukovina_1930.csv), and so were 34 villages whose number the program misread or could not
be sure of, or that lie around Orșova, in Mehedinți today (printed/romania_villages_1930.csv). Then fit() corrects what the program missed or misread: every county keeps
its printed total, and every region of today gets its number in HANZE 2 in 1930, which is a count.

  python research/timespan/counts/eastern_1900/romania.py FOLDER     FOLDER holds the files of the private data set

Writes romania_villages.csv. Needs the program pdftotext.
"""
import csv
import difflib
import gzip
import re
import subprocess
import sys
import unicodedata
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
BOOK = "tables/Romania 1938 - Recensamantul general 1930, volume 1.pdf"
# the page of the file where each county begins and its county town. None: today abroad, or its villages do not matter
COUNTIES = {
    "Alba": (65, "Alba Iulia"), "Arad": (68, "Arad"), "Argeș": (72, "Piteşti"), "Bacău": (79, "Bacău"), "Baia": (85, "Fălticeni"),
    "Bălți": (88, None), "Bihor": (93, "Oradea"), "Botoșani": (100, "Botoşani"), "Brăila": (104, "Brăila"), "Brașov": (106, "Braşov"),
    "Buzău": (107, "Buzău"), "Cahul": (114, None), "Caliacra": (117, None), "Câmpulung": (121, "Câmpulung Moldovenesc"), "Caraș": (122, "Oraviţa"),
    "Cernăuți": (124, None), "Cetatea Albă": (126, None), "Ciuc": (129, "Miercurea-Ciuc"), "Cluj": (130, "Cluj-Napoca"),
    "Constanța": (134, "Constanţa"), "Covurlui": (138, "Galaţi"), "Dâmbovița": (140, "Târgovişte"), "Dolj": (146, "Craiova"),
    "Dorohoi": (152, "Dorohoi"), "Durostor": (156, None), "Făgăraș": (159, "Făgăraș"), "Fălciu": (161, "Huşi"), "Gorj": (164, "Târgu Jiu"),
    "Hotin": (171, None), "Hunedoara": (175, "Deva"), "Ialomița": (182, "Călăraşi"), "Iași": (186, "Iaşi"), "Ilfov": (191, "Bucharest"),
    "Ismail": (195, None), "Lăpușna": (197, None), "Maramureș": (201, "Sighetu Marmaţiei"), "Mehedinți": (202, "Drobeta-Turnu Severin"),
    "Mureș": (208, "Târgu Mureş"), "Muscel": (212, "Câmpulung"), "Năsăud": (215, "Bistriţa"), "Neamț": (217, "Piatra Neamţ"),
    "Odorhei": (221, "Odorheiu Secuiesc"), "Olt": (224, "Slatina"), "Orhei": (228, None), "Prahova": (232, "Ploieşti"), "Putna": (238, "Focșani"),
    "Rădăuți": (241, "Rădăuți"), "Râmnicu Sărat": (243, "Râmnicu Sărat"), "Roman": (247, "Roman"), "Romanați": (251, "Caracal"),
    "Sălaj": (255, "Zalău"), "Satu Mare": (260, "Satu Mare"), "Severin": (264, "Lugoj"), "Sibiu": (268, "Sibiu"), "Someș": (270, "Dej"),
    "Soroca": (274, None), "Storojineț": (278, None), "Suceava": (280, "Suceava"), "Târnava Mare": (282, "Sighișoara"), "Târnava Mică": (284, "Blaj"),
    "Tecuci": (287, "Tecuci"), "Teleorman": (291, "Turnu Măgurele"), "Tighina": (294, None), "Timiș-Torontal": (297, "Timişoara"),
    "Trei Scaune": (301, "Sfântu Gheorghe"), "Tulcea": (303, "Tulcea"), "Turda": (305, "Turda"), "Tutova": (307, "Bârlad"),
    "Vâlcea": (311, "Râmnicu Vâlcea"), "Vaslui": (316, "Vaslui"), "Vlașca": (319, "Giurgiu"),}
END = 323
BY_HAND = 40                                                            # how far a village copied by hand may lie from the next ones, in km. For the others 15
FAR = {"Severin": 135}                                                 # km from the county town to the last village. 115 is enough elsewhere
LINE = re.compile(r"\s*(?:[\d!)<(}\]Il]{1,4}\s+)?([A-ZŞŢĂÎÂŠa-z][^\d]{2,45}?)[\s._\-—=]{2,}[^\d]{0,4}?((?:\d ?){1,7})(?:\s{1,}|$)")
NOT = re.compile(r"(?i)p.{0,2}[li!].{0,2}s ?a |total|or.?a[ sţş].?u|jud|necăs|ocup|masc|fem|popul|văduv|divor")          # heads and sums


def plain(name):
    name = name.lower().replace("â", "i").replace("î", "i").replace("!", "i").replace("1", "i")
    return "".join(c for c in unicodedata.normalize("NFD", name) if "a" <= c <= "z")


def villages(pages, county):
    """The names and numbers that the program reads. Beside the people stand the men and the women. Where these do not fit to a number of more
    than 3,000, the program has mostly read the line of the whole Plasa above the village, and the number is dropped. What was copied by hand comes last."""
    with open(HERE / "printed" / "romania_villages_1930.csv", encoding="utf-8") as f:
        by_hand = {plain(r["village"]): int(r["people"]) for r in csv.DictReader(f) if r["county"] == county}
    for line in (line for page in pages for line in page.splitlines()):
        m = LINE.match(line)
        if m:
            name = re.sub(r"\(.*", "", m[1]).strip(" ._-—")
            if not NOT.search(name) and len(plain(name)) > 3:
                digits = m[2].split()                                   # 1 234 is one number, 1234 567 are two
                people = int(digits[0] + digits[1] if len(digits) > 1 and len(digits[1]) == 3 and len(digits[0]) < 3 else digits[0])
                if people > 3000:
                    beside = [int(n.replace(" ", "")) for n in re.findall(r"\d{1,2} \d{3}\b|\d+", line[m.start(2):])][1:3]
                    if not (beside and .4 < beside[0] / people < .6 or len(beside) == 2 and abs(sum(beside) / people - 1) < .02):
                        people = None
                if people and people <= 12000 and plain(name) not in by_hand:
                    yield name, people, 15
    yield from ((name, people, BY_HAND) for name, people in by_hand.items())


def home(places, lonlat):
    """The region of today of each place: its county in GeoNames. Which county is which region: that of most of its places by the nearest cell of our map."""
    x, y, region = [], [], []
    with gzip.open(HERE.parents[3] / "open_map" / "cells.csv.gz", "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["region_id"][:3] == "ROU" or r["region_id"] == "UKR:Chernivtsi":
                for c in range(int(r["first_col"]), int(r["last_col"]) + 1):
                    x.append((c + .5) / 12 - 180)
                    y.append(90 - (int(r["row"]) + .5) / 12)
                    region.append(r["region_id"])
    _, near = cKDTree(np.c_[np.array(x) * .7, y]).query(lonlat * [.7, 1])
    votes = defaultdict(Counter)
    for r, i in zip(places, near):
        votes[r[8], r[10]][region[i]] += 1
    return [votes[r[8], r[10]].most_common(1)[0][0] for r in places]


def fit(rows):
    """Scale the villages of each county in each region until both totals are right. What was copied by hand stays as it is: the towns, 34 villages, Herța
    and Putyla. Free are Constanța, where the counties of Bulgaria today are missing, and Ukraine."""
    with open(HERE.parent / "hanze" / "counts.csv", encoding="utf-8") as f:
        want = {r["unit"]: int(r["number"]) for r in csv.DictReader(f) if r["count"] == "HANZE 2, 1930" and r["unit"][:4] == "ROU:"}
    pieces, county, region = defaultdict(float), Counter(), Counter()
    for c, *_, r, n, kind in rows:
        region[r] += int(n)
        if kind == "village":
            pieces[c, r] += int(n)
            county[c] += int(n)
        elif r in want:
            want[r] -= int(n)                                           # what is left for the villages
    first = dict(pieces)
    now = Counter()
    for (_, r), n in pieces.items():
        now[r] += n
    off = {r: (now[r] - n) / (n + region[r] - now[r]) for r, n in want.items()}
    print(f"\nbefore fit(): {sum(abs(x) > .1 for x in off.values())} of {len(off)} regions miss their number of 1930 by more than a tenth, the mean miss is",
          f"{np.mean([abs(x) for x in off.values()]):.1%}, the largest:", ", ".join(f"{r[4:]} {off[r]:+.1%}" for r in sorted(off, key=lambda r: -abs(off[r]))[:5]))
    del want["ROU:Constanta"]
    for step in range(1000):
        for k, total in (1, want), (0, county):
            now = Counter()
            for key, n in pieces.items():
                now[key[k]] += n
            for key in pieces:
                if key[k] in total:
                    pieces[key] *= total[key[k]] / now[key[k]]
    now = Counter()
    for (_, r), n in pieces.items():
        now[r] += n
    print(f"after it the largest miss is {max(abs(now[r] - n) / (n + region[r] - now[r]) for r, n in want.items()):.2%}")
    for r in rows:
        if r[7] == "village":
            r[6] = round(int(r[6]) * pieces[r[0], r[5]] / first[r[0], r[5]], 1)


def main(folder):
    text = subprocess.run(["pdftotext", "-layout", "-f", "1", "-l", str(END + 5), str(folder / BOOK), "-"], capture_output=True, check=True).stdout.decode("utf-8")
    pages = text.split("\f")
    places = []
    for land, province in (("RO", None), ("UA", "03")):                 # with Chernivtsi: parts of Dorohoi and Rădăuți are in Ukraine today
        with zipfile.ZipFile(folder / f"datasets/GeoNames/{land} 2026-12-31.zip") as z:
            rows = (line.split("\t") for line in z.read(land + ".txt").decode("utf-8").splitlines())
            places += [r for r in rows if r[6] == "P" and province in (None, r[10])]
    lonlat = np.array([(float(r[5]), float(r[4])) for r in places])
    km = lonlat * [77.8, 111.2]
    named = defaultdict(set)
    for k, r in enumerate(places):
        for n in {r[1], *r[3].split(",")}:
            named[plain(n)].add(k)
    region = home(places, lonlat)
    with open(HERE / "printed" / "romania_1930.csv", encoding="utf-8") as f:
        towns = list(csv.DictReader(f))
    villages_of = {r["county"]: int(r["people"]) for r in towns if r["place"] == "villages"}
    rows, first = [["county", "village", "geonames_id", "lon", "lat", "region_id", "people", "kind"]], [p for p, _ in COUNTIES.values()] + [END]
    near = {}                                                           # how far each village is from the next ones of its county
    for (county, (page, town)), end in zip(COUNTIES.items(), first[1:]):
        if town is None:
            continue
        seat = max((k for k, r in enumerate(places) if r[1] == town), key=lambda k: int(places[k][14]))
        round_it = set(np.flatnonzero(np.hypot(*(km - km[seat]).T) < FAR.get(county, 115)).tolist())
        local = {n: ks & round_it for n, ks in named.items() if ks & round_it}
        found = []
        for name, people, far in villages(pages[page - 1:end - 1], county):
            ks, sure = local.get(plain(name)), True
            if not ks:
                like, sure = difflib.get_close_matches(plain(name), local, 1, .85), False
                ks = local[like[0]] if like else ()
            if ks:
                found.append((people, sorted(ks), sure, far))
        by_hand = {}
        if county == "Dorohoi":
            with open(HERE / "printed" / "herta_1930.csv", encoding="utf-8") as f:
                by_hand = {r["geonames_id"]: int(r["people"]) for r in csv.DictReader(f)}
        one = cKDTree(km[[ks[0] for _, ks, sure, _ in found if sure and len(ks) == 1]])
        done = {k for k, r in enumerate(places) if r[0] in by_hand}
        for k in sorted(done):
            rows.append([county, places[k][1], places[k][0], places[k][5], places[k][4], region[k], by_hand[places[k][0]], "by hand"])
            villages_of[county] -= by_hand[places[k][0]]
        for r in towns:                                                 # a town that the program also took for a village
            if r["county"] == county and r["place"] not in ("all", "villages") and local.get(plain(r["place"])):
                done.add(max(local[plain(r["place"])], key=lambda k: int(places[k][14] or 0)))
        for people, ks, _, far in found:
            d = one.query(km[ks], 6)[0][:, 1:].mean(1)                  # to the next villages that are sure
            k = ks[int(d.argmin())]
            if d.min() < far and k not in done and (county != "Dorohoi" or region[k][:3] == "ROU"):
                done.add(k)
                near[county, places[k][0]] = d.min()
                kind = "by hand" if far == BY_HAND else "village"
                villages_of[county] -= people if kind == "by hand" else 0
                rows.append([county, places[k][1], places[k][0], places[k][5], places[k][4], region[k], people, kind])
        for r in towns:
            if r["county"] == county and r["place"] not in ("all", "villages"):
                ks = local.get(plain(r["place"]))
                if ks:
                    k = max(ks, key=lambda k: int(places[k][14] or 0))
                    rows.append([county, places[k][1], places[k][0], places[k][5], places[k][4], region[k], r["people"], "town"])
                else:
                    print("NO PLACE FOR", county, r["place"])
        if county == "Rădăuți":                                         # its mountain district around Putyla, Ukrainian today, is known as a whole
            with open(HERE / "printed" / "bukovina_1930.csv", encoding="utf-8") as f:
                n = next(int(r["people"]) for r in csv.DictReader(f) if r["unit"] == "Plasa Putilei")
            k = max(named["putyla"], key=lambda k: region[k][:3] == "UKR")
            rows.append([county, places[k][1], places[k][0], places[k][5], places[k][4], region[k], n, "by hand"])
            villages_of[county] -= n
        print(county, len(done), end="; ")
    twice = Counter(r[2] for r in rows if r[7] == "village")            # a place that two counties claim belongs to the one with the nearer villages
    closest = {g: min((c for c, h in near if h == g), key=lambda c: near[c, g]) for g, n in twice.items() if n > 1}
    rows = [r for r in rows if r[7] != "village" or closest.get(r[2], r[0]) == r[0]]
    found = Counter()
    for r in rows[1:]:
        found[r[0]] += r[6] if r[7] == "village" else 0
    print(f"\n{len(closest)} places stood in two counties. The program read {sum(found.values()) / sum(villages_of[c] for c in found):.0%} of the people in the villages")
    for r in rows[1:]:
        if r[7] == "village":
            r[6] = round(r[6] * villages_of[r[0]] / found[r[0]])
    fit(rows[1:])
    with open(HERE / "romania_villages.csv", "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)
    print("\nromania_villages.csv", len(rows) - 1, "rows")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
