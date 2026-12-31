"""Which part of every old district near 1900 lies in which region of today?

No free map has these districts, so their towns stand for them (seats.csv, with the numbers of GeoNames, CC BY 4.0). Every cell of our map
goes to the district with the nearest town. A city that was counted apart first gets the cells around it, as many as its printed area fills
(at least one). Then districts that come out too small grow and those too large shrink, until each has about
its printed area: the distance to each district gets an addition, the same everywhere. AREAS lists the lands where this is not done.
The part of a district in a region is the part of its people there: by the towns and villages of the census of 1930 in Romania
(romania_villages.csv, made by romania.py), else by the people per cell of HYDE 3.5 in 1800. The 32 districts of the Kingdom of Romania
kept their borders nearly unchanged until 1930 (OLD_KINGDOM), and so did Bukovina.
One correction: HYDE has too many people of the Banat on the Romanian side (Timiș came out far above the census of 1930). So its two counties
that the border cuts, Temes and Torontál, give Serbia as large a part of the Banat as the census of 1857 did (before_1870/, mostly
in much smaller districts).
Serbia's own districts are divided by serbia_map.py. Here its towns only hold their ground against the Ottoman ones.

  python research/timespan/counts/eastern_1900/divide.py FOLDER     FOLDER holds the files of the private data set

Writes divided.csv: land, unit, region_id, part, part_before (without the step with the areas); and covered.csv: which part of the people
of each region of today (HYDE 3.5, 1800) lived in each old land.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "before_1870"))
import divide as before  # noqa: E402

# the regions of today that each old land can touch: the first letters of their region_id. "side" lands follow the old borders of part 4
LANDS = {
    "Hungary": "ROU:Alba ROU:Arad ROU:Bihor ROU:Bistrita ROU:Brasov ROU:Caras ROU:Cluj ROU:Covasna ROU:Harghita ROU:Hunedoara ROU:Maramures ROU:Mehedinti ROU:Mures ROU:Salaj "
               "ROU:Satu+Mare ROU:Sibiu ROU:Timis SRB:Severno-Banatski SRB:Srednje-Banatski SRB:Južno-Banatski SRB:Severno-Bački SRB:Zapadno-Bački SRB:Južno-Bački UKR:Trans "
               "HUN:Hajdú HUN:Békés HUN:Szabolcs HUN:Csongrád HUN:Bács HUN:Jász HUN:Borsod SVK:Ko SVK:Pre",
    "Bulgaria 1900": "BGR SRB:Pirotski SRB:Pcinjski", "Bulgaria 1881": "BGR SRB:Pirotski SRB:Pcinjski",
    "Ottoman Empire": "BGR MKD ALB KOS MNE TUR GRC:Ipeiros GRC:Dytiki+Mak GRC:Kentriki GRC:Anatoliki GRC:Voreio GRC:Notio SRB:Zlatiborski SRB:Raški SRB:Moravicki SRB:Pcinjski SRB:Jablanicki SRB:Toplicki",
    "Galicia": "POL:Lesser POL:Subc POL:Silesian UKR:L' UKR:Iv UKR:Tern",
    "Kingdom of Poland": "POL:Łódź POL:Masovian POL:Lublin POL:Święt POL:Podl POL:Silesian POL:Greater POL:Kuyav POL:Lesser POL:Subc",
    "Bosnia": "BIH", "Montenegro": "MNE", "Dalmatia": "MNE", "Greece": "GRC:Ipeiros GRC:Voreio GRC:Notio",
    "Serbia": "SRB:Borski SRB:Branicevski SRB:Grad SRB:Jablanicki SRB:Kolubarski SRB:Macvanski SRB:Moravicki SRB:Nišavski SRB:Pcinjski SRB:Pirotski SRB:Podunavski SRB:Pomoravski "
              "SRB:Raški SRB:Toplicki SRB:Zajecarski SRB:Zlatiborski SRB:Šumadijski"}
LANDS["Serbia 1854"] = LANDS["Serbia after 1878"] = LANDS["Serbia"]
# and what single counties cannot touch: the Tisza is the border between the Banat and the Bačka
NOT = {**dict.fromkeys(("Temes", "Torontál", "Krassó-Szörény"), ("SRB:Severno-Bački", "SRB:Zapadno-Bački", "SRB:Južno-Bački")),
       "Bács-Bodrog": ("SRB:Srednje-Banatski", "SRB:Južno-Banatski")}
YEARS = {"1900": [x for x in LANDS if x not in ("Bulgaria 1881", "Serbia 1854", "Serbia after 1878")], "1881": ["Bulgaria 1881", "Ottoman Empire", "Serbia"],
         "1854": ["Serbia 1854", "Serbia after 1878", "Ottoman Empire"]}
# lands whose districts get their printed areas. Of Hungary only the counties that lie whole in the regions above.
# Not the Ottoman provinces: their areas are rough. Not Bulgaria in 1881: the book has none.
AREAS = "Hungary", "Bulgaria 1900", "Galicia", "Kingdom of Poland", "Bosnia"
# the counties of 1930 of the old Kingdom of Romania, with their names in the Almanach de Gotha of 1904
OLD_KINGDOM = {"Argeș": "Ardjech", "Bacău": "Bakeou", "Botoșani": "Botoşanĭ", "Brăila": "Braïla", "Buzău": "Buzéu", "Constanța": "Constantza (Kustendjé)", "Covurlui": "Covourloui",
               "Dâmbovița": "Dambovitsa", "Dolj": "Dolji", "Dorohoi": "Dorohoi", "Fălciu": "Faltchiou", "Gorj": "Gorji", "Ialomița": "Jalomitsa", "Iași": "Jassy", "Ilfov": "Ilfov",
               "Mehedinți": "Mehedintsi", "Muscel": "Mouştchel", "Neamț": "Neamtsou", "Olt": "Oltou", "Putna": "Poutna", "Prahova": "Prahova", "Râmnicu Sărat": "Rimnicoul Serat",
               "Roman": "Roman", "Romanați": "Romanatsi", "Baia": "Soutchava", "Tecuci": "Tecoutchi", "Teleorman": "Teleorman", "Tulcea": "Toultcha", "Tutova": "Toutova",
               "Vaslui": "Vasloui", "Vâlcea": "Viltchea", "Vlașca": "Vlachka"}
BUKOVINA = "Câmpulung", "Suceava", "Rădăuți"                            # and Cernăuți and Storojineț, in Ukraine today
APART = "Oradea", "Satu Mare", "Arad", "Timişoara", "Cluj-Napoca", "Târgu Mureş"      # Hungary counted these towns apart from their counties
PARTLY = "Pest (Pest-Pilis-Solt-Kis-Kún)", "Jazygien (Jász-Nagy-Kún-Szolnok)", "Zemplin (Zemplén)", "Ung"
VERST = 1.13806                                                         # km2 in a square verst


def table(path):
    return list(csv.DictReader(open(path, encoding="utf-8")))


def city(unit):
    """A city that was counted apart from the district around it."""
    return "Stadt" in unit


def areas():
    out = {("Hungary", r["unit"]): float(r["km2"] or 0) for r in table(HERE / "printed" / "hungary_1900.csv")}
    out.update({("Bosnia", r["district"]): float(r["km2"]) for r in table(HERE / "printed" / "bosnia_1895.csv")})
    for r in table(HERE / "printed" / "galicia_1900.csv"):
        out["Galicia", r["district"]] = float(r["km2"])
    for r in table(HERE / "printed" / "gotha_1900.csv"):
        out[{"Bulgaria": "Bulgaria 1900"}.get(r["country"], r["country"]), r["unit"]] = float(r["km2"] or 0)
    for r in table(HERE / "printed" / "poland_1897.csv"):
        out["Kingdom of Poland", f"{r['governorate']}: {r['unit']}"] = float(r["area_sq_verst"]) * VERST
    return out


def banat(parts):
    """Move the border in Temes and Torontál so that Serbia gets the same part of the Banat as in 1857."""
    old = {(r["land"], r["kreis"], r["district"]): int(r["people"]) for r in table(HERE.parent / "before_1870" / "printed" / "austria_1857.csv")}
    serbia = whole = 0
    for r in table(HERE.parent / "before_1870" / "divided.csv"):
        kreis = r["unit"] if r["kreis"] in ("Regiments", "Towns") else r["kreis"]
        if "Banat" in r["land"] and kreis.startswith(("Temesv", "Gross-B", "Lugos", "Deutsch-B", "Pancsova", "Illirisch", "Weisskirchen", "Romanen")):
            n = old[r["land"], r["kreis"], r["unit"]] * float(r["part"])
            whole += n
            serbia += n * (r["region_id"][:3] == "SRB")
    people = {r["unit"]: int(r["people"] or 0) for r in table(HERE / "printed" / "hungary_1900.csv")}
    cut, towns = ("Temes", "Torontál"), [n for u, n in people.items() if u.startswith(("Versecz", "Pancsova"))]
    total = sum(n for u, n in people.items() if u.startswith((*cut, "Temesvár", "Versecz", "Pancsova", "Krassó")))
    target = serbia / whole * total - sum(towns)
    print(f"Banat: {serbia / whole:.1%} in Serbia in 1857, so {target:,.0f} people of Temes and Torontál in 1900")
    for k in (3, 4):
        mine = {u: [r for r in parts if r[:2] == ["Hungary", u]] for u in cut}
        now = sum(people[u] * r[k] for u in cut for r in mine[u] if r[2][:3] == "SRB")
        for u in cut:
            part = {c: sum(r[k] for r in mine[u] if r[2][:3] == c) for c in ("SRB", "ROU")}
            for r in mine[u]:
                if r[2][:3] == "SRB":
                    r[k] = round(r[k] * target / now, 3)
                elif r[2][:3] == "ROU":
                    r[k] = round(r[k] * (1 - (target / now - 1) * part["SRB"] / part["ROU"]), 3)


def main(folder):
    before.BOX = 8, 32, 34, 57                                          # part 4 ended at 42 degrees north
    lon, lat, region, people = before.cells(folder)
    empire, side = before.russian(folder, lon, lat), before.sides(folder, lon, lat, region)
    kingdom = [g + " губерния" for old in before.POLAND.values() for g in old.split()]
    drawn = np.where((side == "") | (side == "drawn"), np.isin(empire, kingdom[:-1]), np.isin(np.char.add(side, " губерния"), kingdom))
    whole = np.isin(np.char.partition(region, " ")[:, 0], ["POL:Łódź", "POL:Masovian", "POL:Lublin"]) | np.char.startswith(region, "POL:Święt")
    polish = drawn | whole
    austrian = (side == "Austria") | (side == "drawn") & (empire == "") | np.char.startswith(region, "UKR:Iv") | np.char.startswith(region, "POL:Subc") & (side == "")
    printed, seats = areas(), table(HERE / "seats.csv")

    def allowed(land, lon, lat, region, cell=None):
        out = np.zeros(len(region), bool)
        for p in LANDS[land].split():
            out |= np.char.startswith(region, p.replace("+", " "))
        out &= ~(np.char.startswith(region, "ROU:Mehedinti") & ~((lon < 22.55) & (lat > 44.6)))          # only Orșova was Hungarian
        if cell is not None and land in ("Galicia", "Kingdom of Poland"):
            out &= austrian[cell] & ~polish[cell] if land == "Galicia" else polish[cell]
        return out

    def far(lon, lat, region, units, cell=None):
        """The distance in km from each point to the nearest town of each district. More than 100 km is too far."""
        out = np.full((len(lon), len(units)), np.inf)
        can = {land: allowed(land, lon, lat, region, cell) for land in {u[0] for u in units}}
        for k, u in enumerate(units):
            for r in seats:
                if (r["land"], r["unit"]) == u:
                    d = np.hypot((lon - float(r["lon"])) * np.cos(np.radians(lat)), lat - float(r["lat"])) * 111.2
                    out[:, k] = np.minimum(out[:, k], np.where(can[u[0]] & ~np.isin(region, NOT.get(u[1], ())), d, np.inf))
        return out

    parts, covered = [["land", "unit", "region_id", "part", "part_before"]], defaultdict(float)
    villages = table(HERE / "romania_villages.csv")
    v_lon, v_lat = (np.array([float(r[c]) for r in villages]) for c in ("lon", "lat"))
    v_region, v_people = np.array([r["region_id"] for r in villages]), np.array([float(r["people"]) for r in villages])
    romania, whole = defaultdict(float), defaultdict(float)
    for r in villages:
        land = "Kingdom of Romania" if r["county"] in OLD_KINGDOM else "Bukovina" if r["county"] in BUKOVINA else "Hungary"
        romania[land, OLD_KINGDOM.get(r["county"], land), r["region_id"]] += float(r["people"])
        whole[r["region_id"]] += float(r["people"])
    for land, unit in sorted({k[:2] for k in romania if k[0] == "Kingdom of Romania"}):
        inside = {r: n for (a, u, r), n in romania.items() if (a, u) == (land, unit)}
        inside = {r: n / sum(inside.values()) for r, n in inside.items() if n > .01 * sum(inside.values())}
        parts += [[land, unit, r, round(n / sum(inside.values()), 3), round(n / sum(inside.values()), 3)] for r, n in sorted(inside.items())]
    v_people[np.array([r["kind"] == "town" and r["village"] in APART for r in villages])] = 0
    total = defaultdict(float)
    for r, n in zip(region, people):
        total[str(r)] += n
    for year, lands in YEARS.items():
        units = sorted({(r["land"], r["unit"]) for r in seats if r["land"] in lands})
        cities, units = [u for u in units if city(u[1])], [u for u in units if not city(u[1])]
        free = np.ones(len(lon), bool)
        for (land, unit), away in zip(cities, far(lon, lat, region, cities, np.arange(len(lon))).T):
            size = (111.2 / 12) ** 2 * np.cos(np.radians(lat[away.argmin()]))
            mine = np.argsort(np.where(free, away, np.inf))[:max(1, round(printed[land, unit] / size))]
            free[mine] = False
            for k in mine:
                covered[land, str(region[k])] += people[k]
            parts.append([land, unit, str(region[mine[0]]), 1, 1])
        d = far(lon, lat, region, units, np.arange(len(lon)))
        near = free & (d.min(1) < 100)
        d, x, y, reg, n = d[near], lon[near], lat[near], region[near], people[near]
        km2 = (111.2 / 12) ** 2 * np.cos(np.radians(y))
        want = np.array([printed[u] if u[0] in AREAS and u[0] != "Hungary" or u[0] == "Hungary" and u[1] not in PARTLY else 0 for u in units])
        if year == "1900":
            has = np.array([km2[np.isfinite(d[:, [i for i, u in enumerate(units) if u[0] == land]]).any(1)].sum() for land in AREAS])
            print("km2 that each land can have, printed:", {a: (round(b), round(sum(w for w, u in zip(want, units) if u[0] == a))) for a, b in zip(AREAS, has)})
        add = np.zeros(len(units))
        first = d.argmin(1)
        for step in range(600):
            home = (d + add).argmin(1)
            has = np.bincount(home, km2, len(units))
            miss = np.where(want > 0, has / np.where(want > 0, want, 1) - 1, 0)
            add += np.clip(miss * 6, -2, 2) * (1 if step < 300 else .25)
            for land in {u[0] for u in units}:                          # only the borders inside a land move
                k = np.array([u[0] == land for u in units])
                add[k] -= np.median(add[k & (want > 0)]) if (k & (want > 0)).any() else 0
        for land in lands:
            k = np.array([u[0] == land and w > 0 for u, w in zip(units, want)])
            if k.any():
                was = np.bincount(first, km2, len(units))
                print(f"{land}: areas miss by {abs(was - want)[k].sum() / want[k].sum():.0%} before and {abs(has - want)[k].sum() / want[k].sum():.0%} after")
        for i, u in enumerate(units):
            if u[0] in ("Serbia", "Serbia after 1878", "Greece", "Dalmatia") or year != "1900" and u[0] == "Ottoman Empire":
                continue
            found = []
            for of in (home, first):
                share = defaultdict(float)
                for r, m in zip(reg[of == i], n[of == i]):
                    share[str(r)] += m
                found.append(share)
            if u[0] == "Hungary":                                       # inside Romania by the villages, with the same additions
                k = allowed("Hungary", v_lon, v_lat, v_region)
                same = [j for j, w in enumerate(units) if w[0] == "Hungary"]
                dv = far(v_lon[k], v_lat[k], v_region[k], [units[j] for j in same])
                for share, plus in zip(found, (add[same], 0)):
                    mine = (dv + plus).argmin(1) == same.index(i)
                    inside = sum(v for r, v in share.items() if r[:3] == "ROU")
                    if mine.any() and inside:
                        share_v = defaultdict(float)
                        for r, m in zip(v_region[k][mine], v_people[k][mine]):
                            share_v[str(r)] += m
                        for r in [r for r in share if r[:3] == "ROU"]:
                            del share[r]
                        for r, m in share_v.items():
                            share[r] = m / sum(share_v.values()) * inside
            for share in found:
                t = sum(share.values())
                for r in [r for r, m in share.items() if m < .01 * t]:
                    del share[r]
            found = [found[0] or found[1], found[1] or found[0]]        # Podgórze lies in the same cell as Kraków, so its town alone wins nothing
            t = [sum(s.values()) for s in found]
            parts += [[*u, r, round(found[0].get(r, 0) / t[0], 3), round(found[1].get(r, 0) / t[1], 3)] for r in sorted({*found[0], *found[1]})]
        for i, r, m in zip(home, reg, n):                               # the Ottoman provinces one by one, the other lands whole
            if year == "1900" or units[i][0] in ("Bulgaria 1881", "Serbia 1854"):
                covered[units[i][1] if units[i][0] == "Ottoman Empire" else units[i][0], str(r)] += m
    banat(parts)
    write("divided.csv", parts[:1] + sorted(parts[1:], key=lambda r: r[:3]))
    for a, r in [k for k in covered if k[1][:3] == "ROU"]:              # Romania by the people of 1930
        del covered[a, r]
    for (land, _, r), n in romania.items():
        if r[:3] == "ROU":
            covered[land, r] += n / whole[r] * total[r]
    write("covered.csv", [["land", "region_id", "of_region"], *([a, r, round(m / total[r], 3)] for (a, r), m in sorted(covered.items()) if m / total[r] > .01)])


def write(name, rows):
    with open(HERE / name, "w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)
    print(name, len(rows) - 1, "rows")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
